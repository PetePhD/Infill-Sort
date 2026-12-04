"""Build deterministic synthetic fixtures and real timeline cohorts."""

import csv
import gzip
import hashlib
import random
from bisect import bisect_right
from collections import defaultdict
from typing import NamedTuple

from mobile import cases as mobile_cases


LAB_SHA = "e06852850abeb65211bc22ac43f17121ba41b14656fac862396449af84d8273a"
PATIENT_SHA = "15e1eb52169828e3cfff3b67132a087298de4d0365bbb31bb294f6043bffd474"


def table(path, digest):
    with path.open("rb") as raw:
        if hashlib.file_digest(raw, "sha256").hexdigest() != digest:
            raise ValueError(f"{path.name} differs from the eICU Demo 2.0.1 source used here")
    with gzip.open(path, "rt") as stream:
        yield from csv.DictReader(stream)


def lab_cases(lab, patients):
    people = {int(r["patientunitstayid"]): r["uniquepid"] for r in table(patients, PATIENT_SHA)}
    units = defaultdict(list)
    for r in table(lab, LAB_SHA):
        if r["labresultrevisedoffset"] and r["labresultoffset"]:
            units[int(r["patientunitstayid"])].append((int(r["labresultrevisedoffset"]), int(r["labresultoffset"])))
    eligible = defaultdict(list)
    for unit, records in sorted(units.items()):
        if len(records) >= 256:
            eligible[people[unit]].append(unit)
    rng = random.Random(712791 + 256)
    for person in sorted(eligible):
        unit = rng.choice(eligible[person])
        records = sorted(units[unit], key=lambda r: r[0])
        start = random.Random(591911 * unit + 256).randrange(len(records) - 255)
        sample = [r[1] for r in records[start:start + 256]]
        if any(a > b for a, b in zip(sample, sample[1:])):
            yield "lab_disordered", -1, sample


def synthetic_cases():
    rng = random.Random(481516)
    for _ in range(32):
        keys = sorted(rng.randrange(512) for _ in range(1024))
        yield "sorted", -1, keys
        yield "reverse", -1, keys[::-1]
        shuffled = keys.copy()
        rng.shuffle(shuffled)
        yield "random", -1, shuffled
        late = sorted(range(1024), key=lambda i: i + (rng.randrange(2, 65) if rng.random() < .03 else 0))
        yield "sparse_late", -1, [keys[i] for i in late]
        base = [32 * i for i in range(512)]
        tail = []
        for i in rng.sample(range(16, 511), 16):
            group = list(range(base[i] + 1, base[i] + 9))
            rng.shuffle(group)
            tail.extend(group)
        yield "clustered_tail", len(base), base + tail
        rng.shuffle(tail)
        yield "scattered_tail", len(base), base + tail
    yield "adversarial_gaps", 512, list(range(0, 1024, 2)) + list(range(1, 1024, 2))


class Profile(NamedTuple):
    multi: int
    scrambled: int
    interior: int
    group_shifts: int
    single_shifts: int


def group_profile(keys):
    # Independent oracle: compute each candidate's insertion rank in the
    # unchanged prefix, instead of comparing it with the two gap neighbors.
    a = list(keys)
    first = 1
    multi = scrambled = interior = group_shifts = single_shifts = 0
    while first < len(a):
        if a[first - 1] <= a[first]:
            first += 1
            continue
        gap = bisect_right(a, a[first], 0, first)
        end = first + 1
        while end < len(a) and bisect_right(a, a[end], 0, first) == gap:
            end += 1
        group = a[first:end]
        ordered = sorted(group)
        multi += len(group) > 1
        scrambled += group != ordered
        interior += gap > 0 and group != ordered
        group_shifts += first - gap
        single_shifts += len(group) * (first - gap)
        a[gap:end] = ordered + a[gap:first]
        first = end
    if a != sorted(keys):
        raise AssertionError("Independent group calculation failed")
    return Profile(multi, scrambled, interior, group_shifts, single_shifts)
