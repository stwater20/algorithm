"""
Number theory: gcd / lcm, extended Euclid, mod inverse, fast power, sieves, factoring, C(n, k), Miller–Rabin
Lesson: https://algorithm.sectools.tw/en/topics/number-theory/

When to use this:
    When a problem says "the answer is huge, so print it modulo 10^9 + 7," or involves greatest
    common divisors, primes, or C(n, k). Python integers have no size limit, so they never overflow,
    but bigger numbers are slower to work with, so take the remainder as you go.

Complexity (time / space):
    lcm / ext_gcd / mod_inverse    O(log min(a, b))    O(1)
    power_mod                      O(log e)            O(1)
    sieve / spf_sieve              O(n log log n)      O(n)
    factorize                      O(log x)            O(log x)    needs the spf table built first
    Combinatorics(n)               O(n)                O(n)        after building the tables, each ncr is O(1)
    is_prime                       O(log n)            O(1)        12 bases, one fast power each

Usage: comb = Combinatorics(10 ** 6); comb.ncr(10, 3)   # 120
"""
import math
from typing import List, Tuple

MOD = 10 ** 9 + 7


# ------------------------------------------------------------
# 1. gcd / lcm and the extended Euclidean algorithm
# ------------------------------------------------------------
def lcm(a: int, b: int) -> int:
    """Least common multiple. For gcd, just use math.gcd.

    math.lcm needs Python 3.9 or later. Dividing before multiplying keeps the numbers in between small.
    """
    return a // math.gcd(a, b) * b if a and b else 0


def ext_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """Returns (g, x, y) with a*x + b*y == g == gcd(a, b), for non-negative a and b.

    It's a loop version, so deep recursion is never a problem.
    """
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        q = old_r // r
        # every step keeps a*old_x + b*old_y == old_r and a*x + b*y == r true
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y
    return old_r, old_x, old_y


def mod_inverse(a: int, m: int) -> int:
    """The inverse inv of a modulo m, so that a * inv % m == 1.

    It doesn't exist when gcd(a, m) != 1; in that case this raises ValueError.
    On Python 3.8 or later, pow(a, -1, m) does the same thing. When m is prime, pow(a, m - 2, m)
    works too.
    """
    g, x, _ = ext_gcd(a % m, m)
    if g != 1:
        raise ValueError("The inverse does not exist")
    return x % m


# ------------------------------------------------------------
# 2. Fast power: the built-in pow(base, exp, mod) does exactly this, only faster
# ------------------------------------------------------------
def power_mod(base: int, exp: int, mod: int) -> int:
    """Write exp in binary; each bit decides whether to multiply in base to the power 1, 2, 4, 8, ..."""
    result = 1 % mod                # when mod == 1, the answer is 0
    base %= mod
    while exp > 0:
        if exp & 1:
            result = result * base % mod
        base = base * base % mod    # base becomes the original to the power 1, 2, 4, 8, ... in turn
        exp >>= 1
    return result


# ------------------------------------------------------------
# 3. Prime sieves and prime factorization
# ------------------------------------------------------------
def sieve(n: int) -> List[int]:
    """The sieve of Eratosthenes: returns every prime <= n."""
    if n < 2:
        return []
    is_prime = bytearray([1]) * (n + 1)
    is_prime[0] = is_prime[1] = 0
    for p in range(2, math.isqrt(n) + 1):
        if is_prime[p]:
            # Start crossing out at p*p: every smaller multiple of p was already crossed out
            # by a smaller prime factor
            is_prime[p * p::p] = bytes(len(range(p * p, n + 1, p)))
    return [i for i in range(n + 1) if is_prime[i]]


def spf_sieve(n: int) -> List[int]:
    """spf[x] is the smallest prime factor of x. Once it's built, factoring any number <= n is fast."""
    spf = list(range(n + 1))
    for p in range(2, math.isqrt(n) + 1):
        if spf[p] == p:             # no smaller prime crossed it out, so p is prime
            for multiple in range(p * p, n + 1, p):
                if spf[multiple] == multiple:
                    spf[multiple] = p
    return spf


def factorize(x: int, spf: List[int]) -> List[Tuple[int, int]]:
    """Factor x into [(prime, exponent), ...], with the primes in increasing order.

    Each division at least halves x, so this is O(log x).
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
# 4. Binomial coefficients C(n, r) mod p: build factorials and their inverses first
# ------------------------------------------------------------
class Combinatorics:
    """p must be a prime larger than n (for example, 10^9 + 7)."""

    def __init__(self, n: int, p: int = MOD) -> None:
        self.p = p
        self.fact = [1] * (n + 1)
        for i in range(1, n + 1):
            self.fact[i] = self.fact[i - 1] * i % p
        self.inv_fact = [1] * (n + 1)
        self.inv_fact[n] = pow(self.fact[n], p - 2, p)      # Fermat's little theorem: a^(p-2) is a's inverse
        for i in range(n, 0, -1):
            # 1/(i-1)! = i × 1/i!, so you can work backward from the top;
            # the whole table needs just one fast power
            self.inv_fact[i - 1] = self.inv_fact[i] * i % p

    def ncr(self, n: int, r: int) -> int:
        if r < 0 or r > n:
            return 0
        return self.fact[n] * self.inv_fact[r] % self.p * self.inv_fact[n - r] % self.p


# ------------------------------------------------------------
# 5. Miller–Rabin: checking whether a number too big to sieve is prime
# ------------------------------------------------------------
def is_prime(n: int) -> bool:
    """With the first 12 primes as bases, the answer is always correct for every n < 2^64.

    There's no randomness and no chance of error in that range.
    """
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n < 2:
        return False
    for p in bases:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:               # write n - 1 as d × 2^s with d odd
        d //= 2
        s += 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):      # keep squaring and see whether you hit n - 1
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False            # this base proves n is definitely composite
    return True


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import random


def _self_test() -> None:
    assert lcm(4, 6) == 12 and lcm(0, 5) == 0 and power_mod(2, 10, 1000) == 24
    assert mod_inverse(3, 7) == 5 and Combinatorics(10).ncr(10, 3) == 120
    try:
        mod_inverse(4, 8)
        raise AssertionError("4 has no inverse modulo 8, so this should have raised ValueError")
    except ValueError:
        pass
    # 2^61 - 1 and "the largest prime below 2^64" are both prime. These are not: the Carmichael
    # number 561 (a composite that fools the simple Fermat test), strong pseudoprimes that fool
    # the first few bases, and a product of two big primes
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
        big = rng.randint(1, limit * limit)     # trial division by primes <= limit works up to limit squared
        assert is_prime(big) == (big >= 2 and all(big % p for p in primes if p * p <= big))
        p, q = rng.choice(primes), rng.choice(primes)
        assert not is_prime(p * q) and not is_prime(p * (2 ** 61 - 1))


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
