# %% [markdown]
# # マージソート（Merge Sort）
#
# 対応する記事：[マージソート（Merge Sort）](https://algorithm.sectools.tw/ja/sorting/merge-sort/)
#
# 1. 「分ける」と「マージする」を文字で見る
# 2. `merge` を自分で書く：並んだ二つの list をマージする
# 3. `merge_sort` を自分で書く
# 4. チャレンジ：マージソートで転倒数を O(n log n) で数える（CPE のタイプ）
# 5. 小さな実験：O(n²) と O(n log n) はどれくらい違う？

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは動きを見る
#
# 右へ 1 段字下げするごとに、再帰が 1 段深くなっています。ここではひとまず Python に組みこまれた `heapq.merge` を借りてマージします。次の節で、自分で書いてみましょう。

# %%
import heapq


def merge_sort_trace(a, depth=0):
    pad = "    " * depth
    if len(a) <= 1:
        print(f"{pad}{a} は 1 つだけなので、もともと並んでいる")
        return list(a)
    mid = len(a) // 2
    print(f"{pad}分ける {a} → {a[:mid]} と {a[mid:]}")
    left = merge_sort_trace(a[:mid], depth + 1)
    right = merge_sort_trace(a[mid:], depth + 1)
    merged = list(heapq.merge(left, right))
    print(f"{pad}マージ {left} + {right} → {merged}")
    return merged


merge_sort_trace([38, 27, 43, 3, 9, 82, 10])

# %% [markdown]
# ## 2. 並んだ二つの list をマージする
#
# 指を 2 本用意して、`left` と `right` の先頭をそれぞれ指します。毎回 2 本の指が指している数を比べ、小さいほうを結果に入れて、その指を 1 つ先へ進めます。
# 片方を使い切ったら、もう片方に残ったものをそのまま後ろにつなげます。

# %% site
def merge(left, right):
    """left と right はどちらも小さい順に並んでいます。二つをマージした、並んだ新しい list を返します。"""
    ### BEGIN SOLUTION
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:       # 同じ大きさなら左を先に取ると、ソートが安定になる
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])           # 片方を使い切ったら、もう片方の残りをそのままつなげる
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
# ## 3. マージソート
#
# `merge` があれば、マージソートに残っているのは三つだけです。数が 1 つ（または 0 個）ならそのまま返す。そうでなければ半分に切り、それぞれを並べて、マージする。

# %% site
def merge_sort(a):
    """小さい順に並んだ新しい list を返します（a は書きかえません）。"""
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
# ## 4. チャレンジ：転倒数を O(n log n) で数える
#
# 転倒数とは、「前の数のほうが後ろの数より大きい」組の数です。いちばん素直な数え方は二重ループですべての組を確かめる方法で、O(n²) かかります。データが数十万件になると、もっと速い方法が必要です。
#
# 大事な観察：マージのとき、右側の `right[j]` が左側の `left[i]` より小さければ、`left[i:]` の数はどれも `right[j]` より大きいので、
# 一度に `len(left) - i` 組の転倒を数えられます。
#
# これはまさに、台湾のプログラミング検定 CPE の問題 [UVa 10810 Ultra-QuickSort](https://onlinejudge.org/external/108/10810.pdf) の解き方です。

# %%
def count_inversions(a):
    """i < j かつ a[i] > a[j] を満たす組 (i, j) が a に何組あるかを返します。O(n log n) で求めてください。"""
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
                cross += len(left) - i    # left[i:] はどれも right[j] より大きい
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
# 速さのテスト：O(n log n) で書けていれば、2 万個の数でもまたたく間に終わるはずです。O(n²) だと、しばらく待つことになります。

# %%
import time

big = [random.randint(0, 10**9) for _ in range(20000)]
try:
    start = time.perf_counter()
    result = count_inversions(big)
    print(f"2 万個の数の転倒数は {result:,}、かかった時間は {(time.perf_counter() - start) * 1000:.0f} ミリ秒")
except NotImplementedError:
    print("✏️ まず上の count_inversions を書いてから、このセルを実行してください。")

# %% [markdown]
# ## 5. 小さな実験：O(n²) と O(n log n) はどれくらい違う？
#
# 挿入ソート、あなたのマージソート、Python に組みこまれた `sorted` を並べて比べてみましょう。データ量は毎回 2 倍になります。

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
    for label, func in [("挿入ソート", insertion_sort), ("マージソート", merge_sort), ("組みこみの sorted", sorted)]:
        ms = timed(func, data)
        row.append(f"{label} {'（まだ書いていません）' if ms is None else f'{ms:7.2f} ミリ秒'}")
    print("　".join(row))

# %% [markdown]
# n が 2 倍になるたびに、挿入ソートの時間はおよそ 4 倍になり、マージソートは 2 倍を少し超えるだけです。
# Python に組みこまれた `sorted` は Timsort を使っています。マージソートと挿入ソートを組み合わせたもので、しかも C 言語で書かれているので、ずっと速いのです。
#
# ## 次へ
#
# - CPE の問題：[UVa 10810 の解答例](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10810_ultra_quicksort.py)（コメントは中国語）
# - LeetCode：[88. Merge Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0088_merge_sorted_array.py)、[148. Sort List](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0148_sort_list.py)、[493. Reverse Pairs](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0493_reverse_pairs.py)（解答例。コメントは中国語）
# - 次のノートブックは `ch02c-bubble-sort.ipynb` です。隣り合う二つの数だけを見る方法を、転倒数という目で見直します。
