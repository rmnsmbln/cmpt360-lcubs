# fasterAlgo.py - same answer as baseline, but skips work that can't matter
# version 4: cut trick + trim piece a + length bound + balanced cuts first
#            + a ladder of cheap upper bounds before the big 3d table
#
# cut trick: in a best answer we can slide cut 1 to the first matched letter of the
# 2nd copy of x and cut 2 to the first matched letter of the 3rd copy. so s[i] and s[j]
# are both the first letter of x and must be equal, other cut pairs can be skipped.
#
# trim a: the first letter of x in the 1st copy can always use the leftmost spot of that
# letter in s (moving it left never breaks the order). so a only needs to start there,
# and if that spot is not before i then there is no 1st copy at all, so skip.
#
# bounds: x has to be a common subsequence of a, b and c, so len(x) can't be more than
#   1. the shortest piece
#   2. sum over letters of the smallest count of that letter in a, b, c
#   3. the 2-string lcs of b and c (cost |b|*|c|, much cheaper than the 3d table)
# we check them cheapest first and only run the 3d table if none of them can be beaten.
# we try balanced cuts first so a good best shows up early and more pairs get skipped.
import sys
from collections import Counter
from baseline import lcs3


# length of the longest common subsequence of 2 strings
def lcs2_len(b, c):
    prev = [0] * (len(c) + 1)
    for x in range(1, len(b) + 1):
        cur = [0] * (len(c) + 1)
        for y in range(1, len(c) + 1):
            if b[x - 1] == c[y - 1]:
                cur[y] = prev[y - 1] + 1
            else:
                cur[y] = max(prev[y], cur[y - 1])
        prev = cur
    return prev[-1]


def faster(s):
    n = len(s)
    first = {}                                 # first position of each letter in s
    for k, ch in enumerate(s):
        if ch not in first:
            first[ch] = k

    # all cut pairs, most balanced first (biggest piece smallest)
    pairs = [(i, j) for i in range(1, n - 1) for j in range(i + 1, n)]
    pairs.sort(key=lambda p: max(p[0], p[1] - p[0], n - p[1]))

    best = ""
    for i, j in pairs:
        if s[i] != s[j]:
            continue                           # the cut trick
        start = first[s[i]]
        if start >= i:
            continue                           # no room for the 1st copy
        a, b, c = s[start:i], s[i:j], s[j:]

        if min(len(a), len(b), len(c)) <= len(best):
            continue                           # bound 1: shortest piece

        ca, cb, cc = Counter(a), Counter(b), Counter(c)
        if sum(min(ca[k], cb[k], cc[k]) for k in ca) <= len(best):
            continue                           # bound 2: letter counts

        if lcs2_len(b, c) <= len(best):
            continue                           # bound 3: 2-string lcs of b and c

        length, x = lcs3(a, b, c)
        if length > len(best):
            best = x
    return best


if __name__ == "__main__":
    s = sys.argv[1] if len(sys.argv) > 1 else "atcgtatgcatgca"
    x = faster(s)
    print("x =", x, "| length of xxx =", 3 * len(x))