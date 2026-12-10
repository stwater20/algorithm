# %% [markdown]
# # 行列
#
# サイトの解説記事：[行列](https://algorithm.sectools.tw/ja/math/matrices/)
#
# 1. 行列の積と転置を自分で書き、AB と BA がなぜ違うのかを見る
# 2. 行列式は「向きのついた面積」：2 × 2 の例で確かめる
# 3. `rank` を自分で書く：行基本変形で階数を数える
# 4. `is_positive_definite` を自分で書く：消去法で正定値かどうかを判定する
# 5. チャレンジ：正方行列をその場で 90 度回転させる（LeetCode のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 0. 小さな道具
#
# `Fraction` を使うと、分数の計算をまったく誤差なしで行えます。`det_bruteforce` は定義どおりに n! 個の積を足し合わせます。遅いけれど必ず正しいので、あとで答え合わせに使います。

# %%
from fractions import Fraction
from itertools import combinations, permutations


def det_bruteforce(A):
    """定義どおりに行列式を計算する：順列ごとに積を一つとり、転倒数の偶奇で符号をつける。"""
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
# ## 1. 行列の積と転置
#
# - 積 C = AB の (i, j) 成分は、「A の第 i 行」と「B の第 j 列」を成分ごとに掛けて足したものです。A が m × k、B が k × n なら、結果は m × n になります。
# - 転置 Aᵀ は行と列を入れ替えたものです。Aᵀ の (i, j) 成分は A の (j, i) 成分です。
#
# ✏️ `mat_mul` と `transpose` を書いてみましょう。三重ループの積は O(m·k·n) で、正方行列なら O(n³) です。

# %% site
def mat_mul(A, B):
    """A は m × k、B は k × n。m × n の積 AB を返す。"""
    ### BEGIN SOLUTION
    m, k, n = len(A), len(B), len(B[0])
    C = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            for t in range(k):
                C[i][j] += A[i][t] * B[t][j]     # 第 i 行 · 第 j 列
    return C
    ### END SOLUTION


def transpose(A):
    """A の転置 Aᵀ を返す。"""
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
    (([[1, 2, 3]], [[4], [5], [6]]), [[32]]),                     # 行ベクトル × 列ベクトル：内積
    (([[4], [5]], [[1, 2]]), [[4, 8], [5, 10]]),                  # 列ベクトル × 行ベクトル：外積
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
# 書けたら、下のセルを実行して、大事な二つのことを確かめましょう。
#
# - AB と BA はふつう**一致しません**。行列の積は交換法則を満たしません。
# - (AB)ᵀ = BᵀAᵀ：転置すると、掛ける順番が逆になります。

# %%
try:
    A = [[1, 2], [0, 1]]
    B = [[0, 1], [1, 0]]
    show(mat_mul(A, B), "AB =")
    show(mat_mul(B, A), "BA =")
    print("(AB)ᵀ == BᵀAᵀ ？", transpose(mat_mul(A, B)) == mat_mul(transpose(B), transpose(A)))
    print("(AB)ᵀ == AᵀBᵀ ？", transpose(mat_mul(A, B)) == mat_mul(transpose(A), transpose(B)))
except NotImplementedError:
    print("✏️ 先に上の mat_mul と transpose を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 2. 行列式は「向きのついた面積」
#
# 2 × 2 行列 [[a, b], [c, d]] は、単位正方形を (a, c) と (b, d) が張る平行四辺形に変えます。
# この平行四辺形の符号つき面積を靴ひも公式（shoelace formula）で直接計算すると、ちょうど ad − bc に等しくなることがわかります。
# 面積がマイナスなのは「向きが裏返った」というしるしです。反時計回りに並んでいた四つの角が、時計回りになります。

# %%
def shoelace(points):
    """多角形の符号つき面積：頂点が反時計回りに並んでいるときに正になる。"""
    s = 0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        s += x1 * y2 - x2 * y1
    return Fraction(s, 2)


for a, b, c, d in [(2, 0, 0, 3), (1, 1, 0, 1), (-1, 0, 0, 1), (1, 2, 2, 4), (3, 1, 2, 4)]:
    corners = [(0, 0), (a, c), (a + b, c + d), (b, d)]       # 単位正方形の四つの角の行き先
    print(f"[[{a}, {b}], [{c}, {d}]]：ad − bc = {a * d - b * c:>3}、平行四辺形の符号つき面積 = {shoelace(corners)}")

# %% [markdown]
# ## 3. 行基本変形で階数を数える
#
# 階数（rank）は、「本当に独立な」行（または列）がいくつあるかを表します。行列を行階段形（row echelon form）に変形して求めます。
#
# 1. 左から右へ各列 c を見ていき、まだ使っていない行（行 r から下）の中で、最初に 0 でない数をピボットにします。
# 2. 見つからなければ、その列にはピボットがないので、次の列へ進みます。
# 3. 見つかったら、その行を行 r と入れ替え、下にある各行の c 番目の数を 0 に消去してから、r を 1 増やします。
#
# 最後のピボットの個数 r が階数です。`Fraction` で計算すれば、浮動小数点の誤差のせいで「本当は 0 の数」を 0 でないと見誤ることがありません。
# このコードは、サイトの「行階段形」の図解の横にあるコードとまったく同じです。

# %% site
def rank(A):
    """行列 A（m × n、成分は整数か分数）の階数を返す。"""
    ### BEGIN SOLUTION
    A = [[Fraction(v) for v in row] for row in A]
    m, n = len(A), len(A[0])
    r = 0                          # 次のピボットは行 r に置く
    for c in range(n):
        p = r
        while p < m and A[p][c] == 0:
            p += 1
        if p == m:
            continue               # 列 c にはピボットがない
        A[r], A[p] = A[p], A[r]    # 二つの行を入れ替える
        for i in range(r + 1, m):
            f = A[i][c] / A[r][c]
            for j in range(c, n):
                A[i][j] -= f * A[r][j]
        r += 1
    return r
    ### END SOLUTION

# %%
def rank_bruteforce(A):
    """階数 = ある k × k 小行列の行列式が 0 でないような、最大の k。"""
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
        # 半分の確率で、最後の行を最初の二行の組み合わせにする（階数が小さくなることがある）
        s, t = rng.randint(-2, 2), rng.randint(-2, 2)
        A[-1] = [s * A[0][j] + t * A[1 % m][j] for j in range(n)]
    return (A,)


check(rank, [
    (([[2, 4, -2], [1, 2, 3], [3, 7, 1]],), 3),
    (([[1, 2, 1], [2, 1, -1], [3, 3, 0]],), 2),                 # 3 行目 = 1 行目 + 2 行目
    (([[1, 2, 0, 3], [2, 4, 1, 7], [3, 6, 1, 10]],), 2),
    (([[0, 0], [0, 0]],), 0),
    (([[0, 5]],), 1),
    (([[1], [2], [3]],), 1),
])
check(rank, random_cases(make_rank_case, rank_bruteforce))

# %% [markdown]
# ## 4. 正定値行列
#
# 対称行列 A が**正定値（positive-definite）**であるとは、0 でないどんなベクトル x についても xᵀAx が 0 より大きいことです。
# 「すべての」x を直接調べることはできませんが、とても実用的な言いかえがあります。
#
# > 対称行列 A が正定値であるのは、「行の入れ替えをしない」ガウスの消去法で、ピボットがすべて正になるとき、かつそのときに限ります。
#
# （k 番目のピボットは、「左上の k × k ブロックの行列式」を「左上の (k − 1) × (k − 1) ブロックの行列式」で割ったものにちょうど等しくなります。）
#
# ✏️ `is_positive_definite(A)` を書いてみましょう。順番に消去していき、ピボットが一つでも 0 以下になったら `False` を返します。

# %% site
def is_positive_definite(A):
    """A は対称行列。正定値かどうかを返す。"""
    ### BEGIN SOLUTION
    n = len(A)
    M = [[Fraction(v) for v in row] for row in A]
    for k in range(n):
        if M[k][k] <= 0:
            return False           # ピボットが正でない：正定値ではない
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            for j in range(k, n):
                M[i][j] -= f * M[k][j]
    return True
    ### END SOLUTION

# %%
def sylvester(A):
    """比較用：左上の k × k ブロックの行列式がすべて 0 より大きいこと（シルベスターの判定法）。"""
    return all(det_bruteforce([row[:k] for row in A[:k]]) > 0 for k in range(1, len(A) + 1))


def make_symmetric_case(rng):
    n = rng.randint(1, 4)
    if rng.random() < 0.5:
        B = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(n)]       # BᵀB は必ず半正定値
        A = [[sum(B[t][i] * B[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
    else:
        A = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                A[i][j] = A[j][i] = rng.randint(-4, 6)
    return (A,)


check(is_positive_definite, [
    (([[4, 2], [2, 3]],), True),                    # xᵀAx = (2x₁ + x₂)² + 2x₂²
    (([[1, 2], [2, 1]],), False),                   # x = (1, −1) のとき xᵀAx = −2
    (([[1, 0], [0, 0]],), False),                   # 半正定値だが、正定値ではない
    (([[2, -1, 0], [-1, 2, -1], [0, -1, 2]],), True),
    (([[0, 1], [1, 5]],), False),                   # 左上がいきなり 0
    (([[7]],), True),
])
check(is_positive_definite, random_cases(make_symmetric_case, sylvester))

# %% [markdown]
# ## 5. チャレンジ：正方行列をその場で時計回りに 90 度回転させる
#
# LeetCode [48. Rotate Image](https://leetcode.com/problems/rotate-image/) のタイプです。n × n の正方行列を、新しい行列を作らずに**その場で（in-place）**時計回りに 90 度回転させます。
#
# 行列の目で見ると、回転後の (i, j) の位置には、もとの (n − 1 − j, i) にあったものが入ります。
# この操作は、二つの簡単なステップに分けられます。まず**転置**（主対角線で折り返す）し、次に**各行を左右反転**します。
# どちらのステップも二つの要素を入れ替えるだけなので、追加の領域は O(1) です。
#
# ✏️ `rotate(matrix)` を書いてみましょう。渡された `matrix` を直接書きかえ、何も返す必要はありません。

# %%
def rotate(matrix):
    """n × n の matrix をその場で時計回りに 90 度回転させる。"""
    ### BEGIN SOLUTION
    n = len(matrix)
    for i in range(n):                       # 1. 転置：(i, j) と (j, i) を入れ替える
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    for row in matrix:                       # 2. 各行を左右反転する
        row.reverse()
    ### END SOLUTION

# %%
def rotate_in_place(matrix):
    """rotate を呼んだあと「同じ」matrix オブジェクトを返し、本当にその場で書きかえたかを確かめる。"""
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
# ## 次に学ぶこと
#
# - LeetCode：[48. Rotate Image の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0048_rotate_image.py)（解答のコメントは繁体字中国語です）
# - 行列が本当に活躍する場面を見たいなら、行列演算の章のノートブック `ch28-matrix-operations.ipynb` に戻ってみてください。LUP 分解、逆行列、最小二乗法を扱います。
# - これがこの本の最後のノートブックです。ここまで自分のペースで一歩ずつ読み進めてきたあなたに、心からお疲れさまでした。最初から復習したくなったら、最初のノートブックは `ch01-role-of-algorithms.ipynb` です。
