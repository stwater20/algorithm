"""
數論模板：gcd / lcm、擴展歐幾里得、模反元素、快速冪、質數篩、質因數分解、組合數、Miller–Rabin
相關教學：https://algorithm.sectools.tw/topics/number-theory/

什麼時候用：
    題目出現「答案很大，請輸出除以 10^9 + 7 的餘數」、最大公因數、質數、C(n, k) 的時候。
    Python 的整數沒有上限，不會溢位；但數字越大算得越慢，所以過程中要隨時取餘數。

複雜度（時間 / 空間）：
    lcm / ext_gcd / mod_inverse    O(log min(a, b))    O(1)
    power_mod                      O(log e)            O(1)
    sieve / spf_sieve              O(n log log n)      O(n)
    factorize                      O(log x)            O(log x)    需要先建好 spf 表
    Combinatorics(n)               O(n)                O(n)        建表之後，每次 ncr 是 O(1)
    is_prime                       O(log n)            O(1)        12 個底數，每個做一次快速冪

用法：comb = Combinatorics(10 ** 6); comb.ncr(10, 3)   # 120
"""
import math
from typing import List, Tuple

MOD = 10 ** 9 + 7


# ------------------------------------------------------------
# 1. gcd / lcm 與擴展歐幾里得
# ------------------------------------------------------------
def lcm(a: int, b: int) -> int:
    """最小公倍數。math.lcm 要 Python 3.9 以上；先除再乘，中間的數字比較小。gcd 直接用 math.gcd。"""
    return a // math.gcd(a, b) * b if a and b else 0


def ext_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """回傳 (g, x, y)，滿足 a*x + b*y == g == gcd(a, b)（a、b 不是負數）。迴圈版，不怕遞迴太深。"""
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        q = old_r // r
        # 每一步都維持 a*old_x + b*old_y == old_r、a*x + b*y == r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y
    return old_r, old_x, old_y


def mod_inverse(a: int, m: int) -> int:
    """a 在模 m 之下的反元素 inv（a * inv % m == 1）；gcd(a, m) != 1 時不存在，丟出 ValueError。

    Python 3.8 以上可以直接寫 pow(a, -1, m)，效果一樣；m 是質數時也可以用 pow(a, m - 2, m)。
    """
    g, x, _ = ext_gcd(a % m, m)
    if g != 1:
        raise ValueError("反元素不存在")
    return x % m


# ------------------------------------------------------------
# 2. 快速冪：內建的 pow(base, exp, mod) 就是這個，而且更快
# ------------------------------------------------------------
def power_mod(base: int, exp: int, mod: int) -> int:
    """把 exp 寫成二進位，每一位決定要不要乘上 base 的 1、2、4、8……次方。"""
    result = 1 % mod                # mod == 1 時，答案是 0
    base %= mod
    while exp > 0:
        if exp & 1:
            result = result * base % mod
        base = base * base % mod    # base 依序變成原本的 1、2、4、8……次方
        exp >>= 1
    return result


# ------------------------------------------------------------
# 3. 質數篩與質因數分解
# ------------------------------------------------------------
def sieve(n: int) -> List[int]:
    """埃拉托斯特尼篩法（sieve of Eratosthenes）：回傳所有 <= n 的質數。"""
    if n < 2:
        return []
    is_prime = bytearray([1]) * (n + 1)
    is_prime[0] = is_prime[1] = 0
    for p in range(2, math.isqrt(n) + 1):
        if is_prime[p]:
            # 從 p*p 開始劃掉就好：比 p*p 小的 p 的倍數，早就被更小的質因數劃掉了
            is_prime[p * p::p] = bytes(len(range(p * p, n + 1, p)))
    return [i for i in range(n + 1) if is_prime[i]]


def spf_sieve(n: int) -> List[int]:
    """spf[x] 是 x 最小的質因數（smallest prime factor）。建好之後，分解 <= n 的數都很快。"""
    spf = list(range(n + 1))
    for p in range(2, math.isqrt(n) + 1):
        if spf[p] == p:             # 沒有被更小的質數劃到，p 就是質數
            for multiple in range(p * p, n + 1, p):
                if spf[multiple] == multiple:
                    spf[multiple] = p
    return spf


def factorize(x: int, spf: List[int]) -> List[Tuple[int, int]]:
    """把 x 分解成 [(質數, 次方), ...]，質數由小到大。每除一次 x 至少變一半，所以是 O(log x)。"""
    factors = []
    while x > 1:
        p, e = spf[x], 0
        while x % p == 0:
            x //= p
            e += 1
        factors.append((p, e))
    return factors


# ------------------------------------------------------------
# 4. 組合數 C(n, r) mod p：先建好階乘與階乘的反元素
# ------------------------------------------------------------
class Combinatorics:
    """p 必須是質數，而且要大於 n（例如 10^9 + 7）。"""

    def __init__(self, n: int, p: int = MOD) -> None:
        self.p = p
        self.fact = [1] * (n + 1)
        for i in range(1, n + 1):
            self.fact[i] = self.fact[i - 1] * i % p
        self.inv_fact = [1] * (n + 1)
        self.inv_fact[n] = pow(self.fact[n], p - 2, p)      # 費馬小定理：a^(p-2) 就是 a 的反元素
        for i in range(n, 0, -1):
            # 1/(i-1)! = i × 1/i!，從大往小一路推回來，整張表只需要一次快速冪
            self.inv_fact[i - 1] = self.inv_fact[i] * i % p

    def ncr(self, n: int, r: int) -> int:
        if r < 0 or r > n:
            return 0
        return self.fact[n] * self.inv_fact[r] % self.p * self.inv_fact[n - r] % self.p


# ------------------------------------------------------------
# 5. Miller–Rabin：大到篩不了的數，判斷是不是質數
# ------------------------------------------------------------
def is_prime(n: int) -> bool:
    """用前 12 個質數當底數，對所有 n < 2^64 都保證正確（不是機率性的）。"""
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n < 2:
        return False
    for p in bases:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:               # 把 n - 1 寫成 d × 2^s，d 是奇數
        d //= 2
        s += 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):      # 一路平方，看會不會碰到 n - 1
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False            # 這個底數證明了 n 一定是合數
    return True


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import random


def _self_test() -> None:
    assert lcm(4, 6) == 12 and lcm(0, 5) == 0 and power_mod(2, 10, 1000) == 24
    assert mod_inverse(3, 7) == 5 and Combinatorics(10).ncr(10, 3) == 120
    try:
        mod_inverse(4, 8)
        raise AssertionError("4 在模 8 之下沒有反元素，應該要丟出 ValueError")
    except ValueError:
        pass
    # 2^61 - 1 和「2^64 以下最大的質數」都是質數；卡邁克爾數 561、
    # 能騙過前幾個底數的強偽質數（strong pseudoprime）、兩個大質數的乘積都不是
    assert is_prime(2 ** 61 - 1) and is_prime(18446744073709551557)
    tricky = [561, 3215031751, 3825123056546413051, (2 ** 31 - 1) * (2 ** 61 - 1)]
    assert not any(map(is_prime, tricky))

    rng = random.Random(31)
    limit = 3000
    primes = sieve(limit)
    trial = [x for x in range(2, limit + 1) if all(x % d for d in range(2, math.isqrt(x) + 1))]
    assert primes == trial and [x for x in range(limit + 1) if is_prime(x)] == trial
    spf = spf_sieve(limit)
    comb = Combinatorics(300, 10007)
    for _ in range(500):
        a, b, m = rng.randint(0, 10 ** 6), rng.randint(0, 10 ** 6), rng.randint(2, 10 ** 6)
        g, x, y = ext_gcd(a, b)
        assert g == math.gcd(a, b) and a * x + b * y == g
        if a and b:
            assert lcm(a, b) == a * b // g
        if math.gcd(a, m) == 1:
            assert mod_inverse(a, m) == pow(a, -1, m)
        e = rng.randint(0, 10 ** 9)
        assert power_mod(a, e, m) == pow(a, e, m)
        v = rng.randint(1, limit)
        f = factorize(v, spf)
        assert math.prod(p ** k for p, k in f) == v and all(p in primes for p, _ in f)
        n, r = rng.randint(0, 300), rng.randint(-2, 302)
        assert comb.ncr(n, r) == (math.comb(n, r) % 10007 if 0 <= r <= n else 0)
        big = rng.randint(1, limit * limit)     # 用 <= limit 的質數試除，就能判斷到 limit 的平方
        assert is_prime(big) == (big >= 2 and all(big % p for p in primes if p * p <= big))
        p, q = rng.choice(primes), rng.choice(primes)
        assert not is_prime(p * q) and not is_prime(p * (2 ** 61 - 1))


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
