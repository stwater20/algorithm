# %% [markdown]
# # 附錄 C：計數與機率
#
# 搭配網站文章：[計數與機率](https://algorithm.sectools.tw/math/counting-and-probability/)
#
# 1. 數數看：排列、組合與 `itertools`
# 2. 自己寫 `binomial`：用巴斯卡三角形算 C(n, k)
# 3. 自己寫 `posterior`：貝氏定理（詐騙簡訊偵測器）
# 4. 自己寫 `binomial_distribution`：二項分布、期望值與變異數
# 5. 挑戰：網格上的路徑數（LeetCode 62 題型）
# 6. 小實驗：幾何分布要等多久、尾巴的上界有多鬆

# %% [include] _check.py

# %% [markdown]
# ## 1. 數數看
#
# Python 的 `itertools` 可以把所有排列、組合真的列出來，很適合拿來驗證公式。
#
# - 排列：n 個不同的東西排成一列，有 n! 種；只挑 k 個來排，有 n!/(n − k)! 種。
# - 組合：只在乎挑了誰、不在乎順序，有 C(n, k) = n! / (k!(n − k)!) 種。
# - 每個東西「選或不選」，一共 2ⁿ 種子集合。

# %%
import itertools
import math
import random
from fractions import Fraction

items = ["蘋果", "香蕉", "芭樂", "芒果"]
print("4 種水果排成一列：", len(list(itertools.permutations(items))), "種，4! =", math.factorial(4))
print("挑 2 種來排順序：", len(list(itertools.permutations(items, 2))), "種，4!/2! =", math.factorial(4) // math.factorial(2))
print("挑 2 種裝一盒（不管順序）：", len(list(itertools.combinations(items, 2))), "種，C(4, 2) =", math.comb(4, 2))
print("每種要或不要：", sum(1 for k in range(5) for _ in itertools.combinations(items, k)), "種子集合，2⁴ =", 2 ** 4)
print("最前面的幾種挑法：", list(itertools.combinations(items, 2))[:3], "……")

# %% [markdown]
# ## 2. 用巴斯卡三角形算 C(n, k)
#
# C(n, k) = C(n − 1, k − 1) + C(n − 1, k)：盯著第 n 個東西看，挑它的話，剩下從 n − 1 個裡挑 k − 1 個；不挑它，就從 n − 1 個裡挑 k 個。
# 兩端 C(n, 0) = C(n, n) = 1。
#
# 請一列一列算到第 n 列，回傳 C(n, k)。k < 0 或 k > n 時回傳 0。不要用 `math.comb`，也不要用階乘。

# %% site
def binomial(n, k):
    """用巴斯卡三角形的遞推算出 C(n, k)（n ≥ 0）。k 超出 0～n 時回傳 0。"""
    ### BEGIN SOLUTION
    if k < 0 or k > n:
        return 0
    row = [1]                                   # 第 0 列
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
        print(f"第 {n} 列：", " ".join(f"{binomial(n, k):>3}" for k in range(n + 1)), f"　總和 {sum(binomial(n, k) for k in range(n + 1))} = 2^{n}")
except NotImplementedError:
    print("✏️ 先完成上面的 binomial，再回來執行這一格。")

# %% [markdown]
# ## 3. 貝氏定理：被標記的簡訊，真的是詐騙嗎？
#
# 有一個詐騙簡訊偵測器：
#
# - 所有簡訊裡，詐騙佔 `prior`（例如 2%）。
# - 詐騙簡訊被它標記的機率是 `sens`（偵測率，例如 95%）。
# - 正常簡訊被它誤標記的機率是 `fpr`（誤判率，例如 5%）。
#
# 現在有一則簡訊被標記了，它真的是詐騙的機率 P(詐騙 | 被標記) 是多少？
#
# 貝氏定理：P(詐騙 | 被標記) = P(詐騙且被標記) / P(被標記)，而 P(被標記) = P(詐騙且被標記) + P(正常且被標記)。
# 輸入都是 `Fraction`，請回傳精確的 `Fraction`。

# %% site
def posterior(prior, sens, fpr):
    """回傳 P(詐騙 | 被標記)。prior、sens、fpr 都是 0～1 之間的 Fraction。"""
    ### BEGIN SOLUTION
    flagged_bad = prior * sens                  # 詐騙，而且被標記
    flagged_good = (1 - prior) * fpr            # 正常，卻被標記
    return flagged_bad / (flagged_bad + flagged_good)
    ### END SOLUTION

# %%
def posterior_by_counting(prior, sens, fpr):
    """不用公式：做一個 D × D 的「小鎮」，一格一格數。prior、sens、fpr 的分母都是 D。"""
    D = 20
    a, s, f = prior * D, sens * D, fpr * D
    flagged = flagged_bad = 0
    for i in range(D):                          # 第 i 列：i < a 的是詐騙
        for j in range(D):                      # 第 j 行：決定有沒有被標記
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
    print(f"詐騙 2%、偵測率 95%、誤判率 5%：被標記的簡訊只有 {float(p):.1%} 真的是詐騙")
    p2 = posterior(p, F(95, 100), F(5, 100))
    print(f"同一則簡訊再交給另一台獨立的偵測器，又被標記了：現在是 {float(p2):.1%}")
except NotImplementedError:
    print("✏️ 先完成上面的 posterior，再回來執行這一格。")

# %% [markdown]
# 第二次的計算，把第一次的結果當成新的 `prior`——這就是「用新的證據更新信念」。
#
# ## 4. 二項分布
#
# 丟 n 次、每次成功機率 p（彼此獨立），成功次數 X 的分布：P(X = k) = C(n, k) pᵏ (1 − p)ⁿ⁻ᵏ。
# 請回傳一個長度 n + 1 的 list，第 k 個是 P(X = k)（Fraction）。可以使用你寫好的 `binomial`，或是 `math.comb`。

# %%
def binomial_distribution(n, p):
    """回傳 [P(X = 0), P(X = 1), …, P(X = n)]，X 是 n 次獨立試驗、每次成功機率 p 時的成功次數。"""
    ### BEGIN SOLUTION
    return [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]
    ### END SOLUTION

# %%
def distribution_by_enumeration(n, p):
    """把 2ⁿ 種結果全部列出來，一種一種加。"""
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
    print(f"n = {n}、p = {p}：機率總和 = {sum(dist)}，E[X] = {mean}（np = {n * p}），Var[X] = {var}（np(1 − p) = {n * p * (1 - p)}）")
except NotImplementedError:
    print("✏️ 先完成上面的 binomial_distribution，再回來執行這一格。")

# %% [markdown]
# 期望值剛好是 np：把 X 拆成 n 個「第 i 次成功就是 1」的指示隨機變數，每個的期望值都是 p，加起來就是 np。
# 變異數是 np(1 − p)：每次試驗的變異數是 p(1 − p)，而**獨立**的隨機變數，變異數也可以直接相加。
#
# ## 5. 挑戰：網格上的路徑數
#
# 一個 m 列 × n 行的網格，從左上角走到右下角，每一步只能往右或往下。一共有幾種走法？
#
# 任何一條路線，都是 (m − 1) 次「往下」和 (n − 1) 次「往右」排成一列；只要決定「往下」放在哪幾步，路線就確定了。
# 所以答案是 C(m + n − 2, m − 1)。請用組合數寫出 O(m + n) 的解法。
#
# 這是 LeetCode [62. Unique Paths](https://leetcode.com/problems/unique-paths/) 的題型（它也可以用動態規劃解，第 14 章會再遇到）。

# %%
def unique_paths(m, n):
    """m × n 的網格，從左上走到右下、只能往右或往下的路線數。"""
    ### BEGIN SOLUTION
    return math.comb(m + n - 2, m - 1)
    ### END SOLUTION

# %%
def paths_by_dp(m, n):
    """動態規劃：每一格的走法 = 上面那格 + 左邊那格。"""
    row = [1] * n
    for _ in range(1, m):
        for j in range(1, n):
            row[j] += row[j - 1]
    return row[-1]


check(unique_paths, [((1, 1), 1), ((1, 7), 1), ((2, 2), 2), ((3, 7), 28), ((3, 3), 6)])
check(unique_paths, random_cases(lambda rng: (rng.randint(1, 15), rng.randint(1, 15)), paths_by_dp))

# %% [markdown]
# ## 6. 小實驗：幾何分布與尾巴
#
# **要等多久？** 每次成功機率 p，第一次成功之前要試幾次？這是幾何分布，期望值是 1/p。例如擲骰子等到 6，平均要擲 6 次。
#
# **尾巴有多小？** 丟 100 次公平硬幣，正面至少 70 次的機率是多少？我們把真正的機率，和只用平均（馬可夫）、
# 再加上變異數（柴比雪夫）得到的上界放在一起比。

# %%
rng = random.Random(2026)
for p in [F(1, 2), F(1, 6), F(1, 20)]:
    trials = []
    for _ in range(20000):
        tries = 1
        while rng.random() >= p:
            tries += 1
        trials.append(tries)
    print(f"成功機率 {str(p):>4}：平均要試 {sum(trials) / len(trials):6.2f} 次（理論值 1/p = {float(1 / p):.0f}），最多試了 {max(trials)} 次")

n, t = 100, 70
exact = sum(math.comb(n, k) for k in range(t, n + 1)) / 2 ** n
mu, var = n / 2, n / 4
print(f"\n丟 {n} 次公平硬幣，正面至少 {t} 次：")
print(f"   真正的機率         {exact:.8f}")
print(f"   馬可夫上界 μ/t     {mu / t:.8f}")
print(f"   柴比雪夫上界 σ²/(t − μ)² {var / (t - mu) ** 2:.8f}")

# %% [markdown]
# 兩個上界都是對的（真正的機率都比它們小），但鬆緊差很多：馬可夫只知道平均，柴比雪夫還知道變異數，所以緊得多。
# 更精細的工具（例如 Chernoff 上界）會用到更多資訊，得到指數級的小數字，在分析隨機演算法時非常好用。
#
# ## 接下來
#
# - 相關的網站文章：[機率分析與隨機演算法](https://algorithm.sectools.tw/basics/probabilistic-analysis/)（指示隨機變數、生日問題、蓄水池抽樣）
# - 下一本筆記本是 `appD-matrices.ipynb`：矩陣的基本運算與性質。
