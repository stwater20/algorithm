"""
Shortest path templates: Dijkstra, 0-1 BFS, Bellman–Ford, Floyd–Warshall
Lesson: https://algorithm.sectools.tw/en/graph/dijkstra/

Which one to use (time / space; V is the number of vertices, E the number of edges):
    BFS               O(V + E)            O(V)      every edge has the same length (see graph_traversal.py)
    zero_one_bfs      O(V + E)            O(V)      edge weights are only 0 and 1
    dijkstra          O((V + E) log V)    O(V + E)  no negative edge weights: the one you'll use most
    bellman_ford      O(V * E)            O(V)      negative edges, or you need to detect a negative cycle
    floyd_warshall    O(V^3)              O(V^2)    distances between every pair, with V up to about 400

Graph formats:
    dijkstra and zero_one_bfs use an adjacency list graph[u] = [(v, w), ...],
    meaning there's an edge of length w from u to v.
    bellman_ford and floyd_warshall take a plain edge list edges = [(u, v, w), ...].

Usage: dist, parent = dijkstra(graph, 0); path = restore_path(parent, 3)
"""
import heapq
from collections import deque
from typing import List, Tuple

INF = float("inf")


# ------------------------------------------------------------
# 1. Dijkstra: a priority queue with lazy deletion
# ------------------------------------------------------------
def dijkstra(graph: List[List[Tuple[int, int]]], src: int) -> Tuple[List[float], List[int]]:
    """Edge weights must not be negative. Returns (dist, parent); unreachable vertices have dist INF."""
    dist = [INF] * len(graph)
    parent = [-1] * len(graph)
    dist[src] = 0
    heap = [(0, src)]               # (best distance known so far, vertex); always pop the smallest distance
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                # lazy deletion: this is an older, longer record for u, so just skip it
        for v, w in graph[u]:
            if d + w < dist[v]:     # relax: if going through u reaches v sooner, update v
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))  # don't edit the old heap record; just push a new one
    return dist, parent


def restore_path(parent: List[int], target: int) -> List[int]:
    """Follow parent back from target, then reverse. Make sure dist[target] isn't INF before calling."""
    path = []
    while target != -1:
        path.append(target)
        target = parent[target]
    return path[::-1]


# ------------------------------------------------------------
# 2. 0-1 BFS: when edge weights are only 0 and 1, a double-ended queue replaces the priority queue
# ------------------------------------------------------------
def zero_one_bfs(graph: List[List[Tuple[int, int]]], src: int) -> List[float]:
    """Weight-0 edges go to the front of the queue and weight-1 edges to the back.

    That way, the distances in the queue stay sorted from small to large.
    """
    dist = [INF] * len(graph)
    dist[src] = 0
    dq = deque([src])
    while dq:
        u = dq.popleft()
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                if w == 0:
                    dq.appendleft(v)    # same distance as u, so it belongs at the very front
                else:
                    dq.append(v)
    return dist


# ------------------------------------------------------------
# 3. Bellman–Ford: negative edges are fine, and it detects negative cycles too
# ------------------------------------------------------------
def bellman_ford(n: int, edges: List[Tuple[int, int, int]], src: int) -> Tuple[List[float], bool]:
    """Returns (dist, whether a negative cycle is reachable from src).

    If there is such a cycle, the values in dist don't mean anything.
    """
    dist = [INF] * n
    dist[src] = 0
    for _ in range(n - 1):          # a shortest path has at most n - 1 edges, so n - 1 rounds are enough
        changed = False
        for u, v, w in edges:
            # don't relax while dist[u] is still INF
            # (this check matters even more if you use a big integer as INF)
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break                   # nothing changed this round, so nothing ever will: stop early
    # If anything still gets shorter after n - 1 rounds, there's a reachable negative cycle:
    # you could loop around it forever, getting shorter every time
    has_negative_cycle = any(dist[u] != INF and dist[u] + w < dist[v] for u, v, w in edges)
    return dist, has_negative_cycle


# ------------------------------------------------------------
# 4. Floyd–Warshall: shortest distances between every pair of vertices
# ------------------------------------------------------------
def floyd_warshall(n: int, edges: List[Tuple[int, int, int]]) -> List[List[float]]:
    """dist[i][j] is the shortest distance from i to j; dist[i][i] < 0 means i lies on a negative cycle."""
    dist = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        dist[u][v] = min(dist[u][v], w)         # if u to v has several edges, keep only the shortest
    for k in range(n):              # k must be outermost: after round k, paths may pass through 0..k
        dk = dist[k]
        for i in range(n):
            dik = dist[i][k]
            if dik == INF:
                continue            # i can't reach k, so going through k won't help
            di = dist[i]
            for j in range(n):
                if dik + dk[j] < di[j]:
                    di[j] = dik + dk[j]
    return dist


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import random


def _random_edges(rng: random.Random, n: int, low: int, high: int) -> List[Tuple[int, int, int]]:
    """Random directed edges (no duplicates, no self-loops) with weights from low to high, inclusive."""
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    chosen = rng.sample(pairs, rng.randint(0, len(pairs)))
    return [(u, v, rng.randint(low, high)) for u, v in chosen]


def _self_test() -> None:
    graph = [[(1, 4), (2, 1)], [(3, 1)], [(1, 2), (3, 5)], []]
    dist, parent = dijkstra(graph, 0)
    assert dist == [0, 3, 1, 4] and restore_path(parent, 3) == [0, 2, 1, 3]
    assert bellman_ford(3, [(0, 1, 1), (1, 2, -3), (2, 1, 1)], 0)[1]           # 1 → 2 → 1 is a negative cycle
    assert not bellman_ford(3, [(1, 2, -3), (2, 1, 1)], 0)[1]                  # negative cycle, but unreachable

    rng = random.Random(1514)
    for _ in range(300):
        n = rng.randint(1, 7)
        src = rng.randrange(n)
        # No negative edge weights: all four methods must agree
        edges = _random_edges(rng, n, 0, 9)
        graph = [[] for _ in range(n)]
        for u, v, w in edges:
            graph[u].append((v, w))
        dist, parent = dijkstra(graph, src)
        assert dist == bellman_ford(n, edges, src)[0] == floyd_warshall(n, edges)[src]
        weight = {(u, v): w for u, v, w in edges}
        for t in range(n):
            if dist[t] != INF:      # weights along the recovered path must sum to the shortest distance
                path = restore_path(parent, t)
                assert path[0] == src and sum(weight[e] for e in zip(path, path[1:])) == dist[t]
        # Edge weights of only 0 and 1
        graph01 = [[(v, w % 2) for v, w in adj] for adj in graph]
        assert zero_one_bfs(graph01, src) == dijkstra(graph01, src)[0]
        # Negative edges: the negative cycle Bellman–Ford reports must match what Floyd–Warshall sees
        edges = _random_edges(rng, n, -3, 9)
        fw = floyd_warshall(n, edges)
        dist, has_cycle = bellman_ford(n, edges, src)
        assert has_cycle == any(fw[src][i] != INF and fw[i][i] < 0 for i in range(n))
        if not has_cycle:
            assert dist == fw[src]


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
