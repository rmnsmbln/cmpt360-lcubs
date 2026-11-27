# fasterAlgo.py - same answer as baseline, but skips work that can't matter
# version 3: cut trick + trim piece a + length bound + balanced cuts first
#
# cut trick: in a best answer we can slide cut 1 to the first matched letter of the
# 2nd copy of x and cut 2 to the first matched letter of the 3rd copy. so s[i] and s[j]
# are both the first letter of x and must be equal, other cut pairs can be skipped.
#
# trim a: the first letter of x in the 1st copy can always use the leftmost spot of that
# letter in s (moving it left never breaks the order). so a only needs to start there,
# and if that spot is not before i then there is no 1st copy at all, so skip.
#
# length bound: x has to fit in every piece, so len(x) <= the shortest piece. if that
# can't beat the best we already have, the cut pair is useless.
# we try balanced cuts first so a good best shows up early and more pairs get skipped.
import sys
from baseline import lcs3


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
        if min(i - start, j - i, n - j) <= len(best):
            continue                           # shortest piece can't beat best
        length, x = lcs3(s[start:i], s[i:j], s[j:])
        if length > len(best):
            best = x
    return best


if __name__ == "__main__":
    s = sys.argv[1] if len(sys.argv) > 1 else "atcgtatgcatgca"
    x = faster(s)
    print("x =", x, "| length of xxx =", 3 * len(x))