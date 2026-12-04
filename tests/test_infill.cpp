#include "../include/infill_sort.hpp"
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <memory>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>

struct Entry {
    int key, order;
    bool operator==(const Entry& other) const { return key == other.key && order == other.order; }
};

void check(const std::vector<int>& keys) {
    for (bool descending : {false, true}) {
        std::vector<Entry> a;
        for (int key : keys) a.push_back({key, static_cast<int>(a.size())});
        auto expected = a;
        auto less = [descending](const Entry& x, const Entry& y){
            return descending ? x.key > y.key : x.key < y.key;
        };
        std::stable_sort(expected.begin(), expected.end(), less);
        infill::sort(a.begin(), a.end(), less);
        if (a != expected) throw std::runtime_error("Sorted keys or equal-key order diverged");
    }
}

int main() {
    unsigned cases = 0;
    for (int n = 0; n <= 8; ++n) {
        std::vector<int> keys(n);
        std::iota(keys.begin(), keys.end(), 0);
        do { check(keys); ++cases; } while (std::next_permutation(keys.begin(), keys.end()));
        unsigned words = 1;
        for (int i = 0; i < n; ++i) words *= 3;
        for (unsigned word = 0; word < words; ++word) {
            auto code = word;
            for (auto& key : keys) { key = static_cast<int>(code % 3); code /= 3; }
            check(keys); ++cases;
        }
    }
    const auto lo = std::numeric_limits<int>::min(), hi = std::numeric_limits<int>::max();
    std::mt19937 rng(7117);
    for (int length : {1, 2, 30, 31, 32, 33, 34, 63, 64, 65, 256, 1024}) {
        std::vector<int> bounded{lo, hi};
        for (int i = 0; i < length; ++i) bounded.push_back(static_cast<int>(rng() % 7)-3);
        bounded.push_back(hi);
        bounded.push_back(lo);
        check(bounded); ++cases;
        for (int sample = 0; sample < 20; ++sample) {
            std::vector<int> random(length);
            for (auto& key : random) key = static_cast<int>(rng() % 23)-11;
            check(random); ++cases;
        }
    }
    std::vector<std::unique_ptr<Entry>> records;
    for (int k : {2, 8, 5, 2, 6, 8, 4})
        records.push_back(std::make_unique<Entry>(Entry{k, static_cast<int>(records.size())}));
    infill::sort(records.begin(), records.end(), [](const auto& x, const auto& y){ return x->key < y->key; });
    const std::array<int, 7> order{0, 3, 6, 2, 4, 1, 5};
    for (std::size_t i = 0; i < order.size(); ++i)
        if (!records[i] || records[i]->order != order[i]) throw std::runtime_error("Move-only test failed");
    std::cout << cases << " inputs matched stable sort in both directions; move-only records passed.\n";
}
