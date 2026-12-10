# %% [markdown]
# # Time Complexity: Count the Steps, Time the Code
#
# Companion article: [Characterizing Running Times: From Intuition to O, Ω and Θ](https://algorithm.sectools.tw/en/basics/big-o/)
#
# The article says that, rather than reaching for a stopwatch, we care more about "how the number of steps grows as the data grows." This notebook keeps you company while you check that for yourself in Python:
#
# 1. Count the steps
# 2. Actually time it
# 3. Draw the shape of the growth
# 4. Hands-on exercises
# 5. Check the witnesses c and n₀ with numbers
# 6. Rank the growth rates

# %% [include] _check.py

# %% [markdown]
# ## 1. Count the steps
#
# The three functions below all do something very simple, but we put a counter `steps` inside each one to record how many times "the innermost action" happens in total.

# %% site
def linear_steps(n):
    """Look at everything once, from start to finish: O(n)"""
    steps = 0
    for _ in range(n):
        steps += 1
    return steps


def quadratic_steps(n):
    """Everyone shakes hands with everyone: O(n²)"""
    steps = 0
    for _ in range(n):
        for _ in range(n):
            steps += 1
    return steps


def halving_steps(n):
    """Cut the range in half each time until only one is left: O(log n)"""
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps


for n in [10, 100, 1000]:
    print(f"n = {n:>4}: O(log n) took {halving_steps(n):>2} steps, "
          f"O(n) took {linear_steps(n):>4} steps, O(n²) took {quadratic_steps(n):>9,} steps")

# %% [markdown]
# When n grows 10 times bigger, O(n) also grows 10 times; O(n²) jumps 100 times in one go; but O(log n) takes only three or four more steps.
# That is what the article means by "the shape of the growth."
#
# ## 2. Actually time it
#
# Counting steps gives steady results, but we also want to see real times with our own eyes. `measure` runs the same thing a few times and keeps the fastest run, so it is less affected by how busy your computer happens to be.

# %%
import time


def measure(func, *args, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        func(*args)
        best = min(best, time.perf_counter() - start)
    return best


previous = None
for n in [400, 800, 1600]:
    t_linear = measure(linear_steps, n)
    t_quadratic = measure(quadratic_steps, n)
    line = f"n = {n:>4}: O(n) took {t_linear * 1000:6.3f} ms, O(n²) took {t_quadratic * 1000:7.1f} ms"
    if previous:
        line += f" (n doubled, and the O(n²) time grew about {t_quadratic / previous:.1f}×)"
    previous = t_quadratic
    print(line)

# %% [markdown]
# Every computer gives different millisecond numbers, and that is perfectly normal. What is worth noticing is the "multiplier": when n doubles, the O(n²) time grows about four times.
#
# ## 3. Draw the shape of the growth
#
# If you have `matplotlib` installed, the cell below draws the curves for a few common complexities. If not, that's fine too: it shows them as text instead.

# %%
import math

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

ns = list(range(1, 41))
curves = {
    "O(log n)": [math.log2(n) for n in ns],
    "O(n)": ns,
    "O(n log n)": [n * math.log2(n) for n in ns],
    "O(n²)": [n * n for n in ns],
}

if plt is None:
    print("matplotlib is not installed, so here it is as text. To see the chart, run: pip install matplotlib")
    for label, ys in curves.items():
        print(f"{label:>10}: about {ys[9]:>6,.0f} at n = 10, about {ys[39]:>6,.0f} at n = 40")
else:
    plt.figure(figsize=(7, 4))
    for label, ys in curves.items():
        plt.plot(ns, ys, label=label, linewidth=2)
    plt.ylim(0, 400)
    plt.xlabel("n")
    plt.ylabel("steps")
    plt.title("How the number of steps grows")
    plt.legend()
    plt.show()

# %% [markdown]
# ## 4. Hands-on exercises
#
# ### Exercise 1: everyone shakes hands
#
# There are `n` people, and every two of them shake hands once (each pair only once). Use two nested loops to count how many handshakes there are in total.
#
# Hint: if person `i` only shakes hands with the people after them in line, no handshake gets counted twice.

# %%
def count_handshakes(n):
    ### BEGIN SOLUTION
    steps = 0
    for i in range(n):
        for j in range(i + 1, n):
            steps += 1
    return steps
    ### END SOLUTION


check(count_handshakes, [((0,), 0), ((1,), 0), ((2,), 1), ((3,), 3), ((10,), 45), ((100,), 4950)])

# %% [markdown]
# Done? You may notice that the answer is exactly n(n − 1) / 2. It grows like O(n²), just as the article says.
#
# ### Exercise 2: how many doublings?
#
# Start from 1 and multiply by 2 each time. Work out the fewest multiplications needed for the number to become greater than or equal to `n`. This is really just log₂ n rounded up.

# %%
def doubling_steps(n):
    ### BEGIN SOLUTION
    steps, value = 0, 1
    while value < n:
        value *= 2
        steps += 1
    return steps
    ### END SOLUTION


check(doubling_steps, [((1,), 0), ((2,), 1), ((3,), 2), ((8,), 3), ((9,), 4), ((1000,), 10), ((10**6,), 20)])

# %% [markdown]
# ### Exercise 3: guess the complexity
#
# In each of the five snippets below, `n` is the amount of data. Pick the time complexity that fits each one best.
#
# **(a)**
# ```python
# total = 0
# for x in data:          # data has n numbers
#     total += x
# ```
#
# **(b)**
# ```python
# for i in range(n):
#     for j in range(10):
#         do_something()
# ```
#
# **(c)**
# ```python
# i = 1
# while i < n:
#     i = i * 3
# ```
#
# **(d)**
# ```python
# for i in range(n):
#     for j in range(i):
#         do_something()
# ```
#
# **(e)**
# ```python
# data.sort()             # Python's built-in sort
# ```

# %%
answers = {
    ### BEGIN SOLUTION
    "a": "O(n)",
    "b": "O(n)",
    "c": "O(log n)",
    "d": "O(n^2)",
    "e": "O(n log n)",
    ### END SOLUTION
    ### BEGIN EXERCISE
    "a": "",  # ✏️ fill in one of "O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)"
    "b": "",
    "c": "",
    "d": "",
    "e": "",
    ### END EXERCISE
}

# %%
import hashlib

# The answers are stored as hashes, so you won't see them by accident.
KEY = {
    "a": ("3963250267e2", "Each number is looked at only once."),
    "b": ("3963250267e2", "The inner loop always runs exactly 10 times, and 10 is a constant."),
    "c": ("ab7c4b4440c8", "i triples each time; think about how many multiplications it takes to pass n."),
    "d": ("5558f13adcff", "The inner loop runs 0 + 1 + 2 + … + (n − 1) times in total, which is about n² / 2."),
    "e": ("b5f4d7644887", "Python's built-in sort (Timsort) is in the same class as merge sort."),
}


def _digest(text):
    return hashlib.sha256(text.replace(" ", "").replace("²", "^2").lower().encode()).hexdigest()[:12]


correct = 0
for key, (digest, hint) in KEY.items():
    given = answers.get(key, "")
    if not given:
        print(f"✏️ ({key}) has no answer yet.")
    elif _digest(given) == digest:
        correct += 1
        print(f"✓ ({key}) Correct!")
    else:
        print(f"✗ ({key}) Think about it once more. Hint: {hint}")
print(f"\n{correct} / {len(KEY)} correct. " + ("All correct, wonderful!" if correct == len(KEY) else "Take your time: read the hints for the ones you missed and try again."))

# %% [markdown]
# ## 5. Check the witnesses c and n₀ with numbers
#
# The second half of the article gives the precise definition of O: if there are positive constants c and n₀ such that f(n) ≤ c · g(n) for every n ≥ n₀,
# then we say f(n) = O(g(n)).
#
# A computer cannot check "every" n, but it can check a long stretch of them. That helps us find what n₀ should be, or discover that some c simply cannot keep f below it.
#
# Write `smallest_n0(f, g, c, n_max)`. Between 1 and n_max, find the **smallest** n₀ such that every one of n₀, n₀ + 1, …, n_max satisfies
# f(n) ≤ c · g(n). If even n_max itself does not satisfy it, this c still cannot keep f below it at the far end of the range, so return `None`.
#
# Hint: walk backward from n_max and stop at the first n that does not satisfy it; the answer is the one right after it. That takes just one pass.

# %%
def smallest_n0(f, g, c, n_max):
    """Return the smallest n0 such that every n in n0..n_max satisfies f(n) <= c * g(n); return None if n_max does not."""
    ### BEGIN SOLUTION
    if not f(n_max) <= c * g(n_max):
        return None
    n = n_max
    while n > 1 and f(n - 1) <= c * g(n - 1):    # extend to the left until we hit an n where it fails
        n -= 1
    return n
    ### END SOLUTION

# %%
import math


def smallest_n0_brute(f, g, c, n_max):
    for n0 in range(1, n_max + 1):
        if all(f(n) <= c * g(n) for n in range(n0, n_max + 1)):
            return n0
    return None


def make_poly(rng):
    a, b, d = rng.randint(1, 5), rng.randint(0, 30), rng.randint(0, 200)
    f = lambda n, a=a, b=b, d=d: a * n * n + b * n + d
    g = lambda n: n * n
    return (f, g, rng.randint(max(1, a - 1), a + 4), 120)


check(smallest_n0, [
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 4, 1000), 8),       # the first pair of witnesses in the article
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 28, 1000), 1),      # the second pair of witnesses
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 3, 1000), None),    # c equals the leading coefficient, so it can't keep f below
    ((lambda n: n ** 3, lambda n: 2 ** n, 1, 200), 10),                      # 2ⁿ overtakes n³ from 10 on
    ((lambda n: n ** 3, lambda n: 6 * n * n, 10, 1000), None),               # n³/6 is not O(n²)
    ((lambda n: 4 * n * math.log2(n) + 10, lambda n: n * math.log2(n), 5, 500), 5),
])
check(smallest_n0, random_cases(make_poly, smallest_n0_brute))

# %% [markdown]
# Let's use it for a small experiment: for the same 3n² + 5n + 20 = O(n²), the bigger you make c, the smaller n₀ can be.

# %%
try:
    f = lambda n: 3 * n * n + 5 * n + 20
    g = lambda n: n * n
    for c in [3, 3.1, 3.5, 4, 5, 8, 28]:
        n0 = smallest_n0(f, g, c, 100_000)
        text = "can't keep f below it within the range" if n0 is None else f"n₀ = {n0:,}"
        print(f"c = {c:>4}: {text}")
except NotImplementedError:
    print("✏️ Finish smallest_n0 above first, then come back and run this cell.")

# %% [markdown]
# With c = 3 it fails, because 3 is exactly the leading coefficient of f, and the extra 5n + 20 always keeps f a little bigger than 3n².
# Make c just a little bigger than 3, say 3.1, and it works; you only have to wait until n is larger.
#
# One thing to be careful about: "it holds from 1 to n_max" is evidence, not proof. For example, (log₂ n)³ ≤ √n is **false** for every n from 3 up to about 620 million,
# and only after that does it hold forever. A real proof still means going back to the reasoning in the article.
#
# ## 6. Rank the growth rates
#
# Sort the eight functions below by how fast they grow when n is large, from slowest to fastest, and write their letters in order as one string, for example `"ABCDEFGH"`.
#
# | Letter | Function |
# |:---:|:---|
# | A | n log₂ n |
# | B | 1.5ⁿ |
# | C | 100 |
# | D | √n |
# | E | log₂(n²) |
# | F | n! |
# | G | (log₂ n)² |
# | H | n^1.5 |

# %%
### BEGIN SOLUTION
ranking = "CEGDAHBF"
### END SOLUTION
### BEGIN EXERCISE
ranking = ""  # ✏️ put the eight letters in order from slowest to fastest, for example "ABCDEFGH"
### END EXERCISE

# %%
import hashlib

RANK_KEY = "75d46f3fe765"
given = ranking.replace(" ", "").upper()
if not given:
    print("✏️ No answer yet: fill in ranking, then run this cell again.")
elif sorted(given) != list("ABCDEFGH"):
    print(f"✏️ Please use each letter from A to H exactly once (right now you have {given!r}).")
elif hashlib.sha256(given.encode()).hexdigest()[:12] == RANK_KEY:
    print("✓ The ranking is exactly right!")
else:
    print("Think about it once more. Hint: first split them into three groups, the logarithm family (C, E, G), the polynomial family (D, A, H), and exponentials and factorials (B, F), then compare within each group.")

# %% [markdown]
# Once you have answered, you can check with the cell below. Comparing these numbers directly would quickly overflow floating point,
# so we compare their log₂ instead: the bigger the value, the bigger the function.

# %%
FUNCS_LOG2 = {
    "A": lambda k, n: k + math.log2(k),                  # log₂(n log₂ n)
    "B": lambda k, n: n * math.log2(1.5),                # log₂(1.5ⁿ)
    "C": lambda k, n: math.log2(100),
    "D": lambda k, n: k / 2,                             # log₂ √n
    "E": lambda k, n: math.log2(2 * k),                  # log₂(log₂ n²)
    "F": lambda k, n: math.lgamma(n + 1) / math.log(2),  # log₂(n!)
    "G": lambda k, n: 2 * math.log2(k),                  # log₂((log₂ n)²)
    "H": lambda k, n: 1.5 * k,                           # log₂(n^1.5)
}

for k in [2, 4, 8, 16, 32, 64]:          # n = 2^k
    n = 2 ** k
    order = sorted(FUNCS_LOG2, key=lambda name: FUNCS_LOG2[name](k, n))
    print(f"n = 2^{k:<2}: from smallest to largest, {''.join(order)}")

# %% [markdown]
# When n is small, the order is all jumbled up (at n = 4, for example, the constant 100 is actually the biggest).
# As n gets larger, the order settles down, and in the end it stays fixed at the answer you worked out. That is exactly why O, Ω and Θ only care about "once n is large enough."
#
# ## What's next
#
# With this ruler for measuring fast and slow, you are ready to meet real algorithms. The next notebook is `ch04-divide-and-conquer.ipynb`,
# where we will use this ruler to measure how fast it is to "cut a big problem into smaller ones."
