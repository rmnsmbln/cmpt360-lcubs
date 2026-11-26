# baseline.py - longest cubic subsequence (x + x + x), first version
# if x + x + x fits in s, the 3 copies sit left to right, so there are 2 cut lines
# s = a | b | c and x is a common subsequence of all 3 pieces.
# so we try every pair of cuts and take the best 3-way lcs
# (only the length for now, the actual string comes in the next commit)


def lcs3_len(a, b, c):
    na, nb, nc = len(a), len(b), len(c)

    # t[x][y][z] = lcs of the first x letters of a, y of b and z of c
    t = [[[0] * (nc + 1) for _ in range(nb + 1)] for _ in range(na + 1)]

    for x in range(1, na + 1):
        for y in range(1, nb + 1):
            for z in range(1, nc + 1):
                if a[x - 1] == b[y - 1] == c[z - 1]:
                    t[x][y][z] = t[x - 1][y - 1][z - 1] + 1
                else:
                    # drop the last letter of one string and keep the best
                    t[x][y][z] = max(t[x - 1][y][z], t[x][y - 1][z], t[x][y][z - 1])

    return t[na][nb][nc]


def baseline_len(s):
    n = len(s)
    best = 0
    for i in range(1, n - 1):          # first cut
        for j in range(i + 1, n):      # second cut
            best = max(best, lcs3_len(s[:i], s[i:j], s[j:]))
    return best


if __name__ == "__main__":
    s = "atcgtatgcatgca"
    print("length of x =", baseline_len(s))   # 3, like atg + atg + atg