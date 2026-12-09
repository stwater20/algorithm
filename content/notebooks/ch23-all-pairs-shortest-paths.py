# %% [markdown]
# # 全點對最短路徑（All-Pairs Shortest Paths）
#
# 搭配網站文章：[全點對最短路徑](https://algorithm.sectools.tw/graph/all-pairs-shortest-paths/)
#
# 1. 用 min-plus 乘法看「多走一條邊」
# 2. 自己寫 `floyd_warshall`：三層迴圈，k 在最外層
# 3. 自己寫 `get_path`：用 `nxt` 表還原路徑
# 4. 自己寫 `transitive_closure`：只問到不到得了
# 5. 自己寫 `johnson`：重新秤重，讓 Dijkstra 也能處理負邊
# 6. 挑戰：門檻距離內鄰居最少的城市（LeetCode 1334 題型）
# 7. 小實驗：把 k 放到最內層，會錯得多頻繁？

# %% [include] _check.py

# %% [markdown]
# ## 1. 多走一條邊：min-plus 乘法
#
# 這本筆記本裡，圖大多用 **鄰接矩陣** 表示：`w[i][j]` 是邊 `i → j` 的長度，沒有這條邊就是 `INF`，`w[i][i]` 是 0。
# 邊長可以是負的，但除了第 5 節，我們都假設圖裡沒有負環。
#
# 網站上的例子有五個點 A–E（編號 0–4）。把矩陣和 `w` 做一次 min-plus 乘法，就是「准許多走一條邊」。
# 下面印出從 E 出發的那一列，看看它怎麼隨著邊數上限變化。

# %%
INF = float("inf")


def min_plus(a, b):
    """把「加總」換成「取最小」、「相乘」換成「相加」的矩陣乘法。"""
    n = len(a)
    return [[min(a[i][k] + b[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)]


def to_matrix(n, edges):
    """把邊的清單 (u, v, w) 變成鄰接矩陣；同一對點有好幾條邊時，留最短的那條。"""
    w = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, x in edges:
        if u != v:
            w[u][v] = min(w[u][v], x)
    return w


site_edges = [(0, 1, 7), (1, 0, 3), (0, 3, 2), (0, 4, 1), (4, 3, 3), (3, 2, 2), (2, 1, -1), (3, 1, 6)]
site_w = to_matrix(5, site_edges)
text = lambda x: "∞" if x == INF else str(x)

L = site_w
for m in range(1, 5):
    print(f"最多 {m} 條邊：E 到 A..E =", " ".join(text(x) for x in L[4]))
    L = min_plus(L, site_w)

# %% [markdown]
# E 到 A 的最短路 E → D → C → B → A 有 4 條邊，所以要等到 `m = 4` 才會出現 7。
# 反覆平方（`L = min_plus(L, L)`）可以讓邊數上限每次加倍：1、2、4、8……很快就超過 `n − 1`。

# %%
def apsp_by_squaring(w):
    n, m, L = len(w), 1, w
    while m < n - 1:
        L = min_plus(L, L)     # 最多 2m 條邊 = 兩段各最多 m 條邊
        m *= 2
    return L


for row in apsp_by_squaring(site_w):
    print(" ".join(f"{text(x):>3}" for x in row))

# %% [markdown]
# ## 2. Floyd–Warshall
#
# 一次開放一個中繼點 `k`：對每一格 `(i, j)` 問「先到 `k`、再從 `k` 出發，會不會比較近？」
#
# 請完成 `floyd_warshall(w)`，回傳 `(d, nxt)`：
#
# - `d[i][j]` 是從 `i` 到 `j` 的最短距離（走不到是 `INF`）。
# - `nxt[i][j]` 是從 `i` 往 `j` 出發時，第一步要走到的點；走不到是 `None`，`nxt[i][i]` 是 `i`。
# - 不要修改傳進來的 `w`（先複製一份）。
# - 記得：`k` 一定要在最外層。

# %% site
def floyd_warshall(w):
    """w 是鄰接矩陣（沒有邊是 INF，對角線是 0）。回傳 (最短距離表 d, 第一步表 nxt)。"""
    ### BEGIN SOLUTION
    n = len(w)
    d = [row[:] for row in w]          # 一開始只能直接走一條邊
    nxt = [[j if d[i][j] < INF else None for j in range(n)]
           for i in range(n)]
    for k in range(n):                 # k 一定要在最外層
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
                    nxt[i][j] = nxt[i][k]   # 新的路先走 i 到 k 那一段
    return d, nxt
    ### END SOLUTION

# %% [markdown]
# 測試用的「暴力解」把每一對點之間所有「不重複經過點」的路都走一遍。沒有負環時，最短路徑一定不會重複經過點，所以這樣就夠了。
#
# 隨機產生的圖怎麼保證沒有負環？先替每個點隨便挑一個數 `p`，每條邊的長度設成「非負的數 + p[u] − p[v]」。
# 繞一圈回來，`p` 全部一加一減抵消，環的長度就等於那些非負數的和，不會是負的；但單一條邊卻可能是負的。
# （這正是第 5 節 Johnson 演算法的「重新秤重」反過來用！）

# %%
def brute_all_pairs(w):
    n = len(w)
    best = [[INF] * n for _ in range(n)]

    def walk(start, u, total, used):
        best[start][u] = min(best[start][u], total)
        for v in range(n):
            if v not in used and w[u][v] < INF:
                used.add(v)
                walk(start, v, total + w[u][v], used)
                used.remove(v)

    for s in range(n):
        walk(s, s, 0, {s})
    return best


def make_matrix(rng):
    n = rng.randint(1, 6)
    p = [rng.randint(-5, 5) for _ in range(n)]
    w = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.4:
                w[i][j] = rng.randint(0, 8) + p[i] - p[j]
    return (w,)


def fw_distances(w):
    return floyd_warshall(w)[0]


check(fw_distances, [
    (([[0]],), [[0]]),                                                       # 只有一個點
    (([[0, 5], [INF, 0]],), [[0, 5], [INF, 0]]),                             # 反方向走不到
    (([[0, 4, 5], [INF, 0, -2], [1, INF, 0]],), [[0, 4, 2], [-1, 0, -2], [1, 5, 0]]),   # 網站的小練習
    ((site_w,), [[0, 3, 4, 2, 1], [3, 0, 7, 5, 4], [2, -1, 0, 4, 3], [4, 1, 2, 0, 5], [7, 4, 5, 3, 0]]),
], name="floyd_warshall")
check(fw_distances, random_cases(make_matrix, brute_all_pairs), name="floyd_warshall")

# %% [markdown]
# ## 3. 把路徑還原出來
#
# 請完成 `get_path(nxt, i, j)`：回傳從 `i` 到 `j` 的路徑（一串點的編號，頭是 `i`、尾是 `j`），走不到就回傳 `[]`。
# `i == j` 時路徑就是 `[i]`。
#
# 測試會用你的 `floyd_warshall` 和 `get_path` 找出路徑，再沿著路徑把邊長加起來，看看是不是等於最短距離。

# %% site
def get_path(nxt, i, j):
    """用 floyd_warshall 回傳的 nxt 表，還原從 i 到 j 的路徑；走不到就回傳 []。"""
    ### BEGIN SOLUTION
    if nxt[i][j] is None:
        return []
    path = [i]
    while i != j:
        i = nxt[i][j]                  # 一步一步往 j 前進
        path.append(i)
    return path
    ### END SOLUTION

# %%
def route_length(w, i, j):
    _, nxt = floyd_warshall(w)
    path = get_path(nxt, i, j)
    if not path:
        return INF
    if path[0] != i or path[-1] != j:
        return f"路徑的頭尾不對：{path}"
    total = 0
    for a, b in zip(path, path[1:]):
        if w[a][b] == INF:
            return f"路徑裡的 {a} → {b} 沒有這條邊：{path}"
        total += w[a][b]
    return total


def make_route_case(rng):
    (w,) = make_matrix(rng)
    n = len(w)
    return (w, rng.randrange(n), rng.randrange(n))


check(route_length, [
    ((site_w, 0, 1), 3),          # A → D → C → B
    ((site_w, 4, 0), 7),          # E → D → C → B → A
    ((site_w, 2, 2), 0),          # 自己到自己
    (([[0, 5], [INF, 0]], 1, 0), INF),
], name="get_path")
check(route_length, random_cases(make_route_case, lambda w, i, j: brute_all_pairs(w)[i][j]), name="get_path")
try:
    path = get_path(floyd_warshall(site_w)[1], 0, 1)
    print("網站例子裡 A 到 B 的路徑：", " → ".join("ABCDE"[x] for x in path))
except NotImplementedError:
    print("完成 floyd_warshall 和 get_path 之後，這裡會印出網站例子裡 A 到 B 的路徑。")

# %% [markdown]
# ## 4. 遞移閉包：誰到得了誰
#
# 請完成 `transitive_closure(adj)`：`adj[i][j]` 是 `True` 代表有一條邊 `i → j`。
# 回傳一張 `n × n` 的真假值表，`t[i][j]` 代表「從 `i` 走得到 `j`」。自己一定走得到自己。
#
# 做法和 Floyd–Warshall 一樣，只是把「取最小、相加」換成「或（or）、且（and）」。

# %% site
def transitive_closure(adj):
    """adj[i][j] 是 True 代表有邊 i → j。回傳誰走得到誰（自己一定走得到自己）。"""
    ### BEGIN SOLUTION
    n = len(adj)
    t = [[adj[i][j] or i == j for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            if t[i][k]:                # i 到得了 k，才有機會經過 k
                for j in range(n):
                    if t[k][j]:
                        t[i][j] = True
    return t
    ### END SOLUTION

# %%
def brute_closure(adj):
    n = len(adj)
    t = [[False] * n for _ in range(n)]
    for s in range(n):                 # 從每個點出發做一次 DFS
        t[s][s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in range(n):
                if adj[u][v] and not t[s][v]:
                    t[s][v] = True
                    stack.append(v)
    return t


def make_adj(rng):
    n = rng.randint(1, 7)
    return ([[rng.random() < 0.25 for _ in range(n)] for _ in range(n)],)


T, F = True, False
check(transitive_closure, [
    (([[F]],), [[T]]),
    (([[F, T, F], [F, F, T], [F, F, F]],), [[T, T, T], [F, T, T], [F, F, T]]),    # 一條鏈
    (([[F, T, F], [F, F, T], [T, F, F]],), [[T, T, T], [T, T, T], [T, T, T]]),    # 一個環：大家互通
    (([[F, F], [F, F]],), [[T, F], [F, T]]),                                     # 沒有邊
])
check(transitive_closure, random_cases(make_adj, brute_closure))

# %% [markdown]
# 加分：把每一列存成一個整數的位元（第 `j` 個位元代表走不走得到 `j`），
# 「如果 `i` 到得了 `k`，就把第 `k` 列併進第 `i` 列」只要一行 `row[i] |= row[k]`。試著改寫看看，在 300 個點的圖上比一比速度。

# %% [markdown]
# ## 5. Johnson 演算法
#
# 這一節的圖改用「邊的清單」`(u, v, w)` 表示，點的編號是 `0` 到 `n − 1`，邊長可以是負的，也可能有負環。
# 下面先送你兩個工具：上一章的 `bellman_ford`（有負環時回傳 `None`）和用 `heapq` 寫的 `dijkstra`（邊長不能是負的）。
#
# 請完成 `johnson(n, edges)`：
#
# 1. 加一個新的點 `q = n`，從 `q` 到每個點連一條長度 0 的邊，從 `q` 跑 `bellman_ford` 得到 `h`；有負環就回傳 `None`。
# 2. 每條邊重新秤重：`w + h[u] − h[v]`，這時每條邊都 ≥ 0。
# 3. 對每個點 `a` 用新的邊長跑 `dijkstra`，再換回原本的距離：`d̂(a, b) − h[a] + h[b]`。
#
# 回傳 `n × n` 的距離表（走不到是 `INF`）。

# %%
import heapq


def bellman_ford(n, edges, s):
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
                changed = True
        if not changed:
            break
    for u, v, w in edges:
        if d[u] + w < d[v]:
            return None                # 起點走得到負環
    return d


def dijkstra(n, edges, s):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [INF] * n
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        du, u = heapq.heappop(heap)
        if du > dist[u]:
            continue                   # 過期的紀錄，跳過
        for v, w in adj[u]:
            if du + w < dist[v]:
                dist[v] = du + w
                heapq.heappush(heap, (dist[v], v))
    return dist

# %% site
def johnson(n, edges):
    """edges 是 (u, v, w) 的清單，w 可以是負的。回傳每一對點之間的最短距離表；有負環時回傳 None。"""
    ### BEGIN SOLUTION
    q = n                              # 新加的點 q
    extra = [(q, v, 0) for v in range(n)]
    h = bellman_ford(n + 1, edges + extra, q)
    if h is None:
        return None                    # 有負環
    new_edges = [(u, v, w + h[u] - h[v])
                 for u, v, w in edges]           # 每條都 ≥ 0
    dist = []
    for a in range(n):
        dh = dijkstra(n, new_edges, a)
        dist.append([dh[b] - h[a] + h[b] for b in range(n)])
    return dist
    ### END SOLUTION

# %% [markdown]
# 暴力解：先看看有沒有負環（從每個點出發，找一條繞回自己、總長度是負的路），沒有的話就用第 2 節的 `brute_all_pairs`。
# 隨機的圖這次不保證沒有負環，大約有一成會有。

# %%
def brute_johnson(n, edges):
    w = to_matrix(n, edges)

    def negative_cycle_through(x):
        def dfs(u, total, used):
            for v in range(n):
                if w[u][v] == INF or v == u:
                    continue
                if v == x and total + w[u][v] < 0:
                    return True
                if v not in used:
                    used.add(v)
                    if dfs(v, total + w[u][v], used):
                        return True
                    used.remove(v)
            return False
        return dfs(x, 0, {x})

    if any(negative_cycle_through(x) for x in range(n)):
        return None
    return brute_all_pairs(w)


def make_edge_graph(rng):
    n = rng.randint(1, 6)
    edges = []
    for _ in range(rng.randint(0, 12)):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            edges.append((u, v, rng.randint(-3, 9)))
    return (n, edges)


check(johnson, [
    ((1, []), [[0]]),
    ((5, site_edges), [[0, 3, 4, 2, 1], [3, 0, 7, 5, 4], [2, -1, 0, 4, 3], [4, 1, 2, 0, 5], [7, 4, 5, 3, 0]]),
    ((3, [(0, 1, 2), (1, 2, -3)]), [[0, 2, -1], [INF, 0, -3], [INF, INF, 0]]),
    ((3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)]), None),            # 1 → 2 → 1 是負環
    ((4, [(0, 1, 2), (2, 3, -1), (3, 2, -1)]), None),           # 負環就算 0 走不到，也算有負環
])
check(johnson, random_cases(make_edge_graph, brute_johnson))

# %% [markdown]
# ## 6. 挑戰：門檻距離內鄰居最少的城市
#
# 有 `n` 個城市和一些**雙向**道路 `(u, v, w)`，`w` 是正整數。對每個城市，數一數「最短距離不超過 `threshold`」的其他城市有幾個。
# 回傳這個數字最小的城市；有好幾個一樣少時，回傳編號最大的那個。
# 這是 LeetCode [1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/) 的題型。
#
# 提示：雙向道路就是兩條方向相反的邊。點數不多（幾百個以內）時，Floyd–Warshall 一次就能得到所有需要的距離。

# %%
def find_the_city(n, edges, threshold):
    """edges 是雙向道路 (u, v, w)。回傳門檻內鄰居最少的城市，平手時取編號最大的。"""
    ### BEGIN SOLUTION
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
        d[v][u] = min(d[v][u], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    best_city, best_count = -1, n + 1
    for i in range(n):
        count = sum(1 for j in range(n) if j != i and d[i][j] <= threshold)
        if count <= best_count:        # 用 <=，平手時後面（編號較大）的會蓋掉前面的
            best_city, best_count = i, count
    return best_city
    ### END SOLUTION

# %%
def brute_city(n, edges, threshold):
    near = [set() for _ in range(n)]

    def walk(start, u, total, used):
        if total > threshold:
            return
        if u != start:
            near[start].add(u)
        for a, b, w in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in used:
                    used.add(y)
                    walk(start, y, total + w, used)
                    used.remove(y)

    for s in range(n):
        walk(s, s, 0, {s})
    fewest = min(len(near[i]) for i in range(n))
    return max(i for i in range(n) if len(near[i]) == fewest)


def make_city(rng):
    n = rng.randint(2, 6)
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    chosen = rng.sample(pairs, rng.randint(0, len(pairs)))
    return (n, [(u, v, rng.randint(1, 9)) for u, v in chosen], rng.randint(1, 15))


check(find_the_city, [
    ((3, [(0, 1, 2), (1, 2, 2)], 3), 2),                        # 中間的 1 兩邊都到得了；0 和 2 平手，取 2
    ((3, [(0, 1, 2), (1, 2, 2)], 4), 2),                        # 門檻放寬，大家都互通，平手取最大的
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 5)], 2), 3),             # 3 離大家都很遠
    ((2, [], 5), 1),                                             # 沒有路，兩個都是 0 個鄰居
])
check(find_the_city, random_cases(make_city, brute_city))

# %% [markdown]
# ## 7. 小實驗：把 k 放到最內層
#
# 把三層迴圈寫成 `i`、`j`、`k` 的順序，程式一樣跑得完。它到底多常算錯？
# 我們在 2000 張隨機的圖上試試看，也順便看看「錯誤的版本多跑幾遍」會怎樣。

# %%
def wrong_order(w, repeat=1):
    n = len(w)
    d = [row[:] for row in w]
    for _ in range(repeat):
        for i in range(n):
            for j in range(n):
                for k in range(n):             # k 跑到最內層了
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
    return d


rng = random.Random(23)
graphs = []
for _ in range(2000):
    n = rng.randint(4, 8)
    w = [[0 if i == j else (rng.randint(1, 9) if rng.random() < 0.3 else INF) for j in range(n)] for i in range(n)]
    graphs.append((w, apsp_by_squaring(w)))   # 邊長都是正的，反覆平方一定對

for repeat in (1, 2, 3):
    bad = sum(wrong_order(w, repeat) != answer for w, answer in graphs)
    print(f"錯誤的順序跑 {repeat} 遍：2000 張圖裡有 {bad} 張算錯")

# %% [markdown]
# 只跑一遍時，有相當比例的圖會算錯，而且錯的都是「中間要經過好幾個點」的路。多跑幾遍會一直改善，
# 因為每跑一遍，就能多接上幾段已經算好的路；2019 年甚至有一篇論文證明，錯誤的順序只要重複三遍，答案就一定對。
# 不過與其這樣，不如一開始就把 `k` 放在最外層。
#
# ## 接下來
#
# - LeetCode：[1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1334_find_the_city_with_the_smallest_number_of_neighbors_at_a_threshold_distance.py)（Floyd–Warshall）
# - CPE 題目：[UVa 10171 Meeting Prof. Miguel 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10171_meeting_prof_miguel.py)（兩張圖各跑一次 Floyd–Warshall）
# - 上一本筆記本是 `ch22-shortest-paths.ipynb`，Johnson 演算法的第一步 Bellman–Ford 就在那裡。
# - 下一本筆記本是 `ch24-maximum-flow.ipynb`：邊不再是長度，而是水管能流過多少東西。
