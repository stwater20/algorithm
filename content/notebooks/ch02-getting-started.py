# %% [markdown]
# # 開始入門：證明它對，數出它多快
#
# 搭配網站文章：[開始入門](https://algorithm.sectools.tw/basics/getting-started/)
#
# 這本筆記本會帶你把文章裡的三套工具親手用一遍：
#
# 1. 迴圈不變量：把「每一輪都成立的那句話」寫成 `assert`，讓程式自己檢查
# 2. RAM 模型：數一數插入排序的每一行執行了幾次
# 3. 最好、最壞與平均情況：用實驗驗證公式
# 4. 分治法與遞迴式：合併排序，以及它的遞迴式 T(n)
# 5. 挑戰：用一個迴圈不變量解股票買賣問題（LeetCode 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 迴圈不變量
#
# 文章裡的 `find_max`，迴圈不變量是「每一輪開始前，best 是 a[0..i−1] 裡最大的數」。
# 我們可以把這句話直接寫成 `assert`：如果哪一輪它不成立，程式就會停下來告訴我們。
# （真正交出去的程式通常不會留這些檢查，因為它們很花時間；但在學習和除錯時，它們非常好用。）

# %%
def find_max_checked(a):
    best = a[0]
    for i in range(1, len(a)):
        assert best == max(a[:i]), "不變量不成立了"   # 每一輪開始前檢查一次
        if a[i] > best:
            best = a[i]
    assert best == max(a)                              # 終止：i 跑完，代入不變量
    return best


print(find_max_checked([23, 8, 41, 17, 56, 32, 9, 44]))

# %% [markdown]
# 插入排序也可以這樣做。它的不變量有兩個條件：「a[0..i−1] 已經排好」以及「它正好是原本的前 i 個數」。

# %% site
def insertion_sort(a):
    original = list(a)
    for i in range(1, len(a)):
        # 不變量：a[0..i−1] 是原本前 i 個數排好的樣子
        assert a[:i] == sorted(original[:i])
        key, j = a[i], i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]          # 比 key 大的往右挪一格
            j -= 1
        a[j + 1] = key
    assert a == sorted(original)     # 終止：整個陣列排好了
    return a


print(insertion_sort([31, 12, 45, 7, 26, 50, 19]))

# %% [markdown]
# ### 練習 1：第二大的數
#
# 請寫 `second_largest(a)`：回傳 `a` 由小到大排好之後的倒數第二個數（`a` 至少有兩個數字；
# 如果最大的數出現兩次，第二大的就是它自己，例如 `[5, 9, 9]` 的答案是 9）。
#
# 規定：只能從左到右走**一次**，不能排序，也不能用 `max`、`sorted`。
#
# 提示：用兩個變數 `first ≥ second`，讓它們滿足這個迴圈不變量：
# 「每一輪開始前，`first` 和 `second` 是 a[0..i−1] 排好之後最大的兩個數。」
# 初始化時，先用 a[0] 和 a[1] 把它們設好；維持時，想一想新的 a[i] 可能落在哪三種位置。

# %%
def second_largest(a):
    """回傳 sorted(a)[-2]，但只走一次、不排序。"""
    ### BEGIN SOLUTION
    first, second = max(a[0], a[1]), min(a[0], a[1])   # 初始化：看過 a[0..1]
    for i in range(2, len(a)):
        x = a[i]
        if x >= first:               # 新的最大值，原本的最大值退到第二
            first, second = x, first
        elif x > second:             # 夾在兩者之間，只換掉第二
            second = x
        # 其他情況：x 比 second 還小，兩個都不用動
    return second
    ### END SOLUTION

# %%
check(second_largest, [
    (([3, 7],), 3),
    (([7, 3],), 3),
    (([5, 9, 9],), 9),
    (([23, 8, 41, 17, 56, 32, 9, 44],), 44),
    (([4, 4, 4],), 4),
    (([-5, -2, -9],), -5),
    (([1, 2, 3, 4, 5],), 4),
    (([5, 4, 3, 2, 1],), 4),
])
check(second_largest, random_cases(
    lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(2, 12))],),
    lambda a: sorted(a)[-2],
))

# %% [markdown]
# ## 2. 一行一行數成本
#
# 文章裡把插入排序寫成一行只做一件事的樣子，並且把第 2 到第 8 行的執行次數記在表格裡：
#
# ```
# 1  def insertion_sort(a):
# 2      for i in range(1, len(a)):
# 3          key = a[i]
# 4          j = i - 1
# 5          while j >= 0 and a[j] > key:
# 6              a[j + 1] = a[j]
# 7              j -= 1
# 8          a[j + 1] = key
# ```
#
# 計數的規則和文章一樣：
#
# - 第 2 行的 `for` 每一輪開始前檢查一次，最後還有一次發現「沒有下一個 i」的檢查，所以一共 n 次。
# - 第 5 行的 `while` 每檢查一次就算一次，包括最後那一次不成立的檢查。
#
# 請寫 `insertion_counts(a)`：真的把插入排序跑一遍（在 `a` 的副本上），回傳一個長度 7 的 list，
# 依序是第 2、3、4、5、6、7、8 行各執行了幾次。`a` 至少有一個數字。

# %%
def insertion_counts(a):
    """回傳 [第 2 行, 第 3 行, ..., 第 8 行] 的執行次數。"""
    ### BEGIN SOLUTION
    a = list(a)
    cnt = [0] * 7
    for i in range(1, len(a)):
        cnt[0] += 1                  # 第 2 行：這一輪開始前的檢查
        key = a[i]
        cnt[1] += 1                  # 第 3 行
        j = i - 1
        cnt[2] += 1                  # 第 4 行
        while True:
            cnt[3] += 1              # 第 5 行：每檢查一次就算一次
            if not (j >= 0 and a[j] > key):
                break
            a[j + 1] = a[j]
            cnt[4] += 1              # 第 6 行
            j -= 1
            cnt[5] += 1              # 第 7 行
        a[j + 1] = key
        cnt[6] += 1                  # 第 8 行
    cnt[0] += 1                      # 第 2 行：最後一次「沒有下一個 i」的檢查
    return cnt
    ### END SOLUTION

# %% [markdown]
# 怎麼驗證你的答案？這裡用另一種想法算出同樣的數字：第 i 輪要往右挪的，正好是「a[i] 左邊比它大的數」，
# 所以把每個位置左邊比它大的數加起來（也就是逆序數，泡沫排序那一篇會再遇到它），就是第 6、7 行的次數；
# 第 5 行每一輪比搬移多檢查一次。

# %%
def counts_by_formula(a):
    n = len(a)
    shifts = sum(1 for i in range(n) for j in range(i) if a[j] > a[i])
    return [n, n - 1, n - 1, shifts + (n - 1), shifts, shifts, n - 1]


check(insertion_counts, [
    (([24, 9, 37, 15, 8, 42, 30],), [7, 6, 6, 15, 9, 9, 6]),
    (([1, 2, 3, 4, 5, 6, 7],), [7, 6, 6, 6, 0, 0, 6]),       # 最好情況：合計 31 = 5n − 4
    (([7, 6, 5, 4, 3, 2, 1],), [7, 6, 6, 27, 21, 21, 6]),    # 最壞情況：合計 94
    (([42],), [1, 0, 0, 0, 0, 0, 0]),
    (([3, 1, 2, 5, 4],), [5, 4, 4, 7, 3, 3, 4]),
])
check(insertion_counts, random_cases(
    lambda rng: ([rng.randint(0, 30) for _ in range(rng.randint(1, 12))],),
    counts_by_formula,
))

# %% [markdown]
# ## 3. 最好、最壞與平均情況
#
# 文章用公式算出：每一行成本都當作 1 時，最好情況是 5n − 4，最壞情況是 (3/2)n² + (7/2)n − 4。
# 用你的 `insertion_counts` 驗證看看，再用亂數實驗看看「平均情況」的搬移次數是不是接近 n(n − 1)/4。

# %%
import random

try:
    for n in [5, 10, 20, 40]:
        best = sum(insertion_counts(list(range(n))))
        worst = sum(insertion_counts(list(range(n, 0, -1))))
        print(f"n = {n:>2}：最好 {best:>5}（公式 {5 * n - 4:>5}），最壞 {worst:>5}（公式 {(3 * n * n + 7 * n - 8) // 2:>5}）")

    print()
    rng = random.Random(2)
    for n in [10, 20, 40, 80]:
        trials = 2000
        total = 0
        for _ in range(trials):
            perm = list(range(n))
            rng.shuffle(perm)
            total += insertion_counts(perm)[4]       # 第 6 行的次數 = 搬移次數
        print(f"n = {n:>2}：隨機排列平均搬移 {total / trials:8.1f} 次，n(n − 1)/4 = {n * (n - 1) / 4:8.1f}")
except NotImplementedError:
    print("✏️ 先完成上面的 insertion_counts，再回來執行這一格。")

# %% [markdown]
# 平均搬移次數大約是最壞情況 n(n − 1)/2 的一半，但依然是 n² 的等級。
# 「為什麼剛好是一半」會在第 5 章的機率分析裡得到完整的解釋。
#
# ## 4. 分治法與遞迴式
#
# 下面是文章裡的合併排序。`merge` 每一步只看兩疊最上面的數字，拿走比較小的那一個；
# 它的迴圈不變量是：「每一步開始前，`out` 是兩疊裡最小的那幾個數，而且已經排好。」

# %% site
def merge(left, right):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:      # 等於時拿左邊的，保持穩定
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]  # 有一疊拿完了，另一疊直接接上


def merge_sort(a):
    if len(a) <= 1:                  # 只剩 1 個：不用再切
        return a
    mid = (len(a) + 1) // 2          # 左半邊拿 ⌈n/2⌉ 個
    left = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    return merge(left, right)


print(merge([3, 15, 24], [8, 9, 30, 37]))
print(merge_sort([24, 9, 37, 15, 8, 42, 30]))

# %% [markdown]
# ### 練習 2：合併排序的遞迴式
#
# 文章把合併排序的步數寫成遞迴式：
#
# - T(1) = 1
# - T(n) = T(⌈n/2⌉) + T(⌊n/2⌋) + n，當 n ≥ 2
#
# 請寫 `merge_sort_work(n)` 算出 T(n)。用遞迴寫最直接：⌈n/2⌉ 在 Python 裡可以寫成 `(n + 1) // 2`，⌊n/2⌋ 是 `n // 2`。

# %%
def merge_sort_work(n):
    """依照遞迴式回傳 T(n)。"""
    ### BEGIN SOLUTION
    if n <= 1:
        return 1
    return merge_sort_work((n + 1) // 2) + merge_sort_work(n // 2) + n
    ### END SOLUTION

# %% [markdown]
# 驗證的方法是文章裡的遞迴樹：一層一層把子問題的大小列出來，每個大小 s 的節點自己花 s 步（大小 1 的花 1 步），全部加起來。

# %%
def work_by_tree(n):
    total, level = 0, [n]
    while level:
        total += sum(level)                       # 這一層每個節點花「自己的大小」步（大小 1 也剛好是 1）
        level = [half for s in level if s > 1 for half in ((s + 1) // 2, s // 2)]
    return total


check(merge_sort_work, [((1,), 1), ((2,), 4), ((3,), 8), ((6,), 22), ((8,), 32), ((11,), 50), ((16,), 80)])
check(merge_sort_work, random_cases(lambda rng: (rng.randint(1, 3000),), work_by_tree))

# %%
import math

try:
    print("n 是 2 的次方時，T(n) 應該剛好等於 n log₂ n + n：")
    for k in range(1, 11):
        n = 2 ** k
        print(f"  n = {n:>4}：T(n) = {merge_sort_work(n):>6}，n log₂ n + n = {n * k + n:>6}")
    print("\n和插入排序的最壞情況比一比（每一行成本當作 1）：")
    for n in [8, 64, 1000, 10 ** 6]:
        ins = (3 * n * n + 7 * n - 8) // 2
        print(f"  n = {n:>9,}：插入排序最壞 {ins:>16,}，合併排序 {merge_sort_work(n):>12,}")
except NotImplementedError:
    print("✏️ 先完成上面的 merge_sort_work，再回來執行這一格。")

# %% [markdown]
# ## 5. 挑戰：買低賣高
#
# `prices[d]` 是某支股票第 d 天的價格。你可以挑一天買進、之後的某一天賣出（只能各一次），請問最多能賺多少？
# 如果怎麼買都賺不到錢，就回傳 0。這是 LeetCode [121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) 的題型。
#
# 把每一對 (買, 賣) 都試一遍要 O(n²)。請寫出只走一次的 O(n) 版本，並且想清楚它的迴圈不變量：
#
# 「每一輪開始前（看到第 d 天之前），`lowest` 是 prices[0..d−1] 裡最低的價格，`best` 是只在前 d 天裡買賣能賺到的最多錢。」
#
# 維持時要問：如果在第 d 天賣出，最好的買點是哪一天？

# %%
def max_profit(prices):
    """只買賣一次，最多能賺多少？賺不到就回傳 0。"""
    ### BEGIN SOLUTION
    if not prices:
        return 0
    lowest, best = prices[0], 0      # 初始化：只看過第 0 天，還不能賣
    for d in range(1, len(prices)):
        best = max(best, prices[d] - lowest)   # 第 d 天賣，最好的買點就是之前最低的那天
        lowest = min(lowest, prices[d])
    return best                      # 終止：看完全部的天數
    ### END SOLUTION

# %%
def max_profit_brute(prices):
    best = 0
    for buy in range(len(prices)):
        for sell in range(buy + 1, len(prices)):
            best = max(best, prices[sell] - prices[buy])
    return best


check(max_profit, [
    (([8, 3, 6, 1, 5, 4],), 4),       # 第 3 天買 1、第 4 天賣 5
    (([9, 7, 4, 2],), 0),             # 一路下跌，不要買
    (([2, 4, 1, 7],), 6),             # 最低點在後面，但之後還有更高的價格
    (([5],), 0),
    (([],), 0),
    (([3, 3, 3],), 0),
])
check(max_profit, random_cases(
    lambda rng: ([rng.randint(1, 50) for _ in range(rng.randint(0, 15))],),
    max_profit_brute,
))

# %% [markdown]
# 注意維持步驟裡兩行的順序：先用「之前」最低的價格算今天賣出的獲利，再更新最低價。
# 如果先更新最低價，就可能在同一天買進又賣出，雖然結果剛好不會出錯（獲利是 0），但不變量就說不清楚了。
#
# ## 接下來
#
# - LeetCode：[121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)（第 5 節的挑戰題型）、[147. Insertion Sort List](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0147_insertion_sort_list.py)、[912. Sort an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0912_sort_an_array.py)
# - 下一本筆記本是 `ch02a-insertion-sort.ipynb`：把插入排序寫得更熟練，並且看看它在資料幾乎排好時有多快。
