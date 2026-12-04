# Performance and reproducibility

*By Peter Nooteboom, PhD*

This study compares the C++17 implementation of Infill Sort with eight alternatives. How often do consecutive arrivals in a real dataset belong in the same gap? Does the saving survive the cost of discovering and ordering them?

## Results on real timestamps

The entries are **microseconds per completed stable sort**, reported as process 1 / process 2. Each process measured the same inputs in a different randomized order. A dash means the input supplies no history/update boundary to that method.

| Method | Lab timelines | Full mobile histories | Hourly mobile updates |
|---|---:|---:|---:|
| **Infill Sort** | **0.394 / 0.405** | **0.788 / 0.813** | **0.126 / 0.126** |
| Ascending-only gap grouping | 0.387 / 0.407 | 0.829 / 0.835 | 0.132 / 0.131 |
| Rising-or-falling gap grouping | 0.403 / 0.413 | 0.666 / 0.691 | 0.120 / 0.121 |
| Individual insertion | 0.517 / 0.515 | 0.799 / 0.795 | 0.126 / 0.126 |
| TimSort | 1.161 / 1.258 | 1.371 / 1.395 | 0.215 / 0.211 |
| quadsort | 0.514 / 0.529 | 0.485 / 0.505 | 0.154 / 0.156 |
| C++ standard stable sort | 1.097 / 1.241 | 0.559 / 0.572 | 0.609 / 0.611 |
| C++ standard sort with original-position tie-break | 1.416 / 1.428 | 0.983 / 1.006 | 0.371 / 0.377 |
| Sort and merge with known batch boundary | — | — | 0.071 / 0.061 |

**Lab timelines.** Infill took 32–34% of TimSort's time and about 77% of quadsort's time. The ascending-only control led the first run by 0.007 µs. Infill led the second by 0.002 µs. Both were much closer to each other than to TimSort.

**Mobile observations.** Scrambled groups appeared inside 33 of the 48 complete histories. Infill beat ascending-only grouping in both runs, while the rising-or-falling control and quadsort ran faster. On hourly updates, 289 of 480 combined arrays were already ordered. Knowing where the new records started gave the sort-and-merge control the lowest times.

### What moved

For each group the independent analyzer counted the earlier records whose positions changed. A group of size *k* displacing *d* old records counts as *d* grouped relocations versus *kd* individual relocations. The movement measure excludes the group members, temporary storage, and machine-level writes. Percentage savings are calculated on the totals across each cohort. [Movement proof](algorithm.md#how-much-movement-a-group-can-save)

| Workload | Cases | Cases with a group of ≥2 | Cases with a scrambled group | Grouped relocations | Individual relocations | Saved |
|---|---:|---:|---:|---:|---:|---:|
| Lab timelines | 359 | 323 | 51 | 22,757 | 119,479 | 81.0% |
| Full mobile histories | 48 | 39 | 33 | 5,092 | 16,631 | 69.4% |
| Hourly mobile updates | 480 | 105 | 67 | 6,415 | 26,708 | 76.0% |

For the hourly row, a qualifying group can be part of the update. The entire hour's batch need not share one destination. The three cohorts measure different tasks. The mobile histories and subsequent hourly replays draw on the same observer-periods.

### How the cohorts were selected

- **eICU Demo 2.0.1.** Group lab rows by ICU stay and read them by revision-entry offset, keeping file order for ties. The sort key is specimen-draw offset. Select one eligible stay per person and one contiguous 256-result window using fixed seeds. Of 454 eligible people, 359 windows contain a draw-time inversion and enter the lab benchmark. The replay uses recorded database times. [Lab data dictionary](https://eicu.mit.edu/eicutables/lab/) · [Johnson, Pollard, Badawi and Raffa, eICU Collaborative Research Database Demo](https://physionet.org/content/eicu-crd-demo/2.0.1/)
- **iNaturalist mobile histories.** Select Android and classic iOS observers from public observation-ID ranges beginning at 200, 250 and 300 million. The three seed samples selected 128 observer-periods. Of these, 48 histories from 47 observers contained at least 128 observations with usable times. Replay each person's first 128 records in upload order, using observation ID to break ties, then sort by observation time. Frequent contributors are overrepresented. Upload times do not establish whether the phone was offline. [iNaturalist observation fields](https://help.inaturalist.org/en/support/solutions/articles/151000197664-inaturalist-app-the-observation-details-screen) · [iNaturalist app and search parameters](https://help.inaturalist.org/en/support/solutions/articles/151000170738-how-to-use-inaturalist-search-urls)
- **Hourly update replay.** Initialize each history from those first 128 observations. Replay the remaining observations in upload order, grouped by UTC hour. Time only complete, nonempty hours strictly between the first and final hour. After each update, the ordered result becomes the next history. This yielded 480 timed updates from 41 observers; the 2,109 arrivals were real uploads. The hourly batching is a simulated consumer schedule. [Replay logic](../benchmarks/mobile.py)

## Controlled workloads

The paired tail experiment holds the history and incoming keys fixed. Each of 32 lists starts with 512 evenly spaced keys and receives 16 groups of eight new keys. One order keeps the eight keys for each destination together and scrambled. The other shuffles all 128 arrivals across destinations. Grouping reduced earlier-record relocations by **87.5%** in the first order and **2.7%** in the second.

| Synthetic workload | Infill Sort | Ascending-only grouping | TimSort | quadsort |
|---|---:|---:|---:|---:|
| 16 scrambled groups sharing gaps | 4.891 / 5.230 | 20.467 / 28.257 | 4.188 / 4.150 | 1.499 / 1.540 |
| Same keys scattered across gaps | 19.067 / 27.798 | 18.273 / 23.632 | 4.848 / 4.942 | 1.581 / 1.641 |
| Sparse late records | 1.462 / 1.467 | 1.383 / 1.399 | 4.766 / 4.799 | 2.875 / 2.868 |
| Already ordered | 0.463 / 0.460 | 0.464 / 0.462 | 0.670 / 0.658 | 0.368 / 0.385 |
| Reverse order with ties | 23.188 / 27.245 | 254.992 / 346.061 | 18.689 / 19.628 | 5.327 / 5.317 |
| Shuffled with ties | 253.323 / 137.792 | 154.983 / 160.982 | 42.009 / 42.524 | 10.564 / 10.693 |
| Even prefix followed by odd keys | 74.233 / 83.660 | 65.172 / 84.591 | 1.676 / 1.677 | 2.042 / 2.036 |

The five non-tail families use 1,024 keys per input. The even/odd construction is one deterministic case and yields only singleton insertions. It displaces 130,816 earlier records under either insertion policy. The large between-process spread on shuffled inputs is retained in the table. [Input generators](../benchmarks/inputs.py) · [Complete timings for all methods](../benchmarks/results/summary.csv)

## What the timer measured

- All methods sort the same eight-byte records containing a signed 32-bit key and an original-position tag. Per-window key ranks preserve the exact order and ties of the source timestamps. Every warm-up and measured output was checked for the complete stable sequence of record identities.
- Two sequential single-threaded C++ processes ran on macOS arm64 with Apple clang 21 and `-O3`. Each process ran one warm-up epoch followed by nine measured epochs. Family, case and method orders were shuffled. Each case received equal weight within its family. Small families were repeated uniformly until at least 64 sorts entered each epoch.
- The timer processes up to 16 fresh input copies at a time and includes comparisons, discovery, sorting, movement and internal allocations. Input copies, loading and validation are outside the timer. Each cell is the median of nine per-epoch mean times. **211,248 timed sorts** passed full validation. Repeated sorts are timing replications of the listed cases. The two processes use the same machine and samples.
- Infill, ascending-only, rising-or-falling and singleton insertion share the same leftward search and splice routine. The rising-or-falling control reverses a strictly descending group, preserving ties. The ordinary C++ sort compares the original position on equal keys. The boundary-aware control first sorts a disordered tail and then skips, rotates or merges as appropriate. Every other method receives just the flat array.
- These results measure small records already in memory. A production application may spend more time fetching records, parsing messages or deriving keys than reordering them. Cohort spread, payload sizes and cache behavior can change a ranking. [Native harness](../benchmarks/bench.cpp) · [Per-epoch results](../benchmarks/results/epochs.csv) · [Environment](../benchmarks/results/environment.json)

## Reproduce

Python 3.11+, a C11 compiler and a C++17 compiler are sufficient. The native baseline sources and their licenses are included. Run from the repository root.

```sh
python3 -B benchmarks/run.py --output results/synthetic
```

To include eICU, obtain the two compressed files named `lab.csv.gz` and `patient.csv.gz` from the versioned dataset and keep them together locally. The loader checks both SHA-256 digests. To include iNaturalist, populate a local metadata cache once. The API allows observations to be edited or removed, so later samples can differ. [eICU Demo 2.0.1 files and data license](https://physionet.org/content/eicu-crd-demo/2.0.1/#files-panel)

```sh
python3 -B benchmarks/mobile.py .cache/mobile
python3 -B benchmarks/run.py --lab .cache/eicu/lab.csv.gz --patients .cache/eicu/patient.csv.gz --mobile-cache .cache/mobile --output results/full
```

Either real source can be supplied independently. Compare the per-family input hashes and counts in your `cohorts.csv` with the recorded file before comparing times. The repository includes aggregated results and input fingerprints. Raw patient rows, observer IDs and timestamp sequences stay in the local input cache. [Recorded cohorts and checksums](../benchmarks/results/cohorts.csv) · [Benchmark driver](../benchmarks/run.py)

## Correctness tests

The Python reference matches the built-in stable sort on every permutation and every three-symbol word through length eight, **56,075 enumerated cases**. A separate four-symbol test through length six checks the actual sequence of splice boundaries and independently replays the individual record moves. C++ checks **56,327 inputs** in both ascending and descending order, plus move-only records. The cases cover the packet-size threshold, integer extremes, duplicates, front insertions and outsiders that tie the upper boundary. [Python tests](../tests/test_infill_sort.py) · [C++ tests](../tests/test_infill.cpp)
