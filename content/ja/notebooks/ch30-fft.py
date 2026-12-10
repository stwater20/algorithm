# %% [markdown]
# # 多項式と高速フーリエ変換（FFT）
#
# サイトの解説記事：[多項式と高速フーリエ変換](https://algorithm.sectools.tw/ja/topics/fft/)
#
# 1. まず O(n²) の「模範解答」を書く：そのまま展開する掛け算と、定義どおりの DFT
# 2. 再帰版の `fft` を自分で書く（逆変換もいっしょに手に入ります）
# 3. `poly_multiply` を自分で書く：係数 → 点の値 → 掛け算 → 係数
# 4. 反復版の `fft_iterative` を自分で書く：ビット反転置換とバタフライ演算
# 5. チャレンジ：FFT でとても長い整数の文字列どうしを掛ける（LeetCode 43 のタイプ）
# 6. 小さな実験：実際どれくらい速いのか？浮動小数点の誤差はどれくらいか？

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは O(n²) の模範解答から
#
# このノートブックでは、多項式をいつも「係数のリスト」で表します。`a[j]` は x の j 乗の係数で、たとえば `[2, 1]` は 2 + x を表します。
#
# 速いアルゴリズムを書く前に、遅いけれど正しさがひと目でわかる道具をいくつか用意して、あとであなたの FFT の答え合わせに使います。
#
# - `poly_mul_naive(a, b)`：すべての項を掛けてから足し合わせます。O(n²) です。
# - `dft_naive(a)`：定義どおりに y_k = a_0 + a_1·ωᵏ + a_2·ω²ᵏ + … を計算します。ω = e^(2πi/n) で、これも O(n²) です。
# - `same_complex(got, expected)`：浮動小数点数にはわずかな誤差があるので `==` では比べられません。そこで「差が 1e-6 未満なら同じ」とみなします。
#   同じなら `True` を、違えば説明の文章を返すので、`check()` がどの位置でずれたかを教えてくれます。
#
# ひとこと：Python の `2j` は「虚数 2i」、`1j` は i のことです。見まちがえないように、ループ変数には `j` という名前を使わないようにしています。

# %%
import cmath
import math
import time


def poly_mul_naive(a, b):
    """そのまま展開する：a の各項に b の各項を掛ける。O(len(a) · len(b))。"""
    result = [0] * (len(a) + len(b) - 1)
    for s, x in enumerate(a):
        for t, y in enumerate(b):
            result[s + t] += x * y
    return result


def dft_naive(a, invert=False):
    """定義どおりの DFT、O(n²)。invert=True のときは ω の逆数 e^(−2πi/n) を使い、n ではまだ割らない。"""
    n = len(a)
    sign = -1 if invert else 1
    return [sum(a[t] * cmath.exp(sign * 2j * cmath.pi * t * k / n) for t in range(n)) for k in range(n)]


def same_complex(got, expected, eps=1e-6):
    """二つの複素数の列が誤差 eps 以内で等しいか。等しければ True、違えば説明の文章を返す。"""
    got, expected = list(got), list(expected)
    if len(got) != len(expected):
        return f"長さが違います：{len(got)} 個の値が得られましたが、{len(expected)} 個のはずです"
    for k, (g, e) in enumerate(zip(got, expected)):
        if abs(complex(g) - complex(e)) > eps:
            return f"位置 {k} が {fmt(complex(g))} になっていますが、{fmt(complex(e))} のはずです"
    return True


def fmt(z, digits=3):
    """複素数を読みやすく表示する：ごく小さな誤差と −0 を取り除く。"""
    re = round(z.real, digits) + 0.0
    im = round(z.imag, digits) + 0.0
    if im == 0:
        return f"{re:g}"
    imag = "i" if abs(im) == 1 else f"{abs(im):g}i"
    if re == 0:
        return ("-" if im < 0 else "") + imag
    return f"{re:g}{'-' if im < 0 else '+'}{imag}"


print("(2 + x)(1 + 3x) の係数：", poly_mul_naive([2, 1], [1, 3]))
print("2 + x の 1、i、−1、−i での値：", [fmt(z) for z in dft_naive([2, 1, 0, 0])])
print("1 + 3x の 1、i、−1、−i での値：", [fmt(z) for z in dft_naive([1, 3, 0, 0])])
print("二つの値の列を掛けたもの：", [fmt(p * q) for p, q in zip(dft_naive([2, 1, 0, 0]), dft_naive([1, 3, 0, 0]))])

# %% [markdown]
# 最後の行は、積 2 + 7x + 3x² の同じ四つの点での値です。二つの値の列を「一組ずつ掛ける」だけで得られ、展開する必要はまったくありません。
# ここからの課題は、「係数 → 点の値」と「点の値 → 係数」の二つの道のりを速くすることです。
#
# ## 2. 再帰版の FFT
#
# 係数を偶数番目と奇数番目に分けます：A(x) = A_even(x²) + x · A_odd(x²)。
# n 個の 1 の n 乗根を 2 乗すると、ちょうど n/2 個の 1 の (n/2) 乗根になる（折半補題）ので、次のようにできます。
#
# 1. `even = fft(a[0::2])`、`odd = fft(a[1::2])` を再帰で求めます。どちらも n/2 個の点だけです。
# 2. k = 0, 1, …, n/2 − 1 について t = ωᵏ · odd[k] とおくと、y[k] = even[k] + t、y[k + n/2] = even[k] − t です。
#
# `invert=True` のときは ω をその逆数 e^(−2πi/n) に替えるだけで、ほかはまったく同じです。これが逆変換に必要なものです（あとで n で割ります）。
# 再帰の底は n = 1 です。定数項だけの多項式は、どこで評価してもその定数になります。

# %% site
def fft(a, invert=False):
    """再帰版の FFT。len(a) は 2 のべき乗でなければならない。
    invert=False：a の ω⁰, ω¹, …, ωⁿ⁻¹ での値を返す。ω = e^(2πi/n)。
    invert=True ：ω の代わりに e^(−2πi/n) を使う（逆変換用。n ではまだ割らない）。"""
    n = len(a)
    ### BEGIN SOLUTION
    if n == 1:
        return [complex(a[0])]                  # 定数項だけ：どこでも値はそれ自身
    even = fft(a[0::2], invert)                 # 偶数番目の係数でできた多項式の、n/2 個の点での値
    odd = fft(a[1::2], invert)                  # 奇数番目の係数でできた多項式の、n/2 個の点での値
    sign = -1 if invert else 1
    y = [0j] * n
    for k in range(n // 2):
        w = cmath.exp(sign * 2j * cmath.pi * k / n)   # 回転因子 ωᵏ
        t = w * odd[k]
        y[k] = even[k] + t                      # A(ωᵏ)
        y[k + n // 2] = even[k] - t             # A(ωᵏ⁺ⁿᐟ²) = A(−ωᵏ)
    return y
    ### END SOLUTION

# %%
def inverse_fft(y):
    """逆変換：ω の逆数でもう一度 FFT を行い、最後に各値を n で割る。"""
    n = len(y)
    return [v / n for v in fft(y, invert=True)]


def fft_matches_definition(a):
    return same_complex(fft(a), dft_naive(a))


def inverse_brings_back(a):
    return same_complex(inverse_fft(fft(a)), a)


power_of_two_list = lambda rng: ([rng.randint(-9, 9) for _ in range(2 ** rng.randint(0, 6))],)

check(lambda a, want: same_complex(fft(a), want), [
    (([5], [5]), True),                                   # n = 1：定数の多項式
    (([2, 1], [3, 1]), True),                             # 2 + x の 1 と −1 での値
    (([2, 1, 0, 0], [3, 2 + 1j, 1, 2 - 1j]), True),        # サイトの例
    (([1, 1, 1, 1], [4, 0, 0, 0]), True),                 # 総和補題：ほかの位置は打ち消し合って 0
    (([1, 0, 0, 0, 0, 0, 0, 0], [1] * 8), True),          # 定数 1 だけ：どの点でも値は 1
], name="fft")
check(fft_matches_definition, random_cases(power_of_two_list, lambda a: True), name="fft")
check(lambda y: same_complex(fft(y, invert=True), dft_naive(y, invert=True)),
      random_cases(power_of_two_list, lambda y: True, seed=30), name="fft(invert=True)")
check(inverse_brings_back, random_cases(power_of_two_list, lambda a: True, seed=31), name="inverse_fft(fft(a))")

# %% [markdown]
# ## 3. FFT で多項式を掛ける
#
# 三つのステップです。
#
# 1. 積の係数は `len(a) + len(b) − 1` 個あるので、少なくともその個数の点が必要です。さらに 2 のべき乗まで切り上げて、それを n とします。二つのリストの末尾に 0 を足して、長さを n にそろえます。
# 2. それぞれに `fft` をかけ、二つの値の列を一組ずつ掛けます。
# 3. `inverse_fft` で係数に戻します。入力が整数なら答えも必ず整数なので、最後に `round` で浮動小数点の誤差を取り除き、先頭の `len(a) + len(b) − 1` 個だけを残します。

# %% site
def poly_multiply(a, b):
    """FFT で整数係数の多項式二つの積を求め、長さ len(a) + len(b) − 1 の整数リストを返す。"""
    ### BEGIN SOLUTION
    need = len(a) + len(b) - 1                  # 積の係数の個数
    n = 1
    while n < need:                             # 2 のべき乗まで切り上げ、点の数を十分にする
        n *= 2
    fa = fft(a + [0] * (n - len(a)))            # 係数 → 点の値
    fb = fft(b + [0] * (n - len(b)))
    fc = [x * y for x, y in zip(fa, fb)]        # 点の値を一組ずつ掛ける。O(n) で済む
    c = inverse_fft(fc)                         # 点の値 → 係数
    return [round(v.real) for v in c[:need]]    # 四捨五入して浮動小数点の誤差を取り除く
    ### END SOLUTION

# %%
check(poly_multiply, [
    (([2, 1], [1, 3]), [2, 7, 3]),                        # サイトの例
    (([5], [7]), [35]),                                   # 定数どうし
    (([1, 1], [1, 1]), [1, 2, 1]),                        # (1 + x)²
    (([1, 2, 3], [0, 0, 1]), [0, 0, 1, 2, 3]),            # x² を掛ける：係数がまるごと右へ 2 つずれる
    (([3, -1, 0, 2], [-2, 4]), [-6, 14, -4, -4, 8]),       # 負の数も 0 もある
    (([1, 0, 0, 0, 0], [0]), [0, 0, 0, 0, 0]),            # 0 を掛ける
])
check(poly_multiply, random_cases(
    lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 40))],
                 [rng.randint(-20, 20) for _ in range(rng.randint(1, 40))]),
    poly_mul_naive,
))

# %% [markdown]
# ## 4. 反復版の FFT：ビット反転とバタフライ
#
# 再帰版は、段ごとに新しいリストを切り出さなければなりません。再帰木の葉を観察すると、係数の最終的な並びは「添字を 2 進数で書いて、逆から読んだ順」になっています。
# n = 8 なら a₀, a₄, a₂, a₆, a₁, a₅, a₃, a₇ です。そこで、次のようにできます。
#
# 1. `bit_reverse_permutation(a)`：まず係数をこの順に並べます（位置 i に a[rev(i)] を置きます）。
# 2. 下から上へ、長さ m = 2, 4, 8, …, n の順に、一段ずつバタフライ演算を行います。長さ m の各ブロックの先頭 k と、各 j < m/2 について、
#    t = ω_mʲ · A[k + j + m/2]、u = A[k + j] とおき、二つの位置を u + t と u − t に書きかえます。
#
# サイトの「バタフライ回路」の図解は、このコードの n = 8 のときの様子そのものです。

# %% site
def bit_reverse_permutation(a):
    """位置 i に a[rev(i)] を置いた新しいリストを返す。rev(i) は i の 2 進数を逆から読んだもの。len(a) は 2 のべき乗。"""
    n = len(a)
    bits = n.bit_length() - 1                   # n = 2^bits
    ### BEGIN SOLUTION
    result = [None] * n
    for i in range(n):
        rev = 0
        for b in range(bits):
            if (i >> b) & 1:                    # i の第 b ビットが 1 なら
                rev |= 1 << (bits - 1 - b)      # 逆側の位置に置く
        result[i] = a[rev]
    return result
    ### END SOLUTION


def fft_iterative(a, invert=False):
    """反復版の FFT：まずビット反転置換をして、下から上へ一段ずつバタフライ演算を行う。結果は fft(a, invert) と同じ。"""
    n = len(a)
    ### BEGIN SOLUTION
    A = [complex(v) for v in bit_reverse_permutation(a)]
    sign = -1 if invert else 1
    m = 2
    while m <= n:                               # この段で長さ m の DFT を組み立てる
        half = m // 2
        for k in range(0, n, m):                # 各ブロックの先頭
            for j in range(half):
                w = cmath.exp(sign * 2j * cmath.pi * j / m)
                t = w * A[k + j + half]         # 回転因子 × 下側の値
                u = A[k + j]
                A[k + j], A[k + j + half] = u + t, u - t   # バタフライ演算 1 回
        m *= 2
    return A
    ### END SOLUTION

# %%
def reverse_by_string(a):
    """比較用の力まかせな方法：添字を 2 進数の文字列にして逆順にし、数に戻す。"""
    n = len(a)
    bits = n.bit_length() - 1
    if bits == 0:
        return list(a)
    return [a[int(format(i, f"0{bits}b")[::-1], 2)] for i in range(n)]


check(bit_reverse_permutation, [
    (([7],), [7]),
    ((["a", "b"],), ["a", "b"]),
    (([0, 1, 2, 3],), [0, 2, 1, 3]),
    (([0, 1, 2, 3, 4, 5, 6, 7],), [0, 4, 2, 6, 1, 5, 3, 7]),
])
check(bit_reverse_permutation, random_cases(lambda rng: (list(range(2 ** rng.randint(0, 7))),), reverse_by_string))
check(lambda a: same_complex(fft_iterative(a), dft_naive(a)),
      [(([2, 1, 0, 0],), True), (([1, 2, 3, 4, 0, 0, 0, 0],), True)] + random_cases(power_of_two_list, lambda a: True, seed=32),
      name="fft_iterative")
check(lambda a: same_complex(fft_iterative(a, invert=True), dft_naive(a, invert=True)),
      random_cases(power_of_two_list, lambda a: True, seed=33), name="fft_iterative(invert=True)")

# %% [markdown]
# ## 5. チャレンジ：とても長い整数の文字列どうしを掛ける
#
# LeetCode [43. Multiply Strings](https://leetcode.com/problems/multiply-strings/) のタイプです。文字列で表された二つの非負整数が与えられます。
# 直接整数に変換するのは禁止で、積を文字列で返します。
#
# 10 進数の整数は、実は多項式に x = 10 を代入したものです。4321 = 1 + 2·10 + 3·10² + 4·10³ です。
# ですから数を「逆向きに」係数に分け（一の位を先頭にします）、あなたの `poly_multiply` で掛けてから、下の位から上の位へ繰り上がりを処理すればよいのです。
#
# ヒント：
# - 掛けたあとは、各位が 9 よりずっと大きくなることがあります（たとえば 99 × 99 の係数は [81, 162, 81]）。必ず繰り上げてください。
# - 0 に何を掛けても `"0"` です。`"0000"` のような先頭の 0 を残さないようにしましょう。
# - 数がとても長い（たとえば数百万桁）と、浮動小数点の誤差で `round` がまちがえることがあります。実際には 3～4 桁ずつを一つの係数にまとめるか、数論変換（NTT）に切り替えます。ここで扱う長さなら、その心配はありません。

# %%
def multiply_strings(x, y):
    """x と y は数字だけの文字列（余分な先頭の 0 はない）。x × y を 10 進数の文字列で返す。"""
    ### BEGIN SOLUTION
    a = [int(ch) for ch in reversed(x)]         # 一の位を先頭に：a[j] は 10 の j 乗の係数
    b = [int(ch) for ch in reversed(y)]
    c = poly_multiply(a, b)                     # まだ繰り上げていないので、9 より大きい位があるかもしれない
    digits, carry = [], 0
    for v in c:
        carry += v
        digits.append(carry % 10)
        carry //= 10
    while carry:
        digits.append(carry % 10)
        carry //= 10
    while len(digits) > 1 and digits[-1] == 0:  # 先頭の 0 を取り除く（0 × 123 のときなど）
        digits.pop()
    return "".join(str(d) for d in reversed(digits))
    ### END SOLUTION

# %%
def random_number_string(rng):
    length = rng.randint(1, 120)
    if length == 1:
        return str(rng.randint(0, 9))
    return str(rng.randint(1, 9)) + "".join(str(rng.randint(0, 9)) for _ in range(length - 1))


check(multiply_strings, [
    (("0", "0"), "0"),
    (("0", "98765"), "0"),
    (("7", "8"), "56"),
    (("99", "99"), "9801"),
    (("123", "45"), "5535"),
    (("1000", "1000"), "1000000"),
    (("999999999", "999999999"), "999999998000000001"),
])
check(multiply_strings, random_cases(
    lambda rng: (random_number_string(rng), random_number_string(rng)),
    lambda x, y: str(int(x) * int(y)),
))

# %% [markdown]
# ## 6. 小さな実験：どれくらい速い？誤差はどれくらい？
#
# 一つ目の実験では、二種類の多項式の掛け算の時間を比べます。係数の個数が 2 倍になるたびに、O(n²) の時間はおよそ 4 倍になりますが、FFT は 2 倍より少し多いだけです。
# 小さいうちは、そのまま展開するほうがかえって速いこともあります（FFT は定数倍が大きいからです）。長くなるほど、FFT の強さがはっきりしてきます。

# %%
rng = random.Random(30)
try:
    for size in [64, 256, 1024, 4096]:
        a = [rng.randint(0, 9) for _ in range(size)]
        b = [rng.randint(0, 9) for _ in range(size)]
        start = time.perf_counter()
        slow = poly_mul_naive(a, b)
        t_slow = time.perf_counter() - start
        start = time.perf_counter()
        fast = poly_multiply(a, b)
        t_fast = time.perf_counter() - start
        print(f"係数 {size:>5} 個：そのまま展開 {t_slow:7.3f} 秒、FFT {t_fast:7.3f} 秒、答えは{'一致' if slow == fast else '不一致！'}")
except NotImplementedError:
    print("✏️ 先に上の fft と poly_multiply を完成させてから、このセルを実行してください。")

# %% [markdown]
# 二つ目の実験では、浮動小数点の誤差を見ます。長いランダムな整数を二つ係数に分け、FFT で掛けますが「まだ四捨五入はしません」。
# 計算された値が、いちばん近い整数からどれだけ離れているかを調べます。この距離が 0.5 未満である限り、`round` で正しい答えを取り戻せます。
# 長さとともにこの距離が少しずつ大きくなっていくのがわかるはずです。だからこそ、本当に巨大な整数を扱うときは、各係数の大きさを慎重に選ぶか、誤差の出ない数論変換に切り替えるのです。

# %%
def worst_rounding_gap(length, seed=7):
    """ランダムな length 桁の数を二つ FFT で掛け、「いちばん近い整数からの最大の距離」を返す。"""
    r = random.Random(seed)
    a = [r.randint(0, 9) for _ in range(length)]
    b = [r.randint(0, 9) for _ in range(length)]
    n = 1
    while n < 2 * length:
        n *= 2
    fa = fft_iterative(a + [0] * (n - length))
    fb = fft_iterative(b + [0] * (n - length))
    c = fft_iterative([p * q for p, q in zip(fa, fb)], invert=True)
    return max(abs(v.real / n - round(v.real / n)) for v in c)


try:
    for length in [10, 100, 1000, 5000]:
        print(f"{length:>5} 桁 × {length:>5} 桁：整数からのいちばん遠い距離はおよそ {worst_rounding_gap(length):.1e}")
except NotImplementedError:
    print("✏️ 先に上の fft_iterative を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 次に学ぶこと
#
# - LeetCode：[43. Multiply Strings の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0043_multiply_strings.py)（解答は筆算による方法で、コメントは繁体字中国語です。このノートブックの FFT 版は、数がとても長いときの速い道です）
# - 畳み込みの問題をもっと解いてみたいなら、「二つの集合から一つずつ数を選んで、合計が s になる選び方は何通りか」に挑戦してみてください。集合を多項式で表して掛けると、その係数が答えになります。
# - 次のノートブックは `ch31-number-theory.ipynb` です：合同算術、最大公約数、RSA を扱います。そこで出てくる合同算術は、「浮動小数点の誤差がない FFT」（数論変換）を支える道具でもあります。
