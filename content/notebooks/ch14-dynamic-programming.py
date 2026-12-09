# %% [markdown]
# # 動態規劃（Dynamic Programming）
#
# 搭配網站文章：[動態規劃（Dynamic Programming）](https://algorithm.sectools.tw/techniques/dynamic-programming/)
#
# 1. 先看看「重複計算」有多可怕：費氏數列的呼叫次數
# 2. 自己寫 `cut_rod`：切鋼條，由下而上填表，再還原切法
# 3. 自己寫 `lcs`：最長共同子序列，填表之後沿著表格走回去
# 4. 看一看：矩陣鏈乘法的括號要怎麼加
# 5. 挑戰：最少硬幣數（LeetCode 322 題型）
# 6. 挑戰：編輯距離（LeetCode 72 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看看「重複計算」有多可怕
#
# 費氏數列 F(n) = F(n − 1) + F(n − 2)。直接照著定義寫遞迴，同一個 F(k) 會被算很多很多次。
# 下面數一數兩種寫法各呼叫了幾次：一種是單純遞迴，一種是加上「備忘錄」（memo），算過的答案就記下來。

# %%
def fib_naive(n, counter):
    counter[0] += 1
    if n <= 1:
        return n
    return fib_naive(n - 1, counter) + fib_naive(n - 2, counter)


def fib_memo(n, memo, counter):
    counter[0] += 1
    if n in memo:                # 備忘錄裡有，直接拿來用
        return memo[n]
    answer = n if n <= 1 else fib_memo(n - 1, memo, counter) + fib_memo(n - 2, memo, counter)
    memo[n] = answer             # 算完記下來
    return answer


for n in [10, 20, 25]:
    c1, c2 = [0], [0]
    value = fib_naive(n, c1)
    fib_memo(n, {}, c2)
    print(f"F({n}) = {value:>6}：單純遞迴呼叫了 {c1[0]:>7,} 次，加上備忘錄只呼叫了 {c2[0]:>3} 次")

# %% [markdown]
# 單純遞迴的呼叫次數幾乎是指數成長（n 每加 1，大約變成 1.6 倍）；加上備忘錄之後，呼叫次數是 2n − 1，只是線性的。
# 這就是動態規劃最核心的一句話：**同一個子問題，只算一次。**
#
# Python 也有現成的工具 `functools.lru_cache`（或 3.9 之後的 `functools.cache`），加在函式上面就會自動幫你記住答案。
# 不過遞迴太深的時候會碰到 Python 預設大約 1000 層的上限，所以解題時常常改寫成「由下而上」的迴圈版本，下一節就是這樣做。

# %% [markdown]
# ## 2. 切鋼條
#
# 一根長度 n 的鋼條，可以切成好幾段來賣；`prices[i]` 是長度 i 的一段可以賣的價錢（`prices[0]` 固定是 0）。
# 請寫 `cut_rod(prices, n)`，回傳 `(最多能賣多少錢, 一種最好的切法)`，切法用一個 list 表示每一段的長度，例如 `[2, 3, 3]`。
#
# 提示：
# - `best[j]` 表示長度 j 最多能賣多少錢，`best[0] = 0`。
# - 長度 j 的第一刀切下長度 i（1 ≤ i ≤ j），剩下的部分最好賣 `best[j - i]`，所以 `best[j] = max(prices[i] + best[j - i])`。
# - 用 `first[j]` 記下「最好的第一刀切多長」，最後從 n 開始一路往回走，就能還原出切法。

# %% site
def cut_rod(prices, n):
    """回傳 (長度 n 最多能賣的錢, 一種最好的切法)。prices[i] 是長度 i 的價錢，prices[0] = 0。"""
    ### BEGIN SOLUTION
    r = [0] * (n + 1)              # r[j]：長度 j 最多賣多少；r[0] = 0
    s = [0] * (n + 1)              # s[j]：達到 r[j] 時，第一刀切多長
    for j in range(1, n + 1):      # 由短到長，確保需要的 r[j - i] 都已經算好
        best = -1
        for i in range(1, j + 1):  # 第一刀切下長度 i
            if prices[i] + r[j - i] > best:
                best = prices[i] + r[j - i]
                s[j] = i
        r[j] = best
    pieces, k = [], n              # 沿著「第一刀」一路往回走，還原切法
    while k > 0:
        pieces.append(s[k])
        k -= s[k]
    return r[n], pieces
    ### END SOLUTION

# %%
def cut_rod_report(prices, n):
    """檢查回傳的切法真的加起來是 n，而且賣的錢和回傳的金額一樣。"""
    value, pieces = cut_rod(prices, n)
    return value, sum(pieces) == n, sum(prices[p] for p in pieces) == value


def cut_rod_brute(prices, n):
    """暴力法：把所有切法都試一次（長度 n 一共有 2 的 n − 1 次方種切法）。"""
    if n == 0:
        return 0
    return max(prices[i] + cut_rod_brute(prices, n - i) for i in range(1, n + 1))


def make_rod_case(rng):
    n = rng.randint(0, 11)
    prices = [0] + [rng.randint(1, 30) for _ in range(max(n, 1))]
    return (prices, n)


my_prices = [0, 2, 5, 9, 10, 14, 17, 19, 22]   # 網站文章用的價格表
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
        print(f"長度 {n}：最多賣 {value:>2} 元，切法 {pieces}")
except NotImplementedError:
    print("✏️ 先完成上面的 cut_rod，再回來執行這一格。")

# %% [markdown]
# ## 3. 最長共同子序列（LCS）
#
# 子序列（subsequence）是從字串裡「挑出一些字、但不改變順序」得到的字串，例如 `"ONE"` 是 `"STONE"` 的子序列。
# 請寫 `lcs(x, y)`，回傳 x 和 y 的**一個**最長共同子序列（字串）。答案可能不只一個，回傳任何一個都算對。
#
# 提示：
# - `c[i][j]` 表示「x 的前 i 個字」和「y 的前 j 個字」的 LCS 長度。第 0 列、第 0 行都是 0。
# - 如果 `x[i - 1] == y[j - 1]`，`c[i][j] = c[i - 1][j - 1] + 1`；否則 `c[i][j] = max(c[i - 1][j], c[i][j - 1])`。
# - 填完之後從 `(len(x), len(y))` 往回走：兩個字一樣就收下並往左上走，否則往比較大的那一邊走。

# %% site
def lcs(x, y):
    """回傳 x 和 y 的一個最長共同子序列。"""
    ### BEGIN SOLUTION
    m, n = len(x), len(y)
    c = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                c[i][j] = c[i - 1][j - 1] + 1          # 最後一個字配成一對
            else:
                c[i][j] = max(c[i - 1][j], c[i][j - 1])
    picked, i, j = [], m, n
    while i > 0 and j > 0:                             # 從右下角走回左上角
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
    """s 是不是 t 的子序列？"""
    it = iter(t)
    return all(ch in it for ch in s)


def lcs_report(x, y):
    s = lcs(x, y)
    return len(s), is_subsequence(s, x), is_subsequence(s, y)


def lcs_length_brute(x, y):
    """暴力法：列出 x 的每一個子序列，看看哪些也是 y 的子序列。"""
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
    (("慢慢來比較快", "快樂比較慢來"), (2, True, True)),
], name="lcs")
check(lcs_report, random_cases(
    lambda rng: ("".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9))),
                 "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9)))),
    lambda x, y: (lcs_length_brute(x, y), True, True),
), name="lcs")

# %% [markdown]
# ## 4. 看一看：矩陣鏈乘法
#
# 一串矩陣相乘，結果和括號怎麼加無關，但「要做幾次乘法」差很多。`dims` 裡相鄰兩個數字是一個矩陣的大小：
# `dims = [5, 4, 6, 2, 7]` 代表 A1 是 5×4、A2 是 4×6、A3 是 6×2、A4 是 2×7。
# `cost[i][j]` 是把 Ai 到 Aj 乘起來最少要做幾次乘法；我們依照「鏈的長度」由短到長填表。這一格是完整的示範，直接執行就好。

# %%
def matrix_chain(dims):
    n = len(dims) - 1                       # 矩陣的個數
    cost = [[0] * n for _ in range(n)]
    split = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):          # 先算短的鏈，再算長的鏈
        for i in range(n - length + 1):
            j = i + length - 1
            cost[i][j] = float("inf")
            for k in range(i, j):           # 最後一次乘法發生在 Ak 和 Ak+1 之間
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
print("最少乘法次數：", cost[0][-1])
print("最好的括號：", parenthesize(split, 0, len(dims) - 2))
print("對照：從左乘到右 ((A1 A2) A3) A4 需要", 5 * 4 * 6 + 5 * 6 * 2 + 5 * 2 * 7, "次")

# %% [markdown]
# ## 5. 挑戰：最少硬幣數
#
# 給你幾種硬幣的面額（每種都有無限多個）和一個金額，最少要幾枚硬幣才能剛好湊出這個金額？湊不出來就回傳 −1。
# 這正是 LeetCode [322. Coin Change](https://leetcode.com/problems/coin-change/) 的題型。
#
# 提示：`need[a]` 表示湊出金額 a 最少要幾枚。最後一枚硬幣如果是面額 c，前面就要湊出 a − c，所以
# `need[a] = min(need[a - c] + 1)`，對所有 c ≤ a 的面額取最小值。

# %%
def min_coins(coins, amount):
    """回傳湊出 amount 最少需要幾枚硬幣；湊不出來就回傳 -1。"""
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
    """暴力法：一層一層試，第 k 層代表用了 k 枚硬幣（其實就是廣度優先搜尋）。"""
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
# ## 6. 挑戰：編輯距離
#
# 把字串 a 變成字串 b，每一步可以「插入一個字」、「刪除一個字」或「把一個字換成另一個字」，最少要幾步？
# 這是 LeetCode [72. Edit Distance](https://leetcode.com/problems/edit-distance/) 的題型，也是拼字檢查、DNA 比對背後的基本工具。
#
# 提示：`d[i][j]` 表示 a 的前 i 個字變成 b 的前 j 個字最少要幾步。`d[i][0] = i`（全部刪掉）、`d[0][j] = j`（全部插入）。
# 最後一個字一樣就不用花力氣：`d[i][j] = d[i - 1][j - 1]`；不一樣的話，從刪除、插入、替換三種選擇裡挑最便宜的再加 1。

# %%
def edit_distance(a, b):
    """回傳把 a 變成 b 最少需要幾步（插入、刪除、替換各算一步）。"""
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
                d[i][j] = 1 + min(d[i - 1][j],        # 刪掉 a 的最後一個字
                                  d[i][j - 1],        # 在最後插入 b 的最後一個字
                                  d[i - 1][j - 1])    # 把 a 的最後一個字換成 b 的
    return d[m][n]
    ### END SOLUTION

# %%
def edit_distance_brute(a, b):
    """沒有備忘錄的遞迴：直接把三種選擇都試一次（只適合很短的字串）。"""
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
    (("演算法", "算法"), 1),
    (("慢慢來", "快快來"), 2),
    (("stone", "longest"), 5),
])
check(edit_distance, random_cases(
    lambda rng: ("".join(rng.choice("ab") for _ in range(rng.randint(0, 5))),
                 "".join(rng.choice("abc") for _ in range(rng.randint(0, 5)))),
    edit_distance_brute,
))

# %% [markdown]
# 回頭看看這一本筆記本的四個問題，它們的寫法其實都長得很像：
#
# 1. 先決定表格的一格代表什麼（「前 i 個字和前 j 個字」、「金額 a」、「長度 j」）。
# 2. 想清楚「最後一步」有哪些選擇，寫出一格和更小的格子之間的關係。
# 3. 依照「需要的格子都已經算好」的順序把表格填滿。
# 4. 需要最佳解本身的話，就多記一個「當初選了哪一個」，最後再走回去。
#
# ## 接下來
#
# - CPE 題目：[UVa 674 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva674_coin_change.py)、[UVa 10405 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10405_longest_common_subsequence.py)
# - LeetCode：[72. Edit Distance](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0072_edit_distance.py)、[300. Longest Increasing Subsequence](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0300_longest_increasing_subsequence.py)、[322. Coin Change](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0322_coin_change.py)
# - 下一本筆記本是 `ch15-greedy.ipynb`：如果每一步都有一個「看起來最好」的選擇，而且它真的不會吃虧，就不需要填整張表了。
