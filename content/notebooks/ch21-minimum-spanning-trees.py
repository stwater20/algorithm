# %% [markdown]
# # 最小生成樹（Minimum Spanning Tree）
#
# 搭配網站文章：[最小生成樹](https://algorithm.sectools.tw/graph/minimum-spanning-trees/)
#
# 1. 最笨但一定對的方法：把所有的生成樹都試一遍
# 2. 自己寫 `kruskal`：排序 + 不相交集合
# 3. 自己寫 `prim`：用 `heapq` 讓一棵樹慢慢長大
# 4. 挑戰：平面上的點兩兩相連時，用 O(V²) 的 Prim（LeetCode 1584 題型）
# 5. 小實驗：權重都不一樣時，最小生成樹只有一棵

# %% [include] _check.py

# %% [markdown]
# ## 1. 先用最笨的方法
#
# 這一本筆記本裡，圖的點是 `0` 到 `n - 1`，邊是 `(u, v, w)` 的 list，代表 `u` 和 `v` 之間有一條權重 `w` 的無向邊。
#
# 最直接的方法：從所有的邊裡挑出 `n - 1` 條，檢查它們能不能把所有的點連起來（能的話就是一棵生成樹），再從中挑總權重最小的。
# 這個方法一定對，但組合的數量會爆炸：30 條邊裡挑 9 條，就有一千四百多萬種。我們只拿它來對答案。

# %%
from itertools import combinations

INF = float("inf")


def connects_all(n, chosen):
    """chosen 裡的邊能不能把 0..n-1 全部連起來？（簡單的不相交集合）"""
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
    """把所有 n - 1 條邊的組合都試一遍，回傳最小生成樹的總權重；圖不連通就回傳 None。"""
    best = None
    for chosen in combinations(edges, n - 1):
        if connects_all(n, chosen):
            total = sum(w for _, _, w in chosen)
            if best is None or total < best:
                best = total
    return best


# 網站上的城鎮地圖：A..H 依序編號成 0..7
towns = "ABCDEFGH"
town_edges = [(towns.index(a), towns.index(b), w) for a, b, w in [
    ("A", "B", 4), ("A", "E", 7), ("A", "F", 9), ("B", "F", 3), ("B", "C", 8), ("C", "F", 6), ("C", "D", 5),
    ("C", "G", 10), ("D", "G", 2), ("D", "H", 12), ("E", "F", 11), ("F", "G", 1), ("G", "H", 13),
]]
print("城鎮地圖的最小生成樹，總成本是", mst_weight_brute(8, town_edges))
print("暴力法一共試了", sum(1 for _ in combinations(town_edges, 7)), "種組合")

# %% [markdown]
# ## 2. Kruskal：排序 + 不相交集合
#
# Kruskal 需要快速回答「兩個點是不是已經在同一組」以及「把兩組合併」，這正是不相交集合的工作。
# 下面這個 `DisjointSet` 已經寫好了（第 19 章會仔細介紹）：`find` 用了路徑壓縮，`union` 依大小合併，兩個操作都幾乎是 O(1)。

# %% site
class DisjointSet:
    """不相交集合：find 找出代表，union 合併兩組。"""

    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:          # 路徑壓縮：沿路的點直接指向代表
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:      # 小的那一組掛到大的那一組底下
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True

# %% [markdown]
# 請完成 `kruskal(n, edges)`：把邊依權重由小到大排好，一條一條看；兩端在不同組就選它並合併兩組，在同一組就跳過（會形成環）。
# 選滿 `n - 1` 條就可以提早結束。回傳 `(總權重, 選到的邊)`；如果圖不連通（怎麼選都湊不滿 `n - 1` 條），回傳 `None`。
#
# 網站上 Kruskal 圖解旁邊的程式碼，就是這個函式。

# %% site
def kruskal(n, edges):
    """回傳 (總權重, 選到的邊 list)；圖不連通就回傳 None。"""
    ### BEGIN SOLUTION
    sets = DisjointSet(n)                   # 每個點自成一組
    chosen, total = [], 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if sets.find(u) != sets.find(v):    # 兩端在不同組
            chosen.append((u, v, w))
            total += w
            sets.union(u, v)                # 兩組合併成一組
            if len(chosen) == n - 1:
                break                       # 全部連通了，提早結束
        else:
            continue                        # 會形成環，跳過
    if len(chosen) < n - 1:
        return None                         # 圖不連通
    return total, chosen
    ### END SOLUTION

# %%
def kruskal_summary(n, edges):
    """呼叫 kruskal，檢查選到的邊真的是一棵生成樹、總權重也算對；都對的話回傳總權重。"""
    result = kruskal(n, edges)
    if result is None:
        return None
    total, chosen = result
    pool = list(edges)
    for e in chosen:
        if tuple(e) not in pool:
            return f"選到了圖裡沒有的邊 {e}"
        pool.remove(tuple(e))
    if len(chosen) != n - 1 or not connects_all(n, chosen):
        return "選到的邊不是一棵生成樹"
    if sum(w for _, _, w in chosen) != total:
        return "總權重和選到的邊對不起來"
    return total


def make_weighted(rng, n_max=6):
    """隨機的加權無向圖，最多 10 條邊（暴力法才跑得動），權重 1..9 可能重複。"""
    n = rng.randint(1, n_max)
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.6]
    rng.shuffle(pairs)
    return (n, [(u, v, rng.randint(1, 9)) for u, v in pairs[:10]])


check(kruskal_summary, [
    ((1, []), 0),
    ((2, []), None),                                          # 兩個點、沒有邊：不連通
    ((2, [(0, 1, 5)]), 5),
    ((3, [(0, 1, 2), (1, 2, 2), (0, 2, 3)]), 4),
    ((8, town_edges), 34),
], name="kruskal")
check(kruskal_summary, random_cases(make_weighted, mst_weight_brute), name="kruskal")

# %% [markdown]
# ## 3. Prim：讓一棵樹慢慢長大
#
# Prim 從起點 `root` 開始，每次在「樹裡的點」和「樹外的點」之間挑最便宜的邊，把一個新的點接進來。
#
# 先看網站圖解旁邊的版本：每個點記一個 `key`（目前接到樹上最少要多少），每一輪掃過所有樹外的點，取出 `key` 最小的。
# 每一輪要掃 O(V) 個點，一共 V 輪，所以是 O(V²)。鄰接串列 `adj[u]` 裡放的是 `(v, w)`。

# %%
def build_adj(n, edges):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def prim_array(n, adj, root=0):
    key = [INF] * n                         # 接到樹上最少要多少
    parent = [None] * n
    in_tree = [False] * n
    key[root], total = 0, 0
    for _ in range(n):
        rest = [x for x in range(n) if not in_tree[x]]
        u = min(rest, key=lambda x: key[x])  # key 最小的點
        if key[u] == INF:
            return None                     # 圖不連通
        in_tree[u] = True                   # 把 u 接到樹上
        total += key[u]
        for v, w in adj[u]:
            if not in_tree[v] and w < key[v]:
                key[v] = w                  # 更便宜的接法
                parent[v] = u
    return total, parent


total, parent = prim_array(8, build_adj(8, town_edges))
print("總成本", total)
print("每個城鎮從哪裡接過來：", {towns[v]: towns[p] for v, p in enumerate(parent) if p is not None})

# %% [markdown]
# 圖很稀疏的時候，每一輪都掃過所有的點太浪費了。請用 `heapq` 完成 `prim(n, adj, root)`，回傳最小生成樹的總權重（圖不連通就回傳 `None`）。
#
# Python 的 `heapq` 沒有「把某個點的 key 調低」的操作，常見的做法是：
# - 發現更便宜的接法時，直接把新的 `(w, v)` 放進堆積（舊的那筆不用管它）。
# - 取出 `(w, u)` 時，如果 `u` 已經在樹裡，代表這是一筆過期的紀錄，跳過就好。
#
# 堆積裡最多有 O(E) 筆資料，所以時間是 O(E log V)。

# %% site
import heapq


def prim(n, adj, root=0):
    """adj[u] 是 (v, w) 的 list。回傳最小生成樹的總權重；圖不連通就回傳 None。"""
    ### BEGIN SOLUTION
    in_tree = [False] * n
    heap = [(0, root)]                      # (接上來的成本, 點)
    total = count = 0
    while heap and count < n:
        w, u = heapq.heappop(heap)
        if in_tree[u]:
            continue                        # 過期的紀錄：u 早就接上了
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
    ((8, build_adj(8, town_edges), 7), 34),                   # 換一個起點，總成本一樣
])
check(prim, random_cases(lambda rng: (lambda n, e: (n, build_adj(n, e), rng.randrange(n)))(*make_weighted(rng)),
                         lambda n, adj, root: mst_weight_brute(n, [(u, v, w) for u in range(n) for v, w in adj[u] if u < v])))

# %% [markdown]
# ## 4. 挑戰：平面上的點兩兩相連
#
# 平面上有一些點，任兩點之間都可以連線，成本是它們的曼哈頓距離 |x₁ − x₂| + |y₁ − y₂|。請完成 `min_cost_connect_points(points)`：
# 回傳把所有點連起來的最小總成本。這就是 LeetCode [1584. Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/)。
#
# 這張圖有 V(V − 1) / 2 條邊，非常稠密。與其把所有的邊建出來再排序（Kruskal 要 O(V² log V)），
# 不如用上面 `prim_array` 的想法：不必建出邊，每接上一個點，就直接算它到每個樹外點的距離來更新 `key`。整體 O(V²)。
#
# CPE 的 [UVa 10034 Freckles](https://onlinejudge.org/external/100/10034.pdf) 是同一個題型，只是距離換成直線距離。

# %%
def min_cost_connect_points(points):
    """points 是 [x, y] 的 list。回傳用曼哈頓距離把所有點連起來的最小總成本。"""
    ### BEGIN SOLUTION
    n = len(points)
    key = [INF] * n
    in_tree = [False] * n
    key[0] = 0
    total = 0
    for _ in range(n):
        u = -1
        for x in range(n):                  # 掃一遍，找出 key 最小的樹外點
            if not in_tree[x] and (u == -1 or key[x] < key[u]):
                u = x
        in_tree[u] = True
        total += key[u]
        ux, uy = points[u]
        for v in range(n):                  # 用 u 更新每個樹外點的 key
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
    (([[1, 1], [1, 1], [5, 1]],), 4),                         # 重疊的點距離是 0
    (([[-3, 0], [0, 0], [3, 0], [0, 5]],), 11),
])
check(min_cost_connect_points, random_cases(
    lambda rng: ([[rng.randint(-10, 10), rng.randint(-10, 10)] for _ in range(rng.randint(1, 5))],),
    connect_brute,
))

# %% [markdown]
# 速度測試：O(V²) 的寫法，800 個點大約是 64 萬次的小運算，應該一兩秒內就會完成。

# %%
import time

rng = random.Random(1584)
many = [[rng.randint(-10 ** 6, 10 ** 6), rng.randint(-10 ** 6, 10 ** 6)] for _ in range(800)]
try:
    start = time.perf_counter()
    answer = min_cost_connect_points(many)
    print(f"800 個點的最小總成本是 {answer:,}，花了 {time.perf_counter() - start:.2f} 秒")
except NotImplementedError:
    print("✏️ 先完成上面的 min_cost_connect_points，再回來執行這一格。")

# %% [markdown]
# ## 5. 小實驗：最小生成樹有幾棵？
#
# 網站上說：權重全部不一樣時，最小生成樹只有一棵；權重有重複時，可能有好幾棵，但總權重都一樣。用暴力法數數看。

# %%
def count_msts(n, edges):
    best = mst_weight_brute(n, edges)
    return sum(1 for chosen in combinations(edges, n - 1)
               if connects_all(n, chosen) and sum(w for _, _, w in chosen) == best)


rng = random.Random(21)
for label, weights in (("權重全部不一樣", lambda m: rng.sample(range(1, 50), m)),
                       ("權重只有 1 和 2", lambda m: [rng.randint(1, 2) for _ in range(m)])):
    counts = []
    for _ in range(6):
        pairs = [(u, v) for u in range(5) for v in range(u + 1, 5)]   # 5 個點的完全圖，10 條邊
        edges = [(u, v, w) for (u, v), w in zip(pairs, weights(len(pairs)))]
        counts.append(count_msts(5, edges))
    print(f"{label}：6 張圖的最小生成樹各有 {counts} 棵")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[1584. Min Cost to Connect All Points](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1584_min_cost_to_connect_all_points.py)
# - CPE 題目：[UVa 10034 Freckles 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10034_freckles.py)
# - 下一本筆記本是 `ch22-shortest-paths.ipynb`：從一個起點出發，到每個地方最短要走多遠。
