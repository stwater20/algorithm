# %% [markdown]
# # 中位數與順序統計量（Medians and Order Statistics）
#
# 搭配網站文章：[中位數與順序統計量](https://algorithm.sectools.tw/sorting/order-statistics/)
#
# 1. 自己寫 `min_max`：同時找最小值和最大值，比較次數不超過 3⌊n/2⌋
# 2. 自己寫 `quickselect`：隨機基準點，平均 O(n)
# 3. 自己寫 `mom_select`：中位數的中位數，最壞也是 O(n)
# 4. 挑戰：離原點最近的 k 個點（LeetCode 973 題型）
# 5. 小實驗：三種方法各比較了幾次？

# %% [include] _check.py

# %% [markdown]
# ## 1. 同時找最小值和最大值
#
# 為了數出你的程式比較了幾次，測試會把每個數字包進一個 `Counted` 物件：它用起來和數字一樣（可以用 `<`、`>`、`min`、`max`），
# 但每比較一次都會被記下來。請讓比較次數不超過 3⌊n/2⌋。
#
# 提示：兩個兩個一組。先讓這一對自己比一次，小的只和目前最小比，大的只和目前最大比。
# n 是奇數時，第一個數字同時當目前最小和目前最大；n 是偶數時，先比較前兩個。

# %%
class Counted:
    """包一層的數字：每次用 <、>、<=、>= 比較，都會被記錄下來。"""
    comparisons = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        Counted.comparisons += 1
        return self.v < other.v

    def __gt__(self, other):
        Counted.comparisons += 1
        return self.v > other.v

    def __le__(self, other):
        Counted.comparisons += 1
        return self.v <= other.v

    def __ge__(self, other):
        Counted.comparisons += 1
        return self.v >= other.v

    def __repr__(self):
        return repr(self.v)

# %% site
def min_max(a):
    """回傳 (最小值, 最大值)。a 至少有一個元素。比較次數不超過 3 * (len(a) // 2)。"""
    ### BEGIN SOLUTION
    n = len(a)
    if n % 2 == 1:                          # 奇數個：第一個同時當最小和最大
        mn = mx = a[0]
        start = 1
    else:                                   # 偶數個：先比較前兩個
        mn, mx = a[0], a[1]
        if mx < mn:
            mn, mx = mx, mn
        start = 2
    for i in range(start, n - 1, 2):        # 兩個兩個一組
        s, b = a[i], a[i + 1]
        if b < s:                           # 這一對自己先比一次
            s, b = b, s
        if s < mn:                          # 小的只需要挑戰目前最小
            mn = s
        if b > mx:                          # 大的只需要挑戰目前最大
            mx = b
    return mn, mx
    ### END SOLUTION

# %%
def min_max_check(values):
    """回傳 (最小值, 最大值, 比較次數有沒有在 3⌊n/2⌋ 以內)。"""
    Counted.comparisons = 0
    mn, mx = min_max([Counted(v) for v in values])
    return (mn.v, mx.v, Counted.comparisons <= 3 * (len(values) // 2))


check(min_max_check, [
    (([5],), (5, 5, True)),
    (([8, 3],), (3, 8, True)),
    (([31, 7, 58, 22, 90, 14, 66, 3, 45],), (3, 90, True)),
    (([31, 7, 58, 22, 90, 14, 66, 3, 45, 72],), (3, 90, True)),
    (([4, 4, 4, 4],), (4, 4, True)),
], name="min_max")
check(min_max_check, random_cases(
    lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(1, 40))],),
    lambda v: (min(v), max(v), True),
), name="min_max")

# %% [markdown]
# ## 2. 自己寫 `quickselect`
#
# 回傳排好之後**位置 k**（從 0 開始）的數字，不要修改傳進來的 `a`。用迴圈寫，不要遞迴：
# 每一輪隨機挑一個基準點分割，基準點落在 k 就回傳；在 k 的左邊就只看右邊，反之只看左邊。
#
# 小提醒：資料裡可能有大量重複的數字。用三向分割（比基準點小、等於、大）會最穩：
# k 落在「等於」那一群時，答案就是基準點。

# %% site
def quickselect(a, k):
    """回傳 a 排好之後位置 k 的數字（k 從 0 開始），平均 O(n)。"""
    ### BEGIN SOLUTION
    a = list(a)
    lo, hi = 0, len(a) - 1                  # 答案一定在 a[lo..hi] 裡
    while True:
        pivot = a[random.randint(lo, hi)]
        lt, i, gt = lo, lo, hi              # 三向分割：< pivot | == pivot | > pivot
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1                     # 答案在比較小的那一群
        elif k > gt:
            lo = gt + 1                     # 答案在比較大的那一群
        else:
            return pivot                    # 落在「等於」那一群
    ### END SOLUTION

# %%
check(quickselect, [
    (([7], 0), 7),
    (([9, 4, 7, 1, 8, 2], 2), 4),
    (([9, 4, 7, 1, 8, 2], 0), 1),
    (([9, 4, 7, 1, 8, 2], 5), 9),
    (([5, 5, 5, 5, 5], 3), 5),
    (([3, 1, 3, 1, 3], 1), 1),
])
check(quickselect, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 20) for _ in range(rng.randint(1, 40))]),
    lambda a, k: sorted(a)[k],
))
try:
    many = [7] * 100000                     # 全部一樣：兩路分割會變成 O(n²)，三向分割一輪就結束
    print("十萬個一樣的數字，中位數是", quickselect(many, 50000))
except NotImplementedError:
    print("✏️ 先完成上面的 quickselect，再回來執行這一格。")

# %% [markdown]
# ## 3. 自己寫 `mom_select`：中位數的中位數
#
# 步驟：
# 1. 只剩 5 個以下時，直接排好回答。
# 2. 每 5 個一組，把每組排好，取出每組的中位數（不滿 5 個的組取 `(len - 1) // 2` 位置的那個）。
# 3. 對這些中位數**遞迴呼叫 `mom_select`**，找出它們的中位數 `x`。
# 4. 用 `x` 把資料分成比 `x` 小、等於 `x`、比 `x` 大三群，看 k 落在哪一群，只對那一群遞迴（或直接回傳 `x`）。

# %% site
def mom_select(a, k):
    """回傳 a 排好之後位置 k 的數字（k 從 0 開始），最壞情況 O(n)。"""
    ### BEGIN SOLUTION
    if len(a) <= 5:
        return sorted(a)[k]
    groups = [sorted(a[i:i + 5]) for i in range(0, len(a), 5)]
    medians = [g[(len(g) - 1) // 2] for g in groups]
    x = mom_select(medians, (len(medians) - 1) // 2)      # 中位數的中位數
    less = [v for v in a if v < x]
    greater = [v for v in a if v > x]
    equal = len(a) - len(less) - len(greater)
    if k < len(less):
        return mom_select(less, k)
    if k < len(less) + equal:
        return x
    return mom_select(greater, k - len(less) - equal)
    ### END SOLUTION

# %%
check(mom_select, [
    (([7], 0), 7),
    (([9, 4, 7, 1, 8, 2], 2), 4),
    ((list(range(100, 0, -1)), 49), 50),
    (([2] * 30 + [1] * 30, 29), 1),
    (([2] * 30 + [1] * 30, 30), 2),
])
check(mom_select, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 50) for _ in range(rng.randint(1, 80))]),
    lambda a, k: sorted(a)[k],
))

# %% [markdown]
# ## 4. 挑戰：離原點最近的 k 個點
#
# 給你平面上的一些點 `[x, y]` 和整數 `k`，回傳離原點 (0, 0) 最近的 `k` 個點（順序不限）。
# 這是 LeetCode [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) 的題型。
#
# 提示：不需要排序。以「距離的平方 x² + y²」為準做 quickselect，讓前 k 個位置剛好是最近的 k 個點，平均 O(n)。
# 距離一樣的點，選哪一個都可以，測試會接受任何一種正確的答案。

# %%
def k_closest(points, k):
    """回傳離原點最近的 k 個點（1 ≤ k ≤ len(points)），順序不限。"""
    ### BEGIN SOLUTION
    pts = list(points)
    dist = lambda p: p[0] * p[0] + p[1] * p[1]
    lo, hi, target = 0, len(pts) - 1, k - 1  # 讓位置 0..k-1 剛好是最近的 k 個
    while lo < hi:
        r = random.randint(lo, hi)
        pts[r], pts[hi] = pts[hi], pts[r]
        pivot, i = dist(pts[hi]), lo
        for j in range(lo, hi):
            if dist(pts[j]) < pivot:
                pts[i], pts[j] = pts[j], pts[i]
                i += 1
        pts[i], pts[hi] = pts[hi], pts[i]
        if i == target:
            break
        if i < target:
            lo = i + 1
        else:
            hi = i - 1
    return pts[:k]
    ### END SOLUTION

# %%
from collections import Counter


def k_closest_ok(points, k):
    """檢查答案：剛好 k 個、都來自原本的點，而且選進來的都不比沒選的遠。"""
    got = k_closest([list(p) for p in points], k)
    if got is None or len(got) != k:
        return False
    d = lambda p: p[0] * p[0] + p[1] * p[1]
    chosen, everything = Counter(map(tuple, got)), Counter(map(tuple, points))
    if chosen - everything:
        return False
    rest = list((everything - chosen).elements())
    return max(map(d, got)) <= min(map(d, rest), default=float("inf"))


check(k_closest_ok, [
    (([[1, 3], [-2, 2]], 1), True),
    (([[3, 3], [5, -1], [-2, 4]], 2), True),
    (([[0, 1], [1, 0], [0, -1]], 3), True),
    (([[2, 2], [2, 2], [1, 1]], 2), True),
], name="k_closest")
check(k_closest_ok, random_cases(
    lambda rng: (lambda pts: (pts, rng.randint(1, len(pts))))([[rng.randint(-6, 6), rng.randint(-6, 6)] for _ in range(rng.randint(1, 25))]),
    lambda pts, k: True,
), name="k_closest")

# %% [markdown]
# ## 5. 小實驗：三種方法各比較了幾次？
#
# 用 `Counted` 數一數：在 n 個不同的數字裡找中位數，`quickselect`、`mom_select` 和「先排序」各比較了幾次。

# %%
def comparisons_for(func, values):
    Counted.comparisons = 0
    func([Counted(v) for v in values])
    return Counted.comparisons


ROUNDS = 3                                  # 每個 n 換 3 組資料，取平均，減少運氣的影響
for n in [1000, 10000, 50000]:
    samples = [random.sample(range(10 * n), n) for _ in range(ROUNDS)]
    mid = (n - 1) // 2
    row = [f"n = {n:>6}"]
    for label, func in [("quickselect", lambda a: quickselect(a, mid)),
                        ("mom_select", lambda a: mom_select(a, mid)),
                        ("先排序", lambda a: sorted(a)[mid])]:
        try:
            c = sum(comparisons_for(func, values) for values in samples) / ROUNDS
            row.append(f"{label} {c / n:5.1f} n")
        except NotImplementedError:
            row.append(f"{label}（尚未完成）")
    print("　".join(row))

# %% [markdown]
# 兩種選擇演算法的「比較次數 ÷ n」大致停在某個常數附近，不會跟著 n 一直變大，這就是線性時間；先排序的那一欄則會跟著 log n 慢慢變大。
# quickselect 靠運氣，每次執行的數字會跳動一些；`mom_select` 的常數通常比較大，它換來的是「最壞情況也線性」的保證。
# 偶爾 `mom_select` 會特別少，那是因為中位數的中位數剛好就是答案，提早結束了。
# （這裡的三向分割每看一個數字最多比較兩次，所以 quickselect 的次數會比網站上說的約 3.4n 多一些。）
#
# ## 接下來
#
# - CPE 題目：[UVa 10041 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10041_vitos_family.py)（住戶位置的中位數）、[UVa 10107 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10107_what_is_the_median.py)
# - LeetCode：[973. K Closest Points to Origin](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0973_k_closest_points_to_origin.py)、[215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py)
# - 下一本筆記本是 `ch10-elementary-data-structures.ipynb`：堆疊、佇列與鏈結串列。
