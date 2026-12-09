# %% [markdown]
# # 泡沫排序（Bubble Sort）
#
# 搭配網站文章：[泡沫排序（Bubble Sort）](https://algorithm.sectools.tw/sorting/bubble-sort/)
#
# 1. 用文字動畫看它怎麼動
# 2. 自己寫一次泡沫排序
# 3. 數一數交換次數（CPE 很常考）
# 4. 小實驗：最好與最壞的情況

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看它怎麼動
#
# `bubble_sort_trace` 會把每一次交換都印出來，`[ ]` 框起來的是剛剛交換的兩個數字。

# %%
def show(a, *marks):
    """把 list 印成一行，marks 指定的位置用 [ ] 框起來。"""
    return " ".join(f"[{x}]" if i in marks else f" {x} " for i, x in enumerate(a))


def bubble_sort_trace(a):
    a = list(a)
    n = len(a)
    print("一開始　　　", show(a))
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                print(f"第 {i + 1} 趟交換", show(a, j, j + 1))
        print(f"第 {i + 1} 趟結束", show(a), f"← 最後 {i + 1} 個已經就位")
        if not swapped:
            print("這一趟一次都沒有交換，代表已經排好了，提早結束。")
            break
    return a


bubble_sort_trace([5, 1, 4, 2, 8])

# %% [markdown]
# ## 2. 自己寫一次
#
# 請完成 `bubble_sort`：把 list 由小到大排好，並回傳它。
#
# 提示：兩層迴圈。外層決定「現在是第幾趟」，內層從左到右比較相鄰的兩個數字；如果一整趟都沒有交換，就可以提早結束。

# %% site
def bubble_sort(a):
    """把 list a 由小到大排好，並且回傳它（直接修改 a 也沒關係）。"""
    ### BEGIN SOLUTION
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):        # 最後 i 個已經就位，不用再比
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:                   # 一整趟都沒有交換：已經排好了
            break
    return a
    ### END SOLUTION


### BEGIN SOLUTION
print(bubble_sort([5, 1, 4, 2, 8]))       # [1, 2, 4, 5, 8]
### END SOLUTION
### BEGIN EXERCISE
### END EXERCISE

# %%
check(bubble_sort, [
    (([],), []),
    (([7],), [7]),
    (([2, 1],), [1, 2]),
    (([5, 1, 4, 2, 8],), [1, 2, 4, 5, 8]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([-2, 7, 0, -9],), [-9, -2, 0, 7]),
    (([1, 2, 3, 4],), [1, 2, 3, 4]),
    (([4, 3, 2, 1],), [1, 2, 3, 4]),
])
check(bubble_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 30))],), sorted))

# %% [markdown]
# ## 3. 數一數交換次數
#
# 泡沫排序每次只交換「相鄰」的兩個數字，所以它總共交換的次數，剛好就是「最少需要幾次相鄰交換，才能把資料排好」。
# 這個數字也等於資料裡「前面比後面大」的配對數量，叫做**逆序數**。
#
# CPE 的 [UVa 299 Train Swapping](https://onlinejudge.org/external/2/299.pdf) 和 [UVa 10327 Flip Sort](https://onlinejudge.org/external/103/10327.pdf) 問的正是這件事。

# %%
def count_swaps(a):
    """回傳用泡沫排序把 a 排好時，總共交換了幾次。"""
    ### BEGIN SOLUTION
    a = list(a)
    swaps = 0
    for i in range(len(a) - 1):
        for j in range(len(a) - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
    return swaps
    ### END SOLUTION

# %%
def inversions_brute(a):
    """最直接的算法：數一數有幾對「前面比後面大」的數字。"""
    return sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])


check(count_swaps, [
    (([],), 0),
    (([1, 2, 3],), 0),
    (([3, 2, 1],), 3),
    (([1, 3, 2],), 1),
    (([5, 1, 4, 2, 8],), 4),
    (([2, 2, 1],), 2),
])
check(count_swaps, random_cases(lambda rng: ([rng.randint(0, 9) for _ in range(rng.randint(0, 25))],), inversions_brute))

# %% [markdown]
# ## 4. 小實驗：最好與最壞的情況
#
# 我們幫泡沫排序加上一個計數器，看看它在不同的資料上，各要比較幾次。

# %%
def bubble_sort_comparisons(a):
    a = list(a)
    comparisons = 0
    for i in range(len(a) - 1):
        swapped = False
        for j in range(len(a) - 1 - i):
            comparisons += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return comparisons


n = 200
experiments = {
    "已經排好": list(range(n)),
    "完全反過來": list(range(n, 0, -1)),
    "隨機打亂": random.sample(range(n), n),
}
for label, data in experiments.items():
    print(f"{label}：比較了 {bubble_sort_comparisons(data):>6,} 次")
print(f"對照：n(n − 1) / 2 = {n * (n - 1) // 2:,}")

# %% [markdown]
# 已經排好的資料只需要比較 n − 1 次（多虧了 `swapped` 的提早結束），完全反過來的資料則需要 n(n − 1) / 2 次。
# 隨機的資料通常也很接近最壞的情況，這就是為什麼我們說泡沫排序是 O(n²)。
#
# ## 接下來
#
# - 試試看用你寫的 `count_swaps` 解 CPE 題目：[UVa 299 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva299_train_swapping.py)、[UVa 10327 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10327_flip_sort.py)。
# - 下一本筆記本是 `ch02d-binary-search.ipynb`：每猜一次，就排除一半。
