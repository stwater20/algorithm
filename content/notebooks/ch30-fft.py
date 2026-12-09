# %% [markdown]
# # 多項式與快速傅立葉轉換（FFT）
#
# 搭配網站文章：[多項式與快速傅立葉轉換](https://algorithm.sectools.tw/topics/fft/)
#
# 1. 先寫出 O(n²) 的「標準答案」：直接展開的乘法、照定義計算的 DFT
# 2. 自己寫遞迴版 `fft`（順便完成反向轉換）
# 3. 自己寫 `poly_multiply`：係數 → 點值 → 相乘 → 係數
# 4. 自己寫迭代版 `fft_iterative`：位元反轉排列與蝴蝶運算
# 5. 挑戰：用 FFT 乘兩個很長的整數字串（LeetCode 43 題型）
# 6. 小實驗：到底快了多少？浮點誤差有多大？

# %% [include] _check.py

# %% [markdown]
# ## 1. 先寫出 O(n²) 的標準答案
#
# 這本筆記本裡，多項式一律用「係數 list」表示：`a[j]` 是 x 的 j 次方的係數，例如 `[2, 1]` 代表 2 + x。
#
# 寫快的演算法之前，先準備幾個慢、但一眼就看得出對不對的工具，等一下拿來檢查你寫的 FFT：
#
# - `poly_mul_naive(a, b)`：把每一項乘開再加起來，O(n²)。
# - `dft_naive(a)`：照定義計算 y_k = a_0 + a_1·ωᵏ + a_2·ω²ᵏ + …，其中 ω = e^(2πi/n)，也是 O(n²)。
# - `same_complex(got, expected)`：浮點數會有一點點誤差，不能直接用 `==` 比較，所以改成「差距小於 1e-6 就算一樣」。
#   一樣的話回傳 `True`，不一樣的話回傳一段說明，讓 `check()` 告訴你是哪一個位置出了問題。
#
# 小提醒：Python 裡的 `2j` 是「虛數 2i」，`1j` 就是 i。迴圈變數我們會避開 `j` 這個名字，免得看混。

# %%
import cmath
import math
import time


def poly_mul_naive(a, b):
    """直接展開：a 的每一項乘上 b 的每一項，O(len(a) · len(b))。"""
    result = [0] * (len(a) + len(b) - 1)
    for s, x in enumerate(a):
        for t, y in enumerate(b):
            result[s + t] += x * y
    return result


def dft_naive(a, invert=False):
    """照定義計算 DFT，O(n²)。invert=True 時改用 ω 的倒數 e^(−2πi/n)，而且還沒有除以 n。"""
    n = len(a)
    sign = -1 if invert else 1
    return [sum(a[t] * cmath.exp(sign * 2j * cmath.pi * t * k / n) for t in range(n)) for k in range(n)]


def same_complex(got, expected, eps=1e-6):
    """兩串複數在誤差 eps 以內是否相同。相同回傳 True，不同就回傳一段說明文字。"""
    got, expected = list(got), list(expected)
    if len(got) != len(expected):
        return f"長度不對：得到 {len(got)} 個值，應該要有 {len(expected)} 個"
    for k, (g, e) in enumerate(zip(got, expected)):
        if abs(complex(g) - complex(e)) > eps:
            return f"位置 {k} 得到 {fmt(complex(g))}，應該是 {fmt(complex(e))}"
    return True


def fmt(z, digits=3):
    """把複數印得好讀一點：去掉很小的誤差和 −0。"""
    re = round(z.real, digits) + 0.0
    im = round(z.imag, digits) + 0.0
    if im == 0:
        return f"{re:g}"
    imag = "i" if abs(im) == 1 else f"{abs(im):g}i"
    if re == 0:
        return ("-" if im < 0 else "") + imag
    return f"{re:g}{'-' if im < 0 else '+'}{imag}"


print("(2 + x)(1 + 3x) 的係數：", poly_mul_naive([2, 1], [1, 3]))
print("2 + x 在 1、i、−1、−i 的值：", [fmt(z) for z in dft_naive([2, 1, 0, 0])])
print("1 + 3x 在 1、i、−1、−i 的值：", [fmt(z) for z in dft_naive([1, 3, 0, 0])])
print("兩串點值相乘：", [fmt(p * q) for p, q in zip(dft_naive([2, 1, 0, 0]), dft_naive([1, 3, 0, 0]))])

# %% [markdown]
# 最後一行就是乘積 2 + 7x + 3x² 在同樣四個點的值：只要把兩串點值「一對一對相乘」就得到了，完全不需要展開。
# 接下來的任務，就是讓「係數 → 點值」和「點值 → 係數」這兩趟路變快。
#
# ## 2. 遞迴版 FFT
#
# 把係數分成偶數項和奇數項：A(x) = A_even(x²) + x · A_odd(x²)。
# 因為 n 個 n 次單位根平方之後，剛好是 n/2 個 (n/2) 次單位根（折半引理），所以：
#
# 1. 遞迴算出 `even = fft(a[0::2])`、`odd = fft(a[1::2])`，各自只有 n/2 個點。
# 2. 對 k = 0, 1, …, n/2 − 1，令 t = ωᵏ · odd[k]，則 y[k] = even[k] + t、y[k + n/2] = even[k] − t。
#
# `invert=True` 時，把 ω 換成它的倒數 e^(−2πi/n)，其他完全一樣。這就是反向轉換需要的東西（之後再除以 n）。
# 遞迴的底部是 n = 1：只有常數項的多項式，在哪裡的值都是那個常數。

# %% site
def fft(a, invert=False):
    """遞迴版 FFT，len(a) 必須是 2 的次方。
    invert=False：回傳 a 在 ω⁰, ω¹, …, ωⁿ⁻¹ 的值，ω = e^(2πi/n)。
    invert=True ：把 ω 換成 e^(−2πi/n)（反向轉換用，還沒有除以 n）。"""
    n = len(a)
    ### BEGIN SOLUTION
    if n == 1:
        return [complex(a[0])]                  # 只有常數項：在哪裡的值都是它自己
    even = fft(a[0::2], invert)                 # 偶數位置的係數所組成的多項式，在 n/2 個點的值
    odd = fft(a[1::2], invert)                  # 奇數位置的係數所組成的多項式，在 n/2 個點的值
    sign = -1 if invert else 1
    y = [0j] * n
    for k in range(n // 2):
        w = cmath.exp(sign * 2j * cmath.pi * k / n)   # 旋轉因子 ωᵏ
        t = w * odd[k]
        y[k] = even[k] + t                      # A(ωᵏ)
        y[k + n // 2] = even[k] - t             # A(ωᵏ⁺ⁿᐟ²) = A(−ωᵏ)
    return y
    ### END SOLUTION

# %%
def inverse_fft(y):
    """反向轉換：用 ω 的倒數再做一次 FFT，最後每個值除以 n。"""
    n = len(y)
    return [v / n for v in fft(y, invert=True)]


def fft_matches_definition(a):
    return same_complex(fft(a), dft_naive(a))


def inverse_brings_back(a):
    return same_complex(inverse_fft(fft(a)), a)


power_of_two_list = lambda rng: ([rng.randint(-9, 9) for _ in range(2 ** rng.randint(0, 6))],)

check(lambda a, want: same_complex(fft(a), want), [
    (([5], [5]), True),                                   # n = 1：常數多項式
    (([2, 1], [3, 1]), True),                             # 2 + x 在 1 和 −1
    (([2, 1, 0, 0], [3, 2 + 1j, 1, 2 - 1j]), True),        # 網站上的例子
    (([1, 1, 1, 1], [4, 0, 0, 0]), True),                 # 求和引理：其他位置都抵消成 0
    (([1, 0, 0, 0, 0, 0, 0, 0], [1] * 8), True),          # 只有常數 1：每個點的值都是 1
], name="fft")
check(fft_matches_definition, random_cases(power_of_two_list, lambda a: True), name="fft")
check(lambda y: same_complex(fft(y, invert=True), dft_naive(y, invert=True)),
      random_cases(power_of_two_list, lambda y: True, seed=30), name="fft(invert=True)")
check(inverse_brings_back, random_cases(power_of_two_list, lambda a: True, seed=31), name="inverse_fft(fft(a))")

# %% [markdown]
# ## 3. 用 FFT 做多項式乘法
#
# 三個步驟：
#
# 1. 乘積有 `len(a) + len(b) − 1` 個係數，所以至少要取這麼多個點；再往上補到 2 的次方，記作 n。兩個 list 都在後面補 0 到長度 n。
# 2. 各做一次 `fft`，把兩串點值一對一對相乘。
# 3. 用 `inverse_fft` 變回係數。輸入都是整數，答案也一定是整數，所以最後用 `round` 去掉浮點誤差，並且只保留前 `len(a) + len(b) − 1` 個。

# %% site
def poly_multiply(a, b):
    """用 FFT 計算兩個整數係數多項式的乘積，回傳長度 len(a) + len(b) − 1 的整數 list。"""
    ### BEGIN SOLUTION
    need = len(a) + len(b) - 1                  # 乘積有幾個係數
    n = 1
    while n < need:                             # 補到 2 的次方，而且點要夠多
        n *= 2
    fa = fft(a + [0] * (n - len(a)))            # 係數 → 點值
    fb = fft(b + [0] * (n - len(b)))
    fc = [x * y for x, y in zip(fa, fb)]        # 點值一對一對相乘，只要 O(n)
    c = inverse_fft(fc)                         # 點值 → 係數
    return [round(v.real) for v in c[:need]]    # 四捨五入，去掉浮點誤差
    ### END SOLUTION

# %%
check(poly_multiply, [
    (([2, 1], [1, 3]), [2, 7, 3]),                        # 網站上的例子
    (([5], [7]), [35]),                                   # 兩個常數
    (([1, 1], [1, 1]), [1, 2, 1]),                        # (1 + x)²
    (([1, 2, 3], [0, 0, 1]), [0, 0, 1, 2, 3]),            # 乘上 x²：係數整個往右移兩格
    (([3, -1, 0, 2], [-2, 4]), [-6, 14, -4, -4, 8]),       # 有負數，也有 0
    (([1, 0, 0, 0, 0], [0]), [0, 0, 0, 0, 0]),            # 乘上 0
])
check(poly_multiply, random_cases(
    lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 40))],
                 [rng.randint(-20, 20) for _ in range(rng.randint(1, 40))]),
    poly_mul_naive,
))

# %% [markdown]
# ## 4. 迭代版 FFT：位元反轉與蝴蝶
#
# 遞迴版每一層都要切出新的 list。觀察遞迴樹的葉子，會發現係數最後的順序是「把索引寫成二進位、反過來讀」：
# n = 8 時是 a₀, a₄, a₂, a₆, a₁, a₅, a₃, a₇。所以我們可以：
#
# 1. `bit_reverse_permutation(a)`：先把係數排成這個順序（位置 i 放 a[rev(i)]）。
# 2. 由下往上，長度 m = 2, 4, 8, …, n，一層一層做蝴蝶運算：每一段長度 m 的開頭 k、每個 j < m/2，
#    令 t = ω_mʲ · A[k + j + m/2]、u = A[k + j]，再把兩格改成 u + t 和 u − t。
#
# 網站上的「蝴蝶網路」圖解，就是這段程式在 n = 8 時的樣子。

# %% site
def bit_reverse_permutation(a):
    """回傳新的 list：位置 i 放 a[rev(i)]，rev(i) 是把 i 的二進位反過來讀。len(a) 是 2 的次方。"""
    n = len(a)
    bits = n.bit_length() - 1                   # n = 2^bits
    ### BEGIN SOLUTION
    result = [None] * n
    for i in range(n):
        rev = 0
        for b in range(bits):
            if (i >> b) & 1:                    # i 的第 b 位是 1
                rev |= 1 << (bits - 1 - b)      # 就放到反過來的位置
        result[i] = a[rev]
    return result
    ### END SOLUTION


def fft_iterative(a, invert=False):
    """迭代版 FFT：先做位元反轉排列，再由下往上，一層一層做蝴蝶運算。結果和 fft(a, invert) 一樣。"""
    n = len(a)
    ### BEGIN SOLUTION
    A = [complex(v) for v in bit_reverse_permutation(a)]
    sign = -1 if invert else 1
    m = 2
    while m <= n:                               # 這一層要合併出長度 m 的 DFT
        half = m // 2
        for k in range(0, n, m):                # 每一段的開頭
            for j in range(half):
                w = cmath.exp(sign * 2j * cmath.pi * j / m)
                t = w * A[k + j + half]         # 旋轉因子 × 下面的值
                u = A[k + j]
                A[k + j], A[k + j + half] = u + t, u - t   # 一次蝴蝶運算
        m *= 2
    return A
    ### END SOLUTION

# %%
def reverse_by_string(a):
    """對照用的暴力寫法：把索引轉成二進位字串，反過來，再轉回數字。"""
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
# ## 5. 挑戰：乘兩個很長的整數字串
#
# LeetCode [43. Multiply Strings](https://leetcode.com/problems/multiply-strings/) 的題型：給你兩個用字串表示的非負整數，
# 不准直接轉成整數，請回傳它們的乘積字串。
#
# 一個十進位整數，其實就是把 x = 10 代進一個多項式：4321 = 1 + 2·10 + 3·10² + 4·10³。
# 所以把數字「反過來」拆成係數（個位數放在最前面），用你的 `poly_multiply` 相乘，再從低位往高位處理進位就好。
#
# 小提醒：
# - 相乘之後，每一位可能遠大於 9（例如 99 × 99 的係數是 [81, 162, 81]），一定要進位。
# - 0 乘任何數都是 `"0"`，不要留下 `"0000"` 這種前導 0。
# - 數字非常長（例如幾百萬位）時，浮點誤差可能讓 `round` 出錯；實務上會把每 3～4 位數綁成一個係數，或改用數論轉換（NTT）。這裡的長度不會碰到這個問題。

# %%
def multiply_strings(x, y):
    """x、y 是只含數字的字串（不會有多餘的前導 0），回傳 x × y 的十進位字串。"""
    ### BEGIN SOLUTION
    a = [int(ch) for ch in reversed(x)]         # 個位數放在最前面：a[j] 是 10 的 j 次方的係數
    b = [int(ch) for ch in reversed(y)]
    c = poly_multiply(a, b)                     # 每一位都還沒有進位，可能大於 9
    digits, carry = [], 0
    for v in c:
        carry += v
        digits.append(carry % 10)
        carry //= 10
    while carry:
        digits.append(carry % 10)
        carry //= 10
    while len(digits) > 1 and digits[-1] == 0:  # 去掉前導 0，例如 0 × 123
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
# ## 6. 小實驗：快多少？誤差有多大？
#
# 第一個實驗比較兩種多項式乘法的時間。係數個數每變成兩倍，O(n²) 的時間大約變成四倍，FFT 只比兩倍多一點。
# 小的時候直接展開反而比較快（FFT 的常數比較大），長度越大，FFT 的優勢越明顯。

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
        print(f"係數個數 {size:>5}：直接展開 {t_slow:7.3f} 秒，FFT {t_fast:7.3f} 秒，答案{'一樣' if slow == fast else '不一樣！'}")
except NotImplementedError:
    print("✏️ 先完成上面的 fft 和 poly_multiply，再回來執行這一格。")

# %% [markdown]
# 第二個實驗看浮點誤差。把兩個長長的隨機整數拆成係數，用 FFT 相乘但「先不要四捨五入」，
# 看看算出來的值離最近的整數有多遠。只要這個距離一直小於 0.5，`round` 就能救回正確答案；
# 你會看到它隨著長度慢慢變大，這就是為什麼真正處理超長整數時，要小心挑選每個係數的大小，或改用不會有誤差的數論轉換。

# %%
def worst_rounding_gap(length, seed=7):
    """隨機兩個 length 位的數字，用 FFT 相乘，回傳「離最近整數的最大距離」。"""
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
        print(f"{length:>5} 位 × {length:>5} 位：離整數最遠的距離約 {worst_rounding_gap(length):.1e}")
except NotImplementedError:
    print("✏️ 先完成上面的 fft_iterative，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[43. Multiply Strings 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0043_multiply_strings.py)（題解用的是直式乘法；這本筆記本的 FFT 版本，是數字非常長時的快速路線）
# - 想挑戰更多卷積題型，可以試試「兩個集合各挑一個數，總和是 s 的方法有幾種」：把集合寫成多項式，相乘之後的係數就是答案。
# - 下一本筆記本是 `ch31-number-theory.ipynb`：模運算、最大公因數與 RSA。那裡的模運算，也正是「不會有浮點誤差的 FFT」（數論轉換）背後的工具。
