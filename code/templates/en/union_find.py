"""
Union-find template (disjoint set union, DSU) and Kruskal's minimum spanning tree
Lessons: https://algorithm.sectools.tw/en/advanced-ds/disjoint-sets/
         https://algorithm.sectools.tw/en/graph/minimum-spanning-trees/

When to use this:
    You keep doing two things over and over: "merge the group containing a with the group containing b"
    and "are a and b in the same group?" For example: answering connectivity questions while edges keep
    being added, checking an undirected graph for cycles, Kruskal's minimum spanning tree, or gathering
    things that count as "the same," like accounts that belong to one person or friends in one circle.

Complexity (time / space):
    DSU(n)                 O(n)          O(n)
    find / union / same    O(α(n))       O(1)        amortized (averaged over many calls); α(n) grows
                                                     so slowly that in practice it never goes above 4
    kruskal                O(E log E)    O(V + E)    most of the time goes into sorting the edges

Usage: dsu = DSU(5); dsu.union(0, 1); dsu.same(0, 1)   # True
"""
from typing import List, Tuple


# ------------------------------------------------------------
# 1. DSU: path compression (a loop-based find) plus union by size
# ------------------------------------------------------------
class DSU:
    """Each group is a tree, and the root of the tree is the group's "representative"."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))    # at first every element is its own group and its own representative
        self.size = [1] * n             # size[r]: how many elements r's group has
                                        # (only meaningful when r is a representative)
        self.count = n                  # how many groups there are right now

    def find(self, x: int) -> int:
        """Find the representative of x's group.

        Walk up to the root, then hook every node on the way straight onto the root.
        This is called path compression.
        """
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while x != root:                # second pass: re-hook each node, so next time it's one step away
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: int, b: int) -> bool:
        """Merge the groups containing a and b.

        Returns False if they were already in the same group. In Kruskal's algorithm, that means
        this edge would make a cycle.
        """
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra             # make ra the bigger group
        self.parent[rb] = ra            # hang the smaller tree under the bigger one to keep trees short
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True

    def same(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def group_size(self, x: int) -> int:
        return self.size[self.find(x)]


# ------------------------------------------------------------
# 2. A common use: does an undirected graph have a cycle?
# ------------------------------------------------------------
def has_cycle(n: int, edges: List[Tuple[int, int]]) -> bool:
    """Add edges one at a time. If an edge's two ends are already connected, it would close a cycle."""
    dsu = DSU(n)
    return any(not dsu.union(u, v) for u, v in edges)


# ------------------------------------------------------------
# 3. Kruskal's minimum spanning tree
# ------------------------------------------------------------
def kruskal(n: int, edges: List[Tuple[int, int, int]]) -> Tuple[int, List[Tuple[int, int, int]]]:
    """edges is a list of (u, v, w). Returns (total weight, the chosen edges).

    If fewer than n - 1 edges are chosen, the graph isn't connected, and you get a minimum spanning tree
    for each connected component separately (a spanning forest).
    """
    dsu = DSU(n)
    total = 0
    chosen = []
    for u, v, w in sorted(edges, key=lambda e: e[2]):   # consider every edge from lightest to heaviest
        if dsu.union(u, v):         # take it only if its ends aren't connected yet (otherwise: a cycle)
            total += w
            chosen.append((u, v, w))
            if len(chosen) == n - 1:
                break               # n - 1 edges already: the tree is finished
    return total, chosen


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import itertools
import random


def _self_test() -> None:
    dsu = DSU(5)
    assert dsu.union(0, 1) and dsu.union(3, 4) and not dsu.union(1, 0)
    assert dsu.same(0, 1) and not dsu.same(1, 3) and dsu.count == 3 and dsu.group_size(4) == 2
    assert has_cycle(3, [(0, 1), (1, 2), (2, 0)]) and not has_cycle(3, [(0, 1), (1, 2)])
    assert kruskal(4, [(0, 1, 1), (1, 2, 2), (0, 2, 2), (2, 3, 5), (1, 3, 9)])[0] == 8

    rng = random.Random(1584)
    # Random merges: compare with a slow method where every element stores its group label
    # and each merge rewrites all the labels
    for _ in range(100):
        n = rng.randint(1, 30)
        dsu, label = DSU(n), list(range(n))
        for _ in range(60):
            a, b = rng.randrange(n), rng.randrange(n)
            assert dsu.union(a, b) == (label[a] != label[b])
            old = label[b]
            label = [label[a] if g == old else g for g in label]
            c, d = rng.randrange(n), rng.randrange(n)
            assert dsu.same(c, d) == (label[c] == label[d])
            assert dsu.count == len(set(label)) and dsu.group_size(c) == label.count(label[c])

    # Kruskal: try every combination of n - 1 edges to find the true minimum spanning tree
    for _ in range(200):
        n = rng.randint(1, 6)
        pairs = list(itertools.combinations(range(n), 2))
        chosen_pairs = rng.sample(pairs, rng.randint(0, len(pairs)))
        edges = [(u, v, rng.randint(1, 9)) for u, v in chosen_pairs]
        total, chosen = kruskal(n, edges)
        trees = [sum(e[2] for e in combo) for combo in itertools.combinations(edges, n - 1)
                 if not has_cycle(n, [(u, v) for u, v, _ in combo])]
        if trees:                   # the graph is connected: the spanning tree weights must match
            assert len(chosen) == n - 1 and total == min(trees)
        else:                       # the graph isn't connected: edges chosen = n - number of components
            dsu = DSU(n)
            for u, v, _ in edges:
                dsu.union(u, v)
            assert len(chosen) == n - dsu.count
            assert not has_cycle(n, [(u, v) for u, v, _ in chosen])


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
