# %% [markdown]
# # NP 完備性（NP-Completeness）
#
# 搭配網站文章：[NP 完備性](https://algorithm.sectools.tw/topics/np-completeness/)
#
# 1. 驗證憑證：子集合加總（示範）、頂點覆蓋與 3-SAT（練習）
# 2. 暴力求解 SAT，親眼看時間怎麼爆炸
# 3. 歸約：把 3-SAT 變成「找團」，並用隨機公式檢查它
# 4. 挑戰：把數字分成 k 組、每組的和都一樣（LeetCode 698 題型）
#
# 這本筆記本裡的公式都用整數表示文字：`3` 代表 x3，`-3` 代表「不是 x3」（¬x3）。
# 一個子句是一個 list，例如 `[1, -2, 3]` 代表 (x1 ∨ ¬x2 ∨ x3)；整個公式是子句的 list。

# %% [include] _check.py

# %% [markdown]
# ## 1. 驗證憑證
#
# NP 問題的精神是「答案是『是』的時候，有一份簡短的證據（憑證），可以很快檢查」。
# 先看一個寫好的例子：子集合加總。問題是「能不能從 `nums` 挑出幾個數字，加起來剛好是 `target`」，
# 憑證就是被挑中的那些位置。驗證者只要確認位置合法、沒有重複，再加一加就好。

# %%
def verify_subset_sum(nums, target, picked):
    """picked 是被挑中的位置（索引）。檢查它是不是一份合格的憑證。"""
    if len(set(picked)) != len(picked):          # 同一個數字不能挑兩次
        return False
    if any(not 0 <= i < len(nums) for i in picked):
        return False
    return sum(nums[i] for i in picked) == target


print(verify_subset_sum([3, 34, 4, 12, 5, 2], 9, [2, 4]))     # 4 + 5 = 9 → True
print(verify_subset_sum([3, 34, 4, 12, 5, 2], 9, [0, 0, 0]))  # 重複挑 → False

# %% [markdown]
# ### ✏️ 練習 1a：驗證頂點覆蓋
#
# 圖有 `n` 個點（編號 0 到 n − 1），`edges` 是一串 `(u, v)`。
# 憑證 `cover` 是一串點。請檢查三件事：點的編號都合法、不重複算的話不超過 `k` 個、每一條邊至少有一個端點在 `cover` 裡。

# %% site
def verify_vertex_cover(n, edges, k, cover):
    """cover 是不是「不超過 k 個點、蓋住每一條邊」的憑證？"""
    ### BEGIN SOLUTION
    chosen = set(cover)
    if any(not 0 <= v < n for v in chosen):
        return False
    if len(chosen) > k:                          # 太大的集合不算數
        return False
    for u, v in edges:
        if u not in chosen and v not in chosen:
            return False                         # 這條邊沒被蓋住
    return True
    ### END SOLUTION

# %%
SAMPLE_EDGES = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]
check(verify_vertex_cover, [
    ((6, SAMPLE_EDGES, 3, [1, 2, 4]), True),
    ((6, SAMPLE_EDGES, 3, [1, 4]), False),            # 邊 (0, 2) 沒被蓋住
    ((6, SAMPLE_EDGES, 3, [0, 1, 2, 3]), False),      # 超過 k
    ((6, SAMPLE_EDGES, 3, [1, 1, 2, 4]), True),       # 重複列出的點只算一次
    ((6, SAMPLE_EDGES, 3, [1, 2, 9]), False),         # 沒有 9 號點
    ((3, [], 0, []), True),                           # 沒有邊：空集合就夠了
])


def make_cover_case(rng):
    n = rng.randint(1, 7)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.4]
    cover = [rng.randrange(n) for _ in range(rng.randint(0, n))]
    return (n, edges, rng.randint(0, n), cover)


def cover_answer(n, edges, k, cover):
    s = set(cover)
    return len(s) <= k and all(u in s or v in s for u, v in edges)


check(verify_vertex_cover, random_cases(make_cover_case, cover_answer))

# %% [markdown]
# ### ✏️ 練習 1b：驗證 3-SAT
#
# `values` 是一個 dict，例如 `{1: True, 2: False, 3: True}`，代表每個變數的真假。
# 請檢查：公式裡出現的每個變數都有給值，而且每一個子句都至少有一個文字為真。
# 文字 `x` 為正數時，它的真假就是 `values[x]`；為負數時，是 `not values[-x]`。

# %% site
def verify_3sat(clauses, values):
    """values 這組真假設定，能不能讓公式的每一個子句都成立？"""
    ### BEGIN SOLUTION
    for clause in clauses:
        ok = False
        for lit in clause:
            var = abs(lit)
            if var not in values:
                return False                     # 少給了變數，憑證不完整
            if values[var] == (lit > 0):         # 這個文字為真
                ok = True
        if not ok:
            return False                         # 這個子句全部為假
    return True
    ### END SOLUTION

# %%
FORMULA = [[1, -2, 3], [-1, 2, 3], [1, 2, -3]]
check(verify_3sat, [
    ((FORMULA, {1: True, 2: True, 3: True}), True),
    ((FORMULA, {1: False, 2: True, 3: False}), False),    # 第三個子句全部為假
    ((FORMULA, {1: True, 2: False}), False),               # 少了 x3
    (([], {}), True),                                      # 沒有子句：空的 AND 是真
    (([[2]], {2: True}), True),
    (([[-2]], {2: True}), False),
])


def make_sat_values(rng):
    n = rng.randint(1, 4)
    clauses = [[rng.choice([1, -1]) * rng.randint(1, n) for _ in range(rng.randint(1, 3))]
               for _ in range(rng.randint(1, 5))]
    return (clauses, {v: rng.random() < 0.5 for v in range(1, n + 1)})


check(verify_3sat, random_cases(
    make_sat_values,
    lambda clauses, values: all(any(values[abs(x)] == (x > 0) for x in c) for c in clauses),
))

# %% [markdown]
# ## 2. 暴力求解：時間怎麼爆炸
#
# 驗證很快，那「找出答案」呢？最直接的方法是把 2ⁿ 種真假設定全部試一遍。
#
# ### ✏️ 練習 2：`brute_force_sat`
#
# 回傳一組能滿足公式的 `values`（dict，變數 1 到 n 都要有值），找不到就回傳 `None`。
# 提示：`itertools.product([False, True], repeat=n)` 可以列出所有組合。

# %%
import itertools
import time

# %% site
def brute_force_sat(clauses, n):
    """試遍 2ⁿ 種設定，回傳一組滿足公式的 values；沒有的話回傳 None。"""
    ### BEGIN SOLUTION
    for bits in itertools.product([False, True], repeat=n):
        values = {v: bits[v - 1] for v in range(1, n + 1)}
        if all(any(values[abs(x)] == (x > 0) for x in c) for c in clauses):
            return values
    return None
    ### END SOLUTION

# %%
def _satisfied(clauses, values):
    return all(any(values.get(abs(x)) == (x > 0) for x in c) for c in clauses)


def _is_satisfiable(clauses, n):
    return any(_satisfied(clauses, dict(zip(range(1, n + 1), bits)))
               for bits in itertools.product([False, True], repeat=n))


def sat_answer_kind(clauses, n):
    """包一層：回傳「找不到」或「找到，而且是對的」。"""
    values = brute_force_sat(clauses, n)
    if values is None:
        return "無法滿足"
    if set(values) != set(range(1, n + 1)):
        return "變數沒有給齊"
    return "找到了" if _satisfied(clauses, values) else "給的設定不對"


def make_formula(rng):
    n = rng.randint(1, 5)
    width = min(3, n)
    clauses = [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), width)]
               for _ in range(rng.randint(1, 9))]
    return (clauses, n)


check(sat_answer_kind, [
    ((FORMULA, 3), "找到了"),
    (([[1], [-1]], 1), "無法滿足"),
    (([[1, 2], [1, -2], [-1, 2], [-1, -2]], 2), "無法滿足"),
    (([], 2), "找到了"),
])
check(sat_answer_kind, random_cases(make_formula, lambda c, n: "找到了" if _is_satisfiable(c, n) else "無法滿足"))

# %% [markdown]
# ### 小實驗：驗證 vs. 求解
#
# 我們故意產生「子句很多、多半無法滿足」的隨機公式，這時暴力法得把 2ⁿ 種設定全部試完。
# 變數每多 2 個，時間大約變成 4 倍；驗證一組設定卻只要看一遍公式。

# %%
def hard_formula(n, rng):
    return [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), 3)] for _ in range(6 * n)]


try:
    rng = random.Random(34)
    rows = []
    for n in [8, 10, 12, 14]:
        clauses = hard_formula(n, rng)
        start = time.perf_counter()
        values = brute_force_sat(clauses, n)
        solve = time.perf_counter() - start
        start = time.perf_counter()
        _satisfied(clauses, {v: True for v in range(1, n + 1)})
        verify = time.perf_counter() - start
        rows.append(f"{n:>6} {2 ** n:>10,} {solve * 1000:>8.1f}ms {verify * 1000:>8.3f}ms")
    print(f"{'變數 n':>6} {'設定數 2ⁿ':>10} {'暴力求解':>10} {'驗證一次':>10}")
    print("\n".join(rows))
    print("照這個速度，n = 60 的公式要試 2⁶⁰ ≈ 10¹⁸ 種設定，一台電腦跑上幾萬年也試不完。")
except NotImplementedError:
    print("✏️ 先完成上面的 brute_force_sat，再回來執行這一格。")

# %% [markdown]
# ## 3. 歸約：3-SAT → 團
#
# 網站上的圖解把公式變成一張圖：每個文字是一個點（同一個子句的點算同一組），
# 不同組、而且不互相矛盾的兩個點之間連一條邊。公式可以被滿足，若且唯若圖裡有大小為 k（子句數）的團。
#
# ### ✏️ 練習 3：`sat_to_clique`
#
# 回傳 `(nodes, edges, k)`：`nodes[t] = (第幾組, 文字)`，`edges` 是 `(a, b)` 的集合（`a < b`，都是 nodes 的編號），`k` 是子句數。

# %% site
def sat_to_clique(clauses):
    """把 3-CNF 公式翻譯成「找 k-團」的題目。"""
    ### BEGIN SOLUTION
    nodes = []                                   # (第幾組, 文字)
    for i, clause in enumerate(clauses):
        for lit in clause:
            nodes.append((i, lit))               # 每個文字一個點
    edges = set()
    for a in range(len(nodes)):
        for b in range(a + 1, len(nodes)):
            (i, x), (j, y) = nodes[a], nodes[b]
            if i != j and x != -y:               # 不同組、不矛盾
                edges.add((a, b))
    return nodes, edges, len(clauses)
    ### END SOLUTION

# %%
def has_clique(n_nodes, edges, k):
    """暴力找有沒有大小 k 的團（只用來檢查，所以慢一點沒關係）。"""
    return any(all((a, b) in edges for a, b in itertools.combinations(group, 2))
               for group in itertools.combinations(range(n_nodes), k))


def reduction_shape(clauses):
    nodes, edges, k = sat_to_clique(clauses)
    return (len(nodes), len(edges), k)


def reduction_agrees(clauses, n):
    """兩邊的答案一致嗎？「公式可滿足」⇔「圖有 k-團」。"""
    nodes, edges, k = sat_to_clique(clauses)
    return has_clique(len(nodes), set(edges), k) == _is_satisfiable(clauses, n)


check(reduction_shape, [
    ((FORMULA,), (9, 21, 3)),
    (([[1], [-1]],), (2, 0, 2)),
    (([[1, 2], [1, -2], [-1, 2], [-1, -2]],), (8, 16, 4)),
])
cases = random_cases(make_formula, lambda c, n: True, count=150)
print("隨機公式裡，無法滿足的有", sum(not _is_satisfiable(c, n) for (c, n), _ in cases), "個")
check(reduction_agrees, cases)

# %% [markdown]
# 有了團，也能反過來拿到真假設定：讓團裡的每個文字都為真就好。
# 這段是寫好的示範，完成練習 3 之後就可以執行。

# %%
def clique_to_values(nodes, group, n):
    values = {v: True for v in range(1, n + 1)}       # 沒出現的變數隨便設
    for t in group:
        lit = nodes[t][1]
        values[abs(lit)] = lit > 0
    return values


try:
    nodes, edges, k = sat_to_clique(FORMULA)
    group = next(g for g in itertools.combinations(range(len(nodes)), k)
                 if all((a, b) in edges for a, b in itertools.combinations(g, 2)))
    values = clique_to_values(nodes, group, 3)
    print("找到的團：", [nodes[t] for t in group])
    print("對應的設定：", values, "→ 公式成立嗎？", _satisfied(FORMULA, values))
except NotImplementedError:
    print("✏️ 先完成上面的 sat_to_clique，再回來執行這一格。")

# %% [markdown]
# ## 4. 挑戰：分成 k 組、每組的和一樣
#
# 給一串正整數 `nums` 和 `k`，問能不能把所有數字分成 k 組，每組的和都相等。
# 它是子集合加總的親戚，一般情況下是 NP 完備的；但數字個數很少（大約 16 個以內）時，
# 可以用位元遮罩的動態規劃在 O(n · 2ⁿ) 內解決。LeetCode [698. Partition to K Equal Sum Subsets](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/) 就是這個題型。
#
# 提示：每組的目標是 `total // k`。用一個長度 2ⁿ 的陣列 `fill[mask]` 記錄「用掉 mask 這些數字之後，
# 目前這一組已經裝了多少」（裝滿就歸零、開始下一組），做不到的狀態記成 −1。

# %%
def can_partition_k(nums, k):
    """能不能把 nums 分成 k 組，每組的和都一樣？"""
    ### BEGIN SOLUTION
    total = sum(nums)
    if k <= 0 or total % k:
        return False
    side = total // k
    if any(x > side for x in nums):
        return False
    n = len(nums)
    fill = [-1] * (1 << n)
    fill[0] = 0
    for mask in range(1 << n):
        if fill[mask] < 0:
            continue
        for i in range(n):
            nxt = mask | (1 << i)
            if nxt != mask and fill[nxt] < 0 and fill[mask] + nums[i] <= side:
                fill[nxt] = (fill[mask] + nums[i]) % side   # 裝滿就開始下一組
    return fill[(1 << n) - 1] == 0
    ### END SOLUTION

# %%
def partition_brute(nums, k):
    """把每個數字分給 k 組之一，試遍 kⁿ 種分法。"""
    if k <= 0:
        return False
    for owner in itertools.product(range(k), repeat=len(nums)):
        sums = [0] * k
        for x, o in zip(nums, owner):
            sums[o] += x
        if len(set(sums)) == 1:
            return True
    return False


check(can_partition_k, [
    (([4, 3, 2, 3, 5, 2, 1], 4), True),     # 5、1+4、2+3、2+3
    (([1, 2, 3, 4], 3), False),             # 總和 10 不能被 3 整除
    (([2, 2, 2, 2, 3, 3], 2), True),
    (([4, 4, 4, 3, 5], 4), False),         # 每組要湊 5，可是 4 找不到 1 來配
    (([7], 1), True),
    (([1, 1, 1, 1], 4), True),
])
check(can_partition_k, random_cases(
    lambda rng: ([rng.randint(1, 6) for _ in range(rng.randint(1, 6))], rng.randint(1, 4)),
    partition_brute,
))

# %% [markdown]
# ## 接下來
#
# - LeetCode：[698. Partition to K Equal Sum Subsets 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0698_partition_to_k_equal_sum_subsets.py)
# - 下一本筆記本是 `ch35-approximation.ipynb`：不要求最好，只要「保證夠好」的近似演算法。
