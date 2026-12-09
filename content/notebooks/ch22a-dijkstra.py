# %% [markdown]
# # Dijkstra 最短路徑演算法
#
# 搭配網站文章：[Dijkstra 最短路徑演算法](https://algorithm.sectools.tw/graph/dijkstra/)
#
# 1. 用文字看 Dijkstra：優先佇列裡發生了什麼事
# 2. 自己寫 `dijkstra`：用 `heapq` 加上「延遲刪除」
# 3. 自己寫 `shortest_path`：用 `prev` 把路徑還原出來
# 4. 自己寫 `grid_min_cost`：每一格都有代價的地圖
# 5. 挑戰：最省力的登山路線（LeetCode 1631 題型）
# 6. 小實驗：優先佇列版本和「每次掃一遍」版本差多少

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看 Dijkstra 怎麼動
#
# 這本筆記本用「鄰接串列」表示圖：`adj[u]` 是一個 list，裡面的 `(v, w)` 代表一條從 `u` 到 `v`、長度為 `w` 的邊。
# 下面是網站圖解裡那張六個地點的地圖（A=0、B=1、…、F=5），路是雙向的，所以每條路要放進兩邊的串列。
#
# Python 的 `heapq` 是一個「最小堆積」：`heappop` 每次都會拿出最小的那一筆。我們放進去的是 `(距離, 點)`，
# 所以每次拿出來的，就是目前距離最小的點。
#
# `heapq` 沒辦法「把某一筆資料的距離改小」，所以常見的寫法是：距離變小時，直接再放一筆新的進去；
# 之後取出舊的那一筆時，發現它的距離比記錄的還大，就知道它過期了，跳過就好。這叫做**延遲刪除（lazy deletion）**。

# %%
import heapq

INF = float("inf")


def undirected(n, roads):
    adj = [[] for _ in range(n)]
    for u, v, w in roads:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


town = undirected(6, [(0, 1, 4), (0, 3, 1), (3, 1, 2), (3, 4, 7), (1, 4, 3), (1, 2, 6), (4, 2, 1), (2, 5, 2), (4, 5, 5)])
NAMES = "ABCDEF"


def dijkstra_trace(adj, s):
    dist = [INF] * len(adj)
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            print(f"取出 ({d}, {NAMES[u]})：{NAMES[u]} 早就用 {dist[u]} 處理過了，這是過期的紀錄，跳過")
            continue
        print(f"取出 ({d}, {NAMES[u]})：{NAMES[u]} 的最短距離確定是 {d}")
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
                print(f"    經過 {NAMES[u]} 到 {NAMES[v]}：{d} + {w} = {d + w}，更新並放進堆積")
    print("答案：", "  ".join(f"{NAMES[k]}={dist[k]}" for k in range(len(adj))))


dijkstra_trace(town, 0)

# %% [markdown]
# ## 2. 自己寫 `dijkstra`
#
# 請完成 `dijkstra(n, adj, s)`：回傳一個長度為 `n` 的 list，第 `v` 格是從 `s` 到 `v` 的最短距離，走不到的寫 `INF`。
# 所有邊長都 ≥ 0。照上面的做法：堆積裡放 `(距離, 點)`，取出時先檢查是不是過期的紀錄。

# %% site
def dijkstra(n, adj, s):
    """adj[u] 是 (v, w) 的清單，w >= 0。回傳從 s 出發到每個點的最短距離（走不到的是 INF）。"""
    ### BEGIN SOLUTION
    dist = [INF] * n
    dist[s] = 0
    heap = [(0, s)]                          # (目前的距離, 點)
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                         # 過期的紀錄：u 已經用更短的距離處理過了
        for v, w in adj[u]:
            if d + w < dist[v]:              # 鬆弛：經過 u 走到 v 比較近
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))   # 不刪舊的，直接放一筆新的
    return dist
    ### END SOLUTION

# %% [markdown]
# 測試用的對照組是最老實的 Bellman–Ford：把每一條邊鬆弛 n − 1 輪。它比較慢，但不需要優先佇列，很難寫錯。

# %%
def slow_shortest(n, adj, s):
    dist = [INF] * n
    dist[s] = 0
    for _ in range(n - 1):
        for u in range(n):
            for v, w in adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
    return dist


def make_graph(rng):
    n = rng.randint(1, 8)
    adj = [[] for _ in range(n)]
    for _ in range(rng.randint(0, 16)):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            adj[u].append((v, rng.randint(0, 9)))   # 長度可以是 0，也可能有好幾條平行的邊
    return (n, adj, rng.randrange(n))


check(dijkstra, [
    ((1, [[]], 0), [0]),
    ((6, town, 0), [0, 3, 7, 1, 6, 9]),                          # 網站圖解的地圖，從 A 出發
    ((6, town, 5), [9, 6, 2, 8, 3, 0]),                          # 從 F 出發
    ((3, [[(1, 5)], [], []], 0), [0, 5, INF]),                   # 有走不到的點
    ((3, [[(1, 0)], [(2, 0)], []], 0), [0, 0, 0]),               # 長度 0 的邊
    ((2, [[(1, 7), (1, 2)], []], 0), [0, 2]),                    # 平行的兩條邊，取短的
])
check(dijkstra, random_cases(make_graph, slow_shortest))

# %% [markdown]
# ## 3. 還原路徑
#
# 只知道距離還不夠，我們也想知道路怎麼走。做法是多記一個 `prev[v]`：每次鬆弛成功、更新 `dist[v]` 的時候，
# 記下「最短路徑上，`v` 的前一個點是 `u`」。最後從終點沿著 `prev` 一路往回走到起點，再把順序倒過來。
#
# 另外，終點一被取出來，它的距離就確定了，可以提早結束。
#
# 請完成 `shortest_path(n, adj, s, t)`：回傳 `(距離, 路徑)`，路徑是從 `s` 到 `t` 經過的點；走不到時回傳 `(INF, [])`。

# %% site
def shortest_path(n, adj, s, t):
    """回傳 (最短距離, 從 s 到 t 的路徑)；走不到時回傳 (INF, [])。"""
    ### BEGIN SOLUTION
    dist = [INF] * n
    prev = [-1] * n                          # prev[v]：最短路徑上 v 的前一個點
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        if u == t:
            break                            # 終點取出來時，距離已經確定，可以提早結束
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    if dist[t] == INF:
        return INF, []
    path = [t]
    while path[-1] != s:                     # 沿著 prev 從終點走回起點
        path.append(prev[path[-1]])
    return dist[t], path[::-1]
    ### END SOLUTION

# %% [markdown]
# 最短路徑可能不只一條，所以測試不要求路徑和我們的一模一樣，而是檢查：
# 路徑真的從 `s` 走到 `t`、每一步都有邊、加起來的長度等於回傳的距離，而且這個距離是最短的。

# %%
def path_check(n, adj, s, t):
    dist, path = shortest_path(n, adj, s, t)
    if dist == INF:
        return "走不到" if path == [] else f"走不到時路徑應該是空的，卻得到 {path}"
    if not path or path[0] != s or path[-1] != t:
        return f"路徑要從 {s} 開始、到 {t} 結束，卻得到 {path}"
    total = 0
    for a, b in zip(path, path[1:]):
        lengths = [w for v, w in adj[a] if v == b]
        if not lengths:
            return f"{a} 到 {b} 之間沒有邊，路徑 {path} 走不通"
        total += min(lengths)
    if total != dist:
        return f"路徑 {path} 的長度是 {total}，和回傳的距離 {dist} 不一樣"
    return dist


def expected_path(n, adj, s, t):
    d = slow_shortest(n, adj, s)[t]
    return "走不到" if d == INF else d


def make_path_case(rng):
    n, adj, s = make_graph(rng)
    return (n, adj, s, rng.randrange(n))


check(path_check, [
    ((6, town, 0, 5), 9),                    # A → D → B → E → C → F
    ((6, town, 2, 2), 0),                    # 起點就是終點
    ((3, [[(1, 5)], [], []], 0, 2), "走不到"),
], name="shortest_path")
check(path_check, random_cases(make_path_case, expected_path), name="shortest_path")
try:
    print("從 A 到 F 的路線：", " → ".join(NAMES[k] for k in shortest_path(6, town, 0, 5)[1]))
except NotImplementedError:
    print("✏️ 先完成上面的 shortest_path，再回來執行這一格。")

# %% [markdown]
# ## 4. 每一格都有代價的地圖
#
# `grid` 是一張地圖，每一格的數字是「踏進這一格要付的代價」（都 ≥ 0），例如泥巴地比柏油路難走。
# 從左上角出發（起點那一格也要付），每次可以往上下左右走一格，走到右下角最少要付多少？
#
# 因為可以往四個方向走，不能只用「往右或往下」的動態規劃；把每一格當成一個點，
# 走進鄰居的代價當成邊長，就是一個 Dijkstra 問題。堆積裡放 `(目前的代價, 列, 行)` 就好，不必真的把圖建出來。

# %%
def grid_min_cost(grid):
    """回傳從左上角走到右下角的最小總代價（起點與終點那一格都要算）。"""
    ### BEGIN SOLUTION
    rows, cols = len(grid), len(grid[0])
    cost = [[INF] * cols for _ in range(rows)]
    cost[0][0] = grid[0][0]
    heap = [(grid[0][0], 0, 0)]
    while heap:
        c, r, k = heapq.heappop(heap)
        if c > cost[r][k]:
            continue                                     # 過期的紀錄
        if (r, k) == (rows - 1, cols - 1):
            return c                                     # 終點取出來時就確定了
        for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nk = r + dr, k + dk
            if 0 <= nr < rows and 0 <= nk < cols and c + grid[nr][nk] < cost[nr][nk]:
                cost[nr][nk] = c + grid[nr][nk]
                heapq.heappush(heap, (cost[nr][nk], nr, nk))
    return cost[rows - 1][cols - 1]
    ### END SOLUTION

# %%
def slow_grid(grid):
    """對照組：一直鬆弛每一格，直到整張表都不再變化為止。"""
    rows, cols = len(grid), len(grid[0])
    cost = [[INF] * cols for _ in range(rows)]
    cost[0][0] = grid[0][0]
    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for k in range(cols):
                for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nk = r + dr, k + dk
                    if 0 <= nr < rows and 0 <= nk < cols and cost[r][k] + grid[nr][nk] < cost[nr][nk]:
                        cost[nr][nk] = cost[r][k] + grid[nr][nk]
                        changed = True
    return cost[rows - 1][cols - 1]


check(grid_min_cost, [
    (([[7]],), 7),
    (([[1, 2, 3]],), 6),
    (([[1, 9], [1, 1]],), 3),
    (([[1, 1, 1], [9, 9, 1], [1, 1, 1], [1, 9, 9], [1, 1, 1]],), 11),   # 要往左繞回來的蛇形路線
])
def make_grid(rng):
    rows, cols = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.choice([0, 1, 1, 2, 5, 9]) for _ in range(cols)] for _ in range(rows)],)


check(grid_min_cost, random_cases(make_grid, slow_grid))

# %% [markdown]
# ## 5. 挑戰：最省力的登山路線
#
# `heights` 是一張高度地圖。一條路線的「費力程度」不是把每一步加起來，而是**沿路相鄰兩格高度差的最大值**：
# 只要中間有一段特別陡，整條路就很累。從左上角走到右下角，最省力的路線費力程度是多少？
# 這是 LeetCode [1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/) 的題型。
#
# 提示：Dijkstra 會正確，靠的是「路越走越長，成本只會變大或不變」。把「加起來」換成「取最大值」，這個性質依然成立。
# 所以照樣每次取出目前成本最小的格子，用 `max(目前的成本, 這一步的高度差)` 去鬆弛鄰居就好。

# %%
def minimum_effort(heights):
    """回傳從左上角走到右下角，最省力路線的費力程度（沿路相鄰兩格高度差的最大值）。"""
    ### BEGIN SOLUTION
    rows, cols = len(heights), len(heights[0])
    effort = [[INF] * cols for _ in range(rows)]
    effort[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        e, r, k = heapq.heappop(heap)
        if e > effort[r][k]:
            continue
        if (r, k) == (rows - 1, cols - 1):
            return e
        for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nk = r + dr, k + dk
            if 0 <= nr < rows and 0 <= nk < cols:
                cand = max(e, abs(heights[nr][nk] - heights[r][k]))   # 成本是「最陡的那一步」
                if cand < effort[nr][nk]:
                    effort[nr][nk] = cand
                    heapq.heappush(heap, (cand, nr, nk))
    return effort[rows - 1][cols - 1]
    ### END SOLUTION

# %%
def slow_effort(heights):
    """對照組：從小到大試每一個門檻，看看只走「高度差不超過門檻」的步伐能不能走到終點。"""
    rows, cols = len(heights), len(heights[0])
    steps = {0}
    for r in range(rows):
        for k in range(cols):
            if r + 1 < rows:
                steps.add(abs(heights[r + 1][k] - heights[r][k]))
            if k + 1 < cols:
                steps.add(abs(heights[r][k + 1] - heights[r][k]))
    for limit in sorted(steps):
        seen, stack = {(0, 0)}, [(0, 0)]
        while stack:
            r, k = stack.pop()
            for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nk = r + dr, k + dk
                if (0 <= nr < rows and 0 <= nk < cols and (nr, nk) not in seen
                        and abs(heights[nr][nk] - heights[r][k]) <= limit):
                    seen.add((nr, nk))
                    stack.append((nr, nk))
        if (rows - 1, cols - 1) in seen:
            return limit


check(minimum_effort, [
    (([[5]],), 0),
    (([[1, 3, 5]],), 2),
    (([[1, 8], [2, 3]],), 1),                          # 往下再往右，每一步只差 1
    (([[1, 2, 9], [9, 3, 9], [9, 4, 5]],), 1),         # 沿著 1 → 2 → 3 → 4 → 5 的小路
])
def make_heights(rng):
    rows, cols = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.randint(0, 12) for _ in range(cols)] for _ in range(rows)],)


check(minimum_effort, random_cases(make_heights, slow_effort))

# %% [markdown]
# 同樣的想法也可以拿來找「成功機率最大」的路線（LeetCode 1514）：機率越乘越小、不會變大，
# 所以把「最小距離」換成「最大機率」，取出時挑機率最大的就好（`heapq` 是最小堆積，放進去時加上負號）。
#
# ## 6. 小實驗：兩種找最小值的方法
#
# 網站上提到，找「目前最近的點」有兩種做法：用優先佇列，或每次把所有點掃一遍。
# 在邊很少的圖上，優先佇列快得多；在幾乎每兩點之間都有邊的圖上，兩者就差不多了。

# %%
import time


def dijkstra_scan(n, adj, s):
    """每次把所有點掃一遍找最小值的版本，O(V²)。"""
    dist = [INF] * n
    dist[s] = 0
    done = [False] * n
    for _ in range(n):
        u = min((k for k in range(n) if not done[k]), key=lambda k: dist[k])
        if dist[u] == INF:
            break
        done[u] = True
        for v, w in adj[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


rng = random.Random(22)
n = 1500
sparse = [[(rng.randrange(n), rng.randint(1, 50)) for _ in range(4)] for _ in range(n)]
try:
    t0 = time.perf_counter()
    a = dijkstra(n, sparse, 0)
    t1 = time.perf_counter()
    b = dijkstra_scan(n, sparse, 0)
    t2 = time.perf_counter()
    print(f"{n} 個點、{4 * n} 條邊：優先佇列 {1000 * (t1 - t0):.1f} 毫秒，每次掃一遍 {1000 * (t2 - t1):.1f} 毫秒，答案一樣嗎？{a == b}")
except NotImplementedError:
    print("✏️ 先完成上面的 dijkstra，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py)、[1631. Path With Minimum Effort](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1631_path_with_minimum_effort.py)、[1514. Path with Maximum Probability](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1514_path_with_maximum_probability.py)
# - CPE 題目：[UVa 10986 Sending email 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10986_sending_email.py)
# - 下一本筆記本是 `ch22-shortest-paths.ipynb`：邊長可以是負的時候怎麼辦？Bellman–Ford、DAG 與差分約束。
