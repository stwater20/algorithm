# %% [markdown]
# # 合併排序（Merge Sort）
#
# 搭配網站文章：[合併排序（Merge Sort）](https://algorithm.sectools.tw/sorting/merge-sort/)
#
# 1. 用文字看「拆開」與「合併」
# 2. 自己寫 `merge`：合併兩個排好的 list
# 3. 自己寫 `merge_sort`
# 4. 挑戰：用合併排序在 O(n log n) 內數逆序數（CPE 題型）
# 5. 小實驗：O(n²) 和 O(n log n) 差多少

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看它怎麼動
#
# 每往右縮排一層，就代表遞迴往下走了一層。這裡先借用 Python 內建的 `heapq.merge` 來合併，下一節你會自己寫一個。

# %%
import heapq


def merge_sort_trace(a, depth=0):
    pad = "    " * depth
    if len(a) <= 1:
        print(f"{pad}{a} 只剩一個，本來就是排好的")
        return list(a)
    mid = len(a) // 2
    print(f"{pad}拆開 {a} → {a[:mid]} 和 {a[mid:]}")
    left = merge_sort_trace(a[:mid], depth + 1)
    right = merge_sort_trace(a[mid:], depth + 1)
    merged = list(heapq.merge(left, right))
    print(f"{pad}合併 {left} + {right} → {merged}")
    return merged


merge_sort_trace([38, 27, 43, 3, 9, 82, 10])

# %% [markdown]
# ## 2. 合併兩個排好的 list
#
# 準備兩根手指，分別指著 `left` 和 `right` 的開頭。每次比較兩根手指指著的數字，把比較小的放進結果，那根手指往後移一格。
# 其中一邊拿完之後，另一邊剩下的直接接在後面。

# %% site
def merge(left, right):
    """left 和 right 都已經由小到大排好。把它們合併成一個排好的新 list 並回傳。"""
    ### BEGIN SOLUTION
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:       # 一樣大時先拿左邊，排序才會穩定
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])           # 其中一邊拿完了，另一邊剩下的直接接上
    result.extend(right[j:])
    return result
    ### END SOLUTION

# %%
check(merge, [
    (([], []), []),
    (([1, 4], []), [1, 4]),
    (([], [2, 3]), [2, 3]),
    (([2, 5, 8], [1, 6, 7, 9]), [1, 2, 5, 6, 7, 8, 9]),
    (([1, 1, 3], [1, 2]), [1, 1, 1, 2, 3]),
])
check(merge, random_cases(
    lambda rng: (sorted(rng.randint(0, 30) for _ in range(rng.randint(0, 10))),
                 sorted(rng.randint(0, 30) for _ in range(rng.randint(0, 10)))),
    lambda x, y: sorted(x + y),
))

# %% [markdown]
# ## 3. 合併排序
#
# 有了 `merge`，合併排序只剩三件事：只剩一個（或零個）數字就直接回傳；否則切成兩半，各自排好，再合併。

# %% site
def merge_sort(a):
    """回傳一個由小到大排好的新 list（不修改 a）。"""
    ### BEGIN SOLUTION
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    return merge(merge_sort(a[:mid]), merge_sort(a[mid:]))
    ### END SOLUTION

# %%
check(merge_sort, [
    (([],), []),
    (([7],), [7]),
    (([38, 27, 43, 3, 9, 82, 10],), [3, 9, 10, 27, 38, 43, 82]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([4, 3, 2, 1],), [1, 2, 3, 4]),
])
check(merge_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],), sorted))

# %% [markdown]
# ## 4. 挑戰：在 O(n log n) 內數逆序數
#
# 逆序數是「前面比後面大」的配對數量。最直接的數法是兩層迴圈檢查每一對，要花 O(n²)；當資料有幾十萬筆時，就需要更快的方法。
#
# 關鍵觀察：合併的時候，如果右邊的 `right[j]` 比左邊的 `left[i]` 小，那 `left[i:]` 裡的每一個數字都比 `right[j]` 大，
# 一次就能數到 `len(left) - i` 個逆序對。
#
# 這正是 CPE 題目 [UVa 10810 Ultra-QuickSort](https://onlinejudge.org/external/108/10810.pdf) 的解法。

# %%
def count_inversions(a):
    """回傳 a 裡面有幾對 (i, j) 滿足 i < j 而且 a[i] > a[j]。請在 O(n log n) 內完成。"""
    ### BEGIN SOLUTION
    def sort_count(arr):
        if len(arr) <= 1:
            return list(arr), 0
        mid = len(arr) // 2
        left, x = sort_count(arr[:mid])
        right, y = sort_count(arr[mid:])
        merged, cross = [], 0
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                cross += len(left) - i    # left[i:] 全部都比 right[j] 大
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged, x + y + cross

    return sort_count(list(a))[1]
    ### END SOLUTION

# %%
def inversions_brute(a):
    return sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])


check(count_inversions, [(([],), 0), (([1, 2, 3],), 0), (([3, 2, 1],), 3), (([2, 4, 1, 3, 5],), 3), (([2, 2, 1],), 2)])
check(count_inversions, random_cases(lambda rng: ([rng.randint(0, 9) for _ in range(rng.randint(0, 40))],), inversions_brute))

# %% [markdown]
# 速度測試：如果你的寫法是 O(n log n)，兩萬個數字應該一眨眼就完成；如果是 O(n²)，就要等上好一陣子。

# %%
import time

big = [random.randint(0, 10**9) for _ in range(20000)]
try:
    start = time.perf_counter()
    result = count_inversions(big)
    print(f"兩萬個數字的逆序數是 {result:,}，花了 {(time.perf_counter() - start) * 1000:.0f} 毫秒")
except NotImplementedError:
    print("✏️ 先完成上面的 count_inversions，再回來執行這一格。")

# %% [markdown]
# ## 5. 小實驗：O(n²) 和 O(n log n) 差多少
#
# 我們把插入排序、你的合併排序，以及 Python 內建的 `sorted` 放在一起比較。資料量每次變成兩倍。

# %%
def insertion_sort(a):
    a = list(a)
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def timed(func, data):
    start = time.perf_counter()
    try:
        func(data)
    except NotImplementedError:
        return None
    return (time.perf_counter() - start) * 1000


for n in [500, 1000, 2000]:
    data = [random.random() for _ in range(n)]
    row = [f"n = {n:>4}"]
    for label, func in [("插入排序", insertion_sort), ("合併排序", merge_sort), ("內建 sorted", sorted)]:
        ms = timed(func, data)
        row.append(f"{label} {'（尚未完成）' if ms is None else f'{ms:7.2f} 毫秒'}")
    print("　".join(row))

# %% [markdown]
# n 每變成兩倍，插入排序的時間大約變成四倍，合併排序只比兩倍多一點點。
# Python 內建的 `sorted` 使用 Timsort，它結合了合併排序與插入排序，又是用 C 語言寫成的，所以快得多。
#
# ## 接下來
#
# - CPE 題目：[UVa 10810 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10810_ultra_quicksort.py)
# - LeetCode：[88. Merge Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0088_merge_sorted_array.py)、[148. Sort List](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0148_sort_list.py)、[493. Reverse Pairs](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0493_reverse_pairs.py)
# - 下一本筆記本是 `ch02c-bubble-sort.ipynb`：一次只看相鄰的兩個數字，用逆序數的眼光重新認識它。
