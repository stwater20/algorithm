# %% [markdown]
# # 矩陣運算：解線性方程組、LUP 分解與最小平方法
#
# 搭配網站文章：[矩陣運算](https://algorithm.sectools.tw/topics/matrix-operations/)
#
# 1. 先用分數（`Fraction`）看一次「消去」與 L、U 是怎麼長出來的
# 2. 自己寫前代與回代：解三角形的方程組
# 3. 自己寫 `lup_decompose`：部分主元的 LUP 分解
# 4. 用 LUP 解方程組、求反矩陣
# 5. 小實驗：不換列時，浮點數會出什麼事
# 6. 最小平方法：替資料找一條最適合的直線
# 7. 挑戰：精確的整數行列式（CPE 題型）

# %% [include] _check.py

# %% [markdown]
# ## 0. 這本筆記本會用到的小工具
#
# Python 內建的 `fractions.Fraction` 可以做「完全不會有誤差」的分數運算，很適合拿來學消去法：
# 每一步算出來的數字都是精確的，你看到的 1/3 就真的是三分之一。
#
# 下面幾個小函式是「慢但一定對」的暴力解，等一下用來檢查你寫的程式：
# `det_bruteforce` 照行列式的定義把 n! 個乘積全部加起來，`cramer_solve` 用克拉瑪公式（Cramer's rule）解方程組。
# 它們都是 O(n · n!)，只適合很小的矩陣，但拿來對答案剛剛好。

# %%
from fractions import Fraction
from itertools import permutations


def to_fractions(M):
    """把整數矩陣（或向量）的每個元素變成 Fraction。"""
    if M and isinstance(M[0], list):
        return [[Fraction(v) for v in row] for row in M]
    return [Fraction(v) for v in M]


def mat_mul(A, B):
    """一般的矩陣乘法：(m × k) 乘 (k × n)。"""
    return [[sum(A[i][t] * B[t][j] for t in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def show(M, name=""):
    """把矩陣排整齊印出來，分數會寫成 a/b。"""
    if name:
        print(name)
    text = [[str(v) for v in row] for row in M]
    width = max(len(s) for row in text for s in row)
    for row in text:
        print("  [ " + "  ".join(s.rjust(width) for s in row) + " ]")


def det_bruteforce(A):
    """照定義：把每一種排列的乘積（加上正負號）全部加起來。"""
    n = len(A)
    total = 0
    for p in permutations(range(n)):
        inversions = sum(1 for i in range(n) for j in range(i + 1, n) if p[i] > p[j])
        term = -1 if inversions % 2 else 1
        for i in range(n):
            term *= A[i][p[i]]
        total += term
    return total


def cramer_solve(A, b):
    """克拉瑪公式：x[j] = det(把 A 的第 j 行換成 b) / det(A)。只適合很小的矩陣。"""
    d = Fraction(det_bruteforce(A))
    n = len(A)
    return [Fraction(det_bruteforce([[b[i] if c == j else A[i][c] for c in range(n)] for i in range(n)])) / d for j in range(n)]


def random_invertible(rng, n, lo=-6, hi=6):
    """隨機產生一個 n × n、行列式不是 0 的整數矩陣。"""
    while True:
        A = [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]
        if det_bruteforce(A) != 0:
            return A


show(mat_mul([[1, 2], [3, 4]], [[0, 1], [1, 0]]), "小測試：[[1, 2], [3, 4]] 乘上交換兩行的矩陣")
print("det_bruteforce([[1, 2], [3, 4]]) =", det_bruteforce([[1, 2], [3, 4]]))

# %% [markdown]
# ## 1. 先看「消去」怎麼長出 L 和 U
#
# 用網站正文的例子：三條方程式、三個未知數。每一輪拿對角線上的數字當主元，
# 把它下面的數字一個一個消成 0；用來消去的「乘數」記下來，就是 L 的內容。

# %%
def lu_trace(A):
    """不換列的高斯消去，一步一步印出來，最後回傳 (L, U)。"""
    n = len(A)
    U = to_fractions(A)
    L = [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(n):
        print(f"--- 第 {k} 輪：主元是 U[{k}][{k}] = {U[k][k]} ---")
        for i in range(k + 1, n):
            m = U[i][k] / U[k][k]
            L[i][k] = m
            for j in range(k, n):
                U[i][j] -= m * U[k][j]
            print(f"  列 {i} 減掉列 {k} 的 {m} 倍 → {[str(v) for v in U[i]]}")
    return L, U


A_page = [[2, 1, -1], [4, 5, -3], [-2, 5, 2]]
L_page, U_page = lu_trace(A_page)
show(L_page, "L =")
show(U_page, "U =")
print("L × U 等於原本的 A 嗎？", mat_mul(L_page, U_page) == A_page)

# %% [markdown]
# ## 2. 前代與回代：三角形的方程組最好解
#
# - **前代（forward substitution）**：L 是下三角，第 0 條方程式只有一個未知數，解出來之後代進第 1 條，第 1 條也只剩一個未知數……從上往下一路解完。
#   我們的 L 對角線全是 1，所以 `y[i] = b[i] − (L[i][0]·y[0] + … + L[i][i−1]·y[i−1])`。
# - **回代（back substitution）**：U 是上三角，最後一條只有一個未知數，所以從下往上解：
#   `x[i] = (y[i] − (U[i][i+1]·x[i+1] + … )) / U[i][i]`。
#
# 兩個都是 O(n²)：第 i 個未知數要做大約 i 次乘法。
#
# ✏️ 請寫出這兩個函式。傳進來的數字如果是 `Fraction`，用 `/` 算出來的也會是精確的分數。

# %% site
def forward_substitution(L, b):
    """L 是對角線全是 1 的下三角矩陣（對角線上的數字不會用到）。回傳 y，使得 L y = b。"""
    ### BEGIN SOLUTION
    n = len(b)
    y = [0] * n
    for i in range(n):
        s = sum(L[i][j] * y[j] for j in range(i))           # 上面已經求好的 y
        y[i] = b[i] - s
    return y
    ### END SOLUTION


def back_substitution(U, y):
    """U 是對角線都不是 0 的上三角矩陣。回傳 x，使得 U x = y。"""
    ### BEGIN SOLUTION
    n = len(y)
    x = [0] * n
    for i in reversed(range(n)):
        s = sum(U[i][j] * x[j] for j in range(i + 1, n))     # 下面已經求好的 x
        x[i] = (y[i] - s) / U[i][i]
    return x
    ### END SOLUTION

# %%
def make_lower_case(rng):
    n = rng.randint(1, 5)
    L = [[Fraction(1) if i == j else Fraction(rng.randint(-5, 5)) if j < i else Fraction(0) for j in range(n)] for i in range(n)]
    b = [Fraction(rng.randint(-9, 9)) for _ in range(n)]
    return (L, b)


def make_upper_case(rng):
    n = rng.randint(1, 5)
    U = [[Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])) if i == j else Fraction(rng.randint(-5, 5)) if j > i else Fraction(0)
          for j in range(n)] for i in range(n)]
    y = [Fraction(rng.randint(-9, 9)) for _ in range(n)]
    return (U, y)


check(forward_substitution, [
    (([[1, 0, 0], [2, 1, 0], [-1, 2, 1]], [1, 5, 14]), [1, 3, 9]),       # 正文的例子
    (([[1]], [7]), [7]),
    (([[1, 0], [Fraction(1, 2), 1]], [4, 5]), [4, 3]),
])
check(forward_substitution, random_cases(make_lower_case, cramer_solve))
check(back_substitution, [
    (([[2, 1, -1], [0, 3, -1], [0, 0, 3]], to_fractions([1, 3, 9])), [1, 2, 3]),   # 正文的例子
    (([[4]], [Fraction(2)]), [Fraction(1, 2)]),
    (([[1, 1], [0, 2]], to_fractions([3, 1])), [Fraction(5, 2), Fraction(1, 2)]),
])
check(back_substitution, random_cases(make_upper_case, cramer_solve))

# %% [markdown]
# ## 3. 部分主元的 LUP 分解
#
# 每一輪 k：
#
# 1. 在第 k 行、從第 k 列往下，找**絕對值最大**的數字當主元（partial pivoting）。如果全是 0，矩陣是奇異的，丟出 `ValueError`。
# 2. 把主元所在的那一列換到第 k 列。`U`、`L`（已經算好的乘數）和 `perm`（每一列原本是第幾列）要**一起**換。
# 3. 對下面的每一列 i：乘數 `L[i][k] = U[i][k] / U[k][k]`，再把第 i 列減掉第 k 列的這麼多倍。
#
# 做完之後，在 L 的對角線補上 1。回傳 `(L, U, perm)`，它們滿足「L·U 的第 i 列 = A 的第 perm[i] 列」，也就是 PA = LU。
#
# 提示：`max(range(k, n), key=lambda i: abs(U[i][k]))` 可以一行找出主元所在的列；`for M in (U, L, perm): M[k], M[r] = M[r], M[k]` 可以一次換好三樣東西。
# 這和網站上 LUP 圖解旁邊的程式碼是同一個寫法。

# %% site
def lup_decompose(A):
    """部分主元的 LUP 分解，回傳 (L, U, perm)，滿足 L·U 的第 i 列 = A 的第 perm[i] 列。"""
    n = len(A)
    ### BEGIN SOLUTION
    U = [[Fraction(v) for v in row] for row in A]           # 會慢慢變成 U
    L = [[Fraction(0)] * n for _ in range(n)]
    perm = list(range(n))                                   # 每一列原本是第幾列
    for k in range(n):
        r = max(range(k, n), key=lambda i: abs(U[i][k]))    # 絕對值最大的當主元
        if U[r][k] == 0:
            raise ValueError("奇異矩陣，沒有唯一解")
        for M in (U, L, perm):                              # 整列交換
            M[k], M[r] = M[r], M[k]
        for i in range(k + 1, n):
            L[i][k] = U[i][k] / U[k][k]                     # 乘數
            for j in range(k, n):
                U[i][j] -= L[i][k] * U[k][j]
    for i in range(n):
        L[i][i] = Fraction(1)                               # 對角線補上 1
    return L, U, perm
    ### END SOLUTION

# %%
def lup_works(A):
    """檢查 lup_decompose 的結果：形狀對、乘數不超過 1、而且 PA = LU。奇異矩陣要丟出 ValueError。"""
    n = len(A)
    try:
        L, U, perm = lup_decompose(A)
    except ValueError:
        return "奇異矩陣"
    if sorted(perm) != list(range(n)):
        return "perm 不是 0 到 n − 1 的排列"
    for i in range(n):
        for j in range(n):
            if j < i and U[i][j] != 0:
                return "U 不是上三角"
            if j > i and L[i][j] != 0:
                return "L 不是下三角"
            if j == i and L[i][j] != 1:
                return "L 的對角線不是 1"
            if j < i and abs(L[i][j]) > 1:
                return "有乘數的絕對值大於 1：主元沒有挑最大的"
    LU = mat_mul(L, U)
    if any(LU[i] != [Fraction(v) for v in A[perm[i]]] for i in range(n)):
        return "L·U 和換列之後的 A 對不起來"
    return True


check(lup_works, [
    (([[2, 1, -1], [4, 5, -3], [-2, 5, 2]],), True),
    (([[0, 2, 1], [1, 1, 2], [2, 1, 1]],), True),          # 左上角是 0，一定要換列
    (([[1, -1, -1], [-2, 5, 5], [-2, 2, 4]],), True),
    (([[5]],), True),
    (([[1, 2, 3], [2, 4, 6], [1, 0, 1]],), "奇異矩陣"),
    (([[0, 0], [0, 0]],), "奇異矩陣"),
], name="lup_decompose")
check(lup_works, random_cases(lambda rng: (random_invertible(rng, rng.randint(1, 5)),), lambda A: True), name="lup_decompose")

# %% [markdown]
# ## 4. 用 LUP 解方程組、求反矩陣
#
# 分解好之後，解 Ax = b 只要兩步：先把 b 照 `perm` 換列（得到 Pb），再前代、回代。
# 下面的 `lup_solve` 和 `inverse` 已經寫好了，它們用的是你上面寫的三個函式。
#
# 求反矩陣：A⁻¹ 的第 j 行，就是方程式 Ax = eⱼ 的解（eⱼ 是單位矩陣的第 j 行）。
# 分解只做**一次**（O(n³)），之後解 n 個方程組各花 O(n²)，總共還是 O(n³)。

# %%
def lup_solve(A, b):
    """用 LUP 分解解 A x = b。"""
    L, U, perm = lup_decompose(A)
    pb = [Fraction(b[p]) for p in perm]                      # Pb：b 跟著換列
    return back_substitution(U, forward_substitution(L, pb))


def inverse(A):
    """分解一次，解 n 個方程組，拼出反矩陣。"""
    n = len(A)
    L, U, perm = lup_decompose(A)
    columns = []
    for j in range(n):
        e = [Fraction(int(i == j)) for i in range(n)]       # 單位矩陣的第 j 行
        y = forward_substitution(L, [e[p] for p in perm])
        columns.append(back_substitution(U, y))
    return [[columns[j][i] for j in range(n)] for i in range(n)]


def make_system(rng):
    A = random_invertible(rng, rng.randint(1, 4))
    return (A, [rng.randint(-9, 9) for _ in A])


check(lup_solve, [(([[2, 1, -1], [4, 5, -3], [-2, 5, 2]], [1, 5, 14]), [1, 2, 3])])
check(lup_solve, random_cases(make_system, cramer_solve, count=100))
check(lambda A: mat_mul(A, inverse(A)) == [[int(i == j) for j in range(len(A))] for i in range(len(A))],
      random_cases(lambda rng: (random_invertible(rng, rng.randint(1, 4)),), lambda A: True, count=100), name="inverse")

try:
    show(inverse([[2, 1, -1], [4, 5, -3], [-2, 5, 2]]), "正文例子的反矩陣：")
except NotImplementedError:
    print("✏️ 先完成上面的 forward_substitution、back_substitution 和 lup_decompose，再回來執行這一格。")

# %% [markdown]
# ## 5. 小實驗：不換列的時候，浮點數會出什麼事
#
# 方程組 ε·x + y = 1、x + y = 2 的答案非常接近 x = 1、y = 1。
# 如果直接拿很小的 ε 當主元，乘數會是 1/ε，非常大；用一般的浮點數（`float`）計算時，1 和 2 這些小數字就會被「吃掉」。
# 換列之後，主元是 1，乘數只有 ε，一切都很平穩。這個實驗不需要你寫任何程式，直接執行就好。

# %%
def solve_without_pivot(eps):
    m = 1 / eps                       # 乘數很大
    u = 1 - m                         # U 右下角
    c = 2 - m                         # 消去後的右手邊
    y = c / u
    x = (1 - y) / eps
    return x, y


def solve_with_pivot(eps):
    m = eps                           # 換列之後，乘數很小
    u = 1 - m
    c = 1 - 2 * eps
    y = c / u
    x = 2 - y
    return x, y


print(f"{'ε':>8} | {'不換列算出的 x':>22} | {'換列算出的 x':>20}")
for k in (4, 8, 12, 15, 16, 17, 20):
    eps = 10.0 ** -k
    print(f"{'1e-' + str(k):>8} | {solve_without_pivot(eps)[0]:>22.15f} | {solve_with_pivot(eps)[0]:>20.15f}")

# %% [markdown]
# 不換列的那一欄，從 ε = 10⁻⁸ 左右開始出現看得見的誤差，到了 10⁻¹⁷ 之後乾脆算出 x = 0，完全錯了。
# 用 `Fraction` 計算就不會有這個問題，但真實世界的數值計算幾乎都用浮點數，所以「挑絕對值最大的主元」是必備的好習慣。

# %% [markdown]
# ## 6. 最小平方法：替資料找一條最適合的直線
#
# 有 n 個資料點 (xᵢ, yᵢ)，想找一條直線 y = m·x + c，讓「殘差的平方和」∑ (yᵢ − m·xᵢ − c)² 越小越好。
# 把未知數寫成 [c, m]，設計矩陣 A 的每一列是 [1, xᵢ]，最適合的係數會滿足**正規方程式（normal equations）**：
#
# ```
# AᵀA · [c, m] = Aᵀ y
# [  n     ∑x  ] [c]   [ ∑y  ]
# [ ∑x    ∑x²  ] [m] = [ ∑xy ]
# ```
#
# ✏️ 請寫出 `least_squares_line(points)`，回傳 `(m, c)`，用 `Fraction` 算出精確的答案。
# 只有 2 × 2，可以直接消去（或用克拉瑪公式）；想練習的話，也可以呼叫你寫好的 `lup_solve`。
# 題目保證至少有兩個不同的 x，所以答案是唯一的。

# %% site
def least_squares_line(points):
    """points 是 [(x, y), ...]。回傳 (m, c)：讓殘差平方和最小的直線 y = m·x + c。"""
    ### BEGIN SOLUTION
    n = len(points)
    sx = sum(Fraction(x) for x, _ in points)
    sy = sum(Fraction(y) for _, y in points)
    sxx = sum(Fraction(x) * x for x, _ in points)
    sxy = sum(Fraction(x) * y for x, y in points)
    det = n * sxx - sx * sx                  # AᵀA 的行列式；x 不全相同時一定大於 0
    m = (n * sxy - sx * sy) / det
    c = (sy - m * sx) / n                    # 第一條正規方程式：n·c + ∑x·m = ∑y
    return m, c
    ### END SOLUTION

# %%
def sse(points, m, c):
    return sum((Fraction(y) - m * x - c) ** 2 for x, y in points)


def is_best_line(points):
    """不看公式，直接驗證「最好」：殘差和 x 都正交，而且附近的直線都不會更好。"""
    m, c = least_squares_line(points)
    r = [Fraction(y) - m * x - c for x, y in points]
    if sum(r) != 0 or sum(x * ri for (x, _), ri in zip(points, r)) != 0:
        return "殘差沒有和 [1, …, 1]、[x₁, …, xₙ] 都垂直"
    best = sse(points, m, c)
    d = Fraction(1, 100)
    for dm, dc in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, -d), (d, -d), (-d, d)):
        if sse(points, m + dm, c + dc) < best:
            return "找到了更好的直線"
    return True


def make_points(rng):
    n = rng.randint(2, 8)
    pts = [(rng.randint(0, 10), rng.randint(-5, 15)) for _ in range(n)]
    if len({x for x, _ in pts}) < 2:
        pts.append((pts[0][0] + 1, rng.randint(-5, 15)))
    return (pts,)


check(least_squares_line, [
    (([(1, 2), (2, 3), (3, 5), (4, 6)],), (Fraction(7, 5), Fraction(1, 2))),     # 正文的例子
    (([(0, 1), (1, 3)],), (2, 1)),                                              # 兩點剛好決定一條線
    (([(0, 0), (1, 1), (2, 2), (3, 3)],), (1, 0)),
    (([(0, 1), (0, 3), (2, 5), (2, 7)],), (2, 2)),                              # 同一個 x 有兩個 y：取平均
])
check(is_best_line, random_cases(make_points, lambda pts: True), name="least_squares_line")

# %% [markdown]
# ## 7. 挑戰：精確的整數行列式
#
# LUP 分解順便給了我們行列式：det(A) = (−1)^(換列次數) × (U 對角線上所有主元的乘積)。
# 全部用 `Fraction` 計算，最後的答案一定是整數，而且完全沒有誤差。
#
# CPE 的 [UVa 684 Integral Determinant](https://onlinejudge.org/external/6/684.pdf) 就是這個題型：給一個整數方陣，印出它的行列式。
# 用定義（n! 項）一定來不及，用消去法只要 O(n³)。另一題 [UVa 10109 Solving Systems of Linear Equations](https://onlinejudge.org/external/101/10109.pdf)
# 則要求用分數精確地解方程組，並且分辨「唯一解、無解、無限多解」，也可以拿這一章的程式改寫。
#
# ✏️ 寫出 `determinant(A)`，回傳 Python 的 `int`。這裡不需要挑最大的主元（分數沒有誤差），找到一個不是 0 的就可以。

# %%
def determinant(A):
    """回傳整數方陣 A 的行列式（精確的 int）。"""
    ### BEGIN SOLUTION
    n = len(A)
    M = [[Fraction(v) for v in row] for row in A]
    det = Fraction(1)
    for k in range(n):
        p = next((i for i in range(k, n) if M[i][k] != 0), None)
        if p is None:
            return 0                         # 這一行找不到主元：奇異矩陣
        if p != k:
            M[k], M[p] = M[p], M[k]
            det = -det                       # 換列，行列式變號
        det *= M[k][k]
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            for j in range(k, n):
                M[i][j] -= f * M[k][j]
    return int(det)
    ### END SOLUTION

# %%
def make_det_case(rng):
    n = rng.randint(1, 5)
    return ([[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)],)


def make_big_det_case(rng):
    """大一點的矩陣：用整數的 L 和 U 乘出來，數字會比較大。"""
    n = rng.randint(8, 14)
    L = [[1 if i == j else rng.randint(-3, 3) if j < i else 0 for j in range(n)] for i in range(n)]
    U = [[rng.choice([-2, -1, 1, 2, 3]) if i == j else rng.randint(-3, 3) if j > i else 0 for j in range(n)] for i in range(n)]
    return (mat_mul(L, U),)


def det_bareiss(A):
    """對照用：Bareiss 演算法，整個消去過程只用整數，而且每一次除法都剛好整除。"""
    M = [row[:] for row in A]
    n = len(M)
    sign, prev = 1, 1
    for k in range(n - 1):
        if M[k][k] == 0:
            p = next((i for i in range(k + 1, n) if M[i][k] != 0), None)
            if p is None:
                return 0
            M[k], M[p] = M[p], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


check(determinant, [
    (([[5]],), 5),
    (([[1, 2], [3, 4]],), -2),
    (([[0, 1], [1, 0]],), -1),                                   # 換一次列，變號
    (([[2, 1, -1], [4, 5, -3], [-2, 5, 2]],), 18),               # 正文的例子：2 × 3 × 3
    (([[1, 2, 3], [2, 4, 6], [1, 0, 1]],), 0),                   # 奇異矩陣
    (([[0, 0, 2], [0, 3, 0], [4, 0, 0]],), -24),
])
check(determinant, random_cases(make_det_case, det_bruteforce))
check(determinant, random_cases(make_big_det_case, det_bareiss, count=30))

# %% [markdown]
# 想再進一步的話：當矩陣很大、數字也很大時，分數的分子分母會越長越大。
# 上面拿來對答案的 `det_bareiss` 用的是 Bareiss 演算法：整個消去過程只用整數、每一步的除法都剛好整除，是競賽裡計算大行列式的常見寫法。
#
# ## 接下來
#
# - 網站上的 LUP 圖解旁邊的程式碼，就是把這本筆記本的 `lup_decompose`、前代與回代合在一起的 `lup_solve`。
# - CPE 題目：UVa 684、UVa 10109（見上面的挑戰）。
# - 下一本筆記本是 `ch29-linear-programming.ipynb`：在一堆「不等式」的限制下，找出最好的答案。
