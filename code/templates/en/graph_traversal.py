"""
Graph traversal: graph building, BFS with paths, grid BFS, DFS, components, topological sort, bipartite check
Lesson: https://algorithm.sectools.tw/en/graph/bfs/

When to use this:
    Whenever a problem has points (vertices) and links (edges) and asks whether you can get somewhere,
    the fewest steps, how many groups there are, whether there's a cycle, or what order to do things in,
    you can usually grab a section from here and adapt it. Edges have no weights here; for weighted
    edges, see shortest_paths.py. Graphs are always stored as adjacency lists: graph[u] holds every
    vertex connected to u. Every traversal uses loops, so deep recursion is never a problem.

Complexity (time / space; V is the number of vertices, E the number of edges):
    build_graph                                      O(V + E)    O(V + E)
    bfs / grid_bfs / dfs_order                       O(V + E)    O(V + E)
    connected_components / topo_sort / is_bipartite  O(V + E)    O(V)

Usage: graph = build_graph(n, edges); dist, parent = bfs(graph, 0)
"""
from collections import deque
from typing import List, Optional, Tuple


# ------------------------------------------------------------
# 1. Building the graph: directed or undirected, vertices numbered from 0 or from 1
# ------------------------------------------------------------
def build_graph(n: int, edges: List[Tuple[int, int]], directed: bool = False,
                one_indexed: bool = False) -> List[List[int]]:
    """one_indexed=True adds a spare slot so vertices 1..n can be used as indexes (slot 0 goes unused)."""
    # Don't write [[]] * n: every slot would point to the *same* list
    graph = [[] for _ in range(n + 1 if one_indexed else n)]
    for u, v in edges:
        graph[u].append(v)
        if not directed:
            graph[v].append(u)      # undirected graph: add both directions
    return graph


# ------------------------------------------------------------
# 2. BFS: fewest steps, plus recovering the path itself
# ------------------------------------------------------------
def bfs(graph: List[List[int]], src: int) -> Tuple[List[int], List[int]]:
    """Returns (dist, parent).

    dist[v] == -1 means v can't be reached; parent[v] is the vertex just before v on a shortest path.
    """
    dist = [-1] * len(graph)
    parent = [-1] * len(graph)
    dist[src] = 0
    queue = deque([src])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if dist[v] == -1:       # the first time you reach v is already the fewest steps
                dist[v] = dist[u] + 1
                parent[v] = u
                queue.append(v)
    return dist, parent


def get_path(parent: List[int], target: int) -> List[int]:
    """Follow parent back from target, then reverse. Make sure dist[target] != -1 before calling."""
    path = []
    while target != -1:
        path.append(target)
        target = parent[target]
    return path[::-1]


DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))   # down, up, right, left; add four more for diagonal moves


def grid_bfs(grid: List[str], start: Tuple[int, int], wall: str = "#") -> List[List[int]]:
    """On a grid, each step moves one cell up, down, left or right.

    Returns the fewest steps to every cell (-1 means unreachable).
    """
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    dist[start[0]][start[1]] = 0
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            # first make sure you're inside the grid, then check for walls and visited cells
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != wall and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return dist


# ------------------------------------------------------------
# 3. DFS and connected components (an explicit stack instead of recursion)
# ------------------------------------------------------------
def dfs_order(graph: List[List[int]], src: int) -> List[int]:
    """Returns the order DFS visits vertices in, the same order a recursive version would enter them."""
    visited = [False] * len(graph)
    order = []
    stack = [src]
    while stack:
        u = stack.pop()
        if visited[u]:
            continue                # a vertex may be pushed several times; only the first pop counts
        visited[u] = True
        order.append(u)
        for v in reversed(graph[u]):    # push in reverse so the neighbors listed first get visited first
            if not visited[v]:
                stack.append(v)
    return order


def connected_components(graph: List[List[int]]) -> Tuple[int, List[int]]:
    """Undirected graphs: returns (number of components, comp).

    comp[v] is the id of the component v belongs to. For a 1-indexed graph, subtract 1 from the
    count, because the unused vertex 0 counts as a component of its own.
    """
    comp = [-1] * len(graph)
    count = 0
    for s in range(len(graph)):
        if comp[s] != -1:
            continue
        comp[s] = count             # a vertex with no group yet: give everything it can reach the same group
        stack = [s]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if comp[v] == -1:
                    comp[v] = count
                    stack.append(v)
        count += 1
    return count, comp


# ------------------------------------------------------------
# 4. Topological sort (Kahn's method) and bipartite check
# ------------------------------------------------------------
def topo_sort(graph: List[List[int]]) -> Optional[List[int]]:
    """One topological order of a directed graph (every edge points forward), or None if there's a cycle.

    For the lexicographically smallest order (always take the smallest ready vertex next),
    swap the deque for a heapq.
    """
    indeg = [0] * len(graph)
    for u in range(len(graph)):
        for v in graph[u]:
            indeg[v] += 1
    queue = deque(u for u in range(len(graph)) if indeg[u] == 0)   # vertices with no prerequisites go first
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:       # all of v's prerequisites are done
                queue.append(v)
    # A vertex on a cycle never sees its in-degree (number of incoming edges) drop to 0,
    # so some vertices never make it into the order
    return order if len(order) == len(graph) else None


def is_bipartite(graph: List[List[int]]) -> Tuple[bool, List[int]]:
    """Can you paint every vertex color 0 or 1 so the two ends of every edge differ?

    Returns (whether you can, the colors).
    """
    color = [-1] * len(graph)
    for s in range(len(graph)):
        if color[s] != -1:
            continue
        color[s] = 0
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if color[v] == -1:
                    color[v] = 1 - color[u]
                    queue.append(v)
                elif color[v] == color[u]:
                    return False, color     # both ends share a color: the graph has a cycle of odd length
    return True, color


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import random


def _self_test() -> None:
    g = build_graph(3, [(1, 2), (2, 3)], one_indexed=True)
    assert g == [[], [2], [1, 3], [2]] and get_path(bfs(g, 1)[1], 3) == [1, 2, 3]
    # Vertex 2 is pushed early, but the recursive version reaches 2 only after visiting 1 and 3;
    # the loop version must do the same
    g = build_graph(5, [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)])
    assert dfs_order(g, 0) == [0, 1, 3, 2, 4]
    maze = ["..#", ".##", "..."]
    assert grid_bfs(maze, (0, 0)) == [[0, 1, -1], [1, -1, -1], [2, 3, 4]]
    assert topo_sort(build_graph(3, [(0, 1), (1, 2), (2, 0)], directed=True)) is None

    rng = random.Random(200)
    for _ in range(300):
        n = rng.randint(1, 8)
        pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
        edges = rng.sample(pairs, rng.randint(0, min(len(pairs), 12)))
        directed = rng.random() < 0.5
        g = build_graph(n, edges, directed)
        # Brute force: Floyd–Warshall finds the fewest steps between every pair; INF means unreachable
        INF = n + 1
        d = [[0 if i == j else (1 if j in g[i] else INF) for j in range(n)] for i in range(n)]
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j])
        src = rng.randrange(n)
        dist, parent = bfs(g, src)
        assert dist == [x if x < INF else -1 for x in d[src]]
        for path in [get_path(parent, t) for t in range(n) if dist[t] >= 0]:
            assert path[0] == src and len(path) == dist[path[-1]] + 1
            assert all(b in g[a] for a, b in zip(path, path[1:]))     # every step really is an edge
        assert sorted(dfs_order(g, src)) == [t for t in range(n) if dist[t] >= 0]
        if directed:
            has_cycle = any(d[i][k] < INF and i in g[k] for i in range(n) for k in range(n))
            order = topo_sort(g)
            assert (order is None) == has_cycle
            if order is not None:
                pos = {u: i for i, u in enumerate(order)}
                assert all(pos[u] < pos[v] for u, v in edges)
        else:
            count, comp = connected_components(g)
            assert count == len(set(comp))
            assert all((comp[i] == comp[j]) == (d[i][j] < INF) for i in range(n) for j in range(n))
            ok, color = is_bipartite(g)
            colorable = [all((m >> u & 1) != (m >> v & 1) for u, v in edges) for m in range(1 << n)]
            assert ok == any(colorable)
            assert not ok or all(color[u] != color[v] for u, v in edges)


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
