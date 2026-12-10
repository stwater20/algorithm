# %% [markdown]
# # 動的計画法（Dynamic Programming）
#
# サイトの解説記事：[動的計画法（Dynamic Programming）](https://algorithm.sectools.tw/ja/techniques/dynamic-programming/)
#
# 1. まずは「同じ計算の繰り返し」がどれほど大変かを見る：フィボナッチ数の呼び出し回数
# 2. `cut_rod` を書く：棒の切り分けをボトムアップで表に埋め、切り方を復元する
# 3. `lcs` を書く：最長共通部分列の表を埋めてから、表をたどって戻る
# 4. 見てみよう：連鎖行列積では括弧をどう付けるか
# 5. チャレンジ：最少の硬貨の枚数（LeetCode 322 のタイプ）
# 6. チャレンジ：編集距離（LeetCode 72 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは「同じ計算の繰り返し」がどれほど大変かを見る
#
# フィボナッチ数は F(n) = F(n − 1) + F(n − 2) です。定義どおりに再帰で書くと、同じ F(k) を何度も何度も計算することになります。
# 下では 2 つの書き方の呼び出し回数を数えます。1 つは単純な再帰、もう 1 つは「メモ」（memo）を加えて、一度求めた答えを書き留めておく書き方です。

# %%
def fib_naive(n, counter):
    counter[0] += 1
    if n <= 1:
        return n
    return fib_naive(n - 1, counter) + fib_naive(n - 2, counter)


def fib_memo(n, memo, counter):
    counter[0] += 1
    if n in memo:                # メモにあれば、そのまま使う
        return memo[n]
    answer = n if n <= 1 else fib_memo(n - 1, memo, counter) + fib_memo(n - 2, memo, counter)
    memo[n] = answer             # 求めたら書き留める
    return answer


for n in [10, 20, 25]:
    c1, c2 = [0], [0]
    value = fib_naive(n, c1)
    fib_memo(n, {}, c2)
    print(f"F({n}) = {value:>6}：単純な再帰では {c1[0]:>7,} 回の呼び出し、メモ化するとたった {c2[0]:>3} 回")

# %% [markdown]
# 単純な再帰の呼び出し回数はほぼ指数的に増えます（n が 1 増えるごとに、およそ 1.6 倍）。メモ化すると呼び出し回数は 2n − 1 回で、線形に収まります。
# これが動的計画法のいちばん大事な考え方です。**同じ部分問題は、一度だけ計算する。**
#
# Python には `functools.lru_cache`（3.9 以降なら `functools.cache`）という便利な道具もあり、関数に付けるだけで答えを自動的に覚えてくれます。
# ただし再帰が深くなりすぎると、Python の標準ではおよそ 1000 段という上限にぶつかります。そのため問題を解くときは「ボトムアップ」のループに書き直すことがよくあります。次の節ではそうします。

# %% [markdown]
# ## 2. 棒の切り分け
#
# 長さ n の棒を、いくつかに切り分けて売ることができます。`prices[i]` は長さ i の 1 本の値段です（`prices[0]` はいつも 0）。
# `cut_rod(prices, n)` を書いて、`(最高でいくらで売れるか, いちばん良い切り方の 1 つ)` を返してください。切り方は各部分の長さを並べた list で表します。たとえば `[2, 3, 3]` です。
#
# ヒント：
# - `best[j]` は長さ j の棒を最高でいくらで売れるかを表し、`best[0] = 0` です。
# - 長さ j の棒で最初に長さ i（1 ≤ i ≤ j）を切り取ると、残りの部分は最高で `best[j - i]` で売れます。なので `best[j] = max(prices[i] + best[j - i])` です。
# - `first[j]` に「いちばん良い最初の切り取りの長さ」を記録しておけば、最後に n から順にたどって戻るだけで切り方を復元できます。

# %% site
def cut_rod(prices, n):
    """(長さ n の棒を最高でいくらで売れるか, いちばん良い切り方の 1 つ) を返します。prices[i] は長さ i の値段で、prices[0] = 0 です。"""
    ### BEGIN SOLUTION
    r = [0] * (n + 1)              # r[j]：長さ j の最高値。r[0] = 0
    s = [0] * (n + 1)              # s[j]：r[j] を達成するときの最初の切り取りの長さ
    for j in range(1, n + 1):      # 短いほうから。必要な r[j - i] はもう求まっている
        best = -1
        for i in range(1, j + 1):  # 最初に長さ i を切り取る
            if prices[i] + r[j - i] > best:
                best = prices[i] + r[j - i]
                s[j] = i
        r[j] = best
    pieces, k = [], n              # 「最初の切り取り」を順にたどって、切り方を復元する
    while k > 0:
        pieces.append(s[k])
        k -= s[k]
    return r[n], pieces
    ### END SOLUTION

# %%
def cut_rod_report(prices, n):
    """返ってきた切り方の長さを足すと本当に n になり、売り上げが返ってきた金額と一致するかを確かめます。"""
    value, pieces = cut_rod(prices, n)
    return value, sum(pieces) == n, sum(prices[p] for p in pieces) == value


def cut_rod_brute(prices, n):
    """総当たり：すべての切り方を試します（長さ n の切り方は全部で 2 の n − 1 乗通りあります）。"""
    if n == 0:
        return 0
    return max(prices[i] + cut_rod_brute(prices, n - i) for i in range(1, n + 1))


def make_rod_case(rng):
    n = rng.randint(0, 11)
    prices = [0] + [rng.randint(1, 30) for _ in range(max(n, 1))]
    return (prices, n)


my_prices = [0, 2, 5, 9, 10, 14, 17, 19, 22]   # サイトの解説記事で使っている価格表
check(cut_rod_report, [
    ((my_prices, 8), (23, True, True)),
    ((my_prices, 4), (11, True, True)),
    ((my_prices, 1), (2, True, True)),
    ((my_prices, 0), (0, True, True)),
    (([0, 1, 5, 6], 3), (6, True, True)),
], name="cut_rod")
check(cut_rod_report, random_cases(make_rod_case, lambda p, n: (cut_rod_brute(p, n), True, True)), name="cut_rod")

# %%
try:
    for n in range(1, 9):
        value, pieces = cut_rod(my_prices, n)
        print(f"長さ {n}：最高 {value:>2} 円、切り方 {pieces}")
except NotImplementedError:
    print("✏️ 先に上の cut_rod を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 3. 最長共通部分列（LCS）
#
# 部分列（subsequence）とは、文字列から「いくつかの文字を選び出し、順番は変えずに並べた」文字列のことです。たとえば `"ONE"` は `"STONE"` の部分列です。
# `lcs(x, y)` を書いて、x と y の最長共通部分列を**1 つ**（文字列で）返してください。答えが 1 つとは限りませんが、どれを返しても正解です。
#
# ヒント：
# - `c[i][j]` は「x の先頭 i 文字」と「y の先頭 j 文字」の LCS の長さです。0 行目と 0 列目はすべて 0 です。
# - `x[i - 1] == y[j - 1]` なら `c[i][j] = c[i - 1][j - 1] + 1`、そうでなければ `c[i][j] = max(c[i - 1][j], c[i][j - 1])` です。
# - 表を埋めたら `(len(x), len(y))` から戻っていきます。2 つの文字が同じならその文字を受け取って左上へ、違うなら大きいほうへ進みます。

# %% site
def lcs(x, y):
    """x と y の最長共通部分列を 1 つ返します。"""
    ### BEGIN SOLUTION
    m, n = len(x), len(y)
    c = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                c[i][j] = c[i - 1][j - 1] + 1          # 最後の文字どうしをペアにする
            else:
                c[i][j] = max(c[i - 1][j], c[i][j - 1])
    picked, i, j = [], m, n
    while i > 0 and j > 0:                             # 右下から左上へ戻る
        if x[i - 1] == y[j - 1]:
            picked.append(x[i - 1])
            i, j = i - 1, j - 1
        elif c[i - 1][j] >= c[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(picked))
    ### END SOLUTION

# %%
def is_subsequence(s, t):
    """s は t の部分列でしょうか？"""
    it = iter(t)
    return all(ch in it for ch in s)


def lcs_report(x, y):
    s = lcs(x, y)
    return len(s), is_subsequence(s, x), is_subsequence(s, y)


def lcs_length_brute(x, y):
    """総当たり：x の部分列をすべて書き出し、どれが y の部分列でもあるかを調べます。"""
    best = 0
    for mask in range(1 << len(x)):
        s = "".join(x[i] for i in range(len(x)) if mask >> i & 1)
        if len(s) > best and is_subsequence(s, y):
            best = len(s)
    return best


check(lcs_report, [
    (("STONE", "LONGEST"), (3, True, True)),
    (("", "ABC"), (0, True, True)),
    (("ABC", "XYZ"), (0, True, True)),
    (("AAAA", "AA"), (2, True, True)),
    (("慢慢來比較快", "快樂比較慢來"), (2, True, True)),   # 漢字の文字列でも同じように動きます
], name="lcs")
check(lcs_report, random_cases(
    lambda rng: ("".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9))),
                 "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9)))),
    lambda x, y: (lcs_length_brute(x, y), True, True),
), name="lcs")

# %% [markdown]
# ## 4. 見てみよう：連鎖行列積
#
# いくつもの行列を掛け合わせるとき、括弧の付け方を変えても結果は同じですが、「掛け算を何回するか」は大きく変わります。`dims` の隣り合う 2 つの数が 1 つの行列の大きさです。
# `dims = [5, 4, 6, 2, 7]` は、A1 が 5×4、A2 が 4×6、A3 が 6×2、A4 が 2×7 という意味です。
# `cost[i][j]` は Ai から Aj までを掛け合わせるのに必要な最少の掛け算の回数で、「鎖の長さ」の短いほうから順に表を埋めます。このセルは完成した例なので、そのまま実行してください。

# %%
def matrix_chain(dims):
    n = len(dims) - 1                       # 行列の個数
    cost = [[0] * n for _ in range(n)]
    split = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):          # 短い鎖から先に、長い鎖をあとで
        for i in range(n - length + 1):
            j = i + length - 1
            cost[i][j] = float("inf")
            for k in range(i, j):           # 最後の掛け算は Ak と Ak+1 のあいだで行う
                c = cost[i][k] + cost[k + 1][j] + dims[i] * dims[k + 1] * dims[j + 1]
                if c < cost[i][j]:
                    cost[i][j], split[i][j] = c, k
    return cost, split


def parenthesize(split, i, j):
    if i == j:
        return f"A{i + 1}"
    k = split[i][j]
    return f"({parenthesize(split, i, k)} {parenthesize(split, k + 1, j)})"


dims = [5, 4, 6, 2, 7]
cost, split = matrix_chain(dims)
print("最少の掛け算の回数：", cost[0][-1])
print("いちばん良い括弧の付け方：", parenthesize(split, 0, len(dims) - 2))
print("比べてみると、左から順に掛ける ((A1 A2) A3) A4 では", 5 * 4 * 6 + 5 * 6 * 2 + 5 * 2 * 7, "回かかります")

# %% [markdown]
# ## 5. チャレンジ：最少の硬貨の枚数
#
# 何種類かの硬貨の額面（どれも無限にあります）と金額が与えられます。ちょうどその金額にするには、最少で何枚の硬貨が必要でしょうか。作れないときは −1 を返します。
# これはまさに LeetCode [322. Coin Change](https://leetcode.com/problems/coin-change/) のタイプの問題です。
#
# ヒント：`need[a]` は金額 a を作るのに必要な最少の枚数です。最後の 1 枚が額面 c の硬貨なら、その前に a − c を作っておく必要があるので、
# `need[a] = min(need[a - c] + 1)` を、c ≤ a となるすべての額面について最小値をとります。

# %%
def min_coins(coins, amount):
    """amount を作るのに必要な最少の硬貨の枚数を返します。作れなければ -1 を返します。"""
    ### BEGIN SOLUTION
    INF = float("inf")
    need = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and need[a - c] + 1 < need[a]:
                need[a] = need[a - c] + 1
    return -1 if need[amount] == INF else need[amount]
    ### END SOLUTION

# %%
def min_coins_brute(coins, amount):
    """総当たり：1 段ずつ試します。k 段目は硬貨を k 枚使ったことを表します（実は幅優先探索です）。"""
    reach, k = {0}, 0
    while reach:
        if amount in reach:
            return k
        reach = {s + c for s in reach for c in coins if s + c <= amount}
        k += 1
    return -1


check(min_coins, [
    (([1, 5, 10, 50], 68), 6),
    (([1, 3, 4], 6), 2),
    (([4], 6), -1),
    (([7], 0), 0),
    (([2, 5], 11), 4),
])
check(min_coins, random_cases(
    lambda rng: (rng.sample(range(1, 13), rng.randint(1, 4)), rng.randint(0, 40)),
    min_coins_brute,
))

# %% [markdown]
# ## 6. チャレンジ：編集距離
#
# 文字列 a を文字列 b に変えます。1 回の操作で「1 文字を挿入する」「1 文字を削除する」「1 文字を別の文字に置き換える」のどれかができるとき、最少で何回の操作が必要でしょうか。
# これは LeetCode [72. Edit Distance](https://leetcode.com/problems/edit-distance/) のタイプの問題で、スペルチェックや DNA の比較を支える基本的な道具でもあります。
#
# ヒント：`d[i][j]` は a の先頭 i 文字を b の先頭 j 文字に変えるのに必要な最少の操作回数です。`d[i][0] = i`（すべて削除）、`d[0][j] = j`（すべて挿入）です。
# 最後の文字が同じなら手間はかからないので `d[i][j] = d[i - 1][j - 1]`。違うなら、削除・挿入・置き換えの 3 つのうちいちばん安いものを選んで 1 を足します。

# %%
def edit_distance(a, b):
    """a を b に変えるのに必要な最少の操作回数を返します（挿入・削除・置き換えはそれぞれ 1 回と数えます）。"""
    ### BEGIN SOLUTION
    m, n = len(a), len(b)
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        d[i][0] = i
    for j in range(n + 1):
        d[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                d[i][j] = d[i - 1][j - 1]
            else:
                d[i][j] = 1 + min(d[i - 1][j],        # a の最後の文字を削除する
                                  d[i][j - 1],        # 最後に b の最後の文字を挿入する
                                  d[i - 1][j - 1])    # a の最後の文字を b の最後の文字に置き換える
    return d[m][n]
    ### END SOLUTION

# %%
def edit_distance_brute(a, b):
    """メモなしの再帰：3 つの選択肢をそのまま全部試します（とても短い文字列にしか使えません）。"""
    if not a:
        return len(b)
    if not b:
        return len(a)
    if a[-1] == b[-1]:
        return edit_distance_brute(a[:-1], b[:-1])
    return 1 + min(edit_distance_brute(a[:-1], b), edit_distance_brute(a, b[:-1]), edit_distance_brute(a[:-1], b[:-1]))


check(edit_distance, [
    (("", ""), 0),
    (("abc", ""), 3),
    (("", "xy"), 2),
    (("weekend", "weekday"), 3),
    (("演算法", "算法"), 1),          # 漢字でも 1 文字ずつ数えます
    (("慢慢來", "快快來"), 2),
    (("stone", "longest"), 5),
])
check(edit_distance, random_cases(
    lambda rng: ("".join(rng.choice("ab") for _ in range(rng.randint(0, 5))),
                 "".join(rng.choice("abc") for _ in range(rng.randint(0, 5)))),
    edit_distance_brute,
))

# %% [markdown]
# このノートブックの 4 つの問題を振り返ってみると、どれもよく似た書き方をしています。
#
# 1. まず、表の 1 マスが何を表すかを決める（「先頭 i 文字と先頭 j 文字」「金額 a」「長さ j」）。
# 2. 「最後の一手」にどんな選択肢があるかをはっきりさせ、1 マスとそれより小さいマスとの関係を書く。
# 3. 「必要なマスはもう求まっている」順番で、表を埋めていく。
# 4. 最適解そのものが必要なら、「そのとき何を選んだか」も記録しておき、最後にたどって戻る。
#
# ## 次に学ぶこと
#
# - CPE の問題（CPE は台湾で行われている、UVa の問題を使うプログラミング能力検定です）：[UVa 674 の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva674_coin_change.py)、[UVa 10405 の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10405_longest_common_subsequence.py)（解答のコメントは中国語です）
# - LeetCode：[72. Edit Distance](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0072_edit_distance.py)、[300. Longest Increasing Subsequence](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0300_longest_increasing_subsequence.py)、[322. Coin Change](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0322_coin_change.py)（解答のコメントは中国語です）
# - 次のノートブックは `ch15-greedy.ipynb` です。どの一手にも「いちばん良さそうな」選択があり、それを選んでも本当に損をしないなら、表をまるごと埋める必要はありません。
