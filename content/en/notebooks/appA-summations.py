# %% [markdown]
# # Appendix A: Summations
#
# Companion article on the website: [Summations](https://algorithm.sectools.tw/en/math/summations/)
#
# 1. Arithmetic and geometric series: write the formulas yourself, then check them against a loop
# 2. Telescoping sums: let the terms in the middle cancel in pairs
# 3. Small experiment: trap the harmonic series, the sum of squares and ln n! between integrals
# 4. Exercise: the missing number (the LeetCode 268 pattern)
# 5. Challenge: the sum of all odd-length subarrays (the LeetCode 1588 pattern)

# %% [include] _check.py

# %% [markdown]
# ## 1. Arithmetic and geometric series
#
# - Arithmetic series: first term `first`, common difference `diff`, `count` terms in all. "Pair the ends": the first term plus the last, the second plus the second-to-last, and so on. Every pair has the same total,
#   so the sum = (first term + last term) × number of terms ÷ 2.
# - Geometric series: 1 + x + x² + … + xⁿ (n + 1 terms in all). Multiply it by x and subtract the original, and everything in the middle cancels,
#   leaving (xⁿ⁺¹ − 1) / (x − 1). Don't forget that x = 1 needs separate handling (then every term is 1).
#
# Here we use `Fraction` for fractions, so the answers are exact, with no floating-point error.

# %%
from fractions import Fraction

# %% site
def arithmetic_sum(first, diff, count):
    """The sum of first + (first + diff) + …, count terms in all. No loops allowed."""
    ### BEGIN SOLUTION
    if count == 0:
        return 0
    last = first + (count - 1) * diff
    return (first + last) * count // 2     # (first + last) × count ÷ 2; with integers it always divides evenly
    ### END SOLUTION


def geometric_sum(x, n):
    """1 + x + x² + … + xⁿ (n ≥ 0). x can be an integer or a Fraction. No loops allowed."""
    ### BEGIN SOLUTION
    if x == 1:
        return n + 1                       # every term is 1
    return Fraction(x ** (n + 1) - 1) / (x - 1)
    ### END SOLUTION

# %%
check(arithmetic_sum, [((1, 1, 100), 5050), ((3, 4, 5), 55), ((10, -3, 4), 22), ((7, 0, 6), 42), ((5, 2, 0), 0), ((1, 1, 1), 1)])
check(arithmetic_sum, random_cases(
    lambda rng: (rng.randint(-50, 50), rng.randint(-10, 10), rng.randint(0, 40)),
    lambda first, diff, count: sum(first + k * diff for k in range(count)),
))
check(geometric_sum, [((2, 0), 1), ((2, 3), 15), ((1, 9), 10), ((Fraction(1, 2), 3), Fraction(15, 8)), ((-1, 4), 1), ((3, 4), 121)])
check(geometric_sum, random_cases(
    lambda rng: (Fraction(rng.randint(-5, 5), rng.randint(1, 4)), rng.randint(0, 12)),
    lambda x, n: sum(Fraction(x) ** k for k in range(n + 1)),
))

# %% [markdown]
# A result used all the time in algorithms: when 0 < x < 1, the infinite geometric series 1 + x + x² + … = 1 / (1 − x).
# For example, 1 + 1/2 + 1/4 + … = 2: however many terms you add, it never goes over 2. This is the reason behind "if the work halves at every level, the total is just a constant times the first level."

# %%
try:
    for n in [1, 2, 5, 10, 20]:
        print(f"1 + 1/2 + … + (1/2)^{n:<2} = {float(geometric_sum(Fraction(1, 2), n)):.6f}")
except NotImplementedError:
    print("✏️ Finish geometric_sum above first, then come back and run this cell.")

# %% [markdown]
# ## 2. Telescoping sums
#
# 1/(k(k + 1)) splits into 1/k − 1/(k + 1). Add it up from k = 1 to n, and the terms in the middle cancel in pairs, leaving only the first and the last.
# Write `sum_inverse_products(n)` as a formula (no loops allowed), returning a Fraction.

# %%
def sum_inverse_products(n):
    """1/(1·2) + 1/(2·3) + … + 1/(n(n + 1)), computed as an exact fraction with a telescoping sum."""
    ### BEGIN SOLUTION
    return Fraction(1) - Fraction(1, n + 1)    # the first piece is 1/1, the last is 1/(n + 1)
    ### END SOLUTION

# %%
check(sum_inverse_products, [((1,), Fraction(1, 2)), ((2,), Fraction(2, 3)), ((99,), Fraction(99, 100))])
check(sum_inverse_products, random_cases(
    lambda rng: (rng.randint(1, 300),),
    lambda n: sum(Fraction(1, k * (k + 1)) for k in range(1, n + 1)),
))

# %% [markdown]
# ## 3. Small experiment: trap a sum between integrals
#
# If f is increasing, each term f(k) fits between two integrals: ∫ from k − 1 to k ≤ f(k) ≤ ∫ from k to k + 1.
# Add them all up, and you get an upper and a lower bound for the whole sum. For a decreasing f (such as 1/x), the directions flip.

# %%
import math

print("Harmonic series Hₙ = 1 + 1/2 + … + 1/n:")
for n in [10, 100, 1000, 10000]:
    H = sum(1 / k for k in range(1, n + 1))
    print(f"   n = {n:>5}: ln(n + 1) = {math.log(n + 1):7.4f} ≤ Hₙ = {H:7.4f} ≤ 1 + ln n = {1 + math.log(n):7.4f}")

print("Sum of squares 1² + 2² + … + n²:")
for n in [10, 100, 1000]:
    S = sum(k * k for k in range(1, n + 1))
    print(f"   n = {n:>4}: n³/3 = {n ** 3 / 3:14,.0f} ≤ {S:14,} ≤ ((n + 1)³ − 1)/3 = {((n + 1) ** 3 - 1) / 3:14,.0f}")

print("ln n! = ln 1 + ln 2 + … + ln n:")
for n in [10, 100, 1000]:
    L = sum(math.log(k) for k in range(1, n + 1))
    print(f"   n = {n:>4}: n ln n − n + 1 = {n * math.log(n) - n + 1:9.2f} ≤ {L:9.2f} ≤ (n + 1) ln(n + 1) − n = {(n + 1) * math.log(n + 1) - n:9.2f}")

# %% [markdown]
# In all three cases the bounds have the same order of growth, so you get the asymptotic answer right away: Hₙ = Θ(log n), Σk² = Θ(n³), log n! = Θ(n log n).
#
# **Nested loops are really sums.** In the code below, for example, the inner loop runs n − i times in round i, so the total is n + (n − 1) + … + 1 = n(n + 1)/2.

# %%
def count_inner_steps(n):
    steps = 0
    for i in range(n):
        for j in range(i, n):
            steps += 1
    return steps


for n in [5, 10, 100]:
    print(f"n = {n:>3}: actually ran {count_inner_steps(n):>5} times, formula n(n + 1)/2 = {n * (n + 1) // 2:>5}")

# %% [markdown]
# ## 4. Exercise: the missing number
#
# A list holds n of the n + 1 numbers 0, 1, 2, …, n (each at most once, in shuffled order), so exactly one is missing. Find out which one.
# Don't sort and don't use a set: the formula for an arithmetic series gives you 0 + 1 + … + n directly, and subtracting the list's sum gives the answer. O(n) time, O(1) extra space.
#
# This is the same kind of problem as LeetCode [268. Missing Number](https://leetcode.com/problems/missing-number/).

# %%
def missing_number(nums):
    """nums is 0 to n with one number missing (n = len(nums)). Return the missing one."""
    ### BEGIN SOLUTION
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)
    ### END SOLUTION

# %%
def make_missing_case(rng):
    n = rng.randint(1, 50)
    nums = list(range(n + 1))
    nums.remove(rng.randint(0, n))
    rng.shuffle(nums)
    return (nums,)


check(missing_number, [(([1],), 0), (([0],), 1), (([3, 0, 1],), 2), (([0, 1, 2, 3, 5, 6, 4, 8, 9],), 7)])
check(missing_number, random_cases(make_missing_case, lambda nums: next(x for x in range(len(nums) + 1) if x not in nums)))

# %% [markdown]
# ## 5. Challenge: the sum of all odd-length subarrays
#
# Given a list, add up the sums of all its contiguous subarrays whose length is odd. Brute force lists every subarray, which takes O(n³) or O(n²).
#
# Count it from another angle: **how many times does each element a[i] get added?** A subarray containing position i has i + 1 choices for its left end and n − i choices for its right end,
# so there are (i + 1)(n − i) such subarrays. The odd-length ones make up exactly "half, rounded up," that is, ((i + 1)(n − i) + 1) // 2 of them.
# Multiply each element by its count and add them up, and that's O(n).
#
# This is the same kind of problem as LeetCode [1588. Sum of All Odd Length Subarrays](https://leetcode.com/problems/sum-of-all-odd-length-subarrays/).
# This trick of "count how many times each element contributes instead" comes in handy for lots of summation problems.

# %%
def odd_length_subarray_sum(a):
    """Return the total of the sums of all odd-length contiguous subarrays of a. Please use the O(n) "contribution" approach."""
    ### BEGIN SOLUTION
    n = len(a)
    total = 0
    for i, x in enumerate(a):
        containing = (i + 1) * (n - i)          # number of subarrays that contain position i
        total += x * ((containing + 1) // 2)    # how many of them have odd length
    return total
    ### END SOLUTION

# %%
def odd_brute(a):
    n = len(a)
    return sum(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1) if (j - i) % 2 == 1)


check(odd_length_subarray_sum, [(([],), 0), (([5],), 5), (([1, 2],), 3), (([1, 4, 2, 5, 3],), 58), (([7, 7, 7],), 42)])
check(odd_length_subarray_sum, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(0, 25))],), odd_brute))

# %% [markdown]
# Why is the odd-length share exactly "half, rounded up"? Fix position i. A subarray reaches 0 to i cells to the left (L = i + 1 choices) and 0 to n − 1 − i cells to the right (R = n − i choices).
# Its length is "left reach + right reach + 1," so the length is odd exactly when the left and right reaches have the same parity.
#
# - If L is even, there are as many ways to reach an even number of cells to the left as an odd number, so whatever happens on the right, exactly half the combinations match in parity. The same goes when R is even.
# - If L and R are both odd, each side has one more "even reach" than "odd reach," and the count works out to (LR + 1)/2, one more than half.
#
# Put the two cases together and you get (LR + 1) // 2. A small exercise: count it yourself with n = 5, i = 1 (L = 2, R = 4; 8 subarrays contain it, and 4 of them have odd length).
#
# ## What's next
#
# - Related article on the website: [Divide and Conquer](https://algorithm.sectools.tw/en/basics/divide-and-conquer/) (adding up every level of a recursion tree is a summation problem)
# - The next notebook is `appB-sets.ipynb`: sets, relations, functions, graphs and trees.
