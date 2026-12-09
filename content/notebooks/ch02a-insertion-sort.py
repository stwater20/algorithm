# %% [markdown]
# # 插入排序（Insertion Sort）
#
# 搭配網站文章：[插入排序（Insertion Sort）](https://algorithm.sectools.tw/sorting/insertion-sort/)
#
# 1. 用文字動畫看它怎麼動
# 2. 自己寫一次插入排序
# 3. 把一個數字插進排好的 list
# 4. 挑戰：一邊讀資料，一邊回報中位數（CPE 題型）
# 5. 小實驗：資料越接近排好，它就越快

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看它怎麼動
#
# 直線 `|` 左邊是「已經排好的手牌」，右邊是還沒拿起來的牌。每一行代表插入了一張新牌。

# %%
def insertion_sort_trace(a):
    a = list(a)
    print("一開始　 ", *a[:1], "|", *a[1:])
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
        print(f"插入 {key:>2}　", *a[: i + 1], "|", *a[i + 1:])
    return a


insertion_sort_trace([8, 3, 6, 1, 7, 2])

# %% [markdown]
# ## 2. 自己寫一次
#
# 請完成 `insertion_sort`：把 list 由小到大排好，並回傳它。
#
# 提示：從第二個數字開始，把它記在 `key` 裡；往左看，比 `key` 大的數字就往右讓一格，最後把 `key` 放進空出來的位置。

# %% site
def insertion_sort(a):
    """把 list a 由小到大排好並回傳。像整理撲克牌一樣，一張一張插進左邊排好的部分。"""
    ### BEGIN SOLUTION
    for i in range(1, len(a)):
        key = a[i]                # 手上拿起的這張牌
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]       # 比 key 大的往右讓一格
            j -= 1
        a[j + 1] = key            # 放進空出來的位置
    return a
    ### END SOLUTION


### BEGIN SOLUTION
print(insertion_sort([8, 3, 6, 1, 7, 2]))   # [1, 2, 3, 6, 7, 8]
### END SOLUTION
### BEGIN EXERCISE
### END EXERCISE

# %%
check(insertion_sort, [
    (([],), []),
    (([7],), [7]),
    (([2, 1],), [1, 2]),
    (([8, 3, 6, 1, 7, 2],), [1, 2, 3, 6, 7, 8]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([1, 2, 3, 4],), [1, 2, 3, 4]),
    (([4, 3, 2, 1],), [1, 2, 3, 4]),
])
check(insertion_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 30))],), sorted))

# %% [markdown]
# ## 3. 把一個數字插進排好的 list
#
# 插入排序的每一輪，其實都在做同一件事：「把一個數字插進已經排好的 list」。我們把這個動作獨立出來寫成函式，等一下的挑戰題會用到它。

# %%
def insert_sorted(sorted_list, x):
    """sorted_list 已經由小到大排好。把 x 插進正確的位置（直接修改它），並回傳這個 list。"""
    ### BEGIN SOLUTION
    sorted_list.append(x)
    j = len(sorted_list) - 2
    while j >= 0 and sorted_list[j] > x:
        sorted_list[j + 1] = sorted_list[j]
        j -= 1
    sorted_list[j + 1] = x
    return sorted_list
    ### END SOLUTION


check(insert_sorted, [
    (([], 5), [5]),
    (([1, 3, 5], 4), [1, 3, 4, 5]),
    (([1, 3, 5], 0), [0, 1, 3, 5]),
    (([1, 3, 5], 9), [1, 3, 5, 9]),
    (([2, 2], 2), [2, 2, 2]),
])
check(insert_sorted, random_cases(
    lambda rng: (sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 12))), rng.randint(0, 20)),
    lambda s, x: sorted(s + [x]),
))

# %% [markdown]
# Python 其實內建了做同一件事的工具：`bisect.insort`。它用二分搜尋找位置，所以找位置只要 O(log n)；
# 不過插入時後面的元素還是要往後挪，整體仍是 O(n)。

# %%
import bisect

data = [1, 4, 9]
bisect.insort(data, 5)
print(data)   # [1, 4, 5, 9]

# %% [markdown]
# ## 4. 挑戰：一邊讀資料，一邊回報中位數
#
# 數字一個一個送進來。每收到一個數字，就要回報「目前為止所有數字的中位數」。
# 數量是偶數時，中位數取中間兩個數字的平均，並且無條件捨去成整數。
#
# 這正是 CPE 題目 [UVa 10107 What is the Median?](https://onlinejudge.org/external/101/10107.pdf) 的核心。
# 提示：維持一個一直排好的 list，每收到一個數字就用 `insert_sorted` 插進去。

# %%
def running_medians(nums):
    """依序讀入 nums，每讀一個就記下目前的中位數，最後回傳這些中位數。"""
    ### BEGIN SOLUTION
    seen = []
    medians = []
    for x in nums:
        insert_sorted(seen, x)
        k = len(seen)
        if k % 2 == 1:
            medians.append(seen[k // 2])
        else:
            medians.append((seen[k // 2 - 1] + seen[k // 2]) // 2)
    return medians
    ### END SOLUTION

# %%
def running_medians_brute(nums):
    result = []
    for k in range(1, len(nums) + 1):
        s = sorted(nums[:k])
        result.append(s[k // 2] if k % 2 else (s[k // 2 - 1] + s[k // 2]) // 2)
    return result


check(running_medians, [
    (([],), []),
    (([5, 15, 1, 3],), [5, 10, 5, 4]),
    (([2, 2, 2],), [2, 2, 2]),
    (([10, 1],), [10, 5]),
])
check(running_medians, random_cases(lambda rng: ([rng.randint(0, 100) for _ in range(rng.randint(0, 20))],), running_medians_brute))

# %% [markdown]
# ## 5. 小實驗：資料越接近排好，它就越快
#
# 插入排序「讓位」的次數，剛好等於資料裡順序顛倒的配對數量。我們準備四種資料，看看讓位次數和時間差了多少。

# %%
import time


def insertion_sort_shifts(a):
    a = list(a)
    shifts = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
            shifts += 1
        a[j + 1] = key
    return shifts


n = 1500
nearly = list(range(n))
for _ in range(10):                       # 只弄亂一點點
    k = random.randrange(n - 1)
    nearly[k], nearly[k + 1] = nearly[k + 1], nearly[k]

datasets = {
    "已經排好": list(range(n)),
    "幾乎排好": nearly,
    "隨機打亂": random.sample(range(n), n),
    "完全反過來": list(range(n, 0, -1)),
}
for label, data in datasets.items():
    start = time.perf_counter()
    shifts = insertion_sort_shifts(data)
    print(f"{label}：讓位 {shifts:>9,} 次，花了 {(time.perf_counter() - start) * 1000:7.1f} 毫秒")

# %% [markdown]
# 幾乎排好的資料只需要讓位十次左右，幾乎是一瞬間；完全反過來的資料則要讓位超過一百萬次。
# 這就是為什麼很多內建排序，在處理小片段或幾乎排好的資料時，會改用插入排序。
#
# ## 接下來
#
# - CPE 題目：[UVa 10107 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10107_what_is_the_median.py)
# - LeetCode：[147. Insertion Sort List 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0147_insertion_sort_list.py)
# - 下一本筆記本是 `ch02b-merge-sort.ipynb`：先拆開，再合起來。
