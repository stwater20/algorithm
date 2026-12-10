# %% [markdown]
# # Linear Programming
#
# Companion article: [Linear Programming](https://algorithm.sectools.tw/en/topics/linear-programming/)
#
# 1. Build a simplex tableau with fractions (Fraction)
# 2. Write `pivot` yourself: the step that changes the basis
# 3. Write `solve_tableau` yourself: the complete simplex method (with Bland's rule)
# 4. Compare against "brute-force listing of every vertex"
# 5. Dual prices: a "certificate" for the optimal solution
# 6. Challenge: write shortest paths as a linear program (the LeetCode 743 pattern)

# %% [include] _check.py

# %% [markdown]
# ## 1. What a simplex tableau looks like
#
# Every linear program in this notebook has this shape:
#
# - maximize c₀x₀ + c₁x₁ + … + cₙ₋₁xₙ₋₁
# - subject to: for each row i, A[i][0]·x₀ + … + A[i][n−1]·xₙ₋₁ ≤ b[i], with **b[i] ≥ 0**
# - every xⱼ ≥ 0
#
# Because b ≥ 0, "everything is 0" is always a feasible solution, so the simplex method can safely start from the origin.
# We use `fractions.Fraction` for exact fraction arithmetic, so there's no floating-point error at all, and answers can be compared directly with `==`.
#
# The tableau `T` has m + 1 rows and n + m + 1 columns:
#
# - The first m rows are the constraints: first the coefficients of A, then an identity matrix for the slack variables s₀…sₘ₋₁, and b in the last column.
# - The last row is the "z row": it holds the **negatives** of the objective coefficients. A negative number in the z row means that if that variable increases, the objective value can still grow.
# - The bottom-right corner is the current objective value.
# - `basis[i]` records which column is the basic variable of row i. At the start, the basis is all the slack variables.

# %%
from fractions import Fraction
from itertools import combinations


def make_tableau(c, A, b):
    """Build the starting tableau for "maximize c·x subject to A x ≤ b, x ≥ 0". Returns (T, basis)."""
    m, n = len(A), len(c)
    T = []
    for i in range(m):
        slack = [Fraction(int(i == k)) for k in range(m)]
        T.append([Fraction(v) for v in A[i]] + slack + [Fraction(b[i])])
    T.append([Fraction(-v) for v in c] + [Fraction(0)] * (m + 1))
    basis = list(range(n, n + m))
    return T, basis


def show_tableau(T, basis, n):
    """Print the tableau a bit more neatly."""
    m = len(T) - 1
    names = [f"x{j}" for j in range(n)] + [f"s{i}" for i in range(m)]
    print("basis " + "".join(name.rjust(7) for name in names) + "b".rjust(7))
    for i, row in enumerate(T):
        label = names[basis[i]] if i < m else "z"
        print(label.ljust(6) + "".join(str(v).rjust(7) for v in row))
    print()


# The bakery from the website: x0 is the number of batches of cookies, x1 the number of batches of cakes
T, basis = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
show_tableau(T, basis, 2)

# %% [markdown]
# ## 2. Write `pivot` yourself
#
# The pivot is the only "move" the simplex method makes. Once the pivot element `T[r][e]` is chosen:
#
# 1. Divide the whole row r by the pivot, so the pivot becomes 1.
# 2. For every other row i (including the z row), subtract "`T[i][e]` times the new row r," so every other number in column e becomes 0.
#
# Please return a **new** tableau and leave the `T` passed in unchanged (that makes debugging easier, and lets you look back).

# %% site
def pivot(T, r, e):
    """Pivot on T[r][e] and return the new tableau (without modifying the original T)."""
    ### BEGIN SOLUTION
    a = T[r][e]
    new_r = [v / a for v in T[r]]             # divide the pivot row by the pivot, so the pivot becomes 1
    result = []
    for i, row in enumerate(T):
        if i == r:
            result.append(new_r)
        else:
            k = row[e]                        # use the pivot row to clear column e of this row to 0
            result.append([row[j] - k * new_r[j] for j in range(len(row))])
    return result
    ### END SOLUTION

# %%
def fr_rows(rows):
    """Turn strings like '2/3' into Fractions, to make tests easier to write."""
    return [[Fraction(v) for v in row] for row in rows]


def pivot_ok(T, r, e):
    """Check pivot's result: column e becomes a unit vector, and every row comes from the original rows by "row operations"."""
    before = [row[:] for row in T]
    P = pivot(T, r, e)
    if T != before:
        return "don't modify the T that was passed in"
    a = before[r][e]
    if P[r] != [v / a for v in before[r]]:
        return False
    for i in range(len(before)):
        if i != r and [p + before[i][e] * q for p, q in zip(P[i], P[r])] != before[i]:
            return False
    return all(P[i][e] == (1 if i == r else 0) for i in range(len(P)))


def make_pivot_case(rng):
    rows, cols = rng.randint(2, 5), rng.randint(3, 7)
    T = [[Fraction(rng.randint(-6, 6), rng.randint(1, 3)) for _ in range(cols)] for _ in range(rows)]
    r, e = rng.randrange(rows - 1), rng.randrange(cols - 1)
    if T[r][e] == 0:
        T[r][e] = Fraction(rng.choice([-2, -1, 1, 2, 3]))
    return (T, r, e)


bakery_T, _ = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
check(pivot, [
    ((bakery_T, 2, 1), fr_rows([
        ["2/3", 0, 1, 0, "-1/3", 2],
        ["5/3", 0, 0, 1, "-1/3", 8],
        ["1/3", 1, 0, 0, "1/3", 6],
        [-1, 0, 0, 0, 1, 18],
    ])),
    ((fr_rows([[2, 4], [1, 5]]), 0, 0), fr_rows([[1, 2], [0, 3]])),
])
check(pivot_ok, random_cases(make_pivot_case, lambda T, r, e: True), name="pivot")

# %% [markdown]
# Once `pivot` works, you can use it to walk through the bakery example by hand: first let cakes x1 enter the basis (the egg row leaves), then let cookies x0 enter (the oven row leaves).
# At each step, watch how the profit in the bottom-right corner goes from 0 to 18 and then to 21.

# %%
try:
    T, basis = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
    for r, e in [(2, 1), (0, 0)]:
        T = pivot(T, r, e)
        basis[r] = e
        print(f"After pivoting on row {r}, column {e}:")
        show_tableau(T, basis, 2)
except NotImplementedError:
    print("✏️ Finish pivot above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Write `solve_tableau` yourself: the complete simplex method
#
# Starting from a feasible tableau, repeat the following until you stop:
#
# 1. **Choose the entering variable**: if the z row (not counting its last entry) has no negative numbers left, this is the optimal solution, so return `(T, basis)`.
#    Otherwise, following **Bland's rule**, pick the column e with the **smallest index** among the columns with a negative z-row entry.
# 2. **Ratio test**: for each row i < m with `T[i][e] > 0`, compute the ratio `T[i][-1] / T[i][e]`.
#    If no row gets a ratio, variable e can grow forever, so return `None` (unbounded).
# 3. **Choose the leaving variable**: pick the row r with the smallest ratio; on a tie, pick the row with the smallest `basis[i]` (this is also part of Bland's rule).
# 4. Call `pivot(T, r, e)` and set `basis[r]` to e.
#
# A small tip: if this cell runs for a long time without finishing, it has most likely "gone in circles," so check that you're really choosing by Bland's rule.

# %% site
def solve_tableau(T, basis):
    """Keep pivoting with Bland's rule. Returns (final tableau, basis), or None if unbounded."""
    ### BEGIN SOLUTION
    m = len(T) - 1
    width = len(T[0]) - 1                     # the last column is b, not a variable
    basis = list(basis)
    while True:
        z = T[m]
        # entering variable: the smallest-index column with a negative z-row entry
        e = next((j for j in range(width) if z[j] < 0), None)
        if e is None:
            return T, basis                   # nothing negative left: already optimal
        rows = [i for i in range(m) if T[i][e] > 0]
        if not rows:
            return None                       # this variable can grow forever: unbounded
        # leaving variable: the row with the smallest ratio; on a tie, the smallest basic-variable index
        r = min(rows, key=lambda i: (T[i][-1] / T[i][e], basis[i]))
        T = pivot(T, r, e)
        basis[r] = e
    ### END SOLUTION

# %%
def simplex(c, A, b):
    """Solve "maximize c·x subject to A x ≤ b, x ≥ 0" (with b ≥ 0). Returns (optimal value, x), or None if unbounded."""
    T, basis = make_tableau(c, A, b)
    result = solve_tableau(T, basis)
    if result is None:
        return None
    T, basis = result
    n, m = len(c), len(A)
    x = [Fraction(0)] * n
    for i, j in enumerate(basis):
        if j < n:                             # a decision variable in the basis: its value is that row's b
            x[j] = T[i][-1]
    return T[m][-1], x


def simplex_value(c, A, b):
    """Return the optimal value (None if unbounded), and check that x really is feasible and really reaches that value."""
    result = simplex(c, A, b)
    if result is None:
        return None
    value, x = result
    feasible = all(v >= 0 for v in x) and all(
        sum(Fraction(a) * v for a, v in zip(row, x)) <= bi for row, bi in zip(A, b))
    if not feasible or sum(Fraction(cj) * v for cj, v in zip(c, x)) != value:
        return "x is not feasible, or doesn't match the optimal value"
    return value


BEALE = ([Fraction(3, 4), -20, Fraction(1, 2), -6],
         [[Fraction(1, 4), -8, -1, 9], [Fraction(1, 2), -12, Fraction(-1, 2), 3], [0, 0, 1, 0]],
         [0, 0, 1])

check(simplex_value, [
    (([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]), 21),          # the bakery
    (([5, 4, 6], [[3, 1, 3], [0, 1, 1], [0, 2, 0]], [18, 8, 9]), 44),  # three products
    (([1, 1], [[1, -1], [-1, 1]], [2, 3]), None),                    # unbounded
    (([-1, -2], [[1, 1]], [5]), 0),                                  # doing nothing is best
    (([3], [[2]], [0]), 0),                                          # degenerate: b is 0
    (BEALE, Fraction(5, 4)),                                         # makes the "most negative" rule cycle
], name="simplex")

# %% [markdown]
# ### A small experiment: going in circles
#
# The last example above is special. If the entering variable is chosen as "the most negative column in the z row" instead (the greediest-looking choice),
# the simplex method keeps circling among a few bases and never stops. We set a limit and count how many pivots each rule makes.

# %%
def count_pivots(c, A, b, rule, limit=40):
    T, basis = make_tableau(c, A, b)
    m, width = len(A), len(T[0]) - 1
    seen = set()
    for step in range(limit):
        key = tuple(sorted(basis))
        if key in seen:
            return f"after pivot {step}, we're back at a basis seen before: it cycled"
        seen.add(key)
        negative = [j for j in range(width) if T[m][j] < 0]
        if not negative:
            return f"found the optimum {T[m][-1]} after {step} pivots"
        if rule == "most negative":
            e = min(negative, key=lambda j: (T[m][j], j))
        else:
            e = negative[0]
        rows = [i for i in range(m) if T[i][e] > 0]
        if not rows:
            return "unbounded"
        r = min(rows, key=lambda i: (T[i][-1] / T[i][e], basis[i]))
        T = pivot(T, r, e)
        basis[r] = e
    return f"still not done after {limit} pivots"


try:
    print("Most negative coefficient rule:", count_pivots(*BEALE, rule="most negative"))
    print("Bland's rule:                  ", count_pivots(*BEALE, rule="Bland"))
except NotImplementedError:
    print("✏️ Finish pivot above first, then come back and run this cell.")

# %% [markdown]
# ## 4. Comparing against brute-force vertex listing
#
# An optimal solution can always be found at some vertex, and every vertex is where "n constraints hold with equality at the same time" (here xⱼ ≥ 0 counts as a constraint too).
# So the dumbest but always-correct method is: try every combination of "n chosen constraints," solve for the intersection, keep the feasible ones, and compare objective values.
#
# The number of combinations this has to try grows explosively, so it only suits very small problems, but it's just right for checking the simplex method.
# To make sure the feasible region is bounded, every randomly generated problem gets one extra constraint saying "all the variables add up to no more than some number."

# %%
def solve_linear_system(M, rhs):
    """Solve an n×n system with Gaussian elimination; return None if there's no unique solution."""
    n = len(M)
    aug = [[Fraction(v) for v in M[i]] + [Fraction(rhs[i])] for i in range(n)]
    for col in range(n):
        p = next((i for i in range(col, n) if aug[i][col] != 0), None)
        if p is None:
            return None
        aug[col], aug[p] = aug[p], aug[col]
        for i in range(n):
            if i != col and aug[i][col] != 0:
                k = aug[i][col] / aug[col][col]
                aug[i] = [u - k * v for u, v in zip(aug[i], aug[col])]
    return [aug[i][n] / aug[i][i] for i in range(n)]


def brute_force_lp(c, A, b):
    """List every vertex and return the largest objective value (assuming the feasible region is bounded)."""
    n = len(c)
    rows = [list(r) for r in A] + [[-int(i == j) for j in range(n)] for i in range(n)]
    rhs = list(b) + [0] * n
    best = None
    for pick in combinations(range(len(rows)), n):
        x = solve_linear_system([rows[i] for i in pick], [rhs[i] for i in pick])
        if x is None:
            continue
        if all(sum(Fraction(a) * v for a, v in zip(r, x)) <= h for r, h in zip(rows, rhs)):
            value = sum(Fraction(cj) * v for cj, v in zip(c, x))
            if best is None or value > best:
                best = value
    return best


def make_bounded_lp(rng):
    n = rng.randint(2, 3)
    m = rng.randint(1, 3)
    c = [rng.randint(-3, 6) for _ in range(n)]
    A = [[rng.randint(-2, 5) for _ in range(n)] for _ in range(m)]
    b = [rng.randint(0, 12) for _ in range(m)]
    A.append([1] * n)                         # guarantees a bounded feasible region
    b.append(rng.randint(1, 12))
    return (c, A, b)


print("The bakery, answer by brute-force listing:", brute_force_lp([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]))
check(simplex_value, random_cases(make_bounded_lp, brute_force_lp), name="simplex (vs. brute-force listing)")

# %% [markdown]
# ## 5. Dual prices: a "certificate" for the optimal solution
#
# When the simplex method stops, the numbers in the z row under the **slack variables** are each constraint's "dual price" yᵢ.
# They have three lovely properties (the "Duality" section of the website article explains them more slowly):
#
# - Every yᵢ ≥ 0.
# - For each variable j: A[0][j]·y₀ + A[1][j]·y₁ + … ≥ cⱼ (at these prices, the resources needed to "buy" one unit of xⱼ cost no less than what xⱼ earns).
# - b₀y₀ + b₁y₁ + … equals the optimal value exactly.
#
# The first two properties guarantee that the objective value of **any** feasible x is at most b·y. The third says this upper bound is actually reached,
# so y is a certificate that "x is already optimal": other people don't need to trust your program; a few multiplications and additions let them verify it.
#
# Write `dual_prices(c, A, b)`: build the tableau, solve it with your `solve_tableau`, and then read off the m numbers in the z row under the slack variables.

# %%
def dual_prices(c, A, b):
    """Return the dual price of each constraint (a list of Fractions). Assumes this linear program has an optimal solution."""
    ### BEGIN SOLUTION
    n, m = len(c), len(A)
    T, basis = make_tableau(c, A, b)
    T, basis = solve_tableau(T, basis)
    return [T[m][n + i] for i in range(m)]    # the z-row numbers under the slack variables
    ### END SOLUTION

# %%
def certificate_ok(c, A, b):
    """Check whether the dual prices form a valid certificate."""
    y = dual_prices(c, A, b)
    if len(y) != len(A) or any(v < 0 for v in y):
        return "y has the wrong length, or a negative price"
    for j in range(len(c)):
        if sum(Fraction(A[i][j]) * y[i] for i in range(len(A))) < c[j]:
            return f"the resources for variable {j} are valued below c[{j}]"
    return sum(Fraction(bi) * yi for bi, yi in zip(b, y)) == brute_force_lp(c, A, b)


check(dual_prices, [
    (([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]), [Fraction(3, 2), 0, Fraction(1, 2)]),
    (([5, 4, 6], [[3, 1, 3], [0, 1, 1], [0, 2, 0]], [18, 8, 9]), [Fraction(5, 3), 1, Fraction(2, 3)]),
])
check(certificate_ok, random_cases(make_bounded_lp, lambda c, A, b: True), name="dual_prices (certificate check)")

# %% [markdown]
# Another way to see the "upper bound": for the bakery, any set of nonnegative prices y that satisfies the two "can afford it" conditions makes b·y an upper bound on the profit.
# Below we try a few sets of prices; the last one is the dual prices from the simplex method, which squeeze the bound down to exactly 21. This cell doesn't need any of your code.

# %%
c, A, b = [2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]
for y in ([3, 0, 0], [0, 3, 0], [1, 0, 1], [Fraction(3, 2), 0, Fraction(1, 2)]):
    ok = all(sum(A[i][j] * y[i] for i in range(3)) >= c[j] for j in range(2))
    bound = sum(b[i] * y[i] for i in range(3))
    shown = ", ".join(str(v) for v in y)
    print(f"y = ({shown}): {'a valid upper bound' if ok else 'does not meet the conditions'}, so profit ≤ {bound}")

# %% [markdown]
# ## 6. Challenge: write shortest paths as a linear program
#
# This is the pattern of LeetCode [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/):
# in a directed graph with nonnegative edge lengths, a signal starts at node k; how long until every node has received it? If some node never gets it, return −1.
# Normally we'd use Dijkstra's algorithm, but here you'll look at it from a completely different angle: **write it as a linear program and hand it to your simplex method**.
#
# Imagine each node v has a variable d_v (the start's d_k is fixed at 0), and for every edge from u to v with length w, write the constraint d_v − d_u ≤ w.
# Under these constraints, make the sum of all d_v as large as possible. It's like pulling taut a net tied together from strings: each d_v can be pulled no farther than its true shortest distance.
#
# - Because every edge length w ≥ 0, "everything is 0" satisfies every constraint, which is exactly the b ≥ 0 our simplex method needs.
# - If some node never receives the signal, its d_v can grow forever, and `simplex` returns `None`.
# - Edges pointing into the start (v == k) and edges from a node to itself always satisfy their constraint, so you can skip them.
#
# Each entry of `times` is `(u, v, w)`, and the nodes are numbered 1 to n.

# %%
def network_delay_lp(times, n, k):
    """Use linear programming to find the shortest time for every node to receive the signal; return -1 if some node never does."""
    ### BEGIN SOLUTION
    others = [v for v in range(1, n + 1) if v != k]
    if not others:
        return 0
    index = {v: j for j, v in enumerate(others)}   # one variable for each node other than the start
    A, b = [], []
    for u, v, w in times:
        if v == k or u == v:
            continue                    # these two kinds of edge always satisfy their constraint
        row = [0] * len(others)
        row[index[v]] += 1              # d_v − d_u ≤ w
        if u != k:
            row[index[u]] -= 1          # the start has d_k = 0, so it isn't written in
        A.append(row)
        b.append(w)
    result = simplex([1] * len(others), A, b)      # maximize the sum of all d_v
    if result is None:
        return -1                       # unbounded: some node never receives the signal
    value, d = result
    return int(max(d))
    ### END SOLUTION

# %%
def delay_reference(times, n, k):
    """For comparison: Bellman-Ford, relaxing every edge n − 1 times over."""
    INF = float("inf")
    dist = [INF] * (n + 1)
    dist[k] = 0
    for _ in range(n - 1):
        for u, v, w in times:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    worst = max(dist[1:])
    return -1 if worst == INF else worst


def make_network(rng):
    n = rng.randint(1, 6)
    pairs = [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]
    rng.shuffle(pairs)
    times = [(u, v, rng.randint(0, 9)) for u, v in pairs[:rng.randint(0, len(pairs))]]
    return (times, n, rng.randint(1, n))


check(network_delay_lp, [
    (([(1, 2, 4), (1, 3, 1), (3, 2, 2)], 3, 1), 3),   # the detour is shorter
    (([(1, 2, 5)], 2, 2), -1),                         # starting from 2, node 1 is unreachable
    (([], 1, 1), 0),                                   # just the start itself
    (([(2, 1, 3), (1, 3, 0), (3, 4, 2), (2, 4, 9)], 4, 2), 5),
])
check(network_delay_lp, random_cases(make_network, delay_reference, count=150))

# %% [markdown]
# Solving shortest paths with the simplex method is of course much slower than Dijkstra, but it lets you see with your own eyes that many problems that look completely unrelated fit into the same framework.
# That's the most fascinating thing about linear programming.
#
# ## What's next
#
# - LeetCode: [743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py) (the standard Dijkstra solution; its comments are in Traditional Chinese)
# - The next notebook is `ch30-fft.ipynb`: multiplying two polynomials in O(n log n) time with the fast Fourier transform.
