# %% [markdown]
# # 機率分析與隨機演算法
#
# 搭配網站文章：[機率分析與隨機演算法](https://algorithm.sectools.tw/basics/probabilistic-analysis/)
#
# 1. 搬家問題：自己寫 `count_moves`，再用模擬驗證「平均搬 Hₙ 次」
# 2. 自己寫 Fisher–Yates 洗牌（LeetCode 384 題型）
# 3. 小實驗：天真的洗法為什麼不公平（把所有抽法都列出來）
# 4. 自己寫生日問題的精確機率
# 5. 挑戰：蓄水池抽樣（LeetCode 382 題型）
# 6. 小實驗：球與箱子、集點卡、最長連續正面、看房子的 1/e 法則

# %% [include] _check.py

# %% [markdown]
# ## 1. 搬家問題
#
# 你接下來會一間一間地看房子，每看完一間就當場決定：只要比現在住的好，就搬過去（第一間一定會搬進去）。
# 每一次搬家都要花一筆錢，所以我們想知道：**總共會搬幾次？**
#
# 請寫 `count_moves(scores)`：`scores` 是依照看房順序排好的分數（都不一樣），回傳會搬幾次家。

# %% site
def count_moves(scores):
    """依序看房子，只要比現在住的好就搬。回傳搬家的次數（第一間也算一次）。"""
    ### BEGIN SOLUTION
    best = float("-inf")
    moves = 0
    for s in scores:
        if s > best:          # 遇到「到目前為止最好」的房子
            best = s
            moves += 1
    return moves
    ### END SOLUTION

# %%
def moves_brute(scores):
    """第 i 間會讓你搬家，若且唯若它比前面每一間都好。"""
    return sum(1 for i, s in enumerate(scores) if all(s > t for t in scores[:i]))


check(count_moves, [(([],), 0), (([42],), 1), (([1, 2, 3, 4],), 4), (([4, 3, 2, 1],), 1), (([52, 71, 64, 88, 40, 93, 77, 60],), 4)])
check(count_moves, random_cases(lambda rng: (rng.sample(range(1000), rng.randint(0, 15)),), moves_brute))

# %% [markdown]
# **用指示隨機變數算期望值。** 令 Xᵢ = 1 代表「第 i 間讓你搬家」，否則是 0。總搬家次數 X = X₁ + X₂ + … + Xₙ。
# 在隨機的順序下，前 i 間裡的每一間都一樣有機會是最好的，所以 P(Xᵢ = 1) = 1/i。
# 期望值的線性性質讓我們可以一項一項加起來：E[X] = 1 + 1/2 + … + 1/n = Hₙ ≈ ln n。
#
# 下面用模擬來確認這件事。

# %%
def harmonic(n):
    return sum(1 / k for k in range(1, n + 1))


rng = random.Random(5)
for n in [5, 10, 50, 200]:
    trials = 4000
    try:
        total = 0
        for _ in range(trials):
            order = list(range(n))
            rng.shuffle(order)
            total += count_moves(order)
        print(f"n = {n:>3}：模擬平均搬 {total / trials:.3f} 次，理論值 Hₙ = {harmonic(n):.3f}，最壞的情況是 {n} 次")
    except NotImplementedError:
        print("✏️ 先完成上面的 count_moves，再回來執行這一格。")
        break

# %% [markdown]
# ## 2. Fisher–Yates 洗牌
#
# 想讓每一種排列出現的機會都一樣，可以從最後一個位置往前，一次決定一個位置：
#
# 1. 讓位置 i 從 n − 1 開始，一路往下走到 1。
# 2. 每一步都從 0～i 之間公平地抽一個整數 j（i 自己也可以被抽中）。
# 3. 交換 a[i] 和 a[j]；位置 i 從此定下來，之後再也不會動。
#
# 為了能夠檢查，抽籤的工作交給參數 `rand_int(lo, hi)`（回傳 lo～hi 之間、包含兩端的一個整數）。
# 實際使用時，傳入 `random.randint` 就可以了。請**照上面的順序**呼叫 `rand_int(0, i)`。
# 這正是 LeetCode [384. Shuffle an Array](https://leetcode.com/problems/shuffle-an-array/) 的核心。

# %% site
def fisher_yates(a, rand_int):
    """把 list a 就地洗牌並回傳 a。i 從 n − 1 往下到 1，每次 j = rand_int(0, i)，交換 a[i] 和 a[j]。"""
    ### BEGIN SOLUTION
    for i in range(len(a) - 1, 0, -1):
        j = rand_int(0, i)            # 從還沒定下來的位置裡公平地抽一個
        a[i], a[j] = a[j], a[i]
    return a
    ### END SOLUTION

# %%
def scripted(choices, log):
    """做一個「照劇本抽籤」的 rand_int：依序回傳 choices，並記下每次被呼叫時的範圍。"""
    it = iter(choices)

    def rand_int(lo, hi):
        log.append((lo, hi))
        return next(it)

    return rand_int


def shuffle_with_choices(a, choices):
    log = []
    out = fisher_yates(a, scripted(choices, log))
    return out, log


def shuffle_reference(a, choices):
    a = list(a)
    for i, j in zip(range(len(a) - 1, 0, -1), choices):
        a[i], a[j] = a[j], a[i]
    return a, [(0, i) for i in range(len(a) - 1, 0, -1)]


def make_shuffle_case(rng):
    n = rng.randint(0, 9)
    return ([rng.randint(0, 99) for _ in range(n)], [rng.randint(0, i) for i in range(n - 1, 0, -1)])


check(shuffle_with_choices, [
    ((["A", "B", "C"], [2, 1]), (["A", "B", "C"], [(0, 2), (0, 1)])),
    ((["A", "B", "C"], [0, 0]), (["B", "C", "A"], [(0, 2), (0, 1)])),
    ((["X"], []), (["X"], [])),
    (([], []), ([], [])),
], name="fisher_yates")
check(shuffle_with_choices, random_cases(make_shuffle_case, shuffle_reference), name="fisher_yates")

# %% [markdown]
# 為什麼公平？n 張牌一共要抽 n − 1 次籤，抽法有 n × (n − 1) × … × 2 = n! 種，每一種的機率都一樣。
# 下面把 4 張牌的 24 種抽法全部列出來，確認它們洗出來的 24 種順序**全都不一樣**——也就是每一種排列剛好對應一種抽法。

# %%
import itertools

try:
    outcomes = []
    for choices in itertools.product(range(4), range(3), range(2)):   # i = 3、2、1 時的 j
        out, _ = shuffle_with_choices(list("ABCD"), list(choices))
        outcomes.append("".join(out))
    print(f"一共 {len(outcomes)} 種抽法，洗出 {len(set(outcomes))} 種不同的順序")
except NotImplementedError:
    print("✏️ 先完成上面的 fisher_yates，再回來執行這一格。")

# %% [markdown]
# ## 3. 小實驗：天真的洗法為什麼不公平
#
# 很多人第一次寫洗牌會這樣寫：「每個位置都和**任何一個**位置交換」。看起來更隨機，其實反而不公平：
# n 張牌有 nⁿ 種同樣可能的抽法，卻只有 n! 種排列；nⁿ 通常不能被 n! 整除，所以不可能平均分配。

# %%
from collections import Counter


def naive_outcomes(n):
    counts = Counter()
    for choices in itertools.product(range(n), repeat=n):
        a = list("ABCDEFG"[:n])
        for i, j in enumerate(choices):
            a[i], a[j] = a[j], a[i]
        counts["".join(a)] += 1
    return counts


for n in [3, 4]:
    counts = naive_outcomes(n)
    total = n ** n
    most, least = counts.most_common()[0], counts.most_common()[-1]
    print(f"{n} 張牌：{total} 種抽法分給 {len(counts)} 種排列（{total} ÷ {len(counts)} = {total / len(counts):.2f}，不是整數）")
    print(f"   最常出現的 {most[0]}：{most[1]}/{total}；最少出現的 {least[0]}：{least[1]}/{total}；公平的話每種應該是 1/{len(counts)}")

# %% [markdown]
# ## 4. 生日問題
#
# 一年有 `days` 天，房間裡有 `k` 個人，每個人的生日獨立、平均地落在某一天。**至少兩個人同一天生日**的機率是多少？
#
# 提示：先算「大家都不一樣」的機率——第 1 個人隨便，第 2 個人要避開 1 天，第 3 個人要避開 2 天……
# 再用 1 減掉它。請用 `Fraction` 算出精確的分數（`from fractions import Fraction`）。

# %%
from fractions import Fraction


def birthday_probability(k, days=365):
    """回傳 k 個人裡至少兩人同一天生日的機率（Fraction）。"""
    ### BEGIN SOLUTION
    all_different = Fraction(1)
    for i in range(k):
        all_different *= Fraction(days - i, days)   # 第 i + 1 個人要避開前面 i 天
    return 1 - all_different
    ### END SOLUTION

# %%
def birthday_brute(k, days):
    """把所有 daysᵏ 種生日組合都列出來數。"""
    total = hit = 0
    for combo in itertools.product(range(days), repeat=k):
        total += 1
        hit += len(set(combo)) < k
    return Fraction(hit, total)


check(birthday_probability, [((1, 365), Fraction(0)), ((2, 2), Fraction(1, 2)), ((3, 2), Fraction(1)), ((366, 365), Fraction(1)), ((0, 10), Fraction(0))])
check(birthday_probability, random_cases(lambda rng: (rng.randint(1, 5), rng.randint(2, 6)), birthday_brute, count=60))

# %%
try:
    for k in [5, 10, 20, 23, 30, 40, 50, 60, 70]:
        print(f"{k:>2} 個人：{float(birthday_probability(k)):7.2%}")
except NotImplementedError:
    print("✏️ 先完成上面的 birthday_probability，再回來執行這一格。")

# %% [markdown]
# 23 個人時就超過一半了。直覺的理由：23 個人可以湊成 253 對，每一對撞生日的機率是 1/365，
# 用指示隨機變數算，平均就有 253/365 ≈ 0.69 對撞在一起。
#
# ## 5. 挑戰：蓄水池抽樣（reservoir sampling）
#
# 東西一個一個流過來，你不知道總共有幾個，而且每個只能看一次。要怎麼在最後**公平地**留下其中一個？
#
# 做法：看到第 i 個（i 從 1 開始數）時，以 1/i 的機率把手上的換成它。
# 為了能檢查，請在看到第 i 個時呼叫 `rand_int(1, i)`，回傳 1 的時候就換。
#
# 這是 LeetCode [382. Linked List Random Node](https://leetcode.com/problems/linked-list-random-node/) 的題型
# （進階版：[398. Random Pick Index](https://leetcode.com/problems/random-pick-index/)）。

# %%
def reservoir_sample(stream, rand_int):
    """從只能看一次的 stream 裡公平地留下一個元素。看到第 i 個時呼叫 rand_int(1, i)，結果是 1 就換。"""
    ### BEGIN SOLUTION
    chosen = None
    for i, x in enumerate(stream, start=1):
        if rand_int(1, i) == 1:       # 機率 1/i
            chosen = x
    return chosen
    ### END SOLUTION

# %%
def reservoir_with_choices(stream, choices):
    log = []
    return reservoir_sample(iter(stream), scripted(choices, log)), log


def reservoir_reference(stream, choices):
    chosen = None
    for x, c in zip(stream, choices):
        if c == 1:
            chosen = x
    return chosen, [(1, i) for i in range(1, len(stream) + 1)]


def make_stream_case(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(0, 99) for _ in range(n)], [rng.randint(1, i) for i in range(1, n + 1)])


check(reservoir_with_choices, [
    (([7], [1]), (7, [(1, 1)])),
    (([5, 6, 7], [1, 2, 1]), (7, [(1, 1), (1, 2), (1, 3)])),
    (([5, 6, 7], [1, 1, 3]), (6, [(1, 1), (1, 2), (1, 3)])),
], name="reservoir_sample")
check(reservoir_with_choices, random_cases(make_stream_case, reservoir_reference), name="reservoir_sample")

# %% [markdown]
# 為什麼公平？第 i 個被留到最後，需要「看到它時換成它」（機率 1/i），而且之後每一個都沒有把它換掉：
# (1/i) × (i/(i+1)) × ((i+1)/(i+2)) × … × ((n−1)/n) = 1/n。前後一約分，剛好每一個都是 1/n。

# %%
try:
    picks = Counter(reservoir_sample(iter("ABCDE"), random.randint) for _ in range(50000))
    print("每個字母被留下的比例：", {k: f"{v / 50000:.3f}" for k, v in sorted(picks.items())}, "（理想值 0.200）")
except NotImplementedError:
    print("✏️ 先完成上面的 reservoir_sample，再回來執行這一格。")

# %% [markdown]
# ## 6. 小實驗：四個經典的機率現象
#
# 這些都不需要你寫程式，執行看看，再對照網站上的說明。

# %%
import math

rng = random.Random(2026)

# 球與箱子：n 顆球隨機丟進 n 個箱子
n = 10000
bins = Counter(rng.randrange(n) for _ in range(n))
print(f"【球與箱子】{n} 顆球丟進 {n} 個箱子：空箱子約佔 {1 - len(bins) / n:.3f}（理論值 1/e ≈ {1 / math.e:.3f}），最滿的箱子有 {max(bins.values())} 顆")

# 集點卡：每次隨機拿到 n 種卡片中的一種，平均要拿幾次才能集滿？
def draws_to_collect(n, rng):
    seen, draws = set(), 0
    while len(seen) < n:
        seen.add(rng.randrange(n))
        draws += 1
    return draws


for n in [10, 50]:
    avg = sum(draws_to_collect(n, rng) for _ in range(2000)) / 2000
    print(f"【集點卡】{n} 種卡片：平均要拿 {avg:.1f} 次，理論值 n·Hₙ = {n * harmonic(n):.1f}")

# 最長連續正面：丟 n 次公平的硬幣
def longest_run(flips):
    best = cur = 0
    for f in flips:
        cur = cur + 1 if f else 0
        best = max(best, cur)
    return best


for n in [100, 1000, 10000]:
    avg = sum(longest_run([rng.random() < 0.5 for _ in range(n)]) for _ in range(300)) / 300
    print(f"【連續正面】丟 {n:>5} 次：最長的連續正面平均 {avg:.2f} 次，log₂ n = {math.log2(n):.2f}")

# 線上看房子：先看 k 間「只看不搬」，之後遇到比前 k 間都好的就立刻定下來（只能搬一次）
def success_rate(n, k, trials, rng):
    win = 0
    for _ in range(trials):
        order = list(range(n))
        rng.shuffle(order)
        bar = max(order[:k]) if k else -1
        pick = next((x for x in order[k:] if x > bar), order[-1])
        win += pick == n - 1
    return win / trials


n = 20
rates = {k: success_rate(n, k, 3000, rng) for k in range(0, n, 2)}
best_k = max(rates, key=rates.get)
print(f"【看房子】n = {n}：", "、".join(f"k={k}:{r:.2f}" for k, r in rates.items()))
print(f"   最好的 k 大約是 {best_k}（n/e ≈ {n / math.e:.1f}），成功率約 {rates[best_k]:.2f}（1/e ≈ {1 / math.e:.2f}）")

# %% [markdown]
# - 球與箱子：空箱子的比例接近 1/e，這在第 11 章的雜湊表會再遇到（每個槽是一個箱子）。
# - 集點卡：要集滿 n 種，平均要 n·Hₙ ≈ n ln n 次，前面很快、最後幾張特別難等。
# - 連續正面：丟 n 次硬幣，最長的連續正面大約是 log₂ n，不會比這長太多，也不會短太多。
# - 看房子：先觀察大約 n/e 間，之後遇到比觀察期都好的就定下來，有大約 1/e ≈ 37% 的機會選到全部裡最好的那一間。
#
# ## 接下來
#
# - LeetCode：[384. Shuffle an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0384_shuffle_an_array.py)、[382. Linked List Random Node](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0382_linked_list_random_node.py)
# - 下一本筆記本是 `ch06-heapsort.ipynb`：用一棵「爸爸比孩子大」的樹來排序。
