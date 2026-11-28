# experiments.py - timing experiments for baseline vs fasterAlgo, saves csv files + plots
#   part 1: scalability on random dna (time vs n)
#   part 2: alphabet size (2, 4, 8, 26 letters) at n = 40
#   part 3: random strings vs strings with a planted x+x+x, n = 40
#   part 4: strange strings (all one letter, periodic, blocks..) to look for bad cases
# needs matplotlib (pip install matplotlib)
import csv
import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from baseline import baseline
from fasterAlgo import faster

random.seed(2026)
TRIALS = 3
BLUE, ORANGE = "#257de0", "#f47230"


def random_string(n, alphabet):
    return "".join(random.choice(alphabet) for _ in range(n))


# x+x+x with random junk letters pushed in, so we know a long answer exists
def planted_string(n, alphabet):
    x = random_string(n // 4, alphabet)
    s = list(x * 3)
    while len(s) < n:
        s.insert(random.randint(0, len(s)), random.choice(alphabet))
    return "".join(s)


def timed(func, s, *args):
    start = time.perf_counter()
    x = func(s, *args)
    return time.perf_counter() - start, x


def mean(values):
    return sum(values) / len(values)


def style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.25)


# ---------- part 1: scalability ----------
scaling = []
for n in [10, 20, 30, 40, 50, 60]:
    for t in range(TRIALS):
        s = random_string(n, "acgt")
        tb, xb = timed(baseline, s)
        tf, xf = timed(faster, s)
        assert len(xb) == len(xf), s
        scaling.append([n, t, tb, tf, len(xb)])
for n in [80, 100, 120, 140]:
    for t in range(TRIALS):
        s = random_string(n, "acgt")
        tf, xf = timed(faster, s)
        scaling.append([n, t, None, tf, len(xf)])

with open("results_scaling.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["n", "trial", "t_baseline", "t_faster", "len_x"])
    w.writerows(scaling)

print("part 1: scalability")
print("   n   baseline(s)   faster(s)   speedup   avg len(x)")
ns_both = [10, 20, 30, 40, 50, 60]
ns_big = [80, 100, 120, 140]
avg_b, avg_f = {}, {}
for n in ns_both + ns_big:
    sel = [r for r in scaling if r[0] == n]
    avg_f[n] = mean([r[3] for r in sel])
    if sel[0][2] is not None:
        avg_b[n] = mean([r[2] for r in sel])
        print(f"{n:4d}   {avg_b[n]:10.3f}   {avg_f[n]:10.3f}   {avg_b[n] / avg_f[n]:6.1f}x   {mean([r[4] for r in sel]):8.1f}")
    else:
        print(f"{n:4d}           -   {avg_f[n]:10.3f}         -   {mean([r[4] for r in sel]):8.1f}")

fig, ax = plt.subplots(figsize=(6, 3.8))
ax.plot(ns_both, [avg_b[n] for n in ns_both], "o-", color=BLUE, lw=2, ms=6, label="baseline")
ax.plot(ns_both + ns_big, [avg_f[n] for n in ns_both + ns_big], "s-", color=ORANGE, lw=2, ms=6, label="fasterAlgo")
ax.set_yscale("log")
ax.set_xlabel("string length n")
ax.set_ylabel("time in seconds (log scale)")
ax.set_title("Running time vs string length (random dna, average of 3)", fontsize=10)
ax.legend(frameon=False)
style(ax)
fig.tight_layout()
fig.savefig("plot_time_vs_n.png", dpi=150)
plt.close(fig)

# ---------- part 2: alphabet size ----------
alphabets = {"2": "ab", "4": "acgt", "8": "abcdefgh", "26": "abcdefghijklmnopqrstuvwxyz"}
alpha_rows = []
for label, letters in alphabets.items():
    for t in range(TRIALS):
        s = random_string(40, letters)
        tb, xb = timed(baseline, s)
        st = {}
        tf, xf = timed(faster, s, st)
        assert len(xb) == len(xf), s
        alpha_rows.append([label, t, tb, tf, st["tables"], st["cells"], len(xb)])

with open("results_alphabet.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["alphabet_size", "trial", "t_baseline", "t_faster", "tables", "cells", "len_x"])
    w.writerows(alpha_rows)

print("\npart 2: alphabet size (n = 40)")
print("letters   baseline(s)   faster(s)   tables run   avg len(x)")
labels = list(alphabets)
a_b, a_f = [], []
for label in labels:
    sel = [r for r in alpha_rows if r[0] == label]
    a_b.append(mean([r[2] for r in sel]))
    a_f.append(mean([r[3] for r in sel]))
    print(f"{label:>7}   {a_b[-1]:10.3f}   {a_f[-1]:10.4f}   {mean([r[4] for r in sel]):10.1f}   {mean([r[6] for r in sel]):8.1f}")

fig, ax = plt.subplots(figsize=(6, 3.8))
pos = range(len(labels))
ax.bar([p - 0.2 for p in pos], a_b, 0.4, color=BLUE, label="baseline")
ax.bar([p + 0.2 for p in pos], a_f, 0.4, color=ORANGE, label="fasterAlgo")
ax.set_xticks(list(pos))
ax.set_xticklabels(labels)
ax.set_xlabel("alphabet size (n = 40)")
ax.set_ylabel("time in seconds")
ax.set_title("Effect of alphabet size on running time", fontsize=10)
ax.legend(frameon=False)
style(ax)
fig.tight_layout()
fig.savefig("plot_alphabet.png", dpi=150)
plt.close(fig)

# ---------- part 3: random vs planted ----------
planted_rows = []
for kind, make in [("random", random_string), ("planted", planted_string)]:
    for t in range(TRIALS):
        s = make(40, "acgt")
        tb, xb = timed(baseline, s)
        st = {}
        tf, xf = timed(faster, s, st)
        assert len(xb) == len(xf), s
        planted_rows.append([kind, t, tb, tf, st["tables"], st["cells"], len(xb)])

with open("results_planted.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["kind", "trial", "t_baseline", "t_faster", "tables", "cells", "len_x"])
    w.writerows(planted_rows)

print("\npart 3: random vs planted (n = 40, dna)")
print("   kind   baseline(s)   faster(s)   tables run   avg len(x)")
for kind in ["random", "planted"]:
    sel = [r for r in planted_rows if r[0] == kind]
    print(f"{kind:>7}   {mean([r[2] for r in sel]):10.3f}   {mean([r[3] for r in sel]):10.4f}   {mean([r[4] for r in sel]):10.1f}   {mean([r[6] for r in sel]):8.1f}")

# ---------- part 4: strange strings ----------
def blocks(n, k):
    size = n // k
    return "".join(chr(ord("a") + i) * size for i in range(k))


def strange(n):
    return [
        ("all a", "a" * n),
        ("ab repeated", ("ab" * n)[:n]),
        ("abc repeated", ("abc" * n)[:n]),
        ("3 blocks", blocks(n, 3)),
        ("random dna", random_string(n, "acgt")),
        ("random 26", random_string(n, "abcdefghijklmnopqrstuvwxyz")),
    ]


strange_rows = []
for n in [60, 90]:
    for name, s in strange(n):
        tf, xf = timed(faster, s, st := {})
        tb = None
        if n == 60:
            tb, xb = timed(baseline, s)
            assert len(xb) == len(xf), name
        strange_rows.append([n, name, tb, tf, st["tables"], st["cells"], len(xf)])

with open("results_strange.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["n", "string", "t_baseline", "t_faster", "tables", "cells", "len_x"])
    w.writerows(strange_rows)

print("\npart 4: strange strings")
print("  n   string         baseline(s)   faster(s)   tables run        cells   len(x)")
for r in strange_rows:
    tb = "-" if r[2] is None else f"{r[2]:.3f}"
    print(f"{r[0]:3d}   {r[1]:12s} {tb:>11}   {r[3]:9.4f}   {r[4]:10d}   {r[5]:10d}   {r[6]:5d}")

rows90 = [r for r in strange_rows if r[0] == 90]
fig, ax = plt.subplots(figsize=(6, 3.8))
names = [r[1] for r in rows90]
ax.barh(names, [r[5] for r in rows90], color=BLUE, height=0.6)
for i, r in enumerate(rows90):
    ax.text(r[5], i, f"  {r[5]:,}", va="center", fontsize=8)
ax.invert_yaxis()
ax.set_xlabel("3d table cells filled by fasterAlgo (n = 90)")
ax.set_title("Work done by fasterAlgo on different kinds of strings", fontsize=10)
ax.set_xlim(0, max(r[5] for r in rows90) * 1.2)
style(ax)
fig.tight_layout()
fig.savefig("plot_strange.png", dpi=150)
plt.close(fig)