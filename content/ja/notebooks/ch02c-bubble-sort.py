# %% [markdown]
# # バブルソート（Bubble Sort）
#
# 対応する記事：[バブルソート（Bubble Sort）](https://algorithm.sectools.tw/ja/sorting/bubble-sort/)
#
# 1. 文字のアニメーションで動きを見る
# 2. バブルソートを自分で書いてみる
# 3. 交換の回数を数える（CPE によく出ます）
# 4. 小さな実験：最良の場合と最悪の場合

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは動きを見る
#
# `bubble_sort_trace` は交換のたびにその様子を表示します。`[ ]` で囲まれているのが、今交換した二つの数です。

# %%
def show(a, *marks):
    """list を 1 行で表示し、marks で指定した位置を [ ] で囲みます。"""
    return " ".join(f"[{x}]" if i in marks else f" {x} " for i, x in enumerate(a))


def bubble_sort_trace(a):
    a = list(a)
    n = len(a)
    print("はじめ　　　", show(a))
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                print(f"{i + 1} 回目の交換", show(a, j, j + 1))
        print(f"{i + 1} 回目の終了", show(a), f"← 最後の {i + 1} 個は位置が確定")
        if not swapped:
            print("この回は一度も交換がなかったので、もう並んでいます。早めに終わります。")
            break
    return a


bubble_sort_trace([5, 1, 4, 2, 8])

# %% [markdown]
# ## 2. 自分で書いてみる
#
# `bubble_sort` を完成させてください。list を小さい順に並べて、それを返します。
#
# ヒント：二重ループです。外側は「今は何回目の走査か」を決め、内側は左から右へ隣り合う二つの数を比べます。まる 1 回の走査で一度も交換がなければ、早めに終われます。

# %% site
def bubble_sort(a):
    """list a を小さい順に並べて返します（a を直接書きかえてもかまいません）。"""
    ### BEGIN SOLUTION
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):        # 最後の i 個はもう位置が確定しているので、比べなくてよい
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:                   # まる 1 回交換がなかった：もう並んでいる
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
# ## 3. 交換の回数を数える
#
# バブルソートは毎回「隣り合う」二つの数だけを交換します。だから交換の合計回数は、ちょうど「データを並べるのに、隣どうしの交換が最少で何回必要か」と同じになります。
# この数は、データのなかの「前の数のほうが後ろの数より大きい」組の数にも等しく、**転倒数**と呼ばれます。
#
# 台湾のプログラミング検定 CPE の [UVa 299 Train Swapping](https://onlinejudge.org/external/2/299.pdf) と [UVa 10327 Flip Sort](https://onlinejudge.org/external/103/10327.pdf) が聞いているのは、まさにこのことです。

# %%
def count_swaps(a):
    """バブルソートで a を並べたとき、交換が全部で何回起こるかを返します。"""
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
    """いちばん素直な数え方：「前の数のほうが後ろの数より大きい」組が何組あるかを数える。"""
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
# ## 4. 小さな実験：最良の場合と最悪の場合
#
# バブルソートにカウンターをつけて、データによって比較の回数がそれぞれ何回になるかを見てみましょう。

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
    "もう並んでいる": list(range(n)),
    "完全に逆順": list(range(n, 0, -1)),
    "ランダム": random.sample(range(n), n),
}
for label, data in experiments.items():
    print(f"{label}：比較した回数 {bubble_sort_comparisons(data):>6,} 回")
print(f"参考：n(n − 1) / 2 = {n * (n - 1) // 2:,}")

# %% [markdown]
# もう並んでいるデータは n − 1 回比べるだけで済み（`swapped` で早めに終われるおかげです）、完全に逆順のデータは n(n − 1) / 2 回必要です。
# ランダムなデータもたいてい最悪の場合にかなり近くなります。バブルソートが O(n²) だと言われるのはこのためです。
#
# ## 次へ
#
# - 自分で書いた `count_swaps` で CPE の問題を解いてみましょう：[UVa 299 の解答例](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva299_train_swapping.py)、[UVa 10327 の解答例](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10327_flip_sort.py)（コメントは中国語）。
# - 次のノートブックは `ch02d-binary-search.ipynb` です。1 回当てるたびに、半分を消していきます。
