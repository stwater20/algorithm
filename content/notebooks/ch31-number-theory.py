# %% [markdown]
# # 數論演算法（Number-Theoretic Algorithms）
#
# 搭配網站文章：[數論演算法](https://algorithm.sectools.tw/topics/number-theory/)
#
# 1. 先看輾轉相除法怎麼一步一步把問題縮小
# 2. 自己寫 `extended_gcd`：擴充歐幾里得演算法，順便得到模反元素
# 3. 自己寫 `mod_pow`：反覆平方求冪（CPE 題型 UVa 374）
# 4. 自己寫 `crt`：中國剩餘定理
# 5. 挑戰：用埃拉托斯特尼篩法數質數（LeetCode 204、CPE 題型 UVa 10235）
# 6. 小實驗：費氏數讓輾轉相除法最辛苦、Miller–Rabin 質數測試、玩具版 RSA

# %% [include] _check.py

# %% [markdown]
# ## 1. 輾轉相除法在做什麼
#
# 「大的除以小的，再用餘數取代大的那個」，一直做到餘數變成 0。最後一個不是 0 的除數，就是最大公因數。
# 每一行都把問題換成一個更小、但答案一樣的問題。

# %%
def gcd_trace(a, b):
    print(f"求 gcd({a}, {b})")
    while b:
        q, r = divmod(a, b)
        print(f"  {a} = {q} × {b} + {r}  →  改求 gcd({b}, {r})")
        a, b = b, r
    print(f"  餘數變成 0 了，答案是 {a}")
    return a


gcd_trace(1428, 390)

# %% [markdown]
# ## 2. 擴充歐幾里得演算法
#
# 除了 d = gcd(a, b)，我們還想要兩個整數 x、y，讓 `a * x + b * y == d`。
#
# 遞迴的想法：如果已經知道 `b * x1 + (a % b) * y1 == d`，因為 `a % b == a - (a // b) * b`，代進去整理一下，
# 就會得到 `a * y1 + b * (x1 - (a // b) * y1) == d`。最底層 b = 0 的時候，`a * 1 + 0 * 0 == a`，直接回傳 `(a, 1, 0)`。
#
# 請寫出 `extended_gcd(a, b)`，回傳 `(d, x, y)`。a、b 都是非負整數。

# %% site
def extended_gcd(a, b):
    """回傳 (d, x, y)，其中 d = gcd(a, b)，而且 a * x + b * y == d。"""
    ### BEGIN SOLUTION
    if b == 0:
        return a, 1, 0                      # a·1 + 0·0 = a
    d, x1, y1 = extended_gcd(b, a % b)     # b·x1 + (a mod b)·y1 = d
    return d, y1, x1 - (a // b) * y1        # 把 a mod b = a − ⌊a/b⌋·b 代回去整理
    ### END SOLUTION


def mod_inverse(a, n):
    """回傳 a 在模 n 之下的乘法反元素（0 到 n − 1 之間）；不存在就回傳 None。"""
    d, x, _ = extended_gcd(a % n, n)
    return x % n if d == 1 else None

# %% [markdown]
# x 和 y 的答案不只一組，所以測試不會要求某個特定的數字，而是檢查兩件事：d 真的是最大公因數，而且 `a * x + b * y == d`。

# %%
import math


def extended_gcd_ok(a, b):
    d, x, y = extended_gcd(a, b)
    return d == math.gcd(a, b) and a * x + b * y == d


check(extended_gcd_ok, [((240, 46), True), ((46, 240), True), ((17, 5), True), ((0, 9), True), ((9, 0), True),
                        ((89, 55), True), ((12, 12), True), ((1, 1), True)], name="extended_gcd")
check(extended_gcd_ok, random_cases(lambda rng: (rng.randint(0, 10**6), rng.randint(0, 10**6)), lambda a, b: True),
      name="extended_gcd")
check(mod_inverse, [((3, 7), 5), ((10, 17), 12), ((4, 8), None), ((1, 2), 1)])
check(mod_inverse, random_cases(lambda rng: (rng.randint(1, 200), rng.randint(2, 200)),
                                lambda a, n: next((x for x in range(n) if a * x % n == 1), None)))

# %% [markdown]
# ## 3. 反覆平方求冪
#
# 想算 a 的 e 次方除以 n 的餘數，不要真的乘 e − 1 次。把 e 寫成二進位，從最低位開始看：
# 準備一個 `base`，一開始是 a，每看完一位就把它平方（a、a²、a⁴、a⁸……）；遇到 1 的位元，就把當時的 `base` 乘進答案。
# 每一步都記得取 mod n，數字就永遠不會變得太大。
#
# 請寫出 `mod_pow(a, e, n)`，不要直接呼叫內建的 `pow(a, e, n)`（測試會拿它來對答案）。n ≥ 1。

# %% site
def mod_pow(a, e, n):
    """回傳 a 的 e 次方除以 n 的餘數（e ≥ 0，n ≥ 1），只用 O(log e) 次乘法。"""
    ### BEGIN SOLUTION
    result = 1 % n                  # n = 1 時，任何數除以 1 都餘 0
    base = a % n
    while e > 0:
        if e & 1:                   # 這一位是 1：把目前的 base 乘進答案
            result = result * base % n
        base = base * base % n      # base 依序是 a、a²、a⁴、a⁸……
        e >>= 1
    return result
    ### END SOLUTION

# %%
check(mod_pow, [((2, 10, 1000), 24), ((7, 0, 13), 1), ((0, 0, 7), 1), ((5, 3, 1), 0), ((3, 200, 13), pow(3, 200, 13)),
                ((2147483647, 2147483647, 46337), pow(2147483647, 2147483647, 46337))])
check(mod_pow, random_cases(lambda rng: (rng.randint(0, 10**9), rng.randint(0, 10**9), rng.randint(1, 10**9)), pow))

# %% [markdown]
# 這正是 CPE 題目 [UVa 374 Big Mod](https://onlinejudge.org/external/3/374.pdf) 的核心：底數和指數都可以大到二十幾億，
# 一個一個乘絕對來不及，反覆平方只需要三十幾步。
# 完整的解法在 [這裡](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva374_big_mod.py)。
#
# ## 4. 中國剩餘定理
#
# 「一個數除以 3 餘 2、除以 5 餘 3、除以 7 餘 2，它是多少？」當模數兩兩互質時，答案在 0 到 3 × 5 × 7 − 1 之間恰好有一個。
#
# 建構的方法：對每一個模數 mᵢ，令 Mᵢ = M / mᵢ（其他模數的乘積），再算出 Mᵢ 在模 mᵢ 之下的反元素 tᵢ。
# 那麼 rᵢ · Mᵢ · tᵢ 這一項「除以 mᵢ 餘 rᵢ、除以其他模數都餘 0」。全部加起來再取 mod M 就是答案。
#
# 請寫出 `crt(remainders, moduli)`，回傳 `(x, M)`：x 是 0 ≤ x < M 的那個答案，M 是所有模數的乘積。
# 可以直接使用上面的 `mod_inverse`（所以要先完成第 2 節的 `extended_gcd`）。

# %%
def crt(remainders, moduli):
    """moduli 兩兩互質。回傳 (x, M)，x 同時滿足 x % moduli[i] == remainders[i]，而且 0 <= x < M。"""
    ### BEGIN SOLUTION
    M = 1
    for m in moduli:
        M *= m
    x = 0
    for r, m in zip(remainders, moduli):
        Mi = M // m                     # 其他模數的乘積：除以其他模數都餘 0
        ti = mod_inverse(Mi, m)         # 讓 Mi·ti 除以 m 餘 1
        x += r * Mi * ti
    return x % M, M
    ### END SOLUTION

# %%
def make_crt_case(rng):
    moduli = []
    while len(moduli) < rng.randint(1, 4):
        m = rng.randint(2, 15)
        if all(math.gcd(m, k) == 1 for k in moduli):
            moduli.append(m)
    return ([rng.randint(0, m - 1) for m in moduli], moduli)


def crt_brute(remainders, moduli):
    M = math.prod(moduli)
    x = next(x for x in range(M) if all(x % m == r for r, m in zip(remainders, moduli)))
    return (x, M)


check(crt, [(([2, 3, 2], [3, 5, 7]), (23, 105)), (([1], [4]), (1, 4)), (([0, 0], [4, 9]), (0, 36)), (([3, 4], [4, 9]), (31, 36))])
check(crt, random_cases(make_crt_case, crt_brute))

# %% [markdown]
# ## 5. 挑戰：埃拉托斯特尼篩法
#
# 題目常常要你判斷「很多個」數是不是質數。一個一個試除太慢了，不如一次把 0 到 n 的答案全部算好：
# 準備一排「是不是質數」的格子，從 2 開始，每遇到一個還沒被劃掉的數 p，它就是質數，接著把 p²、p² + p、p² + 2p……全部劃掉。
# （比 p² 小的倍數，早就被更小的質數劃掉了。）
#
# 請寫出 `count_primes(n)`：回傳**小於** n 的質數有幾個。這就是 LeetCode
# [204. Count Primes](https://leetcode.com/problems/count-primes/)；CPE 的 [UVa 10235 Simply Emirp](https://onlinejudge.org/external/102/10235.pdf)
# 也是先篩出質數表，再判斷「倒過來寫還是質數」。n 可能大到五百萬，請在幾秒內完成。

# %%
def count_primes(n):
    """回傳小於 n 的質數個數。"""
    ### BEGIN SOLUTION
    if n < 3:
        return 0
    is_prime = bytearray([1]) * n         # is_prime[k] 代表 k 是不是質數
    is_prime[0] = is_prime[1] = 0
    p = 2
    while p * p < n:
        if is_prime[p]:
            # 從 p² 開始，每隔 p 格劃掉一個（切片一次處理，比迴圈快很多）
            is_prime[p * p::p] = bytes(len(range(p * p, n, p)))
        p += 1
    return sum(is_prime)
    ### END SOLUTION

# %%
def count_primes_brute(n):
    return sum(1 for k in range(2, n) if all(k % d for d in range(2, math.isqrt(k) + 1)))


check(count_primes, [((0,), 0), ((1,), 0), ((2,), 0), ((3,), 1), ((10,), 4), ((11,), 4), ((12,), 5), ((100,), 25)])
check(count_primes, random_cases(lambda rng: (rng.randint(0, 2000),), count_primes_brute, count=60))

# %%
import time

try:
    start = time.perf_counter()
    result = count_primes(5_000_000)
    print(f"小於五百萬的質數有 {result:,} 個，花了 {(time.perf_counter() - start) * 1000:.0f} 毫秒")
except NotImplementedError:
    print("✏️ 先完成上面的 count_primes，再回來執行這一格。")

# %% [markdown]
# ## 6. 小實驗
#
# ### 6.1 費氏數讓輾轉相除法最辛苦
#
# 相鄰的兩個費氏數，每一次除法的商都是 1，問題縮小得最慢。即使如此，步數也只和數字的「位數」成正比。

# %%
def euclid_steps(a, b):
    steps = 0
    while b:
        a, b = b, a % b
        steps += 1
    return steps


fib = [1, 1]
while len(fib) < 40:
    fib.append(fib[-1] + fib[-2])
rng = random.Random(31)
for k in [10, 20, 30, 39]:
    a, b = fib[k], fib[k - 1]
    worst_random = max(euclid_steps(rng.randint(1, a), rng.randint(1, a)) for _ in range(2000))
    print(f"F({k + 1}) = {a:>12,}：相鄰費氏數要 {euclid_steps(a, b):>2} 步；同樣大小的 2000 組隨機數字，最多只要 {worst_random:>2} 步")

# %% [markdown]
# ### 6.2 Miller–Rabin 質數測試
#
# 要判斷一個上百位數的數字是不是質數，試除法完全不可行。Miller–Rabin 利用費馬小定理的「加強版」：
# 把 n − 1 寫成 2ˢ · d（d 是奇數），挑一個底數 a，看看 a 的 d 次方、2d 次方、4d 次方……這一串數字（都取 mod n）。
# 如果 n 是質數，這一串要嘛一開始就是 1，要嘛在變成 1 之前，一定會先出現 n − 1。只要違反，n 就**一定**是合數。
#
# 下面用前 12 個質數當底數。對於小於 3.3 × 10²⁴ 的 n，這組底數已經保證不會出錯；更大的數字則改用隨機底數，錯誤機率可以壓到極小。

# %% site
def is_probable_prime(n):
    """Miller–Rabin 質數測試。n < 3.3 × 10²⁴ 時答案保證正確。"""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:                   # n − 1 = 2^s · d，d 是奇數
        d //= 2
        s += 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue                    # 這個底數沒有發現問題
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False                # 從來沒有出現 n − 1：n 一定是合數
    return True

# %%
small_primes = {k for k in range(2, 20000) if all(k % d for d in range(2, math.isqrt(k) + 1))}
agree = all(is_probable_prime(k) == (k in small_primes) for k in range(20000))
print("和試除法比對 0 到 19999：", "全部一致 ✓" if agree else "有不一致的地方")
for n in [561, 1105, 2**61 - 1, 2**89 - 1, 2**89 + 1, 10**18 + 9]:
    print(f"{n:>30,} {'是質數' if is_probable_prime(n) else '是合數'}")

# %% [markdown]
# 561 和 1105 是「卡邁克爾數」（Carmichael number）：它們是合數，卻能騙過單純的費馬測試；Miller–Rabin 一眼就看穿了。
#
# ### 6.3 玩具版 RSA
#
# 用你寫好的 `mod_inverse` 和 `mod_pow`，親手做一組鑰匙。這裡的質數很小，只是為了看懂流程；
# 真實的系統會用上千位元的質數，並在加密前加上隨機的填充（padding），請不要拿這段程式碼保護真正的祕密。

# %%
try:
    p, q, e = 1009, 2003, 17
    n, phi = p * q, (p - 1) * (q - 1)
    d = mod_inverse(e, phi)
    print(f"公鑰 (e, n) = ({e}, {n})，私鑰 d = {d}；驗算 e × d mod φ = {e * d % phi}")
    for m in [42, 2024, 1234567]:
        c = mod_pow(m, e, n)
        back = mod_pow(c, d, n)
        print(f"  明文 {m:>8} → 密文 {c:>8} → 解密 {back:>8} {'✓' if back == m else '✗'}")
except NotImplementedError:
    print("✏️ 先完成上面的 extended_gcd 和 mod_pow，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - CPE 題目：[UVa 374 Big Mod 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva374_big_mod.py)、[UVa 10235 Simply Emirp 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10235_simply_emirp.py)
# - LeetCode：[204. Count Primes](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0204_count_primes.py)
# - 下一本筆記本是 `ch32-string-matching.ipynb`：在一大段文字裡，快速找出一小段樣式。
