# %% [markdown]
# # アルゴリズム入門：正しさを証明し、速さを数える
#
# 対応する記事：[アルゴリズム入門](https://algorithm.sectools.tw/ja/basics/getting-started/)
#
# このノートブックでは、記事に出てきた三つの道具を自分の手で使ってみます。
#
# 1. ループ不変条件：「どの回でも成り立つ一文」を `assert` にして、プログラム自身に確かめさせる
# 2. RAM モデル：挿入ソートの各行が何回実行されたかを数える
# 3. 最良・最悪・平均の場合：公式を実験で確かめる
# 4. 分割統治法と漸化式：マージソートと、その漸化式 T(n)
# 5. チャレンジ：ループ不変条件一つで株の売買問題を解く（LeetCode のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. ループ不変条件
#
# 記事の `find_max` のループ不変条件は「各回の始まりに、best は a[0..i−1] のなかで最大の数である」でした。
# この一文は、そのまま `assert` に書けます。どこかの回で成り立たなくなれば、プログラムが止まって教えてくれます。
# （実際に提出するプログラムでは、時間がかかるのでこうしたチェックはふつう残しません。でも学習やデバッグのときには、とても便利です。）

# %%
def find_max_checked(a):
    best = a[0]
    for i in range(1, len(a)):
        assert best == max(a[:i]), "不変条件が成り立たなくなった"   # 各回の始まりに 1 回確かめる
        if a[i] > best:
            best = a[i]
    assert best == max(a)                              # 終了：i が最後まで進んだので、不変条件に代入
    return best


print(find_max_checked([23, 8, 41, 17, 56, 32, 9, 44]))

# %% [markdown]
# 挿入ソートでも同じことができます。その不変条件には「a[0..i−1] はもう並んでいる」と「それはちょうどもとの先頭 i 個の数である」という二つの条件があります。

# %% site
def insertion_sort(a):
    original = list(a)
    for i in range(1, len(a)):
        # 不変条件：a[0..i−1] はもとの先頭 i 個を並べたもの
        assert a[:i] == sorted(original[:i])
        key, j = a[i], i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]          # key より大きいものは右へ一つずれる
            j -= 1
        a[j + 1] = key
    assert a == sorted(original)     # 終了：配列全体が並んだ
    return a


print(insertion_sort([31, 12, 45, 7, 26, 50, 19]))

# %% [markdown]
# ### 練習 1：2 番目に大きい数
#
# `second_largest(a)` を書いてください。`a` を小さい順に並べたときの、後ろから 2 番目の数を返します（`a` には少なくとも 2 つの数があります。
# 最大の数が 2 回出てくるなら、2 番目に大きいのはその数自身です。たとえば `[5, 9, 9]` の答えは 9 です）。
#
# 決まり：左から右へ**1 回だけ**進むこと。並べ替えてはいけませんし、`max` や `sorted` も使えません。
#
# ヒント：`first ≥ second` となる二つの変数を使い、次のループ不変条件を満たすようにします。
# 「各回の始まりに、`first` と `second` は a[0..i−1] を並べたときの大きいほうから二つの数である。」
# 初期化では、まず a[0] と a[1] でこの二つを決めます。維持では、新しい a[i] がどの三つの位置に入りうるかを考えてみましょう。

# %%
def second_largest(a):
    """sorted(a)[-2] を返します。ただし 1 回だけ進み、並べ替えはしません。"""
    ### BEGIN SOLUTION
    first, second = max(a[0], a[1]), min(a[0], a[1])   # 初期化：a[0..1] を見た
    for i in range(2, len(a)):
        x = a[i]
        if x >= first:               # 新しい最大値。もとの最大値は 2 番目に下がる
            first, second = x, first
        elif x > second:             # 二つの間に入るので、2 番目だけを入れ替える
            second = x
        # それ以外：x は second より小さいので、どちらも動かさなくてよい
    return second
    ### END SOLUTION

# %%
check(second_largest, [
    (([3, 7],), 3),
    (([7, 3],), 3),
    (([5, 9, 9],), 9),
    (([23, 8, 41, 17, 56, 32, 9, 44],), 44),
    (([4, 4, 4],), 4),
    (([-5, -2, -9],), -5),
    (([1, 2, 3, 4, 5],), 4),
    (([5, 4, 3, 2, 1],), 4),
])
check(second_largest, random_cases(
    lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(2, 12))],),
    lambda a: sorted(a)[-2],
))

# %% [markdown]
# ## 2. 1 行ずつコストを数える
#
# 記事では、挿入ソートを 1 行で一つのことだけをする形に書き、2 行目から 8 行目までの実行回数を表にしました。
#
# ```
# 1  def insertion_sort(a):
# 2      for i in range(1, len(a)):
# 3          key = a[i]
# 4          j = i - 1
# 5          while j >= 0 and a[j] > key:
# 6              a[j + 1] = a[j]
# 7              j -= 1
# 8          a[j + 1] = key
# ```
#
# 数え方のルールは記事と同じです。
#
# - 2 行目の `for` は各回の始まりに 1 回判定し、最後に「次の i はもうない」とわかる判定がもう 1 回あるので、全部で n 回です。
# - 5 行目の `while` は、判定するたびに 1 回と数えます。最後の成り立たなかった判定も含みます。
#
# `insertion_counts(a)` を書いてください。実際に挿入ソートを（`a` のコピーの上で）動かし、長さ 7 の list を返します。
# 中身は順に、2、3、4、5、6、7、8 行目がそれぞれ何回実行されたかです。`a` には少なくとも 1 つの数があります。

# %%
def insertion_counts(a):
    """[2 行目, 3 行目, ..., 8 行目] の実行回数を返します。"""
    ### BEGIN SOLUTION
    a = list(a)
    cnt = [0] * 7
    for i in range(1, len(a)):
        cnt[0] += 1                  # 2 行目：この回の始まりの判定
        key = a[i]
        cnt[1] += 1                  # 3 行目
        j = i - 1
        cnt[2] += 1                  # 4 行目
        while True:
            cnt[3] += 1              # 5 行目：判定するたびに 1 回
            if not (j >= 0 and a[j] > key):
                break
            a[j + 1] = a[j]
            cnt[4] += 1              # 6 行目
            j -= 1
            cnt[5] += 1              # 7 行目
        a[j + 1] = key
        cnt[6] += 1                  # 8 行目
    cnt[0] += 1                      # 2 行目：最後の「次の i はもうない」という判定
    return cnt
    ### END SOLUTION

# %% [markdown]
# 答えはどう確かめればよいでしょう？ここでは別の考え方で同じ数を計算します。i 回目に右へずれるのは、ちょうど「a[i] の左にある、a[i] より大きい数」です。
# なので、各位置について左にある自分より大きい数を全部足すと（これが転倒数で、バブルソートのノートブックでまた出会います）、6 行目と 7 行目の回数になります。
# 5 行目は、各回でずらす回数より 1 回多く判定します。

# %%
def counts_by_formula(a):
    n = len(a)
    shifts = sum(1 for i in range(n) for j in range(i) if a[j] > a[i])
    return [n, n - 1, n - 1, shifts + (n - 1), shifts, shifts, n - 1]


check(insertion_counts, [
    (([24, 9, 37, 15, 8, 42, 30],), [7, 6, 6, 15, 9, 9, 6]),
    (([1, 2, 3, 4, 5, 6, 7],), [7, 6, 6, 6, 0, 0, 6]),       # 最良の場合：合計 31 = 5n − 4
    (([7, 6, 5, 4, 3, 2, 1],), [7, 6, 6, 27, 21, 21, 6]),    # 最悪の場合：合計 94
    (([42],), [1, 0, 0, 0, 0, 0, 0]),
    (([3, 1, 2, 5, 4],), [5, 4, 4, 7, 3, 3, 4]),
])
check(insertion_counts, random_cases(
    lambda rng: ([rng.randint(0, 30) for _ in range(rng.randint(1, 12))],),
    counts_by_formula,
))

# %% [markdown]
# ## 3. 最良・最悪・平均の場合
#
# 記事では公式から、各行のコストを 1 とすると、最良の場合は 5n − 4、最悪の場合は (3/2)n² + (7/2)n − 4 になると計算しました。
# 自分の `insertion_counts` で確かめてから、乱数の実験で「平均の場合」のずらす回数が n(n − 1)/4 に近いかどうかも見てみましょう。

# %%
import random

try:
    for n in [5, 10, 20, 40]:
        best = sum(insertion_counts(list(range(n))))
        worst = sum(insertion_counts(list(range(n, 0, -1))))
        print(f"n = {n:>2}：最良 {best:>5}（公式 {5 * n - 4:>5}）、最悪 {worst:>5}（公式 {(3 * n * n + 7 * n - 8) // 2:>5}）")

    print()
    rng = random.Random(2)
    for n in [10, 20, 40, 80]:
        trials = 2000
        total = 0
        for _ in range(trials):
            perm = list(range(n))
            rng.shuffle(perm)
            total += insertion_counts(perm)[4]       # 6 行目の回数 = ずらした回数
        print(f"n = {n:>2}：ランダムな並びでの平均のずらす回数 {total / trials:8.1f}、n(n − 1)/4 = {n * (n - 1) / 4:8.1f}")
except NotImplementedError:
    print("✏️ まず上の insertion_counts を書いてから、このセルを実行してください。")

# %% [markdown]
# 平均のずらす回数は、最悪の場合の n(n − 1)/2 のおよそ半分ですが、それでも n² のオーダーです。
# 「なぜちょうど半分なのか」は、第 5 章の確率的解析できちんと説明します。
#
# ## 4. 分割統治法と漸化式
#
# 下は記事のマージソートです。`merge` は毎ステップ、二つの束のいちばん上の数だけを見て、小さいほうを取ります。
# そのループ不変条件は「各ステップの始まりに、`out` には二つの束のうち最も小さいいくつかの数が入っていて、もう並んでいる」です。

# %% site
def merge(left, right):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:      # 等しいときは左を取って、安定を保つ
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]  # 片方の束がなくなったら、もう片方をそのままつなげる


def merge_sort(a):
    if len(a) <= 1:                  # 1 つだけ：もう切らなくてよい
        return a
    mid = (len(a) + 1) // 2          # 左半分は ⌈n/2⌉ 個
    left = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    return merge(left, right)


print(merge([3, 15, 24], [8, 9, 30, 37]))
print(merge_sort([24, 9, 37, 15, 8, 42, 30]))

# %% [markdown]
# ### 練習 2：マージソートの漸化式
#
# 記事では、マージソートのステップ数を次の漸化式で表しました。
#
# - T(1) = 1
# - T(n) = T(⌈n/2⌉) + T(⌊n/2⌋) + n（n ≥ 2 のとき）
#
# `merge_sort_work(n)` を書いて T(n) を計算してください。再帰で書くのがいちばん素直です。⌈n/2⌉ は Python では `(n + 1) // 2`、⌊n/2⌋ は `n // 2` と書けます。

# %%
def merge_sort_work(n):
    """漸化式どおりに T(n) を返します。"""
    ### BEGIN SOLUTION
    if n <= 1:
        return 1
    return merge_sort_work((n + 1) // 2) + merge_sort_work(n // 2) + n
    ### END SOLUTION

# %% [markdown]
# 確かめる方法は、記事に出てきた再帰木です。部分問題の大きさを 1 層ずつ書き出し、大きさ s の節点はそれ自身で s ステップ（大きさ 1 なら 1 ステップ）かかるとして、全部を足します。

# %%
def work_by_tree(n):
    total, level = 0, [n]
    while level:
        total += sum(level)                       # この層の各節点は「自分の大きさ」だけステップを使う（大きさ 1 でもちょうど 1）
        level = [half for s in level if s > 1 for half in ((s + 1) // 2, s // 2)]
    return total


check(merge_sort_work, [((1,), 1), ((2,), 4), ((3,), 8), ((6,), 22), ((8,), 32), ((11,), 50), ((16,), 80)])
check(merge_sort_work, random_cases(lambda rng: (rng.randint(1, 3000),), work_by_tree))

# %%
import math

try:
    print("n が 2 のべき乗なら、T(n) はちょうど n log₂ n + n になるはずです：")
    for k in range(1, 11):
        n = 2 ** k
        print(f"  n = {n:>4}：T(n) = {merge_sort_work(n):>6}、n log₂ n + n = {n * k + n:>6}")
    print("\n挿入ソートの最悪の場合と比べてみましょう（各行のコストは 1）：")
    for n in [8, 64, 1000, 10 ** 6]:
        ins = (3 * n * n + 7 * n - 8) // 2
        print(f"  n = {n:>9,}：挿入ソートの最悪 {ins:>16,}、マージソート {merge_sort_work(n):>12,}")
except NotImplementedError:
    print("✏️ まず上の merge_sort_work を書いてから、このセルを実行してください。")

# %% [markdown]
# ## 5. チャレンジ：安く買って高く売る
#
# `prices[d]` は、ある株の d 日目の価格です。ある日に買って、そのあとのある日に売ります（どちらも 1 回だけ）。最大でいくら儲けられるでしょうか？
# どう買っても儲からなければ 0 を返します。これは LeetCode [121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) のタイプです。
#
# すべての（買う日, 売る日）の組を試すと O(n²) かかります。1 回だけ進む O(n) の版を書き、そのループ不変条件をよく考えてみてください。
#
# 「各回の始まりに（d 日目を見る前に）、`lowest` は prices[0..d−1] のなかで最も安い価格で、`best` は最初の d 日のなかだけで売買したときの最大の儲けである。」
#
# 維持のステップでは、こう考えます。d 日目に売るなら、いちばんよい買い日はいつでしょうか？

# %%
def max_profit(prices):
    """1 回だけ売買したときの最大の儲けを返します。儲からなければ 0 を返します。"""
    ### BEGIN SOLUTION
    if not prices:
        return 0
    lowest, best = prices[0], 0      # 初期化：0 日目だけを見た。まだ売れない
    for d in range(1, len(prices)):
        best = max(best, prices[d] - lowest)   # d 日目に売るなら、いちばんよい買い日はそれまでで最も安い日
        lowest = min(lowest, prices[d])
    return best                      # 終了：すべての日を見終えた
    ### END SOLUTION

# %%
def max_profit_brute(prices):
    best = 0
    for buy in range(len(prices)):
        for sell in range(buy + 1, len(prices)):
            best = max(best, prices[sell] - prices[buy])
    return best


check(max_profit, [
    (([8, 3, 6, 1, 5, 4],), 4),       # 3 日目に 1 で買い、4 日目に 5 で売る
    (([9, 7, 4, 2],), 0),             # ずっと値下がりするので、買わない
    (([2, 4, 1, 7],), 6),             # 最安値は後ろにあるが、そのあとにもっと高い価格がある
    (([5],), 0),
    (([],), 0),
    (([3, 3, 3],), 0),
])
check(max_profit, random_cases(
    lambda rng: ([rng.randint(1, 50) for _ in range(rng.randint(0, 15))],),
    max_profit_brute,
))

# %% [markdown]
# 維持のステップの 2 行の順番に注意してください。まず「それまで」の最安値で今日売ったときの儲けを計算し、それから最安値を更新します。
# 先に最安値を更新すると、同じ日に買って売ることになりかねません。結果はたまたま間違いになりません（儲けは 0）が、不変条件がはっきり言えなくなってしまいます。
#
# ## 次へ
#
# - LeetCode：[121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)（第 5 節のチャレンジのタイプ）、[147. Insertion Sort List](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0147_insertion_sort_list.py)、[912. Sort an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0912_sort_an_array.py)（解答例。コメントは中国語）
# - 次のノートブックは `ch02a-insertion-sort.ipynb` です。挿入ソートをもっと手になじませ、データがほぼ並んでいるときにどれだけ速いかを見ます。
