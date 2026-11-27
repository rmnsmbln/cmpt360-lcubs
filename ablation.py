# ablation.py - turns the tricks on one at a time and counts the work, to see which ones
# really help. "cells" = how many entries of the 3d table get filled (same on any computer)
# every version must give the same answer lengths as fasterAlgo, that is checked at the end
import csv
import random
import time
from collections import Counter
from baseline import lcs3
from fasterAlgo import faster, lcs2_len


def run(s, trim=False, minb=False, order=False, counts=False, pair=False):
    n = len(s)
    first = {}
    for k, ch in enumerate(s):
        first.setdefault(ch, k)

    pairs = [(i, j) for i in range(1, n - 1) for j in range(i + 1, n)]
    if order:
        pairs.sort(key=lambda p: max(p[0], p[1] - p[0], n - p[1]))

    best = 0
    tables = 0
    cells = 0
    for i, j in pairs:
        if s[i] != s[j]:
            continue                                   # cut trick is always on
        start = 0
        if trim:
            start = first[s[i]]
            if start >= i:
                continue
        a, b, c = s[start:i], s[i:j], s[j:]
        if minb and min(len(a), len(b), len(c)) <= best:
            continue
        if counts:
            ca, cb, cc = Counter(a), Counter(b), Counter(c)
            if sum(min(ca[k], cb[k], cc[k]) for k in ca) <= best:
                continue
        if pair and lcs2_len(b, c) <= best:
            continue
        length, _ = lcs3(a, b, c)
        tables += 1
        cells += len(a) * len(b) * len(c)
        best = max(best, length)
    return best, tables, cells


versions = [
    ("v1 cut trick", dict()),
    ("v2 + trim piece a", dict(trim=True)),
    ("v3 + length bound, balanced order", dict(trim=True, minb=True, order=True)),
    ("v4a + letter count bound", dict(trim=True, minb=True, order=True, counts=True)),
    ("v4b + 2-string lcs bound", dict(trim=True, minb=True, order=True, counts=True, pair=True)),
]

random.seed(7)
rows = []
for n in (40, 60):
    strings = ["".join(random.choice("acgt") for _ in range(n)) for _ in range(5)]
    want = [len(faster(s)) for s in strings]
    print("n =", n, "(average of 5 random dna strings)")
    for name, flags in versions:
        t = time.perf_counter()
        res = [run(s, **flags) for s in strings]
        secs = (time.perf_counter() - t) / 5
        assert [r[0] for r in res] == want, name           # same answers as fasterAlgo
        tables = sum(r[1] for r in res) / 5
        cells = sum(r[2] for r in res) / 5
        print(f"  {name:36s} tables {tables:7.1f}   cells {cells:10.0f}   time {secs:.3f}s")
        rows.append([n, name, tables, cells, secs])

with open("ablation.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["n", "version", "tables_run", "cells", "seconds"])
    w.writerows(rows)