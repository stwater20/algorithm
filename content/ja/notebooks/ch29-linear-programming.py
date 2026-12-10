# %% [markdown]
# # 線形計画法（Linear Programming）
#
# サイトの解説記事：[線形計画法](https://algorithm.sectools.tw/ja/topics/linear-programming/)
#
# 1. 分数（Fraction）でシンプレックス表を作る
# 2. `pivot` を自分で書く：基底を入れ替える一歩
# 3. `solve_tableau` を自分で書く：シンプレックス法の完成版（Bland のルール）
# 4. 「すべての頂点を総当たりする方法」と答え合わせをする
# 5. 双対価格：最適解の「証明書」
# 6. チャレンジ：最短経路を線形計画問題として書く（LeetCode 743 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. シンプレックス表はどんな形か
#
# このノートブックで扱う線形計画問題は、すべて次の形をしています。
#
# - c₀x₀ + c₁x₁ + … + cₙ₋₁xₙ₋₁ を最大にする
# - 制約：各行 i について A[i][0]·x₀ + … + A[i][n−1]·xₙ₋₁ ≤ b[i]、しかも **b[i] ≥ 0**
# - すべての xⱼ ≥ 0
#
# b ≥ 0 なので、「すべて 0」は必ず実行可能解です。シンプレックス法は安心して原点から出発できます。
# `fractions.Fraction` で正確な分数の計算をするので、浮動小数点の誤差はまったく出ず、答えはそのまま `==` で比べられます。
#
# シンプレックス表 `T` は m + 1 行、n + m + 1 列です。
#
# - 最初の m 行は制約です。まず A の係数、次にスラック変数 s₀…sₘ₋₁ の単位行列、最後の列が b です。
# - 最後の行は「z 行」で、目的関数の係数の**符号を反転したもの**を入れます。z 行に負の数があれば、その変数を増やすと目的関数の値がまだ大きくなる、という意味です。
# - いちばん右下が、いまの目的関数の値です。
# - `basis[i]` には、行 i の基底変数が何列目かを記録します。最初は、すべてのスラック変数が基底です。

# %%
from fractions import Fraction
from itertools import combinations


def make_tableau(c, A, b):
    """「c·x を最大化、A x ≤ b、x ≥ 0」の最初のシンプレックス表を作り、(T, basis) を返す。"""
    m, n = len(A), len(c)
    T = []
    for i in range(m):
        slack = [Fraction(int(i == k)) for k in range(m)]
        T.append([Fraction(v) for v in A[i]] + slack + [Fraction(b[i])])
    T.append([Fraction(-v) for v in c] + [Fraction(0)] * (m + 1))
    basis = list(range(n, n + m))
    return T, basis


def show_tableau(T, basis, n):
    """シンプレックス表を見やすく表示する。"""
    m = len(T) - 1
    names = [f"x{j}" for j in range(n)] + [f"s{i}" for i in range(m)]
    print("basis " + "".join(name.rjust(7) for name in names) + "b".rjust(7))
    for i, row in enumerate(T):
        label = names[basis[i]] if i < m else "z"
        print(label.ljust(6) + "".join(str(v).rjust(7) for v in row))
    print()


# サイトのベーカリー：x0 はクッキーを焼く回数、x1 はケーキを焼く回数
T, basis = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
show_tableau(T, basis, 2)

# %% [markdown]
# ## 2. `pivot` を自分で書く
#
# 基底の入れ替え（pivot）は、シンプレックス法がする唯一の「動き」です。ピボット `T[r][e]` を決めたら、
#
# 1. 行 r 全体をピボットで割り、ピボットを 1 にします。
# 2. ほかの各行 i（z 行も含む）から「新しい行 r の `T[i][e]` 倍」を引き、列 e のほかの数をすべて 0 にします。
#
# **新しい**シンプレックス表を返してください。渡された `T` は書き換えないでください（そのほうがデバッグしやすく、前の状態を振り返るのも楽です）。

# %% site
def pivot(T, r, e):
    """T[r][e] をピボットにして基底を入れ替え、新しいシンプレックス表を返す（もとの T は書き換えない）。"""
    ### BEGIN SOLUTION
    a = T[r][e]
    new_r = [v / a for v in T[r]]             # ピボットの行全体をピボットで割り、ピボットを 1 にする
    result = []
    for i, row in enumerate(T):
        if i == r:
            result.append(new_r)
        else:
            k = row[e]                        # ピボットの行を使って、この行の列 e を 0 に消す
            result.append([row[j] - k * new_r[j] for j in range(len(row))])
    return result
    ### END SOLUTION

# %%
def fr_rows(rows):
    """'2/3' のような文字列を Fraction に変える（テストを書きやすくするため）。"""
    return [[Fraction(v) for v in row] for row in rows]


def pivot_ok(T, r, e):
    """pivot の結果を確かめる：列 e が単位ベクトルになり、どの行ももとの行から「行の基本変形」で得られている。"""
    before = [row[:] for row in T]
    P = pivot(T, r, e)
    if T != before:
        return "渡された T を書き換えないでください"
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
# `pivot` が書けたら、それを使ってベーカリーの例を手で一通りたどってみましょう。まずケーキ x1 を基底に入れ（卵の行が出ていきます）、次にクッキー x0 を基底に入れます（オーブンの行が出ていきます）。
# 一歩ごとに、右下の利益が 0 から 18 へ、さらに 21 へと変わる様子を見てください。

# %%
try:
    T, basis = make_tableau([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18])
    for r, e in [(2, 1), (0, 0)]:
        T = pivot(T, r, e)
        basis[r] = e
        print(f"行 {r}・列 {e} をピボットにして基底を入れ替えた後：")
        show_tableau(T, basis, 2)
except NotImplementedError:
    print("✏️ 先に上の pivot を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 3. `solve_tableau` を自分で書く：シンプレックス法の完成版
#
# 実行可能なシンプレックス表から出発して、止まるまで次のことを繰り返します。
#
# 1. **入る変数を選ぶ**：z 行（いちばん右のマスを除く）に負の数がもうなければ、いまが最適解なので `(T, basis)` を返します。
#    そうでなければ **Bland のルール**に従い、z 行が負になっている列のうち、**番号がいちばん小さい**列 e を選びます。
# 2. **比のテスト**：i < m の各行について、`T[i][e] > 0` なら比 `T[i][-1] / T[i][e]` を計算します。
#    比を計算できる行が一つもなければ、e 番目の変数はいくらでも増やせるということなので、`None`（非有界）を返します。
# 3. **出る変数を選ぶ**：比がいちばん小さい行 r を選びます。比が同じなら、`basis[i]` がいちばん小さい行を選びます（これも Bland のルールの一部です）。
# 4. `pivot(T, r, e)` を呼び、`basis[r]` を e に変えます。
#
# ひとつ注意：このセルがいつまでも終わらないときは、たいてい「巡回」しています。本当に Bland のルールどおりに選んでいるか確かめてみてください。

# %% site
def solve_tableau(T, basis):
    """Bland のルールで基底を入れ替え続ける。(最後のシンプレックス表, 基底) を返し、非有界なら None を返す。"""
    ### BEGIN SOLUTION
    m = len(T) - 1
    width = len(T[0]) - 1                     # 最後の列は b なので、変数には数えない
    basis = list(basis)
    while True:
        z = T[m]
        # 入る変数：z 行が負の列のうち、番号がいちばん小さいもの
        e = next((j for j in range(width) if z[j] < 0), None)
        if e is None:
            return T, basis                   # 負の数がもうない：最適解
        rows = [i for i in range(m) if T[i][e] > 0]
        if not rows:
            return None                       # この変数はいくらでも増やせる：非有界
        # 出る変数：比が最小の行。同じなら基底変数の番号が小さい行
        r = min(rows, key=lambda i: (T[i][-1] / T[i][e], basis[i]))
        T = pivot(T, r, e)
        basis[r] = e
    ### END SOLUTION

# %%
def simplex(c, A, b):
    """「c·x を最大化、A x ≤ b、x ≥ 0」（b ≥ 0）を解く。(最適値, x) を返し、非有界なら None を返す。"""
    T, basis = make_tableau(c, A, b)
    result = solve_tableau(T, basis)
    if result is None:
        return None
    T, basis = result
    n, m = len(c), len(A)
    x = [Fraction(0)] * n
    for i, j in enumerate(basis):
        if j < n:                             # 基底に入っている決定変数の値は、その行の b
            x[j] = T[i][-1]
    return T[m][-1], x


def simplex_value(c, A, b):
    """最適値を返す（非有界なら None）。同時に、x が本当に実行可能で、本当にその値になるかも確かめる。"""
    result = simplex(c, A, b)
    if result is None:
        return None
    value, x = result
    feasible = all(v >= 0 for v in x) and all(
        sum(Fraction(a) * v for a, v in zip(row, x)) <= bi for row, bi in zip(A, b))
    if not feasible or sum(Fraction(cj) * v for cj, v in zip(c, x)) != value:
        return "x が実行可能でないか、最適値と合っていません"
    return value


BEALE = ([Fraction(3, 4), -20, Fraction(1, 2), -6],
         [[Fraction(1, 4), -8, -1, 9], [Fraction(1, 2), -12, Fraction(-1, 2), 3], [0, 0, 1, 0]],
         [0, 0, 1])

check(simplex_value, [
    (([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]), 21),          # ベーカリー
    (([5, 4, 6], [[3, 1, 3], [0, 1, 1], [0, 2, 0]], [18, 8, 9]), 44),  # 三種類の商品
    (([1, 1], [[1, -1], [-1, 1]], [2, 3]), None),                    # 非有界
    (([-1, -2], [[1, 1]], [5]), 0),                                  # 何もしないのがいちばん良い
    (([3], [[2]], [0]), 0),                                          # 退化：b が 0
    (BEALE, Fraction(5, 4)),                                         # 「係数がいちばん負」のルールだと巡回する例
], name="simplex")

# %% [markdown]
# ### 小さな実験：巡回
#
# 上の最後の例は特別です。入る変数を「z 行でいちばん負の列」（いちばん欲張りに見える選び方）に変えると、
# シンプレックス法はいくつかの基底のあいだをぐるぐる回り続け、いつまでも止まりません。上限を決めておいて、二つのルールがそれぞれ何回基底を入れ替えたかを数えてみましょう。

# %%
def count_pivots(c, A, b, rule, limit=40):
    T, basis = make_tableau(c, A, b)
    m, width = len(A), len(T[0]) - 1
    seen = set()
    for step in range(limit):
        key = tuple(sorted(basis))
        if key in seen:
            return f"{step} 回目の入れ替えの後、前に出てきた基底に戻りました：巡回です"
        seen.add(key)
        negative = [j for j in range(width) if T[m][j] < 0]
        if not negative:
            return f"{step} 回の入れ替えで最適解 {T[m][-1]} が見つかりました"
        if rule == "いちばん負":
            e = min(negative, key=lambda j: (T[m][j], j))
        else:
            e = negative[0]
        rows = [i for i in range(m) if T[i][e] > 0]
        if not rows:
            return "非有界"
        r = min(rows, key=lambda i: (T[i][-1] / T[i][e], basis[i]))
        T = pivot(T, r, e)
        basis[r] = e
    return f"{limit} 回入れ替えても終わりません"


try:
    print("係数がいちばん負のルール：", count_pivots(*BEALE, rule="いちばん負"))
    print("Bland のルール：          ", count_pivots(*BEALE, rule="Bland"))
except NotImplementedError:
    print("✏️ 先に上の pivot を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 4. 頂点の総当たりと答え合わせをする
#
# 最適解は必ずどこかの頂点で見つかり、どの頂点も「n 本の制約が同時に等号になる」交点です（ここでは xⱼ ≥ 0 も制約に数えます）。
# ですから、いちばん素朴だけれど必ず正しい方法は、「n 本の制約を選ぶ」組み合わせをすべて試して交点を求め、実行可能なものだけを残し、目的関数の値を比べることです。
#
# この方法で試す組み合わせの数は爆発的に増えるので、とても小さな問題にしか使えませんが、シンプレックス法を確かめるにはちょうどいい道具です。
# 実行可能領域が必ず有界になるように、ランダムに作る問題には「すべての変数の合計はある数以下」という制約を一本追加しています。

# %%
def solve_linear_system(M, rhs):
    """ガウスの消去法で n×n の連立方程式を解く。解が一つに決まらなければ None を返す。"""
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
    """すべての頂点を列挙し、目的関数の最大値を返す（実行可能領域は有界と仮定する）。"""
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
    A.append([1] * n)                         # 実行可能領域を必ず有界にする
    b.append(rng.randint(1, 12))
    return (c, A, b)


print("ベーカリー、総当たりの答え：", brute_force_lp([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]))
check(simplex_value, random_cases(make_bounded_lp, brute_force_lp), name="simplex（総当たりと答え合わせ）")

# %% [markdown]
# ## 5. 双対価格：最適解の「証明書」
#
# シンプレックス法が止まったとき、z 行の**スラック変数**の下にある数が、各制約の「双対価格」yᵢ です。
# 双対価格には、きれいな性質が三つあります（サイトの記事の「双対」の節に、もっとゆっくりした説明があります）。
#
# - どの yᵢ も ≥ 0。
# - 各変数 j について：A[0][j]·y₀ + A[1][j]·y₁ + … ≥ cⱼ（この価格で xⱼ 一単位ぶんの資源を「買い取る」金額は、xⱼ で稼げる金額より安くならない）。
# - b₀y₀ + b₁y₁ + … は最適値にちょうど等しい。
#
# 最初の二つの性質から、**どんな**実行可能な x でも、目的関数の値は b·y を超えません。三つ目の性質は、この上界にちょうど届いていることを示しています。
# ですから y は「x はもう最適解だ」という証明書になります。ほかの人はあなたのプログラムを信じる必要はなく、何回か掛け算と足し算をするだけで確かめられます。
#
# `dual_prices(c, A, b)` を書いてください。シンプレックス表を作り、あなたの `solve_tableau` で解いてから、z 行のスラック変数の下にある m 個の数を読み出します。

# %%
def dual_prices(c, A, b):
    """各制約の双対価格（Fraction のリスト）を返す。この線形計画問題には最適解があると仮定する。"""
    ### BEGIN SOLUTION
    n, m = len(c), len(A)
    T, basis = make_tableau(c, A, b)
    T, basis = solve_tableau(T, basis)
    return [T[m][n + i] for i in range(m)]    # z 行のスラック変数の下にある数
    ### END SOLUTION

# %%
def certificate_ok(c, A, b):
    """双対価格が正しい証明書になっているかを確かめる。"""
    y = dual_prices(c, A, b)
    if len(y) != len(A) or any(v < 0 for v in y):
        return "y の長さが違うか、負の価格があります"
    for j in range(len(c)):
        if sum(Fraction(A[i][j]) * y[i] for i in range(len(A))) < c[j]:
            return f"変数 {j} の資源の価値が c[{j}] より安くなっています"
    return sum(Fraction(bi) * yi for bi, yi in zip(b, y)) == brute_force_lp(c, A, b)


check(dual_prices, [
    (([2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]), [Fraction(3, 2), 0, Fraction(1, 2)]),
    (([5, 4, 6], [[3, 1, 3], [0, 1, 1], [0, 2, 0]], [18, 8, 9]), [Fraction(5, 3), 1, Fraction(2, 3)]),
])
check(certificate_ok, random_cases(make_bounded_lp, lambda c, A, b: True), name="dual_prices（証明書の確認）")

# %% [markdown]
# 「上界」を別の角度から見てみます。ベーカリーでは、負でない価格 y が二つの「買い取れる」条件を満たしてさえいれば、b·y は利益の上界になります。
# 下ではいくつかの価格を試しています。最後の一組がシンプレックス法の出した双対価格で、上界をちょうど 21 まで下げています。このセルは、あなたの書いたコードを使いません。

# %%
c, A, b = [2, 3], [[1, 1], [2, 1], [1, 3]], [8, 14, 18]
for y in ([3, 0, 0], [0, 3, 0], [1, 0, 1], [Fraction(3, 2), 0, Fraction(1, 2)]):
    ok = all(sum(A[i][j] * y[i] for i in range(3)) >= c[j] for j in range(2))
    bound = sum(b[i] * y[i] for i in range(3))
    shown = ", ".join(str(v) for v in y)
    print(f"y = ({shown})：{'上界として使えます' if ok else '条件を満たしません'}、利益は必ず ≤ {bound}")

# %% [markdown]
# ## 6. チャレンジ：最短経路を線形計画問題として書く
#
# LeetCode [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/) のタイプの問題です。
# 辺の長さが負でない有向グラフで、ノード k から信号を送ったとき、すべてのノードに信号が届くまでに最短で何時間かかるかを求めます。届かないノードがあれば −1 を返します。
# ふつうはダイクストラ法を使いますが、ここではまったく違う角度から考えてみましょう。**線形計画問題として書いて、あなたのシンプレックス法に解かせる**のです。
#
# 各ノード v に変数 d_v を一つ用意し（始点の d_k は 0 に固定）、u から v への長さ w の各辺について、制約 d_v − d_u ≤ w を書きます。
# この制約のもとで、すべての d_v の合計をできるだけ大きくします。ひもで結んだ網をぴんと張るのと同じで、どの d_v も本当の最短距離までしか引っぱれません。
#
# - 辺の長さは w ≥ 0 なので、「すべて 0」はすべての制約を満たします。これは、私たちのシンプレックス法が必要とする b ≥ 0 にちょうど合っています。
# - 信号が届かないノードがあると、その d_v はいくらでも大きくなれるので、`simplex` は `None` を返します。
# - 始点に向かう辺（v == k）と、自分から自分への辺の制約は必ず成り立つので、飛ばしてかまいません。
#
# `times` の各要素は `(u, v, w)` で、ノードの番号は 1 から n です。

# %%
def network_delay_lp(times, n, k):
    """線形計画法で、すべてのノードに信号が届く最短の時間を求める。届かないノードがあれば -1 を返す。"""
    ### BEGIN SOLUTION
    others = [v for v in range(1, n + 1) if v != k]
    if not others:
        return 0
    index = {v: j for j, v in enumerate(others)}   # 始点以外の各ノードに、変数を一つずつ対応させる
    A, b = [], []
    for u, v, w in times:
        if v == k or u == v:
            continue                    # この二種類の辺の制約は必ず成り立つので、書かなくてよい
        row = [0] * len(others)
        row[index[v]] += 1              # d_v − d_u ≤ w
        if u != k:
            row[index[u]] -= 1          # 始点の d_k = 0 なので、書き込まなくてよい
        A.append(row)
        b.append(w)
    result = simplex([1] * len(others), A, b)      # すべての d_v の合計を最大にする
    if result is None:
        return -1                       # 非有界：信号が届かないノードがある
    value, d = result
    return int(max(d))
    ### END SOLUTION

# %%
def delay_reference(times, n, k):
    """答え合わせ用：ベルマン-フォード法。すべての辺の緩和を n − 1 回繰り返す。"""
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
    (([(1, 2, 4), (1, 3, 1), (3, 2, 2)], 3, 1), 3),   # 回り道のほうが近い
    (([(1, 2, 5)], 2, 2), -1),                         # 2 から出発すると 1 に届かない
    (([], 1, 1), 0),                                   # 始点しかない
    (([(2, 1, 3), (1, 3, 0), (3, 4, 2), (2, 4, 9)], 4, 2), 5),
])
check(network_delay_lp, random_cases(make_network, delay_reference, count=150))

# %% [markdown]
# シンプレックス法で最短経路を解くのは、もちろんダイクストラ法よりずっと遅くなります。それでも、一見まったく関係のなさそうな問題の多くが同じ枠組みに収まることを、自分の目で確かめられます。
# それこそが線形計画法のいちばんの魅力です。
#
# ## 次に学ぶこと
#
# - LeetCode：[743. Network Delay Time の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py)（ダイクストラ法による標準的な解き方で、コメントは繁体字中国語です）
# - 次のノートブックは `ch30-fft.ipynb` です：高速フーリエ変換を使って、二つの多項式を O(n log n) の時間で掛け合わせます。
