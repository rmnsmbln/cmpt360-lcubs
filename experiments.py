# experiments.py - part 1: scalability, how the running time grows with the string length n
# random dna strings, 3 trials per size, baseline vs fasterAlgo (same strings for both)
# also checks both give the same answer length every time
import csv
import random
import time
from baseline import baseline
from fasterAlgo import faster

random.seed(2026)
TRIALS = 3


def random_string(n, alphabet):
    return "".join(random.choice(alphabet) for _ in range(n))


def timed(func, s):
    start = time.perf_counter()
    x = func(s)
    return time.perf_counter() - start, x


rows = []

# both algorithms (baseline gets too slow after n = 60)
for n in [10, 20, 30, 40, 50, 60]:
    for t in range(TRIALS):
        s = random_string(n, "acgt")
        tb, xb = timed(baseline, s)
        tf, xf = timed(faster, s)
        assert len(xb) == len(xf), s
        rows.append([n, t, tb, tf, len(xb)])

# only fasterAlgo, bigger strings
for n in [80, 100, 120, 140]:
    for t in range(TRIALS):
        s = random_string(n, "acgt")
        tf, xf = timed(faster, s)
        rows.append([n, t, None, tf, len(xf)])

with open("results_scaling.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["n", "trial", "t_baseline", "t_faster", "len_x"])
    w.writerows(rows)

print("   n   baseline(s)   faster(s)   speedup   avg len(x)")
for n in sorted({r[0] for r in rows}):
    sel = [r for r in rows if r[0] == n]
    tf = sum(r[3] for r in sel) / len(sel)
    length = sum(r[4] for r in sel) / len(sel)
    if sel[0][2] is None:
        print(f"{n:4d}           -   {tf:10.3f}         -   {length:8.1f}")
    else:
        tb = sum(r[2] for r in sel) / len(sel)
        print(f"{n:4d}   {tb:10.3f}   {tf:10.3f}   {tb / tf:6.1f}x   {length:8.1f}")