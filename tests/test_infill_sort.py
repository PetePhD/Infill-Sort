from itertools import chain, permutations, product
from bisect import bisect_right
from operator import itemgetter
from pathlib import Path
import sys
import unittest

from infill_sort import infill_sort

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks"))
from inputs import group_profile


class InfillSortTests(unittest.TestCase):
    def test_gap_includes_lower_ties_and_stops_at_first_upper_tie(self):
        class TraceList(list):
            def __setitem__(self, index, value):
                moves.append((index.start, index.stop))
                super().__setitem__(index, value)

        moves = []
        records = TraceList(zip([2, 8, 5, 2, 6, 8, 4], "abcdefg"))
        expected = sorted(records, key=itemgetter(0))
        infill_sort(records, key=itemgetter(0))
        self.assertEqual(moves, [(1, 5), (2, 7)])
        self.assertEqual(records, expected)

    def test_stability_on_small_inputs(self):
        by_key = itemgetter(0)
        for length in range(9):
            for keys in chain(permutations(range(length)), product(range(3), repeat=length)):
                records = list(zip(keys, range(length)))
                expected = sorted(records, key=by_key)
                infill_sort(records, key=by_key)
                self.assertEqual(records, expected, keys)

    def test_long_front_group_and_exclusive_upper_bound(self):
        records = ["z"] + list("cba" * 35) + ["z", "a"]
        expected = sorted(records)
        self.assertIsNone(infill_sort(records))
        self.assertEqual(records, expected)

    def test_group_boundaries_and_shift_counts_by_individual_replay(self):
        for length in range(7):
            for keys in product(range(4), repeat=length):
                writes = []

                class Traced(list):
                    def __setitem__(self, sl, values):
                        writes.append((sl.start, sl.stop))
                        super().__setitem__(sl, values)

                actual = Traced(keys)
                infill_sort(actual)
                filed = []
                start = 0
                expected_writes = []
                bulk_moves = individual_moves = 0
                while start < len(keys):
                    gap = bisect_right([key for key, _ in filed], keys[start])
                    if gap == len(filed):
                        filed.append((keys[start], start))
                        start += 1
                        continue
                    prior = [key for key, _ in filed]
                    end = start + 1
                    while end < len(keys) and bisect_right(prior, keys[end]) == gap:
                        end += 1
                    expected_writes.append((gap, end))
                    moved = set()
                    for pos in range(start, end):
                        dest = bisect_right([key for key, _ in filed], keys[pos])
                        old_ids = [origin for _, origin in filed[dest:] if origin < start]
                        individual_moves += len(old_ids)
                        moved.update(old_ids)
                        filed.insert(dest, (keys[pos], pos))
                    bulk_moves += len(moved)
                    start = end
                self.assertEqual(writes, expected_writes, keys)
                profile = group_profile(keys)
                self.assertEqual((profile.group_shifts, profile.single_shifts),
                                 (bulk_moves, individual_moves), keys)
