# %% [markdown]
# # Matrices
#
# Companion article: [Matrices](https://algorithm.sectools.tw/en/math/matrices/)
#
# 1. Write matrix multiplication and the transpose yourself, and see why AB and BA differ
# 2. A determinant is a "signed area": check it with 2 × 2 examples
# 3. Write `rank` yourself: count the rank with row operations
# 4. Write `is_positive_definite` yourself: test for positive-definiteness with elimination
# 5. Challenge: rotate a square matrix 90 degrees in place (a LeetCode pattern)

# %% [include] _check.py

# %% [markdown]
# ## 0. Small tools
#
# `Fraction` lets us do perfectly exact fraction arithmetic. `det_bruteforce` adds up all n! products straight from the definition: it's slow, but it's always right, so we'll use it to check answers.

# %%
from fractions import Fraction
from itertools import combinations, permutations


def det_bruteforce(A):
    """The determinant by definition: one product per permutation, signed by whether its inversion count is even or odd."""
    n = len(A)
    total = 0
    for p in permutations(range(n)):
        inversions = sum(1 for i in range(n) for j in range(i + 1, n) if p[i] > p[j])
        term = -1 if inversions % 2 else 1
        for i in range(n):
            term *= A[i][p[i]]
        total += term
    return total


def show(M, name=""):
    if name:
        print(name)
    text = [[str(v) for v in row] for row in M]
    width = max(len(s) for row in text for s in row)
    for row in text:
        print("  [ " + "  ".join(s.rjust(width) for s in row) + " ]")


print("det [[3, 1], [2, 4]] =", det_bruteforce([[3, 1], [2, 4]]))

# %% [markdown]
# ## 1. Matrix multiplication and the transpose
#
# - Entry (i, j) of the product C = AB comes from "row i of A" and "column j of B," multiplied entry by entry and added up. If A is m × k and B is k × n, the result is m × n.
# - The transpose Aᵀ swaps rows and columns: entry (i, j) of Aᵀ is entry (j, i) of A.
#
# ✏️ Write `mat_mul` and `transpose`. Multiplication with three nested loops is O(m·k·n), which is O(n³) for square matrices.

# %% site
def mat_mul(A, B):
    """A is m × k and B is k × n; return the m × n product AB."""
    ### BEGIN SOLUTION
    m, k, n = len(A), len(B), len(B[0])
    C = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            for t in range(k):
                C[i][j] += A[i][t] * B[t][j]     # row i · column j
    return C
    ### END SOLUTION


def transpose(A):
    """Return the transpose Aᵀ of A."""
    ### BEGIN SOLUTION
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]
    ### END SOLUTION

# %%
def make_mul_case(rng):
    m, k, n = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
    A = [[rng.randint(-5, 5) for _ in range(k)] for _ in range(m)]
    B = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(k)]
    return (A, B)


check(mat_mul, [
    (([[1, 2], [3, 4]], [[5, 6], [7, 8]]), [[19, 22], [43, 50]]),
    (([[1, 2, 3]], [[4], [5], [6]]), [[32]]),                     # row vector times column vector: the inner product
    (([[4], [5]], [[1, 2]]), [[4, 8], [5, 10]]),                  # column vector times row vector: the outer product
    (([[2, 0], [0, 2]], [[1, -1], [3, 7]]), [[2, -2], [6, 14]]),
])
check(mat_mul, random_cases(make_mul_case, lambda A, B: [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]))
check(transpose, [
    (([[1, 2, 3], [4, 5, 6]],), [[1, 4], [2, 5], [3, 6]]),
    (([[7]],), [[7]]),
])
def make_transpose_case(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 5)
    return ([[rng.randint(0, 9) for _ in range(n)] for _ in range(m)],)


check(transpose, random_cases(make_transpose_case, lambda A: [list(col) for col in zip(*A)]))

# %% [markdown]
# Once they're written, run the cell below to see two important facts:
#
# - AB and BA are usually **different**: matrix multiplication isn't commutative.
# - (AB)ᵀ = BᵀAᵀ: after transposing, the order flips.

# %%
try:
    A = [[1, 2], [0, 1]]
    B = [[0, 1], [1, 0]]
    show(mat_mul(A, B), "AB =")
    show(mat_mul(B, A), "BA =")
    print("(AB)ᵀ == BᵀAᵀ?", transpose(mat_mul(A, B)) == mat_mul(transpose(B), transpose(A)))
    print("(AB)ᵀ == AᵀBᵀ?", transpose(mat_mul(A, B)) == mat_mul(transpose(A), transpose(B)))
except NotImplementedError:
    print("✏️ Finish mat_mul and transpose above first, then come back and run this cell.")

# %% [markdown]
# ## 2. A determinant is a "signed area"
#
# The 2 × 2 matrix [[a, b], [c, d]] turns the unit square into the parallelogram spanned by (a, c) and (b, d).
# Compute this parallelogram's signed area directly with the shoelace formula, and you'll find it equals ad − bc exactly.
# A negative area means "the orientation flipped": four corners that went counterclockwise now go clockwise.

# %%
def shoelace(points):
    """The signed area of a polygon: positive when the vertices go counterclockwise."""
    s = 0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        s += x1 * y2 - x2 * y1
    return Fraction(s, 2)


for a, b, c, d in [(2, 0, 0, 3), (1, 1, 0, 1), (-1, 0, 0, 1), (1, 2, 2, 4), (3, 1, 2, 4)]:
    corners = [(0, 0), (a, c), (a + b, c + d), (b, d)]       # where the four corners of the unit square end up
    print(f"[[{a}, {b}], [{c}, {d}]]: ad − bc = {a * d - b * c:>3}, signed area of the parallelogram = {shoelace(corners)}")

# %% [markdown]
# ## 3. Counting rank with row operations
#
# The rank is how many "truly independent" rows (or columns) there are. To find it, turn the matrix into row echelon form:
#
# 1. Look at each column c from left to right, and among the rows not used yet (from row r down), find the first nonzero number to be the pivot.
# 2. If there isn't one, this column has no pivot; move on to the next column.
# 3. If there is, swap that row up to row r, eliminate entry c of every row below it to 0, then add 1 to r.
#
# The final number of pivots, r, is the rank. Computing with `Fraction` keeps floating-point error from tricking you into thinking a number that "should be 0" isn't.
# This code is exactly the same as the code next to the "row echelon form" visualization on the website.

# %% site
def rank(A):
    """Return the rank of matrix A (m × n, with integer or fraction entries)."""
    ### BEGIN SOLUTION
    A = [[Fraction(v) for v in row] for row in A]
    m, n = len(A), len(A[0])
    r = 0                          # the next pivot goes in row r
    for c in range(n):
        p = r
        while p < m and A[p][c] == 0:
            p += 1
        if p == m:
            continue               # column c has no pivot
        A[r], A[p] = A[p], A[r]    # swap the two rows
        for i in range(r + 1, m):
            f = A[i][c] / A[r][c]
            for j in range(c, n):
                A[i][j] -= f * A[r][j]
        r += 1
    return r
    ### END SOLUTION

# %%
def rank_bruteforce(A):
    """Rank = the largest k such that some k × k submatrix has a nonzero determinant."""
    m, n = len(A), len(A[0])
    for k in range(min(m, n), 0, -1):
        for rows in combinations(range(m), k):
            for cols in combinations(range(n), k):
                if det_bruteforce([[A[i][j] for j in cols] for i in rows]) != 0:
                    return k
    return 0


def make_rank_case(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 4)
    A = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(m)]
    if m >= 2 and rng.random() < 0.5:
        # half the time, make the last row a combination of the first two, so the rank may drop
        s, t = rng.randint(-2, 2), rng.randint(-2, 2)
        A[-1] = [s * A[0][j] + t * A[1 % m][j] for j in range(n)]
    return (A,)


check(rank, [
    (([[2, 4, -2], [1, 2, 3], [3, 7, 1]],), 3),
    (([[1, 2, 1], [2, 1, -1], [3, 3, 0]],), 2),                 # third row = first row + second row
    (([[1, 2, 0, 3], [2, 4, 1, 7], [3, 6, 1, 10]],), 2),
    (([[0, 0], [0, 0]],), 0),
    (([[0, 5]],), 1),
    (([[1], [2], [3]],), 1),
])
check(rank, random_cases(make_rank_case, rank_bruteforce))

# %% [markdown]
# ## 4. Positive-definite matrices
#
# A symmetric matrix A is called **positive-definite** when xᵀAx is greater than 0 for every nonzero vector x.
# You can't check "every" x directly, but there's a very practical equivalent test:
#
# > A symmetric matrix A is positive-definite if and only if every pivot of Gaussian elimination "without row swaps" is positive.
#
# (The k-th pivot equals "the determinant of the top-left k × k block" divided by "the determinant of the top-left (k − 1) × (k − 1) block.")
#
# ✏️ Write `is_positive_definite(A)`: eliminate in order, and as soon as a pivot is ≤ 0, return `False`.

# %% site
def is_positive_definite(A):
    """A is a symmetric matrix. Return whether it's positive-definite."""
    ### BEGIN SOLUTION
    n = len(A)
    M = [[Fraction(v) for v in row] for row in A]
    for k in range(n):
        if M[k][k] <= 0:
            return False           # a pivot that isn't positive: definitely not positive-definite
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            for j in range(k, n):
                M[i][j] -= f * M[k][j]
    return True
    ### END SOLUTION

# %%
def sylvester(A):
    """For comparison: the determinant of every top-left k × k block must be greater than 0 (Sylvester's criterion)."""
    return all(det_bruteforce([row[:k] for row in A[:k]]) > 0 for k in range(1, len(A) + 1))


def make_symmetric_case(rng):
    n = rng.randint(1, 4)
    if rng.random() < 0.5:
        B = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(n)]       # BᵀB is always positive-semidefinite
        A = [[sum(B[t][i] * B[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
    else:
        A = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                A[i][j] = A[j][i] = rng.randint(-4, 6)
    return (A,)


check(is_positive_definite, [
    (([[4, 2], [2, 3]],), True),                    # xᵀAx = (2x₁ + x₂)² + 2x₂²
    (([[1, 2], [2, 1]],), False),                   # xᵀAx = −2 when x = (1, −1)
    (([[1, 0], [0, 0]],), False),                   # positive-semidefinite, but not positive-definite
    (([[2, -1, 0], [-1, 2, -1], [0, -1, 2]],), True),
    (([[0, 1], [1, 5]],), False),                   # the top-left entry is already 0
    (([[7]],), True),
])
check(is_positive_definite, random_cases(make_symmetric_case, sylvester))

# %% [markdown]
# ## 5. Challenge: rotating a square matrix 90 degrees clockwise in place
#
# This is the pattern of LeetCode [48. Rotate Image](https://leetcode.com/problems/rotate-image/): rotate an n × n square matrix 90 degrees clockwise **in place**, without creating a new matrix.
#
# Through matrix eyes: after rotating, position (i, j) holds what used to be at (n − 1 − j, i).
# The move breaks into two simple steps: first **transpose** (flip across the main diagonal), then **reverse each row** left to right.
# Both steps only ever swap two entries, so the extra space is O(1).
#
# ✏️ Write `rotate(matrix)`. Modify the `matrix` you're given directly; there's no need to return anything.

# %%
def rotate(matrix):
    """Rotate the n × n matrix 90 degrees clockwise in place."""
    ### BEGIN SOLUTION
    n = len(matrix)
    for i in range(n):                       # 1. transpose: swap (i, j) and (j, i)
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    for row in matrix:                       # 2. reverse each row left to right
        row.reverse()
    ### END SOLUTION

# %%
def rotate_in_place(matrix):
    """Call rotate, then return "the same" matrix object, to confirm it really was modified in place."""
    rotate(matrix)
    return matrix


check(rotate_in_place, [
    (([[1]],), [[1]]),
    (([[1, 2], [3, 4]],), [[3, 1], [4, 2]]),
    (([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), [[7, 4, 1], [8, 5, 2], [9, 6, 3]]),
], name="rotate")
check(rotate_in_place, random_cases(
    lambda rng: ([[rng.randint(-9, 9) for _ in range(n)] for n in [rng.randint(1, 7)] for _ in range(n)],),
    lambda M: [[M[len(M) - 1 - j][i] for j in range(len(M))] for i in range(len(M))],
), name="rotate")

# %% [markdown]
# ## What's next
#
# - LeetCode: [a solution to 48. Rotate Image](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0048_rotate_image.py) (its comments are in Traditional Chinese)
# - To see matrices really put to work, go back to the notebook for the chapter on matrix operations, `ch28-matrix-operations.ipynb`: LUP decomposition, inverses and least squares.
# - This is the very last notebook in the book. Thank you for sticking with it and working your way here at your own pace. If you'd like to review from the start, the first notebook is `ch01-role-of-algorithms.ipynb`.
