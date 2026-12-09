# %% [markdown]
# # 最大流（Maximum Flow）
#
# 搭配網站文章：[最大流（Maximum Flow）](https://algorithm.sectools.tw/graph/maximum-flow/)
#
# 1. 用程式描述流網路，檢查一個「流」合不合規則
# 2. 自己寫 Edmonds–Karp：在殘餘網路上用 BFS 找增廣路徑
# 3. 從最大流找出最小割
# 4. 挑戰：無向網路的最大頻寬（CPE 題型，UVa 820）
# 5. 小實驗：故意挑最差的路徑 vs. 用 BFS 挑最短的路徑

# %% [include] _check.py

# %% [markdown]
# ## 0. 網路怎麼表示
#
# 我們用 `n` 個點（編號 0 到 n − 1）和一串邊 `edges = [(u, v, 容量), ...]` 描述一個流網路。
# 「流」是一個和 `edges` 一樣長的 list：`flow[k]` 是第 k 條邊上流了多少。
#
# 下面是網站上的「城市供水網」：0 是水庫 s，5 是城市 t，1～4 是 A、B、C、D 四個加壓站。
# `CITY_FLOW` 是 Edmonds–Karp 最後找到的流，總流量 17。

# %%
CITY_N = 6
#        s→A        s→B         A→D        A→C         B→D        C→t        D→t         D→C
CITY = [(0, 1, 8), (0, 2, 10), (1, 4, 7), (1, 3, 10), (2, 4, 9), (3, 5, 7), (4, 5, 11), (4, 3, 3)]
CITY_FLOW = [8, 9, 5, 3, 9, 6, 11, 3]
NAMES = "sABCDt"

for (u, v, c), f in zip(CITY, CITY_FLOW):
    print(f"{NAMES[u]}→{NAMES[v]}：{f:>2} / {c:>2}")

# %% [markdown]
# ## 1. 這是一個合法的流嗎？
#
# 一個流要同時遵守兩條規則：
#
# - **容量限制**：每條邊上的流量 `0 ≤ flow[k] ≤ 容量`。
# - **流量守恆**：除了 s 和 t 之外，每個點「流進來的總量」等於「流出去的總量」。
#
# 請寫 `flow_value`：兩條規則都遵守的話，回傳這個流的值（從 s 流出去的總量，減掉流回 s 的總量）；
# 只要有一條規則被打破，就回傳 `None`。

# %%
def flow_value(n, edges, flow, s, t):
    """flow 合法就回傳它的值，不合法就回傳 None。"""
    ### BEGIN SOLUTION
    net = [0] * n                       # net[v]：流出去的總量 − 流進來的總量
    for (u, v, c), f in zip(edges, flow):
        if not 0 <= f <= c:
            return None                 # 違反容量限制
        net[u] += f
        net[v] -= f
    for v in range(n):
        if v not in (s, t) and net[v] != 0:
            return None                 # 違反流量守恆
    return net[s]
    ### END SOLUTION

# %%
def _flow_value_ref(n, edges, flow, s, t):
    if any(f < 0 or f > c for (_, _, c), f in zip(edges, flow)):
        return None
    for v in range(n):
        if v in (s, t):
            continue
        inflow = sum(f for (a, b, _), f in zip(edges, flow) if b == v)
        outflow = sum(f for (a, b, _), f in zip(edges, flow) if a == v)
        if inflow != outflow:
            return None
    return sum(f for (a, _, _), f in zip(edges, flow) if a == s) - sum(f for (_, b, _), f in zip(edges, flow) if b == s)


def _random_flow_case(rng):
    """隨機的網路，再沿著幾條隨機的路徑放水（所以通常是合法的流），偶爾故意弄壞一條邊。"""
    n = rng.randint(3, 7)
    edges = [(u, v, rng.randint(1, 9)) for u in range(n) for v in range(n) if u != v and rng.random() < 0.4]
    flow = [0] * len(edges)
    for _ in range(rng.randint(0, 4)):
        v, used = 0, set()
        path = []
        while v != n - 1:
            options = [k for k, (a, b, c) in enumerate(edges) if a == v and b not in used and flow[k] < c]
            if not options:
                path = []
                break
            k = rng.choice(options)
            used.add(v)
            path.append(k)
            v = edges[k][1]
        if path:
            amount = min(edges[k][2] - flow[k] for k in path)
            for k in path:
                flow[k] += amount
    if edges and rng.random() < 0.3:
        flow[rng.randrange(len(edges))] += rng.choice([-1, 1])
    return (n, edges, flow, 0, n - 1)


check(flow_value, [
    ((CITY_N, CITY, CITY_FLOW, 0, 5), 17),
    ((CITY_N, CITY, [0] * 8, 0, 5), 0),
    ((CITY_N, CITY, [8, 9, 5, 3, 9, 6, 11, 4], 0, 5), None),     # D→C 只有 3 的容量
    ((CITY_N, CITY, [8, 9, 5, 3, 9, 5, 11, 3], 0, 5), None),     # C 進 6、出 5，不守恆
    ((3, [(0, 1, 4), (1, 2, 4)], [-1, -1], 0, 2), None),         # 流量不能是負的
    ((2, [(0, 1, 5), (1, 0, 5)], [5, 2], 0, 1), 3),               # 有水流回 s 時要扣掉
])
check(flow_value, random_cases(_random_flow_case, _flow_value_ref))

# %% [markdown]
# ## 2. Edmonds–Karp
#
# 先把網路改寫成**殘餘網路**：每條邊 `k` 拆成兩條「殘餘邊」，
# 編號 `2k` 是順方向（剩下多少容量還能再送），編號 `2k + 1` 是逆方向（已經送了多少、可以退回多少）。
# 兩條殘餘邊互為「另一半」：`e ^ 1` 就是 `e` 的另一半（`^` 是位元 XOR，剛好把 2k 和 2k + 1 互換）。
#
# 下面的 `build_residual` 已經幫你寫好了。

# %% site
from collections import deque


def build_residual(n, edges):
    """回傳 (graph, to, cap)：graph[u] 是從 u 出發的殘餘邊編號，to[e] 是殘餘邊 e 的終點，cap[e] 是它還能送多少。"""
    graph = [[] for _ in range(n)]
    to, cap = [], []
    for u, v, c in edges:
        graph[u].append(len(to)); to.append(v); cap.append(c)    # 2k：順方向，一開始可以送 c
        graph[v].append(len(to)); to.append(u); cap.append(0)    # 2k + 1：逆方向，一開始沒有水可以退
    return graph, to, cap

# %% [markdown]
# 接著請寫 `augment_once`：在殘餘網路上，從 `s` 用 **BFS** 找一條到 `t` 的路（只能走 `cap[e] > 0` 的殘餘邊）。
#
# - 找不到的話，回傳 0。
# - 找到的話，算出路上最小的 `cap[e]`（瓶頸 `b`），然後沿著路徑把每一條殘餘邊 `cap[e] -= b`、它的另一半 `cap[e ^ 1] += b`，最後回傳 `b`。
#
# 提示：BFS 時用 `parent[v] = e` 記住「走到 v 用的是哪一條殘餘邊」，之後從 t 沿著 `to[e ^ 1]` 往回走到 s。
#
# 有了它，`max_flow` 只要一直呼叫 `augment_once`，直到回傳 0 為止。

# %% site
def augment_once(graph, to, cap, s, t):
    """用 BFS 找一條最短的增廣路徑並沿著它送水，回傳送了多少（找不到就回傳 0）。會直接修改 cap。"""
    ### BEGIN SOLUTION
    parent = [-1] * len(graph)       # parent[v]：走到 v 用的殘餘邊；-1 代表還沒走到
    parent[s] = -2
    queue = deque([s])               # 從 s 出發做 BFS
    while queue and parent[t] == -1:
        u = queue.popleft()
        for e in graph[u]:
            v = to[e]
            if cap[e] > 0 and parent[v] == -1:
                parent[v] = e
                queue.append(v)
    if parent[t] == -1:
        return 0                     # 殘餘網路裡走不到 t：沒有增廣路徑了
    path, v = [], t
    while v != s:                    # 沿著 parent 走回 s
        path.append(parent[v])
        v = to[parent[v] ^ 1]
    b = min(cap[e] for e in path)    # 瓶頸
    for e in path:
        cap[e] -= b                  # 這個方向少了 b 的空間
        cap[e ^ 1] += b              # 反方向多了 b 可以退回
    return b
    ### END SOLUTION


def max_flow(n, edges, s, t):
    """Edmonds–Karp：一直找最短的增廣路徑，直到找不到為止。"""
    graph, to, cap = build_residual(n, edges)
    total = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            return total
        total += b

# %% [markdown]
# 測試的「標準答案」來自最大流最小割定理：最大流量等於所有割裡最小的容量。
# 網路很小的時候，可以把每一種「哪些點和 s 同一邊」的分法都試一遍，這就是暴力解。

# %%
def brute_min_cut(n, edges, s, t):
    """把所有 s 在 S、t 在 T 的分法都試一遍，回傳最小的割容量。"""
    others = [v for v in range(n) if v not in (s, t)]
    best = None
    for mask in range(1 << len(others)):
        side = {s} | {v for i, v in enumerate(others) if mask >> i & 1}
        capacity = sum(c for u, v, c in edges if u in side and v not in side)
        best = capacity if best is None else min(best, capacity)
    return best


def _random_network(rng):
    n = rng.randint(2, 7)
    edges = [(u, v, rng.randint(0, 9)) for u in range(n) for v in range(n) if u != v and rng.random() < 0.45]
    edges += [(u, v, rng.randint(1, 5)) for u, v, _ in edges if rng.random() < 0.15]   # 偶爾有平行的邊
    return (n, edges, 0, n - 1)


UNDO = [(0, 1, 5), (0, 2, 4), (1, 4, 5), (1, 3, 6), (2, 4, 6), (3, 5, 6), (4, 5, 5)]
TRAP = [(0, 1, 100), (0, 2, 100), (1, 2, 1), (1, 3, 100), (2, 3, 100)]
check(max_flow, [
    ((CITY_N, CITY, 0, 5), 17),
    ((6, UNDO, 0, 5), 9),                              # 需要把 A→D 的水退回才能到 9
    ((4, TRAP, 0, 3), 200),
    ((3, [(0, 1, 5)], 0, 2), 0),                       # 根本到不了 t
    ((2, [(0, 1, 3), (0, 1, 4)], 0, 1), 7),            # 平行的兩條邊
    ((3, [(0, 1, 4), (1, 0, 4), (1, 2, 3)], 0, 2), 3), # 方向相反的兩條邊
])
check(max_flow, random_cases(_random_network, brute_min_cut))

# %% [markdown]
# ### 小應用：好幾個源頭、好幾個終點
#
# 兩座倉庫（0、1）要把貨送到兩家門市（4、5），中間經過轉運站 2、3。
# 加一個「超級源點」8 連到每座倉庫，再加一個「超級匯點」9 讓每家門市都連過去，容量給一個很大的數字，就變回只有一個 s、一個 t 的問題了。

# %%
roads = [(0, 2, 6), (0, 3, 2), (1, 3, 5), (2, 4, 4), (2, 5, 3), (3, 5, 6), (3, 4, 1)]
BIG = 10 ** 9
super_edges = roads + [(8, 0, BIG), (8, 1, BIG), (4, 9, BIG), (5, 9, BIG)]
try:
    print("兩座倉庫一起出貨，每天最多能送到門市：", max_flow(10, super_edges, 8, 9))
except NotImplementedError:
    print("✏️ 先完成上面的 augment_once，再回來執行這一格。")

# %% [markdown]
# ## 3. 從最大流找出最小割
#
# 最大流做完之後，殘餘網路裡從 s 再也走不到 t。把「從 s 還走得到的點」收集起來當作 S，其他的點當作 T，
# 從 S 跨到 T 的邊一定全部是滿的，它們的容量加起來正好等於最大流：這就是一個最小割。
#
# 請寫 `min_cut`，回傳 `(最大流量, S)`，其中 `S` 是一個 `set`。可以直接使用上面的 `build_residual` 和 `augment_once`。

# %% site
def min_cut(n, edges, s, t):
    """回傳 (最大流量, S)：S 是最大流做完之後，殘餘網路裡從 s 走得到的點。"""
    ### BEGIN SOLUTION
    graph, to, cap = build_residual(n, edges)
    total = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            break
        total += b
    side, stack = {s}, [s]              # 在最後的殘餘網路上，從 s 出發看看走得到哪裡
    while stack:
        u = stack.pop()
        for e in graph[u]:
            if cap[e] > 0 and to[e] not in side:
                side.add(to[e])
                stack.append(to[e])
    return total, side
    ### END SOLUTION

# %%
def min_cut_is_right(n, edges, s, t):
    """檢查 min_cut 的答案：流量等於暴力的最小割，S 包含 s、不包含 t，而且 S 這個割的容量就等於流量。"""
    value, side = min_cut(n, edges, s, t)
    capacity = sum(c for u, v, c in edges if u in side and v not in side)
    return value == brute_min_cut(n, edges, s, t) and s in side and t not in side and capacity == value


check(min_cut, [((CITY_N, CITY, 0, 5), (17, {0, 2})), ((6, UNDO, 0, 5), (9, {0}))])
check(min_cut_is_right, random_cases(_random_network, lambda n, edges, s, t: True), name="min_cut")

# %% [markdown]
# ## 4. 挑戰：無向網路的最大頻寬
#
# 這是 CPE 常見的題型（[UVa 820 - Internet Bandwidth](https://onlinejudge.org/external/8/820.pdf)）：
# 網路裡有 `n` 台電腦（編號 1 到 n），以及一些**雙向**的線路 `(u, v, 頻寬)`，資料在一條線路上可以往任一個方向傳，
# 但兩個方向加起來不能超過它的頻寬；同一對電腦之間也可能有好幾條線路。請算出從 `s` 到 `t` 最多能同時傳多少資料。
#
# 提示：一條雙向的線路，可以看成兩條方向相反、容量都是頻寬的有向邊。
# 如果兩個方向都有資料在跑，互相抵消掉就好，所以這樣改寫不會讓答案變大。

# %%
def bandwidth(n, s, t, links):
    """n 台電腦（編號 1..n），links 是雙向線路 (u, v, 頻寬) 的 list，回傳 s 到 t 的最大頻寬。"""
    ### BEGIN SOLUTION
    edges = []
    for u, v, c in links:
        edges.append((u - 1, v - 1, c))     # 雙向：兩個方向各一條有向邊
        edges.append((v - 1, u - 1, c))
    return max_flow(n, edges, s - 1, t - 1)
    ### END SOLUTION

# %%
def _brute_bandwidth(n, s, t, links):
    """無向網路的最小割：每條跨過兩邊的線路，不管方向，都要算進容量。"""
    others = [v for v in range(1, n + 1) if v not in (s, t)]
    best = None
    for mask in range(1 << len(others)):
        side = {s} | {v for i, v in enumerate(others) if mask >> i & 1}
        capacity = sum(c for u, v, c in links if (u in side) != (v in side))
        best = capacity if best is None else min(best, capacity)
    return best


def _random_links(rng):
    n = rng.randint(2, 7)
    links = [(rng.randint(1, n), rng.randint(1, n), rng.randint(1, 20)) for _ in range(rng.randint(0, 12))]
    links = [(u, v, c) for u, v, c in links if u != v]
    s, t = rng.sample(range(1, n + 1), 2)
    return (n, s, t, links)


check(bandwidth, [
    ((4, 1, 4, [(1, 2, 12), (1, 3, 7), (2, 3, 4), (2, 4, 6), (3, 4, 15)]), 17),
    ((2, 1, 2, [(1, 2, 3), (2, 1, 4)]), 7),          # 同一對電腦之間的兩條線路
    ((3, 3, 1, [(1, 2, 9)]), 0),                     # 3 號電腦沒有接任何線路
    ((3, 1, 3, [(1, 2, 6), (2, 3, 4), (1, 3, 1)]), 5),
])
check(bandwidth, random_cases(_random_links, _brute_bandwidth))

# %% [markdown]
# ## 5. 小實驗：路徑挑得不好，會慢多少？
#
# Ford–Fulkerson 方法只說「找到一條增廣路徑就送」，沒有規定挑哪一條。
# 下面的 `worst_path_flow` 每一輪都把所有增廣路徑列出來，**故意挑瓶頸最小的那一條**；
# 對照組是 Edmonds–Karp 的 BFS。網路是網站上「亂選路徑會很慢的例子」，只是把容量放大成 1000。

# %%
def simple_paths(graph, to, cap, s, t):
    """列出殘餘網路裡所有從 s 到 t、不重複經過同一個點的路徑（每條路徑是殘餘邊編號的 list）。"""
    out, path, seen = [], [], {s}

    def dfs(u):
        if u == t:
            out.append(list(path))
            return
        for e in graph[u]:
            if cap[e] > 0 and to[e] not in seen:
                seen.add(to[e]); path.append(e)
                dfs(to[e])
                seen.discard(to[e]); path.pop()

    dfs(s)
    return out


def worst_path_flow(n, edges, s, t):
    graph, to, cap = build_residual(n, edges)
    total = rounds = 0
    while True:
        paths = simple_paths(graph, to, cap, s, t)
        if not paths:
            return total, rounds
        p = min(paths, key=lambda p: min(cap[e] for e in p))   # 故意挑最差的
        b = min(cap[e] for e in p)
        for e in p:
            cap[e] -= b
            cap[e ^ 1] += b
        total += b
        rounds += 1


def bfs_flow(n, edges, s, t):
    graph, to, cap = build_residual(n, edges)
    total = rounds = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            return total, rounds
        total += b
        rounds += 1


big_trap = [(0, 1, 1000), (0, 2, 1000), (1, 2, 1), (1, 3, 1000), (2, 3, 1000)]
value, rounds = worst_path_flow(4, big_trap, 0, 3)
print(f"故意挑最差的路徑：最大流 {value}，增廣了 {rounds} 輪")
try:
    value, rounds = bfs_flow(4, big_trap, 0, 3)
    print(f"Edmonds–Karp（BFS）：最大流 {value}，增廣了 {rounds} 輪")
except NotImplementedError:
    print("✏️ 先完成上面的 augment_once，再回來執行這一格。")

# %% [markdown]
# 同樣的答案，一個要 2000 輪，一個只要 2 輪。Ford–Fulkerson 的輪數最多和「最大流量」一樣多，
# 容量一大就可能很慢；Edmonds–Karp 每次挑經過最少條邊的路，輪數最多 O(VE)，和容量的大小無關。
#
# ## 接下來
#
# - CPE 題目：[UVa 820 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva820_internet_bandwidth.py)
# - 下一本筆記本是 `ch25-bipartite-matching.ipynb`：把最大流用在「配對」上，再認識幾個專門為配對設計的演算法。
