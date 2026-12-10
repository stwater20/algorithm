# %% [markdown]
# # String Matching
#
# Companion article: [String Matching](https://algorithm.sectools.tw/en/topics/string-matching/)
#
# 1. Start by counting: how many comparisons does the naive method really make?
# 2. Write `prefix_function` yourself: the π table behind KMP
# 3. Write `kmp_search` yourself: find every place the pattern appears
# 4. Write `rabin_karp` yourself: a rolling hash, remembering to deal with spurious hits
# 5. Challenge: the smallest period of a string (the idea behind UVa 455 and LeetCode 459)
# 6. Small experiment: suffix arrays and LCP arrays

# %% [include] _check.py

# %% [markdown]
# ## 1. How many comparisons does the naive method make?
#
# Put the pattern at every possible starting position and compare one character at a time; as soon as something differs, move on to the next starting position.
# Ordinary text usually hits a different character quickly, so it doesn't look slow. But on data that is "very similar, yet slightly off," the number of comparisons gets close to (n − m + 1) × m.

# %%
def naive_comparisons(text, pattern):
    n, m, count, found = len(text), len(pattern), 0, []
    for s in range(n - m + 1):
        j = 0
        while j < m:
            count += 1
            if text[s + j] != pattern[j]:
                break
            j += 1
        if j == m:
            found.append(s)
    return found, count


for text, pattern in [("the cat sat on the mat", "at"), ("a" * 30 + "b", "a" * 6 + "b")]:
    found, count = naive_comparisons(text, pattern)
    n, m = len(text), len(pattern)
    print(f"n = {n:>2}, m = {m}: found {found} using {count} comparisons (upper bound (n − m + 1) × m = {(n - m + 1) * m})")

# %% [markdown]
# ## 2. The π table (prefix function)
#
# `pi[i]` is: looking only at `p[:i + 1]`, the length of the longest piece that is "both a beginning and an ending" (it can't be the whole thing).
# For example, `"abcab"` starts with `"ab"` and also ends with it, so `pi[4] == 2`.
#
# The linear-time method: use `k` to remember the previous answer. To extend it, compare `p[i]` with `p[k]`.
# If they match, `k += 1`; if not, fall back to the next shorter candidate `k = pi[k - 1]`, until `k == 0`.

# %% site
def prefix_function(p):
    """Return the π table: pi[i] is the length of the longest piece of p[:i + 1] that is both a beginning and an ending (not the whole piece)."""
    ### BEGIN SOLUTION
    pi = [0] * len(p)
    k = 0                                   # length of the longest matching prefix/suffix so far
    for i in range(1, len(p)):
        while k > 0 and p[i] != p[k]:
            k = pi[k - 1]                   # can't extend: try the next shorter candidate
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    return pi
    ### END SOLUTION

# %%
def prefix_function_brute(p):
    return [max(k for k in range(i + 1) if p[:k] == p[i - k + 1:i + 1]) for i in range(len(p))]


check(prefix_function, [(("",), []), (("a",), [0]), (("aaaa",), [0, 1, 2, 3]), (("abcab",), [0, 0, 0, 1, 2]),
                        (("aabaaab",), [0, 1, 0, 1, 2, 2, 3]), (("abcd",), [0, 0, 0, 0])])
check(prefix_function, random_cases(lambda rng: ("".join(rng.choice("ab") for _ in range(rng.randint(0, 25))),),
                                    prefix_function_brute))

# %% [markdown]
# ## 3. KMP search
#
# Use `q` to remember "how many characters of the pattern have matched so far." The text pointer `i` only ever moves forward:
#
# - `text[i] == pattern[q]`: one more character matches, so `q += 1`.
# - They differ and `q > 0`: set `q = pi[q - 1]` (the pattern slides right), **don't** move `i`, and compare again.
# - They differ and `q == 0`: there's no hope at this spot, so `i` moves forward.
# - `q == len(pattern)`: found one, starting at `i - len(pattern) + 1`. Then set `q = pi[q - 1]` and keep looking for the next one (it may overlap).
#
# Write `kmp_search(text, pattern)` so that it returns every position where the pattern appears, in increasing order. The pattern has at least one character.

# %% site
def kmp_search(text, pattern):
    """Return every starting position of pattern in text (overlaps allowed), in O(n + m) time."""
    ### BEGIN SOLUTION
    pi = prefix_function(pattern)
    m, q, found = len(pattern), 0, []
    for i, ch in enumerate(text):
        while q > 0 and ch != pattern[q]:
            q = pi[q - 1]                   # the pattern slides right; i never moves back
        if ch == pattern[q]:
            q += 1
        if q == m:
            found.append(i - m + 1)
            q = pi[q - 1]                   # keep looking for the next one (it may overlap)
    return found
    ### END SOLUTION

# %%
def search_brute(text, pattern, *args):
    m = len(pattern)
    return [s for s in range(len(text) - m + 1) if text[s:s + m] == pattern]


def make_search_case(rng):
    text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 30)))
    return (text, "".join(rng.choice("ab") for _ in range(rng.randint(1, 4))))


check(kmp_search, [(("abababa", "aba"), [0, 2, 4]), (("aaaa", "a"), [0, 1, 2, 3]), (("abc", "abcd"), []),
                   (("", "a"), []), (("mississippi", "issi"), [1, 4]), (("abcabd", "abd"), [3])])
check(kmp_search, random_cases(make_search_case, search_brute))

# %% [markdown]
# ## 4. Rabin–Karp
#
# Treat each block of length m as a "number written in base `base`," divide it by `mod`, and keep the remainder as its fingerprint.
# When sliding from position s to s + 1, there's no need to start over:
#
# `t = ((t - ord(text[s]) * h) * base + ord(text[s + m])) % mod`, where `h = base to the power (m − 1) % mod`.
#
# Python's `%` returns a non-negative result even for negative numbers, so nothing extra is needed. When the fingerprints match, you **must check character by character**,
# because two different strings can happen to have the same fingerprint (a spurious hit). The tests deliberately use a tiny `mod` to create lots of spurious hits.

# %% site
def rabin_karp(text, pattern, base=256, mod=1_000_000_007):
    """Find every starting position of pattern using a rolling hash; check character by character when fingerprints match."""
    ### BEGIN SOLUTION
    n, m = len(text), len(pattern)
    if m > n:
        return []
    h = pow(base, m - 1, mod)               # weight of the highest digit
    p = t = 0
    for k in range(m):                      # fingerprints of the pattern and the first window
        p = (p * base + ord(pattern[k])) % mod
        t = (t * base + ord(text[k])) % mod
    found = []
    for s in range(n - m + 1):
        if p == t and text[s:s + m] == pattern:   # same fingerprint: still check every character
            found.append(s)
        if s < n - m:                       # slide to the next window: drop the leftmost, add the rightmost
            t = ((t - ord(text[s]) * h) * base + ord(text[s + m])) % mod
    return found
    ### END SOLUTION

# %%
check(rabin_karp, [(("abababa", "aba"), [0, 2, 4]), (("3141592653589793", "59"), [4]), (("abc", "abcd"), []),
                   (("aaaa", "aa", 10, 3), [0, 1, 2]), (("abcabd", "abd", 256, 2), [3])])
check(rabin_karp, random_cases(lambda rng: make_search_case(rng) + (rng.randint(2, 300), rng.randint(2, 13)), search_brute))

# %% [markdown]
# ## 5. Challenge: the smallest period of a string
#
# If a string is made of one short piece repeated several times, like `"abcabcabc"`, which is `"abc"` three times, then 3 is a period of it.
# The smallest such period is called the smallest period. `"abcd"` can't be built from any shorter piece, so its smallest period is its own length, 4.
#
# Hint: the π value of the whole string, `pi[n - 1]`, is the length L of the longest matching prefix and suffix. If `n - L` divides n, the answer is `n - L`; otherwise the answer is n.
# Think about why (the exercises in the companion article explain it in full).
#
# This is the heart of the judge problem [UVa 455 Periodic Strings](https://onlinejudge.org/external/4/455.pdf);
# LeetCode [459. Repeated Substring Pattern](https://leetcode.com/problems/repeated-substring-pattern/) asks instead "is the smallest period less than n?"

# %%
def smallest_period(s):
    """Return the smallest period k of a non-empty string s: s is s[:k] repeated n / k times."""
    ### BEGIN SOLUTION
    n = len(s)
    k = n - prefix_function(s)[-1]
    return k if n % k == 0 else n
    ### END SOLUTION

# %%
def smallest_period_brute(s):
    n = len(s)
    return min(k for k in range(1, n + 1) if n % k == 0 and s[:k] * (n // k) == s)


def make_period_case(rng):
    unit = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
    s = unit * rng.randint(1, 5)
    if rng.random() < 0.3:                  # now and then, break one character so there's no period
        k = rng.randrange(len(s))
        s = s[:k] + ("a" if s[k] == "b" else "b") + s[k + 1:]
    return (s,)


check(smallest_period, [(("abcabcabc",), 3), (("abcd",), 4), (("aaaa",), 1), (("a",), 1), (("abab",), 2), (("abaaba",), 3),
                        (("abaab",), 5), (("xyxyxy",), 2)])
check(smallest_period, random_cases(make_period_case, smallest_period_brute))

# %% [markdown]
# ## 6. Small experiment: suffix arrays and LCP arrays
#
# Sort every suffix of a string (a piece that runs from some position to the end) in dictionary order and write down where each one starts: that's the **suffix array**.
# Once they're sorted, the lengths of the "longest common beginning" of each pair of neighboring suffixes form the **LCP array**.
#
# The construction below uses "prefix doubling": first rank the suffixes by their first character, then by their first 2, 4, 8, ... characters.
# Each round sorts by the pair "rank of the first half, rank of the second half." There are O(log n) rounds and each sort is O(n log n), so O(n log² n) in total.
# The LCP array is computed in O(n) with Kasai's method: handle the suffixes in the order they start in the original string, and the common length drops by at most 1 each time.

# %%
def suffix_array(s):
    """Return the suffix array: the starting positions of all suffixes of s, in dictionary order. O(n log² n)."""
    n = len(s)
    rank = [ord(c) for c in s]
    sa = list(range(n))
    k = 1
    while True:
        # sort by the pair (rank of the first k characters, rank of the next k); anything past the end counts as −1 (smallest)
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)
        sa.sort(key=key)
        new_rank = [0] * n
        for j in range(1, n):
            new_rank[sa[j]] = new_rank[sa[j - 1]] + (key(sa[j]) != key(sa[j - 1]))
        rank = new_rank
        if n == 0 or rank[sa[-1]] == n - 1:    # every suffix has a different rank now, so we can stop
            return sa
        k *= 2


def lcp_array(s, sa):
    """lcp[j] is the length of the longest common beginning of suffixes sa[j] and sa[j + 1] (Kasai, O(n))."""
    n = len(s)
    rank = [0] * n
    for j, i in enumerate(sa):
        rank[i] = j
    lcp, h = [0] * max(0, n - 1), 0
    for i in range(n):                      # handle the suffixes in the order of the original string
        if rank[i] + 1 < n:
            j = sa[rank[i] + 1]             # the suffix ranked right after it
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            h = max(h - 1, 0)               # the next suffix's common beginning shrinks by at most 1
        else:
            h = 0
    return lcp

# %%
word = "banana" + "bandana"
sa = suffix_array(word)
lcp = lcp_array(word, sa)
for j, i in enumerate(sa):
    print(f"{i:>2}  {word[i:]:<14} {'LCP with next = ' + str(lcp[j]) if j < len(lcp) else ''}")

# %% [markdown]
# With these two arrays, lots of problems become easy:
#
# - **How many different substrings are there?** Each suffix contributes "its length − its LCP with the previous suffix" new beginnings; add them up and that's the answer.
# - **What is the longest repeated substring?** It's the beginning that goes with the largest value in the LCP array.
# - **Where does a pattern appear?** The suffixes are sorted, so binary search finds every suffix that starts with the pattern.
#
# Let's compare against brute force.

# %%
def distinct_substrings(s):
    sa = suffix_array(s)
    return len(s) * (len(s) + 1) // 2 - sum(lcp_array(s, sa))


def longest_repeat(s):
    sa = suffix_array(s)
    lcp = lcp_array(s, sa)
    if not lcp or max(lcp) == 0:
        return ""
    j = max(range(len(lcp)), key=lambda t: lcp[t])
    return s[sa[j]:sa[j] + lcp[j]]


rng = random.Random(32)
ok = True
for _ in range(300):
    s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 25)))
    brute_sa = sorted(range(len(s)), key=lambda i: s[i:])
    brute_count = len({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)})
    brute_repeat = max((len(t) for t in {s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)}
                        if s.find(t) != s.rfind(t)), default=0)
    ok &= suffix_array(s) == brute_sa and distinct_substrings(s) == brute_count and len(longest_repeat(s)) == brute_repeat
print("Suffix array, number of distinct substrings and longest repeat, compared with brute force on 300 strings:", "all match ✓" if ok else "some answers differ")
print("papaya has", distinct_substrings("papaya"), "distinct substrings; its longest repeated substring is", repr(longest_repeat("papaya")))

# %% [markdown]
# ## What's next
#
# - Judge problem: [solution to UVa 455 Periodic Strings](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva455_periodic_strings.py)
# - LeetCode: [28. Find the Index of the First Occurrence in a String](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0028_find_the_index_of_the_first_occurrence_in_a_string.py), [214. Shortest Palindrome](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0214_shortest_palindrome.py)
# - The next notebook is `ch33-machine-learning.ipynb`: letting a computer find patterns in data on its own.
