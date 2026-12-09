# %% [markdown]
# # 近似演算法（Approximation Algorithms）
#
# 搭配網站文章：[近似演算法](https://algorithm.sectools.tw/topics/approximation/)
#
# 1. 頂點覆蓋的 2-近似（練習），和暴力找到的最佳答案比一比
# 2. 度量 TSP：最小生成樹 + 前序走訪（練習）
# 3. 集合覆蓋的貪婪法（練習）
# 4. 小實驗：隨機的 MAX-3-SAT、線性規劃取整、子集合加總的 FPTAS
# 5. 挑戰：最短的超字串（LeetCode 943 題型），精確解與貪婪近似
#
# 每一個近似演算法，我們都會拿它和「暴力找到的最佳答案」放在一起比，親眼確認保證真的成立。

# %% [include] _check.py

# %%
import itertools
import math

# %% [markdown]
# ## 1. 頂點覆蓋：兩個端點都收下
#
# 每次撿一條還沒被蓋住的邊 `(u, v)`，把 `u` 和 `v` 都放進答案，再把碰到它們的邊都劃掉。
# 「任選」就照 `edges` 的順序：每次撿目前清單裡的第一條。回傳一個 `set`。

# %% site
def approx_vertex_cover(edges):
    """頂點覆蓋的 2-近似：回傳一組點（set），保證不超過最佳答案的 2 倍。"""
    ### BEGIN SOLUTION
    cover = set()
    remaining = list(edges)                  # 還沒被蓋住的邊
    while remaining:
        u, v = remaining[0]                  # 任選一條邊
        cover.update((u, v))                 # 兩個端點都收下
        remaining = [(a, b) for a, b in remaining
                     if a not in cover and b not in cover]
    return cover
    ### END SOLUTION

# %%
def min_vertex_cover_size(n, edges):
    """暴力：從小到大試每一種大小，找最小的頂點覆蓋。只能用在很小的圖上。"""
    for size in range(n + 1):
        for group in itertools.combinations(range(n), size):
            s = set(group)
            if all(u in s or v in s for u, v in edges):
                return size
    return n


def cover_report(n, edges):
    """回傳 (是不是合法的覆蓋, 有沒有超過最佳的 2 倍)。"""
    c = approx_vertex_cover(edges)
    valid = all(u in c or v in c for u, v in edges)
    return (valid, len(c) <= 2 * min_vertex_cover_size(n, edges))


def make_graph(rng):
    n = rng.randint(1, 8)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.35]
    rng.shuffle(edges)                       # 打亂順序，等於換一種「任選」
    return (n, edges)


STAR = [(0, k) for k in range(1, 6)]         # 中心 0 連到 1～5
PAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]     # 四條互不相連的邊
check(approx_vertex_cover, [
    ((STAR,), {0, 1}),                       # 最佳是 {0}，剛好 2 倍
    ((PAIRS,), set(range(8))),               # 最佳是 4 個點，剛好 2 倍
    (([],), set()),
    (([(0, 1), (1, 2), (2, 3)],), {0, 1, 2, 3}),
])
check(cover_report, random_cases(make_graph, lambda n, edges: (True, True)))

# %% [markdown]
# 小實驗：在很多隨機的圖上，近似答案通常比最佳答案大多少？

# %%
try:
    rng = random.Random(35)
    ratios = []
    for _ in range(300):
        n, edges = make_graph(rng)
        if edges:
            ratios.append(len(approx_vertex_cover(edges)) / min_vertex_cover_size(n, edges))
    print(f"平均比值 {sum(ratios) / len(ratios):.2f}，最差 {max(ratios):.2f}，保證的上限是 2")
except NotImplementedError:
    print("✏️ 先完成上面的 approx_vertex_cover，再回來執行這一格。")

# %% [markdown]
# ## 2. 度量 TSP：沿著最小生成樹走
#
# 下面先給你第 21 章的 Prim 演算法：從 0 號地點長出最小生成樹，回傳每個地點在樹上的父親（0 號的父親是 −1）。
# 請完成 `approx_tsp`：把每個點的孩子依編號由小到大排好，做前序走訪，最後回到 0。
# 回傳的旅程像 `[0, 3, 1, 2, 0]` 這樣，頭尾都是 0。

# %%
def prim_mst(dist):
    """dist[i][j] 是兩地距離。回傳 parent，parent[v] 是 v 在最小生成樹上的父親。"""
    n = len(dist)
    best, parent, done = [math.inf] * n, [-1] * n, [False] * n
    best[0] = 0
    for _ in range(n):
        u = min((v for v in range(n) if not done[v]), key=lambda v: best[v])
        done[u] = True
        for v in range(n):
            if not done[v] and dist[u][v] < best[v]:
                best[v], parent[v] = dist[u][v], u
    return parent

# %% site
def approx_tsp(dist):
    """度量 TSP 的 2-近似：最小生成樹的前序走訪，最後回到起點。"""
    ### BEGIN SOLUTION
    parent = prim_mst(dist)                  # 從 0 號地點長出 MST
    n = len(dist)
    children = [[] for _ in range(n)]
    for v in range(1, n):
        children[parent[v]].append(v)        # 依編號由小到大加入
    order = []

    def preorder(u):
        order.append(u)                      # 第一次拜訪就記下來
        for c in children[u]:
            preorder(c)

    preorder(0)
    return order + [0]                       # 照站序走，最後回到起點
    ### END SOLUTION

# %%
def tour_length(dist, tour):
    return sum(dist[a][b] for a, b in zip(tour, tour[1:]))


def best_tour_length(dist):
    n = len(dist)
    return min(tour_length(dist, (0,) + p + (0,)) for p in itertools.permutations(range(1, n)))


def distances(points):
    return [[math.dist(p, q) for q in points] for p in points]


def tsp_report(points):
    """回傳 (是不是一條合法的旅程, 長度有沒有超過最佳的 2 倍)。"""
    dist = distances(points)
    tour = approx_tsp(dist)
    valid = tour[0] == tour[-1] == 0 and sorted(tour[:-1]) == list(range(len(points)))
    return (valid, tour_length(dist, tour) <= 2 * best_tour_length(dist) + 1e-9)


SQUARE = [(0, 0), (4, 0), (4, 3), (0, 3), (2, 6)]
check(approx_tsp, [
    ((distances(SQUARE),), [0, 3, 4, 2, 1, 0]),
    ((distances([(0, 0), (5, 5)]),), [0, 1, 0]),
    ((distances([(0, 0)]),), [0, 0]),
    ((distances([(0, 0), (1, 0), (2, 0), (3, 0)]),), [0, 1, 2, 3, 0]),
])
check(tsp_report, random_cases(
    lambda rng: ([(rng.randint(0, 50), rng.randint(0, 50)) for _ in range(rng.randint(2, 7))],),
    lambda pts: (True, True),
))

# %% [markdown]
# 小實驗：MST 的長度、近似旅程、最佳旅程三者的關係是 MST ≤ 最佳 ≤ 近似 ≤ 2 × MST。

# %%
try:
    rng = random.Random(2026)
    for trial in range(5):
        pts = [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(8)]
        dist = distances(pts)
        parent = prim_mst(dist)
        mst = sum(dist[v][parent[v]] for v in range(1, len(pts)))
        approx = tour_length(dist, approx_tsp(dist))
        opt = best_tour_length(dist)
        print(f"MST {mst:6.1f} ≤ 最佳 {opt:6.1f} ≤ 近似 {approx:6.1f} ≤ 2·MST {2 * mst:6.1f}   比值 {approx / opt:.2f}")
except NotImplementedError:
    print("✏️ 先完成上面的 approx_tsp，再回來執行這一格。")

# %% [markdown]
# ## 3. 集合覆蓋：每次挑最划算的
#
# `sets` 是一串 Python 的 `set`。每一輪挑「和還沒被蓋住的元素交集最大」的集合，
# **同樣大時挑編號最小的**，直到全部蓋住。回傳挑中的編號（依挑選的順序）。可以假設一定蓋得滿。

# %% site
def greedy_set_cover(universe, sets):
    """集合覆蓋的貪婪法：每次挑能新蓋住最多元素的集合。"""
    ### BEGIN SOLUTION
    uncovered = set(universe)                # 還沒被蓋住的元素
    chosen = []
    while uncovered:
        best = max(range(len(sets)),
                   key=lambda i: len(sets[i] & uncovered))   # 同分時 max 會留下第一個
        chosen.append(best)
        uncovered -= sets[best]
    return chosen
    ### END SOLUTION

# %%
def greedy_reference(universe, sets):
    uncovered, chosen = set(universe), []
    while uncovered:
        gains = [len(s & uncovered) for s in sets]
        best = gains.index(max(gains))
        chosen.append(best)
        uncovered -= sets[best]
    return chosen


def make_set_cover(rng):
    n = rng.randint(1, 8)
    sets = [set(rng.sample(range(1, n + 1), rng.randint(1, n))) for _ in range(rng.randint(1, 6))]
    for x in range(1, n + 1):                # 確保每個元素至少屬於一個集合
        if not any(x in s for s in sets):
            rng.choice(sets).add(x)
    return (set(range(1, n + 1)), sets)


TRAP = [{1, 2, 3}, {4, 5, 6}, {1, 2, 4, 5}, {2, 3}, {5, 6}]
check(greedy_set_cover, [
    ((range(1, 7), TRAP), [2, 0, 1]),        # 最佳只要 [0, 1]，貪婪法多用了一個
    (({1, 2, 3}, [{1}, {2}, {3}, {1, 2, 3}]), [3]),
    (({1, 2}, [{1}, {2}]), [0, 1]),
    ((set(), [{1}]), []),
])
check(greedy_set_cover, random_cases(make_set_cover, greedy_reference))

# %% [markdown]
# 小實驗：貪婪法的集合數，和最佳答案、以及 H(s) 的保證比起來如何？（s 是最大集合的大小）

# %%
def min_set_cover_size(universe, sets):
    for k in range(len(sets) + 1):
        for group in itertools.combinations(sets, k):
            if set().union(*group) >= set(universe):
                return k
    return len(sets)


def bigger_set_cover(rng, n=10, m=8):
    sets = [set(rng.sample(range(1, n + 1), rng.randint(2, 5))) for _ in range(m)]
    for x in range(1, n + 1):
        if not any(x in s for s in sets):
            rng.choice(sets).add(x)
    return set(range(1, n + 1)), sets


try:
    rng = random.Random(7)
    worse, worst = 0, 1.0
    examples = [(set(range(1, 7)), TRAP)] + [bigger_set_cover(rng) for _ in range(300)]
    for universe, sets in examples:
        g, opt = len(greedy_set_cover(universe, sets)), min_set_cover_size(universe, sets)
        h = sum(1 / k for k in range(1, max(len(s) for s in sets) + 1))
        assert g <= h * opt + 1e-9               # 保證一定成立
        worse += g > opt
        worst = max(worst, g / opt)
    print(f"{len(examples)} 個例子裡，貪婪法有 {worse} 次比最佳多用了集合，最差是最佳的 {worst:.2f} 倍；")
    print("每一個都沒有超過 H(s) 的保證。")
except NotImplementedError:
    print("✏️ 先完成上面的 greedy_set_cover，再回來執行這一格。")

# %% [markdown]
# ## 4. 三個小實驗（程式都寫好了，直接執行就好）
#
# ### 4-1 隨機的 MAX-3-SAT
#
# 每個變數擲一次硬幣。每個子句（三個不同變數）成立的機率是 7/8，所以平均會有 7m/8 個子句成立。

# %%
def count_satisfied(clauses, values):
    return sum(any(values[abs(x)] == (x > 0) for x in c) for c in clauses)


rng = random.Random(8)
n, m = 12, 100
clauses = [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), 3)] for _ in range(m)]
results = []
for _ in range(3000):
    values = {v: rng.random() < 0.5 for v in range(1, n + 1)}
    results.append(count_satisfied(clauses, values))
best = max(count_satisfied(clauses, dict(zip(range(1, n + 1), bits)))
           for bits in itertools.product([False, True], repeat=n))
print(f"隨機設定平均滿足 {sum(results) / len(results):.1f} 個子句（7m/8 = {7 * m / 8}），最佳是 {best} 個")

# %% [markdown]
# ### 4-2 線性規劃取整（加權頂點覆蓋）
#
# 頂點覆蓋的線性規劃有一個特別的性質：一定有一組最佳解，每個 xᵥ 都只是 0、½ 或 1。
# 所以在小圖上，我們可以把 3ⁿ 種「半整數」解全部試一遍，當作解線性規劃；再把 xᵥ ≥ ½ 的點選起來。

# %%
def lp_vertex_cover(n, edges, w):
    best, best_x = math.inf, None
    for x in itertools.product([0, 0.5, 1], repeat=n):
        if all(x[u] + x[v] >= 1 for u, v in edges):
            cost = sum(w[v] * x[v] for v in range(n))
            if cost < best:
                best, best_x = cost, x
    return best, best_x


def weighted_opt(n, edges, w):
    return min(sum(w[v] for v in range(n) if mask >> v & 1)
               for mask in range(1 << n)
               if all(mask >> u & 1 or mask >> v & 1 for u, v in edges))


rng = random.Random(3)
for trial in range(5):
    n = 6
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.45]
    w = [rng.randint(1, 9) for _ in range(n)]
    lp, x = lp_vertex_cover(n, edges, w)
    rounded = sum(w[v] for v in range(n) if x[v] >= 0.5)
    opt = weighted_opt(n, edges, w)
    print(f"線性規劃下限 {lp:5.1f} ≤ 最佳 {opt:3} ≤ 取整 {rounded:3} ≤ 2 × 下限 {2 * lp:5.1f}")

# %% [markdown]
# ### 4-3 子集合加總的 FPTAS
#
# 修剪（trim）讓清單一直保持很短；ε 越小越準，但清單會變長。

# %%
def trim(sums, delta):
    kept = [sums[0]]
    for y in sums[1:]:
        if y > kept[-1] * (1 + delta):       # 和上一個留下來的差得夠多才留下
            kept.append(y)
    return kept


def approx_subset_sum(nums, target, eps):
    delta, sums, longest = eps / (2 * len(nums)), [0], 1
    for x in nums:
        merged = sorted(set(sums + [s + x for s in sums]))
        sums = [s for s in trim(merged, delta) if s <= target]
        longest = max(longest, len(sums))
    return max(sums), longest


def exact_subset_sum(nums, target):
    sums = {0}
    for x in nums:
        sums |= {s + x for s in sums if s + x <= target}
    return max(sums), len(sums)


rng = random.Random(11)
nums = [rng.randint(1000, 9999) for _ in range(18)]
target = sum(nums) // 3
exact, size = exact_subset_sum(nums, target)
print(f"精確答案 {exact}，精確清單最長有 {size:,} 個總和")
for eps in [0.5, 0.1, 0.01]:
    value, longest = approx_subset_sum(nums, target, eps)
    print(f"ε = {eps:<4}：近似答案 {value}（相差 {(exact - value) / exact:.3%}），清單最長只有 {longest} 個")

# %% [markdown]
# ## 5. 挑戰：最短的超字串
#
# 給幾個字串（沒有任何一個是另一個的子字串），找一個最短的字串，讓每個字串都出現在裡面。
# 這個問題是 NP 困難的；但字串只有十幾個時，可以用位元遮罩的動態規劃精確求解：
# `dp[mask][last]` = 「用過 mask 這些字串、最後一個是 last」時，最短的長度。
# LeetCode [943. Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/) 就是這個題型。
#
# 提示：先算 `overlap[i][j]`：字串 i 的結尾和字串 j 的開頭，最多能重疊幾個字元。接上 j 時，只要多出 `len(words[j]) - overlap[i][j]` 個字元。
# 記得記下「從哪裡來」，最後才能把字串拼回來。

# %%
def shortest_superstring(words):
    """回傳一個包含所有 words、長度最短的字串。"""
    ### BEGIN SOLUTION
    n = len(words)
    overlap = [[0] * n for _ in range(n)]
    for i, a in enumerate(words):
        for j, b in enumerate(words):
            if i != j:
                for k in range(min(len(a), len(b)) - 1, 0, -1):
                    if a.endswith(b[:k]):
                        overlap[i][j] = k
                        break
    full = (1 << n) - 1
    dp = [[math.inf] * n for _ in range(1 << n)]
    back = [[-1] * n for _ in range(1 << n)]
    for i in range(n):
        dp[1 << i][i] = len(words[i])
    for mask in range(1 << n):
        for last in range(n):
            if dp[mask][last] == math.inf:
                continue
            for nxt in range(n):
                if mask >> nxt & 1:
                    continue
                cand = dp[mask][last] + len(words[nxt]) - overlap[last][nxt]
                if cand < dp[mask | 1 << nxt][nxt]:
                    dp[mask | 1 << nxt][nxt] = cand
                    back[mask | 1 << nxt][nxt] = last
    last = min(range(n), key=lambda i: dp[full][i])
    order, mask = [], full
    while last != -1:                        # 沿著 back 走回去，得到拼接順序
        order.append(last)
        mask, last = mask ^ (1 << last), back[mask][last]
    order.reverse()
    result = words[order[0]]
    for a, b in zip(order, order[1:]):
        result += words[b][overlap[a][b]:]
    return result
    ### END SOLUTION

# %%
def merge_in_order(words):
    """照順序把字串接起來，每次盡量重疊。"""
    result = words[0]
    for w in words[1:]:
        k = next(k for k in range(min(len(result), len(w)), -1, -1) if result.endswith(w[:k]))
        result += w[k:]
    return result


def brute_superstring_length(words):
    return min(len(merge_in_order(list(p))) for p in itertools.permutations(words))


def superstring_report(words):
    s = shortest_superstring(words)
    return (all(w in s for w in words), len(s))


def make_words(rng):
    while True:
        words = list({"".join(rng.choice("abc") for _ in range(rng.randint(2, 5))) for _ in range(rng.randint(1, 5))})
        if not any(a != b and a in b for a in words for b in words):
            return (sorted(words),)


check(superstring_report, [
    ((["cat", "atom", "tomb"],), (True, 6)),           # catomb
    ((["ab", "bc", "ca"],), (True, 4)),                 # abca 或 bcab 或 cabc
    ((["xyz"],), (True, 3)),
    ((["ab", "cd"],), (True, 4)),                       # 沒有重疊，直接接起來
])
check(superstring_report, random_cases(make_words, lambda words: (True, brute_superstring_length(words))))

# %% [markdown]
# 字串一多，2ⁿ 的動態規劃也撐不住。常用的近似是**貪婪合併**：每次把重疊最多的兩個字串合併成一個。
# 下面拿它和精確答案比一比（已知它的長度不會超過最佳的 3.5 倍，大家猜測其實不會超過 2 倍）。

# %%
def greedy_superstring(words):
    words = list(words)
    while len(words) > 1:
        best = (-1, 0, 1)
        for i, a in enumerate(words):
            for j, b in enumerate(words):
                if i != j:
                    k = next(k for k in range(min(len(a), len(b)), -1, -1) if a.endswith(b[:k]))
                    best = max(best, (k, -i, -j))
        k, i, j = best[0], -best[1], -best[2]
        merged = words[i] + words[j][k:]
        words = [w for t, w in enumerate(words) if t not in (i, j)] + [merged]
    return words[0]


try:
    rng = random.Random(943)
    worst = 1.0
    for _ in range(200):
        (words,) = make_words(rng)
        worst = max(worst, len(greedy_superstring(words)) / len(shortest_superstring(words)))
    print(f"200 組隨機字串裡，貪婪合併最差是精確答案的 {worst:.2f} 倍")
except NotImplementedError:
    print("✏️ 先完成上面的 shortest_superstring，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[943. Find the Shortest Superstring 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0943_find_the_shortest_superstring.py)
# - 下一本筆記本是 `appA-summations.ipynb`：把這一章用到的調和數、對數估計等求和工具補得更紮實。
