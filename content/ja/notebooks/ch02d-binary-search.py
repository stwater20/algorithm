# %% [markdown]
# # 二分探索
#
# 対応する記事：[二分探索（Binary Search）](https://algorithm.sectools.tw/ja/searching/binary-search/)
#
# このノートブックでは、次のことをします。
#
# 1. まず一度追いかけてみる：lo、mid、hi がどう動くか
# 2. 標準的な二分探索 `binary_search` を書く
# 3. 重複した数を扱う：`lower_bound` と `upper_bound`
# 4. 答えについて二分探索する：整数の平方根
# 5. チャレンジ：トラックの最小積載量（LeetCode のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. まず一度追いかけてみる
#
# 下の小さな道具は、各回の lo、mid、hi を表示します。まず実行してみてから、自分の好きな数や目標に変えて試してみてください。

# %%
def trace(a, target):
    lo, hi = 0, len(a) - 1
    step = 0
    while lo <= hi:
        step += 1
        mid = (lo + hi) // 2
        if a[mid] == target:
            verdict = "ちょうど目標と同じ、見つかった"
        elif a[mid] < target:
            verdict = f"{target} より小さいので答えは右半分にしかない、lo を {mid + 1} へ"
        else:
            verdict = f"{target} より大きいので答えは左半分にしかない、hi を {mid - 1} へ"
        print(f"{step} 回目：lo = {lo}、hi = {hi}、mid = {mid}、a[mid] = {a[mid]}、{verdict}")
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    print(f"lo = {lo} が hi = {hi} の右へ出て、範囲が空になった：{target} は配列のなかにない。")
    return -1


scores = [12, 25, 31, 47, 58, 63, 77, 84, 91]
trace(scores, 77)
print()
trace(scores, 50)

# %% [markdown]
# 二つ目の例に注目してください。50 は見つかりませんでしたが、ループが終わったとき `lo` はちょうど 4 で止まっています。これは「50 を差しこむなら置くべき位置」です。
# この小さな観察が、第 3 節でとても役に立つ道具になります。
#
# ## 2. 標準的な二分探索
#
# `binary_search(a, target)` を完成させてください。`a` は小さい順に並んでいて、重複した数はありません。`target` が見つかればその位置を、見つからなければ −1 を返します。
# `a.index` や `in` は使わないでください。それだと一つずつ探すことになり、二分探索の意味がなくなってしまいます。

# %% site
def binary_search(a, target):
    """a は小さい順に並んでいて重複なし。target の位置を返し、見つからなければ -1 を返します。"""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a) - 1
    while lo <= hi:                  # 範囲 [lo, hi] にまだ数がある
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1             # mid とその左はどれも小さすぎる
        else:
            hi = mid - 1             # mid とその右はどれも大きすぎる
    return -1
    ### END SOLUTION

# %%
def linear_search(a, target):
    for i, x in enumerate(a):
        if x == target:
            return i
    return -1


def make_search(rng):
    a = sorted(rng.sample(range(-40, 40), rng.randint(0, 15)))
    return (a, rng.randint(-42, 42))


check(binary_search, [
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 77), 6),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 12), 0),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 91), 8),
    (([12, 25, 31, 47, 58, 63, 77, 84, 91], 50), -1),
    (([], 3), -1),
    (([5], 5), 0),
    (([5], 4), -1),
    (([5], 6), -1),
])
check(binary_search, random_cases(make_search, linear_search))

# %% [markdown]
# 本当に log₂ n 回くらいしか見ていないのでしょうか？最悪の場合に何回比べたかを数えてみましょう。

# %%
import math


def count_probes(a, target):
    lo, hi, probes = 0, len(a) - 1, 0
    while lo <= hi:
        probes += 1
        mid = (lo + hi) // 2
        if a[mid] == target:
            break
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return probes


for n in [100, 10_000, 1_000_000]:
    a = list(range(0, 2 * n, 2))
    worst = max(count_probes(a, t) for t in range(-1, 2 * n + 1, max(1, n // 500)))
    print(f"n = {n:>9,}：最大で {worst} 回見た、log₂ n ≈ {math.log2(n):.1f}")

# %% [markdown]
# ## 3. 重複した数があるとき：lower_bound と upper_bound
#
# 配列に同じ数がいくつもあると、標準的な書き方は「たまたま mid が最初に当たったもの」を返すだけです。
# 実際によく使われるのは、次の二つの「境目を探す」関数です。どちらも 0 から n までの位置を返します。
#
# - `lower_bound(a, x)`：値が **≥ x** になる最初の位置（すべて x より小さければ n を返す）。
# - `upper_bound(a, x)`：値が **> x** になる最初の位置（x より大きいものがなければ n を返す）。
#
# たとえば `a = [2, 4, 4, 4, 7, 9]` なら `lower_bound(a, 4) = 1`、`upper_bound(a, 4) = 4` で、
# 引き算するとちょうど 4 が出てくる回数の 3 になります。見つからないときは二つが等しくなります：`lower_bound(a, 5) = upper_bound(a, 5) = 4`。
#
# 書き方のかなめは、範囲を**半開区間** [lo, hi) と考えることです。はじめは lo = 0、hi = n。
# `a[mid] < x` なら mid とその左はどれも答えではないので `lo = mid + 1`。そうでなければ mid が答えかもしれないので `hi = mid`（1 を引かない）。
# lo == hi になると範囲が 1 点に縮み、そこが答えです。

# %% site
def lower_bound(a, x):
    """a[i] >= x となる最初の位置 i を返します。なければ len(a) を返します。"""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a)               # 探索範囲は [lo, hi)、答えは最大で len(a) になりうる
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1             # mid は小さすぎるので、答えは右側
        else:
            hi = mid                 # mid が答えかもしれないので残しておく
    return lo
    ### END SOLUTION


def upper_bound(a, x):
    """a[i] > x となる最初の位置 i を返します。なければ len(a) を返します。"""
    ### BEGIN SOLUTION
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:              # lower_bound との違いはここだけ：x と等しいときも右へ進む
            lo = mid + 1
        else:
            hi = mid
    return lo
    ### END SOLUTION

# %%
def lower_brute(a, x):
    for i, v in enumerate(a):
        if v >= x:
            return i
    return len(a)


def upper_brute(a, x):
    for i, v in enumerate(a):
        if v > x:
            return i
    return len(a)


def make_dup(rng):
    a = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 14)))
    return (a, rng.randint(-1, 10))


dup = [2, 4, 4, 4, 7, 9]
check(lower_bound, [((dup, 4), 1), ((dup, 5), 4), ((dup, 1), 0), ((dup, 9), 5), ((dup, 10), 6), (([], 3), 0)])
check(upper_bound, [((dup, 4), 4), ((dup, 5), 4), ((dup, 1), 0), ((dup, 9), 6), ((dup, 10), 6), (([], 3), 0)])
check(lower_bound, random_cases(make_dup, lower_brute))
check(upper_bound, random_cases(make_dup, upper_brute))

# %% [markdown]
# この二つの道具があれば、多くの問題が 1、2 行で済みます。ここでは三つの問いに答えてみましょう。
# ある数は何回出てくる？最初と最後に出てくるのはどこ（LeetCode 34 のタイプ）？差しこむならどこに置く（LeetCode 35 のタイプ）？

# %%
def first_and_last(a, x):
    left = lower_bound(a, x)
    if left == len(a) or a[left] != x:
        return (-1, -1)
    return (left, upper_bound(a, x) - 1)


try:
    marks = [3, 5, 5, 5, 8, 8, 12]
    for x in [5, 8, 6, 12]:
        print(f"{x:>2}：{upper_bound(marks, x) - lower_bound(marks, x)} 回出てくる、"
              f"最初と最後の位置 {first_and_last(marks, x)}、差しこむ位置 {lower_bound(marks, x)}")
except NotImplementedError:
    print("✏️ まず上の lower_bound と upper_bound を書いてから、このセルを実行してください。")

# %% [markdown]
# Python の標準ライブラリ `bisect` では、`bisect_left` が lower_bound、`bisect_right` が upper_bound にあたります。
# 競技プログラミングや仕事ではそのまま使ってかまいません。でも一度自分で書いてみると、境界をなぜこう決めるのかがわかるようになります。
#
# ## 4. 答えについて二分探索する：整数の平方根
#
# 二分探索は、配列のなかを探すときだけのものではありません。問題に「ある点まではずっと NO、その点から先はずっと YES」という単調な性質があれば、
# 二分探索でその境目を見つけられます。
#
# `int_sqrt(x)` を完成させてください。r² ≤ x となる最大の整数 r を返します（x ≥ 0）。たとえば `int_sqrt(10) = 3`、`int_sqrt(16) = 4` です。
# LeetCode 69 のタイプです。`math.sqrt` や `** 0.5` は使わないでください。浮動小数点数は、とても大きな x で誤差が出ます。
#
# ヒント：「r² ≤ x か？」という問いの答えは、r = 0, 1, 2, … に対して「YES、YES、…、YES、NO、NO、…」となります。
# 探すのは**最後の** YES です。範囲を [0, x] とし、mid を右寄りにとってください：`mid = (lo + hi + 1) // 2`。
# こうすれば `lo = mid` としても、その場でぐるぐる回り続けません。

# %%
def int_sqrt(x):
    """r * r <= x となる最大の整数 r を返します。"""
    ### BEGIN SOLUTION
    lo, hi = 0, x                    # 答えは必ず [lo, hi] にある（x = 0 か 1 なら答えは x）
    while lo < hi:
        mid = (lo + hi + 1) // 2     # 右寄りの中点：lo = mid としても範囲はちゃんと縮む
        if mid * mid <= x:
            lo = mid                 # mid は条件を満たすので、答えは mid かそれより大きい
        else:
            hi = mid - 1             # mid は大きすぎる
    return lo
    ### END SOLUTION

# %%
import math as _math

check(int_sqrt, [((0,), 0), ((1,), 1), ((2,), 1), ((10,), 3), ((16,), 4), ((99,), 9),
                 ((2 ** 31 - 1,), 46340), ((10 ** 30,), 10 ** 15), ((10 ** 30 - 1,), 10 ** 15 - 1)])
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 10 ** rng.randint(1, 18)),), _math.isqrt))

# %% [markdown]
# 10³⁰ ほど大きな数でも、およそ log₂(10³⁰) ≈ 100 回で見つかります。
#
# ## 5. チャレンジ：トラックの最小積載量
#
# ある物流会社が、一列に並んだ荷物を順番どおりに送り出します。`weights[i]` は i 番目の荷物の重さです。毎日 1 台のトラックを出し、
# まだ送っていない荷物を**順番どおりに** 1 つずつ積んでいきます。トラックの積載量 `cap` を超えないかぎり積み続け、積めなくなったら翌日に回します。
# `days` 日以内に送り終えるには、トラックの積載量は最小でいくつ必要でしょうか？
#
# これは LeetCode 1011（Capacity To Ship Packages Within D Days）のタイプで、875 のバナナを食べる問題と同じ考え方です。
#
# 二つのステップに分けましょう。
#
# 1. まず `days_needed(weights, cap)` を書きます。積載量が cap のとき、上のルールで何日かかるか。
# 2. 「cap で足りるか？」の答えは、cap が大きくなるにつれて「NO、NO、…、YES、YES」となります。答えは少なくとも `max(weights)`（そうでないといちばん重い荷物が積めない）、
#    多くても `sum(weights)`（1 日で全部送れる）です。この範囲で**最初の** YES を探します。

# %%
def days_needed(weights, cap):
    """積載量 cap のトラックで荷物を順番どおりに積むと、送り終えるのに何日かかるか？（cap >= max(weights) とします）"""
    ### BEGIN SOLUTION
    days, load = 1, 0
    for w in weights:
        if load + w > cap:           # 今日はもう積めないので、明日のトラックへ
            days += 1
            load = 0
        load += w
    return days
    ### END SOLUTION


def min_capacity(weights, days):
    """days 日以内にすべての荷物を送るのに必要な最小の積載量を返します。weights には荷物が 1 つ以上あり、days >= 1 です。"""
    ### BEGIN SOLUTION
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if days_needed(weights, mid) <= days:
            hi = mid                 # mid で足りるので、答えは mid かそれより小さい
        else:
            lo = mid + 1             # mid では足りない
    return lo
    ### END SOLUTION

# %%
def min_capacity_brute(weights, days):
    cap = max(weights)
    while days_needed_brute(weights, cap) > days:
        cap += 1
    return cap


def days_needed_brute(weights, cap):
    """別の書き方：1 日分の荷物をまとめて切り出す。"""
    days, i = 0, 0
    while i < len(weights):
        days += 1
        load = 0
        while i < len(weights) and load + weights[i] <= cap:
            load += weights[i]
            i += 1
    return days


def make_ship(rng):
    weights = [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]
    return (weights, rng.randint(1, len(weights)))


check(days_needed, [(([3, 5, 2, 6, 4], 8), 3), (([3, 5, 2, 6, 4], 7), 4), (([3, 5, 2, 6, 4], 10), 2), (([3, 5, 2, 6, 4], 20), 1), (([7], 7), 1)])
check(days_needed, random_cases(lambda rng: (lambda w: (w, rng.randint(max(w), sum(w))))(
    [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]), days_needed_brute))
check(min_capacity, [(([3, 5, 2, 6, 4], 3), 8), (([3, 5, 2, 6, 4], 2), 10), (([3, 5, 2, 6, 4], 1), 20), (([3, 5, 2, 6, 4], 5), 6), (([9], 1), 9)])
check(min_capacity, random_cases(make_ship, min_capacity_brute))

# %% [markdown]
# なぜこう二分探索してよいのでしょうか？かなめは**単調性**です。積載量 c のトラックで days 日以内に送り終えられるなら、もっと積載量の大きいトラックで同じように積めば、
# 毎日積める量はむしろ増えるので、やはり送り終えられます。この一文をはっきり言えさえすれば、「答えについての二分探索」は正しいのです。
#
# 全体の時間は O(n log S) です。n は荷物の数、S は重さの合計で、二分探索が約 log₂ S 回、各回で日数を O(n) で計算します。
#
# ## 次へ
#
# - LeetCode：[704. Binary Search](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0704_binary_search.py)、[35. Search Insert Position](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0035_search_insert_position.py)、[34. Find First and Last Position of Element in Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0034_find_first_and_last_position_of_element_in_sorted_array.py)、[33. Search in Rotated Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0033_search_in_rotated_sorted_array.py)、[875. Koko Eating Bananas](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0875_koko_eating_bananas.py)、[69. Sqrt(x)](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0069_sqrtx.py)、[278. First Bad Version](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0278_first_bad_version.py)（解答例。コメントは中国語）
# - 台湾のプログラミング検定 CPE の問題：[UVa 10474 の解答例](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10474_where_is_the_marble.py)（並べてから、各問い合わせを lower_bound で探します。コメントは中国語）
# - 次のノートブックは `ch03-big-o.ipynb` です。「log n は n よりずっと小さい」といった言い方を、O・Ω・Θ で正確に表します。
