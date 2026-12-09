# %% [markdown]
# # 線性時間排序（Sorting in Linear Time）
#
# 搭配網站文章：[線性時間排序](https://algorithm.sectools.tw/sorting/linear-time-sorting/)
#
# 1. 小實驗：插入排序在所有排列上比較幾次？和下界 log₂(n!) 比一比
# 2. 自己寫 `counting_sort`：穩定的計數排序
# 3. 自己寫 `radix_sort`：從個位數開始的基數排序
# 4. 自己寫 `bucket_sort`：0 到 1 之間的小數
# 5. 挑戰：排好之後相鄰兩數的最大差距（LeetCode 164 題型），要在 O(n) 內完成
# 6. 小實驗：理論上的 O(n)，在 Python 裡跑起來如何？

# %% [include] _check.py

# %% [markdown]
# ## 1. 比較排序的下界，實際數數看
#
# 把 n 個數字的每一種排列都餵給插入排序，數一數它比較了幾次。
# 最壞的那一種排列，就是決策樹的高度；任何比較排序的最壞情況，都不可能少於 ⌈log₂(n!)⌉。

# %%
import itertools
import math


def insertion_comparisons(a):
    a = list(a)
    count = 0
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0:
            count += 1
            if a[j] <= key:
                break
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return count


for n in range(2, 8):
    counts = [insertion_comparisons(p) for p in itertools.permutations(range(n))]
    bound = math.ceil(math.log2(math.factorial(n)))
    print(f"n = {n}：{math.factorial(n):>5} 種排列，插入排序最多比較 {max(counts):>2} 次、"
          f"平均 {sum(counts) / len(counts):5.2f} 次；下界 ⌈log₂(n!)⌉ = {bound}")

# %% [markdown]
# n 小的時候，插入排序離下界不遠；n 越大，它的 n(n − 1)/2 就離 log₂(n!) ≈ n log₂ n 越來越遠。
#
# ## 2. 自己寫 `counting_sort`
#
# `a` 裡每一筆資料的鍵 `key(x)` 都是 0 到 `k` 的整數。請回傳一個**新的** list，依照鍵由小到大排好，而且要**穩定**：
# 鍵一樣的資料，保持原本的先後順序。
#
# 步驟：數一數每個鍵出現幾次 → 累加成「≤ v 的有幾個」→ 從 `a` 的最後面往前，把每筆資料放到它的座位。

# %% site
def counting_sort(a, k, key=lambda x: x):
    """依照 key(x)（0..k 的整數）穩定地排序，回傳新的 list。"""
    ### BEGIN SOLUTION
    count = [0] * (k + 1)
    for x in a:
        count[key(x)] += 1                  # 數一數每個鍵出現幾次
    for v in range(1, k + 1):
        count[v] += count[v - 1]            # count[v]：鍵 ≤ v 的資料有幾筆
    out = [None] * len(a)
    for x in reversed(a):                   # 從後面往前放，保持穩定
        count[key(x)] -= 1
        out[count[key(x)]] = x
    return out
    ### END SOLUTION

# %%
check(counting_sort, [
    (([], 0), []),
    (([0], 0), [0]),
    (([2, 0, 2, 1, 0], 2), [0, 0, 1, 2, 2]),
    (([4, 1, 3, 4, 3], 4), [1, 3, 3, 4, 4]),
    (([7, 7, 7], 9), [7, 7, 7]),
])
# 穩定性：依照分數（第一個欄位）排序，同分的人要保持原本的順序
students = [(80, "小安"), (95, "小貝"), (80, "小晴"), (60, "小丁"), (95, "小魚")]
check(counting_sort, [((students, 100, lambda s: s[0]), sorted(students, key=lambda s: s[0]))], name="counting_sort（穩定性）")
check(counting_sort, random_cases(
    lambda rng: ([(rng.randint(0, 6), i) for i in range(rng.randint(0, 30))], 6, lambda p: p[0]),
    lambda a, k, key: sorted(a, key=key),   # Python 的 sorted 是穩定的，剛好拿來對照
), name="counting_sort（穩定性）")

# %% [markdown]
# ## 3. 自己寫 `radix_sort`
#
# `a` 裡都是非負整數。從最低位開始，每一輪依照「這一位的數字」做一次**穩定**的排序（可以直接呼叫你的 `counting_sort`，
# 也可以用 `base` 個桶子）。`base` 是進位制，預設是十進位；第 t 輪看的那一位是 `(x // base**t) % base`。
# 當最大的數字在這一位以上都是 0 時，就可以停了。

# %% site
def radix_sort(a, base=10):
    """從最低位開始的基數排序，回傳新的 list。a 裡都是非負整數。"""
    ### BEGIN SOLUTION
    a = list(a)
    if not a:
        return a
    biggest, place = max(a), 1
    while biggest // place > 0:             # 還有更高的位數要看
        a = counting_sort(a, base - 1, key=lambda x: (x // place) % base)
        place *= base
    return a
    ### END SOLUTION

# %%
check(radix_sort, [
    (([],), []),
    (([0, 0],), [0, 0]),
    (([418, 237, 905, 162, 731, 594, 286],), [162, 237, 286, 418, 594, 731, 905]),
    (([5, 82, 301, 47, 9, 120],), [5, 9, 47, 82, 120, 301]),
    (([13, 11],), [11, 13]),
])
check(radix_sort, random_cases(
    lambda rng: ([rng.randint(0, 10 ** rng.randint(1, 6)) for _ in range(rng.randint(0, 40))], rng.choice([2, 10, 16, 1000])),
    lambda a, base: sorted(a),
))

# %% [markdown]
# ## 4. 自己寫 `bucket_sort`
#
# `xs` 裡都是 0（含）到 1（不含）之間的小數。準備 `n = len(xs)` 個桶子，`x` 放進第 `int(n * x)` 號桶子，
# 每個桶子各自排好（可以用 `sorted`，也可以自己寫插入排序），最後依序接起來。

# %%
def bucket_sort(xs):
    """把 [0, 1) 之間的小數排好，回傳新的 list。"""
    ### BEGIN SOLUTION
    n = len(xs)
    buckets = [[] for _ in range(n)]
    for x in xs:
        buckets[int(n * x)].append(x)       # 第 ⌊n·x⌋ 號桶子
    out = []
    for b in buckets:
        out.extend(sorted(b))               # 每個桶子平均只有一兩個數字
    return out
    ### END SOLUTION

# %%
check(bucket_sort, [
    (([],), []),
    (([0.5],), [0.5]),
    (([0.78, 0.17, 0.39, 0.26, 0.72, 0.94, 0.21, 0.12, 0.23, 0.68],), [0.12, 0.17, 0.21, 0.23, 0.26, 0.39, 0.68, 0.72, 0.78, 0.94]),
    (([0.0, 0.999, 0.5, 0.5],), [0.0, 0.5, 0.5, 0.999]),
])
check(bucket_sort, random_cases(lambda rng: ([rng.random() for _ in range(rng.randint(0, 50))],), sorted))

# %% [markdown]
# ## 5. 挑戰：最大間距
#
# 給你一串非負整數，請回傳「由小到大排好之後，相鄰兩數差距的最大值」（少於兩個數字時回傳 0）。
# 這是 LeetCode [164. Maximum Gap](https://leetcode.com/problems/maximum-gap/) 的題型，要求 O(n)，所以不能直接排序。
#
# 提示（鴿籠原理）：設最小值 `lo`、最大值 `hi`。n 個數字之間有 n − 1 個間隔，總長是 `hi − lo`，
# 所以最大的間隔至少是平均值。把 `[lo, hi]` 切成寬度 `size = max(1, (hi − lo) // (n − 1))` 的桶子，
# 同一個桶子裡兩數的差距一定小於 `size`，不可能是答案；答案只會出現在「某個桶子的最大值」和「下一個非空桶子的最小值」之間。
# 所以每個桶子只要記住最小值和最大值就好。

# %%
def max_gap(nums):
    """回傳排好之後相鄰兩數的最大差距，O(n)。"""
    ### BEGIN SOLUTION
    n = len(nums)
    if n < 2:
        return 0
    lo, hi = min(nums), max(nums)
    if lo == hi:
        return 0
    size = max(1, (hi - lo) // (n - 1))     # 桶子寬度不超過平均間隔
    count = (hi - lo) // size + 1
    mins, maxs = [None] * count, [None] * count
    for x in nums:
        b = (x - lo) // size
        mins[b] = x if mins[b] is None else min(mins[b], x)
        maxs[b] = x if maxs[b] is None else max(maxs[b], x)
    best, prev = 0, lo
    for b in range(count):
        if mins[b] is not None:             # 跳過空的桶子
            best = max(best, mins[b] - prev)
            prev = maxs[b]
    return best
    ### END SOLUTION

# %%
def max_gap_brute(nums):
    s = sorted(nums)
    return max((s[i + 1] - s[i] for i in range(len(s) - 1)), default=0)


check(max_gap, [(([],), 0), (([5],), 0), (([3, 6, 9, 1],), 3), (([10, 10, 10],), 0), (([1, 1000000],), 999999), (([1, 3, 100, 2],), 97)])
check(max_gap, random_cases(lambda rng: ([rng.randint(0, rng.choice([5, 100, 10 ** 9])) for _ in range(rng.randint(0, 40))],), max_gap_brute))

# %% [markdown]
# ## 6. 小實驗：理論上的 O(n)，在 Python 裡跑起來如何？
#
# 拿 20 萬個 0～99 的整數，比較你寫的 `counting_sort`、`radix_sort` 和內建的 `sorted`。

# %%
import random
import time

data = [random.randint(0, 99) for _ in range(200000)]
for label, func in [("counting_sort", lambda d: counting_sort(d, 99)), ("radix_sort", radix_sort), ("內建 sorted", sorted)]:
    try:
        start = time.perf_counter()
        result = func(data)
        ms = (time.perf_counter() - start) * 1000
        print(f"{label:>14}：{ms:7.1f} 毫秒，{'結果正確' if result == sorted(data) else '結果不對，再檢查一下'}")
    except NotImplementedError:
        print(f"{label:>14}：✏️ 先完成上面的函式，再回來執行這一格。")

# %% [markdown]
# 你可能會發現，內建的 `sorted` 還是最快，甚至快上好幾倍。這不代表理論錯了：`sorted` 是用 C 語言寫的，
# 每個步驟的成本比 Python 迴圈小得多；而且它遇到大量重複或部分排好的資料時，也有特別的加速技巧。
# 演算法的成長速度很重要，常數也很重要，兩者要一起看。用 C/C++ 寫的計數排序，在這種資料上就會明顯快過一般的比較排序。
#
# ## 接下來
#
# - CPE 題目：[UVa 11462 Age Sort 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva11462_age_sort.py)（年齡只有 1～99，正好用計數排序）
# - LeetCode：[164. Maximum Gap](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0164_maximum_gap.py)
# - 下一本筆記本是 `ch09-order-statistics.ipynb`：不用排好，也能找到第 k 小。
