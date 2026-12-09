"""
最短路徑模板：Dijkstra、0-1 BFS、Bellman–Ford、Floyd–Warshall
相關教學：https://algorithm.sectools.tw/graph/dijkstra/

該用哪一個（時間 / 空間，V 是點數、E 是邊數）：
    BFS               O(V + E)            O(V)      每條邊都一樣長（見 graph_traversal.py）
    zero_one_bfs      O(V + E)            O(V)      邊權只有 0 和 1
    dijkstra          O((V + E) log V)    O(V + E)  邊權都不是負的：最常用
    bellman_ford      O(V * E)            O(V)      有負的邊，或要偵測負環
    floyd_warshall    O(V^3)              O(V^2)    要「任兩點」的距離，V 大約 400 以內

圖的格式：
    dijkstra、zero_one_bfs 用鄰接串列 graph[u] = [(v, w), ...]，代表 u 到 v 有一條長 w 的邊；
    bellman_ford、floyd_warshall 直接吃邊的串列 edges = [(u, v, w), ...]。

用法：dist, parent = dijkstra(graph, 0); path = restore_path(parent, 3)
"""
import heapq
from collections import deque
from typing import List, Tuple

INF = float("inf")


# ------------------------------------------------------------
# 1. Dijkstra：優先佇列＋延遲刪除
# ------------------------------------------------------------
def dijkstra(graph: List[List[Tuple[int, int]]], src: int) -> Tuple[List[float], List[int]]:
    """邊權不能是負的。回傳 (dist, parent)，走不到的點 dist 是 INF。"""
    dist = [INF] * len(graph)
    parent = [-1] * len(graph)
    dist[src] = 0
    heap = [(0, src)]               # (目前知道的距離, 點)，每次取出距離最小的
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                # 延遲刪除：這是 u 比較舊、比較長的紀錄，直接跳過
        for v, w in graph[u]:
            if d + w < dist[v]:     # 鬆弛：經過 u 再到 v 比較近，就更新
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))  # 不去改堆積裡的舊紀錄，直接放一筆新的
    return dist, parent


def restore_path(parent: List[int], target: int) -> List[int]:
    """從終點沿著 parent 往回走再反轉。呼叫前先確認 dist[target] 不是 INF。"""
    path = []
    while target != -1:
        path.append(target)
        target = parent[target]
    return path[::-1]


# ------------------------------------------------------------
# 2. 0-1 BFS：邊權只有 0 和 1 時，用雙端佇列代替優先佇列
# ------------------------------------------------------------
def zero_one_bfs(graph: List[List[Tuple[int, int]]], src: int) -> List[float]:
    """權重 0 的邊接到佇列前面、權重 1 的接到後面，佇列裡的距離就一直由小排到大。"""
    dist = [INF] * len(graph)
    dist[src] = 0
    dq = deque([src])
    while dq:
        u = dq.popleft()
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                if w == 0:
                    dq.appendleft(v)    # 距離和 u 一樣，應該排在最前面
                else:
                    dq.append(v)
    return dist


# ------------------------------------------------------------
# 3. Bellman–Ford：可以有負的邊，順便偵測負環
# ------------------------------------------------------------
def bellman_ford(n: int, edges: List[Tuple[int, int, int]], src: int) -> Tuple[List[float], bool]:
    """回傳 (dist, 是否有從 src 走得到的負環)。有負環時，dist 的值就沒有意義了。"""
    dist = [INF] * n
    dist[src] = 0
    for _ in range(n - 1):          # 最短路徑最多 n - 1 條邊，所以鬆弛 n - 1 輪就夠了
        changed = False
        for u, v, w in edges:
            # dist[u] 還是 INF 時不要鬆弛（改用很大的整數當 INF 時，這個檢查特別重要）
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break                   # 這一輪什麼都沒變，之後也不會再變，可以提早結束
    # 鬆弛了 n - 1 輪還能再變短，代表有一個走得到的負環，可以一直繞、越繞越短
    has_negative_cycle = any(dist[u] != INF and dist[u] + w < dist[v] for u, v, w in edges)
    return dist, has_negative_cycle


# ------------------------------------------------------------
# 4. Floyd–Warshall：任兩點之間的最短距離
# ------------------------------------------------------------
def floyd_warshall(n: int, edges: List[Tuple[int, int, int]]) -> List[List[float]]:
    """dist[i][j] 是 i 到 j 的最短距離；dist[i][i] < 0 代表 i 在某個負環上。"""
    dist = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        dist[u][v] = min(dist[u][v], w)         # 兩點之間可能有好幾條邊，只留最短的
    for k in range(n):              # k 一定要在最外層：第 k 輪後，允許經過 0..k 這些點當中繼
        dk = dist[k]
        for i in range(n):
            dik = dist[i][k]
            if dik == INF:
                continue            # i 走不到 k，經過 k 也不會比較好
            di = dist[i]
            for j in range(n):
                if dik + dk[j] < di[j]:
                    di[j] = dik + dk[j]
    return dist


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import random


def _random_edges(rng: random.Random, n: int, low: int, high: int) -> List[Tuple[int, int, int]]:
    """隨機挑一些有向邊（不重複、沒有自己連到自己），權重在 [low, high] 之間。"""
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    chosen = rng.sample(pairs, rng.randint(0, len(pairs)))
    return [(u, v, rng.randint(low, high)) for u, v in chosen]


def _self_test() -> None:
    graph = [[(1, 4), (2, 1)], [(3, 1)], [(1, 2), (3, 5)], []]
    dist, parent = dijkstra(graph, 0)
    assert dist == [0, 3, 1, 4] and restore_path(parent, 3) == [0, 2, 1, 3]
    assert bellman_ford(3, [(0, 1, 1), (1, 2, -3), (2, 1, 1)], 0)[1]           # 1 → 2 → 1 是負環
    assert not bellman_ford(3, [(1, 2, -3), (2, 1, 1)], 0)[1]                  # 有負環但走不到

    rng = random.Random(1514)
    for _ in range(300):
        n = rng.randint(1, 7)
        src = rng.randrange(n)
        # 邊權都不是負的：四種方法的答案要一致
        edges = _random_edges(rng, n, 0, 9)
        graph = [[] for _ in range(n)]
        for u, v, w in edges:
            graph[u].append((v, w))
        dist, parent = dijkstra(graph, src)
        assert dist == bellman_ford(n, edges, src)[0] == floyd_warshall(n, edges)[src]
        weight = {(u, v): w for u, v, w in edges}
        for t in range(n):
            if dist[t] != INF:      # 還原出來的路徑，邊權加起來要剛好等於最短距離
                path = restore_path(parent, t)
                assert path[0] == src and sum(weight[e] for e in zip(path, path[1:])) == dist[t]
        # 邊權只有 0 和 1
        graph01 = [[(v, w % 2) for v, w in adj] for adj in graph]
        assert zero_one_bfs(graph01, src) == dijkstra(graph01, src)[0]
        # 有負的邊：Bellman–Ford 回報的負環，要和 Floyd–Warshall 看到的一致
        edges = _random_edges(rng, n, -3, 9)
        fw = floyd_warshall(n, edges)
        dist, has_cycle = bellman_ford(n, edges, src)
        assert has_cycle == any(fw[src][i] != INF and fw[i][i] < 0 for i in range(n))
        if not has_cycle:
            assert dist == fw[src]


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
