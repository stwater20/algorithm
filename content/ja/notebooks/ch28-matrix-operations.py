# %% [markdown]
# # 行列演算：連立一次方程式、LUP 分解、最小二乗法
#
# サイトの解説記事：[行列演算](https://algorithm.sectools.tw/ja/topics/matrix-operations/)
#
# 1. まず分数（`Fraction`）を使って、「消去」から L と U がどう育っていくかを見る
# 2. 前進代入と後退代入を自分で書く：三角行列の連立方程式を解く
# 3. `lup_decompose` を自分で書く：部分ピボット選択つきの LUP 分解
# 4. LUP で連立方程式を解き、逆行列を求める
# 5. 小さな実験：行を入れ替えないと、浮動小数点数に何が起きるか
# 6. 最小二乗法：データにいちばん合う直線を見つける
# 7. チャレンジ：整数の行列式を誤差なく求める（オンラインジャッジの問題タイプ）

# %% [include] _check.py

# %% [markdown]
# ## 0. このノートブックで使う小さな道具
#
# Python 標準の `fractions.Fraction` を使うと、「まったく誤差のない」分数計算ができます。消去法を学ぶのにぴったりです。
# 各ステップで出てくる数がすべて正確なので、画面に出る 1/3 は本当に 3 分の 1 です。
#
# 下の小さな関数たちは「遅いけれど必ず正しい」力まかせの解法で、あとであなたのプログラムを確かめるのに使います。
# `det_bruteforce` は行列式の定義どおり n! 個の積をすべて足し合わせ、`cramer_solve` はクラメルの公式（Cramer's rule）で連立方程式を解きます。
# どちらも O(n · n!) なので、とても小さな行列にしか使えませんが、答え合わせにはちょうどよいのです。

# %%
from fractions import Fraction
from itertools import permutations


def to_fractions(M):
    """整数の行列（またはベクトル）の各成分を Fraction にする。"""
    if M and isinstance(M[0], list):
        return [[Fraction(v) for v in row] for row in M]
    return [Fraction(v) for v in M]


def mat_mul(A, B):
    """ふつうの行列の積：(m × k) と (k × n) を掛ける。"""
    return [[sum(A[i][t] * B[t][j] for t in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def show(M, name=""):
    """行列をそろえて表示する。分数は a/b の形で出る。"""
    if name:
        print(name)
    text = [[str(v) for v in row] for row in M]
    width = max(len(s) for row in text for s in row)
    for row in text:
        print("  [ " + "  ".join(s.rjust(width) for s in row) + " ]")


def det_bruteforce(A):
    """定義どおり：すべての順列について、符号をつけた積を足し合わせる。"""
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
    """クラメルの公式：x[j] = det(A の第 j 列を b に置きかえたもの) / det(A)。とても小さな行列向け。"""
    d = Fraction(det_bruteforce(A))
    n = len(A)
    return [Fraction(det_bruteforce([[b[i] if c == j else A[i][c] for c in range(n)] for i in range(n)])) / d for j in range(n)]


def random_invertible(rng, n, lo=-6, hi=6):
    """行列式が 0 でない n × n の整数行列をランダムに作る。"""
    while True:
        A = [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]
        if det_bruteforce(A) != 0:
            return A


show(mat_mul([[1, 2], [3, 4]], [[0, 1], [1, 0]]), "小さなテスト：[[1, 2], [3, 4]] に、二つの列を入れ替える行列を掛ける")
print("det_bruteforce([[1, 2], [3, 4]]) =", det_bruteforce([[1, 2], [3, 4]]))

# %% [markdown]
# ## 1. まず「消去」から L と U が育つ様子を見る
#
# サイト本文の例を使います。方程式が三つ、未知数が三つです。各ラウンドで対角線上の数をピボットにして、
# その下の数を一つずつ 0 に消していきます。消去に使った「乗数」を記録したものが、L の中身になります。

# %%
def lu_trace(A):
    """行を入れ替えないガウスの消去法を一歩ずつ表示し、最後に (L, U) を返す。"""
    n = len(A)
    U = to_fractions(A)
    L = [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(n):
        print(f"--- 第 {k} ラウンド：ピボットは U[{k}][{k}] = {U[k][k]} ---")
        for i in range(k + 1, n):
            m = U[i][k] / U[k][k]
            L[i][k] = m
            for j in range(k, n):
                U[i][j] -= m * U[k][j]
            print(f"  行 {i} から行 {k} の {m} 倍を引く → {[str(v) for v in U[i]]}")
    return L, U


A_page = [[2, 1, -1], [4, 5, -3], [-2, 5, 2]]
L_page, U_page = lu_trace(A_page)
show(L_page, "L =")
show(U_page, "U =")
print("L × U はもとの A と等しい？", mat_mul(L_page, U_page) == A_page)

# %% [markdown]
# ## 2. 前進代入と後退代入：三角行列の連立方程式はいちばん解きやすい
#
# - **前進代入（forward substitution）**：L は下三角行列なので、0 番目の方程式には未知数が一つしかありません。それを解いて 1 番目の方程式に代入すると、そこにも未知数は一つだけ残ります……と、上から下へ順に解いていきます。
#   ここでの L は対角線がすべて 1 なので、`y[i] = b[i] − (L[i][0]·y[0] + … + L[i][i−1]·y[i−1])` です。
# - **後退代入（back substitution）**：U は上三角行列で、最後の方程式に未知数が一つしかないので、下から上へ解きます。
#   `x[i] = (y[i] − (U[i][i+1]·x[i+1] + … )) / U[i][i]`。
#
# どちらも O(n²) です。i 番目の未知数には、およそ i 回の掛け算が必要です。
#
# ✏️ この二つの関数を書いてみましょう。渡される数が `Fraction` なら、`/` で計算した結果も正確な分数になります。

# %% site
def forward_substitution(L, b):
    """L は対角線がすべて 1 の下三角行列（対角線上の数は使わない）。L y = b となる y を返す。"""
    ### BEGIN SOLUTION
    n = len(b)
    y = [0] * n
    for i in range(n):
        s = sum(L[i][j] * y[j] for j in range(i))           # 上ですでに求めた y
        y[i] = b[i] - s
    return y
    ### END SOLUTION


def back_substitution(U, y):
    """U は対角線に 0 がない上三角行列。U x = y となる x を返す。"""
    ### BEGIN SOLUTION
    n = len(y)
    x = [0] * n
    for i in reversed(range(n)):
        s = sum(U[i][j] * x[j] for j in range(i + 1, n))     # 下ですでに求めた x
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
    (([[1, 0, 0], [2, 1, 0], [-1, 2, 1]], [1, 5, 14]), [1, 3, 9]),       # 本文の例
    (([[1]], [7]), [7]),
    (([[1, 0], [Fraction(1, 2), 1]], [4, 5]), [4, 3]),
])
check(forward_substitution, random_cases(make_lower_case, cramer_solve))
check(back_substitution, [
    (([[2, 1, -1], [0, 3, -1], [0, 0, 3]], to_fractions([1, 3, 9])), [1, 2, 3]),   # 本文の例
    (([[4]], [Fraction(2)]), [Fraction(1, 2)]),
    (([[1, 1], [0, 2]], to_fractions([3, 1])), [Fraction(5, 2), Fraction(1, 2)]),
])
check(back_substitution, random_cases(make_upper_case, cramer_solve))

# %% [markdown]
# ## 3. 部分ピボット選択つきの LUP 分解
#
# 各ラウンド k で、次のことをします。
#
# 1. 第 k 列の、第 k 行から下にある数の中で、**絶対値がいちばん大きい**ものをピボットにします（部分ピボット選択、partial pivoting）。すべて 0 なら行列は特異なので、`ValueError` を投げます。
# 2. ピボットのある行を第 k 行と入れ替えます。`U`、`L`（すでに求めた乗数）、`perm`（各行がもとは何行目だったか）を**いっしょに**入れ替えます。
# 3. その下の各行 i について、乗数 `L[i][k] = U[i][k] / U[k][k]` を求め、第 i 行から第 k 行のその倍数を引きます。
#
# 終わったら L の対角線に 1 を入れます。`(L, U, perm)` を返します。これらは「L·U の第 i 行 = A の第 perm[i] 行」、つまり PA = LU を満たします。
#
# ヒント：`max(range(k, n), key=lambda i: abs(U[i][k]))` で、ピボットのある行を一行で見つけられます。`for M in (U, L, perm): M[k], M[r] = M[r], M[k]` なら三つをまとめて入れ替えられます。
# これはサイトの LUP 分解の図解の横にあるコードと同じ書き方です。

# %% site
def lup_decompose(A):
    """部分ピボット選択つきの LUP 分解。L·U の第 i 行 = A の第 perm[i] 行 を満たす (L, U, perm) を返す。"""
    n = len(A)
    ### BEGIN SOLUTION
    U = [[Fraction(v) for v in row] for row in A]           # 少しずつ U になっていく
    L = [[Fraction(0)] * n for _ in range(n)]
    perm = list(range(n))                                   # 各行がもとは何行目だったか
    for k in range(n):
        r = max(range(k, n), key=lambda i: abs(U[i][k]))    # 絶対値が最大のものをピボットに
        if U[r][k] == 0:
            raise ValueError("特異行列なので、解が一つに決まりません")
        for M in (U, L, perm):                              # 行ごと入れ替える
            M[k], M[r] = M[r], M[k]
        for i in range(k + 1, n):
            L[i][k] = U[i][k] / U[k][k]                     # 乗数
            for j in range(k, n):
                U[i][j] -= L[i][k] * U[k][j]
    for i in range(n):
        L[i][i] = Fraction(1)                               # 対角線に 1 を入れる
    return L, U, perm
    ### END SOLUTION

# %%
def lup_works(A):
    """lup_decompose の結果を確かめる：形が正しいか、乗数が 1 を超えないか、PA = LU か。特異行列なら ValueError を投げること。"""
    n = len(A)
    try:
        L, U, perm = lup_decompose(A)
    except ValueError:
        return "特異行列"
    if sorted(perm) != list(range(n)):
        return "perm が 0 から n − 1 の並べ替えになっていません"
    for i in range(n):
        for j in range(n):
            if j < i and U[i][j] != 0:
                return "U が上三角行列になっていません"
            if j > i and L[i][j] != 0:
                return "L が下三角行列になっていません"
            if j == i and L[i][j] != 1:
                return "L の対角線が 1 になっていません"
            if j < i and abs(L[i][j]) > 1:
                return "絶対値が 1 より大きい乗数があります：ピボットに最大のものを選んでいません"
    LU = mat_mul(L, U)
    if any(LU[i] != [Fraction(v) for v in A[perm[i]]] for i in range(n)):
        return "L·U と、行を入れ替えた A が一致しません"
    return True


check(lup_works, [
    (([[2, 1, -1], [4, 5, -3], [-2, 5, 2]],), True),
    (([[0, 2, 1], [1, 1, 2], [2, 1, 1]],), True),          # 左上が 0 なので、必ず行の入れ替えが要る
    (([[1, -1, -1], [-2, 5, 5], [-2, 2, 4]],), True),
    (([[5]],), True),
    (([[1, 2, 3], [2, 4, 6], [1, 0, 1]],), "特異行列"),
    (([[0, 0], [0, 0]],), "特異行列"),
], name="lup_decompose")
check(lup_works, random_cases(lambda rng: (random_invertible(rng, rng.randint(1, 5)),), lambda A: True), name="lup_decompose")

# %% [markdown]
# ## 4. LUP で連立方程式を解き、逆行列を求める
#
# 分解ができれば、Ax = b を解くのは二ステップです。まず b を `perm` のとおりに並べ替え（Pb を得ます）、それから前進代入、後退代入をします。
# 下の `lup_solve` と `inverse` はもう書いてあります。どちらも、あなたが上で書いた三つの関数を使います。
#
# 逆行列：A⁻¹ の第 j 列は、方程式 Ax = eⱼ の解です（eⱼ は単位行列の第 j 列）。
# 分解は**一回だけ**（O(n³)）で、そのあと n 個の方程式をそれぞれ O(n²) で解くので、全体でもやはり O(n³) です。

# %%
def lup_solve(A, b):
    """LUP 分解で A x = b を解く。"""
    L, U, perm = lup_decompose(A)
    pb = [Fraction(b[p]) for p in perm]                      # Pb：b も同じように並べ替える
    return back_substitution(U, forward_substitution(L, pb))


def inverse(A):
    """一回分解して n 個の方程式を解き、逆行列を組み立てる。"""
    n = len(A)
    L, U, perm = lup_decompose(A)
    columns = []
    for j in range(n):
        e = [Fraction(int(i == j)) for i in range(n)]       # 単位行列の第 j 列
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
    show(inverse([[2, 1, -1], [4, 5, -3], [-2, 5, 2]]), "本文の例の逆行列：")
except NotImplementedError:
    print("✏️ 先に上の forward_substitution、back_substitution、lup_decompose を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 5. 小さな実験：行を入れ替えないと、浮動小数点数に何が起きるか
#
# 連立方程式 ε·x + y = 1、x + y = 2 の答えは、x = 1、y = 1 にとても近い値です。
# とても小さな ε をそのままピボットにすると、乗数は 1/ε でとても大きくなり、ふつうの浮動小数点数（`float`）で計算すると、1 や 2 のような小さな数が「のみ込まれて」しまいます。
# 行を入れ替えればピボットは 1、乗数は ε だけで、すべてが落ち着いています。この実験ではプログラムを書く必要はありません。そのまま実行してください。

# %%
def solve_without_pivot(eps):
    m = 1 / eps                       # 乗数がとても大きい
    u = 1 - m                         # U の右下
    c = 2 - m                         # 消去後の右辺
    y = c / u
    x = (1 - y) / eps
    return x, y


def solve_with_pivot(eps):
    m = eps                           # 行を入れ替えると、乗数はとても小さい
    u = 1 - m
    c = 1 - 2 * eps
    y = c / u
    x = 2 - y
    return x, y


print(f"{'ε':>8} | {'入れ替えなしの x':>22} | {'入れ替えありの x':>20}")
for k in (4, 8, 12, 15, 16, 17, 20):
    eps = 10.0 ** -k
    print(f"{'1e-' + str(k):>8} | {solve_without_pivot(eps)[0]:>22.15f} | {solve_with_pivot(eps)[0]:>20.15f}")

# %% [markdown]
# 入れ替えなしの列では、ε = 10⁻⁸ あたりから目に見える誤差が出はじめ、10⁻¹⁷ 以下ではとうとう x = 0 と計算され、完全にまちがった答えになります。
# `Fraction` で計算すればこの問題は起きませんが、現実の数値計算はほとんど浮動小数点数で行うので、「絶対値が最大のピボットを選ぶ」のは欠かせない良い習慣です。

# %% [markdown]
# ## 6. 最小二乗法：データにいちばん合う直線を見つける
#
# n 個のデータ点 (xᵢ, yᵢ) があり、「残差の二乗和」∑ (yᵢ − m·xᵢ − c)² ができるだけ小さくなる直線 y = m·x + c を探します。
# 未知数を [c, m] と書き、計画行列 A の各行を [1, xᵢ] にすると、最適な係数は**正規方程式（normal equations）**を満たします。
#
# ```
# AᵀA · [c, m] = Aᵀ y
# [  n     ∑x  ] [c]   [ ∑y  ]
# [ ∑x    ∑x²  ] [m] = [ ∑xy ]
# ```
#
# ✏️ `least_squares_line(points)` を書いて `(m, c)` を返してください。`Fraction` を使って正確な答えを求めます。
# 2 × 2 だけなので、そのまま消去してもクラメルの公式を使ってもかまいません。練習したいなら、書き上げた `lup_solve` を呼んでもよいでしょう。
# 異なる x が少なくとも二つあることは保証されているので、答えはただ一つに決まります。

# %% site
def least_squares_line(points):
    """points は [(x, y), ...]。残差の二乗和を最小にする直線 y = m·x + c の (m, c) を返す。"""
    ### BEGIN SOLUTION
    n = len(points)
    sx = sum(Fraction(x) for x, _ in points)
    sy = sum(Fraction(y) for _, y in points)
    sxx = sum(Fraction(x) * x for x, _ in points)
    sxy = sum(Fraction(x) * y for x, y in points)
    det = n * sxx - sx * sx                  # AᵀA の行列式。x がすべて同じでなければ必ず正
    m = (n * sxy - sx * sy) / det
    c = (sy - m * sx) / n                    # 一つ目の正規方程式：n·c + ∑x·m = ∑y
    return m, c
    ### END SOLUTION

# %%
def sse(points, m, c):
    return sum((Fraction(y) - m * x - c) ** 2 for x, y in points)


def is_best_line(points):
    """公式を見ずに「いちばん良い」ことを直接確かめる：残差が x と直交し、近くのどの直線もこれより良くない。"""
    m, c = least_squares_line(points)
    r = [Fraction(y) - m * x - c for x, y in points]
    if sum(r) != 0 or sum(x * ri for (x, _), ri in zip(points, r)) != 0:
        return "残差が [1, …, 1] と [x₁, …, xₙ] の両方と直交していません"
    best = sse(points, m, c)
    d = Fraction(1, 100)
    for dm, dc in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, -d), (d, -d), (-d, d)):
        if sse(points, m + dm, c + dc) < best:
            return "もっと良い直線が見つかりました"
    return True


def make_points(rng):
    n = rng.randint(2, 8)
    pts = [(rng.randint(0, 10), rng.randint(-5, 15)) for _ in range(n)]
    if len({x for x, _ in pts}) < 2:
        pts.append((pts[0][0] + 1, rng.randint(-5, 15)))
    return (pts,)


check(least_squares_line, [
    (([(1, 2), (2, 3), (3, 5), (4, 6)],), (Fraction(7, 5), Fraction(1, 2))),     # 本文の例
    (([(0, 1), (1, 3)],), (2, 1)),                                              # 二点でちょうど直線が決まる
    (([(0, 0), (1, 1), (2, 2), (3, 3)],), (1, 0)),
    (([(0, 1), (0, 3), (2, 5), (2, 7)],), (2, 2)),                              # 同じ x に y が二つ：平均をとる
])
check(is_best_line, random_cases(make_points, lambda pts: True), name="least_squares_line")

# %% [markdown]
# ## 7. チャレンジ：整数の行列式を誤差なく求める
#
# LUP 分解は、ついでに行列式も教えてくれます。det(A) = (−1)^(行の入れ替え回数) × (U の対角線上のピボットすべての積) です。
# すべて `Fraction` で計算すれば、最後の答えは必ず整数になり、誤差もまったくありません。
#
# オンラインジャッジ UVa の [684 Integral Determinant](https://onlinejudge.org/external/6/684.pdf) がまさにこのタイプです（台湾の大学生向けプログラミング能力検定 CPE でも出題されています）。整数の正方行列が与えられ、その行列式を出力します。
# 定義（n! 項）どおりではとても間に合いませんが、消去法なら O(n³) です。もう一題の [UVa 10109 Solving Systems of Linear Equations](https://onlinejudge.org/external/101/10109.pdf)
# では、分数で正確に連立方程式を解き、「解がただ一つ・解なし・解が無数にある」を見分けることが求められます。これもこの章のプログラムを書きかえれば解けます。
#
# ✏️ `determinant(A)` を書いて、Python の `int` を返してください。ここでは最大のピボットを選ぶ必要はありません（分数には誤差がないので）。0 でないものが見つかれば十分です。

# %%
def determinant(A):
    """整数の正方行列 A の行列式（正確な int）を返す。"""
    ### BEGIN SOLUTION
    n = len(A)
    M = [[Fraction(v) for v in row] for row in A]
    det = Fraction(1)
    for k in range(n):
        p = next((i for i in range(k, n) if M[i][k] != 0), None)
        if p is None:
            return 0                         # この列にピボットがない：特異行列
        if p != k:
            M[k], M[p] = M[p], M[k]
            det = -det                       # 行を入れ替えると、行列式の符号が変わる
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
    """少し大きな行列：整数の L と U を掛けて作るので、数も大きめになる。"""
    n = rng.randint(8, 14)
    L = [[1 if i == j else rng.randint(-3, 3) if j < i else 0 for j in range(n)] for i in range(n)]
    U = [[rng.choice([-2, -1, 1, 2, 3]) if i == j else rng.randint(-3, 3) if j > i else 0 for j in range(n)] for i in range(n)]
    return (mat_mul(L, U),)


def det_bareiss(A):
    """比較用：Bareiss のアルゴリズム。消去の全過程を整数だけで行い、毎回の割り算はちょうど割り切れる。"""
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
    (([[0, 1], [1, 0]],), -1),                                   # 一回行を入れ替えるので符号が変わる
    (([[2, 1, -1], [4, 5, -3], [-2, 5, 2]],), 18),               # 本文の例：2 × 3 × 3
    (([[1, 2, 3], [2, 4, 6], [1, 0, 1]],), 0),                   # 特異行列
    (([[0, 0, 2], [0, 3, 0], [4, 0, 0]],), -24),
])
check(determinant, random_cases(make_det_case, det_bruteforce))
check(determinant, random_cases(make_big_det_case, det_bareiss, count=30))

# %% [markdown]
# もう一歩進みたい人へ：行列が大きく、数も大きいと、分数の分子と分母がどんどん長くなっていきます。
# 上で答え合わせに使った `det_bareiss` は Bareiss のアルゴリズムで、消去の全過程を整数だけで行い、各ステップの割り算がちょうど割り切れます。競技プログラミングで大きな行列式を求めるときによく使われる書き方です。
#
# ## 次に学ぶこと
#
# - サイトの LUP 分解の図解の横にあるコードは、このノートブックの `lup_decompose` と前進代入・後退代入をひとつにまとめた `lup_solve` です。
# - オンラインジャッジの問題：UVa 684、UVa 10109（上のチャレンジを参照）。
# - 次のノートブックは `ch29-linear-programming.ipynb` です：たくさんの「不等式」の制約のもとで、いちばん良い答えを見つけます。
