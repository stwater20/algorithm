"""
整数論のテンプレート：gcd / lcm、拡張ユークリッドの互除法、逆元、繰り返し二乗法、素数の篩、
素因数分解、二項係数、ミラー–ラビン法
サイトの解説記事：https://algorithm.sectools.tw/ja/topics/number-theory/

どんなときに使うか：
    問題文に「答えはとても大きいので、10^9 + 7 で割った余りを出力してください」、最大公約数、素数、
    C(n, k) などが出てきたとき。
    Python の整数には上限がなく、オーバーフローはしません。ただし数が大きくなるほど計算が遅くなるので、
    途中でこまめに余りをとりましょう。

計算量（時間 / 空間）：
    lcm / ext_gcd / mod_inverse    O(log min(a, b))    O(1)
    power_mod                      O(log e)            O(1)
    sieve / spf_sieve              O(n log log n)      O(n)
    factorize                      O(log x)            O(log x)    先に spf 表を作っておく必要があります
    Combinatorics(n)               O(n)                O(n)        表を作ったあとは、ncr 1 回が O(1)
    is_prime                       O(log n)            O(1)        底は 12 個、それぞれ 1 回ずつ繰り返し二乗法

使い方：comb = Combinatorics(10 ** 6); comb.ncr(10, 3)   # 120
"""
import math
from typing import List, Tuple

MOD = 10 ** 9 + 7


# ------------------------------------------------------------
# 1. gcd / lcm と拡張ユークリッドの互除法
# ------------------------------------------------------------
def lcm(a: int, b: int) -> int:
    """最小公倍数です。gcd は math.gcd をそのまま使います。

    math.lcm は Python 3.9 以上が必要です。先に割ってから掛けると、途中の数が小さくて済みます。
    """
    return a // math.gcd(a, b) * b if a and b else 0


def ext_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """a*x + b*y == g == gcd(a, b) を満たす (g, x, y) を返します（a、b は負でないとします）。

    ループ版なので、再帰が深くなる心配はありません。
    """
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        q = old_r // r
        # どのステップでも a*old_x + b*old_y == old_r、a*x + b*y == r が保たれます
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y
    return old_r, old_x, old_y


def mod_inverse(a: int, m: int) -> int:
    """m を法とする a の逆元 inv（a * inv % m == 1）を返します。

    gcd(a, m) != 1 のときは存在しないので、ValueError を送出します。

    Python 3.8 以上なら pow(a, -1, m) と書くだけで同じ結果になります。m が素数なら pow(a, m - 2, m) も使えます。
    """
    g, x, _ = ext_gcd(a % m, m)
    if g != 1:
        raise ValueError("逆元が存在しません")
    return x % m


# ------------------------------------------------------------
# 2. 繰り返し二乗法：組み込みの pow(base, exp, mod) がまさにこれで、しかもより速いです
# ------------------------------------------------------------
def power_mod(base: int, exp: int, mod: int) -> int:
    """exp を 2 進数で表し、各ビットによって base の 1、2、4、8……乗を掛けるかどうかを決めます。"""
    result = 1 % mod                # mod == 1 のとき、答えは 0 です
    base %= mod
    while exp > 0:
        if exp & 1:
            result = result * base % mod
        base = base * base % mod    # base は順に、もとの 1、2、4、8……乗になっていきます
        exp >>= 1
    return result


# ------------------------------------------------------------
# 3. 素数の篩と素因数分解
# ------------------------------------------------------------
def sieve(n: int) -> List[int]:
    """エラトステネスの篩（sieve of Eratosthenes）：n 以下の素数をすべて返します。"""
    if n < 2:
        return []
    is_prime = bytearray([1]) * (n + 1)
    is_prime[0] = is_prime[1] = 0
    for p in range(2, math.isqrt(n) + 1):
        if is_prime[p]:
            # p*p から消していけば十分です。p*p より小さい p の倍数は、もっと小さい素因数ですでに消されています
            is_prime[p * p::p] = bytes(len(range(p * p, n + 1, p)))
    return [i for i in range(n + 1) if is_prime[i]]


def spf_sieve(n: int) -> List[int]:
    """spf[x] は x の最小の素因数（smallest prime factor）です。

    これを作っておけば、n 以下の数はどれも素早く分解できます。
    """
    spf = list(range(n + 1))
    for p in range(2, math.isqrt(n) + 1):
        if spf[p] == p:             # より小さい素数で消されていなければ、p は素数です
            for multiple in range(p * p, n + 1, p):
                if spf[multiple] == multiple:
                    spf[multiple] = p
    return spf


def factorize(x: int, spf: List[int]) -> List[Tuple[int, int]]:
    """x を [(素数, 指数), ...] に分解します。素数は小さい順です。

    1 回割るたびに x は少なくとも半分になるので O(log x) です。
    """
    factors = []
    while x > 1:
        p, e = spf[x], 0
        while x % p == 0:
            x //= p
            e += 1
        factors.append((p, e))
    return factors


# ------------------------------------------------------------
# 4. 二項係数 C(n, r) mod p：先に階乗と階乗の逆元の表を作っておく
# ------------------------------------------------------------
class Combinatorics:
    """p は素数で、しかも n より大きくなければいけません（たとえば 10^9 + 7）。"""

    def __init__(self, n: int, p: int = MOD) -> None:
        self.p = p
        self.fact = [1] * (n + 1)
        for i in range(1, n + 1):
            self.fact[i] = self.fact[i - 1] * i % p
        self.inv_fact = [1] * (n + 1)
        self.inv_fact[n] = pow(self.fact[n], p - 2, p)      # フェルマーの小定理：a^(p-2) が a の逆元です
        for i in range(n, 0, -1):
            # 1/(i-1)! = i × 1/i! なので、大きいほうから順に求めていけば、
            # 表全体で繰り返し二乗法は 1 回だけで済みます
            self.inv_fact[i - 1] = self.inv_fact[i] * i % p

    def ncr(self, n: int, r: int) -> int:
        if r < 0 or r > n:
            return 0
        return self.fact[n] * self.inv_fact[r] % self.p * self.inv_fact[n - r] % self.p


# ------------------------------------------------------------
# 5. ミラー–ラビン法：篩では扱えないほど大きな数が素数かどうかを判定する
# ------------------------------------------------------------
def is_prime(n: int) -> bool:
    """最初の 12 個の素数を底にすると、n < 2^64 なら必ず正しく判定できます（確率的ではありません）。"""
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n < 2:
        return False
    for p in bases:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:               # n - 1 を d × 2^s の形にします。d は奇数です
        d //= 2
        s += 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):      # 2 乗を繰り返して、n - 1 に出会うかどうかを見ます
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False            # この底によって、n が合成数であることが証明されました
    return True


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import random


def _self_test() -> None:
    assert lcm(4, 6) == 12 and lcm(0, 5) == 0 and power_mod(2, 10, 1000) == 24
    assert mod_inverse(3, 7) == 5 and Combinatorics(10).ncr(10, 3) == 120
    try:
        mod_inverse(4, 8)
        raise AssertionError("8 を法として 4 の逆元は存在しないので、ValueError が送出されるはずです")
    except ValueError:
        pass
    # 2^61 - 1 と「2^64 未満で最大の素数」はどちらも素数です。カーマイケル数 561、
    # 最初のいくつかの底をだませる強擬素数（strong pseudoprime）、2 つの大きな素数の積は、どれも合成数です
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
        big = rng.randint(1, limit * limit)     # limit 以下の素数での試し割りで、limit の 2 乗まで判定できます
        assert is_prime(big) == (big >= 2 and all(big % p for p in primes if p * p <= big))
        p, q = rng.choice(primes), rng.choice(primes)
        assert not is_prime(p * q) and not is_prime(p * (2 ** 61 - 1))


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
