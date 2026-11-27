# fasterAlgo.py - same answer as baseline, but skips cuts that can't matter
# version 1: only the cut trick.
# in a best answer, we can slide cut 1 to the first matched letter of the 2nd copy of x
# and cut 2 to the first matched letter of the 3rd copy. then s[i] and s[j] are both
# the first letter of x, so they must be equal. all other cut pairs can be skipped.
import sys
from baseline import lcs3


def faster(s):
    n = len(s)
    best = ""
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            if s[i] != s[j]:
                continue                       # the cut trick
            length, x = lcs3(s[:i], s[i:j], s[j:])
            if length > len(best):
                best = x
    return best


if __name__ == "__main__":
    s = sys.argv[1] if len(sys.argv) > 1 else "atcgtatgcatgca"
    x = faster(s)
    print("x =", x, "| length of xxx =", 3 * len(x))