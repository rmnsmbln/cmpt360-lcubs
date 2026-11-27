# test_correct.py - checks baseline and faster against a slow but obviously correct brute force
import random
from itertools import combinations
from baseline import baseline
from fasterAlgo import faster


# is x a subsequence of s? (the "in it" trick keeps moving forward through s)
def is_subseq(x, s):
    it = iter(s)
    return all(ch in it for ch in x)


# tries every subsequence x of s, longest first, only ok for small strings
def brute(s):
    for length in range(len(s) // 3, 0, -1):
        for idx in combinations(range(len(s)), length):
            x = "".join(s[k] for k in idx)
            if is_subseq(x * 3, s):
                return length
    return 0


random.seed(360)
count = 0

for n in range(3, 15):
    for alphabet in ["ab", "acgt", "abcdef"]:
        for _ in range(40):
            s = "".join(random.choice(alphabet) for _ in range(n))
            want = brute(s)
            for algo in (baseline, faster):
                x = algo(s)
                assert len(x) == want, (algo.__name__, s, x)
                assert is_subseq(x * 3, s), (algo.__name__, s, x)    # must really work
            count += 1

# longer strings: no brute force, so just compare the two algorithms
for _ in range(60):
    s = "".join(random.choice("acgt") for _ in range(random.randint(15, 30)))
    assert len(baseline(s)) == len(faster(s)), s
    count += 1

# edge cases
for s in ["", "a", "aa", "aaa", "aaaaaa", "abcabcabc", "abab"]:
    assert len(baseline(s)) == len(faster(s)), s
    count += 1

print("all good,", count, "strings checked")