# %% [markdown]
# # 機械学習のアルゴリズム（Machine-Learning Algorithms）
#
# 対応する記事：[機械学習のアルゴリズム](https://algorithm.sectools.tw/ja/topics/machine-learning/)
#
# このノートブックでは Python の標準ライブラリだけを使います（numpy は使いません）。足し算のひとつひとつ、2 乗のひとつひとつがどこから来るのかを、はっきり見られるようにするためです。
#
# 1. k-means 法によるクラスタリング：Lloyd のアルゴリズムを自分で書く
# 2. 小さな実験：Lloyd のアルゴリズムが見つけた分け方は、「全部試す」最良の分け方とどれくらい違うか？
# 3. 専門家から学ぶ：重み付き多数決アルゴリズムを自分で書く
# 4. 勾配降下法：まず曲線の上を歩いてみて、それからデータにいちばん寄り添う直線を探す
# 5. チャレンジ：ニュートン法で整数の平方根を求める（LeetCode 69 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. k-means 法によるクラスタリング
#
# 点はタプル `(x, y)` で表します。Lloyd のアルゴリズムは、グループを変える点がなくなるまで、次の 2 つをくり返します。
#
# 1. **割り当て**：各点を、いちばん近い中心に割り当てます（同じ距離なら、番号の小さいほうの中心を選びます）。
# 2. **更新**：各中心を、自分のグループの全点の平均位置へ移します。点が 1 つもないグループの中心は、その場に残します。
#
# まず、すぐに使える小さな補助関数を 3 つ用意しておきます。

# %%
def dist2(p, q):
    """2 点間の距離の 2 乗。遠い近いを比べるだけなら平方根はいらず、2 乗で十分です。"""
    return sum((a - b) ** 2 for a, b in zip(p, q))


def mean_point(group):
    """点の集まりの平均位置（座標ごとに平均をとる）。"""
    return tuple(sum(c) / len(group) for c in zip(*group))


def kmeans_cost(points, labels, centers):
    """k-means 法の目的関数：各点から自分の中心までの距離の 2 乗を、すべて足したもの。"""
    return sum(dist2(p, centers[j]) for p, j in zip(points, labels))


print(dist2((0, 0), (3, 4)), mean_point([(0, 0), (2, 4), (4, 2)]))

# %% [markdown]
# ✏️ `lloyd_kmeans(points, centers)` を完成させてください。与えられた初期中心から出発して「割り当て、更新」をくり返し、
# ある割り当てのあとでグループを変える点が 1 つもなくなったら止めます。`(labels, centers)` を返します。`labels[i]` は `i` 番目の点が属するグループの番号、
# `centers` は最後の中心（タプルのリスト）です。

# %% site
def lloyd_kmeans(points, centers):
    """Lloyd のアルゴリズム：グループを変える点がなくなるまで「割り当て、更新」をくり返し、(labels, centers) を返す。"""
    ### BEGIN SOLUTION
    centers = [tuple(c) for c in centers]
    labels = None
    for _ in range(1000):                       # 念のための上限。実際にはすぐに止まる
        # 割り当て：各点が最も近い中心を探す（同じ距離なら番号の小さいほう）
        new_labels = []
        for p in points:
            best = 0
            for j in range(1, len(centers)):
                if dist2(p, centers[j]) < dist2(p, centers[best]):
                    best = j
            new_labels.append(best)
        if new_labels == labels:                # グループを変える点がない：止まる
            break
        labels = new_labels
        # 更新：各中心を自分のグループの平均へ移す（空のグループはその場に残す）
        new_centers = []
        for j, c in enumerate(centers):
            group = [p for p, lab in zip(points, labels) if lab == j]
            new_centers.append(mean_point(group) if group else c)
        centers = new_centers
    return labels, centers
    ### END SOLUTION

# %%
def lloyd_rounded(points, centers):
    """浮動小数点数の小さな誤差が比較に響かないよう、中心の座標を小数第 6 位で丸める。"""
    labels, cents = lloyd_kmeans(points, centers)
    return labels, [tuple(round(v, 6) for v in c) for c in cents]


def kmeans_works(points, centers):
    """結果が「安定」しているかを調べる：各点が最も近い中心のグループにいて、各中心が自分のグループの平均で、目的関数の値が大きくなっていないか。"""
    labels, cents = lloyd_kmeans(points, centers)
    if len(labels) != len(points) or len(cents) != len(centers):
        return False
    for p, j in zip(points, labels):
        if dist2(p, cents[j]) > min(dist2(p, c) for c in cents) + 1e-9:
            return False
    for j, c in enumerate(cents):
        group = [p for p, lab in zip(points, labels) if lab == j]
        if group and dist2(c, mean_point(group)) > 1e-9:
            return False
    start = [min(range(len(centers)), key=lambda j: (dist2(p, centers[j]), j)) for p in points]
    return kmeans_cost(points, labels, cents) <= kmeans_cost(points, start, centers) + 1e-9


def make_kmeans_case(rng):
    n, k = rng.randint(1, 14), rng.randint(1, 4)
    points = [(rng.randint(0, 20), rng.randint(0, 20)) for _ in range(n)]
    return (points, [points[rng.randrange(n)] for _ in range(k)])


line = [(1, 0), (2, 0), (4, 0), (9, 0), (10, 0), (12, 0)]
check(lloyd_rounded, [
    (([(0, 0), (1, 0), (10, 0), (11, 0)], [(0, 0), (1, 0)]), ([0, 0, 1, 1], [(0.5, 0.0), (10.5, 0.0)])),
    ((line, [(1, 0), (2, 0)]), ([0, 0, 0, 1, 1, 1], [(2.333333, 0.0), (10.333333, 0.0)])),
    (([(0, 0), (0, 1)], [(0, 0), (100, 100)]), ([0, 0], [(0.0, 0.5), (100, 100)])),   # 空のグループはその場に残す
    (([(3, 4)], [(0, 0)]), ([0], [(3.0, 4.0)])),
], name="lloyd_kmeans")
check(kmeans_works, random_cases(make_kmeans_case, lambda points, centers: True), name="lloyd_kmeans")

# %% [markdown]
# ## 2. 小さな実験：Lloyd のアルゴリズムが見つけるのは最良の分け方か？
#
# 点が少なければ「全部試す」ことができます。各点を k 個のグループのどれかに入れる方法は全部で kⁿ 通りあり、
# それぞれについて各グループの平均を中心にして目的関数の値を計算し、いちばん小さいものを残します。これが**総当たり**です。大域的な最良解が保証されますが、とても遅いです。
#
# 下では小さなデータをランダムに作り、「ランダムな初期中心で Lloyd のアルゴリズムを 1 回だけ実行する」場合と「初期中心を何組か試して最良の回を残す」場合とで、最良解がどれくらいの頻度で見つかるかを比べます。

# %%
import itertools


def best_partition_cost(points, k):
    """総当たり：kⁿ 通りの分け方をすべて試し、目的関数の最小値を返す。"""
    best = float("inf")
    for labels in itertools.product(range(k), repeat=len(points)):
        cost = 0
        for j in range(k):
            group = [p for p, lab in zip(points, labels) if lab == j]
            if group:
                c = mean_point(group)
                cost += sum(dist2(p, c) for p in group)
        best = min(best, cost)
    return best


try:
    rng = random.Random(33)
    trials, once_ok, restart_ok, worst = 40, 0, 0, 1.0
    for _ in range(trials):
        points = [(rng.randint(0, 12), rng.randint(0, 12)) for _ in range(8)]
        k = 3
        opt = best_partition_cost(points, k)
        costs = []
        for _ in range(10):
            labels, cents = lloyd_kmeans(points, rng.sample(points, k))
            costs.append(kmeans_cost(points, labels, cents))
        once_ok += costs[0] <= opt + 1e-9
        restart_ok += min(costs) <= opt + 1e-9
        worst = max(worst, costs[0] / opt if opt else 1.0)
    print(f"ランダムなデータ {trials} 組（点 8 個、k = 3）：")
    print(f"  1 回の実行で最良解が見つかった：        {once_ok} 組")
    print(f"  10 回実行していちばん良い回を残した：  {restart_ok} 組")
    print(f"  1 回だけのとき、最悪の組は最良解の {worst:.2f} 倍")
except NotImplementedError:
    print("✏️ 先に上の lloyd_kmeans を完成させてから、このセルを実行してください。")

# %% [markdown]
# このランダムな点は、はっきり 3 つのかたまりに分かれているわけではないので、1 回だけの実行では、より悪い「局所最適解」で止まることがよくあり、最悪の場合は何倍も悪くなります。
# 初期中心を何組か変えてやり直し、いちばん良い回を残せば、たいてい最良解が見つかります。
# これが実際によく使われるやり方です。何回も実行するか、k-means++ のような賢い方法で初期中心を選ぶのです。

# %% [markdown]
# ## 3. 専門家から学ぶ：重み付き多数決
#
# 専門家が n 人いて、毎日それぞれが 0 か 1 を予想します。私たちは全員の予想を見てから自分の答えを言い、そのあとで正解を知ります。
#
# - 最初は、どの専門家の重みも 1 です。
# - 毎日、「1 と言った専門家の重みの合計」と「0 と言った専門家の重みの合計」を比べ、重いほうに従います（**同じ重さなら 1 と言います**）。
# - 正解がわかったら、外した専門家それぞれの重みに `beta`（0 < beta < 1）を掛けます。
#
# ✏️ `weighted_majority(predictions, outcomes, beta)` を完成させてください。`predictions[i][t]` は i 番目の専門家の t 日目の予想、
# `outcomes[t]` は t 日目の正解です。`(私たちが外した回数, 各専門家の最後の重みのリスト)` を返します。

# %% site
def weighted_majority(predictions, outcomes, beta):
    """重み付き多数決アルゴリズム。(私たちのミスの回数, 最後の重みのリスト) を返す。"""
    ### BEGIN SOLUTION
    weights = [1.0] * len(predictions)
    mistakes = 0
    for t, truth in enumerate(outcomes):
        vote_one = sum(w for w, pred in zip(weights, predictions) if pred[t] == 1)
        vote_zero = sum(w for w, pred in zip(weights, predictions) if pred[t] == 0)
        guess = 1 if vote_one >= vote_zero else 0      # 同じ重さなら 1 と言う
        if guess != truth:
            mistakes += 1
        for i, pred in enumerate(predictions):
            if pred[t] != truth:
                weights[i] *= beta                      # 外したら割り引く
    return mistakes, weights
    ### END SOLUTION

# %%
from fractions import Fraction


def weighted_majority_slow(predictions, outcomes, beta):
    """比較用の「総当たり」版：毎日、各専門家がそれまでに何回外したかを最初から数え直し、重みは beta のその回数乗とする（分数で正確に計算）。"""
    b = Fraction(beta)
    n, mistakes = len(predictions), 0
    for t, truth in enumerate(outcomes):
        w = [b ** sum(predictions[i][s] != outcomes[s] for s in range(t)) for i in range(n)]
        one = sum(w[i] for i in range(n) if predictions[i][t] == 1)
        zero = sum(w[i] for i in range(n) if predictions[i][t] == 0)
        mistakes += (1 if one >= zero else 0) != truth
    final = [float(b ** sum(predictions[i][s] != outcomes[s] for s in range(len(outcomes)))) for i in range(n)]
    return mistakes, final


def make_wm_case(rng):
    n, days = rng.randint(1, 6), rng.randint(0, 12)
    outcomes = [rng.randint(0, 1) for _ in range(days)]
    predictions = [[y if rng.random() < rng.choice([0.3, 0.6, 0.9]) else 1 - y for y in outcomes] for _ in range(n)]
    return (predictions, outcomes, rng.choice([0.5, 0.75]))


check(weighted_majority, [
    (([[1, 1, 0, 1], [0, 1, 1, 1], [0, 0, 0, 0]], [1, 1, 1, 1], 0.5), (2, [0.5, 0.5, 0.0625])),
    (([[1], [0]], [0], 0.5), (1, [0.5, 1.0])),            # 同じ重さなので 1 と言い、外れた
    (([[], []], [], 0.5), (0, [1.0, 1.0])),               # まだ 1 日も始まっていない
    (([[1, 0, 1]], [1, 0, 1], 0.5), (0, [1.0])),          # 専門家は 1 人だけで、いつも当たる
])
check(weighted_majority, random_cases(make_wm_case, weighted_majority_slow))

# %% [markdown]
# ### 小さな実験：ミスの回数には本当に上限があるのか？
#
# サイトの記事では、beta = 1/2 のとき、私たちのミスの回数 m は必ず m ≤ 2.41 × (m* + log₂ n) を満たすことを証明しました。m* はいちばん正確な専門家のミスの回数です。
# 下では天気も専門家もランダムにでたらめに動かして、この保証が破れることがないかを確かめます。

# %%
import math

try:
    rng = random.Random(2026)
    worst_ratio = 0.0
    for _ in range(300):
        n, days = rng.randint(2, 20), rng.randint(10, 200)
        outcomes = [rng.randint(0, 1) for _ in range(days)]
        skill = [rng.random() for _ in range(n)]
        predictions = [[y if rng.random() < s else 1 - y for y in outcomes] for s in skill]
        m, _ = weighted_majority(predictions, outcomes, 0.5)
        best = min(sum(p != y for p, y in zip(pred, outcomes)) for pred in predictions)
        bound = (best + math.log2(n)) / math.log2(4 / 3)
        worst_ratio = max(worst_ratio, m / bound)
    print(f"ランダムなテスト 300 組のうち、「実際のミスの回数 ÷ 理論上の上限」の最大は {worst_ratio:.2f} でした（1 を超えなければ保証は成り立っています）")
except NotImplementedError:
    print("✏️ 先に上の weighted_majority を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 4. 勾配降下法
#
# ### まずは曲線の上を歩いてみる
#
# これはサイトの図解の横にあるプログラムです。x から出発し、1 歩ごとに「eta × 傾き」だけ下り坂へ進み、傾きが十分に平らになったら止まります。
# f(x) = (x − 3)² + 1（導関数は 2(x − 3)）で、いろいろな学習率を試してみましょう。

# %%
def gradient_descent(df, x, eta, steps=30):
    """1 次元の勾配降下法：df は導関数。歩き終わったあとの x を返す。"""
    for _ in range(steps):
        g = df(x)                   # 足もとの傾き
        if abs(g) < 0.001:          # 十分に平ら：谷底に着いた
            return x
        x = x - eta * g             # 下り坂へ小さく一歩
    return x


def bowl_slope(x):
    return 2 * (x - 3)


for eta in (0.01, 0.25, 0.5, 0.75, 1.0, 1.1):
    print(f"eta = {eta:<4}：0 から出発して、最後は x = {gradient_descent(bowl_slope, 0, eta):.4f} で止まる")

# %% [markdown]
# 谷底は x = 3 です。eta = 0.01 は小さすぎて、30 歩たってもまだ道半ばです。0.25、0.5、0.75 はどれもたどり着きます（0.75 は左右に振れながら着きます）。
# eta = 1.0 は 0 と 6 の間を行ったり来たりし、30 歩でちょうど 0 に戻ります。eta = 1.1 は 1 歩ごとに前より遠くへ跳び、発散します。

# %% [markdown]
# ### データにいちばん寄り添う直線を探す
#
# データ点 (xᵢ, yᵢ) がいくつかあり、**平均二乗誤差**
#
# L(w, b) = (1/n) · Σ (w·xᵢ + b − yᵢ)²
#
# ができるだけ小さくなる直線 y = w·x + b を探したいとします。w と b でそれぞれ微分すると、勾配が得られます。
#
# - ∂L/∂w = (2/n) · Σ (w·xᵢ + b − yᵢ) · xᵢ
# - ∂L/∂b = (2/n) · Σ (w·xᵢ + b − yᵢ)
#
# 勾配降下法は w = b = 0 から出発し、1 歩ごとに「勾配と逆の向き」へ `eta` 倍だけ進みます：w ← w − eta·∂L/∂w、b ← b − eta·∂L/∂b。
#
# 実はこの問題には公式による解（下の `fit_line_exact`）があるので、それを使って勾配降下法が正しい場所にたどり着いたかを確かめられます。

# %%
def mse(xs, ys, w, b):
    return sum((w * x + b - y) ** 2 for x, y in zip(xs, ys)) / len(xs)


def fit_line_exact(xs, ys):
    """最小二乗法の公式による解：w = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)²、b = ȳ − w·x̄。"""
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    w = sxy / sxx
    return w, my - w * mx


print(fit_line_exact([1, 2, 3], [2, 3, 5]))

# %% [markdown]
# ✏️ `fit_line_gd(xs, ys, eta, steps)` を完成させてください。w = b = 0 から始めて勾配降下法を `steps` 回行い、`(w, b)` を返します。

# %% site
def fit_line_gd(xs, ys, eta=0.1, steps=2000):
    """勾配降下法で、平均二乗誤差が最小になる直線 y = w·x + b を探し、(w, b) を返す。"""
    ### BEGIN SOLUTION
    n = len(xs)
    w = b = 0.0
    for _ in range(steps):
        grad_w = grad_b = 0.0
        for x, y in zip(xs, ys):
            err = w * x + b - y                 # この点での予測のずれ
            grad_w += 2 * err * x / n
            grad_b += 2 * err / n
        w -= eta * grad_w                       # 下り坂へ小さく一歩
        b -= eta * grad_b
    return w, b
    ### END SOLUTION

# %%
def gd_rounded(xs, ys):
    w, b = fit_line_gd(xs, ys)
    return round(w, 3), round(b, 3)


def gd_matches_exact(xs, ys):
    """勾配降下法の答えと公式による解の差は 0.001 未満か？"""
    w, b = fit_line_gd(xs, ys)
    ew, eb = fit_line_exact(xs, ys)
    return abs(w - ew) < 1e-3 and abs(b - eb) < 1e-3


def make_line_case(rng):
    while True:
        xs = [round(rng.uniform(-1, 1), 2) for _ in range(rng.randint(3, 10))]
        mx = sum(xs) / len(xs)
        if sum((x - mx) ** 2 for x in xs) / len(xs) > 0.1:     # x が固まっていてはだめ。どんな直線を引いてもあまり差がなくなる
            break
    a, c = rng.uniform(-3, 3), rng.uniform(-2, 2)
    return (xs, [round(a * x + c + rng.gauss(0, 0.3), 2) for x in xs])


check(gd_rounded, [
    (([1, 2, 3], [2, 3, 5]), (1.5, 0.333)),
    (([0, 1], [1, 3]), (2.0, 1.0)),                  # 2 点で直線が 1 本に決まる
    (([-1, 0, 1], [4, 4, 4]), (0.0, 4.0)),           # 水平な直線
], name="fit_line_gd")
check(gd_matches_exact, random_cases(make_line_case, lambda xs, ys: True, count=100), name="fit_line_gd")

# %% [markdown]
# ### 小さな実験：学習率が小さすぎる、ちょうどよい、大きすぎる
#
# 同じデータで `eta` を変え、10 歩、100 歩、1000 歩のあとで平均二乗誤差がいくつになるかを見てみましょう。

# %%
try:
    xs, ys = [1, 2, 3, 4, 5], [2.1, 3.9, 6.2, 7.8, 10.1]
    best = mse(xs, ys, *fit_line_exact(xs, ys))
    print(f"公式による解の平均二乗誤差：{best:.4f}")
    for eta in (0.001, 0.02, 0.06, 0.1):
        row = []
        for steps in (10, 100, 1000):
            err = mse(xs, ys, *fit_line_gd(xs, ys, eta, steps))
            row.append(f"{err:.4f}" if err < 1e6 else "発散")
        print(f"eta = {eta:<5}：10 歩 {row[0]:>10}、100 歩 {row[1]:>10}、1000 歩 {row[2]:>10}")
except NotImplementedError:
    print("✏️ 先に上の fit_line_gd を完成させてから、このセルを実行してください。")

# %% [markdown]
# `eta` が小さすぎると、1000 歩たってもまだ道半ばです。`eta` がほどよければ、すぐに公式による解に寄り添います。`eta` が大きすぎると、1 歩ごとに谷底を飛び越えてどんどん遠くへ跳び、誤差が一気に発散します。
#
# 気づいたでしょうか。同じ `eta = 0.1` でも、前のセルのテスト（x はどれも −1 から 1 の間）ではうまくいったのに、ここ（x は 1 から 5）では発散しています。
# 「どれくらいなら大きすぎるか」はデータの範囲によって変わるのです。x が大きいほど誤差関数の坂は急になり、使える学習率は小さくなります。
# だから実際には、勾配降下法を始める前に、データを同じくらいの範囲にスケーリングしておくことがよくあります。サイトの対話的な図解でも、学習率を自分で動かして同じ現象を確かめられます。

# %% [markdown]
# ## 5. チャレンジ：ニュートン法で整数の平方根を求める
#
# LeetCode [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/) のタイプです。0 以上の整数 x が与えられたら、組み込みの平方根を使わずに ⌊√x⌋ を返します。
#
# 勾配降下法は 1 歩ごとに「傾き × 一定の η」だけ進みます。**ニュートン法**はさらに一歩進んで、傾きを使って「接線が 0 と交わるところにちょうど着く」にはどれだけ進めばよいかを計算します。
# r² − x = 0 の根を探すとき、ニュートン法の 1 歩は r ← r − (r² − x) / (2r) = (r + x / r) / 2 です。
#
# 整数だけを使う版：r = x から始め、r · r > x である限り r = (r + x // r) // 2 とします。
# 上から順に近づいていき、初めて r · r ≤ x になったときの r が答えです。1 歩ごとに「正しい桁数」がおよそ 2 倍になるので、とても速いです。
#
# ✏️ `math.isqrt` や `** 0.5` を使わずに、`int_sqrt(x)` を完成させてください。

# %%
def int_sqrt(x):
    """⌊√x⌋ を返す。整数の計算だけを使ったニュートン法。"""
    ### BEGIN SOLUTION
    if x < 2:
        return x
    r = x
    while r * r > x:
        r = (r + x // r) // 2       # ニュートン法の 1 歩：r と x / r の平均をとる
    return r
    ### END SOLUTION

# %%
def int_sqrt_brute(x):
    """総当たり：0 から 1 つずつ試す。"""
    r = 0
    while (r + 1) * (r + 1) <= x:
        r += 1
    return r


check(int_sqrt, [((0,), 0), ((1,), 1), ((2,), 1), ((3,), 1), ((4,), 2), ((8,), 2), ((9,), 3),
                 ((15,), 3), ((16,), 4), ((2 ** 31 - 1,), 46340)])
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 3000),), int_sqrt_brute))
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 10 ** 30),), math.isqrt, seed=69))

# %% [markdown]
# ## 次に学ぶこと
#
# - 関連する問題：LeetCode [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/)（上のチャレンジ）、
#   [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/)（k-means 法の割り当てステップと同じく、距離の 2 乗で比べます）。
# - 次のノートブックは `ch34-np-completeness.ipynb` です：問題の中には、今のところだれも速く解く方法を知らないものがあります。「答えを確かめる」ことと、問題どうしの「帰着」を学びます。
