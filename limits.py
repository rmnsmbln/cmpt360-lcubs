# limits.py - how big a string can each algorithm handle?
#   part 1: largest n solved within a time budget (one random dna string per n, fixed seed)
#   part 2: peak memory of the full 3d table vs the 2 layers
# change TIME_LIMIT if you want a different budget
import random
import time
import tracemalloc
from baseline import baseline
from fasterAlgo import faster

TIME_LIMIT = 20.0        # seconds
random.seed(360)


def random_string(n):
    return "".join(random.choice("acgt") for _ in range(n))


def timed(func, s):
    start = time.perf_counter()
    func(s)
    return time.perf_counter() - start


# part 1: grow n until one run goes over the limit
print(f"part 1: largest n finished within {TIME_LIMIT:.0f} seconds (1 random dna string per n)")
for name, func, start, step in [("baseline", baseline, 60, 10), ("fasterAlgo", faster, 100, 20)]:
    n = start
    last_ok = None
    while True:
        t = timed(func, random_string(n))
        print(f"  {name:10s} n = {n:4d}   {t:7.2f} s")
        if t > TIME_LIMIT:
            break
        last_ok = n
        n += step
    print(f"  -> {name}: largest n inside the limit = {last_ok}\n")

# part 2: memory of the table itself. the full table (baseline) vs 2 layers (fasterAlgo)
# on 3 random pieces of the same length m (m = n / 3 for a balanced cut)
from baseline import lcs3
from fasterAlgo import lcs3_len_rolling

print("part 2: peak memory of one 3-way table, 3 pieces of length m (MB)")
for m in (20, 40, 60):
    a, b, c = random_string(m), random_string(m), random_string(m)
    row = []
    for name, func in [("full table", lcs3), ("2 layers", lcs3_len_rolling)]:
        tracemalloc.start()
        func(a, b, c)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        row.append(f"{name} {peak / 1e6:.3f}")
    print(f"  m = {m:3d}:   " + "   ".join(row))