# %% [markdown]
# # Matrix Operations: Solving Linear Systems, LUP Decomposition and Least Squares
#
# Companion article: [Matrix Operations](https://algorithm.sectools.tw/en/topics/matrix-operations/)
#
# 1. Use fractions (`Fraction`) to watch "elimination" grow L and U
# 2. Write forward and back substitution yourself: solving triangular systems
# 3. Write `lup_decompose` yourself: LUP decomposition with partial pivoting
# 4. Solve systems and invert matrices with LUP
# 5. A small experiment: what floating-point numbers do when you skip the row swap
# 6. Least squares: find the line that best fits some data
# 7. Challenge: exact integer determinants (a judge-problem favorite)

# %% [include] _check.py

# %% [markdown]
# ## 0. Small tools used in this notebook
#
# Python's built-in `fractions.Fraction` does fraction arithmetic with "no error at all," which makes it perfect for learning elimination:
# every number computed along the way is exact, so a 1/3 you see really is one third.
#
# The small functions below are "slow but always right" brute-force solvers that we'll use to check your code:
# `det_bruteforce` adds up all n! products straight from the definition of the determinant, and `cramer_solve` solves a system with Cramer's rule.
# Both are O(n · n!), so they only suit very small matrices, but they're just right for checking answers.

# %%
from fractions import Fraction
from itertools import permutations


def to_fractions(M):
    """Turn every entry of an integer matrix (or vector) into a Fraction."""
    if M and isinstance(M[0], list):
        return [[Fraction(v) for v in row] for row in M]
    return [Fraction(v) for v in M]


def mat_mul(A, B):
    """Ordinary matrix multiplication: (m × k) times (k × n)."""
    return [[sum(A[i][t] * B[t][j] for t in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def show(M, name=""):
    """Print a matrix neatly aligned; fractions are written as a/b."""
    if name:
        print(name)
    text = [[str(v) for v in row] for row in M]
    width = max(len(s) for row in text for s in row)
    for row in text:
        print("  [ " + "  ".join(s.rjust(width) for s in row) + " ]")


def det_bruteforce(A):
    """Straight from the definition: add up the product for every permutation (with its sign)."""
    n = len(A)
    total = 0
    for p in permutations(range(n)):
        inversions = sum(1 for i in range(n) for j in range(i + 1, n) if p[i] > p[j])
        term = -1 if inversions % 2 else 1
        for i in range(n):
            term *= A[i][p[i]]
        total += term
    return total


def cramer_solve(A, b):
    """Cramer's rule: x[j] = det(A with column j replaced by b) / det(A). Only for very small matrices."""
    d = Fraction(det_bruteforce(A))
    n = len(A)
    return [Fraction(det_bruteforce([[b[i] if c == j else A[i][c] for c in range(n)] for i in range(n)])) / d for j in range(n)]


def random_invertible(rng, n, lo=-6, hi=6):
    """Randomly generate an n × n integer matrix whose determinant is not 0."""
    while True:
        A = [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]
        if det_bruteforce(A) != 0:
            return A


show(mat_mul([[1, 2], [3, 4]], [[0, 1], [1, 0]]), "Quick test: [[1, 2], [3, 4]] times the matrix that swaps two columns")
print("det_bruteforce([[1, 2], [3, 4]]) =", det_bruteforce([[1, 2], [3, 4]]))

# %% [markdown]
# ## 1. Watch "elimination" grow L and U
#
# We'll use the example from the article: three equations in three unknowns. Each round uses the number on the diagonal as the pivot
# and clears the numbers below it to 0 one by one. Writing down the "multipliers" used for elimination gives you the contents of L.

# %%
def lu_trace(A):
    """Gaussian elimination without row swaps, printed step by step. Returns (L, U) at the end."""
    n = len(A)
    U = to_fractions(A)
    L = [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(n):
        print(f"--- Round {k}: the pivot is U[{k}][{k}] = {U[k][k]} ---")
        for i in range(k + 1, n):
            m = U[i][k] / U[k][k]
            L[i][k] = m
            for j in range(k, n):
                U[i][j] -= m * U[k][j]
            print(f"  row {i} minus {m} times row {k} → {[str(v) for v in U[i]]}")
    return L, U


A_page = [[2, 1, -1], [4, 5, -3], [-2, 5, 2]]
L_page, U_page = lu_trace(A_page)
show(L_page, "L =")
show(U_page, "U =")
print("Does L × U equal the original A?", mat_mul(L_page, U_page) == A_page)

# %% [markdown]
# ## 2. Forward and back substitution: triangular systems are the easiest
#
# - **Forward substitution**: L is lower-triangular, so equation 0 has only one unknown. Solve it, plug it into equation 1, which then also has only one unknown left, and so on, all the way down.
#   Our L has 1s all along its diagonal, so `y[i] = b[i] − (L[i][0]·y[0] + … + L[i][i−1]·y[i−1])`.
# - **Back substitution**: U is upper-triangular, so the last equation has only one unknown, and we solve from the bottom up:
#   `x[i] = (y[i] − (U[i][i+1]·x[i+1] + … )) / U[i][i]`.
#
# Both are O(n²): unknown number i takes about i multiplications.
#
# ✏️ Write these two functions. If the numbers passed in are `Fraction`s, dividing with `/` gives exact fractions too.

# %% site
def forward_substitution(L, b):
    """L is lower-triangular with 1s on its diagonal (the diagonal entries are never used). Return y with L y = b."""
    ### BEGIN SOLUTION
    n = len(b)
    y = [0] * n
    for i in range(n):
        s = sum(L[i][j] * y[j] for j in range(i))           # the y's already found above
        y[i] = b[i] - s
    return y
    ### END SOLUTION


def back_substitution(U, y):
    """U is upper-triangular with no zeros on its diagonal. Return x with U x = y."""
    ### BEGIN SOLUTION
    n = len(y)
    x = [0] * n
    for i in reversed(range(n)):
        s = sum(U[i][j] * x[j] for j in range(i + 1, n))     # the x's already found below
        x[i] = (y[i] - s) / U[i][i]
    return x
    ### END SOLUTION

# %%
def make_lower_case(rng):
    n = rng.randint(1, 5)
    L = [[Fraction(1) if i == j else Fraction(rng.randint(-5, 5)) if j < i else Fraction(0) for j in range(n)] for i in range(n)]
    b = [Fraction(rng.randint(-9, 9)) for _ in range(n)]
    return (L, b)


def make_upper_case(rng):
    n = rng.randint(1, 5)
    U = [[Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])) if i == j else Fraction(rng.randint(-5, 5)) if j > i else Fraction(0)
          for j in range(n)] for i in range(n)]
    y = [Fraction(rng.randint(-9, 9)) for _ in range(n)]
    return (U, y)


check(forward_substitution, [
    (([[1, 0, 0], [2, 1, 0], [-1, 2, 1]], [1, 5, 14]), [1, 3, 9]),       # the article's example
    (([[1]], [7]), [7]),
    (([[1, 0], [Fraction(1, 2), 1]], [4, 5]), [4, 3]),
])
check(forward_substitution, random_cases(make_lower_case, cramer_solve))
check(back_substitution, [
    (([[2, 1, -1], [0, 3, -1], [0, 0, 3]], to_fractions([1, 3, 9])), [1, 2, 3]),   # the article's example
    (([[4]], [Fraction(2)]), [Fraction(1, 2)]),
    (([[1, 1], [0, 2]], to_fractions([3, 1])), [Fraction(5, 2), Fraction(1, 2)]),
])
check(back_substitution, random_cases(make_upper_case, cramer_solve))

# %% [markdown]
# ## 3. LUP decomposition with partial pivoting
#
# In each round k:
#
# 1. In column k, from row k down, find the number with the **largest absolute value** and make it the pivot (partial pivoting). If they're all 0, the matrix is singular, so raise a `ValueError`.
# 2. Swap the pivot's row up to row k. `U`, `L` (the multipliers already computed) and `perm` (which original row each row came from) must be swapped **together**.
# 3. For each row i below: the multiplier is `L[i][k] = U[i][k] / U[k][k]`; subtract that many copies of row k from row i.
#
# When you're done, fill L's diagonal with 1s. Return `(L, U, perm)`; they satisfy "row i of L·U = row perm[i] of A," in other words PA = LU.
#
# Hint: `max(range(k, n), key=lambda i: abs(U[i][k]))` finds the pivot's row in one line, and `for M in (U, L, perm): M[k], M[r] = M[r], M[k]` swaps all three at once.
# This is written the same way as the code next to the LUP visualization on the website.

# %% site
def lup_decompose(A):
    """LUP decomposition with partial pivoting. Returns (L, U, perm) with row i of L·U = row perm[i] of A."""
    n = len(A)
    ### BEGIN SOLUTION
    U = [[Fraction(v) for v in row] for row in A]           # gradually becomes U
    L = [[Fraction(0)] * n for _ in range(n)]
    perm = list(range(n))                                   # which original row each row is
    for k in range(n):
        r = max(range(k, n), key=lambda i: abs(U[i][k]))    # largest absolute value is the pivot
        if U[r][k] == 0:
            raise ValueError("singular matrix: no unique solution")
        for M in (U, L, perm):                              # swap whole rows
            M[k], M[r] = M[r], M[k]
        for i in range(k + 1, n):
            L[i][k] = U[i][k] / U[k][k]                     # multiplier
            for j in range(k, n):
                U[i][j] -= L[i][k] * U[k][j]
    for i in range(n):
        L[i][i] = Fraction(1)                               # fill the diagonal with 1s
    return L, U, perm
    ### END SOLUTION

# %%
def lup_works(A):
    """Check what lup_decompose returns: right shapes, no multiplier above 1, and PA = LU. A singular matrix must raise ValueError."""
    n = len(A)
    try:
        L, U, perm = lup_decompose(A)
    except ValueError:
        return "singular matrix"
    if sorted(perm) != list(range(n)):
        return "perm is not a permutation of 0 to n − 1"
    for i in range(n):
        for j in range(n):
            if j < i and U[i][j] != 0:
                return "U is not upper-triangular"
            if j > i and L[i][j] != 0:
                return "L is not lower-triangular"
            if j == i and L[i][j] != 1:
                return "L's diagonal is not all 1s"
            if j < i and abs(L[i][j]) > 1:
                return "a multiplier has absolute value above 1: the pivot was not the largest"
    LU = mat_mul(L, U)
    if any(LU[i] != [Fraction(v) for v in A[perm[i]]] for i in range(n)):
        return "L·U doesn't match A after the row swaps"
    return True


check(lup_works, [
    (([[2, 1, -1], [4, 5, -3], [-2, 5, 2]],), True),
    (([[0, 2, 1], [1, 1, 2], [2, 1, 1]],), True),          # a 0 in the top-left corner: a swap is a must
    (([[1, -1, -1], [-2, 5, 5], [-2, 2, 4]],), True),
    (([[5]],), True),
    (([[1, 2, 3], [2, 4, 6], [1, 0, 1]],), "singular matrix"),
    (([[0, 0], [0, 0]],), "singular matrix"),
], name="lup_decompose")
check(lup_works, random_cases(lambda rng: (random_invertible(rng, rng.randint(1, 5)),), lambda A: True), name="lup_decompose")

# %% [markdown]
# ## 4. Solving systems and inverting matrices with LUP
#
# Once the matrix is factored, solving Ax = b takes just two steps: reorder b according to `perm` (giving Pb), then substitute forward and back.
# The `lup_solve` and `inverse` below are already written for you; they use the three functions you wrote above.
#
# Inverting a matrix: column j of A⁻¹ is the solution of Ax = eⱼ (where eⱼ is column j of the identity matrix).
# The factorization happens only **once** (O(n³)); after that, solving each of the n systems costs O(n²), so the total is still O(n³).

# %%
def lup_solve(A, b):
    """Solve A x = b with an LUP decomposition."""
    L, U, perm = lup_decompose(A)
    pb = [Fraction(b[p]) for p in perm]                      # Pb: b is reordered along with the rows
    return back_substitution(U, forward_substitution(L, pb))


def inverse(A):
    """Factor once, solve n systems, and put the inverse together."""
    n = len(A)
    L, U, perm = lup_decompose(A)
    columns = []
    for j in range(n):
        e = [Fraction(int(i == j)) for i in range(n)]       # column j of the identity matrix
        y = forward_substitution(L, [e[p] for p in perm])
        columns.append(back_substitution(U, y))
    return [[columns[j][i] for j in range(n)] for i in range(n)]


def make_system(rng):
    A = random_invertible(rng, rng.randint(1, 4))
    return (A, [rng.randint(-9, 9) for _ in A])


check(lup_solve, [(([[2, 1, -1], [4, 5, -3], [-2, 5, 2]], [1, 5, 14]), [1, 2, 3])])
check(lup_solve, random_cases(make_system, cramer_solve, count=100))
check(lambda A: mat_mul(A, inverse(A)) == [[int(i == j) for j in range(len(A))] for i in range(len(A))],
      random_cases(lambda rng: (random_invertible(rng, rng.randint(1, 4)),), lambda A: True, count=100), name="inverse")

try:
    show(inverse([[2, 1, -1], [4, 5, -3], [-2, 5, 2]]), "The inverse of the article's example:")
except NotImplementedError:
    print("✏️ Finish forward_substitution, back_substitution and lup_decompose above first, then come back and run this cell.")

# %% [markdown]
# ## 5. A small experiment: what floating-point numbers do when you skip the row swap
#
# The system ε·x + y = 1, x + y = 2 has an answer very close to x = 1, y = 1.
# If you use the tiny ε directly as the pivot, the multiplier is 1/ε, which is huge, and when you compute with ordinary floating-point numbers (`float`), small numbers like 1 and 2 get "swallowed."
# After a row swap, the pivot is 1, the multiplier is just ε, and everything stays calm. You don't need to write any code for this experiment; just run it.

# %%
def solve_without_pivot(eps):
    m = 1 / eps                       # a huge multiplier
    u = 1 - m                         # bottom-right entry of U
    c = 2 - m                         # right-hand side after elimination
    y = c / u
    x = (1 - y) / eps
    return x, y


def solve_with_pivot(eps):
    m = eps                           # after the swap, the multiplier is tiny
    u = 1 - m
    c = 1 - 2 * eps
    y = c / u
    x = 2 - y
    return x, y


print(f"{'ε':>8} | {'x without a row swap':>22} | {'x with a row swap':>20}")
for k in (4, 8, 12, 15, 16, 17, 20):
    eps = 10.0 ** -k
    print(f"{'1e-' + str(k):>8} | {solve_without_pivot(eps)[0]:>22.15f} | {solve_with_pivot(eps)[0]:>20.15f}")

# %% [markdown]
# In the "without a row swap" column, visible errors start showing up around ε = 10⁻⁸, and from 10⁻¹⁷ on it simply computes x = 0, which is completely wrong.
# Computing with `Fraction` avoids this problem, but real-world numerical computing almost always uses floating point, so "pick the pivot with the largest absolute value" is a must-have habit.

# %% [markdown]
# ## 6. Least squares: find the line that best fits some data
#
# Given n data points (xᵢ, yᵢ), we want a line y = m·x + c that makes "the sum of squared residuals" ∑ (yᵢ − m·xᵢ − c)² as small as possible.
# Write the unknowns as [c, m] and let each row of the design matrix A be [1, xᵢ]. The best coefficients satisfy the **normal equations**:
#
# ```
# AᵀA · [c, m] = Aᵀ y
# [  n     ∑x  ] [c]   [ ∑y  ]
# [ ∑x    ∑x²  ] [m] = [ ∑xy ]
# ```
#
# ✏️ Write `least_squares_line(points)` that returns `(m, c)`, computed exactly with `Fraction`.
# It's only 2 × 2, so you can eliminate directly (or use Cramer's rule); if you'd like the practice, you can also call the `lup_solve` you already have.
# Every test is guaranteed to have at least two different x values, so the answer is unique.

# %% site
def least_squares_line(points):
    """points is [(x, y), ...]. Return (m, c): the line y = m·x + c with the smallest sum of squared residuals."""
    ### BEGIN SOLUTION
    n = len(points)
    sx = sum(Fraction(x) for x, _ in points)
    sy = sum(Fraction(y) for _, y in points)
    sxx = sum(Fraction(x) * x for x, _ in points)
    sxy = sum(Fraction(x) * y for x, y in points)
    det = n * sxx - sx * sx                  # determinant of AᵀA; always > 0 unless all x are equal
    m = (n * sxy - sx * sy) / det
    c = (sy - m * sx) / n                    # first normal equation: n·c + ∑x·m = ∑y
    return m, c
    ### END SOLUTION

# %%
def sse(points, m, c):
    return sum((Fraction(y) - m * x - c) ** 2 for x, y in points)


def is_best_line(points):
    """Ignore the formula and check "best" directly: the residuals are orthogonal to 1 and to x, and no nearby line does better."""
    m, c = least_squares_line(points)
    r = [Fraction(y) - m * x - c for x, y in points]
    if sum(r) != 0 or sum(x * ri for (x, _), ri in zip(points, r)) != 0:
        return "the residuals are not perpendicular to both [1, …, 1] and [x₁, …, xₙ]"
    best = sse(points, m, c)
    d = Fraction(1, 100)
    for dm, dc in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, -d), (d, -d), (-d, d)):
        if sse(points, m + dm, c + dc) < best:
            return "found a better line"
    return True


def make_points(rng):
    n = rng.randint(2, 8)
    pts = [(rng.randint(0, 10), rng.randint(-5, 15)) for _ in range(n)]
    if len({x for x, _ in pts}) < 2:
        pts.append((pts[0][0] + 1, rng.randint(-5, 15)))
    return (pts,)


check(least_squares_line, [
    (([(1, 2), (2, 3), (3, 5), (4, 6)],), (Fraction(7, 5), Fraction(1, 2))),     # the article's example
    (([(0, 1), (1, 3)],), (2, 1)),                                              # two points pin down a line exactly
    (([(0, 0), (1, 1), (2, 2), (3, 3)],), (1, 0)),
    (([(0, 1), (0, 3), (2, 5), (2, 7)],), (2, 2)),                              # two y's for the same x: take the average
])
check(is_best_line, random_cases(make_points, lambda pts: True), name="least_squares_line")

# %% [markdown]
# ## 7. Challenge: exact integer determinants
#
# LUP decomposition gives us the determinant for free: det(A) = (−1)^(number of row swaps) × (the product of all the pivots on U's diagonal).
# If you compute everything with `Fraction`, the final answer is always an integer, with no error at all.
#
# The judge problem [UVa 684 Integral Determinant](https://onlinejudge.org/external/6/684.pdf) is exactly this kind of task: given a square integer matrix, print its determinant.
# Using the definition (n! terms) is far too slow; elimination needs only O(n³). Another one, [UVa 10109 Solving Systems of Linear Equations](https://onlinejudge.org/external/101/10109.pdf),
# asks you to solve a system exactly with fractions and to tell apart "a unique solution, no solution and infinitely many solutions." You can adapt this chapter's code for it as well.
#
# ✏️ Write `determinant(A)`, returning a Python `int`. Here you don't need to pick the largest pivot (fractions have no error); any nonzero one will do.

# %%
def determinant(A):
    """Return the determinant of the square integer matrix A (an exact int)."""
    ### BEGIN SOLUTION
    n = len(A)
    M = [[Fraction(v) for v in row] for row in A]
    det = Fraction(1)
    for k in range(n):
        p = next((i for i in range(k, n) if M[i][k] != 0), None)
        if p is None:
            return 0                         # no pivot in this column: singular matrix
        if p != k:
            M[k], M[p] = M[p], M[k]
            det = -det                       # a row swap flips the determinant's sign
        det *= M[k][k]
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            for j in range(k, n):
                M[i][j] -= f * M[k][j]
    return int(det)
    ### END SOLUTION

# %%
def make_det_case(rng):
    n = rng.randint(1, 5)
    return ([[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)],)


def make_big_det_case(rng):
    """Somewhat bigger matrices: built by multiplying integer L and U, so the numbers get larger."""
    n = rng.randint(8, 14)
    L = [[1 if i == j else rng.randint(-3, 3) if j < i else 0 for j in range(n)] for i in range(n)]
    U = [[rng.choice([-2, -1, 1, 2, 3]) if i == j else rng.randint(-3, 3) if j > i else 0 for j in range(n)] for i in range(n)]
    return (mat_mul(L, U),)


def det_bareiss(A):
    """For comparison: the Bareiss algorithm, which eliminates using only integers, and every division comes out exact."""
    M = [row[:] for row in A]
    n = len(M)
    sign, prev = 1, 1
    for k in range(n - 1):
        if M[k][k] == 0:
            p = next((i for i in range(k + 1, n) if M[i][k] != 0), None)
            if p is None:
                return 0
            M[k], M[p] = M[p], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


check(determinant, [
    (([[5]],), 5),
    (([[1, 2], [3, 4]],), -2),
    (([[0, 1], [1, 0]],), -1),                                   # one row swap flips the sign
    (([[2, 1, -1], [4, 5, -3], [-2, 5, 2]],), 18),               # the article's example: 2 × 3 × 3
    (([[1, 2, 3], [2, 4, 6], [1, 0, 1]],), 0),                   # a singular matrix
    (([[0, 0, 2], [0, 3, 0], [4, 0, 0]],), -24),
])
check(determinant, random_cases(make_det_case, det_bruteforce))
check(determinant, random_cases(make_big_det_case, det_bareiss, count=30))

# %% [markdown]
# If you want to go further: when the matrix is large and the numbers are big, the numerators and denominators of the fractions keep getting longer.
# The `det_bareiss` used above to check answers is the Bareiss algorithm: it eliminates using only integers, every division in it comes out exact, and it's a common way to compute large determinants in programming contests.
#
# ## What's next
#
# - The code next to the LUP visualization on the website is `lup_solve`, which combines this notebook's `lup_decompose` with forward and back substitution.
# - Judge problems: UVa 684 and UVa 10109 (see the challenge above).
# - The next notebook is `ch29-linear-programming.ipynb`: finding the best answer under a pile of "inequality" constraints.
