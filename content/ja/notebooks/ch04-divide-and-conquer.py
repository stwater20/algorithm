# %% [markdown]
# # 分割統治法（Divide-and-Conquer）
#
# 対応する記事：[分割統治法](https://algorithm.sectools.tw/ja/basics/divide-and-conquer/)
#
# 1. 分割統治法が「最大部分配列」をどう探すかを見る
# 2. 分割統治版の `max_subarray_dc` を自分で書く
# 3. チャレンジ：1 回なめるだけの Kadane のアルゴリズム（LeetCode 53 のタイプ）
# 4. Strassen の行列積を自分で書き、本当に正しいかを数で確かめる
# 5. `master_case` を自分で書く：マスター定理の三つのケースを見分ける
# 6. 小さな実験：再帰木の各段の仕事量と、T(2n) / T(n) の比

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは動きを見てみよう
#
# 最大部分配列（maximum subarray）：正の数と負の数がまじった数の並びから、合計が最大になる「連続した区間」を見つける問題です。
#
# 分割統治法の考え方：配列を左右の半分に分けます。いちばんよい区間の位置は三通りしかありません。左半分にすっぽり入っているか、右半分にすっぽり入っているか、真ん中をまたいでいるかです。
# 左右の半分は再帰に任せます。真ん中をまたぐものは、真ん中から両側へ 1 回ずつなめれば見つかります。字下げが 1 段深くなるごとに、再帰が 1 段下に進んだことを表します。

# %%
def max_subarray_trace(a, lo=0, hi=None, depth=0):
    if hi is None:
        hi = len(a) - 1
    pad = "    " * depth
    if lo == hi:
        print(f"{pad}a[{lo}] = {a[lo]}：数が一つだけなので、答えは {a[lo]}")
        return a[lo]
    mid = (lo + hi) // 2
    print(f"{pad}a[{lo}..{hi}] = {a[lo:hi + 1]} を処理：位置 {mid} と {mid + 1} のあいだで分けます")
    left = max_subarray_trace(a, lo, mid, depth + 1)
    right = max_subarray_trace(a, mid + 1, hi, depth + 1)
    # 真ん中をまたぐ：mid から左へ、mid + 1 から右へ、それぞれ足していき最大値を覚える
    s, best_left = 0, float("-inf")
    for i in range(mid, lo - 1, -1):
        s += a[i]
        best_left = max(best_left, s)
    s, best_right = 0, float("-inf")
    for j in range(mid + 1, hi + 1):
        s += a[j]
        best_right = max(best_right, s)
    cross = best_left + best_right
    answer = max(left, right, cross)
    print(f"{pad}左半分 {left}、右半分 {right}、真ん中をまたぐ {cross} → この範囲の答えは {answer}")
    return answer


max_subarray_trace([2, -4, 3, -1, 2, -3, 4, -6])

# %% [markdown]
# ## 2. 分割統治版を自分で書く
#
# まず `max_crossing(a, lo, mid, hi)` を書きます。「`a[mid]` と `a[mid + 1]` を必ず両方含む」連続区間の、合計の最大値を返します。
# ヒント：左側は `mid` から `lo` に向かって足していき、途中でいちばん大きくなった値を覚えます。右側も `mid + 1` から `hi` に向かって同じようにします。二つの最大値を足したものが答えです。
#
# 次に `max_subarray_dc(a, lo, hi)` を書きます。数が一つだけならそれをそのまま返し、そうでなければ半分に分けて再帰し、三つの候補のうち最大のものを返します。
# この問題では「最大の合計」だけを返せばよく、位置は返さなくてかまいません。

# %% site
def max_crossing(a, lo, mid, hi):
    """a[lo..hi] の中で、a[mid] と a[mid + 1] を必ず両方含む連続区間の、合計の最大値を返します。"""
    ### BEGIN SOLUTION
    total, best_left = 0, float("-inf")
    for i in range(mid, lo - 1, -1):      # 真ん中から左へ
        total += a[i]
        best_left = max(best_left, total)
    total, best_right = 0, float("-inf")
    for j in range(mid + 1, hi + 1):      # 真ん中から右へ
        total += a[j]
        best_right = max(best_right, total)
    return best_left + best_right
    ### END SOLUTION


def max_subarray_dc(a, lo=0, hi=None):
    """a[lo..hi] の「連続していて空でない」部分配列の、合計の最大値を返します。分割統治法で O(n log n)。"""
    if hi is None:
        hi = len(a) - 1
    ### BEGIN SOLUTION
    if lo == hi:                          # 数が一つだけ
        return a[lo]
    mid = (lo + hi) // 2
    return max(max_subarray_dc(a, lo, mid),        # 左半分にすっぽり入る
               max_subarray_dc(a, mid + 1, hi),    # 右半分にすっぽり入る
               max_crossing(a, lo, mid, hi))       # 真ん中をまたぐ
    ### END SOLUTION

# %%
def brute_max_subarray(a):
    """いちばん素直な方法：すべての区間を足してみる。"""
    return max(sum(a[i:j + 1]) for i in range(len(a)) for j in range(i, len(a)))


check(max_crossing, [
    (([2, -4, 3, -1, 2, -3, 4, -6], 0, 3, 7), 5),
    (([1, 2], 0, 0, 1), 3),
    (([-5, -1], 0, 0, 1), -6),
    (([4, -10, 1, 1, -10, 4], 0, 2, 5), 2),
])
check(max_subarray_dc, [
    (([5],), 5),
    (([-3, -1, -2],), -1),
    (([2, -4, 3, -1, 2, -3, 4, -6],), 5),
    (([1, 2, 3],), 6),
    (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6),
])
check(max_subarray_dc, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 30))],), brute_max_subarray))

# %% [markdown]
# ## 3. チャレンジ：Kadane、1 回なめるだけ
#
# 分割統治法はわかりやすいのですが、最大部分配列にはもっと速い O(n) の方法があります。左から右へ 1 回進みながら、二つの数を覚えておきます。
#
# - `cur`：「必ずいまのマスで終わる」区間の合計の最大値。新しい数 `x` を見たら、選択肢は二つだけです。前の区間につなげる（`cur + x`）か、`x` から新しく始める（`x`）か。大きいほうを選びます。
# - `best`：途中で見た `cur` の最大値。
#
# これはまさに LeetCode [53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) のタイプの問題です。

# %%
def kadane(a):
    """a（少なくとも一つの数を含む）の最大部分配列の合計を返します。1 回なめるだけで O(n)。"""
    ### BEGIN SOLUTION
    cur = best = a[0]
    for x in a[1:]:
        cur = max(x, cur + x)     # つなげるか、新しく始めるか
        best = max(best, cur)
    return best
    ### END SOLUTION

# %%
check(kadane, [(([5],), 5), (([-3, -1, -2],), -1), (([2, -4, 3, -1, 2, -3, 4, -6],), 5), (([0, 0, 0],), 0), (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6)])
check(kadane, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 30))],), brute_max_subarray))

# %% [markdown]
# 速さくらべ：総当たりは O(n²)（ここでは途中の和を使って O(n³) にならないようにしています）、分割統治法は O(n log n)、Kadane は O(n) です。

# %%
import time


def brute_prefix(a):
    best = a[0]
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            best = max(best, s)
    return best


def timed(func, data):
    start = time.perf_counter()
    try:
        func(data)
    except NotImplementedError:
        return None
    return (time.perf_counter() - start) * 1000


for n in [500, 1000, 2000]:
    data = [random.randint(-100, 100) for _ in range(n)]
    row = [f"n = {n:>4}"]
    for label, func in [("総当たり O(n²)", brute_prefix), ("分割統治 O(n log n)", max_subarray_dc), ("Kadane O(n)", kadane)]:
        ms = timed(func, data)
        row.append(f"{label} {'（未実装）' if ms is None else f'{ms:8.2f} ミリ秒'}")
    print("　".join(row))

# %% [markdown]
# ## 4. Strassen の行列積
#
# n × n の行列二つを、それぞれ n/2 × n/2 の小さな行列 4 つに分けます。
#
# ```
# A = | A11 A12 |      B = | B11 B12 |
#     | A21 A22 |          | B21 B22 |
# ```
#
# 定義どおりに計算すると、小さな行列の積が 8 回必要です（たとえば C11 = A11·B11 + A12·B21）。T(n) = 8T(n/2) + Θ(n²) = Θ(n³) で、速くはなりません。
# Strassen のひらめきは、まず 7 つの「組み合わせた積」を計算し、足し算・引き算で答えを組み立て直すことです。すると T(n) = 7T(n/2) + Θ(n²) = Θ(n^log₂7) ≈ Θ(n^2.81) になります。
#
# ```
# M1 = (A11 + A22)(B11 + B22)      C11 = M1 + M4 − M5 + M7
# M2 = (A21 + A22) B11             C12 = M3 + M5
# M3 = A11 (B12 − B22)             C21 = M2 + M4
# M4 = A22 (B21 − B11)             C22 = M1 − M2 + M3 + M6
# M5 = (A11 + A12) B22
# M6 = (A21 − A11)(B11 + B12)
# M7 = (A12 − A22)(B21 + B22)
# ```
#
# 覚えなくて大丈夫です！大事なのは「7 回でできる」ということで、このあと本当に正しいかを数で確かめます。
# まずは、足し算、引き算、ブロックへの分割、組み立て直しのための小さな道具を用意しておきます。

# %%
def mat_add(A, B):
    return [[x + y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_sub(A, B):
    return [[x - y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def naive_multiply(A, B):
    """定義どおりの行列の積、Θ(n³)。"""
    n, m, p = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def split(M):
    """n × n の行列を 4 つのブロックに分けます。"""
    h = len(M) // 2
    return ([row[:h] for row in M[:h]], [row[h:] for row in M[:h]],
            [row[:h] for row in M[h:]], [row[h:] for row in M[h:]])


def join(C11, C12, C21, C22):
    """4 つのブロックを一つの行列に組み立て直します。"""
    top = [r1 + r2 for r1, r2 in zip(C11, C12)]
    bottom = [r1 + r2 for r1, r2 in zip(C21, C22)]
    return top + bottom


# まず 2 × 2 の例で、7 つの積から正しい答えが組み立てられることを手で確かめます
A = [[1, 3], [7, 5]]
B = [[6, 8], [4, 2]]
a11, a12, a21, a22 = 1, 3, 7, 5
b11, b12, b21, b22 = 6, 8, 4, 2
m = [(a11 + a22) * (b11 + b22), (a21 + a22) * b11, a11 * (b12 - b22), a22 * (b21 - b11),
     (a11 + a12) * b22, (a21 - a11) * (b11 + b12), (a12 - a22) * (b21 + b22)]
print("M1〜M7 =", m)
print("組み立て直した結果：", [[m[0] + m[3] - m[4] + m[6], m[2] + m[4]], [m[1] + m[3], m[0] - m[1] + m[2] + m[5]]])
print("定義どおりの結果：  ", naive_multiply(A, B))

# %% [markdown]
# では、これを再帰で書いてみましょう。行列が 1 × 1 ならそのままかけます。そうでなければ 4 つのブロックに分け、M1〜M7 を計算し（どれも `strassen` を再帰呼び出しします）、C に組み立て直します。

# %% site
def strassen(A, B):
    """A、B は n × n の正方行列（n は 2 のべき乗）。A × B を返します。各段で再帰的な積は 7 回だけです。"""
    n = len(A)
    if n == 1:
        return [[A[0][0] * B[0][0]]]
    A11, A12, A21, A22 = split(A)
    B11, B12, B21, B22 = split(B)
    ### BEGIN SOLUTION
    M1 = strassen(mat_add(A11, A22), mat_add(B11, B22))
    M2 = strassen(mat_add(A21, A22), B11)
    M3 = strassen(A11, mat_sub(B12, B22))
    M4 = strassen(A22, mat_sub(B21, B11))
    M5 = strassen(mat_add(A11, A12), B22)
    M6 = strassen(mat_sub(A21, A11), mat_add(B11, B12))
    M7 = strassen(mat_sub(A12, A22), mat_add(B21, B22))
    C11 = mat_add(mat_sub(mat_add(M1, M4), M5), M7)
    C12 = mat_add(M3, M5)
    C21 = mat_add(M2, M4)
    C22 = mat_add(mat_add(mat_sub(M1, M2), M3), M6)
    ### END SOLUTION
    return join(C11, C12, C21, C22)

# %%
def make_square_pair(rng):
    n = 2 ** rng.randint(0, 3)          # 1、2、4、8
    rand_matrix = lambda: [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
    return (rand_matrix(), rand_matrix())


check(strassen, [
    (([[3]], [[-4]]), [[-12]]),
    (([[1, 3], [7, 5]], [[6, 8], [4, 2]]), [[18, 14], [62, 66]]),
    (([[1, 0], [0, 1]], [[9, 8], [7, 6]]), [[9, 8], [7, 6]]),
])
check(strassen, random_cases(make_square_pair, naive_multiply, count=60))

# %% [markdown]
# 「スカラーのかけ算」の回数を数えてみましょう。定義どおりなら n³ 回、Strassen なら 7 の log₂ n 乗回です。n が大きいほど差ははっきりします。
# ただ、Python では Strassen で増える足し算・引き算やブロック分けにかなり時間がかかるので、本当に速くなるのは n がとても大きくなってからです。これが「漸近的に速い」と「実際に速い」のちがいです。

# %%
for k in range(1, 8):
    n = 2 ** k
    print(f"n = {n:>3}：定義どおり {n ** 3:>9,} 回、Strassen {7 ** k:>9,} 回、比 {7 ** k / n ** 3:.2f}")

big_a = [[random.randint(-9, 9) for _ in range(64)] for _ in range(64)]
big_b = [[random.randint(-9, 9) for _ in range(64)] for _ in range(64)]
for label, func in [("定義どおり", naive_multiply), ("Strassen", strassen)]:
    ms = timed(lambda d: func(*d), (big_a, big_b))
    print(f"64 × 64、{label}：{'（未実装）' if ms is None else f'{ms:.0f} ミリ秒'}")

# %% [markdown]
# ## 5. マスター定理の三つのケース
#
# 漸化式 T(n) = a·T(n/b) + Θ(n^d)（a ≥ 1、b > 1、d ≥ 0）を考えます。再帰木を 1 段下がるごとに、その段の仕事量の合計は上の段の a / b^d 倍になります。
#
# - a / b^d > 1：下へ行くほど重くなり、**葉が支配**します。ケース 1、T(n) = Θ(n^(log_b a))。
# - a / b^d = 1：どの段も同じ重さです。ケース 2、T(n) = Θ(n^d log n)。
# - a / b^d < 1：下へ行くほど軽くなり、**根が支配**します。ケース 3、T(n) = Θ(n^d)。
#
# 1、2、3 のどれかを返す `master_case(a, b, d)` を書いてください。ヒント：`a` と `b ** d` を比べるだけで十分で、log を計算する必要はありません。

# %%
def master_case(a, b, d):
    """T(n) = a T(n/b) + Θ(n^d)。マスター定理のケース番号 1、2、3 を返します。"""
    ### BEGIN SOLUTION
    leaves_vs_root = b ** d
    if a > leaves_vs_root:
        return 1
    if a == leaves_vs_root:
        return 2
    return 3
    ### END SOLUTION

# %%
import math


def master_case_by_log(a, b, d):
    """別の書き方：log_b a と d を直接比べる（答え合わせ用）。"""
    c = math.log(a) / math.log(b)
    if abs(c - d) < 1e-9:
        return 2
    return 1 if c > d else 3


check(master_case, [
    ((2, 2, 1), 2),   # マージソート
    ((1, 2, 0), 2),   # 二分探索
    ((8, 2, 2), 1),   # 素朴な分割統治による行列の積
    ((7, 2, 2), 1),   # Strassen
    ((2, 2, 2), 3),
    ((3, 4, 1), 3),
    ((4, 2, 2), 2),
    ((2, 4, 0.5), 2),
])
check(master_case, random_cases(lambda rng: (rng.randint(1, 16), rng.randint(2, 5), rng.randint(0, 3)), master_case_by_log))

# %%
def power(e):
    """n^e を読みやすく書きます。"""
    if e == 0:
        return "1"
    if e == 1:
        return "n"
    return f"n^{e:g}"


def theta_text(a, b, d):
    """マスター定理の結論を文字で書きます。"""
    try:
        case = master_case(a, b, d)
    except NotImplementedError:
        return "（先に master_case を書いてください）"
    if case == 1:
        c = math.log(a) / math.log(b)
        return f"Θ({power(round(c)) if abs(c - round(c)) < 1e-9 else f'n^{c:.3f}'})"
    if case == 2:
        return "Θ(log n)" if d == 0 else f"Θ({power(d)} log n)"
    return f"Θ({power(d)})"


for a, b, d, name in [(2, 2, 1, "マージソート"), (1, 2, 0, "二分探索"), (8, 2, 2, "素朴な分割統治による行列の積"), (7, 2, 2, "Strassen"), (3, 2, 1, "Karatsuba の巨大整数のかけ算"), (2, 2, 2, "根が支配する例")]:
    recurrence = f"T(n) = {'' if a == 1 else a}T(n/{b}) + {power(d)}"
    print(f"{recurrence:<20} →  {theta_text(a, b, d):<14}（{name}）")

# %% [markdown]
# ## 6. 小さな実験：再帰木の各段と T(2n) / T(n)
#
# T(n) を再帰でそのまま計算し（T(1) = 1）、各段の仕事量を並べてみます。さらに、n を 2 倍にしたとき T(n) が何倍になるかを見ます。
# Θ(n) なら 2 倍に近づき、Θ(n log n) は 2 倍より少し多く、Θ(n²) は 4 倍に、Θ(n^log₂7) は 7 倍に近づきます。

# %%
def levels(a, b, d, n):
    """再帰木の各段の仕事量の合計を返します（最後の段は葉で、葉 1 枚を 1 と数えます）。"""
    out, count, size = [], 1, n
    while size > 1:
        out.append(count * size ** d)
        count, size = count * a, size // b
    out.append(count)
    return out


def T(a, b, d, n):
    return 1 if n <= 1 else a * T(a, b, d, n // b) + n ** d


for a, b, d in [(2, 2, 1), (8, 2, 2), (2, 2, 2)]:
    lv = levels(a, b, d, 64)
    heavy = "どの段も同じ重さ" if max(lv) == min(lv) else f"いちばん重いのは第 {lv.index(max(lv))} 段"
    print(f"T(n) = {a}T(n/{b}) + {power(d)}、n = 64：各段 {lv}、{heavy}、合計 {sum(lv):,}")

print()
for a, b, d in [(2, 2, 1), (7, 2, 2), (2, 2, 2)]:
    ratios = [T(a, b, d, 2 * n) / T(a, b, d, n) for n in (2 ** 8, 2 ** 10, 2 ** 12)]
    print(f"T(n) = {a}T(n/{b}) + {power(d)}：T(2n)/T(n) = " + "、".join(f"{r:.3f}" for r in ratios))

# %% [markdown]
# 一つ目（マージソート）はどの段も 64 で、同じ重さです。二つ目は下へ行くほど重く、いちばん重いのは葉です。三つ目はいちばん重いのが根です。
# 比もマスター定理を裏づけています。一つ目は 2 倍より少しだけ多く（増えた分は log n の寄与で、だんだん小さくなります）、二つ目は 7 倍に、三つ目は 4 倍に近づいています。
#
# ## 次に学ぶこと
#
# - LeetCode：[53. Maximum Subarray](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0053_maximum_subarray.py)、[50. Pow(x, n)](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0050_powx_n.py)（高速べき乗も分割統治法の一種です：T(n) = T(n/2) + O(1)）。解答のコメントは繁体字中国語です。
# - 次のノートブックは `ch05-probabilistic-analysis.ipynb` です。確率を使ってアルゴリズムを解析し、アルゴリズム自身にサイコロを振らせます。
