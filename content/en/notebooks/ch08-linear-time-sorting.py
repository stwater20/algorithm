# %% [markdown]
# # Sorting in Linear Time
#
# Companion article: [Sorting in Linear Time](https://algorithm.sectools.tw/en/sorting/linear-time-sorting/)
#
# 1. Small experiment: how many comparisons does insertion sort make over all permutations? Compare with the lower bound log₂(n!)
# 2. Write `counting_sort` yourself: a stable counting sort
# 3. Write `radix_sort` yourself: radix sort starting from the ones digit
# 4. Write `bucket_sort` yourself: decimals between 0 and 1
# 5. Challenge: the largest gap between neighbors after sorting (LeetCode 164 style), in O(n)
# 6. Small experiment: how does a theoretical O(n) do when run in Python?

# %% [include] _check.py

# %% [markdown]
# ## 1. The comparison-sort lower bound, counted for real
#
# Feed every permutation of n numbers to insertion sort and count its comparisons.
# The worst permutation gives the height of the decision tree; no comparison sort's worst case can be below ⌈log₂(n!)⌉.

# %%
import itertools
import math


def insertion_comparisons(a):
    a = list(a)
    count = 0
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0:
            count += 1
            if a[j] <= key:
                break
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return count


for n in range(2, 8):
    counts = [insertion_comparisons(p) for p in itertools.permutations(range(n))]
    bound = math.ceil(math.log2(math.factorial(n)))
    print(f"n = {n}: {math.factorial(n):>5} permutations, insertion sort makes at most {max(counts):>2} comparisons, "
          f"{sum(counts) / len(counts):5.2f} on average; lower bound ⌈log₂(n!)⌉ = {bound}")

# %% [markdown]
# For small n, insertion sort isn't far from the lower bound; as n grows, its n(n − 1)/2 drifts further and further from log₂(n!) ≈ n log₂ n.
#
# ## 2. Write `counting_sort` yourself
#
# The key `key(x)` of every record in `a` is an integer from 0 to `k`. Return a **new** list sorted by key from small to large, and make it **stable**:
# records with equal keys keep their original order.
#
# Steps: count how many times each key appears → turn that into running totals, "how many are ≤ v" → go from the end of `a` toward the front and put each record in its seat.

# %% site
def counting_sort(a, k, key=lambda x: x):
    """Stably sort by key(x) (an integer in 0..k); return a new list."""
    ### BEGIN SOLUTION
    count = [0] * (k + 1)
    for x in a:
        count[key(x)] += 1                  # count how many times each key appears
    for v in range(1, k + 1):
        count[v] += count[v - 1]            # count[v]: how many records have key ≤ v
    out = [None] * len(a)
    for x in reversed(a):                   # place from back to front to stay stable
        count[key(x)] -= 1
        out[count[key(x)]] = x
    return out
    ### END SOLUTION

# %%
check(counting_sort, [
    (([], 0), []),
    (([0], 0), [0]),
    (([2, 0, 2, 1, 0], 2), [0, 0, 1, 2, 2]),
    (([4, 1, 3, 4, 3], 4), [1, 3, 3, 4, 4]),
    (([7, 7, 7], 9), [7, 7, 7]),
])
# Stability: sort by score (the first field); people with the same score must keep their original order
students = [(80, "Ann"), (95, "Ben"), (80, "Cleo"), (60, "Dan"), (95, "Eve")]
check(counting_sort, [((students, 100, lambda s: s[0]), sorted(students, key=lambda s: s[0]))], name="counting_sort (stability)")
check(counting_sort, random_cases(
    lambda rng: ([(rng.randint(0, 6), i) for i in range(rng.randint(0, 30))], 6, lambda p: p[0]),
    lambda a, k, key: sorted(a, key=key),   # Python's sorted is stable, so it makes a handy reference
), name="counting_sort (stability)")

# %% [markdown]
# ## 3. Write `radix_sort` yourself
#
# Everything in `a` is a non-negative integer. Starting from the lowest digit, each round does a **stable** sort by "this digit" (you can call your `counting_sort` directly,
# or use `base` buckets). `base` is the number base, decimal by default; the digit used in round t is `(x // base**t) % base`.
# Once the largest number has only zeros from this digit up, you can stop.

# %% site
def radix_sort(a, base=10):
    """Radix sort starting from the lowest digit; return a new list. Everything in a is a non-negative integer."""
    ### BEGIN SOLUTION
    a = list(a)
    if not a:
        return a
    biggest, place = max(a), 1
    while biggest // place > 0:             # there are still higher digits to look at
        a = counting_sort(a, base - 1, key=lambda x: (x // place) % base)
        place *= base
    return a
    ### END SOLUTION

# %%
check(radix_sort, [
    (([],), []),
    (([0, 0],), [0, 0]),
    (([418, 237, 905, 162, 731, 594, 286],), [162, 237, 286, 418, 594, 731, 905]),
    (([5, 82, 301, 47, 9, 120],), [5, 9, 47, 82, 120, 301]),
    (([13, 11],), [11, 13]),
])
check(radix_sort, random_cases(
    lambda rng: ([rng.randint(0, 10 ** rng.randint(1, 6)) for _ in range(rng.randint(0, 40))], rng.choice([2, 10, 16, 1000])),
    lambda a, base: sorted(a),
))

# %% [markdown]
# ## 4. Write `bucket_sort` yourself
#
# Everything in `xs` is a decimal from 0 (inclusive) to 1 (exclusive). Set up `n = len(xs)` buckets, put `x` into bucket number `int(n * x)`,
# sort each bucket on its own (you can use `sorted` or write your own insertion sort), and finally join them in order.

# %%
def bucket_sort(xs):
    """Sort decimals in [0, 1) and return a new list."""
    ### BEGIN SOLUTION
    n = len(xs)
    buckets = [[] for _ in range(n)]
    for x in xs:
        buckets[int(n * x)].append(x)       # bucket number ⌊n·x⌋
    out = []
    for b in buckets:
        out.extend(sorted(b))               # each bucket holds only one or two numbers on average
    return out
    ### END SOLUTION

# %%
check(bucket_sort, [
    (([],), []),
    (([0.5],), [0.5]),
    (([0.78, 0.17, 0.39, 0.26, 0.72, 0.94, 0.21, 0.12, 0.23, 0.68],), [0.12, 0.17, 0.21, 0.23, 0.26, 0.39, 0.68, 0.72, 0.78, 0.94]),
    (([0.0, 0.999, 0.5, 0.5],), [0.0, 0.5, 0.5, 0.999]),
])
check(bucket_sort, random_cases(lambda rng: ([rng.random() for _ in range(rng.randint(0, 50))],), sorted))

# %% [markdown]
# ## 5. Challenge: the maximum gap
#
# Given a list of non-negative integers, return "the largest difference between neighboring numbers once they're sorted" (return 0 if there are fewer than two numbers).
# This is the pattern of LeetCode [164. Maximum Gap](https://leetcode.com/problems/maximum-gap/), which asks for O(n), so you can't just sort.
#
# Hint (pigeonhole principle): let the minimum be `lo` and the maximum `hi`. n numbers have n − 1 gaps between them with a total length of `hi − lo`,
# so the largest gap is at least the average. Split `[lo, hi]` into buckets of width `size = max(1, (hi − lo) // (n − 1))`.
# Two numbers in the same bucket differ by less than `size`, so they can't be the answer; the answer can only appear between "the maximum of one bucket" and "the minimum of the next non-empty bucket".
# So each bucket only needs to remember its minimum and maximum.

# %%
def max_gap(nums):
    """Return the largest difference between neighbors after sorting, in O(n)."""
    ### BEGIN SOLUTION
    n = len(nums)
    if n < 2:
        return 0
    lo, hi = min(nums), max(nums)
    if lo == hi:
        return 0
    size = max(1, (hi - lo) // (n - 1))     # bucket width is no more than the average gap
    count = (hi - lo) // size + 1
    mins, maxs = [None] * count, [None] * count
    for x in nums:
        b = (x - lo) // size
        mins[b] = x if mins[b] is None else min(mins[b], x)
        maxs[b] = x if maxs[b] is None else max(maxs[b], x)
    best, prev = 0, lo
    for b in range(count):
        if mins[b] is not None:             # skip empty buckets
            best = max(best, mins[b] - prev)
            prev = maxs[b]
    return best
    ### END SOLUTION

# %%
def max_gap_brute(nums):
    s = sorted(nums)
    return max((s[i + 1] - s[i] for i in range(len(s) - 1)), default=0)


check(max_gap, [(([],), 0), (([5],), 0), (([3, 6, 9, 1],), 3), (([10, 10, 10],), 0), (([1, 1000000],), 999999), (([1, 3, 100, 2],), 97)])
check(max_gap, random_cases(lambda rng: ([rng.randint(0, rng.choice([5, 100, 10 ** 9])) for _ in range(rng.randint(0, 40))],), max_gap_brute))

# %% [markdown]
# ## 6. Small experiment: how does a theoretical O(n) do when run in Python?
#
# Take 200,000 integers from 0 to 99 and compare your `counting_sort` and `radix_sort` with the built-in `sorted`.

# %%
import random
import time

data = [random.randint(0, 99) for _ in range(200000)]
for label, func in [("counting_sort", lambda d: counting_sort(d, 99)), ("radix_sort", radix_sort), ("built-in sorted", sorted)]:
    try:
        start = time.perf_counter()
        result = func(data)
        ms = (time.perf_counter() - start) * 1000
        print(f"{label:>15}: {ms:7.1f} ms, {'correct result' if result == sorted(data) else 'wrong result, take another look'}")
    except NotImplementedError:
        print(f"{label:>15}: ✏️ Finish the function above first, then come back and run this cell.")

# %% [markdown]
# You might find that the built-in `sorted` is still the fastest, maybe even several times faster. That doesn't mean the theory is wrong: `sorted` is written in C,
# so each step costs far less than a step of a Python loop, and it also has special speedups for data with lots of duplicates or partly sorted runs.
# An algorithm's growth rate matters, and so do the constant factors; you need to look at both. A counting sort written in C/C++ would clearly beat an ordinary comparison sort on this kind of data.
#
# ## What's next
#
# - CPE problem (CPE is a programming proficiency exam held in Taiwan that uses UVa problems): [a solution to UVa 11462 Age Sort](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva11462_age_sort.py) (ages only run from 1 to 99, a perfect fit for counting sort)
# - LeetCode: [164. Maximum Gap](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0164_maximum_gap.py) (solution comments are in Chinese)
# - The next notebook is `ch09-order-statistics.ipynb`: finding the k-th smallest without sorting everything.
