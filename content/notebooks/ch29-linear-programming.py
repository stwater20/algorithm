# %% [markdown]
# # 線性規劃（Linear Programming）
#
# 搭配網站文章：[線性規劃](https://algorithm.sectools.tw/topics/linear-programming/)
#
# 1. 用分數（Fraction）建立單形表
# 2. 自己寫 `pivot`：換基底的那一步
# 3. 自己寫 `solve_tableau`：完整的單形法（Bland 規則）
# 4. 和「暴力列舉所有頂點」對照
# 5. 對偶價格：最佳解的「證書」
# 6. 挑戰：把最短路徑寫成線性規劃（LeetCode 743 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 單形表長什麼樣子
#
# 這本筆記本處理的線性規劃都長這個樣子：
#
# - 最大化 c₀x₀ + c₁x₁ + … + cₙ₋₁xₙ₋₁
# - 限制：對每一列 i，A[i][0]·x₀ + … + A[i][n−1]·xₙ₋₁ ≤ b[i]，而且 **b[i] ≥ 0**
# - 所有的 xⱼ ≥ 0
#
# 因為 b ≥ 0，「全部都是 0」一定是可行解，單形法可以放心地從原點出發。
# 我們用 `fractions.Fraction` 做精確的分數運算，所以不會有任何浮點數誤差，答案可以直接用 `==` 比較。
#
# 單形表 `T` 有 m + 1 列、n + m + 1 欄：
#
# - 前 m 列是限制：先是 A 的係數，接著是鬆弛變數 s₀…sₘ₋₁ 的單位矩陣，最後一欄是 b。
# - 最後一列是「z 列」：放目標係數的**相反數**。z 列裡負的數字，代表那個變數增加時，目標值還會變大。
# - 最右下角是目前的目標值。
# - `basis[i]` 記錄第 i 列的基底變數是第幾欄。一開始，基底就是所有的鬆弛變數。

# %%
from fractions import Fraction
from itertools import combinations


def make_tableau(c, A, b):
    """建立「最大化 c·x，A x ≤ b，x ≥ 0」的初始單形表，回傳 (T, basis)。"""
    m, n = len(A), len(c)
    T = []
    for i in range(m):
        slack = [Fraction(int(i == k)) for k in range(m)]
        T.append([Fraction(v) for v in A[i]] + slack + [Fraction(b[i])])
    T.append([Fraction(-v) for v in c] + [Fraction(0)] * (m + 1))
    basis = list(range(n, n + m))
    return T, basis


def show_tableau(T, basis, n):
    """把單形表印得整齊一點。"""
    m = len(T) - 1
    names = [f"x{j}" for j in range(n)] + [f"s{i}" for i in range(m)]
    print("basis " + "".join(name.rjust(7) for name in names) + "b".rjust(7))
    for i, row in enumerate(T):
        label = names[basis[i]] if i < m else "z"
        print(label.ljust(6) + "".join(str(v).rjust(7) for v in row))
    print()


# 網站上的麵包店：x0 是餅乾的批數、x1 是蛋糕的批數
T, basis = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
show_tableau(T, basis, 2)

# %% [markdown]
# ## 2. 自己寫 `pivot`
#
# 換基底（pivot）是單形法唯一的「動作」。選定主元 `T[r][e]` 之後：
#
# 1. 把第 r 列整列除以主元，讓主元變成 1。
# 2. 對其他每一列 i（包含 z 列），減去「`T[i][e]` 倍的新第 r 列」，讓第 e 欄的其他數字都變成 0。
#
# 請回傳一個**新的**單形表，不要修改傳進來的 `T`（這樣比較好除錯，也比較好往回看）。

# %% site
def pivot(T, r, e):
    """以 T[r][e] 為主元換基底，回傳新的單形表（不修改原本的 T）。"""
    ### BEGIN SOLUTION
    a = T[r][e]
    new_r = [v / a for v in T[r]]             # 主元那一列整列除以主元，主元變成 1
    result = []
    for i, row in enumerate(T):
        if i == r:
            result.append(new_r)
        else:
            k = row[e]                        # 用主元列把這一列的第 e 欄消成 0
            result.append([row[j] - k * new_r[j] for j in range(len(row))])
    return result
    ### END SOLUTION

# %%
def fr_rows(rows):
    """把 '2/3' 這種字串轉成 Fraction，方便寫測試。"""
    return [[Fraction(v) for v in row] for row in rows]


def pivot_ok(T, r, e):
    """檢查 pivot 的結果：第 e 欄變成單位向量，而且每一列都是原本的列做「列運算」得來的。"""
    before = [row[:] for row in T]
    P = pivot(T, r, e)
    if T != before:
        return "不要修改傳進來的 T"
    a = before[r][e]
    if P[r] != [v / a for v in before[r]]:
        return False
    for i in range(len(before)):
        if i != r and [p + before[i][e] * q for p, q in zip(P[i], P[r])] != before[i]:
            return False
    return all(P[i][e] == (1 if i == r else 0) for i in range(len(P)))


def make_pivot_case(rng):
    rows, cols = rng.randint(2, 5), rng.randint(3, 7)
    T = [[Fraction(rng.randint(-6, 6), rng.randint(1, 3)) for _ in range(cols)] for _ in range(rows)]
    r, e = rng.randrange(rows - 1), rng.randrange(cols - 1)
    if T[r][e] == 0:
        T[r][e] = Fraction(rng.choice([-2, -1, 1, 2, 3]))
    return (T, r, e)


bakery_T, _ = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
check(pivot, [
    ((bakery_T, 2, 1), fr_rows([
        ["2/3", 0, 1, 0, "-1/3", 2],
        ["5/3", 0, 0, 1, "-1/3", 8],
        ["1/3", 1, 0, 0, "1/3", 6],
        [-1, 0, 0, 0, 1, 18],
    ])),
    ((fr_rows([[2, 4], [1, 5]]), 0, 0), fr_rows([[1, 2], [0, 3]])),
])
check(pivot_ok, random_cases(make_pivot_case, lambda T, r, e: True), name="pivot")

# %% [markdown]
# 寫好 `pivot` 之後，可以用它手動走一次麵包店的例子：先讓蛋糕 x1 進入基底（雞蛋那一列離開），再讓餅乾 x0 進入基底（烤箱那一列離開）。
# 每一步都看一看右下角的利潤怎麼從 0 變成 18、再變成 21。

# %%
try:
    T, basis = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
    for r, e in [(2, 1), (0, 0)]:
        T = pivot(T, r, e)
        basis[r] = e
        print(f"以第 {r} 列、第 {e} 欄為主元換基底之後：")
        show_tableau(T, basis, 2)
except NotImplementedError:
    print("✏️ 先完成上面的 pivot，再回來執行這一格。")

# %% [markdown]
# ## 3. 自己寫 `solve_tableau`：完整的單形法
#
# 從一張可行的單形表出發，重複下面的事，直到停下來：
#
# 1. **選進入變數**：如果 z 列（最右邊那一格除外）已經沒有負的數字，目前就是最佳解，回傳 `(T, basis)`。
#    否則依照 **Bland 規則**，在 z 列為負的欄位裡，挑**編號最小**的那一欄 e。
# 2. **比值測試**：對每一列 i < m，如果 `T[i][e] > 0`，算出比值 `T[i][-1] / T[i][e]`。
#    如果沒有任何一列可以算比值，代表第 e 個變數可以無限增加，回傳 `None`（無界）。
# 3. **選離開變數**：挑比值最小的那一列 r；比值一樣時，挑 `basis[i]` 最小的那一列（這也是 Bland 規則的一部分）。
# 4. 呼叫 `pivot(T, r, e)`，並把 `basis[r]` 改成 e。
#
# 一個小提醒：如果這一格跑了很久都沒有結束，多半是「繞圈圈」了，檢查一下是不是真的照 Bland 規則挑選。

# %% site
def solve_tableau(T, basis):
    """用 Bland 規則一直換基底。回傳 (最後的單形表, 基底)；如果無界，回傳 None。"""
    ### BEGIN SOLUTION
    m = len(T) - 1
    width = len(T[0]) - 1                     # 最後一欄是 b，不算變數
    basis = list(basis)
    while True:
        z = T[m]
        # 進入變數：z 列為負的欄裡，編號最小的那一個
        e = next((j for j in range(width) if z[j] < 0), None)
        if e is None:
            return T, basis                   # 沒有負的了：已經是最佳解
        rows = [i for i in range(m) if T[i][e] > 0]
        if not rows:
            return None                       # 這個變數可以無限增加：無界
        # 離開變數：比值最小的列；平手時挑基底變數編號最小的
        r = min(rows, key=lambda i: (T[i][-1] / T[i][e], basis[i]))
        T = pivot(T, r, e)
        basis[r] = e
    ### END SOLUTION

# %%
def simplex(c, A, b):
    """解「最大化 c·x，A x ≤ b，x ≥ 0」（b ≥ 0）。回傳 (最佳值, x)；無界時回傳 None。"""
    T, basis = make_tableau(c, A, b)
    result = solve_tableau(T, basis)
    if result is None:
        return None
    T, basis = result
    n, m = len(c), len(A)
    x = [Fraction(0)] * n
    for i, j in enumerate(basis):
        if j < n:                             # 基底裡的決策變數，值就是那一列的 b
            x[j] = T[i][-1]
    return T[m][-1], x


def simplex_value(c, A, b):
    """回傳最佳值（無界時回傳 None），同時檢查 x 真的可行、真的達到這個值。"""
    result = simplex(c, A, b)
    if result is None:
        return None
    value, x = result
    feasible = all(v >= 0 for v in x) and all(
        sum(Fraction(a) * v for a, v in zip(row, x)) <= bi for row, bi in zip(A, b))
    if not feasible or sum(Fraction(cj) * v for cj, v in zip(c, x)) != value:
        return "x 不可行，或是和最佳值對不上"
    return value


BEALE = ([Fraction(3, 4), -20, Fraction(1, 2), -6],
         [[Fraction(1, 4), -8, -1, 9], [Fraction(1, 2), -12, Fraction(-1, 2), 3], [0, 0, 1, 0]],
         [0, 0, 1])

check(simplex_value, [
    (([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]), 21),          # 麵包店
    (([5, 4, 6], [[3, 1, 3], [0, 1, 1], [0, 2, 0]], [18, 8, 9]), 44),  # 三種商品
    (([1, 1], [[1, -1], [-1, 1]], [2, 3]), None),                    # 無界
    (([-1, -2], [[1, 1]], [5]), 0),                                  # 什麼都不做最好
    (([3], [[2]], [0]), 0),                                          # 退化：b 是 0
    (BEALE, Fraction(5, 4)),                                         # 會讓「係數最負」規則繞圈圈的例子
], name="simplex")

# %% [markdown]
# ### 小實驗：繞圈圈
#
# 上面最後一個例子很特別。如果進入變數改用「z 列最負的那一欄」（看起來最貪心的選法），
# 單形法會在幾個基底之間一直繞圈圈，永遠停不下來。我們設定一個上限，數一數兩種規則各換了幾次基底。

# %%
def count_pivots(c, A, b, rule, limit=40):
    T, basis = make_tableau(c, A, b)
    m, width = len(A), len(T[0]) - 1
    seen = set()
    for step in range(limit):
        key = tuple(sorted(basis))
        if key in seen:
            return f"第 {step} 次換基底之後，又回到之前出現過的基底：繞圈圈了"
        seen.add(key)
        negative = [j for j in range(width) if T[m][j] < 0]
        if not negative:
            return f"換了 {step} 次基底就找到最佳解 {T[m][-1]}"
        if rule == "最負":
            e = min(negative, key=lambda j: (T[m][j], j))
        else:
            e = negative[0]
        rows = [i for i in range(m) if T[i][e] > 0]
        if not rows:
            return "無界"
        r = min(rows, key=lambda i: (T[i][-1] / T[i][e], basis[i]))
        T = pivot(T, r, e)
        basis[r] = e
    return f"換了 {limit} 次還沒結束"


try:
    print("係數最負的規則：", count_pivots(*BEALE, rule="最負"))
    print("Bland 規則：    ", count_pivots(*BEALE, rule="Bland"))
except NotImplementedError:
    print("✏️ 先完成上面的 pivot，再回來執行這一格。")

# %% [markdown]
# ## 4. 和暴力列舉頂點對照
#
# 最佳解一定可以在某個頂點找到，而每個頂點都是「n 條限制同時取等號」的交點（這裡把 xⱼ ≥ 0 也算成限制）。
# 所以最笨、但一定對的方法是：把所有「挑 n 條限制」的組合都試一遍，解出交點，留下可行的，再比較目標值。
#
# 這個方法要試的組合數會爆炸性地成長，只適合很小的問題，但拿來檢查單形法剛剛好。
# 為了確保可行區域有界，隨機產生的問題都會多加一條「所有變數加起來不超過某個數」的限制。

# %%
def solve_linear_system(M, rhs):
    """用高斯消去法解 n×n 的方程組；沒有唯一解時回傳 None。"""
    n = len(M)
    aug = [[Fraction(v) for v in M[i]] + [Fraction(rhs[i])] for i in range(n)]
    for col in range(n):
        p = next((i for i in range(col, n) if aug[i][col] != 0), None)
        if p is None:
            return None
        aug[col], aug[p] = aug[p], aug[col]
        for i in range(n):
            if i != col and aug[i][col] != 0:
                k = aug[i][col] / aug[col][col]
                aug[i] = [u - k * v for u, v in zip(aug[i], aug[col])]
    return [aug[i][n] / aug[i][i] for i in range(n)]


def brute_force_lp(c, A, b):
    """列舉所有頂點，回傳最大的目標值（假設可行區域有界）。"""
    n = len(c)
    rows = [list(r) for r in A] + [[-int(i == j) for j in range(n)] for i in range(n)]
    rhs = list(b) + [0] * n
    best = None
    for pick in combinations(range(len(rows)), n):
        x = solve_linear_system([rows[i] for i in pick], [rhs[i] for i in pick])
        if x is None:
            continue
        if all(sum(Fraction(a) * v for a, v in zip(r, x)) <= h for r, h in zip(rows, rhs)):
            value = sum(Fraction(cj) * v for cj, v in zip(c, x))
            if best is None or value > best:
                best = value
    return best


def make_bounded_lp(rng):
    n = rng.randint(2, 3)
    m = rng.randint(1, 3)
    c = [rng.randint(-3, 6) for _ in range(n)]
    A = [[rng.randint(-2, 5) for _ in range(n)] for _ in range(m)]
    b = [rng.randint(0, 12) for _ in range(m)]
    A.append([1] * n)                         # 讓可行區域一定有界
    b.append(rng.randint(1, 12))
    return (c, A, b)


print("麵包店，暴力列舉的答案：", brute_force_lp([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]))
check(simplex_value, random_cases(make_bounded_lp, brute_force_lp), name="simplex（對照暴力列舉）")

# %% [markdown]
# ## 5. 對偶價格：最佳解的「證書」
#
# 單形法停下來的時候，z 列在**鬆弛變數**底下的數字，就是每一條限制的「對偶價格」yᵢ。
# 它們有三個漂亮的性質（網站文章的「對偶」一節有比較慢的解釋）：
#
# - 每個 yᵢ ≥ 0。
# - 對每一個變數 j：A[0][j]·y₀ + A[1][j]·y₁ + … ≥ cⱼ（用這組價格「買下」一單位的 xⱼ 所需要的資源，不會比 xⱼ 賺的錢便宜）。
# - b₀y₀ + b₁y₁ + … 剛好等於最佳值。
#
# 前兩個性質保證：**任何**可行的 x，目標值都不會超過 b·y。第三個性質則說明這個上界剛好被碰到了，
# 所以 y 就是一張「x 已經是最佳解」的證書：別人不需要相信你的程式，只要做幾次乘法和加法就能驗證。
#
# 請寫 `dual_prices(c, A, b)`：建立單形表、用你的 `solve_tableau` 解完，再讀出 z 列在鬆弛變數底下的 m 個數字。

# %%
def dual_prices(c, A, b):
    """回傳每一條限制的對偶價格（list of Fraction）。假設這個線性規劃有最佳解。"""
    ### BEGIN SOLUTION
    n, m = len(c), len(A)
    T, basis = make_tableau(c, A, b)
    T, basis = solve_tableau(T, basis)
    return [T[m][n + i] for i in range(m)]    # z 列在鬆弛變數底下的數字
    ### END SOLUTION

# %%
def certificate_ok(c, A, b):
    """檢查對偶價格是不是一張合格的證書。"""
    y = dual_prices(c, A, b)
    if len(y) != len(A) or any(v < 0 for v in y):
        return "y 的長度不對，或是有負的價格"
    for j in range(len(c)):
        if sum(Fraction(A[i][j]) * y[i] for i in range(len(A))) < c[j]:
            return f"第 {j} 個變數的資源價值比 c[{j}] 還便宜"
    return sum(Fraction(bi) * yi for bi, yi in zip(b, y)) == brute_force_lp(c, A, b)


check(dual_prices, [
    (([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]), [Fraction(3, 2), 0, Fraction(1, 2)]),
    (([5, 4, 6], [[3, 1, 3], [0, 1, 1], [0, 2, 0]], [18, 8, 9]), [Fraction(5, 3), 1, Fraction(2, 3)]),
])
check(certificate_ok, random_cases(make_bounded_lp, lambda c, A, b: True), name="dual_prices（證書檢查）")

# %% [markdown]
# 換個角度看「上界」：麵包店的任何一組非負價格 y，只要滿足那兩條「買得起」的條件，b·y 就是利潤的上界。
# 下面試了幾組價格，最後一組就是單形法給的對偶價格，它把上界壓到剛好 21。這一格不需要你寫的程式。

# %%
c, A, b = [2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]
for y in ([3, 0, 0], [0, 3, 0], [1, 0, 1], [Fraction(3, 2), 0, Fraction(1, 2)]):
    ok = all(sum(A[i][j] * y[i] for i in range(3)) >= c[j] for j in range(2))
    bound = sum(b[i] * y[i] for i in range(3))
    shown = ", ".join(str(v) for v in y)
    print(f"y = ({shown})：{'可以當作上界' if ok else '不滿足條件'}，利潤一定 ≤ {bound}")

# %% [markdown]
# ## 6. 挑戰：把最短路徑寫成線性規劃
#
# LeetCode [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/) 的題型：
# 一張有方向、邊長不為負的圖，訊號從節點 k 出發，問所有節點都收到訊號最少要多久；有節點收不到就回傳 −1。
# 平常我們會用 Dijkstra 演算法，這裡請你換一個完全不同的角度：**把它寫成線性規劃，交給你的單形法**。
#
# 想像每個節點 v 有一個變數 d_v（起點的 d_k 固定是 0），對每一條從 u 到 v、長度 w 的邊，寫下限制 d_v − d_u ≤ w。
# 在這些限制底下，讓所有 d_v 的總和越大越好。就像拉緊一張用繩子綁成的網，每個 d_v 最多只能被拉到真正的最短距離。
#
# - 因為邊長 w ≥ 0，「全部都是 0」滿足所有限制，剛好符合我們的單形法需要的 b ≥ 0。
# - 如果有節點收不到訊號，它的 d_v 可以無限變大，`simplex` 會回傳 `None`。
# - 指向起點的邊（v == k）和自己指向自己的邊，限制一定成立，可以略過。
#
# `times` 裡每一筆是 `(u, v, w)`，節點編號是 1 到 n。

# %%
def network_delay_lp(times, n, k):
    """用線性規劃算出所有節點都收到訊號的最短時間；有節點收不到就回傳 -1。"""
    ### BEGIN SOLUTION
    others = [v for v in range(1, n + 1) if v != k]
    if not others:
        return 0
    index = {v: j for j, v in enumerate(others)}   # 每個不是起點的節點，對應一個變數
    A, b = [], []
    for u, v, w in times:
        if v == k or u == v:
            continue                    # 這兩種邊的限制一定成立，不用寫
        row = [0] * len(others)
        row[index[v]] += 1              # d_v − d_u ≤ w
        if u != k:
            row[index[u]] -= 1          # 起點的 d_k = 0，不用寫進去
        A.append(row)
        b.append(w)
    result = simplex([1] * len(others), A, b)      # 最大化所有 d_v 的總和
    if result is None:
        return -1                       # 無界：有節點收不到訊號
    value, d = result
    return int(max(d))
    ### END SOLUTION

# %%
def delay_reference(times, n, k):
    """對照用：Bellman-Ford，把每條邊反覆鬆弛 n − 1 輪。"""
    INF = float("inf")
    dist = [INF] * (n + 1)
    dist[k] = 0
    for _ in range(n - 1):
        for u, v, w in times:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    worst = max(dist[1:])
    return -1 if worst == INF else worst


def make_network(rng):
    n = rng.randint(1, 6)
    pairs = [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]
    rng.shuffle(pairs)
    times = [(u, v, rng.randint(0, 9)) for u, v in pairs[:rng.randint(0, len(pairs))]]
    return (times, n, rng.randint(1, n))


check(network_delay_lp, [
    (([(1, 2, 4), (1, 3, 1), (3, 2, 2)], 3, 1), 3),   # 繞路比較近
    (([(1, 2, 5)], 2, 2), -1),                         # 從 2 出發，到不了 1
    (([], 1, 1), 0),                                   # 只有起點自己
    (([(2, 1, 3), (1, 3, 0), (3, 4, 2), (2, 4, 9)], 4, 2), 5),
])
check(network_delay_lp, random_cases(make_network, delay_reference, count=150))

# %% [markdown]
# 用單形法解最短路徑當然比 Dijkstra 慢很多，但它讓你親眼看到：很多看起來毫不相關的問題，都能放進同一個框架裡。
# 這正是線性規劃最迷人的地方。
#
# ## 接下來
#
# - LeetCode：[743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py)（用 Dijkstra 的標準解法）
# - 下一本筆記本是 `ch30-fft.ipynb`：用快速傅立葉轉換，在 O(n log n) 的時間裡把兩個多項式相乘。
