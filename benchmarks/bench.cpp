#include "../include/infill_sort.hpp"
#include "vendor/timsort/timsort.hpp"
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

extern "C" void quad_records(void*, std::size_t);
struct Record {
    std::int32_t key;
    std::uint32_t id;
    bool operator==(const Record& b) const { return key == b.key && id == b.id; }
};
static_assert(sizeof(Record) == 8 && offsetof(Record, id) == 4);
using Data = std::vector<Record>;
using It = Data::iterator;
struct Less { bool operator()(const Record& a, const Record& b) const { return a.key < b.key; } };
struct Case { int split; Data input, expected; };

enum class Group { Single, Ascending, Monotone };
template<Group policy>
void control(Data& a, int) {
    Less less;
    auto gather = [](It first, It gap, It late, It last, Less cmp) {
        auto end = late + 1;
        if constexpr (policy == Group::Single) return end;
        if constexpr (policy == Group::Monotone) {
            if (end != last && cmp(*end, *late)) {
                while (end != last && cmp(*end, *(end-1)) &&
                       (gap == first || !cmp(*end, *(gap-1)))) ++end;
                std::reverse(late, end);  // Strict descent preserves the order of ties.
                return end;
            }
        }
        while (end != last && !cmp(*end, *(end-1)) && cmp(*end, *gap)) ++end;
        return end;
    };
    infill::detail::insert_groups(a.begin(), a.end(), less, gather);
}

void known_tail_merge(Data& a, int split) {
    const auto mid = a.begin() + split;
    Less less;
    if (!std::is_sorted(mid, a.end(), less)) std::stable_sort(mid, a.end(), less);
    if (mid == a.begin() || mid == a.end() || !less(*mid, *(mid-1))) return;
    const auto gap = std::upper_bound(a.begin(), mid, *mid, less);
    if (less(a.back(), *gap)) std::rotate(gap, mid, a.end());
    else std::inplace_merge(gap, mid, a.end(), less);
}

struct Method { const char* name; void (*run)(Data&, int); bool needs_boundary = false; };
const std::vector<Method> methods {
    {"infill", [](Data& a, int){ infill::sort(a.begin(), a.end(), Less{}); }},
    {"ascending_gap", control<Group::Ascending>}, {"monotone_gap", control<Group::Monotone>},
    {"insertion", control<Group::Single>},
    {"timsort", [](Data& a, int){ gfx::timsort(a.begin(), a.end(), Less{}); }},
    {"quadsort", [](Data& a, int){ quad_records(a.data(), a.size()); }},
    {"std_stable", [](Data& a, int){ std::stable_sort(a.begin(), a.end(), Less{}); }},
    {"std_sort_tagged", [](Data& a, int){
        std::sort(a.begin(), a.end(), [](const auto& x, const auto& y){
            return x.key != y.key ? x.key < y.key : x.id < y.id;
        });
    }},
    {"known_tail_merge", known_tail_merge, true}
};

std::map<std::string, std::vector<Case>> read_inputs(const char* path) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("Could not open benchmark cases");
    std::map<std::string, std::vector<Case>> groups;
    std::string family;
    int split, n;
    while (input >> family >> split >> n) {
        if (n <= 0 || split < -1 || split > n) throw std::runtime_error("Invalid case dimensions");
        Case c{split, {}, {}};
        for (int i = 0; i < n; ++i) {
            std::int32_t key;
            if (!(input >> key)) throw std::runtime_error("Truncated case");
            c.input.push_back({key, static_cast<std::uint32_t>(i)});
        }
        if (split >= 0 && !std::is_sorted(c.input.begin(), c.input.begin()+split, Less{}))
            throw std::runtime_error("A supplied history must be ordered");
        c.expected = c.input;
        std::stable_sort(c.expected.begin(), c.expected.end(), Less{});
        groups[family].push_back(std::move(c));
    }
    if (!input.eof() || groups.empty()) throw std::runtime_error("Invalid benchmark file");
    return groups;
}

int main(int argc, char** argv) {
    if (argc != 4) { std::cerr << "Usage: bench CASES SEED EPOCHS\n"; return 2; }
    const auto groups = read_inputs(argv[1]);
    std::mt19937 rng(static_cast<unsigned>(std::stoul(argv[2])));
    const int epochs = std::stoi(argv[3]);
    using Clock = std::chrono::steady_clock;
    std::vector<std::string> families;
    for (const auto& entry : groups) families.push_back(entry.first);
    std::cout << "epoch,family,method,sorts,us_per_sort\n" << std::fixed << std::setprecision(6);
    for (int epoch = 0; epoch <= epochs; ++epoch) {
        std::shuffle(families.begin(), families.end(), rng);
        for (const auto& family : families) {
            const auto& cases = groups.at(family);
            std::vector<std::size_t> order;
            do {
                for (std::size_t i = 0; i < cases.size(); ++i) order.push_back(i);
            } while (order.size() < 64);
            std::shuffle(order.begin(), order.end(), rng);
            auto shuffled_methods = methods;
            std::shuffle(shuffled_methods.begin(), shuffled_methods.end(), rng);
            for (const auto& method : shuffled_methods) {
                if (method.needs_boundary && cases.front().split < 0) continue;
                double microseconds = 0;
                for (std::size_t b = 0; b < order.size(); b += 16) {
                    const auto count = std::min<std::size_t>(16, order.size()-b);
                    std::vector<Data> copies;
                    copies.reserve(count);
                    for (std::size_t j = 0; j < count; ++j) copies.push_back(cases[order[b+j]].input);
                    const auto start = Clock::now();
                    for (std::size_t j = 0; j < count; ++j) method.run(copies[j], cases[order[b+j]].split);
                    microseconds += std::chrono::duration<double, std::micro>(Clock::now()-start).count();
                    for (std::size_t j = 0; j < count; ++j)
                        if (copies[j] != cases[order[b+j]].expected)
                            throw std::runtime_error(family + " failed stable validation for " + method.name);
                }
                if (epoch) std::cout << epoch << ',' << family << ',' << method.name << ',' << order.size()
                                     << ',' << microseconds/order.size() << '\n';
            }
        }
    }
}
