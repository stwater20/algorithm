# %% [markdown]
# # Sets, Relations, Functions, Graphs and Trees
#
# Companion article on the website: [Sets, Relations, Functions, Graphs and Trees](https://algorithm.sectools.tw/en/math/sets/)
#
# 1. Sets: Python's `set` and De Morgan's laws
# 2. Exercise: list every subset (the power set)
# 3. Exercise: check which properties a relation has
# 4. Functions: injective, surjective, bijective
# 5. Graphs: the degrees add up to twice the number of edges
# 6. Challenge: count connected components (the LeetCode 547 pattern)
# 7. Exercise: decide whether a graph is a tree

# %% [include] _check.py

# %% [markdown]
# ## 1. Sets
#
# Python's `set` is exactly a finite set from math: no repeated elements and no order. `|` is union, `&` is intersection, `-` is difference, and `^` is symmetric difference.

# %%
A = {1, 2, 3, 4}
B = {3, 4, 5}
U = set(range(1, 8))                         # the "universe" for this section
print("A ∪ B =", A | B)
print("A ∩ B =", A & B)
print("A − B =", A - B)
print("A △ B =", A ^ B, "(elements on only one side)")
print("A ⊆ U?", A <= U, "; {3, 4} ⊆ A?", {3, 4} <= A)

# De Morgan's law: the complement of (A ∪ B) = the complement of A ∩ the complement of B
left = U - (A | B)
right = (U - A) & (U - B)
print("U − (A ∪ B) =", left, "; (U − A) ∩ (U − B) =", right, "; equal?", left == right)

# %% [markdown]
# ## 2. Exercise: list every subset
#
# A set with n elements has 2ⁿ subsets (including the empty set and the set itself), and the collection of all of them is called the power set.
# Picture each element asking itself "should I join?": n elements with two choices each makes 2ⁿ.
#
# Write `power_set(items)`: `items` is a list (with all elements different); return a list of all its subsets, each as a `frozenset`, in any order.

# %%
def power_set(items):
    """Return all subsets of items (a list of frozensets)."""
    ### BEGIN SOLUTION
    subsets = [frozenset()]
    for x in items:                          # each new element doubles the subsets: the old ones, plus the old ones with x added
        subsets += [s | {x} for s in subsets]
    return subsets
    ### END SOLUTION

# %%
from itertools import combinations


def canonical(subsets):
    """Put the subsets in a fixed order so they're easy to compare."""
    return sorted(tuple(sorted(s)) for s in subsets)


def power_set_checked(items):
    result = power_set(items)
    return canonical(result) if len(result) == len(set(result)) else "some subsets are repeated"


def power_set_brute(items):
    return canonical(frozenset(c) for r in range(len(items) + 1) for c in combinations(items, r))


check(power_set_checked, [
    (([],), [()]),
    (([7],), [(), (7,)]),
    (([1, 2],), [(), (1,), (1, 2), (2,)]),
    (([3, 1, 2],), [(), (1,), (1, 2), (1, 2, 3), (1, 3), (2,), (2, 3), (3,)]),
], name="power_set")
check(power_set_checked, random_cases(lambda rng: (rng.sample(range(20), rng.randint(0, 8)),), power_set_brute), name="power_set")

# %% [markdown]
# ## 3. Exercise: check which properties a relation has
#
# A binary relation R on a set S is just a set of ordered pairs (a, b). The four common properties are:
#
# - Reflexive: every a ∈ S has (a, a) ∈ R.
# - Symmetric: whenever (a, b) ∈ R, (b, a) ∈ R too.
# - Antisymmetric: whenever (a, b) and (b, a) are both in R, a = b.
# - Transitive: whenever (a, b) and (b, c) are both in R, (a, c) ∈ R too.
#
# Write `relation_properties(elements, pairs)`, returning a tuple of four booleans: `(reflexive, symmetric, antisymmetric, transitive)`.
# Hint: turn `pairs` into a `set` first, so that checking "is (a, b) in R?" takes only O(1).

# %% site
def relation_properties(elements, pairs):
    """Return (reflexive, symmetric, antisymmetric, transitive)."""
    ### BEGIN SOLUTION
    R = set(pairs)
    refl = all((a, a) in R for a in elements)
    sym = all((b, a) in R for (a, b) in R)
    antisym = all(a == b or (b, a) not in R for (a, b) in R)
    after = {x: set() for x in elements}     # after[x]: the elements x reaches directly
    for (b, c) in R:
        after[b].add(c)
    trans = all(after[b] <= after[a] for (a, b) in R)   # whatever b reaches, a must reach too
    return (refl, sym, antisym, trans)
    ### END SOLUTION

# %%
def relation_brute(elements, pairs):
    """For comparison: follow the definitions directly and try every combination of elements."""
    R = list(pairs)
    S = list(elements)
    reflexive = all((a, a) in R for a in S)
    symmetric = all(((a, b) not in R) or ((b, a) in R) for a in S for b in S)
    antisymmetric = all(not ((a, b) in R and (b, a) in R) or a == b for a in S for b in S)
    transitive = all(not ((a, b) in R and (b, c) in R) or (a, c) in R for a in S for b in S for c in S)
    return (reflexive, symmetric, antisymmetric, transitive)


S6 = range(1, 7)


def rel(rule):
    return (list(S6), [(a, b) for a in S6 for b in S6 if rule(a, b)])


def make_relation_case(rng):
    n = rng.randint(1, 5)
    S = list(range(n))
    density = rng.random()
    pairs = [(a, b) for a in S for b in S if rng.random() < density]
    if rng.random() < 0.3:                   # now and then, fill in the diagonal so reflexive cases come up often too
        pairs = sorted(set(pairs) | {(a, a) for a in S})
    return (S, pairs)


check(relation_properties, [
    (rel(lambda a, b: a % 3 == b % 3), (True, True, False, True)),    # equivalence relation
    (rel(lambda a, b: b % a == 0), (True, False, True, True)),        # divides: a partial order
    (rel(lambda a, b: a < b), (False, False, True, True)),            # strict partial order
    (rel(lambda a, b: abs(a - b) <= 1), (True, True, False, False)),  # not transitive
    (([1, 2, 3], []), (False, True, True, True)),                     # empty relation: everything but reflexive holds vacuously
    (([1, 2], [(1, 1), (2, 2)]), (True, True, True, True)),           # equality: all four
])
check(relation_properties, random_cases(make_relation_case, relation_brute))

# %% [markdown]
# Look at the last two cases. The empty relation has no pairs at all, so no "whenever …, then …" rule can find a counterexample; this is called holding **vacuously**.
# The equality relation is both symmetric and antisymmetric, which shows that those two names aren't opposites.
#
# ## 4. Functions: injective, surjective, bijective
#
# A function f from A to B matches **every** element of A with exactly one element of B. In Python, you can represent one with a dictionary.
#
# - Injective: different inputs always give different outputs.
# - Surjective: every element of B gets matched.
# - Bijective: both injective and surjective, which means a one-to-one pairing.

# %%
from itertools import product


def describe(f, A, B):
    values = [f[a] for a in A]
    injective = len(set(values)) == len(values)
    surjective = set(values) == set(B)
    return injective, surjective


A3, B3 = ["a", "b", "c"], [0, 1, 2]
counts = {"injective": 0, "surjective": 0, "bijective": 0}
total = 0
for outputs in product(B3, repeat=len(A3)):  # list every function from A3 to B3
    f = dict(zip(A3, outputs))
    inj, sur = describe(f, A3, B3)
    total += 1
    counts["injective"] += inj
    counts["surjective"] += sur
    counts["bijective"] += inj and sur
print(f"There are 3³ = {total} functions from 3 elements to 3 elements, and among them", counts)

# %% [markdown]
# From 3 elements to 3 elements, the injective, surjective and bijective functions each number exactly 3! = 6. That's no coincidence: between two finite sets of the same size, an injective function is always surjective too.
#
# ## 5. Graphs: the degrees add up to twice the number of edges
#
# In an undirected graph, a vertex's degree is the number of edges touching it. Every edge has two endpoints, so the degrees always add up to twice the number of edges (the handshake lemma).
# Let's generate a few random graphs and check:

# %%
rng = random.Random(7)
for trial in range(3):
    n = rng.randint(4, 9)
    edges = {(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.4}
    degree = [0] * n
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    odd = sum(d % 2 for d in degree)
    print(f"{n} vertices, {len(edges)} edges: degrees {degree}, total {sum(degree)} = 2 × {len(edges)}; {odd} vertices have odd degree")

# %% [markdown]
# ## 6. Challenge: count connected components
#
# In an undirected graph, vertices that can reach one another along edges form a **connected component**.
# LeetCode [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/) and [UVa 459 Graph Connectivity](https://onlinejudge.org/external/4/459.pdf) (a problem from Taiwan's CPE programming exam) are both this kind of problem:
# given the vertices and edges, how many pieces does the graph fall into?
#
# Write `count_components(n, edges)`: the vertices are 0 to n − 1, and `edges` is a list of (u, v).
# The approach: start from each vertex you haven't visited yet, and use a stack (or a queue) to mark every vertex you can reach; the number of times you had to start is the number of connected components.

# %%
def count_components(n, edges):
    """Return the number of connected components of an undirected graph."""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * n
    count = 0
    for s in range(n):
        if seen[s]:
            continue
        count += 1                           # found a new piece
        seen[s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
    return count
    ### END SOLUTION

# %%
def components_brute(n, edges):
    """For comparison: every vertex starts in its own group, and each edge merges two groups (slow, but straightforward)."""
    groups = [{v} for v in range(n)]
    for u, v in edges:
        gu = next(g for g in groups if u in g)
        gv = next(g for g in groups if v in g)
        if gu is not gv:
            groups.remove(gv)
            gu |= gv
    return len(groups)


def make_graph(rng, max_n=12):
    n = rng.randint(1, max_n)
    edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, n + 2))]
    return (n, edges)


check(count_components, [
    ((1, []), 1),
    ((4, []), 4),
    ((5, [(0, 1), (1, 2), (3, 4)]), 2),
    ((3, [(0, 0), (1, 2), (2, 1)]), 2),
    ((6, [(0, 1), (2, 3), (4, 5), (1, 2), (3, 4)]), 1),
])
check(count_components, random_cases(make_graph, components_brute))

# %% [markdown]
# ## 7. Exercise: decide whether a graph is a tree
#
# There are several equivalent ways to say an undirected graph is a (free) tree, and one of them is the handiest: **it's connected, and it has exactly one fewer edge than vertices**.
# This is also the same kind of problem as LeetCode 261 (Graph Valid Tree).
#
# Write `is_tree(n, edges)`. Watch out for two traps: an edge from a vertex to itself (a self-loop), and repeated edges between the same two vertices. Both of them keep a graph from being a tree.
# Hint: you can use the `count_components` you just wrote.

# %% site
def is_tree(n, edges):
    """The vertices are 0..n−1. Return whether this undirected graph is a tree."""
    ### BEGIN SOLUTION
    return len(edges) == n - 1 and count_components(n, edges) == 1
    ### END SOLUTION

# %%
def is_tree_brute(n, edges):
    """For comparison: use a different characterization, connected with no cycles. A cycle shows up when an edge's two ends are already in the same group."""
    groups = [{v} for v in range(n)]
    for u, v in edges:
        gu = next(g for g in groups if u in g)
        gv = next(g for g in groups if v in g)
        if gu is gv:
            return False                     # u and v were already connected, so this edge makes a cycle
        groups.remove(gv)
        gu |= gv
    return len(groups) == 1


def make_tree_case(rng):
    n = rng.randint(1, 9)
    if rng.random() < 0.5:                   # half the time, build a real tree and then break it a little at random
        edges = [(rng.randrange(v), v) for v in range(1, n)]
        if rng.random() < 0.4:
            edges.append((rng.randrange(n), rng.randrange(n)))
        if edges and rng.random() < 0.3:
            edges.pop(rng.randrange(len(edges)))
    else:
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, n))]
    return (n, edges)


check(is_tree, [
    ((1, []), True),
    ((2, [(0, 1)]), True),
    ((2, []), False),
    ((3, [(0, 1), (1, 0)]), False),
    ((4, [(0, 1), (1, 2), (2, 0)]), False),
    ((4, [(0, 1), (0, 2), (0, 3)]), True),
    ((3, [(0, 0), (1, 2)]), False),
])
check(is_tree, random_cases(make_tree_case, is_tree_brute))

# %% [markdown]
# ## What's next
#
# - Chapter 20 gives a full introduction to graph traversal: [Elementary Graph Algorithms](https://algorithm.sectools.tw/en/graph/elementary/)
# - The next notebook is `appC-counting-and-probability.ipynb`: count how many possibilities there are, then work out the probabilities.
