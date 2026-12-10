# %% [markdown]
# # 付録 C：場合の数と確率（Counting and Probability）
#
# 対応する記事：[場合の数と確率（Counting and Probability）](https://algorithm.sectools.tw/ja/math/counting-and-probability/)
#
# 1. 数えてみよう：順列・組合せと `itertools`
# 2. `binomial` を自分で書く：パスカルの三角形で C(n, k) を計算する
# 3. `posterior` を自分で書く：ベイズの定理（詐欺メッセージ検出器）
# 4. `binomial_distribution` を自分で書く：二項分布、その期待値と分散
# 5. チャレンジ：格子の上の経路の数（LeetCode 62 のタイプ）
# 6. 小さな実験：幾何分布ではどれくらい待つのか、裾の上界はどれくらいゆるいのか

# %% [include] _check.py

# %% [markdown]
# ## 1. 数えてみよう
#
# Python の `itertools` を使うと、すべての順列や組合せを実際に書き出せるので、公式を確かめるのにぴったりです。
#
# - 順列：n 個の異なるものを 1 列に並べる方法は n! 通り。k 個だけ選んで並べるなら n!/(n − k)! 通り。
# - 組合せ：だれを選んだかだけを気にして順番は気にしないなら、C(n, k) = n! / (k!(n − k)!) 通り。
# - どのものも「選ぶか選ばないか」なので、部分集合は全部で 2ⁿ 個。

# %%
import itertools
import math
import random
from fractions import Fraction

items = ["りんご", "バナナ", "グァバ", "マンゴー"]
print("4 種類の果物を 1 列に並べる：", len(list(itertools.permutations(items))), "通り、4! =", math.factorial(4))
print("2 種類選んで順番に並べる：", len(list(itertools.permutations(items, 2))), "通り、4!/2! =", math.factorial(4) // math.factorial(2))
print("2 種類選んで箱に詰める（順番は気にしない）：", len(list(itertools.combinations(items, 2))), "通り、C(4, 2) =", math.comb(4, 2))
print("どれも入れるか入れないか：", sum(1 for k in range(5) for _ in itertools.combinations(items, k)), "個の部分集合、2⁴ =", 2 ** 4)
print("2 種類の選び方のうち最初のいくつか：", list(itertools.combinations(items, 2))[:3], "……")

# %% [markdown]
# ## 2. パスカルの三角形で C(n, k) を計算する
#
# C(n, k) = C(n − 1, k − 1) + C(n − 1, k)：n 番目のものに注目します。それを選ぶなら、残りの n − 1 個から k − 1 個を選びます。選ばないなら、n − 1 個から k 個を選びます。
# 両端は C(n, 0) = C(n, n) = 1 です。
#
# 1 行ずつ第 n 行まで計算して、C(n, k) を返してください。k < 0 または k > n のときは 0 を返します。`math.comb` も階乗も使わないでください。

# %% site
def binomial(n, k):
    """パスカルの三角形の漸化式で C(n, k)（n ≥ 0）を計算します。k が 0～n の外なら 0 を返します。"""
    ### BEGIN SOLUTION
    if k < 0 or k > n:
        return 0
    row = [1]                                   # 第 0 行
    for _ in range(n):
        row = [1] + [row[j - 1] + row[j] for j in range(1, len(row))] + [1]
    return row[k]
    ### END SOLUTION

# %%
check(binomial, [((0, 0), 1), ((5, 0), 1), ((5, 5), 1), ((5, 2), 10), ((6, 3), 20), ((3, 4), 0), ((3, -1), 0), ((52, 5), 2598960)])
check(binomial, random_cases(lambda rng: (rng.randint(0, 12), rng.randint(-1, 13)),
                             lambda n, k: len(list(itertools.combinations(range(n), k))) if 0 <= k <= n else 0))

# %%
try:
    for n in range(8):
        print(f"第 {n} 行：", " ".join(f"{binomial(n, k):>3}" for k in range(n + 1)), f"　合計 {sum(binomial(n, k) for k in range(n + 1))} = 2^{n}")
except NotImplementedError:
    print("✏️ 先に上の binomial を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 3. ベイズの定理：フラグが付いたメッセージは、本当に詐欺？
#
# ある詐欺メッセージ検出器があります。
#
# - メッセージ全体のうち、詐欺の割合は `prior`（たとえば 2%）。
# - 詐欺メッセージにフラグを付ける確率は `sens`（検出率、たとえば 95%）。
# - 普通のメッセージに誤ってフラグを付ける確率は `fpr`（誤判定率、たとえば 5%）。
#
# 今、あるメッセージにフラグが付きました。これが本当に詐欺である確率 P(詐欺 | フラグ付き) はいくつでしょうか。
#
# ベイズの定理：P(詐欺 | フラグ付き) = P(詐欺かつフラグ付き) / P(フラグ付き)。ここで P(フラグ付き) = P(詐欺かつフラグ付き) + P(普通かつフラグ付き) です。
# 入力はすべて `Fraction` なので、正確な `Fraction` を返してください。

# %% site
def posterior(prior, sens, fpr):
    """P(詐欺 | フラグ付き) を返します。prior、sens、fpr はどれも 0～1 の Fraction です。"""
    ### BEGIN SOLUTION
    flagged_bad = prior * sens                  # 詐欺で、フラグも付いた
    flagged_good = (1 - prior) * fpr            # 普通なのに、フラグが付いた
    return flagged_bad / (flagged_bad + flagged_good)
    ### END SOLUTION

# %%
def posterior_by_counting(prior, sens, fpr):
    """公式を使わずに：D × D の「小さな町」を作って、1 マスずつ数えます。prior、sens、fpr の分母はどれも D です。"""
    D = 20
    a, s, f = prior * D, sens * D, fpr * D
    flagged = flagged_bad = 0
    for i in range(D):                          # 第 i 行：i < a の行が詐欺
        for j in range(D):                      # 第 j 列：フラグが付くかどうかを決める
            bad = i < a
            hit = (j < s) if bad else (j < f)
            flagged += hit
            flagged_bad += hit and bad
    return Fraction(flagged_bad, flagged)


F = Fraction
check(posterior, [
    ((F(1, 50), F(19, 20), F(1, 20)), F(19, 68)),
    ((F(1, 2), F(1, 2), F(1, 2)), F(1, 2)),
    ((F(1, 10), F(1), F(0)), F(1)),
    ((F(1, 100), F(9, 10), F(1, 10)), F(1, 12)),
])
check(posterior, random_cases(lambda rng: (F(rng.randint(1, 19), 20), F(rng.randint(1, 20), 20), F(rng.randint(0, 19), 20)), posterior_by_counting))

# %%
try:
    p = posterior(F(2, 100), F(95, 100), F(5, 100))
    print(f"詐欺 2%、検出率 95%、誤判定率 5%：フラグが付いたメッセージのうち、本当に詐欺なのは {float(p):.1%} だけ")
    p2 = posterior(p, F(95, 100), F(5, 100))
    print(f"同じメッセージを別の独立した検出器にかけたら、またフラグが付いた：今度は {float(p2):.1%}")
except NotImplementedError:
    print("✏️ 先に上の posterior を書き上げてから、このセルを実行してください。")

# %% [markdown]
# 2 回目の計算では、1 回目の結果を新しい `prior` として使っています。これが「新しい証拠で信念を更新する」ということです。
#
# ## 4. 二項分布
#
# 成功確率 p の試行を（互いに独立に）n 回行うとき、成功回数 X の分布は P(X = k) = C(n, k) pᵏ (1 − p)ⁿ⁻ᵏ です。
# 長さ n + 1 のリストを返してください。k 番目の要素が P(X = k)（Fraction）です。自分で書いた `binomial` を使っても、`math.comb` を使ってもかまいません。

# %%
def binomial_distribution(n, p):
    """[P(X = 0), P(X = 1), …, P(X = n)] を返します。X は、成功確率 p の独立な試行を n 回行ったときの成功回数です。"""
    ### BEGIN SOLUTION
    return [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]
    ### END SOLUTION

# %%
def distribution_by_enumeration(n, p):
    """2ⁿ 通りの結果をすべて書き出して、1 つずつ足していきます。"""
    dist = [Fraction(0)] * (n + 1)
    for outcome in itertools.product([0, 1], repeat=n):
        k = sum(outcome)
        dist[k] += p ** k * (1 - p) ** (n - k)
    return dist


check(binomial_distribution, [((0, F(1, 3)), [F(1)]), ((1, F(1, 4)), [F(3, 4), F(1, 4)]), ((2, F(1, 2)), [F(1, 4), F(1, 2), F(1, 4)])])
check(binomial_distribution, random_cases(lambda rng: (rng.randint(0, 10), F(rng.randint(0, 6), 6)), distribution_by_enumeration, count=80))

# %%
try:
    n, p = 10, F(3, 10)
    dist = binomial_distribution(n, p)
    mean = sum(k * q for k, q in enumerate(dist))
    var = sum((k - mean) ** 2 * q for k, q in enumerate(dist))
    print(f"n = {n}、p = {p}：確率の合計 = {sum(dist)}、E[X] = {mean}（np = {n * p}）、Var[X] = {var}（np(1 − p) = {n * p * (1 - p)}）")
except NotImplementedError:
    print("✏️ 先に上の binomial_distribution を書き上げてから、このセルを実行してください。")

# %% [markdown]
# 期待値はちょうど np です。X を「i 回目が成功なら 1」という n 個の指示確率変数に分けると、どれも期待値は p なので、足すと np になります。
# 分散は np(1 − p) です。1 回の試行の分散は p(1 − p) で、**独立な**確率変数なら、分散もそのまま足し合わせられます。
#
# ## 5. チャレンジ：格子の上の経路の数
#
# m 行 × n 列の格子で、左上の角から右下の角まで歩きます。1 歩ごとに右か下にしか進めません。歩き方は全部で何通りあるでしょうか。
#
# どの経路も、(m − 1) 回の「下」と (n − 1) 回の「右」を 1 列に並べたものです。何歩目を「下」にするかを決めれば、経路は決まります。
# なので答えは C(m + n − 2, m − 1) です。組合せを使って O(m + n) の解き方を書いてください。
#
# これは LeetCode [62. Unique Paths](https://leetcode.com/problems/unique-paths/) のタイプの問題です（動的計画法でも解けます。第 14 章でまた出会います）。

# %%
def unique_paths(m, n):
    """m × n の格子を左上から右下まで、右か下にだけ進むときの経路の数。"""
    ### BEGIN SOLUTION
    return math.comb(m + n - 2, m - 1)
    ### END SOLUTION

# %%
def paths_by_dp(m, n):
    """動的計画法：各マスへの行き方 = 上のマス + 左のマス。"""
    row = [1] * n
    for _ in range(1, m):
        for j in range(1, n):
            row[j] += row[j - 1]
    return row[-1]


check(unique_paths, [((1, 1), 1), ((1, 7), 1), ((2, 2), 2), ((3, 7), 28), ((3, 3), 6)])
check(unique_paths, random_cases(lambda rng: (rng.randint(1, 15), rng.randint(1, 15)), paths_by_dp))

# %% [markdown]
# ## 6. 小さな実験：幾何分布と裾
#
# **どれくらい待つ？** 毎回の成功確率が p のとき、初めて成功するまでに何回試すでしょうか。これは幾何分布で、期待値は 1/p です。たとえばサイコロで 6 が出るまで振るなら、平均 6 回です。
#
# **裾はどれくらい小さい？** 公平なコインを 100 回投げて、表が少なくとも 70 回出る確率はいくつでしょうか。本当の確率と、平均だけを使った上界（マルコフ）、
# さらに分散も使った上界（チェビシェフ）を並べて比べてみます。

# %%
rng = random.Random(2026)
for p in [F(1, 2), F(1, 6), F(1, 20)]:
    trials = []
    for _ in range(20000):
        tries = 1
        while rng.random() >= p:
            tries += 1
        trials.append(tries)
    print(f"成功確率 {str(p):>4}：平均 {sum(trials) / len(trials):6.2f} 回（理論値 1/p = {float(1 / p):.0f}）、最大 {max(trials)} 回")

n, t = 100, 70
exact = sum(math.comb(n, k) for k in range(t, n + 1)) / 2 ** n
mu, var = n / 2, n / 4
print(f"\n公平なコインを {n} 回投げて、表が少なくとも {t} 回：")
print(f"   本当の確率                    {exact:.8f}")
print(f"   マルコフの上界 μ/t            {mu / t:.8f}")
print(f"   チェビシェフの上界 σ²/(t − μ)²  {var / (t - mu) ** 2:.8f}")

# %% [markdown]
# どちらの上界も正しい（本当の確率はどちらよりも小さい）のですが、厳しさはまったく違います。マルコフは平均しか知りませんが、チェビシェフは分散も知っているので、ずっと厳しくなります。
# もっと精密な道具（たとえばチェルノフ上界）は、さらに多くの情報を使って指数的に小さい数を得られるので、乱択アルゴリズムの解析でとても役に立ちます。
#
# ## 次に進むには
#
# - 関連する記事：[確率的解析](https://algorithm.sectools.tw/ja/basics/probabilistic-analysis/)（指示確率変数、誕生日のパラドックス、リザーバーサンプリング）
# - 次のノートブックは `appD-matrices.ipynb` です：行列の基本的な演算と性質。
