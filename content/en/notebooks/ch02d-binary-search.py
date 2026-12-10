# %% [markdown]
# # Binary Search
#
# Companion article: [Binary Search](https://algorithm.sectools.tw/en/searching/binary-search/)
#
# In this notebook you will:
#
# 1. Trace it once: watch how lo, mid and hi move
# 2. Write the standard binary search, `binary_search`
# 3. Handle repeated numbers: `lower_bound` and `upper_bound`
# 4. Binary search on the answer: the integer square root
# 5. Challenge: the smallest truck capacity (a LeetCode-style problem)

# %% [include] _check.py

# %% [markdown]
# ## 1. Trace it once
#
# The small tool below prints lo, mid and hi for every round. Run it first, then try changing the numbers and the target to your own.

# %%
def trace(a, target):
    lo, hi = 0, len(a) - 1
    step = 0
    while lo <= hi:
        step += 1
        mid = (lo + hi) // 2
        if a[mid] == target:
            verdict = "equal to the target, found it"
        elif a[mid] < target:
            verdict = f"smaller than {target}, so the answer can only be in the right half; lo moves to {mid + 1}"
        else:
            verdict = f"bigger than {target}, so the answer can only be in the left half; hi moves to {mid - 1}"
        print(f"Round {step}: lo = {lo}, hi = {hi}, mid = {mid}, A[mid] = {a[mid]}, {verdict}")
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    print(f"lo = {lo} has moved past hi = {hi}, so the range is empty: {target} is not in the array.")
    return -1


scores = [12, 25, 31, 47, 58, 63, 77, 84, 91]
trace(scores, 77)
print()
trace(scores, 50)

# %% [markdown]
# Look closely at the second example. Even though 50 is not found, `lo` stops at 4 when the loop ends, which is exactly "where 50 would go if you inserted it."
# This small observation turns into a very handy tool in section 3.
#
# ## 2. The standard binary search
#
# Finish `binary_search(a, target)`. `a` is sorted from small to large and has no repeated numbers. If you find `target`, return its position; if not, return −1.
# Please don't use `a.index` or `in`: they look at the items one by one, which defeats the whole point of binary search.

# %% site
def binary_search(a, target):
    """a is sorted from small to large with no repeats. Return the position of target, or -1 if it is not there."""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a) - 1
    while lo <= hi:                  # the range [lo, hi] still has numbers in it
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1             # mid and everything to its left are too small
        else:
            hi = mid - 1             # mid and everything to its right are too big
    return -1
    ### END SOLUTION

# %%
def linear_search(a, target):
    for i, x in enumerate(a):
        if x == target:
            return i
    return -1


def make_search(rng):
    a = sorted(rng.sample(range(-40, 40), rng.randint(0, 15)))
    return (a, rng.randint(-42, 42))


check(binary_search, [
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 77), 6),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 12), 0),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 91), 8),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 50), -1),
    (([], 3), -1),
    (([5], 5), 0),
    (([5], 4), -1),
    (([5], 6), -1),
])
check(binary_search, random_cases(make_search, linear_search))

# %% [markdown]
# Does it really look at only about log₂ n items? Let's count how many comparisons it makes in the worst case:

# %%
import math


def count_probes(a, target):
    lo, hi, probes = 0, len(a) - 1, 0
    while lo <= hi:
        probes += 1
        mid = (lo + hi) // 2
        if a[mid] == target:
            break
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return probes


for n in [100, 10_000, 1_000_000]:
    a = list(range(0, 2 * n, 2))
    worst = max(count_probes(a, t) for t in range(-1, 2 * n + 1, max(1, n // 500)))
    print(f"n = {n:>9,}: looked at most {worst} times, log₂ n ≈ {math.log2(n):.1f}")

# %% [markdown]
# ## 3. With repeated numbers: lower_bound and upper_bound
#
# If the array holds several copies of the same number, the standard version just returns "whichever one mid happens to land on first."
# In practice, the two "find the dividing line" functions below are used far more often. Both return a position between 0 and n:
#
# - `lower_bound(a, x)`: the first position whose value is **≥ x** (return n if everything is smaller than x).
# - `upper_bound(a, x)`: the first position whose value is **> x** (return n if nothing is bigger than x).
#
# For example, with `a = [2, 4, 4, 4, 7, 9]`: `lower_bound(a, 4) = 1` and `upper_bound(a, 4) = 4`.
# Subtract them and you get 3, the number of times 4 appears. When x is not there, the two are equal: `lower_bound(a, 5) = upper_bound(a, 5) = 4`.
#
# The key to writing them is to think of the range as **half-open**, [lo, hi): start with lo = 0 and hi = n.
# If `a[mid] < x`, neither mid nor anything to its left can be the answer, so `lo = mid + 1`. Otherwise mid might be the answer, so `hi = mid` (don't subtract one).
# When lo == hi, the range has shrunk to a single point, and that point is the answer.

# %% site
def lower_bound(a, x):
    """Return the first position i with a[i] >= x; if there is none, return len(a)."""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a)               # search range is [lo, hi); the answer can be as large as len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1             # mid is too small, so the answer is to the right
        else:
            hi = mid                 # mid might be the answer, so keep it
    return lo
    ### END SOLUTION


def upper_bound(a, x):
    """Return the first position i with a[i] > x; if there is none, return len(a)."""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:              # the only difference from lower_bound: equal to x also means go right
            lo = mid + 1
        else:
            hi = mid
    return lo
    ### END SOLUTION

# %%
def lower_brute(a, x):
    for i, v in enumerate(a):
        if v >= x:
            return i
    return len(a)


def upper_brute(a, x):
    for i, v in enumerate(a):
        if v > x:
            return i
    return len(a)


def make_dup(rng):
    a = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 14)))
    return (a, rng.randint(-1, 10))


dup = [2, 4, 4, 4, 7, 9]
check(lower_bound, [((dup, 4), 1), ((dup, 5), 4), ((dup, 1), 0), ((dup, 9), 5), ((dup, 10), 6), (([], 3), 0)])
check(upper_bound, [((dup, 4), 4), ((dup, 5), 4), ((dup, 1), 0), ((dup, 9), 6), ((dup, 10), 6), (([], 3), 0)])
check(lower_bound, random_cases(make_dup, lower_brute))
check(upper_bound, random_cases(make_dup, upper_brute))

# %% [markdown]
# With these two tools, many problems shrink to a line or two. Below we use them to answer three questions:
# How many times does a number appear? Where does it appear first and last (the kind of problem in LeetCode 34)? Where should it go if you insert it (the kind of problem in LeetCode 35)?

# %%
def first_and_last(a, x):
    left = lower_bound(a, x)
    if left == len(a) or a[left] != x:
        return (-1, -1)
    return (left, upper_bound(a, x) - 1)


try:
    marks = [3, 5, 5, 5, 8, 8, 12]
    for x in [5, 8, 6, 12]:
        print(f"{x:>2}: appears {upper_bound(marks, x) - lower_bound(marks, x)} times, "
              f"first and last positions {first_and_last(marks, x)}, insert position {lower_bound(marks, x)}")
except NotImplementedError:
    print("✏️ Finish lower_bound and upper_bound above first, then come back and run this cell.")

# %% [markdown]
# In Python's standard library module `bisect`, `bisect_left` is lower_bound and `bisect_right` is upper_bound.
# In contests or at work you can use them directly. But once you have written them yourself, you will understand why the boundaries are set up the way they are.
#
# ## 4. Binary search on the answer: the integer square root
#
# Binary search does not have to look inside an array. Whenever a problem has a monotone property, "no, no, …, no up to some point, then yes, yes, … from that point on,"
# you can use binary search to find that dividing point.
#
# Finish `int_sqrt(x)`: return the largest integer r with r² ≤ x (x ≥ 0). For example, `int_sqrt(10) = 3` and `int_sqrt(16) = 4`.
# This is the kind of problem in LeetCode 69. Please don't use `math.sqrt` or `** 0.5`: floating-point numbers lose precision when x is very large.
#
# Hint: for r = 0, 1, 2, …, the question "is r² ≤ x?" answers "yes, yes, …, yes, no, no, …".
# You are looking for the **last** "yes." You can use the range [0, x] and lean mid to the right: `mid = (lo + hi + 1) // 2`.
# That way, `lo = mid` never gets stuck in place.

# %%
def int_sqrt(x):
    """Return the largest integer r with r * r <= x."""
    ### BEGIN SOLUTION
    lo, hi = 0, x                    # the answer is always in [lo, hi] (when x is 0 or 1, the answer is x itself)
    while lo < hi:
        mid = (lo + hi + 1) // 2     # a right-leaning midpoint: the range still shrinks when lo = mid
        if mid * mid <= x:
            lo = mid                 # mid works, so the answer is mid or larger
        else:
            hi = mid - 1             # mid is too big
    return lo
    ### END SOLUTION

# %%
import math as _math

check(int_sqrt, [((0,), 0), ((1,), 1), ((2,), 1), ((10,), 3), ((16,), 4), ((99,), 9),
                 ((2 ** 31 - 1,), 46340), ((10 ** 30,), 10 ** 15), ((10 ** 30 - 1,), 10 ** 15 - 1)])
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 10 ** rng.randint(1, 18)),), _math.isqrt))

# %% [markdown]
# Even a number as big as 10³⁰ takes only about log₂(10³⁰) ≈ 100 rounds.
#
# ## 5. Challenge: the smallest truck capacity
#
# A delivery company needs to ship a row of packages in order, and `weights[i]` is the weight of package i. Each day one truck goes out.
# It loads the packages that have not been shipped yet **in order**, one at a time, as long as the total stays within the truck's capacity `cap`; anything that does not fit waits until the next day.
# To ship everything within `days` days, what is the smallest capacity the truck needs?
#
# This is the kind of problem in LeetCode 1011 (Capacity To Ship Packages Within D Days), and it uses the same idea as problem 875 about eating bananas.
#
# Break it into two steps:
#
# 1. First write `days_needed(weights, cap)`: with capacity cap, how many days does it take under the rules above?
# 2. As cap gets larger, the question "is cap enough?" answers "no, no, …, yes, yes." The answer is at least `max(weights)` (otherwise the heaviest package cannot fit on the truck)
#    and at most `sum(weights)` (everything goes out in one day). Find the **first** "yes" in this range.

# %%
def days_needed(weights, cap):
    """With a truck of capacity cap loading packages in order, how many days does it take to ship them all? (Assume cap >= max(weights).)"""
    ### BEGIN SOLUTION
    days, load = 1, 0
    for w in weights:
        if load + w > cap:           # it doesn't fit today, so it goes on tomorrow's truck
            days += 1
            load = 0
        load += w
    return days
    ### END SOLUTION


def min_capacity(weights, days):
    """Return the smallest capacity that ships every package within days days. weights has at least one package, and days >= 1."""
    ### BEGIN SOLUTION
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if days_needed(weights, mid) <= days:
            hi = mid                 # mid is enough, so the answer is mid or smaller
        else:
            lo = mid + 1             # mid is not enough
    return lo
    ### END SOLUTION

# %%
def min_capacity_brute(weights, days):
    cap = max(weights)
    while days_needed_brute(weights, cap) > days:
        cap += 1
    return cap


def days_needed_brute(weights, cap):
    """Another way to write it: cut out one whole day's worth of packages at a time."""
    days, i = 0, 0
    while i < len(weights):
        days += 1
        load = 0
        while i < len(weights) and load + weights[i] <= cap:
            load += weights[i]
            i += 1
    return days


def make_ship(rng):
    weights = [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]
    return (weights, rng.randint(1, len(weights)))


check(days_needed, [(([3, 5, 2, 6, 4], 8), 3), (([3, 5, 2, 6, 4], 7), 4), (([3, 5, 2, 6, 4], 10), 2), (([3, 5, 2, 6, 4], 20), 1), (([7], 7), 1)])
check(days_needed, random_cases(lambda rng: (lambda w: (w, rng.randint(max(w), sum(w))))(
    [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]), days_needed_brute))
check(min_capacity, [(([3, 5, 2, 6, 4], 3), 8), (([3, 5, 2, 6, 4], 2), 10), (([3, 5, 2, 6, 4], 1), 20), (([3, 5, 2, 6, 4], 5), 6), (([9], 1), 9)])
check(min_capacity, random_cases(make_ship, min_capacity_brute))

# %% [markdown]
# Why does binary search work here? The key is **monotonicity**: if a truck with capacity c can ship everything within days days, a bigger truck loading the same way
# can only fit more each day, so it can definitely finish too. As long as you can state that one sentence clearly, "binary search on the answer" is correct.
#
# The total time is O(n log S), where n is the number of packages and S is the total weight: binary search takes about log₂ S rounds, and each round computes the number of days in O(n).
#
# ## What's next
#
# - LeetCode (our solutions; comments in Chinese): [704. Binary Search](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0704_binary_search.py), [35. Search Insert Position](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0035_search_insert_position.py), [34. Find First and Last Position of Element in Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0034_find_first_and_last_position_of_element_in_sorted_array.py), [33. Search in Rotated Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0033_search_in_rotated_sorted_array.py), [875. Koko Eating Bananas](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0875_koko_eating_bananas.py), [69. Sqrt(x)](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0069_sqrtx.py), [278. First Bad Version](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0278_first_bad_version.py)
# - CPE problem (Taiwan's CPE programming exam): [our solution to UVa 10474](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10474_where_is_the_marble.py) (sort first, then use lower_bound for each query)
# - The next notebook is `ch03-big-o.ipynb`: you will use O, Ω and Θ to make statements like "log n is much smaller than n" precise.
