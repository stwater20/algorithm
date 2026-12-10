"""
String templates: KMP (prefix function), Z-function, double-modulus rolling hash, period checks
Lesson: https://algorithm.sectools.tw/en/topics/string-matching/

When to use this:
    Finding *every* position where a pattern appears in a long string, comparing lots of pairs of
    substrings for equality, or checking whether a string is one short piece repeated. If you only
    need the first position, the built-in text.find() is usually fast enough.

Complexity (time / space; n is the string length, m is the pattern length):
    prefix_function           O(n)        O(n)
    kmp_search                O(n + m)    O(m)
    z_function / z_search     O(n + m)    O(n + m)
    RollingHash               O(n)        O(n)    after building the tables, each substring hash is O(1)
    smallest_period           O(n)        O(n)

Usage: kmp_search("abababa", "aba")   # [0, 2, 4]
"""
import random
from typing import List, Optional, Tuple


# ------------------------------------------------------------
# 1. KMP: the prefix function and searching
# ------------------------------------------------------------
def prefix_function(s: str) -> List[int]:
    """pi[i]: the length of the longest piece of s[:i+1] that is both a prefix and a suffix.

    The whole string s[:i+1] itself doesn't count.
    """
    pi = [0] * len(s)
    for i in range(1, len(s)):
        k = pi[i - 1]               # first try to extend the previous answer by one more character
        while k > 0 and s[i] != s[k]:
            k = pi[k - 1]           # it doesn't fit: fall back to the next-longest candidate and try again
        if s[i] == s[k]:
            k += 1
        pi[i] = k
    return pi


def kmp_search(text: str, pattern: str) -> List[int]:
    """The starting positions of every occurrence of pattern in text (occurrences may overlap)."""
    if not pattern:
        return list(range(len(text) + 1))   # the empty string "appears" at every position
    pi = prefix_function(pattern)
    result = []
    k = 0                           # how many characters at the start of pattern currently match
    for i, ch in enumerate(text):
        while k > 0 and ch != pattern[k]:
            k = pi[k - 1]           # on a mismatch, text never moves backward; only k falls back
        if ch == pattern[k]:
            k += 1
        if k == len(pattern):       # the whole pattern matched
            result.append(i - k + 1)
            k = pi[k - 1]           # keep looking for the next one
    return result


# ------------------------------------------------------------
# 2. Z-function
# ------------------------------------------------------------
def z_function(s: str) -> List[int]:
    """z[i]: the length of the longest common prefix of s[i:] and s itself. z[0] is defined as len(s)."""
    n = len(s)
    z = [0] * n
    if n:
        z[0] = n
    left = right = 0                # s[left:right] matches the start of s and reaches farthest right so far
    for i in range(1, n):
        if i < right:
            z[i] = min(right - i, z[i - left])  # this part was already compared, so you can borrow the answer
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > right:
            left, right = i, i + z[i]
    return z


def z_search(text: str, pattern: str) -> List[int]:
    """Run the Z-function on pattern + text; every position with z[i] >= m is one occurrence of pattern."""
    m = len(pattern)
    if m == 0:
        return list(range(len(text) + 1))
    z = z_function(pattern + text)
    # Positions i >= m all fall inside text. No separator character is needed in between,
    # so text can contain any characters at all
    return [i - m for i in range(m, len(z)) if z[i] >= m]


# ------------------------------------------------------------
# 3. Rolling hash (two moduli): compare any two substrings in O(1)
# ------------------------------------------------------------
class RollingHash:
    """h[i] is the hash of s[:i].

    Only compare substrings of the *same length*. To compare pieces of two different strings,
    build both with the same base.
    """

    MOD1, MOD2 = 1_000_000_007, 998_244_353

    def __init__(self, s: str, base: Optional[int] = None) -> None:
        # A random base makes it hard to craft test data where different strings hash the same
        self.base = base or random.randrange(10 ** 5, 10 ** 6)
        n = len(s)
        self.h1, self.h2 = [0] * (n + 1), [0] * (n + 1)
        self.p1, self.p2 = [1] * (n + 1), [1] * (n + 1)
        for i, ch in enumerate(s):
            c = ord(ch)
            self.h1[i + 1] = (self.h1[i] * self.base + c) % self.MOD1
            self.h2[i + 1] = (self.h2[i] * self.base + c) % self.MOD2
            self.p1[i + 1] = self.p1[i] * self.base % self.MOD1
            self.p2[i + 1] = self.p2[i] * self.base % self.MOD2

    def get(self, left: int, right: int) -> Tuple[int, int]:
        """The hash of s[left:right] (a pair of integers)."""
        # h[right] includes an extra "h[left] times base to the power (right - left)", so subtract it
        x1 = (self.h1[right] - self.h1[left] * self.p1[right - left]) % self.MOD1
        x2 = (self.h2[right] - self.h2[left] * self.p2[right - left]) % self.MOD2
        return x1, x2


# ------------------------------------------------------------
# 4. Periods: use the prefix function to tell whether a string is one piece repeated
# ------------------------------------------------------------
def smallest_period(s: str) -> int:
    """The smallest period p: s[i] == s[i + p] for every valid i.

    For example, the smallest period of "abcabcab" is 3.
    """
    # If the longest matching prefix and suffix has length k, shifting the string n - k places
    # to the right lines it up exactly with itself
    return len(s) - prefix_function(s)[-1] if s else 0


def is_repetition(s: str) -> bool:
    """Is s one piece repeated a whole number of times (at least twice)? "abab" is; "aba" isn't."""
    p = smallest_period(s)
    return 0 < p < len(s) and len(s) % p == 0


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
def _self_test() -> None:
    assert kmp_search("abababa", "aba") == z_search("abababa", "aba") == [0, 2, 4]
    assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
    assert z_function("aabxaab") == [7, 1, 0, 0, 3, 1, 0]
    assert smallest_period("abcabcab") == 3 and is_repetition("abab") and not is_repetition("aba")

    rng = random.Random(28)
    for _ in range(400):
        alphabet = rng.choice(["ab", "abc"])           # few letters: repeats and periods show up more
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 25)))
        pat = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
        n = len(s)
        found = [i for i in range(n - len(pat) + 1) if s[i:i + len(pat)] == pat]
        assert kmp_search(s, pat) == z_search(s, pat) == found
        # Prefix function and Z-function: brute-force check against the definitions
        pi, z = prefix_function(s), z_function(s)
        for i in range(n):
            assert pi[i] == max(k for k in range(i + 1) if s[:k] == s[i + 1 - k:i + 1])
            assert z[i] == max(k for k in range(n - i + 1) if s[:k] == s[i:i + k])
        # Periods
        periods = [p for p in range(1, n + 1) if all(s[i] == s[i + p] for i in range(n - p))]
        assert smallest_period(s) == (periods[0] if s else 0)
        assert is_repetition(s) == any(s[:d] * (n // d) == s for d in range(1, n) if n % d == 0)
        # Rolling hash: for substrings of the same length, equal hashes ⇔ equal contents
        rh = RollingHash(s)
        for _ in range(20):
            length = rng.randint(0, n)
            i, j = rng.randint(0, n - length), rng.randint(0, n - length)
            same = s[i:i + length] == s[j:j + length]
            assert (rh.get(i, i + length) == rh.get(j, j + length)) == same
        # Palindromes: s[i:j] is a palindrome exactly when it equals its mirror-image piece
        # in the reversed string (both hashes must use the same base)
        rev = RollingHash(s[::-1], base=rh.base)
        i, j = sorted(rng.sample(range(n + 1), 2)) if n else (0, 0)
        assert (rh.get(i, j) == rev.get(n - j, n - i)) == (s[i:j] == s[i:j][::-1])


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
