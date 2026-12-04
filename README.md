# Infill Sort

*A stable array sorting algorithm by Peter Nooteboom, PhD.*

**When several late records belong in the same gap, put them in order and make room once.**

A lab system can receive several results after the specimens were drawn. A phone can upload a morning's observations in the afternoon. When rebuilding a timeline from those records, the computer often already has most of them in order. Infill Sort is a stable array sorting algorithm for this situation. It discovers which consecutive records can travel together from their keys alone.

![Four late records, 8, 4, 7 and 3, all fit between 2 and 10. They are sorted together. Six already-filed records move aside once.](docs/infill-sort.gif)

## How it works

Start with the ordered records **2, 10, 13, 16, 19, 22, 25**. Next come **8, 4, 7, 3**.

1. **Find the gap.** The 8 belongs between 2 and 10.
2. **Hold those neighbors fixed.** Check 4, then 7, then 3. Each belongs in that same gap. The first record outside it ends the group.
3. **Order the group and insert it once.** The arrivals become **3, 4, 7, 8**. The six records starting at 10 move to the right. Continue scanning from the first unprocessed record.

The distinctive choice is **how the group ends**. An incoming sequence can rise, fall and rise again while keeping the same destination. If a 12 had arrived between the 4 and the 7, the first group would have ended at 4. The 7 would wait for a later step. Equal keys retain their arrival order. [Formal rule, proof and complexity](docs/algorithm.md)

## Why choose it?

Consider a group of *k* arrivals going in front of *d* already-filed records. Individual insertion shifts those *d* records *k* times each. Infill moves the group into place in one operation, so each earlier record changes position once. In the animation, that is **6 earlier-record relocations instead of 24**. Finding the gap and sorting the group cost time too. [Movement proof](docs/algorithm.md#how-much-movement-a-group-can-save)

| What your input looks like | What to try |
|---|---|
| A mostly ordered flat timeline with late clusters and no batch labels | Try Infill alongside ordinary insertion and rising-or-falling batching. Measure how often consecutive arrivals share a destination. |
| A sorted history plus a new batch whose starting index you already know | Sort that batch and merge it into the history. This won both runs of the hourly mobile replay. |
| Scattered updates or broadly shuffled records | Start with your standard stable sort. Repeated long shifts can give Infill quadratic time. |

## What happened on real records?

The C++ implementation in this repository was timed in two fresh processes. Each number below gives microseconds per complete stable sort. The timer included discovering the groups, ordering them and moving the records.

| Workload | Infill Sort | Ascending-only grouping | TimSort | quadsort |
|---|---:|---:|---:|---:|
| 359 out-of-order eICU lab timelines, 256 results each | **0.394 / 0.405** | 0.387 / 0.407 | 1.161 / 1.258 | 0.514 / 0.529 |
| 48 mobile upload histories, 128 observations each | **0.788 / 0.813** | 0.829 / 0.835 | 1.371 / 1.395 | 0.485 / 0.505 |
| 480 hourly mobile updates | **0.126 / 0.126** | 0.132 / 0.131 | 0.215 / 0.211 | 0.154 / 0.156 |

On the lab timelines, **323 of 359** had a group of at least two records that fit one gap. **51** had a group that needed internal sorting. Across the cohort, grouping reduced earlier-record relocations from **119,479 to 22,757**, about **81%**. Infill took about a third of TimSort's time. Ascending-only grouping and Infill traded first place across the two runs.

On complete mobile histories, quadsort won. On hourly updates, a merge given the batch boundary took **0.071 / 0.061 µs**. Grouping had a measurable benefit, and the available input information changed which method was fastest. [All nine methods, synthetic controls, input selection and reproduction](docs/benchmarks.md)

## Try it

```python
from infill_sort import infill_sort

records = [(2, "A"), (10, "B"), (8, "C"), (4, "D"), (7, "E"), (4, "F")]
infill_sort(records, key=lambda record: record[0])
# [(2, 'A'), (4, 'D'), (4, 'F'), (7, 'E'), (8, 'C'), (10, 'B')]
```

The Python reference sorts a list in place. The C++17 header accepts a random-access range and an optional comparator. Both preserve the input order of equal keys.

```cpp
#include "include/infill_sort.hpp"
#include <vector>

int main() {
    std::vector<int> values{2, 10, 8, 4, 7, 3};
    infill::sort(values.begin(), values.end());
}
```

Run the tests from the repository root with Python 3.11+ and a C++17 compiler.

```sh
python3 -B -m unittest discover -s tests -v
mkdir -p build
c++ -std=c++17 -O2 tests/test_infill.cpp -o build/test-infill
build/test-infill
```

## Citation and background

Peter Nooteboom describes what prompted Infill Sort and how it performed on patient timelines in the [author’s introduction](docs/announcement.md). [Software citation](CITATION.cff)

Riku Saikkonen described grouping unordered keys headed for one insertion point in a search tree in 2009. Infill Sort applies that idea to a stable array sort. [Saikkonen, §7.3, pp. 116–117](https://aaltodoc.aalto.fi/bitstreams/9a781757-4b1e-44e4-b8ef-460e11f2fc72/download#page=134) · [Benchmark dependencies and licenses](benchmarks/vendor/README.md)
