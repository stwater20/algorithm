# %% [markdown]
# # Appendix C: Counting and Probability
#
# Companion article on the website: [Counting and Probability](https://algorithm.sectools.tw/en/math/counting-and-probability/)
#
# 1. Let's count: permutations, combinations and `itertools`
# 2. Write `binomial` yourself: compute C(n, k) with Pascal's triangle
# 3. Write `posterior` yourself: Bayes' theorem (the scam-text detector)
# 4. Write `binomial_distribution` yourself: the binomial distribution, its expectation and variance
# 5. Challenge: counting paths on a grid (the LeetCode 62 pattern)
# 6. Small experiment: how long the geometric distribution makes you wait, and how loose the tail bounds are

# %% [include] _check.py

# %% [markdown]
# ## 1. Let's count
#
# Python's `itertools` can actually list every permutation and combination, which makes it great for checking formulas.
#
# - Permutations: n different items can be lined up in n! ways; lining up only k of them can be done in n!/(n − k)! ways.
# - Combinations: if you only care which items you picked, not their order, there are C(n, k) = n! / (k!(n − k)!) ways.
# - Each item is either "in or out," so there are 2ⁿ subsets in all.

# %%
import itertools
import math
import random
from fractions import Fraction

items = ["apple", "banana", "guava", "mango"]
print("4 fruits in a row:", len(list(itertools.permutations(items))), "ways, 4! =", math.factorial(4))
print("Pick 2 and put them in order:", len(list(itertools.permutations(items, 2))), "ways, 4!/2! =", math.factorial(4) // math.factorial(2))
print("Pick 2 for a box (order doesn't matter):", len(list(itertools.combinations(items, 2))), "ways, C(4, 2) =", math.comb(4, 2))
print("Each one in or out:", sum(1 for k in range(5) for _ in itertools.combinations(items, k)), "subsets, 2⁴ =", 2 ** 4)
print("The first few ways to pick 2:", list(itertools.combinations(items, 2))[:3], "…")

# %% [markdown]
# ## 2. Compute C(n, k) with Pascal's triangle
#
# C(n, k) = C(n − 1, k − 1) + C(n − 1, k): focus on the nth item. If you pick it, you still need k − 1 from the other n − 1; if you don't, you need k from the other n − 1.
# At the ends, C(n, 0) = C(n, n) = 1.
#
# Build the triangle one row at a time up to row n, and return C(n, k). Return 0 when k < 0 or k > n. Don't use `math.comb`, and don't use factorials.

# %% site
def binomial(n, k):
    """Compute C(n, k) (n ≥ 0) with the Pascal's triangle rule. Return 0 when k is outside 0 to n."""
    ### BEGIN SOLUTION
    if k < 0 or k > n:
        return 0
    row = [1]                                   # row 0
    for _ in range(n):
        row = [1] + [row[j - 1] + row[j] for j in range(1, len(row))] + [1]
    return row[k]
    ### END SOLUTION

# %%
check(binomial, [((0, 0), 1), ((5, 0), 1), ((5, 5), 1), ((5, 2), 10), ((6, 3), 20), ((3, 4), 0), ((3, -1), 0), ((52, 5), 2598960)])
check(binomial, random_cases(lambda rng: (rng.randint(0, 12), rng.randint(-1, 13)),
                             lambda n, k: len(list(itertools.combinations(range(n), k))) if 0 <= k <= n else 0))

# %%
try:
    for n in range(8):
        print(f"Row {n}:", " ".join(f"{binomial(n, k):>3}" for k in range(n + 1)), f"   sum {sum(binomial(n, k) for k in range(n + 1))} = 2^{n}")
except NotImplementedError:
    print("✏️ Finish binomial above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Bayes' theorem: is a flagged message really a scam?
#
# Here's a scam-text detector:
#
# - Of all messages, a share `prior` are scams (say, 2%).
# - It flags a scam message with probability `sens` (the detection rate, say, 95%).
# - It wrongly flags a normal message with probability `fpr` (the false-alarm rate, say, 5%).
#
# A message has just been flagged. What is the probability P(scam | flagged) that it really is a scam?
#
# Bayes' theorem: P(scam | flagged) = P(scam and flagged) / P(flagged), where P(flagged) = P(scam and flagged) + P(normal and flagged).
# The inputs are all `Fraction`s; please return an exact `Fraction`.

# %% site
def posterior(prior, sens, fpr):
    """Return P(scam | flagged). prior, sens and fpr are Fractions between 0 and 1."""
    ### BEGIN SOLUTION
    flagged_bad = prior * sens                  # a scam, and flagged
    flagged_good = (1 - prior) * fpr            # normal, but flagged
    return flagged_bad / (flagged_bad + flagged_good)
    ### END SOLUTION

# %%
def posterior_by_counting(prior, sens, fpr):
    """No formula: build a D × D "small town" and count it cell by cell. prior, sens and fpr all have denominator D."""
    D = 20
    a, s, f = prior * D, sens * D, fpr * D
    flagged = flagged_bad = 0
    for i in range(D):                          # row i: the rows with i < a are scams
        for j in range(D):                      # column j: decides whether it gets flagged
            bad = i < a
            hit = (j < s) if bad else (j < f)
            flagged += hit
            flagged_bad += hit and bad
    return Fraction(flagged_bad, flagged)


F = Fraction
check(posterior, [
    ((F(1, 50), F(19, 20), F(1, 20)), F(19, 68)),
    ((F(1, 2), F(1, 2), F(1, 2)), F(1, 2)),
    ((F(1, 10), F(1), F(0)), F(1)),
    ((F(1, 100), F(9, 10), F(1, 10)), F(1, 12)),
])
check(posterior, random_cases(lambda rng: (F(rng.randint(1, 19), 20), F(rng.randint(1, 20), 20), F(rng.randint(0, 19), 20)), posterior_by_counting))

# %%
try:
    p = posterior(F(2, 100), F(95, 100), F(5, 100))
    print(f"2% scams, 95% detection rate, 5% false-alarm rate: only {float(p):.1%} of flagged messages are really scams")
    p2 = posterior(p, F(95, 100), F(5, 100))
    print(f"The same message goes to a second, independent detector and gets flagged again: now it's {float(p2):.1%}")
except NotImplementedError:
    print("✏️ Finish posterior above first, then come back and run this cell.")

# %% [markdown]
# The second calculation uses the first result as the new `prior`. That's what "updating your beliefs with new evidence" means.
#
# ## 4. The binomial distribution
#
# Make n tries, each succeeding with probability p (independently). The number of successes X has the distribution P(X = k) = C(n, k) pᵏ (1 − p)ⁿ⁻ᵏ.
# Return a list of length n + 1 whose kth entry is P(X = k) (a Fraction). You may use the `binomial` you wrote, or `math.comb`.

# %%
def binomial_distribution(n, p):
    """Return [P(X = 0), P(X = 1), …, P(X = n)], where X is the number of successes in n independent tries, each succeeding with probability p."""
    ### BEGIN SOLUTION
    return [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]
    ### END SOLUTION

# %%
def distribution_by_enumeration(n, p):
    """List all 2ⁿ outcomes and add them up one by one."""
    dist = [Fraction(0)] * (n + 1)
    for outcome in itertools.product([0, 1], repeat=n):
        k = sum(outcome)
        dist[k] += p ** k * (1 - p) ** (n - k)
    return dist


check(binomial_distribution, [((0, F(1, 3)), [F(1)]), ((1, F(1, 4)), [F(3, 4), F(1, 4)]), ((2, F(1, 2)), [F(1, 4), F(1, 2), F(1, 4)])])
check(binomial_distribution, random_cases(lambda rng: (rng.randint(0, 10), F(rng.randint(0, 6), 6)), distribution_by_enumeration, count=80))

# %%
try:
    n, p = 10, F(3, 10)
    dist = binomial_distribution(n, p)
    mean = sum(k * q for k, q in enumerate(dist))
    var = sum((k - mean) ** 2 * q for k, q in enumerate(dist))
    print(f"n = {n}, p = {p}: total probability = {sum(dist)}, E[X] = {mean} (np = {n * p}), Var[X] = {var} (np(1 − p) = {n * p * (1 - p)})")
except NotImplementedError:
    print("✏️ Finish binomial_distribution above first, then come back and run this cell.")

# %% [markdown]
# The expectation comes out to exactly np: split X into n indicator random variables, "1 if try i succeeds," each with expectation p, and they add up to np.
# The variance is np(1 − p): each try has variance p(1 − p), and for **independent** random variables, variances add up directly too.
#
# ## 5. Challenge: counting paths on a grid
#
# On a grid with m rows and n columns, you walk from the top-left corner to the bottom-right corner, and each step goes either right or down. How many routes are there?
#
# Every route is (m − 1) "down" steps and (n − 1) "right" steps arranged in a row; once you decide which steps are "down," the route is fixed.
# So the answer is C(m + n − 2, m − 1). Write an O(m + n) solution using combinations.
#
# This is the same kind of problem as LeetCode [62. Unique Paths](https://leetcode.com/problems/unique-paths/). (It can also be solved with dynamic programming, which you'll meet again in Chapter 14.)

# %%
def unique_paths(m, n):
    """The number of routes on an m × n grid from the top left to the bottom right, moving only right or down."""
    ### BEGIN SOLUTION
    return math.comb(m + n - 2, m - 1)
    ### END SOLUTION

# %%
def paths_by_dp(m, n):
    """Dynamic programming: the routes to each cell = the cell above + the cell to the left."""
    row = [1] * n
    for _ in range(1, m):
        for j in range(1, n):
            row[j] += row[j - 1]
    return row[-1]


check(unique_paths, [((1, 1), 1), ((1, 7), 1), ((2, 2), 2), ((3, 7), 28), ((3, 3), 6)])
check(unique_paths, random_cases(lambda rng: (rng.randint(1, 15), rng.randint(1, 15)), paths_by_dp))

# %% [markdown]
# ## 6. Small experiment: the geometric distribution and the tail
#
# **How long do you wait?** If each try succeeds with probability p, how many tries until the first success? That's the geometric distribution, and its expectation is 1/p. For example, rolling a die until you get a 6 takes 6 rolls on average.
#
# **How small is the tail?** Flip a fair coin 100 times: what's the probability of at least 70 heads? We'll put the true probability side by side with the bounds you get from the mean alone (Markov)
# and from the mean plus the variance (Chebyshev).

# %%
rng = random.Random(2026)
for p in [F(1, 2), F(1, 6), F(1, 20)]:
    trials = []
    for _ in range(20000):
        tries = 1
        while rng.random() >= p:
            tries += 1
        trials.append(tries)
    print(f"Success probability {str(p):>4}: {sum(trials) / len(trials):6.2f} tries on average (theory: 1/p = {float(1 / p):.0f}), at most {max(trials)} tries")

n, t = 100, 70
exact = sum(math.comb(n, k) for k in range(t, n + 1)) / 2 ** n
mu, var = n / 2, n / 4
print(f"\nFlip a fair coin {n} times, at least {t} heads:")
print(f"   True probability              {exact:.8f}")
print(f"   Markov bound μ/t              {mu / t:.8f}")
print(f"   Chebyshev bound σ²/(t − μ)²   {var / (t - mu) ** 2:.8f}")

# %% [markdown]
# Both bounds are correct (the true probability is smaller than each), but their tightness is very different: Markov knows only the mean, while Chebyshev also knows the variance, so it's much tighter.
# Finer tools (such as Chernoff bounds) use even more information and get exponentially small numbers, which makes them very handy for analyzing randomized algorithms.
#
# ## What's next
#
# - Related article on the website: [Probabilistic Analysis](https://algorithm.sectools.tw/en/basics/probabilistic-analysis/) (indicator random variables, the birthday problem, reservoir sampling)
# - The next notebook is `appD-matrices.ipynb`: basic operations on matrices and their properties.
