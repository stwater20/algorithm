# %% [markdown]
# # Approximation Algorithms
#
# Companion article on the website: [Approximation Algorithms](https://algorithm.sectools.tw/en/topics/approximation/)
#
# 1. The vertex cover 2-approximation (exercise), compared with the best answer found by brute force
# 2. Metric TSP: minimum spanning tree + preorder walk (exercise)
# 3. The greedy method for set cover (exercise)
# 4. Small experiments: random MAX-3-SAT, linear-programming rounding, and an FPTAS for subset sum
# 5. Challenge: the shortest superstring (the LeetCode 943 pattern), exact and greedy approximate
#
# For every approximation algorithm, we put it side by side with "the best answer found by brute force" so you can see for yourself that the guarantee really holds.

# %% [include] _check.py

# %%
import itertools
import math

# %% [markdown]
# ## 1. Vertex cover: take both endpoints
#
# Each time, grab an edge `(u, v)` that isn't covered yet, put both `u` and `v` into the answer, and cross off every edge that touches them.
# For "pick any edge," just follow the order of `edges`: take the first edge left in the list each time. Return a `set`.

# %% site
def approx_vertex_cover(edges):
    """The vertex cover 2-approximation: return a set of vertices, guaranteed to be at most twice the best answer."""
    ### BEGIN SOLUTION
    cover = set()
    remaining = list(edges)                  # edges not covered yet
    while remaining:
        u, v = remaining[0]                  # pick any edge
        cover.update((u, v))                 # take both endpoints
        remaining = [(a, b) for a, b in remaining
                     if a not in cover and b not in cover]
    return cover
    ### END SOLUTION

# %%
def min_vertex_cover_size(n, edges):
    """Brute force: try every size from small to large and find the smallest vertex cover. Only for very small graphs."""
    for size in range(n + 1):
        for group in itertools.combinations(range(n), size):
            s = set(group)
            if all(u in s or v in s for u, v in edges):
                return size
    return n


def cover_report(n, edges):
    """Return (is it a valid cover, is it within twice the best)."""
    c = approx_vertex_cover(edges)
    valid = all(u in c or v in c for u, v in edges)
    return (valid, len(c) <= 2 * min_vertex_cover_size(n, edges))


def make_graph(rng):
    n = rng.randint(1, 8)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.35]
    rng.shuffle(edges)                       # shuffling the order is like a different "pick any edge"
    return (n, edges)


STAR = [(0, k) for k in range(1, 6)]         # center 0 joined to 1 through 5
PAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]     # four separate edges
check(approx_vertex_cover, [
    ((STAR,), {0, 1}),                       # the best is {0}: exactly 2 times
    ((PAIRS,), set(range(8))),               # the best is 4 vertices: exactly 2 times
    (([],), set()),
    (([(0, 1), (1, 2), (2, 3)],), {0, 1, 2, 3}),
])
check(cover_report, random_cases(make_graph, lambda n, edges: (True, True)))

# %% [markdown]
# A small experiment: across many random graphs, how much bigger is the approximate answer than the best one, typically?

# %%
try:
    rng = random.Random(35)
    ratios = []
    for _ in range(300):
        n, edges = make_graph(rng)
        if edges:
            ratios.append(len(approx_vertex_cover(edges)) / min_vertex_cover_size(n, edges))
    print(f"Average ratio {sum(ratios) / len(ratios):.2f}, worst {max(ratios):.2f}; the guaranteed limit is 2")
except NotImplementedError:
    print("✏️ Finish approx_vertex_cover above first, then come back and run this cell.")

# %% [markdown]
# ## 2. Metric TSP: walk the minimum spanning tree
#
# Below is Prim's algorithm from Chapter 21, ready for you: it grows a minimum spanning tree from place 0 and returns each place's parent in the tree (place 0's parent is −1).
# Please complete `approx_tsp`: sort each vertex's children by number from small to large, do a preorder walk, and finish by returning to 0.
# The tour you return looks like `[0, 3, 1, 2, 0]`, starting and ending at 0.

# %%
def prim_mst(dist):
    """dist[i][j] is the distance between two places. Return parent, where parent[v] is v's parent in the minimum spanning tree."""
    n = len(dist)
    best, parent, done = [math.inf] * n, [-1] * n, [False] * n
    best[0] = 0
    for _ in range(n):
        u = min((v for v in range(n) if not done[v]), key=lambda v: best[v])
        done[u] = True
        for v in range(n):
            if not done[v] and dist[u][v] < best[v]:
                best[v], parent[v] = dist[u][v], u
    return parent

# %% site
def approx_tsp(dist):
    """The metric TSP 2-approximation: a preorder walk of the minimum spanning tree, then back to the start."""
    ### BEGIN SOLUTION
    parent = prim_mst(dist)                  # grow an MST from place 0
    n = len(dist)
    children = [[] for _ in range(n)]
    for v in range(1, n):
        children[parent[v]].append(v)        # added in increasing order of number
    order = []

    def preorder(u):
        order.append(u)                      # record it on the first visit
        for c in children[u]:
            preorder(c)

    preorder(0)
    return order + [0]                       # follow the stops, then return to the start
    ### END SOLUTION

# %%
def tour_length(dist, tour):
    return sum(dist[a][b] for a, b in zip(tour, tour[1:]))


def best_tour_length(dist):
    n = len(dist)
    return min(tour_length(dist, (0,) + p + (0,)) for p in itertools.permutations(range(1, n)))


def distances(points):
    return [[math.dist(p, q) for q in points] for p in points]


def tsp_report(points):
    """Return (is it a valid tour, is its length within twice the best)."""
    dist = distances(points)
    tour = approx_tsp(dist)
    valid = tour[0] == tour[-1] == 0 and sorted(tour[:-1]) == list(range(len(points)))
    return (valid, tour_length(dist, tour) <= 2 * best_tour_length(dist) + 1e-9)


SQUARE = [(0, 0), (4, 0), (4, 3), (0, 3), (2, 6)]
check(approx_tsp, [
    ((distances(SQUARE),), [0, 3, 4, 2, 1, 0]),
    ((distances([(0, 0), (5, 5)]),), [0, 1, 0]),
    ((distances([(0, 0)]),), [0, 0]),
    ((distances([(0, 0), (1, 0), (2, 0), (3, 0)]),), [0, 1, 2, 3, 0]),
])
check(tsp_report, random_cases(
    lambda rng: ([(rng.randint(0, 50), rng.randint(0, 50)) for _ in range(rng.randint(2, 7))],),
    lambda pts: (True, True),
))

# %% [markdown]
# A small experiment: the MST length, the approximate tour and the best tour always satisfy MST ≤ best ≤ approximate ≤ 2 × MST.

# %%
try:
    rng = random.Random(2026)
    for trial in range(5):
        pts = [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(8)]
        dist = distances(pts)
        parent = prim_mst(dist)
        mst = sum(dist[v][parent[v]] for v in range(1, len(pts)))
        approx = tour_length(dist, approx_tsp(dist))
        opt = best_tour_length(dist)
        print(f"MST {mst:6.1f} ≤ best {opt:6.1f} ≤ approx {approx:6.1f} ≤ 2·MST {2 * mst:6.1f}   ratio {approx / opt:.2f}")
except NotImplementedError:
    print("✏️ Finish approx_tsp above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Set cover: pick the best deal each time
#
# `sets` is a list of Python `set`s. In each round, pick the set with "the largest intersection with the elements not yet covered,"
# **choosing the lowest index on a tie**, until everything is covered. Return the chosen indices (in the order they were chosen). You may assume a full cover is always possible.

# %% site
def greedy_set_cover(universe, sets):
    """Greedy set cover: each time, pick the set that newly covers the most elements."""
    ### BEGIN SOLUTION
    uncovered = set(universe)                # elements not covered yet
    chosen = []
    while uncovered:
        best = max(range(len(sets)),
                   key=lambda i: len(sets[i] & uncovered))   # on a tie, max keeps the first one
        chosen.append(best)
        uncovered -= sets[best]
    return chosen
    ### END SOLUTION

# %%
def greedy_reference(universe, sets):
    uncovered, chosen = set(universe), []
    while uncovered:
        gains = [len(s & uncovered) for s in sets]
        best = gains.index(max(gains))
        chosen.append(best)
        uncovered -= sets[best]
    return chosen


def make_set_cover(rng):
    n = rng.randint(1, 8)
    sets = [set(rng.sample(range(1, n + 1), rng.randint(1, n))) for _ in range(rng.randint(1, 6))]
    for x in range(1, n + 1):                # make sure every element belongs to at least one set
        if not any(x in s for s in sets):
            rng.choice(sets).add(x)
    return (set(range(1, n + 1)), sets)


TRAP = [{1, 2, 3}, {4, 5, 6}, {1, 2, 4, 5}, {2, 3}, {5, 6}]
check(greedy_set_cover, [
    ((range(1, 7), TRAP), [2, 0, 1]),        # the best needs only [0, 1]; greedy uses one extra
    (({1, 2, 3}, [{1}, {2}, {3}, {1, 2, 3}]), [3]),
    (({1, 2}, [{1}, {2}]), [0, 1]),
    ((set(), [{1}]), []),
])
check(greedy_set_cover, random_cases(make_set_cover, greedy_reference))

# %% [markdown]
# A small experiment: how does the number of sets greedy uses compare with the best answer, and with the H(s) guarantee? (s is the size of the largest set)

# %%
def min_set_cover_size(universe, sets):
    for k in range(len(sets) + 1):
        for group in itertools.combinations(sets, k):
            if set().union(*group) >= set(universe):
                return k
    return len(sets)


def bigger_set_cover(rng, n=10, m=8):
    sets = [set(rng.sample(range(1, n + 1), rng.randint(2, 5))) for _ in range(m)]
    for x in range(1, n + 1):
        if not any(x in s for s in sets):
            rng.choice(sets).add(x)
    return set(range(1, n + 1)), sets


try:
    rng = random.Random(7)
    worse, worst = 0, 1.0
    examples = [(set(range(1, 7)), TRAP)] + [bigger_set_cover(rng) for _ in range(300)]
    for universe, sets in examples:
        g, opt = len(greedy_set_cover(universe, sets)), min_set_cover_size(universe, sets)
        h = sum(1 / k for k in range(1, max(len(s) for s in sets) + 1))
        assert g <= h * opt + 1e-9               # the guarantee always holds
        worse += g > opt
        worst = max(worst, g / opt)
    print(f"In {len(examples)} examples, greedy used more sets than the best {worse} times; at worst it was {worst:.2f} times the best,")
    print("and not a single one went over the H(s) guarantee.")
except NotImplementedError:
    print("✏️ Finish greedy_set_cover above first, then come back and run this cell.")

# %% [markdown]
# ## 4. Three small experiments (the code is all written; just run it)
#
# ### 4-1 Random MAX-3-SAT
#
# Flip a coin once for each variable. Each clause (three different variables) holds with probability 7/8, so on average 7m/8 clauses hold.

# %%
def count_satisfied(clauses, values):
    return sum(any(values[abs(x)] == (x > 0) for x in c) for c in clauses)


rng = random.Random(8)
n, m = 12, 100
clauses = [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), 3)] for _ in range(m)]
results = []
for _ in range(3000):
    values = {v: rng.random() < 0.5 for v in range(1, n + 1)}
    results.append(count_satisfied(clauses, values))
best = max(count_satisfied(clauses, dict(zip(range(1, n + 1), bits)))
           for bits in itertools.product([False, True], repeat=n))
print(f"Random settings satisfy {sum(results) / len(results):.1f} clauses on average (7m/8 = {7 * m / 8}); the best is {best}")

# %% [markdown]
# ### 4-2 Linear-programming rounding (weighted vertex cover)
#
# The linear program for vertex cover has a special property: it always has an optimal solution in which every xᵥ is just 0, ½ or 1.
# So on a small graph we can try all 3ⁿ of these "half-integral" solutions as a way of solving the linear program, then choose the vertices with xᵥ ≥ ½.

# %%
def lp_vertex_cover(n, edges, w):
    best, best_x = math.inf, None
    for x in itertools.product([0, 0.5, 1], repeat=n):
        if all(x[u] + x[v] >= 1 for u, v in edges):
            cost = sum(w[v] * x[v] for v in range(n))
            if cost < best:
                best, best_x = cost, x
    return best, best_x


def weighted_opt(n, edges, w):
    return min(sum(w[v] for v in range(n) if mask >> v & 1)
               for mask in range(1 << n)
               if all(mask >> u & 1 or mask >> v & 1 for u, v in edges))


rng = random.Random(3)
for trial in range(5):
    n = 6
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.45]
    w = [rng.randint(1, 9) for _ in range(n)]
    lp, x = lp_vertex_cover(n, edges, w)
    rounded = sum(w[v] for v in range(n) if x[v] >= 0.5)
    opt = weighted_opt(n, edges, w)
    print(f"LP lower bound {lp:5.1f} ≤ best {opt:3} ≤ rounded {rounded:3} ≤ 2 × lower bound {2 * lp:5.1f}")

# %% [markdown]
# ### 4-3 An FPTAS for subset sum
#
# Trimming keeps the list short the whole time; the smaller ε is, the more accurate the answer, but the longer the list.

# %%
def trim(sums, delta):
    kept = [sums[0]]
    for y in sums[1:]:
        if y > kept[-1] * (1 + delta):       # keep it only if it is far enough from the last one kept
            kept.append(y)
    return kept


def approx_subset_sum(nums, target, eps):
    delta, sums, longest = eps / (2 * len(nums)), [0], 1
    for x in nums:
        merged = sorted(set(sums + [s + x for s in sums]))
        sums = [s for s in trim(merged, delta) if s <= target]
        longest = max(longest, len(sums))
    return max(sums), longest


def exact_subset_sum(nums, target):
    sums = {0}
    for x in nums:
        sums |= {s + x for s in sums if s + x <= target}
    return max(sums), len(sums)


rng = random.Random(11)
nums = [rng.randint(1000, 9999) for _ in range(18)]
target = sum(nums) // 3
exact, size = exact_subset_sum(nums, target)
print(f"Exact answer {exact}; the exact list grows to {size:,} sums")
for eps in [0.5, 0.1, 0.01]:
    value, longest = approx_subset_sum(nums, target, eps)
    print(f"ε = {eps:<4}: approximate answer {value} ({(exact - value) / exact:.3%} off), and the list never grows past {longest}")

# %% [markdown]
# ## 5. Challenge: the shortest superstring
#
# Given a few strings (none of which is a substring of another), find the shortest string that contains every one of them.
# This problem is NP-hard; but with only a dozen or so strings, bitmask dynamic programming solves it exactly:
# `dp[mask][last]` = the shortest length when "the strings in mask have been used and the last one is last."
# LeetCode [943. Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/) is exactly this kind of problem.
#
# Hint: first compute `overlap[i][j]`: the largest number of characters by which the end of string i can overlap the start of string j. Appending j then adds only `len(words[j]) - overlap[i][j]` characters.
# Remember to record "where you came from," so you can rebuild the string at the end.

# %%
def shortest_superstring(words):
    """Return a shortest string that contains every word in words."""
    ### BEGIN SOLUTION
    n = len(words)
    overlap = [[0] * n for _ in range(n)]
    for i, a in enumerate(words):
        for j, b in enumerate(words):
            if i != j:
                for k in range(min(len(a), len(b)) - 1, 0, -1):
                    if a.endswith(b[:k]):
                        overlap[i][j] = k
                        break
    full = (1 << n) - 1
    dp = [[math.inf] * n for _ in range(1 << n)]
    back = [[-1] * n for _ in range(1 << n)]
    for i in range(n):
        dp[1 << i][i] = len(words[i])
    for mask in range(1 << n):
        for last in range(n):
            if dp[mask][last] == math.inf:
                continue
            for nxt in range(n):
                if mask >> nxt & 1:
                    continue
                cand = dp[mask][last] + len(words[nxt]) - overlap[last][nxt]
                if cand < dp[mask | 1 << nxt][nxt]:
                    dp[mask | 1 << nxt][nxt] = cand
                    back[mask | 1 << nxt][nxt] = last
    last = min(range(n), key=lambda i: dp[full][i])
    order, mask = [], full
    while last != -1:                        # walk back along back[] to get the joining order
        order.append(last)
        mask, last = mask ^ (1 << last), back[mask][last]
    order.reverse()
    result = words[order[0]]
    for a, b in zip(order, order[1:]):
        result += words[b][overlap[a][b]:]
    return result
    ### END SOLUTION

# %%
def merge_in_order(words):
    """Join the strings in order, overlapping as much as possible each time."""
    result = words[0]
    for w in words[1:]:
        k = next(k for k in range(min(len(result), len(w)), -1, -1) if result.endswith(w[:k]))
        result += w[k:]
    return result


def brute_superstring_length(words):
    return min(len(merge_in_order(list(p))) for p in itertools.permutations(words))


def superstring_report(words):
    s = shortest_superstring(words)
    return (all(w in s for w in words), len(s))


def make_words(rng):
    while True:
        words = list({"".join(rng.choice("abc") for _ in range(rng.randint(2, 5))) for _ in range(rng.randint(1, 5))})
        if not any(a != b and a in b for a in words for b in words):
            return (sorted(words),)


check(superstring_report, [
    ((["cat", "atom", "tomb"],), (True, 6)),           # catomb
    ((["ab", "bc", "ca"],), (True, 4)),                 # abca, bcab or cabc
    ((["xyz"],), (True, 3)),
    ((["ab", "cd"],), (True, 4)),                       # no overlap: just join them
])
check(superstring_report, random_cases(make_words, lambda words: (True, brute_superstring_length(words))))

# %% [markdown]
# With many strings, even the 2ⁿ dynamic program can't keep up. A common approximation is **greedy merging**: each time, merge the two strings that overlap the most into one.
# Below we compare it with the exact answer (its length is known to be at most 3.5 times the best, and people conjecture it is never more than 2 times).

# %%
def greedy_superstring(words):
    words = list(words)
    while len(words) > 1:
        best = (-1, 0, 1)
        for i, a in enumerate(words):
            for j, b in enumerate(words):
                if i != j:
                    k = next(k for k in range(min(len(a), len(b)), -1, -1) if a.endswith(b[:k]))
                    best = max(best, (k, -i, -j))
        k, i, j = best[0], -best[1], -best[2]
        merged = words[i] + words[j][k:]
        words = [w for t, w in enumerate(words) if t not in (i, j)] + [merged]
    return words[0]


try:
    rng = random.Random(943)
    worst = 1.0
    for _ in range(200):
        (words,) = make_words(rng)
        worst = max(worst, len(greedy_superstring(words)) / len(shortest_superstring(words)))
    print(f"Across 200 random sets of strings, greedy merging was at worst {worst:.2f} times the exact answer")
except NotImplementedError:
    print("✏️ Finish shortest_superstring above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - LeetCode: [a solution to 943. Find the Shortest Superstring](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0943_find_the_shortest_superstring.py) (its comments are in Traditional Chinese)
# - The next notebook is `appA-summations.ipynb`: it makes the summation tools used in this chapter, such as harmonic numbers and logarithm estimates, more solid.
