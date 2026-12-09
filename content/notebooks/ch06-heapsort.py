# %% [markdown]
# # 堆積排序（Heapsort）
#
# 搭配網站文章：[堆積排序（Heapsort）](https://algorithm.sectools.tw/sorting/heapsort/)
#
# 1. 把陣列看成一棵樹：父母與孩子的位置
# 2. 自己寫 `sift_down`：往下調整
# 3. 自己寫 `build_max_heap` 與 `heap_sort`
# 4. 自己寫最大堆積的優先佇列：`heap_push`、`heap_pop_max`
# 5. 挑戰：資料一個一個進來，隨時回報第 k 大（LeetCode 703 題型）
# 6. 小實驗：由下往上建堆，真的只要 O(n) 嗎？

# %% [include] _check.py

# %% [markdown]
# ## 1. 把陣列看成一棵樹
#
# 用從 0 開始的位置：位置 `k` 的孩子在 `2k + 1` 和 `2k + 2`，父母在 `(k - 1) // 2`。
# 下面把一個最大堆積一層一層印出來，再列出每個位置的孩子。

# %%
import heapq


def parent(k):
    return (k - 1) // 2


def children(k, n):
    """位置 k 在長度 n 的堆積裡有哪些孩子（位置）。"""
    return [c for c in (2 * k + 1, 2 * k + 2) if c < n]


def show_tree(a):
    """把陣列一層一層印出來，看看它對應到哪一棵樹。"""
    level, start = 0, 0
    while start < len(a):
        row = a[start:start + 2 ** level]
        print(f"第 {level} 層（位置 {start}～{start + len(row) - 1}）：{row}")
        start += 2 ** level
        level += 1


def is_max_heap(a, n=None):
    """a 的前 n 個數字是不是最大堆積：每個父母都不比孩子小。"""
    n = len(a) if n is None else n
    return all(a[parent(k)] >= a[k] for k in range(1, n))


demo = [9, 4, 7, 3, 1, 2]
show_tree(demo)
for k in range(len(demo)):
    kids = [demo[c] for c in children(k, len(demo))]
    print(f"位置 {k} 的 {demo[k]}：孩子是 {kids if kids else '（沒有，它是葉子）'}")
print("是最大堆積嗎？", is_max_heap(demo))

# %% [markdown]
# ## 2. 自己寫 `sift_down`
#
# 前提：位置 `i` 的兩棵子樹都已經是最大堆積，只有 `a[i]` 自己可能太小。
# 做法：找出比較大的孩子，如果 `a[i]` 比它小就交換，然後在新的位置繼續，直到不用換或沒有孩子為止。
#
# 只看 `a[0..n-1]`（`n` 之後的部分當作不存在），並且回傳總共交換了幾次，第 6 節的小實驗會用到。

# %% site
def sift_down(a, i, n):
    """把 a[i] 在 a[0..n-1] 裡往下調整到對的位置（直接修改 a），回傳交換的次數。"""
    ### BEGIN SOLUTION
    swaps = 0
    while 2 * i + 1 < n:                    # i 還有孩子
        c = 2 * i + 1                       # 先假設左孩子比較大
        if c + 1 < n and a[c + 1] > a[c]:
            c += 1                          # 右孩子更大
        if a[c] <= a[i]:
            break                           # 已經符合最大堆積的規則
        a[i], a[c] = a[c], a[i]
        i = c
        swaps += 1
    return swaps
    ### END SOLUTION

# %%
def subtree(i, n):
    """位置 i 底下（包含 i）所有的位置。"""
    out, todo = [], [i]
    while todo:
        k = todo.pop()
        if k < n:
            out.append(k)
            todo += [2 * k + 1, 2 * k + 2]
    return set(out)


def sift_down_works(a, i, n):
    """呼叫你的 sift_down，檢查 i 底下是不是變成了最大堆積，而且其他位置都沒被動到。"""
    before = list(a)
    sift_down(a, i, n)
    inside = subtree(i, n)
    return (sorted(a) == sorted(before)
            and all(a[k] == before[k] for k in range(len(a)) if k not in inside)
            and all(a[parent(k)] >= a[k] for k in inside if k != i))


def make_sift_case(rng):
    """先做出一個合格的最大堆積，再把某個位置換成隨機的數字（通常太小）。"""
    a = [-x for x in (rng.randint(0, 50) for _ in range(rng.randint(1, 20)))]
    heapq.heapify(a)                        # 變號後的最小堆積，就是原本數字的最大堆積
    a = [-x for x in a]
    i = rng.randint(0, len(a) - 1)
    a[i] = rng.randint(0, 50)
    return (a, i, len(a))


# 先看交換次數：1 和 9 交換，再和 7 交換，總共 2 次
check(sift_down, [
    (([1, 9, 8, 7, 6, 5, 4], 0, 7), 2),
    (([9, 8, 7], 0, 3), 0),
    (([5], 0, 1), 0),
    (([2, 1, 30, 40], 0, 2), 0),            # 只看前 2 個：2 的孩子只有 1
])
check(sift_down_works, random_cases(make_sift_case, lambda a, i, n: True), name="sift_down")

# %% [markdown]
# ## 3. 自己寫 `build_max_heap` 與 `heap_sort`
#
# - 建堆：從最後一個有孩子的位置 `n // 2 - 1` 開始，由後往前，每個位置做一次 `sift_down`。
# - 排序：把樹根（最大值）和堆積的最後一格交換，堆積縮小一格，再對樹根做 `sift_down`。重複到只剩一個。

# %% site
def build_max_heap(a):
    """把 a 原地整理成最大堆積，回傳 a。"""
    ### BEGIN SOLUTION
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):     # 由下往上
        sift_down(a, i, n)
    return a
    ### END SOLUTION


def heap_sort(a):
    """用堆積排序把 a 由小到大排好（原地修改），回傳 a。"""
    ### BEGIN SOLUTION
    build_max_heap(a)
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]         # 最大的放到堆積的最後一格
        sift_down(a, 0, end)                # 堆積縮小一格，修補樹根
    return a
    ### END SOLUTION

# %%
def build_works(a):
    b = build_max_heap(list(a))
    return b is not None and is_max_heap(b) and sorted(b) == sorted(a)


check(build_works, [(([],), True), (([2, 9, 4, 7, 1, 8],), True), (([1, 2, 3, 4, 5, 6, 7],), True)], name="build_max_heap")
check(build_works, random_cases(lambda rng: ([rng.randint(0, 30) for _ in range(rng.randint(0, 30))],), lambda a: True),
      name="build_max_heap")
check(heap_sort, [
    (([],), []),
    (([7],), [7]),
    (([4, 1, 7, 3, 9, 2],), [1, 2, 3, 4, 7, 9]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([5, 4, 3, 2, 1],), [1, 2, 3, 4, 5]),
])
check(heap_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],), sorted))

# %% [markdown]
# ## 4. 最大堆積的優先佇列
#
# - `heap_push(h, x)`：把 `x` 接在最後面，只要它比父母大就往上換（往上浮）。
# - `heap_pop_max(h)`：記下樹根，把最後一個數字搬到樹根、縮短一格，再 `sift_down`。堆積是空的就回傳 `None`。
#
# 測試會模擬一連串的操作，並且在每一步之後檢查 `h` 還是不是最大堆積。

# %%
def heap_push(h, x):
    """把 x 放進最大堆積 h（直接修改 h）。"""
    ### BEGIN SOLUTION
    h.append(x)
    k = len(h) - 1
    while k > 0 and h[(k - 1) // 2] < h[k]:
        p = (k - 1) // 2
        h[k], h[p] = h[p], h[k]             # 比父母大，往上換
        k = p
    ### END SOLUTION


def heap_pop_max(h):
    """從最大堆積 h 取出並回傳最大值（直接修改 h）；h 是空的時候回傳 None。"""
    ### BEGIN SOLUTION
    if not h:
        return None
    top = h[0]
    last = h.pop()
    if h:
        h[0] = last                         # 最後一個搬到樹根
        sift_down(h, 0, len(h))
    return top
    ### END SOLUTION

# %%
def run_ops(ops):
    """依序執行操作：('push', x) 或 ('pop',)。回傳每次 pop 的結果；如果某一步之後不是堆積，回傳 '不是堆積了'。"""
    h, out = [], []
    for op in ops:
        if op[0] == "push":
            heap_push(h, op[1])
        else:
            out.append(heap_pop_max(h))
        if not is_max_heap(h):
            return "不是堆積了"
    return out


def run_ops_brute(ops):
    """對照組：用一個普通的 list，每次 pop 時找出最大值。"""
    items, out = [], []
    for op in ops:
        if op[0] == "push":
            items.append(op[1])
        else:
            out.append(items.pop(items.index(max(items))) if items else None)
    return out


def make_ops(rng):
    return ([("push", rng.randint(0, 40)) if rng.random() < 0.6 else ("pop",) for _ in range(rng.randint(1, 40))],)


check(run_ops, [
    (([("pop",)],), [None]),
    (([("push", 3), ("push", 8), ("push", 5), ("pop",), ("pop",), ("pop",), ("pop",)],), [8, 5, 3, None]),
    (([("push", 4), ("push", 4), ("pop",), ("push", 9), ("pop",), ("pop",)],), [4, 9, 4]),
], name="heap_push / heap_pop_max")
check(run_ops, random_cases(make_ops, run_ops_brute), name="heap_push / heap_pop_max")

# %% [markdown]
# ## 5. 挑戰：隨時回報第 k 大
#
# 數字一個一個到達。每到達一個，就要回報「到目前為止，第 k 大的數字是多少」（還不到 k 個時回報 `None`）。
# 這正是 LeetCode [703. Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/) 的題型；
# [347. Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) 也用得到同樣的想法。
#
# 提示：用 Python 的 `heapq`（最小堆積）維護「目前的前 k 名」，樹根 `h[0]` 就是第 k 大，也就是門檻。
# 新數字比門檻大，就用 `heapq.heapreplace` 把門檻換掉。每個數字只要 O(log k)。

# %%
def kth_largest_stream(k, stream):
    """回傳一個 list：第 i 個元素是 stream 前 i + 1 個數字裡的第 k 大（不足 k 個時是 None）。"""
    ### BEGIN SOLUTION
    h = []                                  # 最小堆積，最多放 k 個：目前的前 k 名
    out = []
    for x in stream:
        if len(h) < k:
            heapq.heappush(h, x)
        elif x > h[0]:
            heapq.heapreplace(h, x)         # 踢掉門檻，讓新數字進來
        out.append(h[0] if len(h) == k else None)
    return out
    ### END SOLUTION

# %%
def kth_largest_brute(k, stream):
    out = []
    for i in range(len(stream)):
        seen = sorted(stream[:i + 1], reverse=True)
        out.append(seen[k - 1] if len(seen) >= k else None)
    return out


check(kth_largest_stream, [
    ((1, []), []),
    ((1, [3, 1, 4]), [3, 3, 4]),
    ((3, [5, 2, 8, 1, 9, 6]), [None, None, 2, 2, 5, 6]),
    ((2, [7, 7, 7]), [None, 7, 7]),
])
check(kth_largest_stream, random_cases(
    lambda rng: (rng.randint(1, 5), [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]),
    kth_largest_brute,
))

# %% [markdown]
# ## 6. 小實驗：由下往上建堆，真的只要 O(n) 嗎？
#
# 我們拿「由小到大排好」的資料（對最大堆積來說最辛苦），比較兩種建堆方法的交換次數：
#
# - 由下往上：用你寫的 `sift_down`。
# - 一個一個放進去：每個新數字都要往上浮（這裡另外寫一個會數次數的版本）。

# %%
def swaps_bottom_up(data):
    a, total = list(data), 0
    for i in range(len(a) // 2 - 1, -1, -1):
        total += sift_down(a, i, len(a))
    return total


def swaps_one_by_one(data):
    h, total = [], 0
    for x in data:
        h.append(x)
        k = len(h) - 1
        while k > 0 and h[(k - 1) // 2] < h[k]:
            h[k], h[(k - 1) // 2] = h[(k - 1) // 2], h[k]
            k = (k - 1) // 2
            total += 1
    return total


try:
    for n in [1000, 10000, 100000]:
        data = list(range(n))
        up, one = swaps_bottom_up(data), swaps_one_by_one(data)
        print(f"n = {n:>6}：由下往上 {up:>8,} 次（約 {up / n:.2f} n）；一個一個放 {one:>9,} 次（約 {one / n:.2f} n）")
except (NotImplementedError, TypeError):
    print("✏️ 先完成上面的 sift_down（記得回傳交換次數），再回來執行這一格。")

# %% [markdown]
# 由下往上的交換次數一直停在 n 以下，n 變成 10 倍，次數也差不多變成 10 倍：這就是 O(n)。
# 一個一個放進去的做法，每個數字平均要浮上 log n 層左右，次數和 n 的比值會慢慢變大：這是 O(n log n)。
#
# ## 接下來
#
# - LeetCode：[347. Top K Frequent Elements](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0347_top_k_frequent_elements.py)、[703. Kth Largest Element in a Stream](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0703_kth_largest_element_in_a_stream.py)、[215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py)
# - 下一本筆記本是 `ch07-quick-sort.ipynb`：換一種完全不同的想法，先分成兩群，再各自排序。
