# fasterAlgo.py - same answer as baseline, but skips work that can't matter
# version 5: version 4 + rolling table (less memory)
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
#
# rolling table: row x of the 3d table only needs row x-1, so we keep 2 layers and the
# memory is |b|*|c| instead of |a|*|b|*|c| while searching. 2 layers can't walk back to
# get the string, so we only get the length while searching and rebuild the string once
# at the end. that rebuild uses the full table of the winning pieces (up to (n/3)^3
# cells), so the peak memory of the whole function is still O(n^3), only the search is O(n^2).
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


# length of the 3-way lcs, only 2 layers of the table in memory
def lcs3_len_rolling(a, b, c):
    nb, nc = len(b), len(c)
    prev = [[0] * (nc + 1) for _ in range(nb + 1)]
    for x in range(1, len(a) + 1):
        cur = [[0] * (nc + 1) for _ in range(nb + 1)]
        for y in range(1, nb + 1):
            for z in range(1, nc + 1):
                if a[x - 1] == b[y - 1] == c[z - 1]:
                    cur[y][z] = prev[y - 1][z - 1] + 1
                else:
                    cur[y][z] = max(prev[y][z], cur[y - 1][z], cur[y][z - 1])
        prev = cur
    return prev[nb][nc]


# stats (optional dict) gets how many 3d tables ran and how many cells they filled
def faster(s, stats=None):
    n = len(s)
    first = {}                                 # first position of each letter in s
    for k, ch in enumerate(s):
        if ch not in first:
            first[ch] = k

    # all cut pairs, most balanced first (biggest piece smallest)
    pairs = [(i, j) for i in range(1, n - 1) for j in range(i + 1, n)]
    pairs.sort(key=lambda p: max(p[0], p[1] - p[0], n - p[1]))

    best_len = 0
    best_pieces = None
    tables = 0
    cells = 0
    for i, j in pairs:
        if s[i] != s[j]:
            continue                           # the cut trick
        start = first[s[i]]
        if start >= i:
            continue                           # no room for the 1st copy
        a, b, c = s[start:i], s[i:j], s[j:]

        if min(len(a), len(b), len(c)) <= best_len:
            continue                           # bound 1: shortest piece

        ca, cb, cc = Counter(a), Counter(b), Counter(c)
        if sum(min(ca[k], cb[k], cc[k]) for k in ca) <= best_len:
            continue                           # bound 2: letter counts

        if lcs2_len(b, c) <= best_len:
            continue                           # bound 3: 2-string lcs of b and c

        length = lcs3_len_rolling(a, b, c)
        tables += 1
        cells += len(a) * len(b) * len(c)
        if length > best_len:
            best_len = length
            best_pieces = (a, b, c)

    if stats is not None:
        stats["tables"] = tables
        stats["cells"] = cells

    if best_pieces is None:
        return ""
    return lcs3(*best_pieces)[1]               # rebuild once, full table of the winning pieces


if __name__ == "__main__":
    s = sys.argv[1] if len(sys.argv) > 1 else "atcgtatgcatgca"
    x = faster(s)
    print("x =", x, "| C =", x + x + x, "| length of C =", 3 * len(x))