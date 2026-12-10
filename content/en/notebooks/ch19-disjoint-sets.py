# %% [markdown]
# # Disjoint Sets (Union-Find)
#
# Companion article on the website: [Disjoint Sets](https://algorithm.sectools.tw/en/advanced-ds/disjoint-sets/)
#
# 1. The most naive approach: everyone remembers their own group number
# 2. Write `DisjointSet` yourself: `find` (with path compression) and `union` (by rank)
# 3. Write `count_components` yourself: count the connected components (the pattern behind LeetCode 547 and UVa 10583)
# 4. Challenge: `redundant_connection`, find the one extra edge (LeetCode 684)
# 5. A small experiment: how many steps each of the two tricks saves

# %% [include] _check.py

# %% [markdown]
# ## 1. The most naive approach: group numbers
#
# The most intuitive idea is to have everyone remember "which group number I belong to." Asking whether two people are in the same group just compares numbers, which is very fast;
# but merging two groups means changing the number of "every single person" in one of them. Below we count how many changes the worst case needs.

# %%
def naive_demo(n):
    label = list(range(n))                  # at first everyone is a group of their own
    changes = 0
    for k in range(1, n):                   # each time, merge "the current big group" into person k's group
        old, new = label[0], label[k]
        for i in range(n):
            if label[i] == old:
                label[i] = new
                changes += 1
    return changes


for n in (10, 100, 1000):
    print(f"n = {n:>4}: {n - 1} merges changed {naive_demo(n):>7,} group numbers in total (n² / 2 ≈ {n * n // 2:,})")

# %% [markdown]
# Changing the big group every time takes about n² / 2 changes in total. Switching to "merge the smaller group into the larger one" helps a lot (the weighted union from the article),
# but an even more elegant approach is the forest in the next section.
#
# ## 2. Write `DisjointSet` yourself
#
# Each group is a tree, and the root is the group's representative. `parent[x]` records the node one level above x; a root's `parent` points to itself.
#
# - `find(x)`: follow `parent` up to the root and return it. **Path compression**: afterward, set the `parent` of every node along the way straight to the root.
# - `union(a, b)`: find both roots; if they're the same, return `False`. Otherwise merge them and return `True`.
#   **Union by rank**: the root with the smaller rank goes under the root with the larger rank; when the ranks are equal, attach either way and add 1 to the new root's rank.
#
# Hint: write `find` with a loop, so a very long chain can't make Python's recursion too deep. You can walk once to find the root, then walk a second time to update `parent`.

# %% site
class DisjointSet:
    def __init__(self, n):
        self.parent = list(range(n))        # at first every node is a group of its own
        self.rank = [0] * n

    def find(self, x):
        """Return the representative (root) of x's group, doing path compression along the way."""
        ### BEGIN SOLUTION
        root = x
        while self.parent[root] != root:    # first pass: find the root
            root = self.parent[root]
        while self.parent[x] != root:       # second pass: every node on the path points straight at the root
            self.parent[x], x = root, self.parent[x]
        return root
        ### END SOLUTION

    def union(self, a, b):
        """Merge the groups of a and b; return False if they were already the same group, True if a merge happened."""
        ### BEGIN SOLUTION
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:   # keep ra as the one with the larger (or equal) rank
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True
        ### END SOLUTION

    def same(self, a, b):
        return self.find(a) == self.find(b)

# %%
def run_ops(n, ops):
    """Run the operations in order and collect the return value of every union and same."""
    ds = DisjointSet(n)
    return [ds.union(a, b) if op == "union" else ds.same(a, b) for op, a, b in ops]


def brute_ops(n, ops):
    """For comparison: every node just records its group number."""
    label, out = list(range(n)), []
    for op, a, b in ops:
        if op == "union":
            out.append(label[a] != label[b])
            old = label[b]
            label = [label[a] if g == old else g for g in label]
        else:
            out.append(label[a] == label[b])
    return out


def rank_stays_small(n, ops):
    """Union by rank guarantees a rank of at most log₂ n, which means the trees never get too tall."""
    ds = DisjointSet(n)
    for op, a, b in ops:
        ds.union(a, b) if op == "union" else ds.same(a, b)
    return max(ds.rank) <= n.bit_length() - 1


def make_ops(rng):
    n = rng.randint(1, 30)
    return (n, [(rng.choice(["union", "union", "same"]), rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 60))])


check(run_ops, [
    ((5, [("same", 0, 1), ("union", 0, 1), ("same", 0, 1), ("union", 1, 0)]), [False, True, True, False]),
    ((6, [("union", 0, 1), ("union", 2, 3), ("union", 1, 3), ("same", 0, 2), ("same", 4, 5)]), [True, True, True, True, False]),
    ((1, [("same", 0, 0), ("union", 0, 0)]), [True, False]),
], name="DisjointSet")
check(run_ops, random_cases(make_ops, brute_ops), name="DisjointSet")
check(rank_stays_small, random_cases(make_ops, lambda n, ops: True), name="union by rank")

# %% [markdown]
# ## 3. Write `count_components` yourself
#
# There are n vertices (numbered 0 to n − 1) and some undirected edges; work out how many connected components there are.
# There are n pieces at the start; every edge that actually joins two pieces (`union` returns `True`) reduces the count by 1.
#
# This is the pattern behind LeetCode [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/)
# and UVa 10583 (Ubiquitous Religions), a classic in programming-contest practice sets.

# %% site
def count_components(n, edges):
    """Return the number of connected components for n vertices with these edges."""
    ### BEGIN SOLUTION
    ds = DisjointSet(n)
    count = n
    for u, v in edges:
        if ds.union(u, v):          # it really joined two pieces
            count -= 1
    return count
    ### END SOLUTION

# %%
def brute_components(n, edges):
    """For comparison: start one traversal from every vertex not yet visited."""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen, count = [False] * n, 0
    for s in range(n):
        if not seen[s]:
            count += 1
            seen[s], stack = True, [s]
            while stack:
                for w in adj[stack.pop()]:
                    if not seen[w]:
                        seen[w] = True
                        stack.append(w)
    return count


def make_graph(rng):
    n = rng.randint(1, 25)
    return (n, [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 30))])


check(count_components, [
    ((1, []), 1),
    ((4, []), 4),
    ((5, [(0, 1), (1, 2), (3, 4)]), 2),
    ((5, [(0, 1), (1, 2), (2, 0), (3, 3)]), 3),
    ((3, [(0, 1), (0, 1), (1, 2)]), 1),
])
check(count_components, random_cases(make_graph, brute_components))

# %% [markdown]
# ## 4. Challenge: find the one extra edge
#
# There's an undirected graph with n vertices (numbered 1 to n): it started out as a tree, and then one more edge was added, so the graph now contains exactly one cycle.
# The edges come in a given order. Find the edge whose removal leaves a tree; if several edges would work, return the one that comes last in the order.
#
# This is the pattern of LeetCode [684. Redundant Connection](https://leetcode.com/problems/redundant-connection/).
#
# Hint: add the edges to a `DisjointSet` in order. The first edge whose two ends are "already connected" is the last edge of the cycle to appear. Why?

# %%
def redundant_connection(edges):
    """edges holds n edges, with vertices numbered 1 to n; return the edge [u, v] that should be removed."""
    ### BEGIN SOLUTION
    ds = DisjointSet(len(edges) + 1)
    for u, v in edges:
        if not ds.union(u, v):          # the two ends were already connected: this edge closes the cycle
            return [u, v]
    return []
    ### END SOLUTION

# %%
def brute_redundant(edges):
    """For comparison: try removing edges from the last one backward; if what's left is connected, that's the answer."""
    n = len(edges)
    for skip in range(n - 1, -1, -1):
        rest = [(u - 1, v - 1) for k, (u, v) in enumerate(edges) if k != skip]
        if brute_components(n, rest) == 1:
            return list(edges[skip])
    return []


def make_tree_plus_one(rng):
    n = rng.randint(3, 20)
    names = list(range(1, n + 1))
    rng.shuffle(names)
    edges = [[names[rng.randrange(k)], names[k]] for k in range(1, n)]   # a random tree
    have = {frozenset(e) for e in edges}
    while True:
        u, v = rng.sample(range(1, n + 1), 2)
        if frozenset((u, v)) not in have:
            break
    edges.append([u, v])
    rng.shuffle(edges)
    return ([e if rng.random() < 0.5 else e[::-1] for e in edges],)


check(redundant_connection, [
    (([[1, 2], [1, 3], [2, 3]],), [2, 3]),
    (([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]],), [1, 4]),
    (([[3, 4], [1, 2], [2, 4], [3, 1], [5, 3]],), [3, 1]),
])
check(redundant_connection, random_cases(make_tree_plus_one, brute_redundant))

# %% [markdown]
# ## 5. A small experiment: how many steps each trick saves
#
# Let's count how many steps `find` climbs in total. The order of operations is deliberately one that "piles up into a long chain without the tricks":
# first union(1, 0), union(2, 0), …, then a few finds on every node.

# %%
def count_steps(n, by_rank, compress, finds_per_node=3):
    parent, rank, steps = list(range(n)), [0] * n, 0

    def find(x):
        nonlocal steps
        root = x
        while parent[root] != root:
            root = parent[root]
            steps += 1
        if compress:
            while parent[x] != root:
                parent[x], x = root, parent[x]
        return root

    for k in range(1, n):
        ra, rb = find(k), find(0)
        if ra == rb:
            continue
        if by_rank and rank[ra] < rank[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        if by_rank and rank[ra] == rank[rb]:
            rank[ra] += 1
    order = random.Random(19).sample(range(n), n) * finds_per_node
    for x in order:
        find(x)
    return steps


n = 2000
for by_rank in (False, True):
    for compress in (False, True):
        label = f"union by rank {'on' if by_rank else 'off'}, path compression {'on' if compress else 'off'}:"
        print(f"{label:<42} find climbed {count_steps(n, by_rank, compress):>9,} steps in total")

# %% [markdown]
# With both tricks off, the step count is on the order of n² (nearly eight million steps); turning on just one of them cuts it by a factor of several hundred at a stroke, so each find climbs only a step or two on average.
# In theory, with both on, m operations take only O(m α(n)) in total, and α(n) never exceeds 4 for any realistic amount of data.
#
# ## What's next
#
# - LeetCode solutions: [547. Number of Provinces](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0547_number_of_provinces.py), [684. Redundant Connection](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0684_redundant_connection.py), [721. Accounts Merge](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0721_accounts_merge.py)
# - UVa problems: [solution to UVa 10583](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10583_ubiquitous_religions.py), [solution to UVa 10608](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10608_friends.py)
# - The next notebook is `ch20-elementary-graph-algorithms.ipynb`: BFS, DFS, and using traversals to understand the shape of a graph.
