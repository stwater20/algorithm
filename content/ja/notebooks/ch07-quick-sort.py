# %% [markdown]
# # クイックソート（Quick Sort）
#
# 対応する記事：[クイックソート（Quick Sort）](https://algorithm.sectools.tw/ja/sorting/quick-sort/)
#
# 1. 「分割」の各ステップを文字で見る
# 2. `partition` を自分で書く
# 3. `quick_sort` を自分で書く
# 4. チャレンジ：quickselect で k 番目に小さい数を見つける（LeetCode の定番）
# 5. 小さな実験：なぜピボットをランダムに選ぶのか
# 6. おまけ：重複した数が多いときの 3 分割（LeetCode 75 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. まず「分割」の動きを見る
#
# 右端の数をピボット（pivot）にします。`j` は左から右へ数を 1 つずつ調べ、`i` は「ピボットより小さい次の数を置く場所」を指します。

# %%
def partition_trace(a, lo, hi):
    pivot = a[hi]
    i = lo
    print(f"ピボット pivot = {pivot}、はじめ：{a}")
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            print(f"  j = {j}：{a[i]} は {pivot} より小さいので、位置 i = {i} へ → {a}")
            i += 1
        else:
            print(f"  j = {j}：{a[j]} は {pivot} より小さくないので、そのまま")
    a[i], a[hi] = a[hi], a[i]
    print(f"最後にピボットを位置 {i} へ → {a}")
    return i


partition_trace([7, 2, 9, 4, 1, 6], 0, 5)

# %% [markdown]
# ## 2. `partition` を自分で書く
#
# `a[hi]` をピボットにして、区間 `a[lo..hi]` を整えます。ピボットより小さいものを左に、それ以外を右に置き、最後にピボットのいる位置を返してください。

# %% site
def partition(a, lo, hi):
    """a[hi] をピボットにして a[lo..hi] を分割し、ピボットの最後の位置を返します。"""
    ### BEGIN SOLUTION
    pivot = a[hi]
    i = lo                              # i より左はすべて pivot より小さい
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]           # ピボットを定位置へ
    return i
    ### END SOLUTION

# %%
def partition_works(a, lo, hi):
    """partition の結果が「左はすべて小さく、右はすべて小さくない」になっているかを確かめます。"""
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
# ## 3. `quick_sort` を自分で書く
#
# 分割が終わると、ピボットはもう最終的な位置に立っています。あとは同じ方法で、その左と右の 2 つの区間をそれぞれ整えるだけです。

# %% site
def quick_sort(a, lo=0, hi=None):
    """クイックソートで a を小さい順に並べ（a を直接書き換え）、a を返します。"""
    if hi is None:
        hi = len(a) - 1
    ### BEGIN SOLUTION
    if lo < hi:
        p = partition(a, lo, hi)
        quick_sort(a, lo, p - 1)        # ピボットの左
        quick_sort(a, p + 1, hi)        # ピボットの右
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
# ## 4. チャレンジ：quickselect
#
# 「k 番目に小さい数」だけを知りたいなら、list 全体を並べる必要はありません。分割のあと、ピボットがどこに落ちたかを見ます。
# ちょうど k 番目なら見つかりました。k より左なら右半分だけを、右なら左半分だけを探せば十分です。
# 毎回半分だけを扱うので、平均 O(n) で済みます。LeetCode [215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) がまさにこのタイプです。
#
# ヒント：ランダムに選んだ位置を `a[hi]` と交換してから、あなたの `partition` を呼べば、最悪の場合を避けられます。

# %%
def quickselect(a, k):
    """a の中で k 番目に小さい数を返します（k は 0 から数えます）。もとの a は書き換えなくてかまいません。"""
    ### BEGIN SOLUTION
    a = list(a)
    lo, hi = 0, len(a) - 1
    while True:
        r = random.randint(lo, hi)      # ピボットをランダムに選び、最悪の場合を避ける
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
# ## 5. 小さな実験：なぜピボットをランダムに選ぶのか
#
# 比較の回数を数えてみます。データがすでに並んでいると、「いつも右端を選ぶ」方法は毎回いちばん大きい数を選んでしまい、とても偏った分割になります。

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
for label, data in {"ランダムに混ぜた": random.sample(range(n), n), "すでに並んでいる": list(range(n))}.items():
    fixed = quick_sort_comparisons(data, randomized=False)
    rand = quick_sort_comparisons(data, randomized=True)
    print(f"{label}：いつも右端 {fixed:>6,} 回の比較、ランダムなピボット {rand:>6,} 回の比較")
print(f"参考：n(n − 1) / 2 = {n * (n - 1) // 2:,}、n log₂ n ≈ {round(n * 8.64):,}")

# %% [markdown]
# 並んだデータに決まった位置のピボットを使うと、比較回数はちょうど n(n − 1) / 2、つまり最悪の O(n²) になります。ピボットをランダムに選べば、O(n log n) の水準に戻ります。
#
# ひとつ注意：Python の再帰の深さの上限は、標準でおよそ 1000 段です。最悪の場合、クイックソートの再帰の深さは n と同じになるので、
# 問題を解くときは必ずピボットをランダムに選ぶか、ループの形に書き直してください。

# %% [markdown]
# ## 6. おまけ：3 分割
#
# データに重複した数が多いときは、区間を「ピボットより小さい、ピボットと等しい、ピボットより大きい」の 3 つのグループに分けると、ずっと速くなります。
# ピボットと等しいグループは分け終わった時点で全部位置が確定するので、そのあと両側の再帰はもう触れなくて済みます。
#
# `partition3(a, lo, hi, pivot)` を書いてください。`a[lo..hi]` を整えて `(lt, gt)` を返し、
# `a[lo..lt-1]` はすべて `pivot` より小さく、`a[lt..gt]` はすべて `pivot` と等しく、`a[gt+1..hi]` はすべて `pivot` より大きくなるようにします。
#
# ヒント：3 つのポインタ `lt`、`i`、`gt` を使います。`a[i]` が小さければ `a[lt]` と交換して 2 つとも右へ。大きければ `a[gt]` と交換して `gt` を左へ進めますが、
# `i` はそのままです（交換で来た数はまだ見ていないので）。等しければ `i` だけを右へ進めます。
# LeetCode [75. Sort Colors](https://leetcode.com/problems/sort-colors/) は、値が 0、1、2 の 3 種類しかない特別な場合です。

# %%
def partition3(a, lo, hi, pivot):
    """a[lo..hi] を pivot より小さい・等しい・大きいの 3 グループに分け（pivot はこの区間にある値）、(lt, gt) を返します。"""
    ### BEGIN SOLUTION
    lt, i, gt = lo, lo, hi
    while i <= gt:
        if a[i] < pivot:
            a[lt], a[i] = a[i], a[lt]
            lt += 1
            i += 1
        elif a[i] > pivot:
            a[i], a[gt] = a[gt], a[i]
            gt -= 1                         # 来た数はまだ見ていないので、i はそのまま
        else:
            i += 1
    return lt, gt
    ### END SOLUTION

# %%
def partition3_works(a, lo, hi, pivot):
    """3 つのグループに正しく分かれているか、区間の外の数が動いていないかを確かめます。"""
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
# `partition3` があれば、3 分割のクイックソートは数行で書けます。ついでに「短いほうを先に再帰で処理し、長いほうはループに任せる」小技も使って、
# 再帰の深さを最大 log₂ n 段に抑えます。最後に、重複が大量にあるデータで 2 分割と 3 分割がどれだけ違うかを比べます。

# %%
import time


def quick_sort_3way(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    while lo < hi:
        lt, gt = partition3(a, lo, hi, a[random.randint(lo, hi)])
        if lt - lo < hi - gt:               # 左のほうが短い：左を再帰で処理し、右はループに任せる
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
    cases = {"全部同じ（n = 600）": [7] * 600, "値が 3 種類だけ（n = 600）": [random.randint(0, 2) for _ in range(600)]}
    for label, data in cases.items():
        print(f"{label}：2 分割 {timed_ms(quick_sort, data):6.1f} ミリ秒、3 分割 {timed_ms(quick_sort_3way, data):6.1f} ミリ秒")
    big = [random.randint(0, 2) for _ in range(200000)]
    ok = quick_sort_3way(list(big)) == sorted(big)
    print(f"値が 3 種類だけの数 20 万個を 3 分割で並べると：{'結果は正しいです' if ok else '結果が違います。もう一度確かめてみましょう'}。かかった時間は {timed_ms(quick_sort_3way, big):.0f} ミリ秒")
except NotImplementedError:
    print("✏️ 先に上の quick_sort と partition3 を書き上げてから、このセルを実行してください。")

# %% [markdown]
# 全部同じとき、2 分割では 1 回に 1 つの数しか位置が決まらず O(n²) ですが、3 分割は 1 回見るだけで終わります。
# （2 分割の n はあまり大きくできません。再帰の深さが n と同じになり、Python のおよそ 1000 段の上限を超えるとエラーになるからです。）
#
# ## 次に進むには
#
# - CPE の問題（CPE は台湾で行われている、UVa の問題を使うプログラミング能力検定です）：[UVa 10041 の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10041_vitos_family.py)
# - LeetCode：[75. Sort Colors](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0075_sort_colors.py)、[215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py)、[912. Sort an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0912_sort_an_array.py)（解答のコメントは中国語です）
# - 次のノートブックは `ch08-linear-time-sorting.ipynb` です。比較に頼らなくても並べられます。
