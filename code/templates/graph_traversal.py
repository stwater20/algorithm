"""
圖的走訪模板：建圖、BFS（含路徑還原）、網格 BFS、DFS、連通元件、拓撲排序、二分圖判定
相關教學：https://algorithm.sectools.tw/graph/bfs/

什麼時候用：
    題目出現「點」和「連線」，問能不能走到、最少走幾步、分成幾群、有沒有環、
    事情要照什麼順序做……幾乎都能從這裡挑一段來改。邊沒有權重；有權重請看 shortest_paths.py。
    圖一律存成鄰接串列：graph[u] 是所有和 u 相連的點。走訪都用迴圈寫，不怕遞迴太深。

複雜度（時間 / 空間，V 是點數、E 是邊數）：
    build_graph                                      O(V + E)    O(V + E)
    bfs / grid_bfs / dfs_order                       O(V + E)    O(V + E)
    connected_components / topo_sort / is_bipartite  O(V + E)    O(V)

用法：graph = build_graph(n, edges); dist, parent = bfs(graph, 0)
"""
from collections import deque
from typing import List, Optional, Tuple


# ------------------------------------------------------------
# 1. 建圖：有向 / 無向、點從 0 或 1 開始編號
# ------------------------------------------------------------
def build_graph(n: int, edges: List[Tuple[int, int]], directed: bool = False,
                one_indexed: bool = False) -> List[List[int]]:
    """one_indexed=True 時多開一格，點的編號 1..n 就能直接當索引（第 0 格不會用到）。"""
    # 不要寫 [[]] * n：那樣每一格都會指向「同一個」串列
    graph = [[] for _ in range(n + 1 if one_indexed else n)]
    for u, v in edges:
        graph[u].append(v)
        if not directed:
            graph[v].append(u)      # 無向圖：兩個方向都要加
    return graph


# ------------------------------------------------------------
# 2. BFS：最少步數，以及把路徑還原出來
# ------------------------------------------------------------
def bfs(graph: List[List[int]], src: int) -> Tuple[List[int], List[int]]:
    """回傳 (dist, parent)。dist[v] == -1 代表走不到；parent[v] 是最短路徑上 v 的前一個點。"""
    dist = [-1] * len(graph)
    parent = [-1] * len(graph)
    dist[src] = 0
    queue = deque([src])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if dist[v] == -1:       # 第一次碰到 v 的時候，就是最少的步數
                dist[v] = dist[u] + 1
                parent[v] = u
                queue.append(v)
    return dist, parent


def get_path(parent: List[int], target: int) -> List[int]:
    """沿著 parent 從終點往回走再反轉。呼叫前先確認 dist[target] != -1。"""
    path = []
    while target != -1:
        path.append(target)
        target = parent[target]
    return path[::-1]


DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))   # 下、上、右、左；可以走斜的話再加四個


def grid_bfs(grid: List[str], start: Tuple[int, int], wall: str = "#") -> List[List[int]]:
    """網格上每次走上下左右一格，回傳每一格的最少步數（-1 代表走不到）。"""
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    dist[start[0]][start[1]] = 0
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            # 先確定沒有出界，再看是不是牆、是不是已經走過
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != wall and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return dist


# ------------------------------------------------------------
# 3. DFS 與連通元件（用自己的堆疊代替遞迴）
# ------------------------------------------------------------
def dfs_order(graph: List[List[int]], src: int) -> List[int]:
    """回傳 DFS 的拜訪順序，和遞迴版本「進入每個點」的順序相同。"""
    visited = [False] * len(graph)
    order = []
    stack = [src]
    while stack:
        u = stack.pop()
        if visited[u]:
            continue                # 同一個點可能被放進堆疊好幾次，第一次拿出來才算數
        visited[u] = True
        order.append(u)
        for v in reversed(graph[u]):    # 反著放，才會先走串列裡排在前面的鄰居
            if not visited[v]:
                stack.append(v)
    return order


def connected_components(graph: List[List[int]]) -> Tuple[int, List[int]]:
    """無向圖：回傳 (元件數量, comp)，comp[v] 是 v 所在元件的編號。

    如果點從 1 開始編號，沒用到的點 0 會自己算成一個元件，元件數量要減 1。
    """
    comp = [-1] * len(graph)
    count = 0
    for s in range(len(graph)):
        if comp[s] != -1:
            continue
        comp[s] = count             # 從還沒分組的點出發，把走得到的點都標成同一組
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
# 4. 拓撲排序（Kahn）與二分圖判定
# ------------------------------------------------------------
def topo_sort(graph: List[List[int]]) -> Optional[List[int]]:
    """有向圖的一種拓撲順序；圖裡有環時回傳 None。想要字典順序最小，把 deque 換成 heapq。"""
    indeg = [0] * len(graph)
    for u in range(len(graph)):
        for v in graph[u]:
            indeg[v] += 1
    queue = deque(u for u in range(len(graph)) if indeg[u] == 0)   # 沒有前置條件的點先做
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:       # v 的前置條件都完成了
                queue.append(v)
    # 環上的點，入度永遠不會降到 0，所以會有點排不進去
    return order if len(order) == len(graph) else None


def is_bipartite(graph: List[List[int]]) -> Tuple[bool, List[int]]:
    """能不能把點塗成 0、1 兩色，讓每條邊兩端的顏色都不同。回傳 (可不可以, 顏色)。"""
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
                    return False, color     # 兩端同色：圖裡有長度是奇數的環
    return True, color


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import random


def _self_test() -> None:
    g = build_graph(3, [(1, 2), (2, 3)], one_indexed=True)
    assert g == [[], [2], [1, 3], [2]] and get_path(bfs(g, 1)[1], 3) == [1, 2, 3]
    # 點 2 很早就被放進堆疊，但遞迴版會先經過 1、3 才走到 2，迴圈版也要一樣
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
        # 暴力解：Floyd–Warshall 算出任兩點之間的最少步數，INF 代表走不到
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
            assert all(b in g[a] for a, b in zip(path, path[1:]))     # 每一步都真的有邊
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
    print("全部測試通過 ✓")
