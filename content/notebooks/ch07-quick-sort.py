# %% [markdown]
# # 快速排序（Quick Sort）
#
# 搭配網站文章：[快速排序（Quick Sort）](https://algorithm.sectools.tw/sorting/quick-sort/)
#
# 1. 用文字看「分割」的每一步
# 2. 自己寫 `partition`
# 3. 自己寫 `quick_sort`
# 4. 挑戰：quickselect，找出第 k 小的數字（LeetCode 常考）
# 5. 小實驗：為什麼要隨機選基準點
# 6. 加碼：三向分割，對付大量重複的數字（LeetCode 75 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看「分割」怎麼動
#
# 以最右邊的數字當基準點（pivot）。`j` 從左到右檢查每個數字；`i` 標記著「下一個比基準點小的數字該放的位置」。

# %%
def partition_trace(a, lo, hi):
    pivot = a[hi]
    i = lo
    print(f"基準點 pivot = {pivot}，一開始：{a}")
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            print(f"  j = {j}：{a[i]} 比 {pivot} 小，換到位置 i = {i} → {a}")
            i += 1
        else:
            print(f"  j = {j}：{a[j]} 不比 {pivot} 小，留在原地")
    a[i], a[hi] = a[hi], a[i]
    print(f"最後把基準點放到位置 {i} → {a}")
    return i


partition_trace([7, 2, 9, 4, 1, 6], 0, 5)

# %% [markdown]
# ## 2. 自己寫 `partition`
#
# 以 `a[hi]` 為基準點，整理 `a[lo..hi]` 這一段：比基準點小的放左邊，其他的放右邊，最後回傳基準點所在的位置。

# %% site
def partition(a, lo, hi):
    """以 a[hi] 為基準點分割 a[lo..hi]，回傳基準點最後的位置。"""
    ### BEGIN SOLUTION
    pivot = a[hi]
    i = lo                              # i 左邊都是比 pivot 小的數字
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]           # 基準點歸位
    return i
    ### END SOLUTION

# %%
def partition_works(a, lo, hi):
    """檢查 partition 的結果是否符合「左邊都比較小、右邊都不比較小」。"""
    original, pivot = list(a), a[hi]
    p = partition(a, lo, hi)
    return (lo <= p <= hi and a[p] == pivot
            and all(x < pivot for x in a[lo:p])
            and all(x >= pivot for x in a[p + 1:hi + 1])
            and sorted(a[lo:hi + 1]) == sorted(original[lo:hi + 1])
            and a[:lo] == original[:lo] and a[hi + 1:] == original[hi + 1:])


def make_partition_case(rng):
    a = [rng.randint(0, 9) for _ in range(rng.randint(1, 12))]
    lo = rng.randint(0, len(a) - 1)
    return (a, lo, rng.randint(lo, len(a) - 1))


check(partition_works, [(([7, 2, 9, 4, 1, 6], 0, 5), True), (([5], 0, 0), True)], name="partition")
check(partition_works, random_cases(make_partition_case, lambda a, lo, hi: True), name="partition")

# %% [markdown]
# ## 3. 自己寫 `quick_sort`
#
# 分割完之後，基準點已經站在它最終的位置上；接著只要用同樣的方法，分別整理它左邊和右邊的兩段就好。

# %% site
def quick_sort(a, lo=0, hi=None):
    """用快速排序把 a 由小到大排好（直接修改 a），並回傳 a。"""
    if hi is None:
        hi = len(a) - 1
    ### BEGIN SOLUTION
    if lo < hi:
        p = partition(a, lo, hi)
        quick_sort(a, lo, p - 1)        # 基準點左邊
        quick_sort(a, p + 1, hi)        # 基準點右邊
    return a
    ### END SOLUTION

# %%
check(quick_sort, [
    (([],), []),
    (([7],), [7]),
    (([7, 2, 9, 4, 1, 6],), [1, 2, 4, 6, 7, 9]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([1, 2, 3, 4],), [1, 2, 3, 4]),
])
check(quick_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],), sorted))

# %% [markdown]
# ## 4. 挑戰：quickselect
#
# 如果只想知道「第 k 小的數字」，其實不需要把整個 list 排好。分割完之後，看看基準點落在哪裡：
# 剛好是第 k 個就找到了；在 k 的左邊，就只要往右半邊找；在右邊，就只要往左半邊找。
# 每次只處理一半，平均只需要 O(n)。LeetCode [215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) 就是這個題型。
#
# 提示：隨機挑一個位置和 `a[hi]` 交換，再呼叫你的 `partition`，可以避開最壞的情況。

# %%
def quickselect(a, k):
    """回傳 a 裡第 k 小的數字（k 從 0 開始數），不需要修改原本的 a。"""
    ### BEGIN SOLUTION
    a = list(a)
    lo, hi = 0, len(a) - 1
    while True:
        r = random.randint(lo, hi)      # 隨機挑基準點，避開最壞情況
        a[r], a[hi] = a[hi], a[r]
        p = partition(a, lo, hi)
        if p == k:
            return a[p]
        if p < k:
            lo = p + 1
        else:
            hi = p - 1
    ### END SOLUTION

# %%
check(quickselect, [(([5], 0), 5), (([3, 1, 2], 0), 1), (([3, 1, 2], 2), 3), (([4, 4, 1, 4], 2), 4)])
check(quickselect, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 30) for _ in range(rng.randint(1, 30))]),
    lambda a, k: sorted(a)[k],
))

# %% [markdown]
# ## 5. 小實驗：為什麼要隨機選基準點
#
# 我們數一數比較次數。資料已經排好時，「固定選最右邊」的做法每次都選到最大的數字，分割得非常不平均。

# %%
def quick_sort_comparisons(data, randomized):
    a = list(data)
    comparisons = 0

    def sort(lo, hi):
        nonlocal comparisons
        if lo >= hi:
            return
        if randomized:
            r = random.randint(lo, hi)
            a[r], a[hi] = a[hi], a[r]
        pivot, i = a[hi], lo
        for j in range(lo, hi):
            comparisons += 1
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        sort(lo, i - 1)
        sort(i + 1, hi)

    sort(0, len(a) - 1)
    return comparisons


n = 400
for label, data in {"隨機打亂": random.sample(range(n), n), "已經排好": list(range(n))}.items():
    fixed = quick_sort_comparisons(data, randomized=False)
    rand = quick_sort_comparisons(data, randomized=True)
    print(f"{label}：固定選最右邊 {fixed:>6,} 次比較；隨機選基準點 {rand:>6,} 次比較")
print(f"對照：n(n − 1) / 2 = {n * (n - 1) // 2:,}，n log₂ n ≈ {round(n * 8.64):,}")

# %% [markdown]
# 排好的資料加上固定的基準點，比較次數剛好是 n(n − 1) / 2，也就是最壞的 O(n²)；隨機選基準點之後，就回到 O(n log n) 的水準了。
#
# 一個小提醒：Python 預設的遞迴深度上限大約是 1000 層。最壞情況下，快速排序的遞迴深度會和 n 一樣大，
# 所以在解題時，請一定要隨機選基準點，或是改寫成迴圈版本。

# %% [markdown]
# ## 6. 加碼：三向分割
#
# 資料裡有很多重複的數字時，把一段分成「比基準點小、等於基準點、比基準點大」三群會快得多：
# 等於基準點的那一群，分完就全部就位，之後兩邊的遞迴都不用再碰它們。
#
# 請寫 `partition3(a, lo, hi, pivot)`：整理 `a[lo..hi]`，回傳 `(lt, gt)`，讓
# `a[lo..lt-1]` 都比 `pivot` 小、`a[lt..gt]` 都等於 `pivot`、`a[gt+1..hi]` 都比 `pivot` 大。
#
# 提示：用三個指標 `lt`、`i`、`gt`。`a[i]` 比較小就和 `a[lt]` 交換、兩個都往右；比較大就和 `a[gt]` 交換、`gt` 往左，
# 但 `i` 先不動（換過來的數字還沒看過）；一樣大就只有 `i` 往右。
# LeetCode [75. Sort Colors](https://leetcode.com/problems/sort-colors/) 就是只有 0、1、2 三種值的特例。

# %%
def partition3(a, lo, hi, pivot):
    """把 a[lo..hi] 分成小於、等於、大於 pivot 三群（pivot 是這一段裡的某個值），回傳 (lt, gt)。"""
    ### BEGIN SOLUTION
    lt, i, gt = lo, lo, hi
    while i <= gt:
        if a[i] < pivot:
            a[lt], a[i] = a[i], a[lt]
            lt += 1
            i += 1
        elif a[i] > pivot:
            a[i], a[gt] = a[gt], a[i]
            gt -= 1                         # 換過來的數字還沒看過，i 先不動
        else:
            i += 1
    return lt, gt
    ### END SOLUTION

# %%
def partition3_works(a, lo, hi, pivot):
    """檢查三群是否分對，而且這一段以外的數字都沒被動到。"""
    original = list(a)
    lt, gt = partition3(a, lo, hi, pivot)
    return (lo <= lt <= gt <= hi
            and all(x < pivot for x in a[lo:lt])
            and all(x == pivot for x in a[lt:gt + 1])
            and all(x > pivot for x in a[gt + 1:hi + 1])
            and sorted(a[lo:hi + 1]) == sorted(original[lo:hi + 1])
            and a[:lo] == original[:lo] and a[hi + 1:] == original[hi + 1:])


def make_partition3_case(rng):
    a = [rng.randint(0, 4) for _ in range(rng.randint(1, 15))]
    lo = rng.randint(0, len(a) - 1)
    hi = rng.randint(lo, len(a) - 1)
    return (a, lo, hi, a[rng.randint(lo, hi)])


check(partition3_works, [
    (([2, 0, 2, 1, 1, 0], 0, 5, 1), True),
    (([7, 7, 7], 0, 2, 7), True),
    (([3], 0, 0, 3), True),
    (([9, 5, 1, 5, 9], 1, 3, 5), True),
], name="partition3")
check(partition3_works, random_cases(make_partition3_case, lambda a, lo, hi, p: True), name="partition3")

# %% [markdown]
# 有了 `partition3`，三向分割的快速排序只要幾行。這裡順便用上「先遞迴處理比較短的一邊、比較長的一邊交給迴圈」的技巧，
# 讓遞迴深度最多只有 log₂ n 層。最後比一比：資料有大量重複時，兩路分割和三向分割差多少。

# %%
import time


def quick_sort_3way(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    while lo < hi:
        lt, gt = partition3(a, lo, hi, a[random.randint(lo, hi)])
        if lt - lo < hi - gt:               # 左邊比較短：遞迴處理左邊，右邊交給迴圈
            quick_sort_3way(a, lo, lt - 1)
            lo = gt + 1
        else:
            quick_sort_3way(a, gt + 1, hi)
            hi = lt - 1
    return a


def timed_ms(func, data):
    start = time.perf_counter()
    func(list(data))
    return (time.perf_counter() - start) * 1000


try:
    cases = {"全部一樣（n = 600）": [7] * 600, "只有 3 種值（n = 600）": [random.randint(0, 2) for _ in range(600)]}
    for label, data in cases.items():
        print(f"{label}：兩路分割 {timed_ms(quick_sort, data):6.1f} 毫秒；三向分割 {timed_ms(quick_sort_3way, data):6.1f} 毫秒")
    big = [random.randint(0, 2) for _ in range(200000)]
    ok = quick_sort_3way(list(big)) == sorted(big)
    print(f"三向分割排 20 萬個只有 3 種值的數字：{'結果正確' if ok else '結果不對，再檢查一下'}，花了 {timed_ms(quick_sort_3way, big):.0f} 毫秒")
except NotImplementedError:
    print("✏️ 先完成上面的 quick_sort 和 partition3，再回來執行這一格。")

# %% [markdown]
# 全部一樣的時候，兩路分割每次只能讓一個數字就位，是 O(n²)；三向分割看過一遍就結束了。
# （兩路分割的 n 不敢設太大：它的遞迴深度會等於 n，超過 Python 大約 1000 層的上限就會出錯。）
#
# ## 接下來
#
# - CPE 題目：[UVa 10041 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10041_vitos_family.py)
# - LeetCode：[75. Sort Colors](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0075_sort_colors.py)、[215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py)、[912. Sort an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0912_sort_an_array.py)
# - 下一本筆記本是 `ch08-linear-time-sorting.ipynb`：不靠比較，也能排序。
