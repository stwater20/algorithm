# %% [markdown]
# # 附錄 D：矩陣
#
# 搭配網站文章：[矩陣](https://algorithm.sectools.tw/math/matrices/)
#
# 1. 自己寫矩陣乘法與轉置，順便看看 AB 和 BA 為什麼不一樣
# 2. 行列式就是「有方向的面積」：用 2 × 2 的例子驗證
# 3. 自己寫 `rank`：用列運算數出秩
# 4. 自己寫 `is_positive_definite`：用消去法判斷正定矩陣
# 5. 挑戰：原地把方陣轉 90 度（LeetCode 題型）

# %% [include] _check.py

# %% [markdown]
# ## 0. 小工具
#
# `Fraction` 讓我們做完全精確的分數運算。`det_bruteforce` 照定義把 n! 個乘積加起來，很慢，但一定對，等一下用來對答案。

# %%
from fractions import Fraction
from itertools import combinations, permutations


def det_bruteforce(A):
    """照定義計算行列式：每一種排列取一個乘積，依照逆序數的奇偶加上正負號。"""
    n = len(A)
    total = 0
    for p in permutations(range(n)):
        inversions = sum(1 for i in range(n) for j in range(i + 1, n) if p[i] > p[j])
        term = -1 if inversions % 2 else 1
        for i in range(n):
            term *= A[i][p[i]]
        total += term
    return total


def show(M, name=""):
    if name:
        print(name)
    text = [[str(v) for v in row] for row in M]
    width = max(len(s) for row in text for s in row)
    for row in text:
        print("  [ " + "  ".join(s.rjust(width) for s in row) + " ]")


print("det [[3, 1], [2, 4]] =", det_bruteforce([[3, 1], [2, 4]]))

# %% [markdown]
# ## 1. 矩陣乘法與轉置
#
# - 乘積 C = AB 的 (i, j) 位置，是「A 的第 i 列」和「B 的第 j 行」對應相乘再加起來。A 是 m × k、B 是 k × n，結果是 m × n。
# - 轉置 Aᵀ 把列和行對調：Aᵀ 的 (i, j) 就是 A 的 (j, i)。
#
# ✏️ 寫出 `mat_mul` 和 `transpose`。三層迴圈的乘法是 O(m·k·n)，方陣就是 O(n³)。

# %% site
def mat_mul(A, B):
    """A 是 m × k、B 是 k × n，回傳 m × n 的乘積 AB。"""
    ### BEGIN SOLUTION
    m, k, n = len(A), len(B), len(B[0])
    C = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            for t in range(k):
                C[i][j] += A[i][t] * B[t][j]     # 第 i 列 · 第 j 行
    return C
    ### END SOLUTION


def transpose(A):
    """回傳 A 的轉置 Aᵀ。"""
    ### BEGIN SOLUTION
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]
    ### END SOLUTION

# %%
def make_mul_case(rng):
    m, k, n = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
    A = [[rng.randint(-5, 5) for _ in range(k)] for _ in range(m)]
    B = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(k)]
    return (A, B)


check(mat_mul, [
    (([[1, 2], [3, 4]], [[5, 6], [7, 8]]), [[19, 22], [43, 50]]),
    (([[1, 2, 3]], [[4], [5], [6]]), [[32]]),                     # 列向量乘行向量：內積
    (([[4], [5]], [[1, 2]]), [[4, 8], [5, 10]]),                  # 行向量乘列向量：外積
    (([[2, 0], [0, 2]], [[1, -1], [3, 7]]), [[2, -2], [6, 14]]),
])
check(mat_mul, random_cases(make_mul_case, lambda A, B: [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]))
check(transpose, [
    (([[1, 2, 3], [4, 5, 6]],), [[1, 4], [2, 5], [3, 6]]),
    (([[7]],), [[7]]),
])
def make_transpose_case(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 5)
    return ([[rng.randint(0, 9) for _ in range(n)] for _ in range(m)],)


check(transpose, random_cases(make_transpose_case, lambda A: [list(col) for col in zip(*A)]))

# %% [markdown]
# 寫好之後，執行下面這一格看看兩件重要的事：
#
# - AB 和 BA 通常**不一樣**：矩陣乘法沒有交換律。
# - (AB)ᵀ = BᵀAᵀ：轉置之後，順序會倒過來。

# %%
try:
    A = [[1, 2], [0, 1]]
    B = [[0, 1], [1, 0]]
    show(mat_mul(A, B), "AB =")
    show(mat_mul(B, A), "BA =")
    print("(AB)ᵀ == BᵀAᵀ ？", transpose(mat_mul(A, B)) == mat_mul(transpose(B), transpose(A)))
    print("(AB)ᵀ == AᵀBᵀ ？", transpose(mat_mul(A, B)) == mat_mul(transpose(A), transpose(B)))
except NotImplementedError:
    print("✏️ 先完成上面的 mat_mul 和 transpose，再回來執行這一格。")

# %% [markdown]
# ## 2. 行列式就是「有方向的面積」
#
# 2 × 2 矩陣 [[a, b], [c, d]] 把單位正方形變成由 (a, c) 和 (b, d) 撐開的平行四邊形。
# 用鞋帶公式（shoelace formula）直接算這個平行四邊形的有向面積，會發現它剛好等於 ad − bc。
# 負的面積代表「方向翻轉了」：原本逆時針排列的四個角，變成順時針。

# %%
def shoelace(points):
    """多邊形的有向面積：頂點逆時針排列時是正的。"""
    s = 0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        s += x1 * y2 - x2 * y1
    return Fraction(s, 2)


for a, b, c, d in [(2, 0, 0, 3), (1, 1, 0, 1), (-1, 0, 0, 1), (1, 2, 2, 4), (3, 1, 2, 4)]:
    corners = [(0, 0), (a, c), (a + b, c + d), (b, d)]       # 單位正方形四個角的去處
    print(f"[[{a}, {b}], [{c}, {d}]]：ad − bc = {a * d - b * c:>3}，平行四邊形的有向面積 = {shoelace(corners)}")

# %% [markdown]
# ## 3. 用列運算數出秩
#
# 秩（rank）是「真正獨立」的列（或行）有幾個。做法是把矩陣化成階梯形（row echelon form）：
#
# 1. 從左到右看每一行 c，在還沒用過的列（從列 r 開始往下）裡找第一個不是 0 的數字當主元。
# 2. 找不到的話，這一行沒有主元，直接看下一行。
# 3. 找到的話，把那一列換到列 r，再把下面每一列的第 c 個數字消成 0，然後 r 加 1。
#
# 最後主元的個數 r 就是秩。用 `Fraction` 計算，才不會因為浮點誤差把「應該是 0」的數字誤判成不是 0。
# 這段程式和網站上「化成階梯形」圖解旁邊的程式碼一模一樣。

# %% site
def rank(A):
    """回傳矩陣 A（m × n，元素是整數或分數）的秩。"""
    ### BEGIN SOLUTION
    A = [[Fraction(v) for v in row] for row in A]
    m, n = len(A), len(A[0])
    r = 0                          # 下一個主元要放在列 r
    for c in range(n):
        p = r
        while p < m and A[p][c] == 0:
            p += 1
        if p == m:
            continue               # 行 c 沒有主元
        A[r], A[p] = A[p], A[r]    # 交換兩列
        for i in range(r + 1, m):
            f = A[i][c] / A[r][c]
            for j in range(c, n):
                A[i][j] -= f * A[r][j]
        r += 1
    return r
    ### END SOLUTION

# %%
def rank_bruteforce(A):
    """秩 = 最大的 k，使得某個 k × k 子矩陣的行列式不是 0。"""
    m, n = len(A), len(A[0])
    for k in range(min(m, n), 0, -1):
        for rows in combinations(range(m), k):
            for cols in combinations(range(n), k):
                if det_bruteforce([[A[i][j] for j in cols] for i in rows]) != 0:
                    return k
    return 0


def make_rank_case(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 4)
    A = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(m)]
    if m >= 2 and rng.random() < 0.5:
        # 一半的機會：讓最後一列是前兩列的組合，秩就可能變小
        s, t = rng.randint(-2, 2), rng.randint(-2, 2)
        A[-1] = [s * A[0][j] + t * A[1 % m][j] for j in range(n)]
    return (A,)


check(rank, [
    (([[2, 4, -2], [1, 2, 3], [3, 7, 1]],), 3),
    (([[1, 2, 1], [2, 1, -1], [3, 3, 0]],), 2),                 # 第三列 = 第一列 + 第二列
    (([[1, 2, 0, 3], [2, 4, 1, 7], [3, 6, 1, 10]],), 2),
    (([[0, 0], [0, 0]],), 0),
    (([[0, 5]],), 1),
    (([[1], [2], [3]],), 1),
])
check(rank, random_cases(make_rank_case, rank_bruteforce))

# %% [markdown]
# ## 4. 正定矩陣
#
# 對稱矩陣 A 叫做**正定（positive-definite）**，意思是：對每一個不是零的向量 x，xᵀAx 都大於 0。
# 直接檢查「每一個」x 做不到，但有一個很實用的等價說法：
#
# > 對稱矩陣 A 是正定的，若且唯若「不換列」的高斯消去，每一個主元都是正的。
#
# （第 k 個主元剛好等於「左上角 k × k 的行列式」除以「左上角 (k − 1) × (k − 1) 的行列式」。）
#
# ✏️ 寫出 `is_positive_definite(A)`：照順序消去，只要遇到一個主元 ≤ 0，就回傳 `False`。

# %% site
def is_positive_definite(A):
    """A 是對稱矩陣。回傳它是不是正定的。"""
    ### BEGIN SOLUTION
    n = len(A)
    M = [[Fraction(v) for v in row] for row in A]
    for k in range(n):
        if M[k][k] <= 0:
            return False           # 主元不是正的：一定不是正定
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            for j in range(k, n):
                M[i][j] -= f * M[k][j]
    return True
    ### END SOLUTION

# %%
def sylvester(A):
    """對照用：左上角每一個 k × k 子矩陣的行列式都要大於 0（Sylvester 判別法）。"""
    return all(det_bruteforce([row[:k] for row in A[:k]]) > 0 for k in range(1, len(A) + 1))


def make_symmetric_case(rng):
    n = rng.randint(1, 4)
    if rng.random() < 0.5:
        B = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(n)]       # BᵀB 一定是半正定的
        A = [[sum(B[t][i] * B[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
    else:
        A = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                A[i][j] = A[j][i] = rng.randint(-4, 6)
    return (A,)


check(is_positive_definite, [
    (([[4, 2], [2, 3]],), True),                    # xᵀAx = (2x₁ + x₂)² + 2x₂²
    (([[1, 2], [2, 1]],), False),                   # x = (1, −1) 時 xᵀAx = −2
    (([[1, 0], [0, 0]],), False),                   # 半正定，但不是正定
    (([[2, -1, 0], [-1, 2, -1], [0, -1, 2]],), True),
    (([[0, 1], [1, 5]],), False),                   # 左上角就是 0
    (([[7]],), True),
])
check(is_positive_definite, random_cases(make_symmetric_case, sylvester))

# %% [markdown]
# ## 5. 挑戰：原地把方陣順時針轉 90 度
#
# LeetCode [48. Rotate Image](https://leetcode.com/problems/rotate-image/) 的題型：把一個 n × n 的方陣**原地**順時針轉 90 度，不可以另外開一個新的方陣。
#
# 用矩陣的眼光來看：轉完之後的 (i, j) 位置，放的是原本的 (n − 1 − j, i)。
# 這個動作可以拆成兩個簡單的步驟：先**轉置**（沿著主對角線翻過去），再把**每一列左右反轉**。
# 兩個步驟都只需要交換兩個元素，所以額外空間是 O(1)。
#
# ✏️ 寫出 `rotate(matrix)`，直接修改傳進來的 `matrix`，不需要回傳任何東西。

# %%
def rotate(matrix):
    """把 n × n 的 matrix 原地順時針轉 90 度。"""
    ### BEGIN SOLUTION
    n = len(matrix)
    for i in range(n):                       # 1. 轉置：(i, j) 和 (j, i) 對調
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    for row in matrix:                       # 2. 每一列左右反轉
        row.reverse()
    ### END SOLUTION

# %%
def rotate_in_place(matrix):
    """呼叫 rotate 之後，回傳「同一個」matrix 物件，用來確認真的是原地修改。"""
    rotate(matrix)
    return matrix


check(rotate_in_place, [
    (([[1]],), [[1]]),
    (([[1, 2], [3, 4]],), [[3, 1], [4, 2]]),
    (([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), [[7, 4, 1], [8, 5, 2], [9, 6, 3]]),
], name="rotate")
check(rotate_in_place, random_cases(
    lambda rng: ([[rng.randint(-9, 9) for _ in range(n)] for n in [rng.randint(1, 7)] for _ in range(n)],),
    lambda M: [[M[len(M) - 1 - j][i] for j in range(len(M))] for i in range(len(M))],
), name="rotate")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[48. Rotate Image 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0048_rotate_image.py)
# - 想看矩陣真正派上用場的地方，可以回到第 28 章的筆記本 `ch28-matrix-operations.ipynb`：LUP 分解、反矩陣與最小平方法。
# - 這是全書最後一本筆記本了，謝謝你一路陪著自己慢慢讀到這裡。想從頭再複習一次的話，第一本是 `ch01-role-of-algorithms.ipynb`。
