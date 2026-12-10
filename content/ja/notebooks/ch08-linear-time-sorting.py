# %% [markdown]
# # 線形時間ソート（Sorting in Linear Time）
#
# 対応する記事：[線形時間ソート](https://algorithm.sectools.tw/ja/sorting/linear-time-sorting/)
#
# 1. 小さな実験：挿入ソートはすべての並び方で何回比べる？下界 log₂(n!) と比べてみる
# 2. `counting_sort` を自分で書く：安定な計数ソート
# 3. `radix_sort` を自分で書く：一の位から始める基数ソート
# 4. `bucket_sort` を自分で書く：0 から 1 のあいだの小数
# 5. チャレンジ：並べたあとの隣り合う 2 数の差の最大値（LeetCode 164 のタイプ）を O(n) で
# 6. 小さな実験：理論上の O(n) は、Python で動かすとどうなる？

# %% [include] _check.py

# %% [markdown]
# ## 1. 比較ソートの下界を、実際に数えてみる
#
# n 個の数のあらゆる並び方を挿入ソートに入れて、比較の回数を数えます。
# いちばん回数の多い並び方が決定木の高さです。どんな比較ソートでも、最悪の場合が ⌈log₂(n!)⌉ を下回ることはありません。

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
    print(f"n = {n}：並び方 {math.factorial(n):>5} 通り、挿入ソートの比較は最大 {max(counts):>2} 回、"
          f"平均 {sum(counts) / len(counts):5.2f} 回、下界 ⌈log₂(n!)⌉ = {bound}")

# %% [markdown]
# n が小さいうちは、挿入ソートは下界からそれほど離れていません。n が大きくなるほど、挿入ソートの n(n − 1)/2 は log₂(n!) ≈ n log₂ n からどんどん離れていきます。
#
# ## 2. `counting_sort` を自分で書く
#
# `a` の各データのキー `key(x)` は、どれも 0 から `k` までの整数です。キーの小さい順に並べた**新しい** list を返してください。しかも**安定**にします。
# つまり、キーが同じデータは、もとの前後関係を保たなければなりません。
#
# 手順：各キーが何回出てくるか数える → 累積して「v 以下がいくつあるか」にする → `a` の最後から前へ向かって、各データを自分の席に置く。

# %% site
def counting_sort(a, k, key=lambda x: x):
    """key(x)（0..k の整数）で安定に並べ、新しい list を返します。"""
    ### BEGIN SOLUTION
    count = [0] * (k + 1)
    for x in a:
        count[key(x)] += 1                  # 各キーが何回出てくるか数える
    for v in range(1, k + 1):
        count[v] += count[v - 1]            # count[v]：キーが v 以下のデータの件数
    out = [None] * len(a)
    for x in reversed(a):                   # 後ろから置いて安定に保つ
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
# 安定性：点数（最初の項目）で並べ、同点の人はもとの順番を保つ
students = [(80, "あおい"), (95, "はると"), (80, "ゆい"), (60, "そうた"), (95, "さくら")]
check(counting_sort, [((students, 100, lambda s: s[0]), sorted(students, key=lambda s: s[0]))], name="counting_sort（安定性）")
check(counting_sort, random_cases(
    lambda rng: ([(rng.randint(0, 6), i) for i in range(rng.randint(0, 30))], 6, lambda p: p[0]),
    lambda a, k, key: sorted(a, key=key),   # Python の sorted は安定なので、比べる相手にちょうどよい
), name="counting_sort（安定性）")

# %% [markdown]
# ## 3. `radix_sort` を自分で書く
#
# `a` の数はすべて 0 以上の整数です。いちばん下の桁から始めて、各回「その桁の数字」で**安定**なソートを 1 回します（あなたの `counting_sort` をそのまま呼んでもいいですし、
# `base` 個のバケツを使ってもかまいません）。`base` は何進数かを表し、標準は 10 進数です。t 回目に見る桁は `(x // base**t) % base` です。
# 最大の数のその桁から上がすべて 0 になったら、終わりにできます。

# %% site
def radix_sort(a, base=10):
    """いちばん下の桁から始める基数ソートで、新しい list を返します。a の数はすべて 0 以上の整数です。"""
    ### BEGIN SOLUTION
    a = list(a)
    if not a:
        return a
    biggest, place = max(a), 1
    while biggest // place > 0:             # まだ見るべき上の桁がある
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
# ## 4. `bucket_sort` を自分で書く
#
# `xs` の数はすべて 0 以上 1 未満の小数です。`n = len(xs)` 個のバケツを用意し、`x` を `int(n * x)` 番のバケツに入れます。
# 各バケツをそれぞれ並べ（`sorted` を使っても、挿入ソートを自分で書いてもかまいません）、最後に順につなげます。

# %%
def bucket_sort(xs):
    """[0, 1) の範囲の小数を並べ、新しい list を返します。"""
    ### BEGIN SOLUTION
    n = len(xs)
    buckets = [[] for _ in range(n)]
    for x in xs:
        buckets[int(n * x)].append(x)       # ⌊n·x⌋ 番のバケツ
    out = []
    for b in buckets:
        out.extend(sorted(b))               # どのバケツも平均 1、2 個しか入っていない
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
# ## 5. チャレンジ：最大の間隔
#
# 0 以上の整数の列が与えられます。「小さい順に並べたとき、隣り合う 2 数の差の最大値」を返してください（数が 2 個未満なら 0 を返します）。
# これは LeetCode [164. Maximum Gap](https://leetcode.com/problems/maximum-gap/) のタイプの問題で、O(n) が求められるので、そのまま並べることはできません。
#
# ヒント（鳩の巣原理）：最小値を `lo`、最大値を `hi` とします。n 個の数のあいだには n − 1 個の間隔があり、長さの合計は `hi − lo` です。
# なので、最大の間隔は少なくとも平均以上です。`[lo, hi]` を幅 `size = max(1, (hi − lo) // (n − 1))` のバケツに切ると、
# 同じバケツの中の 2 数の差は必ず `size` 未満なので、答えにはなりえません。答えが現れるのは「あるバケツの最大値」と「次の空でないバケツの最小値」のあいだだけです。
# だから、各バケツは最小値と最大値だけを覚えておけば十分です。

# %%
def max_gap(nums):
    """並べたあとの隣り合う 2 数の差の最大値を、O(n) で返します。"""
    ### BEGIN SOLUTION
    n = len(nums)
    if n < 2:
        return 0
    lo, hi = min(nums), max(nums)
    if lo == hi:
        return 0
    size = max(1, (hi - lo) // (n - 1))     # バケツの幅は平均の間隔を超えない
    count = (hi - lo) // size + 1
    mins, maxs = [None] * count, [None] * count
    for x in nums:
        b = (x - lo) // size
        mins[b] = x if mins[b] is None else min(mins[b], x)
        maxs[b] = x if maxs[b] is None else max(maxs[b], x)
    best, prev = 0, lo
    for b in range(count):
        if mins[b] is not None:             # 空のバケツは飛ばす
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
# ## 6. 小さな実験：理論上の O(n) は、Python で動かすとどうなる？
#
# 0〜99 の整数 20 万個で、あなたが書いた `counting_sort`、`radix_sort` と、組み込みの `sorted` を比べます。

# %%
import random
import time

data = [random.randint(0, 99) for _ in range(200000)]
for label, func in [("counting_sort", lambda d: counting_sort(d, 99)), ("radix_sort", radix_sort), ("組み込みの sorted", sorted)]:
    try:
        start = time.perf_counter()
        result = func(data)
        ms = (time.perf_counter() - start) * 1000
        print(f"{label:>14}：{ms:7.1f} ミリ秒、{'結果は正しいです' if result == sorted(data) else '結果が違います。もう一度確かめてみましょう'}")
    except NotImplementedError:
        print(f"{label:>14}：✏️ 先に上の関数を書き上げてから、このセルを実行してください。")

# %% [markdown]
# 組み込みの `sorted` がやはりいちばん速く、何倍も速いことさえあるのに気づくかもしれません。これは理論が間違っているという意味ではありません。`sorted` は C 言語で書かれていて、
# 1 ステップあたりのコストが Python のループよりずっと小さいのです。しかも、重複が多いデータや一部が並んだデータには、特別な高速化の工夫もあります。
# アルゴリズムの増え方は大切ですが、定数も大切で、両方をあわせて見る必要があります。C/C++ で書いた計数ソートなら、このようなデータでふつうの比較ソートをはっきり上回ります。
#
# ## 次に進むには
#
# - CPE の問題（CPE は台湾で行われている、UVa の問題を使うプログラミング能力検定です）：[UVa 11462 Age Sort の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva11462_age_sort.py)（年齢は 1〜99 だけなので、計数ソートにぴったりです）
# - LeetCode：[164. Maximum Gap](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0164_maximum_gap.py)（解答のコメントは中国語です）
# - 次のノートブックは `ch09-order-statistics.ipynb` です。並べなくても、k 番目に小さい数は見つけられます。
