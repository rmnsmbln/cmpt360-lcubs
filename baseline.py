# baseline.py - longest cubic subsequence (x + x + x)
# s = a | b | c with 2 cuts, x is a common subsequence of all 3 pieces.
# try every pair of cuts and take the best 3-way lcs
import sys


# returns (length, one actual lcs string)
def lcs3(a, b, c):
    na, nb, nc = len(a), len(b), len(c)

    # t[x][y][z] = lcs of the first x letters of a, y of b and z of c
    t = [[[0] * (nc + 1) for _ in range(nb + 1)] for _ in range(na + 1)]

    for x in range(1, na + 1):
        for y in range(1, nb + 1):
            for z in range(1, nc + 1):
                if a[x - 1] == b[y - 1] == c[z - 1]:
                    t[x][y][z] = t[x - 1][y - 1][z - 1] + 1
                else:
                    t[x][y][z] = max(t[x - 1][y][z], t[x][y - 1][z], t[x][y][z - 1])

    # walk back from the corner to find which letters were used
    x, y, z = na, nb, nc
    out = []
    while x > 0 and y > 0 and z > 0:
        if a[x - 1] == b[y - 1] == c[z - 1]:
            out.append(a[x - 1])
            x, y, z = x - 1, y - 1, z - 1
        elif t[x][y][z] == t[x - 1][y][z]:
            x -= 1
        elif t[x][y][z] == t[x][y - 1][z]:
            y -= 1
        else:
            z -= 1

    return t[na][nb][nc], "".join(reversed(out))


# returns the longest x such that x + x + x is a subsequence of s
def baseline(s):
    n = len(s)
    best = ""
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            length, x = lcs3(s[:i], s[i:j], s[j:])
            if length > len(best):
                best = x
    return best


if __name__ == "__main__":
    s = sys.argv[1] if len(sys.argv) > 1 else "atcgtatgcatgca"
    x = baseline(s)
    print("x =", x, "| C =", x + x + x, "| length of C =", 3 * len(x))