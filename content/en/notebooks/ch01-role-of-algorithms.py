# %% [markdown]
# # The Role of Algorithms in Computing
#
# Companion article: [The Role of Algorithms in Computing](https://algorithm.sectools.tw/en/basics/role-of-algorithms/)
#
# This chapter is not about any complicated algorithm yet. Instead, you will get your hands on a few of the most basic ideas by writing code:
#
# 1. Problems, instances and outputs: write a small tool that checks whether a sorting output is right
# 2. Correctness: automatically find an instance that breaks a lazy method
# 3. Algorithms are a technology too: compute the crossover point between a gaming desktop and an old laptop
# 4. Challenge: one problem, two solutions, O(n²) and O(n) (a LeetCode-style problem)

# %% [include] _check.py

# %% [markdown]
# ## 1. Problems, instances and outputs
#
# The specification of the sorting problem has **two** conditions:
#
# - Condition 1: the output goes from small to large, so every number is no bigger than its right-hand neighbor.
# - Condition 2: the output uses exactly the numbers from the input, no more and no fewer (repeated numbers must appear the same number of times).
#
# Write a function `is_sorted_output(instance, output)`. `instance` is an instance (the input) and `output` is the output some algorithm produced.
# Return `True` if both conditions hold, and `False` otherwise.
#
# Hint: for condition 2, you can use a dict to count how many times each number appears. Try checking it yourself instead of using `sorted()`.

# %% site
def is_sorted_output(instance, output):
    """Is output a correct sorted result for this instance? Both conditions must hold."""
    ### BEGIN SOLUTION
    # Condition 1: every number is no bigger than its right-hand neighbor
    for k in range(len(output) - 1):
        if output[k] > output[k + 1]:
            return False
    # Condition 2: exactly the same numbers. Count the input, then cross them off one by one using the output
    if len(instance) != len(output):
        return False
    counts = {}
    for x in instance:
        counts[x] = counts.get(x, 0) + 1
    for x in output:
        if counts.get(x, 0) == 0:     # the output has a number the input does not have (or has already used up)
            return False
        counts[x] -= 1
    return True
    ### END SOLUTION

# %%
def make_output_case(rng):
    """Make an instance and an output that may or may not be correct."""
    instance = [rng.randint(0, 6) for _ in range(rng.randint(0, 8))]
    output = sorted(instance)
    trick = rng.randint(0, 4)
    if trick == 1 and len(output) >= 2:            # swap two positions
        i, j = rng.sample(range(len(output)), 2)
        output[i], output[j] = output[j], output[i]
    elif trick == 2 and output:                    # quietly change one number
        k = rng.randrange(len(output))
        output[k] = rng.randint(0, 6)
        output.sort()
    elif trick == 3 and output:                    # one number missing
        output.pop(rng.randrange(len(output)))
    elif trick == 4:                               # one extra number
        output.append(rng.randint(0, 6))
        output.sort()
    return (instance, output)


check(is_sorted_output, [
    (([5, 2, 9, 1, 7], [1, 2, 5, 7, 9]), True),
    (([5, 2, 9, 1, 7], [1, 2, 5, 9, 7]), False),   # breaks condition 1
    (([3, 3, 1], [1, 3]), False),                  # one 3 is missing
    (([3, 3, 1], [1, 1, 3]), False),               # in order, but not the same numbers
    (([2, 1], [1, 2, 3]), False),                  # an extra 3
    (([], []), True),
    (([4], [4]), True),
])
check(is_sorted_output, random_cases(make_output_case, lambda inst, out: sorted(inst) == out))

# %% [markdown]
# ## 2. Correctness: one counterexample is enough
#
# We have already written the two methods from the article for you, plus two more methods that "look like they might work."

# %%
def sort_by_selecting(a):
    """Method 1: each time, take the smallest number left and append it to the output. (It empties the input a.)"""
    out = []  # an empty output list
    while a:  # there are still numbers in the input
        m = min(a)  # pick the smallest
        a.remove(m)  # take it out of the input
        out.append(m)  # append it to the end of the output
    return out


def sort_one_pass(a):
    """Method 2: sweep from left to right just once, swapping neighbors that are out of order."""
    out = list(a)  # first copy the input into the output
    for i in range(len(out) - 1):
        if out[i] > out[i + 1]:
            out[i], out[i + 1] = out[i + 1], out[i]
    return out


def sort_without_duplicates(a):
    """Looks clever: remove duplicates with a set, then sort."""
    return sorted(set(a))


def sort_first_and_last(a):
    """If the first number is bigger than the last, swap them, then sort the middle."""
    a = list(a)
    if len(a) >= 2 and a[0] > a[-1]:
        a[0], a[-1] = a[-1], a[0]
    return a[:1] + sorted(a[1:-1]) + a[-1:] if len(a) >= 2 else a


for name, algo in [("Method 1", sort_by_selecting), ("Method 2", sort_one_pass)]:
    print(f"{name}: [5, 2, 9, 1, 7] → {algo([5, 2, 9, 1, 7])}, [3, 2, 1] → {algo([3, 2, 1])}")

# %% [markdown]
# Passing ten tests does not mean an algorithm is correct. But finding just **one** instance where it goes wrong (a counterexample) is enough to show that it is not correct.
#
# Write `find_counterexample(algorithm, max_len)`. Try every list of length 0 to `max_len` whose numbers are between 0 and `max_len − 1`,
# and return the first instance on which `algorithm` gives a wrong output. If every one comes out right, return `None`.
#
# Hint: `itertools.product(range(max_len), repeat=length)` produces every combination of length `length`, in order.
# To check an output, you can use the `is_sorted_output` you wrote in section 1.

# %%
import itertools


def find_counterexample(algorithm, max_len):
    """Return an instance (a list) on which algorithm goes wrong; return None if there is none."""
    ### BEGIN SOLUTION
    for length in range(max_len + 1):
        for combo in itertools.product(range(max_len), repeat=length):
            instance = list(combo)
            if not is_sorted_output(instance, algorithm(list(instance))):
                return instance
    return None
    ### END SOLUTION

# %%
def counterexample_status(algorithm, max_len):
    """A helper for checking: does the counterexample you found really break the algorithm?"""
    found = find_counterexample(algorithm, max_len)
    if found is None:
        return "no counterexample"
    if sorted(found) != algorithm(list(found)):
        return "found a real counterexample"
    return "the returned instance does not actually fail"


check(counterexample_status, [
    ((sort_one_pass, 3), "found a real counterexample"),
    ((sort_without_duplicates, 3), "found a real counterexample"),
    ((sort_first_and_last, 4), "found a real counterexample"),
    ((sort_one_pass, 2), "no counterexample"),         # up to length 2, one sweep is always enough
    ((sort_by_selecting, 4), "no counterexample"),
    ((sorted, 4), "no counterexample"),
], name="find_counterexample")

# %%
try:
    for name, algo in [("One sweep", sort_one_pass), ("Remove duplicates first", sort_without_duplicates), ("Swap only the ends", sort_first_and_last)]:
        bad = find_counterexample(algo, 4)
        print(f"Counterexample for “{name}”: {bad} → it outputs {algo(list(bad))}, but the right answer is {sorted(bad)}")
except NotImplementedError:
    print("✏️ Finish find_counterexample above first, then come back and run this cell.")

# %% [markdown]
# A word of caution: when `find_counterexample(sort_by_selecting, 4)` finds no counterexample, it only tells you that every instance "of length at most 4 with numbers from 0 to 3" works.
# That is not a proof that method 1 is correct. For a real proof, you need the loop invariants from the next chapter.
#
# ## 3. Algorithms are a technology too
#
# The race from the article:
#
# - The gaming desktop does 30 billion steps per second and uses a method that needs n² steps.
# - The old laptop does 50 million steps per second and uses a method that needs 60 · n · log₂ n steps.
#
# First, let's look at the times for a few values of n:

# %%
import math

FAST, SLOW, C_SLOW = 3e10, 5e7, 60


def seconds_fast(n):
    return n * n / FAST


def seconds_slow(n):
    return C_SLOW * n * math.log2(n) / SLOW


def pretty(sec):
    for unit, size in [("hours", 3600), ("minutes", 60), ("seconds", 1)]:
        if sec >= size:
            return f"{sec / size:,.1f} {unit}"
    return f"{sec * 1000:,.3f} ms"


for n in [35, 20_000, 700_000, 23_000_000, 1_000_000_000]:
    winner = "the desktop" if seconds_fast(n) < seconds_slow(n) else "the old laptop"
    print(f"n = {n:>13,}: desktop {pretty(seconds_fast(n)):>16}, old laptop {pretty(seconds_slow(n)):>16}, {winner} is faster")

# %% [markdown]
# Write `crossover(speed_fast, speed_slow, c_slow)`. Starting from n = 2 and counting up, return the **first** n at which the old laptop is "strictly faster", that is,
#
# c_slow · n · log₂ n ÷ speed_slow < n² ÷ speed_fast
#
# Hint: floating-point division can introduce small errors, so you can multiply both sides by `speed_fast * speed_slow` before comparing. Trying the values one at a time is fine.

# %% site
def crossover(speed_fast, speed_slow, c_slow):
    """Return the first n (n ≥ 2) at which the n log n method (slow computer) beats the n² method (fast computer)."""
    ### BEGIN SOLUTION
    n = 2
    while c_slow * n * math.log2(n) * speed_fast >= n * n * speed_slow:
        n += 1
    return n
    ### END SOLUTION

# %%
def crossover_brute(speed_fast, speed_slow, c_slow):
    n = 2
    while not (c_slow * n * math.log2(n) / speed_slow < n * n / speed_fast):
        n += 1
    return n


def make_race(rng):
    slow = rng.randint(1, 20)
    return (slow * rng.randint(1, 40), slow, rng.randint(1, 10))


check(crossover, [((1, 1, 1), 2), ((8, 1, 1), 44), ((100, 2, 3), 1597), ((10, 10, 3), 10)])
check(crossover, random_cases(make_race, crossover_brute, count=150))

# %%
try:
    n_star = crossover(FAST, SLOW, C_SLOW)
    print(f"The race in the article: from n = {n_star:,} on, the old laptop is faster than the gaming desktop.")
except NotImplementedError:
    print("✏️ Finish crossover above first, then come back and run this cell.")

# %% [markdown]
# What if the desktop were 10, 100 or 1,000 times faster? The crossover point becomes huge, and trying values one at a time would take too long.
# The `crossover_fast` below first keeps doubling n until it finds an n where the laptop is "already faster," then narrows the range with binary search.
# (It relies on one fact: past a certain point, the old laptop's lead only keeps growing. Binary search gets its own proper introduction in one of the Chapter 2 sections.)

# %%
def crossover_fast(speed_fast, speed_slow, c_slow):
    slower = lambda n: c_slow * n * math.log2(n) * speed_fast >= n * n * speed_slow   # the old laptop is not faster yet
    lo = 2
    while slower(lo * 2):
        lo *= 2
    hi = lo * 2                      # at hi, the old laptop is already faster
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if slower(mid):
            lo = mid
        else:
            hi = mid
    return hi


for boost in [1, 10, 100, 1000]:
    print(f"Desktop {boost:>5,}× faster: the crossover is at about n = {crossover_fast(FAST * boost, SLOW, C_SLOW):>13,}")

# %% [markdown]
# Even with a desktop 1,000 times faster, the crossover only moves from around seven hundred thousand to around a billion. Sooner or later, the laptop still catches up.
# Better hardware can push the crossover point further out, but it cannot change the shape of the growth.
#
# ## 4. Challenge: Two Sum
#
# You are given a list of integers `nums` and a target `target`. Find two different positions `i < j` such that `nums[i] + nums[j] == target`.
# This is the same kind of problem as LeetCode [1. Two Sum](https://leetcode.com/problems/two-sum/) (we changed it slightly: return `None` when there is no answer).
#
# The most direct approach tries every pair with two nested loops, which takes O(n²). Your job is to write an O(n) version:
# walk from left to right once, and use a dict to remember "where each number first appeared." When you see `nums[j]`, look up whether `target - nums[j]` has appeared before.
#
# So that the answer is unique, return the pair with the **smallest j**; if several pairs share that j, return the one with the **smallest i**.

# %%
def two_sum(nums, target):
    """Return (i, j) with i < j and nums[i] + nums[j] == target, or None if there is no such pair. Do it in O(n)."""
    ### BEGIN SOLUTION
    first_seen = {}                       # number → the position where it first appeared
    for j, x in enumerate(nums):
        need = target - x
        if need in first_seen:
            return (first_seen[need], j)
        if x not in first_seen:           # remember only the earliest position, so i is as small as possible
            first_seen[x] = j
    return None
    ### END SOLUTION

# %%
def two_sum_brute(nums, target):
    for j in range(len(nums)):
        for i in range(j):
            if nums[i] + nums[j] == target:
                return (i, j)
    return None


check(two_sum, [
    (([3, 8, 1, 6], 9), (1, 2)),
    (([3, 8, 1, 6], 7), (2, 3)),
    (([5, 5], 10), (0, 1)),
    (([5], 10), None),
    (([], 0), None),
    (([2, 2, 2, 7], 4), (0, 1)),
    (([-4, 9, 4, 0], 0), (0, 2)),
])
check(two_sum, random_cases(
    lambda rng: ([rng.randint(-10, 10) for _ in range(rng.randint(0, 12))], rng.randint(-15, 15)),
    two_sum_brute,
))

# %% [markdown]
# A small experiment: in the worst case, where there is no answer, how long do the two methods take? Each time n doubles, the O(n²) time roughly quadruples, while the O(n) time only doubles.

# %%
import time


def timed(func, *args):
    start = time.perf_counter()
    try:
        func(*args)
    except NotImplementedError:
        return None
    return (time.perf_counter() - start) * 1000


for n in [1000, 2000, 4000]:
    nums = list(range(0, 2 * n, 2))        # all even numbers
    t_brute = timed(two_sum_brute, nums, 1)  # the target is odd, so there is never an answer
    t_fast = timed(two_sum, nums, 1)
    fast_text = "(not written yet)" if t_fast is None else f"{t_fast:7.2f} ms"
    print(f"n = {n:>4}: two nested loops {t_brute:8.1f} ms, with a dict {fast_text}")

# %% [markdown]
# Same computer, same problem, just a different algorithm, and the gap keeps widening as n grows. That is exactly what this chapter most wants you to feel.
#
# ## What's next
#
# - LeetCode: [1. Two Sum](https://leetcode.com/problems/two-sum/) (the kind of problem in the section 4 challenge)
# - The next notebook is `ch02-getting-started.ipynb`: you will use loop invariants to prove an algorithm correct, and count, line by line, how many steps it takes.
