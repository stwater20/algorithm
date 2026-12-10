# %% [markdown]
# # Divide-and-Conquer
#
# Companion article: [Divide-and-Conquer](https://algorithm.sectools.tw/en/basics/divide-and-conquer/)
#
# 1. Watch how divide-and-conquer finds the "maximum subarray"
# 2. Write the divide-and-conquer `max_subarray_dc` yourself
# 3. Challenge: Kadane's algorithm in a single pass (LeetCode 53 style)
# 4. Write Strassen's matrix multiplication yourself, and check with real numbers that it works
# 5. Write `master_case` yourself: tell apart the three cases of the master theorem
# 6. Small experiment: the work on each level of a recursion tree, and the ratio T(2n) / T(n)

# %% [include] _check.py

# %% [markdown]
# ## 1. First, see it in action
#
# Maximum subarray: in a row of positive and negative numbers, find the "contiguous stretch" with the largest sum.
#
# The divide-and-conquer idea: cut the array into a left half and a right half. The best stretch can only be in one of three places: entirely in the left half, entirely in the right half, or across the middle.
# The two halves go to recursion; a stretch across the middle can be found by scanning once outward from the middle in each direction. Each extra level of indentation means the recursion went one level deeper.

# %%
def max_subarray_trace(a, lo=0, hi=None, depth=0):
    if hi is None:
        hi = len(a) - 1
    pad = "    " * depth
    if lo == hi:
        print(f"{pad}a[{lo}] = {a[lo]}: only one number, so the answer is {a[lo]}")
        return a[lo]
    mid = (lo + hi) // 2
    print(f"{pad}Working on a[{lo}..{hi}] = {a[lo:hi + 1]}, cutting between positions {mid} and {mid + 1}")
    left = max_subarray_trace(a, lo, mid, depth + 1)
    right = max_subarray_trace(a, mid + 1, hi, depth + 1)
    # Across the middle: add leftward from mid and rightward from mid + 1, remembering the largest totals
    s, best_left = 0, float("-inf")
    for i in range(mid, lo - 1, -1):
        s += a[i]
        best_left = max(best_left, s)
    s, best_right = 0, float("-inf")
    for j in range(mid + 1, hi + 1):
        s += a[j]
        best_right = max(best_right, s)
    cross = best_left + best_right
    answer = max(left, right, cross)
    print(f"{pad}left half {left}, right half {right}, across the middle {cross} → the answer for this range is {answer}")
    return answer


max_subarray_trace([2, -4, 3, -1, 2, -3, 4, -6])

# %% [markdown]
# ## 2. Write the divide-and-conquer version yourself
#
# First write `max_crossing(a, lo, mid, hi)`: return the largest sum of a contiguous stretch that "must contain both `a[mid]` and `a[mid + 1]`."
# Hint: on the left, keep a running total from `mid` down to `lo` and remember the largest value it reaches; on the right, do the same from `mid + 1` up to `hi`. The two maximums added together are the answer.
#
# Then write `max_subarray_dc(a, lo, hi)`: when only one number is left, return it directly; otherwise split in half, recurse, and return the largest of the three candidates.
# For this exercise, return only the "largest sum," not the position.

# %% site
def max_crossing(a, lo, mid, hi):
    """Return the largest sum of a contiguous stretch (within a[lo..hi]) that contains both a[mid] and a[mid + 1]."""
    ### BEGIN SOLUTION
    total, best_left = 0, float("-inf")
    for i in range(mid, lo - 1, -1):      # from the middle going left
        total += a[i]
        best_left = max(best_left, total)
    total, best_right = 0, float("-inf")
    for j in range(mid + 1, hi + 1):      # from the middle going right
        total += a[j]
        best_right = max(best_right, total)
    return best_left + best_right
    ### END SOLUTION


def max_subarray_dc(a, lo=0, hi=None):
    """Return the largest sum of a "contiguous, nonempty" subarray of a[lo..hi]. Divide-and-conquer, O(n log n)."""
    if hi is None:
        hi = len(a) - 1
    ### BEGIN SOLUTION
    if lo == hi:                          # only one number left
        return a[lo]
    mid = (lo + hi) // 2
    return max(max_subarray_dc(a, lo, mid),        # entirely in the left half
               max_subarray_dc(a, mid + 1, hi),    # entirely in the right half
               max_crossing(a, lo, mid, hi))       # across the middle
    ### END SOLUTION

# %%
def brute_max_subarray(a):
    """The most direct approach: add up every stretch."""
    return max(sum(a[i:j + 1]) for i in range(len(a)) for j in range(i, len(a)))


check(max_crossing, [
    (([2, -4, 3, -1, 2, -3, 4, -6], 0, 3, 7), 5),
    (([1, 2], 0, 0, 1), 3),
    (([-5, -1], 0, 0, 1), -6),
    (([4, -10, 1, 1, -10, 4], 0, 2, 5), 2),
])
check(max_subarray_dc, [
    (([5],), 5),
    (([-3, -1, -2],), -1),
    (([2, -4, 3, -1, 2, -3, 4, -6],), 5),
    (([1, 2, 3],), 6),
    (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6),
])
check(max_subarray_dc, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 30))],), brute_max_subarray))

# %% [markdown]
# ## 3. Challenge: Kadane, in a single pass
#
# Divide-and-conquer is easy to understand, but the maximum subarray actually has a faster O(n) solution. Walk from left to right once while keeping track of two numbers:
#
# - `cur`: the largest sum of a stretch that "must end at the current cell." When you see a new number `x`, there are only two choices: attach it to the stretch before (`cur + x`), or start over from `x` (`x`). Pick the larger one.
# - `best`: the largest `cur` seen along the way.
#
# This is exactly the problem type of LeetCode [53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/).

# %%
def kadane(a):
    """Return the maximum subarray sum of a (which has at least one number). Only one pass allowed, O(n)."""
    ### BEGIN SOLUTION
    cur = best = a[0]
    for x in a[1:]:
        cur = max(x, cur + x)     # keep going, or start over
        best = max(best, cur)
    return best
    ### END SOLUTION

# %%
check(kadane, [(([5],), 5), (([-3, -1, -2],), -1), (([2, -4, 3, -1, 2, -3, 4, -6],), 5), (([0, 0, 0],), 0), (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6)])
check(kadane, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 30))],), brute_max_subarray))

# %% [markdown]
# A speed comparison: brute force is O(n²) (using running sums here so it doesn't become O(n³)), divide-and-conquer is O(n log n), and Kadane is O(n).

# %%
import time


def brute_prefix(a):
    best = a[0]
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            best = max(best, s)
    return best


def timed(func, data):
    start = time.perf_counter()
    try:
        func(data)
    except NotImplementedError:
        return None
    return (time.perf_counter() - start) * 1000


for n in [500, 1000, 2000]:
    data = [random.randint(-100, 100) for _ in range(n)]
    row = [f"n = {n:>4}"]
    for label, func in [("brute force O(n²)", brute_prefix), ("divide-and-conquer O(n log n)", max_subarray_dc), ("Kadane O(n)", kadane)]:
        ms = timed(func, data)
        row.append(f"{label} {'(not written yet)' if ms is None else f'{ms:8.2f} ms'}")
    print("   ".join(row))

# %% [markdown]
# ## 4. Strassen's matrix multiplication
#
# Cut each of two n × n matrices into four n/2 × n/2 blocks:
#
# ```
# A = | A11 A12 |      B = | B11 B12 |
#     | A21 A22 |          | B21 B22 |
# ```
#
# Going straight by the definition takes 8 multiplications of smaller matrices (for example C11 = A11·B11 + A12·B21), so T(n) = 8T(n/2) + Θ(n²) = Θ(n³), which is no faster.
# Strassen's clever idea: first compute 7 "combined products," then put the answer back together with additions and subtractions, so T(n) = 7T(n/2) + Θ(n²) = Θ(n^log₂7) ≈ Θ(n^2.81).
#
# ```
# M1 = (A11 + A22)(B11 + B22)      C11 = M1 + M4 − M5 + M7
# M2 = (A21 + A22) B11             C12 = M3 + M5
# M3 = A11 (B12 − B22)             C21 = M2 + M4
# M4 = A22 (B21 − B11)             C22 = M1 − M2 + M3 + M6
# M5 = (A11 + A12) B22
# M6 = (A21 − A11)(B11 + B12)
# M7 = (A12 − A22)(B21 + B22)
# ```
#
# No need to memorize these! The point is that "7 is achievable," and in a moment we'll check with real numbers that it really works.
# First, here are small helpers for adding, subtracting, cutting into blocks and joining them back.

# %%
def mat_add(A, B):
    return [[x + y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_sub(A, B):
    return [[x - y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def naive_multiply(A, B):
    """Matrix multiplication straight from the definition, Θ(n³)."""
    n, m, p = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def split(M):
    """Cut an n × n matrix into four blocks."""
    h = len(M) // 2
    return ([row[:h] for row in M[:h]], [row[h:] for row in M[:h]],
            [row[:h] for row in M[h:]], [row[h:] for row in M[h:]])


def join(C11, C12, C21, C22):
    """Join four blocks back into one matrix."""
    top = [r1 + r2 for r1, r2 in zip(C11, C12)]
    bottom = [r1 + r2 for r1, r2 in zip(C21, C22)]
    return top + bottom


# First, with a 2 × 2 example, check by hand that the 7 products rebuild the right answer
A = [[1, 3], [7, 5]]
B = [[6, 8], [4, 2]]
a11, a12, a21, a22 = 1, 3, 7, 5
b11, b12, b21, b22 = 6, 8, 4, 2
m = [(a11 + a22) * (b11 + b22), (a21 + a22) * b11, a11 * (b12 - b22), a22 * (b21 - b11),
     (a11 + a12) * b22, (a21 - a11) * (b11 + b12), (a12 - a22) * (b21 + b22)]
print("M1 to M7 =", m)
print("Rebuilt:       ", [[m[0] + m[3] - m[4] + m[6], m[2] + m[4]], [m[1] + m[3], m[0] - m[1] + m[2] + m[5]]])
print("By definition: ", naive_multiply(A, B))

# %% [markdown]
# Now write it as a recursion: when the matrices are 1 × 1, multiply directly; otherwise cut each into four blocks, compute M1 to M7 (each one a recursive call to `strassen`), and join them back into C.

# %% site
def strassen(A, B):
    """A and B are n × n square matrices (n is a power of 2). Return A × B, doing only 7 recursive multiplications per level."""
    n = len(A)
    if n == 1:
        return [[A[0][0] * B[0][0]]]
    A11, A12, A21, A22 = split(A)
    B11, B12, B21, B22 = split(B)
    ### BEGIN SOLUTION
    M1 = strassen(mat_add(A11, A22), mat_add(B11, B22))
    M2 = strassen(mat_add(A21, A22), B11)
    M3 = strassen(A11, mat_sub(B12, B22))
    M4 = strassen(A22, mat_sub(B21, B11))
    M5 = strassen(mat_add(A11, A12), B22)
    M6 = strassen(mat_sub(A21, A11), mat_add(B11, B12))
    M7 = strassen(mat_sub(A12, A22), mat_add(B21, B22))
    C11 = mat_add(mat_sub(mat_add(M1, M4), M5), M7)
    C12 = mat_add(M3, M5)
    C21 = mat_add(M2, M4)
    C22 = mat_add(mat_add(mat_sub(M1, M2), M3), M6)
    ### END SOLUTION
    return join(C11, C12, C21, C22)

# %%
def make_square_pair(rng):
    n = 2 ** rng.randint(0, 3)          # 1, 2, 4 or 8
    rand_matrix = lambda: [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
    return (rand_matrix(), rand_matrix())


check(strassen, [
    (([[3]], [[-4]]), [[-12]]),
    (([[1, 3], [7, 5]], [[6, 8], [4, 2]]), [[18, 14], [62, 66]]),
    (([[1, 0], [0, 1]], [[9, 8], [7, 6]]), [[9, 8], [7, 6]]),
])
check(strassen, random_cases(make_square_pair, naive_multiply, count=60))

# %% [markdown]
# Count the "scalar multiplications": by the definition it's n³, and with Strassen it's 7 to the power log₂ n. The bigger n gets, the clearer the gap.
# In Python, though, Strassen's extra additions, subtractions and block-cutting take real time, so it only truly wins once n is very large. That's the difference between "asymptotically faster" and "actually faster."

# %%
for k in range(1, 8):
    n = 2 ** k
    print(f"n = {n:>3}: by definition {n ** 3:>9,} multiplications, Strassen {7 ** k:>9,}, ratio {7 ** k / n ** 3:.2f}")

big_a = [[random.randint(-9, 9) for _ in range(64)] for _ in range(64)]
big_b = [[random.randint(-9, 9) for _ in range(64)] for _ in range(64)]
for label, func in [("by definition", naive_multiply), ("Strassen", strassen)]:
    ms = timed(lambda d: func(*d), (big_a, big_b))
    print(f"64 × 64, {label}: {'(not written yet)' if ms is None else f'{ms:.0f} ms'}")

# %% [markdown]
# ## 5. The three cases of the master theorem
#
# Take the recurrence T(n) = a·T(n/b) + Θ(n^d) (a ≥ 1, b > 1, d ≥ 0). Each level down the recursion tree, the total work on a level becomes a / b^d times the level above:
#
# - a / b^d > 1: heavier and heavier going down, so **the leaves dominate**. Case 1, T(n) = Θ(n^(log_b a)).
# - a / b^d = 1: every level weighs the same. Case 2, T(n) = Θ(n^d log n).
# - a / b^d < 1: lighter and lighter going down, so **the root dominates**. Case 3, T(n) = Θ(n^d).
#
# Please write `master_case(a, b, d)` that returns 1, 2 or 3. Hint: just compare `a` with `b ** d`; no logarithms needed.

# %%
def master_case(a, b, d):
    """T(n) = a T(n/b) + Θ(n^d). Return the master theorem case number: 1, 2 or 3."""
    ### BEGIN SOLUTION
    leaves_vs_root = b ** d
    if a > leaves_vs_root:
        return 1
    if a == leaves_vs_root:
        return 2
    return 3
    ### END SOLUTION

# %%
import math


def master_case_by_log(a, b, d):
    """Another way to write it: compare log_b a with d directly (used to check answers)."""
    c = math.log(a) / math.log(b)
    if abs(c - d) < 1e-9:
        return 2
    return 1 if c > d else 3


check(master_case, [
    ((2, 2, 1), 2),   # merge sort
    ((1, 2, 0), 2),   # binary search
    ((8, 2, 2), 1),   # plain divide-and-conquer matrix multiplication
    ((7, 2, 2), 1),   # Strassen
    ((2, 2, 2), 3),
    ((3, 4, 1), 3),
    ((4, 2, 2), 2),
    ((2, 4, 0.5), 2),
])
check(master_case, random_cases(lambda rng: (rng.randint(1, 16), rng.randint(2, 5), rng.randint(0, 3)), master_case_by_log))

# %%
def power(e):
    """Write n^e in a friendlier way."""
    if e == 0:
        return "1"
    if e == 1:
        return "n"
    return f"n^{e:g}"


def theta_text(a, b, d):
    """Write the master theorem's conclusion as text."""
    try:
        case = master_case(a, b, d)
    except NotImplementedError:
        return "(write master_case first)"
    if case == 1:
        c = math.log(a) / math.log(b)
        return f"Θ({power(round(c)) if abs(c - round(c)) < 1e-9 else f'n^{c:.3f}'})"
    if case == 2:
        return "Θ(log n)" if d == 0 else f"Θ({power(d)} log n)"
    return f"Θ({power(d)})"


for a, b, d, name in [(2, 2, 1, "merge sort"), (1, 2, 0, "binary search"), (8, 2, 2, "plain divide-and-conquer matrix multiplication"), (7, 2, 2, "Strassen"), (3, 2, 1, "Karatsuba big-number multiplication"), (2, 2, 2, "a root-dominated example")]:
    recurrence = f"T(n) = {'' if a == 1 else a}T(n/{b}) + {power(d)}"
    print(f"{recurrence:<20} →  {theta_text(a, b, d):<14}({name})")

# %% [markdown]
# ## 6. Small experiment: each level of the recursion tree, and T(2n) / T(n)
#
# We compute T(n) directly by recursion (with T(1) = 1) and list the work on each level. Then we see how many times larger T(n) gets when n doubles:
# Θ(n) approaches 2 times, Θ(n log n) is a little more than 2 times, Θ(n²) approaches 4 times, and Θ(n^log₂7) approaches 7 times.

# %%
def levels(a, b, d, n):
    """Return the total work on each level of the recursion tree (the last level is the leaves, each leaf counting as 1)."""
    out, count, size = [], 1, n
    while size > 1:
        out.append(count * size ** d)
        count, size = count * a, size // b
    out.append(count)
    return out


def T(a, b, d, n):
    return 1 if n <= 1 else a * T(a, b, d, n // b) + n ** d


for a, b, d in [(2, 2, 1), (8, 2, 2), (2, 2, 2)]:
    lv = levels(a, b, d, 64)
    heavy = "every level weighs the same" if max(lv) == min(lv) else f"the heaviest is level {lv.index(max(lv))}"
    print(f"T(n) = {a}T(n/{b}) + {power(d)}, n = 64: levels {lv}, {heavy}, total {sum(lv):,}")

print()
for a, b, d in [(2, 2, 1), (7, 2, 2), (2, 2, 2)]:
    ratios = [T(a, b, d, 2 * n) / T(a, b, d, n) for n in (2 ** 8, 2 ** 10, 2 ** 12)]
    print(f"T(n) = {a}T(n/{b}) + {power(d)}: T(2n)/T(n) = " + ", ".join(f"{r:.3f}" for r in ratios))

# %% [markdown]
# In the first group (merge sort), every level is 64, all equally heavy; in the second, the levels get heavier going down and the leaves are the heaviest; in the third, the root is the heaviest.
# The ratios confirm the master theorem too: the first group is a little more than 2 times (the extra comes from the log n factor, and it slowly shrinks), the second approaches 7 times, and the third approaches 4 times.
#
# ## What's next
#
# - LeetCode: [53. Maximum Subarray](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0053_maximum_subarray.py), [50. Pow(x, n)](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0050_powx_n.py) (fast exponentiation is also divide-and-conquer: T(n) = T(n/2) + O(1)). The solution files' comments are in Traditional Chinese.
# - The next notebook is `ch05-probabilistic-analysis.ipynb`: analyzing algorithms with probability, and letting algorithms roll their own dice.
