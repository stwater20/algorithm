# %% [markdown]
# # Probabilistic Analysis and Randomized Algorithms
#
# Companion article: [Probabilistic Analysis and Randomized Algorithms](https://algorithm.sectools.tw/en/basics/probabilistic-analysis/)
#
# 1. The moving problem: write `count_moves` yourself, then check "Hₙ moves on average" with a simulation
# 2. Write the Fisher–Yates shuffle yourself (LeetCode 384 style)
# 3. Small experiment: why the naive shuffle is unfair (listing every possible draw)
# 4. Write the exact probability for the birthday problem yourself
# 5. Challenge: reservoir sampling (LeetCode 382 style)
# 6. Small experiments: balls and bins, coupon collecting, the longest streak of heads, and the 1/e rule for apartment hunting

# %% [include] _check.py

# %% [markdown]
# ## 1. The moving problem
#
# You're going to look at apartments one at a time, and after each one you decide on the spot: if it's better than where you live now, you move there (you always move into the first one).
# Every move costs money, so we want to know: **how many times will you move in total?**
#
# Please write `count_moves(scores)`: `scores` lists your scores in viewing order (all different), and the function returns how many times you move.

# %% site
def count_moves(scores):
    """View apartments in order and move whenever one beats where you live now. Return the number of moves (the first one counts too)."""
    ### BEGIN SOLUTION
    best = float("-inf")
    moves = 0
    for s in scores:
        if s > best:          # the best apartment so far
            best = s
            moves += 1
    return moves
    ### END SOLUTION

# %%
def moves_brute(scores):
    """Apartment i makes you move exactly when it beats every apartment before it."""
    return sum(1 for i, s in enumerate(scores) if all(s > t for t in scores[:i]))


check(count_moves, [(([],), 0), (([42],), 1), (([1, 2, 3, 4],), 4), (([4, 3, 2, 1],), 1), (([52, 71, 64, 88, 40, 93, 77, 60],), 4)])
check(count_moves, random_cases(lambda rng: (rng.sample(range(1000), rng.randint(0, 15)),), moves_brute))

# %% [markdown]
# **Computing the expected value with indicator random variables.** Let Xᵢ = 1 mean "apartment i makes you move," and 0 otherwise. The total number of moves is X = X₁ + X₂ + … + Xₙ.
# In a random order, each of the first i apartments is equally likely to be the best of them, so P(Xᵢ = 1) = 1/i.
# Linearity of expectation lets us add them up one term at a time: E[X] = 1 + 1/2 + … + 1/n = Hₙ ≈ ln n.
#
# Below, a simulation confirms this.

# %%
def harmonic(n):
    return sum(1 / k for k in range(1, n + 1))


rng = random.Random(5)
for n in [5, 10, 50, 200]:
    trials = 4000
    try:
        total = 0
        for _ in range(trials):
            order = list(range(n))
            rng.shuffle(order)
            total += count_moves(order)
        print(f"n = {n:>3}: simulated average {total / trials:.3f} moves, theory Hₙ = {harmonic(n):.3f}, worst case {n} moves")
    except NotImplementedError:
        print("✏️ Finish count_moves above first, then come back and run this cell.")
        break

# %% [markdown]
# ## 2. The Fisher–Yates shuffle
#
# To make every ordering equally likely, work backward from the last position and settle one position at a time:
#
# 1. Let position i start at n − 1 and go all the way down to 1.
# 2. At each step, fairly draw a whole number j from 0 to i (i itself can be drawn too).
# 3. Swap a[i] and a[j]; position i is now settled and never moves again.
#
# So that your code can be checked, the drawing is handed to the parameter `rand_int(lo, hi)` (which returns a whole number from lo to hi, both ends included).
# In real use, just pass in `random.randint`. Please call `rand_int(0, i)` **in the order above**.
# This is the heart of LeetCode [384. Shuffle an Array](https://leetcode.com/problems/shuffle-an-array/).

# %% site
def fisher_yates(a, rand_int):
    """Shuffle list a in place and return a. i goes from n − 1 down to 1; each time j = rand_int(0, i), then swap a[i] and a[j]."""
    ### BEGIN SOLUTION
    for i in range(len(a) - 1, 0, -1):
        j = rand_int(0, i)            # fairly draw one of the positions not yet settled
        a[i], a[j] = a[j], a[i]
    return a
    ### END SOLUTION

# %%
def scripted(choices, log):
    """Make a rand_int that "draws from a script": it returns choices in order and records the range of every call."""
    it = iter(choices)

    def rand_int(lo, hi):
        log.append((lo, hi))
        return next(it)

    return rand_int


def shuffle_with_choices(a, choices):
    log = []
    out = fisher_yates(a, scripted(choices, log))
    return out, log


def shuffle_reference(a, choices):
    a = list(a)
    for i, j in zip(range(len(a) - 1, 0, -1), choices):
        a[i], a[j] = a[j], a[i]
    return a, [(0, i) for i in range(len(a) - 1, 0, -1)]


def make_shuffle_case(rng):
    n = rng.randint(0, 9)
    return ([rng.randint(0, 99) for _ in range(n)], [rng.randint(0, i) for i in range(n - 1, 0, -1)])


check(shuffle_with_choices, [
    ((["A", "B", "C"], [2, 1]), (["A", "B", "C"], [(0, 2), (0, 1)])),
    ((["A", "B", "C"], [0, 0]), (["B", "C", "A"], [(0, 2), (0, 1)])),
    ((["X"], []), (["X"], [])),
    (([], []), ([], [])),
], name="fisher_yates")
check(shuffle_with_choices, random_cases(make_shuffle_case, shuffle_reference), name="fisher_yates")

# %% [markdown]
# Why is it fair? With n cards you make n − 1 draws, so there are n × (n − 1) × … × 2 = n! ways to draw, all equally likely.
# Below, we list all 24 ways to draw for 4 cards and confirm that the 24 orders they produce are **all different**, which means every ordering matches exactly one way to draw.

# %%
import itertools

try:
    outcomes = []
    for choices in itertools.product(range(4), range(3), range(2)):   # j when i = 3, 2, 1
        out, _ = shuffle_with_choices(list("ABCD"), list(choices))
        outcomes.append("".join(out))
    print(f"{len(outcomes)} ways to draw in all, producing {len(set(outcomes))} different orders")
except NotImplementedError:
    print("✏️ Finish fisher_yates above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Small experiment: why the naive shuffle is unfair
#
# Many people's first shuffle looks like this: "swap every position with **any** position." It looks even more random, but it's actually unfair:
# with n cards there are nⁿ equally likely ways to draw but only n! orderings, and nⁿ usually isn't divisible by n!, so they can't be shared out evenly.

# %%
from collections import Counter


def naive_outcomes(n):
    counts = Counter()
    for choices in itertools.product(range(n), repeat=n):
        a = list("ABCDEFG"[:n])
        for i, j in enumerate(choices):
            a[i], a[j] = a[j], a[i]
        counts["".join(a)] += 1
    return counts


for n in [3, 4]:
    counts = naive_outcomes(n)
    total = n ** n
    most, least = counts.most_common()[0], counts.most_common()[-1]
    print(f"{n} cards: {total} ways to draw shared among {len(counts)} orderings ({total} ÷ {len(counts)} = {total / len(counts):.2f}, not a whole number)")
    print(f"   most common, {most[0]}: {most[1]}/{total}; least common, {least[0]}: {least[1]}/{total}; a fair shuffle would give each 1/{len(counts)}")

# %% [markdown]
# ## 4. The birthday problem
#
# A year has `days` days, and a room has `k` people whose birthdays each fall independently and evenly on some day. What's the probability that **at least two people share a birthday**?
#
# Hint: first compute the probability that "everyone is different." The first person can have any day, the second must avoid 1 day, the third must avoid 2 days, and so on.
# Then subtract it from 1. Please use `Fraction` to get an exact fraction (`from fractions import Fraction`).

# %%
from fractions import Fraction


def birthday_probability(k, days=365):
    """Return the probability (a Fraction) that at least two of k people share a birthday."""
    ### BEGIN SOLUTION
    all_different = Fraction(1)
    for i in range(k):
        all_different *= Fraction(days - i, days)   # person i + 1 must avoid the i days already taken
    return 1 - all_different
    ### END SOLUTION

# %%
def birthday_brute(k, days):
    """List all daysᵏ combinations of birthdays and count."""
    total = hit = 0
    for combo in itertools.product(range(days), repeat=k):
        total += 1
        hit += len(set(combo)) < k
    return Fraction(hit, total)


check(birthday_probability, [((1, 365), Fraction(0)), ((2, 2), Fraction(1, 2)), ((3, 2), Fraction(1)), ((366, 365), Fraction(1)), ((0, 10), Fraction(0))])
check(birthday_probability, random_cases(lambda rng: (rng.randint(1, 5), rng.randint(2, 6)), birthday_brute, count=60))

# %%
try:
    for k in [5, 10, 20, 23, 30, 40, 50, 60, 70]:
        print(f"{k:>2} people: {float(birthday_probability(k)):7.2%}")
except NotImplementedError:
    print("✏️ Finish birthday_probability above first, then come back and run this cell.")

# %% [markdown]
# With 23 people it's already over half. The intuition: 23 people form 253 pairs, each pair shares a birthday with probability 1/365,
# and counting with indicator random variables, that's 253/365 ≈ 0.69 matching pairs on average.
#
# ## 5. Challenge: reservoir sampling
#
# Items stream past one at a time. You don't know how many there will be, and you can look at each one only once. How can you **fairly** keep exactly one of them at the end?
#
# The method: when you see item number i (counting from 1), replace the one in your hand with it with probability 1/i.
# So that your code can be checked, call `rand_int(1, i)` when you see item i, and replace when it returns 1.
#
# This is the problem type of LeetCode [382. Linked List Random Node](https://leetcode.com/problems/linked-list-random-node/)
# (a harder version: [398. Random Pick Index](https://leetcode.com/problems/random-pick-index/)).

# %%
def reservoir_sample(stream, rand_int):
    """Fairly keep one element from a stream you can read only once. When you see item i, call rand_int(1, i) and replace if the result is 1."""
    ### BEGIN SOLUTION
    chosen = None
    for i, x in enumerate(stream, start=1):
        if rand_int(1, i) == 1:       # probability 1/i
            chosen = x
    return chosen
    ### END SOLUTION

# %%
def reservoir_with_choices(stream, choices):
    log = []
    return reservoir_sample(iter(stream), scripted(choices, log)), log


def reservoir_reference(stream, choices):
    chosen = None
    for x, c in zip(stream, choices):
        if c == 1:
            chosen = x
    return chosen, [(1, i) for i in range(1, len(stream) + 1)]


def make_stream_case(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(0, 99) for _ in range(n)], [rng.randint(1, i) for i in range(1, n + 1)])


check(reservoir_with_choices, [
    (([7], [1]), (7, [(1, 1)])),
    (([5, 6, 7], [1, 2, 1]), (7, [(1, 1), (1, 2), (1, 3)])),
    (([5, 6, 7], [1, 1, 3]), (6, [(1, 1), (1, 2), (1, 3)])),
], name="reservoir_sample")
check(reservoir_with_choices, random_cases(make_stream_case, reservoir_reference), name="reservoir_sample")

# %% [markdown]
# Why is it fair? For item i to survive to the end, it must be "taken when you see it" (probability 1/i), and none of the later items may replace it:
# (1/i) × (i/(i+1)) × ((i+1)/(i+2)) × … × ((n−1)/n) = 1/n. Everything cancels in a chain, and every item ends up with exactly 1/n.

# %%
try:
    picks = Counter(reservoir_sample(iter("ABCDE"), random.randint) for _ in range(50000))
    print("How often each letter was kept:", {k: f"{v / 50000:.3f}" for k, v in sorted(picks.items())}, "(ideal 0.200)")
except NotImplementedError:
    print("✏️ Finish reservoir_sample above first, then come back and run this cell.")

# %% [markdown]
# ## 6. Small experiments: four classic probability phenomena
#
# None of these need any code from you. Run them, then compare with the explanations on the website.

# %%
import math

rng = random.Random(2026)

# Balls and bins: toss n balls at random into n bins
n = 10000
bins = Counter(rng.randrange(n) for _ in range(n))
print(f"[Balls and bins] {n} balls into {n} bins: about {1 - len(bins) / n:.3f} of the bins are empty (theory 1/e ≈ {1 / math.e:.3f}), and the fullest bin has {max(bins.values())} balls")

# Coupon collecting: each draw gives one of n kinds of cards at random; how many draws to collect them all, on average?
def draws_to_collect(n, rng):
    seen, draws = set(), 0
    while len(seen) < n:
        seen.add(rng.randrange(n))
        draws += 1
    return draws


for n in [10, 50]:
    avg = sum(draws_to_collect(n, rng) for _ in range(2000)) / 2000
    print(f"[Coupon collecting] {n} kinds of cards: {avg:.1f} draws on average, theory n·Hₙ = {n * harmonic(n):.1f}")

# Longest streak of heads: toss a fair coin n times
def longest_run(flips):
    best = cur = 0
    for f in flips:
        cur = cur + 1 if f else 0
        best = max(best, cur)
    return best


for n in [100, 1000, 10000]:
    avg = sum(longest_run([rng.random() < 0.5 for _ in range(n)]) for _ in range(300)) / 300
    print(f"[Streak of heads] {n:>5} tosses: the longest streak of heads averages {avg:.2f}, log₂ n = {math.log2(n):.2f}")

# Online apartment hunting: look at the first k apartments without moving, then settle on the first one that beats all of them (you can move only once)
def success_rate(n, k, trials, rng):
    win = 0
    for _ in range(trials):
        order = list(range(n))
        rng.shuffle(order)
        bar = max(order[:k]) if k else -1
        pick = next((x for x in order[k:] if x > bar), order[-1])
        win += pick == n - 1
    return win / trials


n = 20
rates = {k: success_rate(n, k, 3000, rng) for k in range(0, n, 2)}
best_k = max(rates, key=rates.get)
print(f"[Apartment hunting] n = {n}:", ", ".join(f"k={k}:{r:.2f}" for k, r in rates.items()))
print(f"   the best k is about {best_k} (n/e ≈ {n / math.e:.1f}), with a success rate of about {rates[best_k]:.2f} (1/e ≈ {1 / math.e:.2f})")

# %% [markdown]
# - Balls and bins: the fraction of empty bins is close to 1/e. You'll meet this again with the hash tables in Chapter 11 (each slot is a bin).
# - Coupon collecting: collecting all n kinds takes n·Hₙ ≈ n ln n draws on average. The first few come quickly; the last few take an especially long wait.
# - Streak of heads: in n coin tosses, the longest streak of heads is about log₂ n, never much longer and never much shorter.
# - Apartment hunting: observe roughly the first n/e apartments, then settle on the first one that beats everything you observed, and you have about a 1/e ≈ 37% chance of picking the very best of all.
#
# ## What's next
#
# - LeetCode: [384. Shuffle an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0384_shuffle_an_array.py), [382. Linked List Random Node](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0382_linked_list_random_node.py). The solution files' comments are in Traditional Chinese.
# - The next notebook is `ch06-heapsort.ipynb`: sorting with a tree in which "every parent is larger than its children."
