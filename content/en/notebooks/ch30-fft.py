# %% [markdown]
# # Polynomials and the Fast Fourier Transform (FFT)
#
# Companion article: [Polynomials and the Fast Fourier Transform](https://algorithm.sectools.tw/en/topics/fft/)
#
# 1. First write the O(n²) "reference answers": multiplying by expanding, and the DFT straight from its definition
# 2. Write the recursive `fft` yourself (and get the inverse transform along the way)
# 3. Write `poly_multiply` yourself: coefficients → point values → multiply → coefficients
# 4. Write the iterative `fft_iterative` yourself: the bit-reversal permutation and butterfly operations
# 5. Challenge: multiply two very long integer strings with the FFT (the LeetCode 43 pattern)
# 6. Small experiments: how much faster is it, really? How large is the floating-point error?

# %% [include] _check.py

# %% [markdown]
# ## 1. First, the O(n²) reference answers
#
# In this notebook, a polynomial is always a "list of coefficients": `a[j]` is the coefficient of x to the j-th power, so `[2, 1]` stands for 2 + x.
#
# Before writing the fast algorithm, we prepare a few slow tools whose correctness you can see at a glance; we'll use them to check your FFT:
#
# - `poly_mul_naive(a, b)`: multiply every term out and add them up, O(n²).
# - `dft_naive(a)`: compute y_k = a_0 + a_1·ωᵏ + a_2·ω²ᵏ + … straight from the definition, where ω = e^(2πi/n); also O(n²).
# - `same_complex(got, expected)`: floating-point numbers carry a tiny bit of error, so you can't compare them with `==`; instead, "a difference under 1e-6 counts as equal."
#   If they're the same it returns `True`; if not, it returns a short explanation, so `check()` can tell you which position went wrong.
#
# A small tip: in Python, `2j` is "the imaginary number 2i," and `1j` is i. We'll avoid naming loop variables `j` so the two don't get mixed up.

# %%
import cmath
import math
import time


def poly_mul_naive(a, b):
    """Expand directly: every term of a times every term of b, O(len(a) · len(b))."""
    result = [0] * (len(a) + len(b) - 1)
    for s, x in enumerate(a):
        for t, y in enumerate(b):
            result[s + t] += x * y
    return result


def dft_naive(a, invert=False):
    """The DFT straight from the definition, O(n²). With invert=True it uses ω's reciprocal e^(−2πi/n), and doesn't divide by n yet."""
    n = len(a)
    sign = -1 if invert else 1
    return [sum(a[t] * cmath.exp(sign * 2j * cmath.pi * t * k / n) for t in range(n)) for k in range(n)]


def same_complex(got, expected, eps=1e-6):
    """Whether two lists of complex numbers agree to within eps. Returns True if so, otherwise a short explanation."""
    got, expected = list(got), list(expected)
    if len(got) != len(expected):
        return f"wrong length: got {len(got)} values, should be {len(expected)}"
    for k, (g, e) in enumerate(zip(got, expected)):
        if abs(complex(g) - complex(e)) > eps:
            return f"position {k} got {fmt(complex(g))}, should be {fmt(complex(e))}"
    return True


def fmt(z, digits=3):
    """Print a complex number more readably: drop tiny errors and −0."""
    re = round(z.real, digits) + 0.0
    im = round(z.imag, digits) + 0.0
    if im == 0:
        return f"{re:g}"
    imag = "i" if abs(im) == 1 else f"{abs(im):g}i"
    if re == 0:
        return ("-" if im < 0 else "") + imag
    return f"{re:g}{'-' if im < 0 else '+'}{imag}"


print("Coefficients of (2 + x)(1 + 3x):", poly_mul_naive([2, 1], [1, 3]))
print("Values of 2 + x at 1, i, −1, −i:", [fmt(z) for z in dft_naive([2, 1, 0, 0])])
print("Values of 1 + 3x at 1, i, −1, −i:", [fmt(z) for z in dft_naive([1, 3, 0, 0])])
print("The two lists of values multiplied:", [fmt(p * q) for p, q in zip(dft_naive([2, 1, 0, 0]), dft_naive([1, 3, 0, 0]))])

# %% [markdown]
# The last line is the product 2 + 7x + 3x² at the same four points: you get it just by multiplying the two lists of point values "pair by pair," with no expanding at all.
# The task from here on is to make both trips, "coefficients → point values" and "point values → coefficients," fast.
#
# ## 2. The recursive FFT
#
# Split the coefficients into even and odd terms: A(x) = A_even(x²) + x · A_odd(x²).
# Because the n n-th roots of unity, once squared, are exactly the n/2 (n/2)-th roots of unity (the halving lemma):
#
# 1. Recursively compute `even = fft(a[0::2])` and `odd = fft(a[1::2])`, each at only n/2 points.
# 2. For k = 0, 1, …, n/2 − 1, let t = ωᵏ · odd[k]; then y[k] = even[k] + t and y[k + n/2] = even[k] − t.
#
# With `invert=True`, replace ω with its reciprocal e^(−2πi/n) and leave everything else the same. That's what the inverse transform needs (followed by dividing by n).
# The recursion bottoms out at n = 1: a polynomial with only a constant term has that constant as its value everywhere.

# %% site
def fft(a, invert=False):
    """Recursive FFT; len(a) must be a power of 2.
    invert=False: return a's values at ω⁰, ω¹, …, ωⁿ⁻¹, where ω = e^(2πi/n).
    invert=True : use e^(−2πi/n) instead of ω (for the inverse transform; not yet divided by n)."""
    n = len(a)
    ### BEGIN SOLUTION
    if n == 1:
        return [complex(a[0])]                  # only a constant term: its value is itself everywhere
    even = fft(a[0::2], invert)                 # the polynomial of even-position coefficients, at n/2 points
    odd = fft(a[1::2], invert)                  # the polynomial of odd-position coefficients, at n/2 points
    sign = -1 if invert else 1
    y = [0j] * n
    for k in range(n // 2):
        w = cmath.exp(sign * 2j * cmath.pi * k / n)   # twiddle factor ωᵏ
        t = w * odd[k]
        y[k] = even[k] + t                      # A(ωᵏ)
        y[k + n // 2] = even[k] - t             # A(ωᵏ⁺ⁿᐟ²) = A(−ωᵏ)
    return y
    ### END SOLUTION

# %%
def inverse_fft(y):
    """The inverse transform: run the FFT again with ω's reciprocal, then divide each value by n."""
    n = len(y)
    return [v / n for v in fft(y, invert=True)]


def fft_matches_definition(a):
    return same_complex(fft(a), dft_naive(a))


def inverse_brings_back(a):
    return same_complex(inverse_fft(fft(a)), a)


power_of_two_list = lambda rng: ([rng.randint(-9, 9) for _ in range(2 ** rng.randint(0, 6))],)

check(lambda a, want: same_complex(fft(a), want), [
    (([5], [5]), True),                                   # n = 1: a constant polynomial
    (([2, 1], [3, 1]), True),                             # 2 + x at 1 and −1
    (([2, 1, 0, 0], [3, 2 + 1j, 1, 2 - 1j]), True),        # the example from the article
    (([1, 1, 1, 1], [4, 0, 0, 0]), True),                 # summation lemma: every other position cancels to 0
    (([1, 0, 0, 0, 0, 0, 0, 0], [1] * 8), True),          # just the constant 1: every value is 1
], name="fft")
check(fft_matches_definition, random_cases(power_of_two_list, lambda a: True), name="fft")
check(lambda y: same_complex(fft(y, invert=True), dft_naive(y, invert=True)),
      random_cases(power_of_two_list, lambda y: True, seed=30), name="fft(invert=True)")
check(inverse_brings_back, random_cases(power_of_two_list, lambda a: True, seed=31), name="inverse_fft(fft(a))")

# %% [markdown]
# ## 3. Polynomial multiplication with the FFT
#
# Three steps:
#
# 1. The product has `len(a) + len(b) − 1` coefficients, so you need at least that many points; round up to a power of 2 and call it n. Pad both lists with zeros at the end to length n.
# 2. Run `fft` on each, and multiply the two lists of point values pair by pair.
# 3. Turn them back into coefficients with `inverse_fft`. The inputs are integers, so the answer must be integers too: use `round` at the end to remove floating-point error, and keep only the first `len(a) + len(b) − 1` values.

# %% site
def poly_multiply(a, b):
    """Multiply two polynomials with integer coefficients using the FFT; return an integer list of length len(a) + len(b) − 1."""
    ### BEGIN SOLUTION
    need = len(a) + len(b) - 1                  # how many coefficients the product has
    n = 1
    while n < need:                             # round up to a power of 2, with enough points
        n *= 2
    fa = fft(a + [0] * (n - len(a)))            # coefficients → point values
    fb = fft(b + [0] * (n - len(b)))
    fc = [x * y for x, y in zip(fa, fb)]        # multiply point values pair by pair, just O(n)
    c = inverse_fft(fc)                         # point values → coefficients
    return [round(v.real) for v in c[:need]]    # round to remove floating-point error
    ### END SOLUTION

# %%
check(poly_multiply, [
    (([2, 1], [1, 3]), [2, 7, 3]),                        # the example from the article
    (([5], [7]), [35]),                                   # two constants
    (([1, 1], [1, 1]), [1, 2, 1]),                        # (1 + x)²
    (([1, 2, 3], [0, 0, 1]), [0, 0, 1, 2, 3]),            # times x²: the coefficients shift two places right
    (([3, -1, 0, 2], [-2, 4]), [-6, 14, -4, -4, 8]),       # negatives and zeros
    (([1, 0, 0, 0, 0], [0]), [0, 0, 0, 0, 0]),            # times 0
])
check(poly_multiply, random_cases(
    lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 40))],
                 [rng.randint(-20, 20) for _ in range(rng.randint(1, 40))]),
    poly_mul_naive,
))

# %% [markdown]
# ## 4. The iterative FFT: bit reversal and butterflies
#
# The recursive version has to slice out new lists at every level. Looking at the leaves of the recursion tree, you'll find the coefficients end up in the order you get by "writing the index in binary and reading it backward":
# for n = 8 that's a₀, a₄, a₂, a₆, a₁, a₅, a₃, a₇. So we can:
#
# 1. `bit_reverse_permutation(a)`: first arrange the coefficients in this order (position i holds a[rev(i)]).
# 2. Working bottom up, with block lengths m = 2, 4, 8, …, n, do butterfly operations one level at a time: for each block start k of length m and each j < m/2,
#    let t = ω_mʲ · A[k + j + m/2] and u = A[k + j], then change the two entries to u + t and u − t.
#
# The "butterfly network" visualization on the website is exactly what this code looks like for n = 8.

# %% site
def bit_reverse_permutation(a):
    """Return a new list where position i holds a[rev(i)], and rev(i) is i's binary digits read backward. len(a) is a power of 2."""
    n = len(a)
    bits = n.bit_length() - 1                   # n = 2^bits
    ### BEGIN SOLUTION
    result = [None] * n
    for i in range(n):
        rev = 0
        for b in range(bits):
            if (i >> b) & 1:                    # if bit b of i is 1
                rev |= 1 << (bits - 1 - b)      # put it in the mirrored position
        result[i] = a[rev]
    return result
    ### END SOLUTION


def fft_iterative(a, invert=False):
    """Iterative FFT: do the bit-reversal permutation first, then butterfly operations level by level, bottom up. Same result as fft(a, invert)."""
    n = len(a)
    ### BEGIN SOLUTION
    A = [complex(v) for v in bit_reverse_permutation(a)]
    sign = -1 if invert else 1
    m = 2
    while m <= n:                               # this level builds DFTs of length m
        half = m // 2
        for k in range(0, n, m):                # start of each block
            for j in range(half):
                w = cmath.exp(sign * 2j * cmath.pi * j / m)
                t = w * A[k + j + half]         # twiddle factor × the bottom value
                u = A[k + j]
                A[k + j], A[k + j + half] = u + t, u - t   # one butterfly operation
        m *= 2
    return A
    ### END SOLUTION

# %%
def reverse_by_string(a):
    """A brute-force version for comparison: turn the index into a binary string, reverse it, and turn it back into a number."""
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
# ## 5. Challenge: multiplying two very long integer strings
#
# This is the pattern of LeetCode [43. Multiply Strings](https://leetcode.com/problems/multiply-strings/): you're given two nonnegative integers as strings,
# you're not allowed to convert them straight to integers, and you return their product as a string.
#
# A decimal integer is really a polynomial with x = 10 plugged in: 4321 = 1 + 2·10 + 3·10² + 4·10³.
# So split the number "backward" into coefficients (ones digit first), multiply with your `poly_multiply`, then handle the carries from the lowest digit up.
#
# Tips:
# - After multiplying, each digit may be far bigger than 9 (for example, the coefficients for 99 × 99 are [81, 162, 81]), so you must carry.
# - 0 times anything is `"0"`; don't leave leading zeros like `"0000"`.
# - When the numbers are extremely long (say, millions of digits), floating-point error can make `round` go wrong; in practice people bundle every 3 to 4 digits into one coefficient, or switch to the number-theoretic transform (NTT). The lengths here won't run into that problem.

# %%
def multiply_strings(x, y):
    """x and y are strings of digits (with no extra leading zeros). Return x × y as a decimal string."""
    ### BEGIN SOLUTION
    a = [int(ch) for ch in reversed(x)]         # ones digit first: a[j] is the coefficient of 10 to the j-th power
    b = [int(ch) for ch in reversed(y)]
    c = poly_multiply(a, b)                     # no carrying yet, so digits may exceed 9
    digits, carry = [], 0
    for v in c:
        carry += v
        digits.append(carry % 10)
        carry //= 10
    while carry:
        digits.append(carry % 10)
        carry //= 10
    while len(digits) > 1 and digits[-1] == 0:  # strip leading zeros, e.g. for 0 × 123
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
# ## 6. Small experiments: how much faster? How large is the error?
#
# The first experiment compares the running time of the two kinds of polynomial multiplication. Each time the number of coefficients doubles, the O(n²) time roughly quadruples, while the FFT's only a bit more than doubles.
# For small sizes, expanding directly is actually faster (the FFT has a larger constant factor); the larger the size, the clearer the FFT's advantage.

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
        print(f"{size:>5} coefficients: expand directly {t_slow:7.3f} s, FFT {t_fast:7.3f} s, answers {'match' if slow == fast else 'DIFFER!'}")
except NotImplementedError:
    print("✏️ Finish fft and poly_multiply above first, then come back and run this cell.")

# %% [markdown]
# The second experiment looks at floating-point error. Split two long random integers into coefficients, multiply them with the FFT but "don't round yet,"
# and see how far the computed values are from the nearest integers. As long as that distance stays below 0.5, `round` rescues the correct answer.
# You'll see it slowly grow with the length, which is why, when handling truly huge integers, you have to choose the size of each coefficient carefully, or switch to the error-free number-theoretic transform.

# %%
def worst_rounding_gap(length, seed=7):
    """Multiply two random length-digit numbers with the FFT and return "the largest distance from the nearest integer"."""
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
        print(f"{length:>5} digits × {length:>5} digits: largest distance from an integer is about {worst_rounding_gap(length):.1e}")
except NotImplementedError:
    print("✏️ Finish fft_iterative above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - LeetCode: [a solution to 43. Multiply Strings](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0043_multiply_strings.py) (that solution uses long multiplication, and its comments are in Traditional Chinese; this notebook's FFT version is the fast route for very long numbers)
# - For more convolution practice, try "how many ways can you pick one number from each of two sets so they add up to s": write each set as a polynomial, and the coefficients of the product are the answers.
# - The next notebook is `ch31-number-theory.ipynb`: modular arithmetic, greatest common divisors and RSA. That modular arithmetic is also the tool behind "the FFT without floating-point error" (the number-theoretic transform).
