# %% [markdown]
# # Getting Started: Prove It Right, Count How Fast It Is
#
# Companion article: [Getting Started](https://algorithm.sectools.tw/en/basics/getting-started/)
#
# This notebook walks you through using the three toolkits from the article with your own hands:
#
# 1. Loop invariants: write "the sentence that holds every round" as an `assert` and let the program check it for you
# 2. The RAM model: count how many times each line of insertion sort runs
# 3. Best, worst and average case: check the formulas with experiments
# 4. Divide and conquer and recurrences: merge sort and its recurrence T(n)
# 5. Challenge: solve the stock buying-and-selling problem with one loop invariant (a LeetCode-style problem)

# %% [include] _check.py

# %% [markdown]
# ## 1. Loop invariants
#
# For `find_max` in the article, the loop invariant is "before each round, best is the largest number in a[0..i−1]."
# We can write that sentence directly as an `assert`. If it ever fails in some round, the program stops and tells us.
# (Code you actually ship usually leaves these checks out because they take time, but while you are learning or debugging they are wonderfully handy.)

# %%
def find_max_checked(a):
    best = a[0]
    for i in range(1, len(a)):
        assert best == max(a[:i]), "the invariant no longer holds"   # check once before each round
        if a[i] > best:
            best = a[i]
    assert best == max(a)                              # termination: i has run to the end; plug it into the invariant
    return best


print(find_max_checked([23, 8, 41, 17, 56, 32, 9, 44]))

# %% [markdown]
# You can do the same for insertion sort. Its invariant has two parts: "a[0..i−1] is already sorted" and "it holds exactly the first i numbers from the original list."

# %% site
def insertion_sort(a):
    original = list(a)
    for i in range(1, len(a)):
        # Invariant: a[0..i−1] is the first i original numbers, in sorted order
        assert a[:i] == sorted(original[:i])
        key, j = a[i], i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]          # numbers bigger than key move one step right
            j -= 1
        a[j + 1] = key
    assert a == sorted(original)     # termination: the whole array is sorted
    return a


print(insertion_sort([31, 12, 45, 7, 26, 50, 19]))

# %% [markdown]
# ### Exercise 1: the second largest number
#
# Write `second_largest(a)`. It returns the second-to-last number of `a` after sorting it from small to large (`a` has at least two numbers;
# if the largest number appears twice, the second largest is that same number, so for `[5, 9, 9]` the answer is 9).
#
# The rules: walk from left to right only **once**, no sorting, and no `max` or `sorted`.
#
# Hint: use two variables `first ≥ second` and make them satisfy this loop invariant:
# "Before each round, `first` and `second` are the two largest numbers in a[0..i−1] after sorting."
# For initialization, set them using a[0] and a[1]. For maintenance, think about the three places the new a[i] could fall.

# %%
def second_largest(a):
    """Return sorted(a)[-2], but in a single pass and without sorting."""
    ### BEGIN SOLUTION
    first, second = max(a[0], a[1]), min(a[0], a[1])   # initialization: we have seen a[0..1]
    for i in range(2, len(a)):
        x = a[i]
        if x >= first:               # a new largest value; the old largest drops to second
            first, second = x, first
        elif x > second:             # it falls between the two, so only second changes
            second = x
        # otherwise x is smaller than second, and neither one needs to change
    return second
    ### END SOLUTION

# %%
check(second_largest, [
    (([3, 7],), 3),
    (([7, 3],), 3),
    (([5, 9, 9],), 9),
    (([23, 8, 41, 17, 56, 32, 9, 44],), 44),
    (([4, 4, 4],), 4),
    (([-5, -2, -9],), -5),
    (([1, 2, 3, 4, 5],), 4),
    (([5, 4, 3, 2, 1],), 4),
])
check(second_largest, random_cases(
    lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(2, 12))],),
    lambda a: sorted(a)[-2],
))

# %% [markdown]
# ## 2. Counting the cost line by line
#
# The article writes insertion sort so that each line does exactly one thing, and records in a table how many times lines 2 through 8 run:
#
# ```
# 1  def insertion_sort(a):
# 2      for i in range(1, len(a)):
# 3          key = a[i]
# 4          j = i - 1
# 5          while j >= 0 and a[j] > key:
# 6              a[j + 1] = a[j]
# 7              j -= 1
# 8          a[j + 1] = key
# ```
#
# The counting rules are the same as in the article:
#
# - The `for` on line 2 is checked once before each round, plus one last check that finds "there is no next i," so n times in total.
# - The `while` on line 5 counts once for every check, including the final check that fails.
#
# Write `insertion_counts(a)`. Actually run insertion sort (on a copy of `a`) and return a list of length 7
# holding how many times lines 2, 3, 4, 5, 6, 7 and 8 ran, in that order. `a` has at least one number.

# %%
def insertion_counts(a):
    """Return the run counts for [line 2, line 3, ..., line 8]."""
    ### BEGIN SOLUTION
    a = list(a)
    cnt = [0] * 7
    for i in range(1, len(a)):
        cnt[0] += 1                  # line 2: the check before this round
        key = a[i]
        cnt[1] += 1                  # line 3
        j = i - 1
        cnt[2] += 1                  # line 4
        while True:
            cnt[3] += 1              # line 5: every check counts once
            if not (j >= 0 and a[j] > key):
                break
            a[j + 1] = a[j]
            cnt[4] += 1              # line 6
            j -= 1
            cnt[5] += 1              # line 7
        a[j + 1] = key
        cnt[6] += 1                  # line 8
    cnt[0] += 1                      # line 2: the final "there is no next i" check
    return cnt
    ### END SOLUTION

# %% [markdown]
# How can you check your answer? Here is a different way to get the same numbers. In round i, the numbers that shift right are exactly "the numbers to the left of a[i] that are bigger than it."
# So if you add up, for every position, how many bigger numbers sit to its left (this is the number of inversions, which you will meet again in the bubble sort article), you get the counts for lines 6 and 7.
# Line 5 does one more check per round than the number of shifts.

# %%
def counts_by_formula(a):
    n = len(a)
    shifts = sum(1 for i in range(n) for j in range(i) if a[j] > a[i])
    return [n, n - 1, n - 1, shifts + (n - 1), shifts, shifts, n - 1]


check(insertion_counts, [
    (([24, 9, 37, 15, 8, 42, 30],), [7, 6, 6, 15, 9, 9, 6]),
    (([1, 2, 3, 4, 5, 6, 7],), [7, 6, 6, 6, 0, 0, 6]),       # best case: total 31 = 5n − 4
    (([7, 6, 5, 4, 3, 2, 1],), [7, 6, 6, 27, 21, 21, 6]),    # worst case: total 94
    (([42],), [1, 0, 0, 0, 0, 0, 0]),
    (([3, 1, 2, 5, 4],), [5, 4, 4, 7, 3, 3, 4]),
])
check(insertion_counts, random_cases(
    lambda rng: ([rng.randint(0, 30) for _ in range(rng.randint(1, 12))],),
    counts_by_formula,
))

# %% [markdown]
# ## 3. Best, worst and average case
#
# Using formulas, the article works out that when every line costs 1, the best case is 5n − 4 and the worst case is (3/2)n² + (7/2)n − 4.
# Check this with your `insertion_counts`, then run a random experiment to see whether the number of shifts in the "average case" is close to n(n − 1)/4.

# %%
import random

try:
    for n in [5, 10, 20, 40]:
        best = sum(insertion_counts(list(range(n))))
        worst = sum(insertion_counts(list(range(n, 0, -1))))
        print(f"n = {n:>2}: best {best:>5} (formula {5 * n - 4:>5}), worst {worst:>5} (formula {(3 * n * n + 7 * n - 8) // 2:>5})")

    print()
    rng = random.Random(2)
    for n in [10, 20, 40, 80]:
        trials = 2000
        total = 0
        for _ in range(trials):
            perm = list(range(n))
            rng.shuffle(perm)
            total += insertion_counts(perm)[4]       # the count for line 6 = the number of shifts
        print(f"n = {n:>2}: average shifts on a random permutation {total / trials:8.1f}, n(n − 1)/4 = {n * (n - 1) / 4:8.1f}")
except NotImplementedError:
    print("✏️ Finish insertion_counts above first, then come back and run this cell.")

# %% [markdown]
# The average number of shifts is about half of the worst case, n(n − 1)/2, but it is still on the order of n².
# "Why exactly half?" gets a full explanation with the probabilistic analysis in Chapter 5.
#
# ## 4. Divide and conquer and recurrences
#
# Below is the merge sort from the article. At each step, `merge` looks only at the top number of each of the two piles and takes the smaller one.
# Its loop invariant is: "Before each step, `out` holds the smallest numbers from the two piles, already in sorted order."

# %% site
def merge(left, right):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:      # on a tie, take from the left to keep the sort stable
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]  # one pile is used up, so attach the other one as is


def merge_sort(a):
    if len(a) <= 1:                  # only 1 left: no more splitting needed
        return a
    mid = (len(a) + 1) // 2          # the left half takes ⌈n/2⌉ numbers
    left = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    return merge(left, right)


print(merge([3, 15, 24], [8, 9, 30, 37]))
print(merge_sort([24, 9, 37, 15, 8, 42, 30]))

# %% [markdown]
# ### Exercise 2: the recurrence for merge sort
#
# The article writes the number of steps merge sort takes as a recurrence:
#
# - T(1) = 1
# - T(n) = T(⌈n/2⌉) + T(⌊n/2⌋) + n, for n ≥ 2
#
# Write `merge_sort_work(n)` to compute T(n). Recursion is the most direct way: in Python, ⌈n/2⌉ can be written `(n + 1) // 2`, and ⌊n/2⌋ is `n // 2`.

# %%
def merge_sort_work(n):
    """Return T(n) according to the recurrence."""
    ### BEGIN SOLUTION
    if n <= 1:
        return 1
    return merge_sort_work((n + 1) // 2) + merge_sort_work(n // 2) + n
    ### END SOLUTION

# %% [markdown]
# To check it, we use the recursion tree from the article: list the subproblem sizes level by level, let each node of size s cost s steps on its own (size 1 costs 1 step), and add everything up.

# %%
def work_by_tree(n):
    total, level = 0, [n]
    while level:
        total += sum(level)                       # each node on this level costs "its own size" in steps (size 1 also happens to be 1)
        level = [half for s in level if s > 1 for half in ((s + 1) // 2, s // 2)]
    return total


check(merge_sort_work, [((1,), 1), ((2,), 4), ((3,), 8), ((6,), 22), ((8,), 32), ((11,), 50), ((16,), 80)])
check(merge_sort_work, random_cases(lambda rng: (rng.randint(1, 3000),), work_by_tree))

# %%
import math

try:
    print("When n is a power of 2, T(n) should equal n log₂ n + n exactly:")
    for k in range(1, 11):
        n = 2 ** k
        print(f"  n = {n:>4}: T(n) = {merge_sort_work(n):>6}, n log₂ n + n = {n * k + n:>6}")
    print("\nCompared with the worst case of insertion sort (every line costs 1):")
    for n in [8, 64, 1000, 10 ** 6]:
        ins = (3 * n * n + 7 * n - 8) // 2
        print(f"  n = {n:>9,}: insertion sort worst case {ins:>16,}, merge sort {merge_sort_work(n):>12,}")
except NotImplementedError:
    print("✏️ Finish merge_sort_work above first, then come back and run this cell.")

# %% [markdown]
# ## 5. Challenge: buy low, sell high
#
# `prices[d]` is the price of a stock on day d. You may pick one day to buy and a later day to sell (once each). What is the most you can earn?
# If no choice makes money, return 0. This is the same kind of problem as LeetCode [121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/).
#
# Trying every (buy, sell) pair takes O(n²). Write an O(n) version that walks through once, and think carefully about its loop invariant:
#
# "Before each round (before looking at day d), `lowest` is the lowest price in prices[0..d−1], and `best` is the most money you can make by buying and selling within the first d days."
#
# For maintenance, ask yourself: if you sell on day d, which day is the best one to have bought?

# %%
def max_profit(prices):
    """With one buy and one sell, what is the most you can earn? Return 0 if you cannot make money."""
    ### BEGIN SOLUTION
    if not prices:
        return 0
    lowest, best = prices[0], 0      # initialization: we have only seen day 0, so we cannot sell yet
    for d in range(1, len(prices)):
        best = max(best, prices[d] - lowest)   # selling on day d, the best day to buy is the lowest day before it
        lowest = min(lowest, prices[d])
    return best                      # termination: we have looked at every day
    ### END SOLUTION

# %%
def max_profit_brute(prices):
    best = 0
    for buy in range(len(prices)):
        for sell in range(buy + 1, len(prices)):
            best = max(best, prices[sell] - prices[buy])
    return best


check(max_profit, [
    (([8, 3, 6, 1, 5, 4],), 4),       # buy at 1 on day 3, sell at 5 on day 4
    (([9, 7, 4, 2],), 0),             # it only goes down, so don't buy
    (([2, 4, 1, 7],), 6),             # the lowest price comes later, but there is an even higher price after it
    (([5],), 0),
    (([],), 0),
    (([3, 3, 3],), 0),
])
check(max_profit, random_cases(
    lambda rng: ([rng.randint(1, 50) for _ in range(rng.randint(0, 15))],),
    max_profit_brute,
))

# %% [markdown]
# Pay attention to the order of the two lines in the maintenance step: first use the lowest price from *before today* to compute the profit of selling today, then update the lowest price.
# If you update the lowest price first, you might buy and sell on the same day. The result happens to still be right (the profit is 0), but the invariant becomes hard to state clearly.
#
# ## What's next
#
# - LeetCode: [121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) (the kind of problem in the section 5 challenge), [147. Insertion Sort List](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0147_insertion_sort_list.py), [912. Sort an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0912_sort_an_array.py) (our solutions; comments in Chinese)
# - The next notebook is `ch02a-insertion-sort.ipynb`: you will get more comfortable writing insertion sort, and see how fast it is when the data is almost sorted.
