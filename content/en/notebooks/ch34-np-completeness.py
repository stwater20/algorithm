# %% [markdown]
# # NP-Completeness
#
# Companion article on the website: [NP-Completeness](https://algorithm.sectools.tw/en/topics/np-completeness/)
#
# 1. Verifying certificates: subset sum (worked example), vertex cover and 3-SAT (exercises)
# 2. Solving SAT by brute force, and watching the running time explode
# 3. A reduction: turning 3-SAT into "find a clique," and testing it with random formulas
# 4. Challenge: split numbers into k groups with equal sums (the LeetCode 698 pattern)
#
# Every formula in this notebook writes literals as integers: `3` means x3, and `-3` means "not x3" (¬x3).
# A clause is a list, for example `[1, -2, 3]` means (x1 ∨ ¬x2 ∨ x3); a whole formula is a list of clauses.

# %% [include] _check.py

# %% [markdown]
# ## 1. Verifying certificates
#
# The spirit of NP is: "when the answer is yes, there is a short piece of evidence (a certificate) that can be checked quickly."
# Let's start with a finished example: subset sum. The question is "can you pick some numbers from `nums` that add up to exactly `target`?",
# and the certificate is the list of positions that were picked. The verifier only has to make sure the positions are valid and not repeated, then add them up.

# %%
def verify_subset_sum(nums, target, picked):
    """picked is the list of chosen positions (indices). Check whether it is a valid certificate."""
    if len(set(picked)) != len(picked):          # the same number can't be picked twice
        return False
    if any(not 0 <= i < len(nums) for i in picked):
        return False
    return sum(nums[i] for i in picked) == target


print(verify_subset_sum([3, 34, 4, 12, 5, 2], 9, [2, 4]))     # 4 + 5 = 9 → True
print(verify_subset_sum([3, 34, 4, 12, 5, 2], 9, [0, 0, 0]))  # picked repeatedly → False

# %% [markdown]
# ### ✏️ Exercise 1a: verify a vertex cover
#
# The graph has `n` vertices (numbered 0 to n − 1), and `edges` is a list of pairs `(u, v)`.
# The certificate `cover` is a list of vertices. Please check three things: every vertex number is valid, counting each vertex only once there are at most `k` of them, and every edge has at least one endpoint in `cover`.

# %% site
def verify_vertex_cover(n, edges, k, cover):
    """Is cover a certificate for "at most k vertices that cover every edge"?"""
    ### BEGIN SOLUTION
    chosen = set(cover)
    if any(not 0 <= v < n for v in chosen):
        return False
    if len(chosen) > k:                          # a set that is too big doesn't count
        return False
    for u, v in edges:
        if u not in chosen and v not in chosen:
            return False                         # this edge is not covered
    return True
    ### END SOLUTION

# %%
SAMPLE_EDGES = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]
check(verify_vertex_cover, [
    ((6, SAMPLE_EDGES, 3, [1, 2, 4]), True),
    ((6, SAMPLE_EDGES, 3, [1, 4]), False),            # edge (0, 2) is not covered
    ((6, SAMPLE_EDGES, 3, [0, 1, 2, 3]), False),      # more than k
    ((6, SAMPLE_EDGES, 3, [1, 1, 2, 4]), True),       # a vertex listed twice counts once
    ((6, SAMPLE_EDGES, 3, [1, 2, 9]), False),         # there is no vertex 9
    ((3, [], 0, []), True),                           # no edges: the empty set is enough
])


def make_cover_case(rng):
    n = rng.randint(1, 7)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.4]
    cover = [rng.randrange(n) for _ in range(rng.randint(0, n))]
    return (n, edges, rng.randint(0, n), cover)


def cover_answer(n, edges, k, cover):
    s = set(cover)
    return len(s) <= k and all(u in s or v in s for u, v in edges)


check(verify_vertex_cover, random_cases(make_cover_case, cover_answer))

# %% [markdown]
# ### ✏️ Exercise 1b: verify 3-SAT
#
# `values` is a dict such as `{1: True, 2: False, 3: True}`, giving each variable's truth value.
# Please check that every variable appearing in the formula has a value, and that every clause has at least one true literal.
# When a literal `x` is positive, its truth value is `values[x]`; when it is negative, it is `not values[-x]`.

# %% site
def verify_3sat(clauses, values):
    """Does this true/false assignment make every clause of the formula hold?"""
    ### BEGIN SOLUTION
    for clause in clauses:
        ok = False
        for lit in clause:
            var = abs(lit)
            if var not in values:
                return False                     # a variable is missing: the certificate is incomplete
            if values[var] == (lit > 0):         # this literal is true
                ok = True
        if not ok:
            return False                         # every literal in this clause is false
    return True
    ### END SOLUTION

# %%
FORMULA = [[1, -2, 3], [-1, 2, 3], [1, 2, -3]]
check(verify_3sat, [
    ((FORMULA, {1: True, 2: True, 3: True}), True),
    ((FORMULA, {1: False, 2: True, 3: False}), False),    # every literal in the third clause is false
    ((FORMULA, {1: True, 2: False}), False),               # x3 is missing
    (([], {}), True),                                      # no clauses: an empty AND is true
    (([[2]], {2: True}), True),
    (([[-2]], {2: True}), False),
])


def make_sat_values(rng):
    n = rng.randint(1, 4)
    clauses = [[rng.choice([1, -1]) * rng.randint(1, n) for _ in range(rng.randint(1, 3))]
               for _ in range(rng.randint(1, 5))]
    return (clauses, {v: rng.random() < 0.5 for v in range(1, n + 1)})


check(verify_3sat, random_cases(
    make_sat_values,
    lambda clauses, values: all(any(values[abs(x)] == (x > 0) for x in c) for c in clauses),
))

# %% [markdown]
# ## 2. Brute force: watching the time explode
#
# Verifying is fast. What about "finding the answer"? The most direct way is to try all 2ⁿ true/false settings.
#
# ### ✏️ Exercise 2: `brute_force_sat`
#
# Return a `values` dict that satisfies the formula (every variable from 1 to n must have a value), or `None` if there isn't one.
# Hint: `itertools.product([False, True], repeat=n)` lists every combination.

# %%
import itertools
import time

# %% site
def brute_force_sat(clauses, n):
    """Try all 2ⁿ settings and return values that satisfy the formula, or None if none do."""
    ### BEGIN SOLUTION
    for bits in itertools.product([False, True], repeat=n):
        values = {v: bits[v - 1] for v in range(1, n + 1)}
        if all(any(values[abs(x)] == (x > 0) for x in c) for c in clauses):
            return values
    return None
    ### END SOLUTION

# %%
def _satisfied(clauses, values):
    return all(any(values.get(abs(x)) == (x > 0) for x in c) for c in clauses)


def _is_satisfiable(clauses, n):
    return any(_satisfied(clauses, dict(zip(range(1, n + 1), bits)))
               for bits in itertools.product([False, True], repeat=n))


def sat_answer_kind(clauses, n):
    """A small wrapper: report "unsatisfiable", or "found" when the answer is correct."""
    values = brute_force_sat(clauses, n)
    if values is None:
        return "unsatisfiable"
    if set(values) != set(range(1, n + 1)):
        return "some variables have no value"
    return "found" if _satisfied(clauses, values) else "the assignment is wrong"


def make_formula(rng):
    n = rng.randint(1, 5)
    width = min(3, n)
    clauses = [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), width)]
               for _ in range(rng.randint(1, 9))]
    return (clauses, n)


check(sat_answer_kind, [
    ((FORMULA, 3), "found"),
    (([[1], [-1]], 1), "unsatisfiable"),
    (([[1, 2], [1, -2], [-1, 2], [-1, -2]], 2), "unsatisfiable"),
    (([], 2), "found"),
])
check(sat_answer_kind, random_cases(make_formula, lambda c, n: "found" if _is_satisfiable(c, n) else "unsatisfiable"))

# %% [markdown]
# ### A small experiment: verifying vs. solving
#
# We deliberately generate random formulas with "many clauses, most likely unsatisfiable," so brute force has to try all 2ⁿ settings.
# Every 2 extra variables make the time roughly 4 times longer, while verifying one setting only means reading the formula once.

# %%
def hard_formula(n, rng):
    return [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), 3)] for _ in range(6 * n)]


try:
    rng = random.Random(34)
    rows = []
    for n in [8, 10, 12, 14]:
        clauses = hard_formula(n, rng)
        start = time.perf_counter()
        values = brute_force_sat(clauses, n)
        solve = time.perf_counter() - start
        start = time.perf_counter()
        _satisfied(clauses, {v: True for v in range(1, n + 1)})
        verify = time.perf_counter() - start
        rows.append(f"{n:>6} {2 ** n:>12,} {solve * 1000:>11.1f}ms {verify * 1000:>11.3f}ms")
    print(f"{'vars n':>6} {'settings 2ⁿ':>12} {'brute force':>13} {'verify once':>13}")
    print("\n".join(rows))
    print("At this rate, a formula with n = 60 has 2⁶⁰ ≈ 10¹⁸ settings to try; one computer couldn't finish even in tens of thousands of years.")
except NotImplementedError:
    print("✏️ Finish brute_force_sat above first, then come back and run this cell.")

# %% [markdown]
# ## 3. A reduction: 3-SAT → clique
#
# The animation on the website turns a formula into a graph: each literal is a vertex (vertices from the same clause form a group),
# and two vertices from different groups that don't contradict each other are joined by an edge. The formula can be satisfied exactly when the graph has a clique of size k (the number of clauses).
#
# ### ✏️ Exercise 3: `sat_to_clique`
#
# Return `(nodes, edges, k)`: `nodes[t] = (group number, literal)`, `edges` is a set of pairs `(a, b)` (with `a < b`, both indices into nodes), and `k` is the number of clauses.

# %% site
def sat_to_clique(clauses):
    """Translate a 3-CNF formula into a "find a k-clique" question."""
    ### BEGIN SOLUTION
    nodes = []                                   # (group number, literal)
    for i, clause in enumerate(clauses):
        for lit in clause:
            nodes.append((i, lit))               # one vertex per literal
    edges = set()
    for a in range(len(nodes)):
        for b in range(a + 1, len(nodes)):
            (i, x), (j, y) = nodes[a], nodes[b]
            if i != j and x != -y:               # different groups, no contradiction
                edges.add((a, b))
    return nodes, edges, len(clauses)
    ### END SOLUTION

# %%
def has_clique(n_nodes, edges, k):
    """Brute-force check for a clique of size k (only used for testing, so being slow is fine)."""
    return any(all((a, b) in edges for a, b in itertools.combinations(group, 2))
               for group in itertools.combinations(range(n_nodes), k))


def reduction_shape(clauses):
    nodes, edges, k = sat_to_clique(clauses)
    return (len(nodes), len(edges), k)


def reduction_agrees(clauses, n):
    """Do both sides agree? "The formula is satisfiable" ⇔ "the graph has a k-clique"."""
    nodes, edges, k = sat_to_clique(clauses)
    return has_clique(len(nodes), set(edges), k) == _is_satisfiable(clauses, n)


check(reduction_shape, [
    ((FORMULA,), (9, 21, 3)),
    (([[1], [-1]],), (2, 0, 2)),
    (([[1, 2], [1, -2], [-1, 2], [-1, -2]],), (8, 16, 4)),
])
cases = random_cases(make_formula, lambda c, n: True, count=150)
print("Unsatisfiable formulas among the random ones:", sum(not _is_satisfiable(c, n) for (c, n), _ in cases))
check(reduction_agrees, cases)

# %% [markdown]
# Once you have a clique, you can also go back and get a true/false assignment: just make every literal in the clique true.
# This is a finished demo; you can run it once Exercise 3 is done.

# %%
def clique_to_values(nodes, group, n):
    values = {v: True for v in range(1, n + 1)}       # variables that don't appear can be anything
    for t in group:
        lit = nodes[t][1]
        values[abs(lit)] = lit > 0
    return values


try:
    nodes, edges, k = sat_to_clique(FORMULA)
    group = next(g for g in itertools.combinations(range(len(nodes)), k)
                 if all((a, b) in edges for a, b in itertools.combinations(g, 2)))
    values = clique_to_values(nodes, group, 3)
    print("Clique found:", [nodes[t] for t in group])
    print("Matching assignment:", values, "→ does the formula hold?", _satisfied(FORMULA, values))
except NotImplementedError:
    print("✏️ Finish sat_to_clique above first, then come back and run this cell.")

# %% [markdown]
# ## 4. Challenge: k groups with equal sums
#
# Given a list of positive integers `nums` and a number `k`, can all the numbers be split into k groups whose sums are all equal?
# It is a relative of subset sum and is NP-complete in general; but when there are only a few numbers (up to about 16),
# bitmask dynamic programming solves it in O(n · 2ⁿ). LeetCode [698. Partition to K Equal Sum Subsets](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/) is exactly this kind of problem.
#
# Hint: each group's target is `total // k`. Use an array `fill[mask]` of length 2ⁿ to record "after using the numbers in mask,
# how much the current group already holds" (when a group is full, reset to zero and start the next one). Mark impossible states as −1.

# %%
def can_partition_k(nums, k):
    """Can nums be split into k groups that all have the same sum?"""
    ### BEGIN SOLUTION
    total = sum(nums)
    if k <= 0 or total % k:
        return False
    side = total // k
    if any(x > side for x in nums):
        return False
    n = len(nums)
    fill = [-1] * (1 << n)
    fill[0] = 0
    for mask in range(1 << n):
        if fill[mask] < 0:
            continue
        for i in range(n):
            nxt = mask | (1 << i)
            if nxt != mask and fill[nxt] < 0 and fill[mask] + nums[i] <= side:
                fill[nxt] = (fill[mask] + nums[i]) % side   # when a group is full, start the next one
    return fill[(1 << n) - 1] == 0
    ### END SOLUTION

# %%
def partition_brute(nums, k):
    """Give each number to one of the k groups, trying all kⁿ ways."""
    if k <= 0:
        return False
    for owner in itertools.product(range(k), repeat=len(nums)):
        sums = [0] * k
        for x, o in zip(nums, owner):
            sums[o] += x
        if len(set(sums)) == 1:
            return True
    return False


check(can_partition_k, [
    (([4, 3, 2, 3, 5, 2, 1], 4), True),     # 5, 1+4, 2+3, 2+3
    (([1, 2, 3, 4], 3), False),             # the total 10 isn't divisible by 3
    (([2, 2, 2, 2, 3, 3], 2), True),
    (([4, 4, 4, 3, 5], 4), False),         # each group needs 5, but a 4 can't find a 1 to pair with
    (([7], 1), True),
    (([1, 1, 1, 1], 4), True),
])
check(can_partition_k, random_cases(
    lambda rng: ([rng.randint(1, 6) for _ in range(rng.randint(1, 6))], rng.randint(1, 4)),
    partition_brute,
))

# %% [markdown]
# ## What's next
#
# - LeetCode: [a solution to 698. Partition to K Equal Sum Subsets](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0698_partition_to_k_equal_sum_subsets.py) (its comments are in Traditional Chinese)
# - The next notebook is `ch35-approximation.ipynb`: approximation algorithms, which don't insist on the best answer, only one that is "guaranteed to be good enough."
