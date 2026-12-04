#pragma once

#include <algorithm>
#include <functional>
#include <iterator>
#include <utility>

namespace infill {
namespace detail {

template<class It, class Compare>
void order_group(It first, It last, Compare& less) {
    if (last - first > 32) {
        std::stable_sort(first, last, less);
        return;
    }
    for (auto it = first + 1; it != last; ++it) {
        auto dest = it;
        while (dest != first && less(*it, *(dest - 1))) --dest;
        if (dest != it) {
            typename std::iterator_traits<It>::value_type value(std::move(*it));
            std::move_backward(dest, it, it + 1);
            *dest = std::move(value);
        }
    }
}

// The keys at gap and (when present) gap - 1 stay fixed during this scan.
template<class It, class Compare>
It gather_infill(It first, It gap, It late, It last, Compare& less) {
    auto end = late + 1;
    bool ordered = true;
    while (end != last && less(*end, *gap)
           && (gap == first || !less(*end, *(gap - 1)))) {
        if (ordered && less(*end, *(end - 1))) ordered = false;
        ++end;
    }
    if (!ordered) order_group(late, end, less);
    return end;
}

template<class It, class Compare, class Gather>
void insert_groups(It first, It last, Compare& less, Gather gather) {
    if (first == last) return;
    auto late = first + 1;
    while (late != last) {
        if (!less(*late, *(late - 1))) {
            ++late;
            continue;
        }
        auto gap = late - 1;
        while (gap != first && less(*late, *(gap - 1))) --gap;
        const auto end = gather(first, gap, late, last, less);
        if (end == late + 1) {
            typename std::iterator_traits<It>::value_type value(std::move(*late));
            std::move_backward(gap, late, end);
            *gap = std::move(value);
        } else {
            std::rotate(gap, late, end);
        }
        late = end;
    }
}

}  // namespace detail

// Stably sort a random-access range. Compare must define a strict weak order.
template<class It, class Compare = std::less<>>
void sort(It first, It last, Compare less = {}) {
    detail::insert_groups(first, last, less, detail::gather_infill<It, Compare>);
}

}  // namespace infill
