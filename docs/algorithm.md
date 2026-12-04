# The Infill Sort rule

*By Peter Nooteboom, PhD*

The input is a finite array of records. Their keys admit a strict weak order, so equivalent keys can represent distinct records with the same timestamp or priority. The output must preserve both the records and the original order within each equivalence class.

## Selecting a group

Let `i` be the first position whose key is smaller than its predecessor's. The prefix `a[0:i]` is sorted. The **stable insertion rank** of a key is the number of prefix records less than or equivalent to it. Infill takes the longest consecutive group starting at `i` whose members have the same stable insertion rank in that fixed prefix.

One search finds the rank `p` of the first late key. For the rest of the group, the two adjacent keys determine membership. A candidate must be at least `a[p-1]` when that neighbor exists, and strictly below `a[p]`. Because `i` is a descent, an upper neighbor always exists. Stop at the first outsider, even if a later arrival would fit.

```text
i = 1
while i < length(a):
    if a[i-1] <= a[i]:
        i = i + 1
        continue
    p = upper_bound(a[0:i], a[i])           # position after existing equals
    j = i + 1
    while j < length(a) and a[j] < a[p] and (p == 0 or a[p-1] <= a[j]):
        j = j + 1
    stably order a[i:j] if it has a descent
    rotate a[p:i] followed by a[i:j] into a[i:j] followed by a[p:i]
    i = j
```

The Python and C++ implementations find the insertion rank by scanning left from the descent, which makes short displacements cheap. The C++ version uses insertion sort inside a scrambled group of up to 32 and `std::stable_sort` for longer ones. The Python version uses its list sort on the scrambled group. [Python implementation](../infill_sort.py) · [C++ implementation](../include/infill_sort.hpp)

## Correctness, termination and stability

**Invariant.** Before testing position `i`, the prefix ending just before it is a stable sorted permutation of the first `i` input records. The remaining suffix is still in input order. A prefix of length one satisfies this for every nonempty input. Empty and singleton inputs finish immediately.

**Ordered neighbor.** If the next key is at least its predecessor, appending that record extends the invariant by one. A new equal follows every old equal.

**Group insertion.** Write the prefix as `A B`, cut at rank `p`, and the selected group as `Q`. Every key in `A` is less than or equivalent to every key in `Q`. Every key in `B` is strictly greater than every key in `Q`. Therefore `A stable_sort(Q) B` is ordered. The splice preserves the order within `A` and `B`. Old keys equal to a group member are in `A`, so their order relative to new equals is preserved. Stable internal sorting handles ties within `Q`. No operation touches the suffix after `Q`.

**Progress.** The first late record belongs to the gap that its own rank defines. The group therefore contains at least one record. Every iteration extends the prefix, and its length is bounded by the array length. The final invariant proves sortedness, permutation preservation, stability and termination.

## How much movement a group can save

Let *k* be the number of group members and *d* the length of `B`, the old records from the insertion point to the end of the prefix. Each of the *k* arrivals must precede all *d* members of `B`. When the arrivals are inserted one at a time, each insertion moves all *d* old records one position right. A single group insertion changes the position of each of those *d* records once. The exact saving in these **logical relocations of already-filed records** is therefore **(k − 1)d**.

Both methods end this group with the same stable sequence. The calculation can therefore be summed over all groups, using the current prefix at each step. Sorting the arrivals, finding their destination, byte copies, swaps and physical writes are separate costs. The tests independently replay single insertions and track which earlier record identities actually changed position. [Independent movement test](../tests/test_infill_sort.py) · [Measured counts by workload](../benchmarks/results/cohorts.csv)

## Complexity

Assume constant-time key comparisons and record moves. Let group *j* have size *kⱼ*, displace *dⱼ* earlier records and spend *sⱼ* time ordering its contents. The full scan, gap membership checks and movement take **O(n + Σdⱼ + Σsⱼ)** time. The groups are disjoint, so their sizes sum to at most *n*. The implementations use **O(n)** auxiliary space in the worst case. Python allocates slices. The C++ implementation can allocate temporary storage while ordering a large group.

- An already sorted input takes **Θ(n)** time and moves zero records.
- With one out-of-place group, the cost is **O(n + d + s)**. A scrambled group can still be expensive to order.
- The worst case is **Θ(n²)**. For a lower bound, start with `0, 2, …, 2m−2` and append `1, 3, …, 2m−1`. Every odd key that needs insertion has a different destination. The prefix relocations total `(m−1) + (m−2) + … + 1`. For the upper bound there are at most *n* group operations of at most linear search and movement apiece. Stable sorting of the disjoint groups also fits within the quadratic bound. This construction appears in the benchmarks as `adversarial_gaps`.
