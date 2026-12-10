# %% [markdown]
# # Minimum Spanning Trees
#
# Companion article: [Minimum Spanning Trees](https://algorithm.sectools.tw/en/graph/minimum-spanning-trees/)
#
# 1. The clumsy but always-correct method: try every spanning tree
# 2. Write `kruskal` yourself: sorting + disjoint sets
# 3. Write `prim` yourself: grow one tree with `heapq`
# 4. Challenge: when every pair of points in the plane can be connected, use the O(V²) Prim (a LeetCode 1584-style problem)
# 5. A small experiment: when all weights are different, there is only one minimum spanning tree

# %% [include] _check.py

# %% [markdown]
# ## 1. Start with the clumsiest method
#
# In this notebook, the vertices of a graph are `0` to `n - 1`, and the edges are a list of `(u, v, w)` tuples: an undirected edge of weight `w` between `u` and `v`.
#
# The most direct method: choose `n - 1` edges out of all the edges, check whether they connect every vertex (if they do, they form a spanning tree), and keep the one with the smallest total weight.
# This method is always correct, but the number of combinations explodes: choosing 9 edges out of 30 already gives more than fourteen million ways. We only use it to check answers.

# %%
from itertools import combinations

INF = float("inf")


def connects_all(n, chosen):
    """Do the edges in chosen connect all of 0..n-1? (A simple disjoint set.)"""
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    groups = n
    for u, v, _ in chosen:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            groups -= 1
    return groups == 1


def mst_weight_brute(n, edges):
    """Try every combination of n - 1 edges and return the total weight of a minimum spanning tree; return None if the graph is not connected."""
    best = None
    for chosen in combinations(edges, n - 1):
        if connects_all(n, chosen):
            total = sum(w for _, _, w in chosen)
            if best is None or total < best:
                best = total
    return best


# The town map from the website: A..H are numbered 0..7 in order
towns = "ABCDEFGH"
town_edges = [(towns.index(a), towns.index(b), w) for a, b, w in [
    ("A", "B", 4), ("A", "E", 7), ("A", "F", 9), ("B", "F", 3), ("B", "C", 8), ("C", "F", 6), ("C", "D", 5),
    ("C", "G", 10), ("D", "G", 2), ("D", "H", 12), ("E", "F", 11), ("F", "G", 1), ("G", "H", 13),
]]
print("Total cost of the town map's minimum spanning tree:", mst_weight_brute(8, town_edges))
print("The brute-force method tried", sum(1 for _ in combinations(town_edges, 7)), "combinations")

# %% [markdown]
# ## 2. Kruskal: sorting + disjoint sets
#
# Kruskal needs to answer two questions quickly: "are these two vertices already in the same set?" and "merge these two sets." That's exactly the job of a disjoint set.
# The `DisjointSet` below is already written for you (chapter 19 covers it in detail): `find` uses path compression and `union` merges by size, so both operations take nearly O(1) time.

# %% site
class DisjointSet:
    """Disjoint sets: find returns a set's representative, union merges two sets."""

    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:          # path compression: point every vertex on the way straight at the representative
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:      # hang the smaller set under the larger one
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True

# %% [markdown]
# Please complete `kruskal(n, edges)`: sort the edges by weight from smallest to largest and look at them one at a time. If the two ends are in different sets, take the edge and merge the two sets; if they're in the same set, skip it (it would form a cycle).
# Once you have `n - 1` edges you can stop early. Return `(total weight, chosen edges)`; if the graph is not connected (no matter what you choose, you can't reach `n - 1` edges), return `None`.
#
# The code next to the Kruskal animation on the website is exactly this function.

# %% site
def kruskal(n, edges):
    """Return (total weight, list of chosen edges); return None if the graph is not connected."""
    ### BEGIN SOLUTION
    sets = DisjointSet(n)                   # every vertex starts in its own set
    chosen, total = [], 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if sets.find(u) != sets.find(v):    # the two ends are in different sets
            chosen.append((u, v, w))
            total += w
            sets.union(u, v)                # merge the two sets into one
            if len(chosen) == n - 1:
                break                       # everything is connected, so stop early
        else:
            continue                        # would form a cycle: skip it
    if len(chosen) < n - 1:
        return None                         # the graph is not connected
    return total, chosen
    ### END SOLUTION

# %%
def kruskal_summary(n, edges):
    """Call kruskal and check that the chosen edges really form a spanning tree and that the total is right; if all is well, return the total weight."""
    result = kruskal(n, edges)
    if result is None:
        return None
    total, chosen = result
    pool = list(edges)
    for e in chosen:
        if tuple(e) not in pool:
            return f"chose an edge that is not in the graph: {e}"
        pool.remove(tuple(e))
    if len(chosen) != n - 1 or not connects_all(n, chosen):
        return "the chosen edges do not form a spanning tree"
    if sum(w for _, _, w in chosen) != total:
        return "the total weight does not match the chosen edges"
    return total


def make_weighted(rng, n_max=6):
    """A random weighted undirected graph with at most 10 edges (so brute force can keep up); weights 1..9 may repeat."""
    n = rng.randint(1, n_max)
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.6]
    rng.shuffle(pairs)
    return (n, [(u, v, rng.randint(1, 9)) for u, v in pairs[:10]])


check(kruskal_summary, [
    ((1, []), 0),
    ((2, []), None),                                          # two vertices, no edges: not connected
    ((2, [(0, 1, 5)]), 5),
    ((3, [(0, 1, 2), (1, 2, 2), (0, 2, 3)]), 4),
    ((8, town_edges), 34),
], name="kruskal")
check(kruskal_summary, random_cases(make_weighted, mst_weight_brute), name="kruskal")

# %% [markdown]
# ## 3. Prim: let one tree grow slowly
#
# Prim starts from the vertex `root`. Each time, it picks the cheapest edge between "vertices in the tree" and "vertices outside the tree," and pulls one new vertex in.
#
# First, here's the version shown next to the animation on the website: every vertex keeps a `key` (the least it would cost right now to attach it to the tree), and each round scans every vertex outside the tree and takes the one with the smallest `key`.
# Each round scans O(V) vertices, and there are V rounds, so this is O(V²). The adjacency list `adj[u]` holds `(v, w)` pairs.

# %%
def build_adj(n, edges):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def prim_array(n, adj, root=0):
    key = [INF] * n                         # cheapest way to attach to the tree
    parent = [None] * n
    in_tree = [False] * n
    key[root], total = 0, 0
    for _ in range(n):
        rest = [x for x in range(n) if not in_tree[x]]
        u = min(rest, key=lambda x: key[x])  # the vertex with the smallest key
        if key[u] == INF:
            return None                     # the graph is not connected
        in_tree[u] = True                   # attach u to the tree
        total += key[u]
        for v, w in adj[u]:
            if not in_tree[v] and w < key[v]:
                key[v] = w                  # a cheaper connection
                parent[v] = u
    return total, parent


total, parent = prim_array(8, build_adj(8, town_edges))
print("Total cost", total)
print("Where each town connects from:", {towns[v]: towns[p] for v, p in enumerate(parent) if p is not None})

# %% [markdown]
# When the graph is sparse, scanning every vertex in every round wastes a lot of time. Please use `heapq` to complete `prim(n, adj, root)`, which returns the total weight of a minimum spanning tree (or `None` if the graph is not connected).
#
# Python's `heapq` has no "lower the key of this vertex" operation. The usual approach is:
# - When you find a cheaper connection, simply push the new `(w, v)` onto the heap (don't worry about the old entry).
# - When you pop `(w, u)` and `u` is already in the tree, that entry is an outdated record; just skip it.
#
# The heap holds at most O(E) entries, so the time is O(E log V).

# %% site
import heapq


def prim(n, adj, root=0):
    """adj[u] is a list of (v, w). Return the total weight of a minimum spanning tree; return None if the graph is not connected."""
    ### BEGIN SOLUTION
    in_tree = [False] * n
    heap = [(0, root)]                      # (cost to attach, vertex)
    total = count = 0
    while heap and count < n:
        w, u = heapq.heappop(heap)
        if in_tree[u]:
            continue                        # outdated record: u was attached long ago
        in_tree[u] = True
        total += w
        count += 1
        for v, w2 in adj[u]:
            if not in_tree[v]:
                heapq.heappush(heap, (w2, v))
    return total if count == n else None
    ### END SOLUTION

# %%
check(prim, [
    ((1, [[]]), 0),
    ((2, [[], []]), None),
    ((3, build_adj(3, [(0, 1, 2), (1, 2, 2), (0, 2, 3)])), 4),
    ((8, build_adj(8, town_edges)), 34),
    ((8, build_adj(8, town_edges), 7), 34),                   # a different starting vertex, the same total cost
])
check(prim, random_cases(lambda rng: (lambda n, e: (n, build_adj(n, e), rng.randrange(n)))(*make_weighted(rng)),
                         lambda n, adj, root: mst_weight_brute(n, [(u, v, w) for u in range(n) for v, w in adj[u] if u < v])))

# %% [markdown]
# ## 4. Challenge: every pair of points in the plane can be connected
#
# You have some points in the plane. Any two of them can be connected, and the cost is their Manhattan distance |x₁ − x₂| + |y₁ − y₂|. Please complete `min_cost_connect_points(points)`:
# return the smallest total cost of connecting all the points. This is LeetCode [1584. Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/).
#
# This graph has V(V − 1) / 2 edges, so it's very dense. Instead of building every edge and sorting them (Kruskal would need O(V² log V)),
# borrow the idea of `prim_array` above: there's no need to build the edges. Each time a vertex joins the tree, compute its distance to every vertex outside the tree and use that to update `key`. The whole thing is O(V²).
#
# [UVa 10034 Freckles](https://onlinejudge.org/external/100/10034.pdf), a problem from Taiwan's CPE programming exam, is the same kind of problem, except that the distance is the straight-line distance.

# %%
def min_cost_connect_points(points):
    """points is a list of [x, y]. Return the smallest total cost of connecting every point, using Manhattan distance."""
    ### BEGIN SOLUTION
    n = len(points)
    key = [INF] * n
    in_tree = [False] * n
    key[0] = 0
    total = 0
    for _ in range(n):
        u = -1
        for x in range(n):                  # one scan to find the vertex outside the tree with the smallest key
            if not in_tree[x] and (u == -1 or key[x] < key[u]):
                u = x
        in_tree[u] = True
        total += key[u]
        ux, uy = points[u]
        for v in range(n):                  # use u to update the key of every vertex outside the tree
            if not in_tree[v]:
                d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                if d < key[v]:
                    key[v] = d
    return total
    ### END SOLUTION

# %%
def connect_brute(points):
    n = len(points)
    edges = [(i, j, abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]))
             for i in range(n) for j in range(i + 1, n)]
    return mst_weight_brute(n, edges)


check(min_cost_connect_points, [
    (([[0, 0]],), 0),
    (([[0, 0], [3, 4]],), 7),
    (([[0, 0], [2, 0], [2, 2], [0, 2]],), 6),
    (([[1, 1], [1, 1], [5, 1]],), 4),                         # points on top of each other are at distance 0
    (([[-3, 0], [0, 0], [3, 0], [0, 5]],), 11),
])
check(min_cost_connect_points, random_cases(
    lambda rng: ([[rng.randint(-10, 10), rng.randint(-10, 10)] for _ in range(rng.randint(1, 5))],),
    connect_brute,
))

# %% [markdown]
# A speed test: with the O(V²) approach, 800 points take about 640,000 small operations, which should finish within a second or two.

# %%
import time

rng = random.Random(1584)
many = [[rng.randint(-10 ** 6, 10 ** 6), rng.randint(-10 ** 6, 10 ** 6)] for _ in range(800)]
try:
    start = time.perf_counter()
    answer = min_cost_connect_points(many)
    print(f"The smallest total cost for 800 points is {answer:,}, which took {time.perf_counter() - start:.2f} seconds")
except NotImplementedError:
    print("✏️ Finish min_cost_connect_points above first, then come back and run this cell.")

# %% [markdown]
# ## 5. A small experiment: how many minimum spanning trees are there?
#
# The website says that when all the weights are different, there is only one minimum spanning tree; when some weights repeat, there may be several, but they all have the same total weight. Let's count them with brute force.

# %%
def count_msts(n, edges):
    best = mst_weight_brute(n, edges)
    return sum(1 for chosen in combinations(edges, n - 1)
               if connects_all(n, chosen) and sum(w for _, _, w in chosen) == best)


rng = random.Random(21)
for label, weights in (("All weights different", lambda m: rng.sample(range(1, 50), m)),
                       ("Weights only 1 and 2", lambda m: [rng.randint(1, 2) for _ in range(m)])):
    counts = []
    for _ in range(6):
        pairs = [(u, v) for u in range(5) for v in range(u + 1, 5)]   # the complete graph on 5 vertices: 10 edges
        edges = [(u, v, w) for (u, v), w in zip(pairs, weights(len(pairs)))]
        counts.append(count_msts(5, edges))
    print(f"{label}: the number of minimum spanning trees in each of the 6 graphs is {counts}")

# %% [markdown]
# ## What's next
#
# - LeetCode: [our solution to 1584. Min Cost to Connect All Points](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1584_min_cost_to_connect_all_points.py) (comments in Chinese)
# - CPE problem: [our solution to UVa 10034 Freckles](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10034_freckles.py) (comments in Chinese)
# - The next notebook is `ch22-shortest-paths.ipynb`: starting from one place, how far is the shortest trip to everywhere else?
