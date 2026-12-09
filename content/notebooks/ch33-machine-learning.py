# %% [markdown]
# # 機器學習演算法（Machine-Learning Algorithms）
#
# 搭配網站文章：[機器學習演算法](https://algorithm.sectools.tw/topics/machine-learning/)
#
# 這本筆記本只用 Python 標準函式庫（沒有 numpy），讓你看清楚每一個加法、每一個平方是怎麼來的。
#
# 1. k-means 分群：自己寫 Lloyd 演算法
# 2. 小實驗：Lloyd 找到的分法，和「全部試一遍」的最佳分法差多少？
# 3. 向專家學習：自己寫加權多數演算法
# 4. 梯度下降：先在曲線上走走看，再找出一條最貼近資料的直線
# 5. 挑戰：用牛頓法算整數平方根（LeetCode 69 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. k-means 分群
#
# 點用 tuple `(x, y)` 表示。Lloyd 演算法反覆做兩件事，直到沒有任何點換組為止：
#
# 1. **分配**：每個點都分給離它最近的中心（距離一樣近時，選編號比較小的中心）。
# 2. **更新**：每個中心搬到自己這一群所有點的平均位置；如果某一群一個點都沒有，它的中心就留在原地。
#
# 下面先準備三個小幫手，你可以直接使用。

# %%
def dist2(p, q):
    """兩點距離的平方。比較遠近時不需要開根號，平方就夠了。"""
    return sum((a - b) ** 2 for a, b in zip(p, q))


def mean_point(group):
    """一群點的平均位置（每一個座標各自取平均）。"""
    return tuple(sum(c) / len(group) for c in zip(*group))


def kmeans_cost(points, labels, centers):
    """k-means 的目標值：每個點到自己中心的距離平方，全部加起來。"""
    return sum(dist2(p, centers[j]) for p, j in zip(points, labels))


print(dist2((0, 0), (3, 4)), mean_point([(0, 0), (2, 4), (4, 2)]))

# %% [markdown]
# ✏️ 完成 `lloyd_kmeans(points, centers)`：從給定的起始中心出發，一直做「分配、更新」，
# 直到某一次分配之後沒有任何點換組。回傳 `(labels, centers)`：`labels[i]` 是第 `i` 個點所屬的群編號，
# `centers` 是最後的中心（tuple 的 list）。

# %% site
def lloyd_kmeans(points, centers):
    """Lloyd 演算法：反覆「分配、更新」直到沒有點換組，回傳 (labels, centers)。"""
    ### BEGIN SOLUTION
    centers = [tuple(c) for c in centers]
    labels = None
    for _ in range(1000):                       # 保險起見設個上限，實際上很快就會停
        # 分配：每個點找最近的中心（一樣近時選編號小的）
        new_labels = []
        for p in points:
            best = 0
            for j in range(1, len(centers)):
                if dist2(p, centers[j]) < dist2(p, centers[best]):
                    best = j
            new_labels.append(best)
        if new_labels == labels:                # 沒有任何點換組：停下來
            break
        labels = new_labels
        # 更新：每個中心搬到自己這一群的平均位置（空的群留在原地）
        new_centers = []
        for j, c in enumerate(centers):
            group = [p for p, lab in zip(points, labels) if lab == j]
            new_centers.append(mean_point(group) if group else c)
        centers = new_centers
    return labels, centers
    ### END SOLUTION

# %%
def lloyd_rounded(points, centers):
    """把中心座標四捨五入到小數第 6 位，避免浮點數的小誤差影響比對。"""
    labels, cents = lloyd_kmeans(points, centers)
    return labels, [tuple(round(v, 6) for v in c) for c in cents]


def kmeans_works(points, centers):
    """檢查結果是不是「穩定」的：每個點都在最近的中心那一群、每個中心都是自己那群的平均，而且目標值沒有變大。"""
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
    (([(0, 0), (0, 1)], [(0, 0), (100, 100)]), ([0, 0], [(0.0, 0.5), (100, 100)])),   # 空的群留在原地
    (([(3, 4)], [(0, 0)]), ([0], [(3.0, 4.0)])),
], name="lloyd_kmeans")
check(kmeans_works, random_cases(make_kmeans_case, lambda points, centers: True), name="lloyd_kmeans")

# %% [markdown]
# ## 2. 小實驗：Lloyd 找到的是最好的分法嗎？
#
# 點很少的時候，我們可以「全部試一遍」：把每個點分到 k 群之一，總共 kⁿ 種分法，
# 每種分法都用各群的平均當中心、算出目標值，留下最小的。這就是**暴力解**，它保證是全域最佳，只是非常慢。
#
# 下面隨機產生一些小資料，比較「隨機挑一組起點跑 Lloyd」和「多挑幾組起點，留下最好的」各自有多常找到最佳解。

# %%
import itertools


def best_partition_cost(points, k):
    """暴力解：試遍所有 kⁿ 種分法，回傳最小的目標值。"""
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
    print(f"{trials} 組隨機資料（8 個點、k = 3）：")
    print(f"  只跑一次 Lloyd 就找到最佳解：{once_ok} 組")
    print(f"  跑 10 次、留下最好的：      {restart_ok} 組")
    print(f"  只跑一次時，最糟的一組是最佳解的 {worst:.2f} 倍")
except NotImplementedError:
    print("✏️ 先完成上面的 lloyd_kmeans，再回來執行這一格。")

# %% [markdown]
# 這些隨機點並沒有明顯地分成三團，所以只跑一次 Lloyd 時，常常會停在比較差的「局部最佳」，最糟甚至差了好幾倍；
# 多換幾組起點重跑、留下最好的那一次，就大多能找到最佳解。
# 這就是實務上常見的做法：多跑幾次，或是用 k-means++ 這類比較聰明的方法挑起點。

# %% [markdown]
# ## 3. 向專家學習：加權多數
#
# 有 n 位專家，每天各自預測 0 或 1，我們看完大家的預測之後也要說一個答案，然後才知道正確答案。
#
# - 一開始每位專家的權重都是 1。
# - 每天把「說 1 的專家權重加起來」和「說 0 的專家權重加起來」比一比，跟著比較重的那一邊（**一樣重時說 1**）。
# - 看到正確答案之後，每位說錯的專家，權重乘上 `beta`（0 < beta < 1）。
#
# ✏️ 完成 `weighted_majority(predictions, outcomes, beta)`：`predictions[i][t]` 是第 i 位專家第 t 天的預測，
# `outcomes[t]` 是第 t 天的正確答案。回傳 `(我們錯了幾次, 每位專家最後的權重 list)`。

# %% site
def weighted_majority(predictions, outcomes, beta):
    """加權多數演算法。回傳 (我們的錯誤次數, 最後的權重 list)。"""
    ### BEGIN SOLUTION
    weights = [1.0] * len(predictions)
    mistakes = 0
    for t, truth in enumerate(outcomes):
        vote_one = sum(w for w, pred in zip(weights, predictions) if pred[t] == 1)
        vote_zero = sum(w for w, pred in zip(weights, predictions) if pred[t] == 0)
        guess = 1 if vote_one >= vote_zero else 0      # 一樣重時說 1
        if guess != truth:
            mistakes += 1
        for i, pred in enumerate(predictions):
            if pred[t] != truth:
                weights[i] *= beta                      # 說錯就打折
    return mistakes, weights
    ### END SOLUTION

# %%
from fractions import Fraction


def weighted_majority_slow(predictions, outcomes, beta):
    """對照用的「暴力」寫法：每天都從頭數一次每位專家之前錯了幾次，權重就是 beta 的那麼多次方（用分數精確計算）。"""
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
    (([[1], [0]], [0], 0.5), (1, [0.5, 1.0])),            # 一樣重時說 1，結果說錯了
    (([[], []], [], 0.5), (0, [1.0, 1.0])),               # 一天都還沒開始
    (([[1, 0, 1]], [1, 0, 1], 0.5), (0, [1.0])),          # 只有一位、而且永遠說對的專家
])
check(weighted_majority, random_cases(make_wm_case, weighted_majority_slow))

# %% [markdown]
# ### 小實驗：錯誤次數真的有上限嗎？
#
# 網站上證明了：beta = 1/2 時，我們的錯誤次數 m 一定滿足 m ≤ 2.41 × (m* + log₂ n)，m* 是最準的專家犯的錯。
# 下面讓天氣與專家都隨機亂來，檢查這個保證有沒有被打破。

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
    print(f"300 組隨機測試裡，「實際錯誤次數 ÷ 理論上限」最大是 {worst_ratio:.2f}（只要不超過 1，保證就成立）")
except NotImplementedError:
    print("✏️ 先完成上面的 weighted_majority，再回來執行這一格。")

# %% [markdown]
# ## 4. 梯度下降
#
# ### 先在一條曲線上走走看
#
# 這是網站圖解旁邊那段程式：從 x 出發，每一步往下坡走「eta × 斜率」，斜率夠平就停。
# 用 f(x) = (x − 3)² + 1（導數是 2(x − 3)）試試不同的學習率。

# %%
def gradient_descent(df, x, eta, steps=30):
    """一維的梯度下降：df 是導數，回傳走完之後的 x。"""
    for _ in range(steps):
        g = df(x)                   # 腳下的斜率
        if abs(g) < 0.001:          # 夠平了：到谷底
            return x
        x = x - eta * g             # 往下坡走一小步
    return x


def bowl_slope(x):
    return 2 * (x - 3)


for eta in (0.01, 0.25, 0.5, 0.75, 1.0, 1.1):
    print(f"eta = {eta:<4}：從 0 出發，最後停在 x = {gradient_descent(bowl_slope, 0, eta):.4f}")

# %% [markdown]
# 谷底在 x = 3。eta = 0.01 太小，30 步還在半路；0.25、0.5、0.75 都到了（0.75 是左右擺盪著到的）；
# eta = 1.0 在 0 和 6 之間來回跳，30 步剛好跳回 0；eta = 1.1 每一步都跳得更遠，發散了。

# %% [markdown]
# ### 找一條最貼近資料的直線
#
# 有一些資料點 (xᵢ, yᵢ)，我們想找直線 y = w·x + b，讓**平均平方誤差**
#
# L(w, b) = (1/n) · Σ (w·xᵢ + b − yᵢ)²
#
# 越小越好。對 w 和 b 分別微分，得到梯度：
#
# - ∂L/∂w = (2/n) · Σ (w·xᵢ + b − yᵢ) · xᵢ
# - ∂L/∂b = (2/n) · Σ (w·xᵢ + b − yᵢ)
#
# 梯度下降從 w = b = 0 出發，每一步都往「梯度的反方向」走 `eta` 倍：w ← w − eta·∂L/∂w，b ← b − eta·∂L/∂b。
#
# 這個問題其實有公式解（下面的 `fit_line_exact`），所以我們可以拿它來檢查梯度下降有沒有走到對的地方。

# %%
def mse(xs, ys, w, b):
    return sum((w * x + b - y) ** 2 for x, y in zip(xs, ys)) / len(xs)


def fit_line_exact(xs, ys):
    """最小平方法的公式解：w = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)²，b = ȳ − w·x̄。"""
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    w = sxy / sxx
    return w, my - w * mx


print(fit_line_exact([1, 2, 3], [2, 3, 5]))

# %% [markdown]
# ✏️ 完成 `fit_line_gd(xs, ys, eta, steps)`：從 w = b = 0 開始，做 `steps` 次梯度下降，回傳 `(w, b)`。

# %% site
def fit_line_gd(xs, ys, eta=0.1, steps=2000):
    """用梯度下降找出讓平均平方誤差最小的直線 y = w·x + b，回傳 (w, b)。"""
    ### BEGIN SOLUTION
    n = len(xs)
    w = b = 0.0
    for _ in range(steps):
        grad_w = grad_b = 0.0
        for x, y in zip(xs, ys):
            err = w * x + b - y                 # 這個點的預測差了多少
            grad_w += 2 * err * x / n
            grad_b += 2 * err / n
        w -= eta * grad_w                       # 往下坡走一小步
        b -= eta * grad_b
    return w, b
    ### END SOLUTION

# %%
def gd_rounded(xs, ys):
    w, b = fit_line_gd(xs, ys)
    return round(w, 3), round(b, 3)


def gd_matches_exact(xs, ys):
    """梯度下降的答案，和公式解相差不到 0.001 嗎？"""
    w, b = fit_line_gd(xs, ys)
    ew, eb = fit_line_exact(xs, ys)
    return abs(w - ew) < 1e-3 and abs(b - eb) < 1e-3


def make_line_case(rng):
    while True:
        xs = [round(rng.uniform(-1, 1), 2) for _ in range(rng.randint(3, 10))]
        mx = sum(xs) / len(xs)
        if sum((x - mx) ** 2 for x in xs) / len(xs) > 0.1:     # x 不能擠在一起，不然直線怎麼畫都差不多
            break
    a, c = rng.uniform(-3, 3), rng.uniform(-2, 2)
    return (xs, [round(a * x + c + rng.gauss(0, 0.3), 2) for x in xs])


check(gd_rounded, [
    (([1, 2, 3], [2, 3, 5]), (1.5, 0.333)),
    (([0, 1], [1, 3]), (2.0, 1.0)),                  # 兩點決定一條直線
    (([-1, 0, 1], [4, 4, 4]), (0.0, 4.0)),           # 水平線
], name="fit_line_gd")
check(gd_matches_exact, random_cases(make_line_case, lambda xs, ys: True, count=100), name="fit_line_gd")

# %% [markdown]
# ### 小實驗：學習率太小、剛好、太大
#
# 同一組資料，換不同的 `eta`，看看走 10 步、100 步、1000 步之後，平均平方誤差變成多少。

# %%
try:
    xs, ys = [1, 2, 3, 4, 5], [2.1, 3.9, 6.2, 7.8, 10.1]
    best = mse(xs, ys, *fit_line_exact(xs, ys))
    print(f"公式解的平均平方誤差：{best:.4f}")
    for eta in (0.001, 0.02, 0.06, 0.1):
        row = []
        for steps in (10, 100, 1000):
            err = mse(xs, ys, *fit_line_gd(xs, ys, eta, steps))
            row.append(f"{err:.4f}" if err < 1e6 else "爆掉了")
        print(f"eta = {eta:<5}：10 步 {row[0]:>10}，100 步 {row[1]:>10}，1000 步 {row[2]:>10}")
except NotImplementedError:
    print("✏️ 先完成上面的 fit_line_gd，再回來執行這一格。")

# %% [markdown]
# `eta` 太小，一千步之後還在半路上；`eta` 適中，很快就貼近公式解；`eta` 太大，每一步都跨過谷底而且越跳越遠，誤差直接爆掉。
#
# 你可能會注意到：同樣是 `eta = 0.1`，在上一格的測試裡（x 都在 −1 到 1 之間）好好的，在這裡（x 是 1 到 5）卻爆掉了。
# 「多大算太大」和資料的範圍有關：x 越大，誤差函數的坡越陡，能用的學習率就越小。
# 所以實務上常常先把資料縮放到差不多的範圍，再開始梯度下降。網站上的互動圖解，可以讓你親手調學習率，看到同樣的現象。

# %% [markdown]
# ## 5. 挑戰：用牛頓法算整數平方根
#
# LeetCode [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/) 的題型：給一個非負整數 x，回傳 ⌊√x⌋，不能用內建的開根號。
#
# 梯度下降每一步走「斜率 × 固定的 η」；**牛頓法**更進一步，用斜率算出「剛好走到切線和 0 交會的地方」要走多遠。
# 想找 r² − x = 0 的根，牛頓法的一步是 r ← r − (r² − x) / (2r) = (r + x / r) / 2。
#
# 只用整數的版本：從 r = x 開始，只要 r · r > x，就令 r = (r + x // r) // 2。
# 它會從上方一路往下逼近，第一次 r · r ≤ x 的時候，r 就是答案。每一步大約讓「正確的位數」加倍，非常快。
#
# ✏️ 完成 `int_sqrt(x)`，不要用 `math.isqrt` 或 `** 0.5`。

# %%
def int_sqrt(x):
    """回傳 ⌊√x⌋。只用整數運算的牛頓法。"""
    ### BEGIN SOLUTION
    if x < 2:
        return x
    r = x
    while r * r > x:
        r = (r + x // r) // 2       # 牛頓法的一步：取 r 和 x / r 的平均
    return r
    ### END SOLUTION

# %%
def int_sqrt_brute(x):
    """暴力解：從 0 開始一個一個試。"""
    r = 0
    while (r + 1) * (r + 1) <= x:
        r += 1
    return r


check(int_sqrt, [((0,), 0), ((1,), 1), ((2,), 1), ((3,), 1), ((4,), 2), ((8,), 2), ((9,), 3),
                 ((15,), 3), ((16,), 4), ((2 ** 31 - 1,), 46340)])
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 3000),), int_sqrt_brute))
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 10 ** 30),), math.isqrt, seed=69))

# %% [markdown]
# ## 接下來
#
# - 相關題型：LeetCode [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/)（上面的挑戰）、
#   [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/)（和 k-means 的分配步驟一樣，比的是距離平方）。
# - 下一本筆記本是 `ch34-np-completeness.ipynb`：有些問題，目前沒有人知道怎麼快速解決。我們會學到怎麼「檢查答案」，以及問題之間的「歸約」。
