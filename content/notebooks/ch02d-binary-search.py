# %% [markdown]
# # 二分搜尋
#
# 搭配網站文章：[二分搜尋（Binary Search）](https://algorithm.sectools.tw/searching/binary-search/)
#
# 這本筆記本會帶你：
#
# 1. 先追蹤一次：看 lo、mid、hi 怎麼移動
# 2. 寫出標準的二分搜尋 `binary_search`
# 3. 處理重複的數字：`lower_bound` 與 `upper_bound`
# 4. 對答案做二分搜尋：整數平方根
# 5. 挑戰：最小的貨車載重（LeetCode 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 先追蹤一次
#
# 下面這個小工具會把每一輪的 lo、mid、hi 印出來。先執行看看，再試著改成你自己的數字和目標。

# %%
def trace(a, target):
    lo, hi = 0, len(a) - 1
    step = 0
    while lo <= hi:
        step += 1
        mid = (lo + hi) // 2
        if a[mid] == target:
            verdict = "剛好等於目標，找到了"
        elif a[mid] < target:
            verdict = f"比 {target} 小，答案只可能在右半邊，lo 移到 {mid + 1}"
        else:
            verdict = f"比 {target} 大，答案只可能在左半邊，hi 移到 {mid - 1}"
        print(f"第 {step} 輪：lo = {lo}，hi = {hi}，mid = {mid}，A[mid] = {a[mid]}，{verdict}")
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    print(f"lo = {lo} 跑到了 hi = {hi} 的右邊，範圍空了：{target} 不在陣列裡。")
    return -1


scores = [12, 25, 31, 47, 58, 63, 77, 84, 91]
trace(scores, 77)
print()
trace(scores, 50)

# %% [markdown]
# 注意第二個例子：雖然找不到 50，迴圈結束時 `lo` 剛好停在 4，也就是「50 如果要插進去，應該放的位置」。
# 這個小觀察，在第 3 節會變成一個很有用的工具。
#
# ## 2. 標準的二分搜尋
#
# 請完成 `binary_search(a, target)`：`a` 由小到大排好、沒有重複的數字。找到 `target` 就回傳它的位置，找不到就回傳 −1。
# 請不要用 `a.index` 或 `in`，那樣會一個一個找，失去二分搜尋的意義。

# %% site
def binary_search(a, target):
    """a 由小到大排好、沒有重複。回傳 target 的位置，找不到就回傳 -1。"""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a) - 1
    while lo <= hi:                  # 範圍 [lo, hi] 裡還有數字
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1             # mid 和它左邊都太小了
        else:
            hi = mid - 1             # mid 和它右邊都太大了
    return -1
    ### END SOLUTION

# %%
def linear_search(a, target):
    for i, x in enumerate(a):
        if x == target:
            return i
    return -1


def make_search(rng):
    a = sorted(rng.sample(range(-40, 40), rng.randint(0, 15)))
    return (a, rng.randint(-42, 42))


check(binary_search, [
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 77), 6),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 12), 0),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 91), 8),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 50), -1),
    (([], 3), -1),
    (([5], 5), 0),
    (([5], 4), -1),
    (([5], 6), -1),
])
check(binary_search, random_cases(make_search, linear_search))

# %% [markdown]
# 它真的只看了 log₂ n 次左右嗎？我們數一數最壞情況下比較了幾次：

# %%
import math


def count_probes(a, target):
    lo, hi, probes = 0, len(a) - 1, 0
    while lo <= hi:
        probes += 1
        mid = (lo + hi) // 2
        if a[mid] == target:
            break
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return probes


for n in [100, 10_000, 1_000_000]:
    a = list(range(0, 2 * n, 2))
    worst = max(count_probes(a, t) for t in range(-1, 2 * n + 1, max(1, n // 500)))
    print(f"n = {n:>9,}：最多看了 {worst} 次，log₂ n ≈ {math.log2(n):.1f}")

# %% [markdown]
# ## 3. 有重複的數字時：lower_bound 與 upper_bound
#
# 如果陣列裡有好幾個一樣的數字，標準寫法只會回傳「碰巧先被 mid 碰到的那一個」。
# 實務上更常用的，是下面兩個「找分界線」的函式。它們都回傳一個 0 到 n 之間的位置：
#
# - `lower_bound(a, x)`：第一個 **≥ x** 的位置（全部都比 x 小就回傳 n）。
# - `upper_bound(a, x)`：第一個 **> x** 的位置（沒有比 x 大的就回傳 n）。
#
# 例如 `a = [2, 4, 4, 4, 7, 9]`：`lower_bound(a, 4) = 1`、`upper_bound(a, 4) = 4`，
# 兩者相減就是 4 出現的次數 3。找不到時兩者相等：`lower_bound(a, 5) = upper_bound(a, 5) = 4`。
#
# 寫法的關鍵是把範圍想成**左閉右開**的 [lo, hi)：一開始 lo = 0、hi = n；
# 如果 `a[mid] < x`，mid 和它左邊都不是答案，`lo = mid + 1`；否則 mid 有可能就是答案，`hi = mid`（不要減一）。
# 當 lo == hi 時，範圍縮成一個點，那就是答案。

# %% site
def lower_bound(a, x):
    """回傳第一個 a[i] >= x 的位置 i；如果沒有，回傳 len(a)。"""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a)               # 搜尋範圍是 [lo, hi)，答案最大可能是 len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1             # mid 太小，答案在右邊
        else:
            hi = mid                 # mid 可能就是答案，保留它
    return lo
    ### END SOLUTION


def upper_bound(a, x):
    """回傳第一個 a[i] > x 的位置 i；如果沒有，回傳 len(a)。"""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:              # 和 lower_bound 唯一的差別：等於 x 也要往右走
            lo = mid + 1
        else:
            hi = mid
    return lo
    ### END SOLUTION

# %%
def lower_brute(a, x):
    for i, v in enumerate(a):
        if v >= x:
            return i
    return len(a)


def upper_brute(a, x):
    for i, v in enumerate(a):
        if v > x:
            return i
    return len(a)


def make_dup(rng):
    a = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 14)))
    return (a, rng.randint(-1, 10))


dup = [2, 4, 4, 4, 7, 9]
check(lower_bound, [((dup, 4), 1), ((dup, 5), 4), ((dup, 1), 0), ((dup, 9), 5), ((dup, 10), 6), (([], 3), 0)])
check(upper_bound, [((dup, 4), 4), ((dup, 5), 4), ((dup, 1), 0), ((dup, 9), 6), ((dup, 10), 6), (([], 3), 0)])
check(lower_bound, random_cases(make_dup, lower_brute))
check(upper_bound, random_cases(make_dup, upper_brute))

# %% [markdown]
# 有了這兩個工具，很多問題都只剩一兩行。下面用它們回答三個問題：
# 某個數字出現幾次？它第一次和最後一次出現在哪裡（LeetCode 34 的題型）？要插進去應該放在哪裡（LeetCode 35 的題型）？

# %%
def first_and_last(a, x):
    left = lower_bound(a, x)
    if left == len(a) or a[left] != x:
        return (-1, -1)
    return (left, upper_bound(a, x) - 1)


try:
    marks = [3, 5, 5, 5, 8, 8, 12]
    for x in [5, 8, 6, 12]:
        print(f"{x:>2}：出現 {upper_bound(marks, x) - lower_bound(marks, x)} 次，"
              f"第一次與最後一次的位置 {first_and_last(marks, x)}，插入位置 {lower_bound(marks, x)}")
except NotImplementedError:
    print("✏️ 先完成上面的 lower_bound 和 upper_bound，再回來執行這一格。")

# %% [markdown]
# Python 的標準函式庫 `bisect` 裡，`bisect_left` 就是 lower_bound，`bisect_right` 就是 upper_bound。
# 比賽或工作時可以直接用它們；但自己寫過一次，你才會知道邊界為什麼要這樣設。
#
# ## 4. 對答案做二分搜尋：整數平方根
#
# 二分搜尋不一定要在陣列裡找。只要問題有「某個點以前都是否、從那個點開始都是是」的單調性質，
# 就能用二分搜尋找出那個分界點。
#
# 請完成 `int_sqrt(x)`：回傳最大的整數 r，使得 r² ≤ x（x ≥ 0）。例如 `int_sqrt(10) = 3`、`int_sqrt(16) = 4`。
# 這是 LeetCode 69 的題型。請不要用 `math.sqrt` 或 `** 0.5`：浮點數在很大的 x 上會有誤差。
#
# 提示：問題「r² ≤ x 嗎？」對 r = 0, 1, 2, … 的答案是「是、是、…、是、否、否、…」。
# 你要找的是**最後一個**「是」。可以讓範圍是 [0, x]，並且讓 mid 偏向右邊：`mid = (lo + hi + 1) // 2`，
# 這樣 `lo = mid` 才不會原地打轉。

# %%
def int_sqrt(x):
    """回傳最大的整數 r，使得 r * r <= x。"""
    ### BEGIN SOLUTION
    lo, hi = 0, x                    # 答案一定在 [lo, hi] 裡（x = 0 或 1 時答案就是 x）
    while lo < hi:
        mid = (lo + hi + 1) // 2     # 偏右的中間點：lo = mid 時範圍仍然會縮小
        if mid * mid <= x:
            lo = mid                 # mid 符合，答案是 mid 或更大
        else:
            hi = mid - 1             # mid 太大了
    return lo
    ### END SOLUTION

# %%
import math as _math

check(int_sqrt, [((0,), 0), ((1,), 1), ((2,), 1), ((10,), 3), ((16,), 4), ((99,), 9),
                 ((2 ** 31 - 1,), 46340), ((10 ** 30,), 10 ** 15), ((10 ** 30 - 1,), 10 ** 15 - 1)])
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 10 ** rng.randint(1, 18)),), _math.isqrt))

# %% [markdown]
# 一個 10³⁰ 這麼大的數字，也只要大約 log₂(10³⁰) ≈ 100 輪就找到了。
#
# ## 5. 挑戰：最小的貨車載重
#
# 一間物流公司要把一排包裹依照順序送出去，`weights[i]` 是第 i 個包裹的重量。每天派一輛貨車，
# 從還沒送的包裹裡，**依照順序**一個一個裝上車，只要不超過貨車的載重 `cap` 就繼續裝；裝不下了，就留到隔天。
# 請問要在 `days` 天之內送完，貨車的載重最小需要多少？
#
# 這是 LeetCode 1011（Capacity To Ship Packages Within D Days）的題型，和 875 吃香蕉的題目是同一種想法。
#
# 拆成兩步：
#
# 1. 先寫 `days_needed(weights, cap)`：載重是 cap 時，照上面的規則需要幾天。
# 2. 「cap 夠不夠？」對越來越大的 cap 是「否、否、…、是、是」。答案至少是 `max(weights)`（不然最重的包裹裝不上車），
#    最多是 `sum(weights)`（一天就全部送完）。在這個範圍裡找**第一個**「是」。

# %%
def days_needed(weights, cap):
    """載重 cap 的貨車，依照順序裝包裹，需要幾天才送得完？（假設 cap >= max(weights)）"""
    ### BEGIN SOLUTION
    days, load = 1, 0
    for w in weights:
        if load + w > cap:           # 今天裝不下了，換明天的車
            days += 1
            load = 0
        load += w
    return days
    ### END SOLUTION


def min_capacity(weights, days):
    """回傳在 days 天內送完所有包裹所需的最小載重。weights 至少有一個包裹，days >= 1。"""
    ### BEGIN SOLUTION
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if days_needed(weights, mid) <= days:
            hi = mid                 # mid 夠用，答案是 mid 或更小
        else:
            lo = mid + 1             # mid 不夠
    return lo
    ### END SOLUTION

# %%
def min_capacity_brute(weights, days):
    cap = max(weights)
    while days_needed_brute(weights, cap) > days:
        cap += 1
    return cap


def days_needed_brute(weights, cap):
    """另一種寫法：一次把一整天的包裹切出來。"""
    days, i = 0, 0
    while i < len(weights):
        days += 1
        load = 0
        while i < len(weights) and load + weights[i] <= cap:
            load += weights[i]
            i += 1
    return days


def make_ship(rng):
    weights = [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]
    return (weights, rng.randint(1, len(weights)))


check(days_needed, [(([3, 5, 2, 6, 4], 8), 3), (([3, 5, 2, 6, 4], 7), 4), (([3, 5, 2, 6, 4], 10), 2), (([3, 5, 2, 6, 4], 20), 1), (([7], 7), 1)])
check(days_needed, random_cases(lambda rng: (lambda w: (w, rng.randint(max(w), sum(w))))(
    [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]), days_needed_brute))
check(min_capacity, [(([3, 5, 2, 6, 4], 3), 8), (([3, 5, 2, 6, 4], 2), 10), (([3, 5, 2, 6, 4], 1), 20), (([3, 5, 2, 6, 4], 5), 6), (([9], 1), 9)])
check(min_capacity, random_cases(make_ship, min_capacity_brute))

# %% [markdown]
# 為什麼可以這樣二分？關鍵是**單調性**：如果載重 c 的貨車能在 days 天內送完，載重更大的貨車照同樣的方式裝，
# 每天能裝的只會更多，所以一定也送得完。只要能說清楚這一句話，「對答案做二分搜尋」就是正確的。
#
# 整體時間是 O(n log S)，n 是包裹數，S 是總重量：二分搜尋大約 log₂ S 輪，每輪用 O(n) 算一次天數。
#
# ## 接下來
#
# - LeetCode：[704. Binary Search](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0704_binary_search.py)、[35. Search Insert Position](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0035_search_insert_position.py)、[34. Find First and Last Position of Element in Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0034_find_first_and_last_position_of_element_in_sorted_array.py)、[33. Search in Rotated Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0033_search_in_rotated_sorted_array.py)、[875. Koko Eating Bananas](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0875_koko_eating_bananas.py)、[69. Sqrt(x)](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0069_sqrtx.py)、[278. First Bad Version](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0278_first_bad_version.py)
# - CPE 題目：[UVa 10474 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10474_where_is_the_marble.py)（排序之後用 lower_bound 找每一個查詢）
# - 下一本筆記本是 `ch03-big-o.ipynb`：用 O、Ω、Θ 精確地描述「log n 比 n 小得多」這類說法。
