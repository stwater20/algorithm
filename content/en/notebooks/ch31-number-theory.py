# %% [markdown]
# # Number-Theoretic Algorithms
#
# Companion article: [Number-Theoretic Algorithms](https://algorithm.sectools.tw/en/topics/number-theory/)
#
# 1. Watch the Euclidean algorithm shrink the problem one step at a time
# 2. Write `extended_gcd` yourself: the extended Euclidean algorithm, which also gives modular inverses
# 3. Write `mod_pow` yourself: exponentiation by repeated squaring (the idea behind UVa 374)
# 4. Write `crt` yourself: the Chinese remainder theorem
# 5. Challenge: count primes with the sieve of Eratosthenes (LeetCode 204, and the idea behind UVa 10235)
# 6. Small experiments: Fibonacci numbers make Euclid work hardest, the Miller–Rabin primality test, and a toy RSA

# %% [include] _check.py

# %% [markdown]
# ## 1. What the Euclidean algorithm does
#
# "Divide the bigger number by the smaller one, then replace the bigger one with the remainder," and keep going until the remainder is 0.
# The last divisor that was not 0 is the greatest common divisor.
# Each line swaps the problem for a smaller one that has the same answer.

# %%
def gcd_trace(a, b):
    print(f"Find gcd({a}, {b})")
    while b:
        q, r = divmod(a, b)
        print(f"  {a} = {q} × {b} + {r}  →  now find gcd({b}, {r})")
        a, b = b, r
    print(f"  The remainder is 0, so the answer is {a}")
    return a


gcd_trace(1428, 390)

# %% [markdown]
# ## 2. The extended Euclidean algorithm
#
# Besides d = gcd(a, b), we also want two integers x and y with `a * x + b * y == d`.
#
# The recursive idea: suppose we already know `b * x1 + (a % b) * y1 == d`. Since `a % b == a - (a // b) * b`, substitute and rearrange,
# and you get `a * y1 + b * (x1 - (a // b) * y1) == d`. At the very bottom, when b = 0, `a * 1 + 0 * 0 == a`, so just return `(a, 1, 0)`.
#
# Write `extended_gcd(a, b)` so that it returns `(d, x, y)`. Both a and b are non-negative integers.

# %% site
def extended_gcd(a, b):
    """Return (d, x, y) where d = gcd(a, b) and a * x + b * y == d."""
    ### BEGIN SOLUTION
    if b == 0:
        return a, 1, 0                      # a·1 + 0·0 = a
    d, x1, y1 = extended_gcd(b, a % b)     # b·x1 + (a mod b)·y1 = d
    return d, y1, x1 - (a // b) * y1        # substitute a mod b = a − ⌊a/b⌋·b and rearrange
    ### END SOLUTION


def mod_inverse(a, n):
    """Return the multiplicative inverse of a modulo n (between 0 and n − 1), or None if it does not exist."""
    d, x, _ = extended_gcd(a % n, n)
    return x % n if d == 1 else None

# %% [markdown]
# There is more than one valid pair x, y, so the tests don't ask for particular numbers. They check two things instead: d really is the greatest common divisor, and `a * x + b * y == d`.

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
# ## 3. Exponentiation by repeated squaring
#
# To find the remainder of a to the power e divided by n, don't actually multiply e − 1 times. Write e in binary and look at it from the lowest bit up:
# keep a `base` that starts at a and gets squared after each bit (a, a², a⁴, a⁸, ...). Whenever a bit is 1, multiply the current `base` into the answer.
# Take mod n at every step, and the numbers never get too big.
#
# Write `mod_pow(a, e, n)`. Please don't just call the built-in `pow(a, e, n)` (the tests use it to check your answers). n ≥ 1.

# %% site
def mod_pow(a, e, n):
    """Return a to the power e, mod n (e ≥ 0, n ≥ 1), using only O(log e) multiplications."""
    ### BEGIN SOLUTION
    result = 1 % n                  # when n = 1, every number leaves remainder 0
    base = a % n
    while e > 0:
        if e & 1:                   # this bit is 1: multiply the current base into the answer
            result = result * base % n
        base = base * base % n      # base runs through a, a², a⁴, a⁸, ...
        e >>= 1
    return result
    ### END SOLUTION

# %%
check(mod_pow, [((2, 10, 1000), 24), ((7, 0, 13), 1), ((0, 0, 7), 1), ((5, 3, 1), 0), ((3, 200, 13), pow(3, 200, 13)),
                ((2147483647, 2147483647, 46337), pow(2147483647, 2147483647, 46337))])
check(mod_pow, random_cases(lambda rng: (rng.randint(0, 10**9), rng.randint(0, 10**9), rng.randint(1, 10**9)), pow))

# %% [markdown]
# This is exactly the heart of the judge problem [UVa 374 Big Mod](https://onlinejudge.org/external/3/374.pdf): the base and exponent can be over two billion,
# so multiplying one factor at a time is hopeless, while repeated squaring needs only about thirty steps.
# A full solution is [here](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva374_big_mod.py).
#
# ## 4. The Chinese remainder theorem
#
# "A number leaves 2 when divided by 3, 3 when divided by 5, and 2 when divided by 7. What is it?" When the moduli are pairwise relatively prime, there is exactly one answer between 0 and 3 × 5 × 7 − 1.
#
# How to build it: for each modulus mᵢ, let Mᵢ = M / mᵢ (the product of the other moduli), then find the inverse tᵢ of Mᵢ modulo mᵢ.
# The term rᵢ · Mᵢ · tᵢ "leaves rᵢ when divided by mᵢ, and 0 when divided by any other modulus." Add all the terms and take mod M, and that's the answer.
#
# Write `crt(remainders, moduli)` so that it returns `(x, M)`: x is the answer with 0 ≤ x < M, and M is the product of all the moduli.
# You can use `mod_inverse` from above (so finish `extended_gcd` in section 2 first).

# %%
def crt(remainders, moduli):
    """moduli are pairwise relatively prime. Return (x, M), where x % moduli[i] == remainders[i] for every i and 0 <= x < M."""
    ### BEGIN SOLUTION
    M = 1
    for m in moduli:
        M *= m
    x = 0
    for r, m in zip(remainders, moduli):
        Mi = M // m                     # product of the other moduli: leaves 0 when divided by any of them
        ti = mod_inverse(Mi, m)         # makes Mi·ti leave remainder 1 when divided by m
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
# ## 5. Challenge: the sieve of Eratosthenes
#
# Problems often ask you whether *many* numbers are prime. Trial division one number at a time is too slow; it's better to work out the answers for 0 to n all at once.
# Set up a row of "is it prime?" boxes. Starting at 2, every number p that hasn't been crossed out yet is prime, and then you cross out p², p² + p, p² + 2p, and so on.
# (Multiples smaller than p² were already crossed out by smaller primes.)
#
# Write `count_primes(n)`: return how many primes are **less than** n. This is LeetCode
# [204. Count Primes](https://leetcode.com/problems/count-primes/). The judge problem [UVa 10235 Simply Emirp](https://onlinejudge.org/external/102/10235.pdf)
# also starts by sieving a table of primes, then checks whether a number "is still prime when written backwards." n can be as large as five million, so aim to finish in a few seconds.

# %%
def count_primes(n):
    """Return the number of primes less than n."""
    ### BEGIN SOLUTION
    if n < 3:
        return 0
    is_prime = bytearray([1]) * n         # is_prime[k] tells whether k is prime
    is_prime[0] = is_prime[1] = 0
    p = 2
    while p * p < n:
        if is_prime[p]:
            # starting at p², cross out every p-th box (one slice does it all, much faster than a loop)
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
    print(f"There are {result:,} primes below five million; that took {(time.perf_counter() - start) * 1000:.0f} ms")
except NotImplementedError:
    print("✏️ Finish count_primes above first, then come back and run this cell.")

# %% [markdown]
# ## 6. Small experiments
#
# ### 6.1 Fibonacci numbers make Euclid work hardest
#
# For two consecutive Fibonacci numbers, every quotient is 1, so the problem shrinks as slowly as possible. Even so, the number of steps only grows with the number of *digits*.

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
    print(f"F({k + 1}) = {a:>12,}: consecutive Fibonacci numbers take {euclid_steps(a, b):>2} steps; 2000 random pairs of the same size take at most {worst_random:>2}")

# %% [markdown]
# ### 6.2 The Miller–Rabin primality test
#
# To decide whether a number with a hundred digits is prime, trial division is completely out of the question. Miller–Rabin uses a "stronger version" of Fermat's little theorem:
# write n − 1 as 2ˢ · d (with d odd), pick a base a, and look at the sequence a to the power d, 2d, 4d, ... (all mod n).
# If n is prime, the sequence either starts at 1, or hits n − 1 right before it becomes 1. If that ever fails, n is **definitely** composite.
#
# Below we use the first 12 primes as bases. For n below 3.3 × 10²⁴, this set of bases is guaranteed never to be wrong; for larger numbers you would use random bases instead, which makes the chance of error extremely small.

# %% site
def is_probable_prime(n):
    """Miller–Rabin primality test. The answer is guaranteed correct when n < 3.3 × 10²⁴."""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:                   # n − 1 = 2^s · d, with d odd
        d //= 2
        s += 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue                    # this base found nothing wrong
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False                # n − 1 never showed up: n must be composite
    return True

# %%
small_primes = {k for k in range(2, 20000) if all(k % d for d in range(2, math.isqrt(k) + 1))}
agree = all(is_probable_prime(k) == (k in small_primes) for k in range(20000))
print("Compared with trial division for 0 to 19999:", "all match ✓" if agree else "some answers differ")
for n in [561, 1105, 2**61 - 1, 2**89 - 1, 2**89 + 1, 10**18 + 9]:
    print(f"{n:>30,} {'is prime' if is_probable_prime(n) else 'is composite'}")

# %% [markdown]
# 561 and 1105 are "Carmichael numbers": they are composite, yet they fool the plain Fermat test. Miller–Rabin sees through them right away.
#
# ### 6.3 A toy RSA
#
# Use the `mod_inverse` and `mod_pow` you wrote to make a key pair by hand. The primes here are tiny, just so the process is easy to follow.
# Real systems use primes thousands of bits long and add random padding before encrypting, so please don't use this code to protect real secrets.

# %%
try:
    p, q, e = 1009, 2003, 17
    n, phi = p * q, (p - 1) * (q - 1)
    d = mod_inverse(e, phi)
    print(f"Public key (e, n) = ({e}, {n}), private key d = {d}; check: e × d mod φ = {e * d % phi}")
    for m in [42, 2024, 1234567]:
        c = mod_pow(m, e, n)
        back = mod_pow(c, d, n)
        print(f"  plaintext {m:>8} → ciphertext {c:>8} → decrypted {back:>8} {'✓' if back == m else '✗'}")
except NotImplementedError:
    print("✏️ Finish extended_gcd and mod_pow above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - Judge problems: [solution to UVa 374 Big Mod](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva374_big_mod.py), [solution to UVa 10235 Simply Emirp](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10235_simply_emirp.py)
# - LeetCode: [204. Count Primes](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0204_count_primes.py)
# - The next notebook is `ch32-string-matching.ipynb`: quickly finding a short pattern inside a long text.
