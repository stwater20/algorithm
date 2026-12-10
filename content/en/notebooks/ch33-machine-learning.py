# %% [markdown]
# # Machine-Learning Algorithms
#
# Companion article: [Machine-Learning Algorithms](https://algorithm.sectools.tw/en/topics/machine-learning/)
#
# This notebook uses only the Python standard library (no numpy), so you can see exactly where every addition and every square comes from.
#
# 1. k-means clustering: write Lloyd's algorithm yourself
# 2. Small experiment: how far is Lloyd's grouping from the best grouping found by "trying everything"?
# 3. Learning from experts: write the weighted-majority algorithm yourself
# 4. Gradient descent: take a walk on a curve first, then find the line that fits the data best
# 5. Challenge: integer square roots with Newton's method (the LeetCode 69 pattern)

# %% [include] _check.py

# %% [markdown]
# ## 1. k-means clustering
#
# A point is a tuple `(x, y)`. Lloyd's algorithm repeats two steps until no point switches groups:
#
# 1. **Assign**: give each point to its nearest center (on a tie, pick the center with the smaller index).
# 2. **Update**: move each center to the average position of all the points in its group; if a group has no points at all, its center stays where it is.
#
# Here are three small helpers you can use right away.

# %%
def dist2(p, q):
    """The squared distance between two points. To compare which is closer, you don't need the square root; the square is enough."""
    return sum((a - b) ** 2 for a, b in zip(p, q))


def mean_point(group):
    """The average position of a group of points (each coordinate averaged separately)."""
    return tuple(sum(c) / len(group) for c in zip(*group))


def kmeans_cost(points, labels, centers):
    """The k-means objective: the squared distance from each point to its own center, all added up."""
    return sum(dist2(p, centers[j]) for p, j in zip(points, labels))


print(dist2((0, 0), (3, 4)), mean_point([(0, 0), (2, 4), (4, 2)]))

# %% [markdown]
# ✏️ Complete `lloyd_kmeans(points, centers)`: starting from the given centers, keep doing "assign, update"
# until an assignment step leaves every point in the same group. Return `(labels, centers)`: `labels[i]` is the group index of point `i`,
# and `centers` is the final list of centers (a list of tuples).

# %% site
def lloyd_kmeans(points, centers):
    """Lloyd's algorithm: repeat "assign, update" until no point switches groups, then return (labels, centers)."""
    ### BEGIN SOLUTION
    centers = [tuple(c) for c in centers]
    labels = None
    for _ in range(1000):                       # a safety cap; in practice it stops quickly
        # assign: each point finds its nearest center (on a tie, the smaller index)
        new_labels = []
        for p in points:
            best = 0
            for j in range(1, len(centers)):
                if dist2(p, centers[j]) < dist2(p, centers[best]):
                    best = j
            new_labels.append(best)
        if new_labels == labels:                # no point switched groups: stop
            break
        labels = new_labels
        # update: move each center to the average of its group (an empty group stays put)
        new_centers = []
        for j, c in enumerate(centers):
            group = [p for p, lab in zip(points, labels) if lab == j]
            new_centers.append(mean_point(group) if group else c)
        centers = new_centers
    return labels, centers
    ### END SOLUTION

# %%
def lloyd_rounded(points, centers):
    """Round the center coordinates to 6 decimal places so tiny floating-point errors don't spoil the comparison."""
    labels, cents = lloyd_kmeans(points, centers)
    return labels, [tuple(round(v, 6) for v in c) for c in cents]


def kmeans_works(points, centers):
    """Check that the result is "stable": every point is in its nearest center's group, every center is its group's average, and the objective didn't grow."""
    labels, cents = lloyd_kmeans(points, centers)
    if len(labels) != len(points) or len(cents) != len(centers):
        return False
    for p, j in zip(points, labels):
        if dist2(p, cents[j]) > min(dist2(p, c) for c in cents) + 1e-9:
            return False
    for j, c in enumerate(cents):
        group = [p for p, lab in zip(points, labels) if lab == j]
        if group and dist2(c, mean_point(group)) > 1e-9:
            return False
    start = [min(range(len(centers)), key=lambda j: (dist2(p, centers[j]), j)) for p in points]
    return kmeans_cost(points, labels, cents) <= kmeans_cost(points, start, centers) + 1e-9


def make_kmeans_case(rng):
    n, k = rng.randint(1, 14), rng.randint(1, 4)
    points = [(rng.randint(0, 20), rng.randint(0, 20)) for _ in range(n)]
    return (points, [points[rng.randrange(n)] for _ in range(k)])


line = [(1, 0), (2, 0), (4, 0), (9, 0), (10, 0), (12, 0)]
check(lloyd_rounded, [
    (([(0, 0), (1, 0), (10, 0), (11, 0)], [(0, 0), (1, 0)]), ([0, 0, 1, 1], [(0.5, 0.0), (10.5, 0.0)])),
    ((line, [(1, 0), (2, 0)]), ([0, 0, 0, 1, 1, 1], [(2.333333, 0.0), (10.333333, 0.0)])),
    (([(0, 0), (0, 1)], [(0, 0), (100, 100)]), ([0, 0], [(0.0, 0.5), (100, 100)])),   # an empty group stays put
    (([(3, 4)], [(0, 0)]), ([0], [(3.0, 4.0)])),
], name="lloyd_kmeans")
check(kmeans_works, random_cases(make_kmeans_case, lambda points, centers: True), name="lloyd_kmeans")

# %% [markdown]
# ## 2. Small experiment: does Lloyd find the best grouping?
#
# When there are only a few points, we can "try everything": put each point into one of the k groups, for kⁿ groupings in all,
# use each group's average as its center, compute the objective, and keep the smallest. This is **brute force**: it's guaranteed to find the global best, just very slowly.
#
# Below we generate some small random data sets and compare how often "run Lloyd once from one random start" and "run it from several starts and keep the best" find the best answer.

# %%
import itertools


def best_partition_cost(points, k):
    """Brute force: try all kⁿ groupings and return the smallest objective."""
    best = float("inf")
    for labels in itertools.product(range(k), repeat=len(points)):
        cost = 0
        for j in range(k):
            group = [p for p, lab in zip(points, labels) if lab == j]
            if group:
                c = mean_point(group)
                cost += sum(dist2(p, c) for p in group)
        best = min(best, cost)
    return best


try:
    rng = random.Random(33)
    trials, once_ok, restart_ok, worst = 40, 0, 0, 1.0
    for _ in range(trials):
        points = [(rng.randint(0, 12), rng.randint(0, 12)) for _ in range(8)]
        k = 3
        opt = best_partition_cost(points, k)
        costs = []
        for _ in range(10):
            labels, cents = lloyd_kmeans(points, rng.sample(points, k))
            costs.append(kmeans_cost(points, labels, cents))
        once_ok += costs[0] <= opt + 1e-9
        restart_ok += min(costs) <= opt + 1e-9
        worst = max(worst, costs[0] / opt if opt else 1.0)
    print(f"{trials} random data sets (8 points, k = 3):")
    print(f"  one run of Lloyd found the best answer: {once_ok} sets")
    print(f"  10 runs, keeping the best:              {restart_ok} sets")
    print(f"  with a single run, the worst set was {worst:.2f} times the best answer")
except NotImplementedError:
    print("✏️ Finish lloyd_kmeans above first, then come back and run this cell.")

# %% [markdown]
# These random points don't fall into three obvious clumps, so a single run of Lloyd often stops at a poorer "local best," sometimes several times worse.
# Rerunning from a few different starts and keeping the best run finds the best answer most of the time.
# That's exactly what people do in practice: run it several times, or pick the starting centers more cleverly with a method like k-means++.

# %% [markdown]
# ## 3. Learning from experts: weighted majority
#
# There are n experts. Each day every one of them predicts 0 or 1; after seeing all their predictions we must give an answer too, and only then do we learn the right answer.
#
# - At the start, every expert has weight 1.
# - Each day, compare "the total weight of the experts who say 1" with "the total weight of the experts who say 0," and go with the heavier side (**say 1 on a tie**).
# - Once the right answer is known, multiply the weight of every expert who was wrong by `beta` (0 < beta < 1).
#
# ✏️ Complete `weighted_majority(predictions, outcomes, beta)`: `predictions[i][t]` is expert i's prediction on day t,
# and `outcomes[t]` is the right answer on day t. Return `(how many mistakes we made, the list of every expert's final weight)`.

# %% site
def weighted_majority(predictions, outcomes, beta):
    """The weighted-majority algorithm. Returns (our number of mistakes, the list of final weights)."""
    ### BEGIN SOLUTION
    weights = [1.0] * len(predictions)
    mistakes = 0
    for t, truth in enumerate(outcomes):
        vote_one = sum(w for w, pred in zip(weights, predictions) if pred[t] == 1)
        vote_zero = sum(w for w, pred in zip(weights, predictions) if pred[t] == 0)
        guess = 1 if vote_one >= vote_zero else 0      # say 1 on a tie
        if guess != truth:
            mistakes += 1
        for i, pred in enumerate(predictions):
            if pred[t] != truth:
                weights[i] *= beta                      # wrong means discounted
    return mistakes, weights
    ### END SOLUTION

# %%
from fractions import Fraction


def weighted_majority_slow(predictions, outcomes, beta):
    """A "brute force" version for comparison: each day, recount from scratch how many mistakes each expert has made so far; the weight is beta to that power (computed exactly with fractions)."""
    b = Fraction(beta)
    n, mistakes = len(predictions), 0
    for t, truth in enumerate(outcomes):
        w = [b ** sum(predictions[i][s] != outcomes[s] for s in range(t)) for i in range(n)]
        one = sum(w[i] for i in range(n) if predictions[i][t] == 1)
        zero = sum(w[i] for i in range(n) if predictions[i][t] == 0)
        mistakes += (1 if one >= zero else 0) != truth
    final = [float(b ** sum(predictions[i][s] != outcomes[s] for s in range(len(outcomes)))) for i in range(n)]
    return mistakes, final


def make_wm_case(rng):
    n, days = rng.randint(1, 6), rng.randint(0, 12)
    outcomes = [rng.randint(0, 1) for _ in range(days)]
    predictions = [[y if rng.random() < rng.choice([0.3, 0.6, 0.9]) else 1 - y for y in outcomes] for _ in range(n)]
    return (predictions, outcomes, rng.choice([0.5, 0.75]))


check(weighted_majority, [
    (([[1, 1, 0, 1], [0, 1, 1, 1], [0, 0, 0, 0]], [1, 1, 1, 1], 0.5), (2, [0.5, 0.5, 0.0625])),
    (([[1], [0]], [0], 0.5), (1, [0.5, 1.0])),            # say 1 on a tie, and it turns out wrong
    (([[], []], [], 0.5), (0, [1.0, 1.0])),               # not a single day has happened yet
    (([[1, 0, 1]], [1, 0, 1], 0.5), (0, [1.0])),          # just one expert, who is always right
])
check(weighted_majority, random_cases(make_wm_case, weighted_majority_slow))

# %% [markdown]
# ### Small experiment: is the number of mistakes really bounded?
#
# The website proves that with beta = 1/2, our number of mistakes m always satisfies m ≤ 2.41 × (m* + log₂ n), where m* is the number of mistakes made by the best expert.
# Below, the weather and the experts both behave randomly, and we check whether this guarantee ever breaks.

# %%
import math

try:
    rng = random.Random(2026)
    worst_ratio = 0.0
    for _ in range(300):
        n, days = rng.randint(2, 20), rng.randint(10, 200)
        outcomes = [rng.randint(0, 1) for _ in range(days)]
        skill = [rng.random() for _ in range(n)]
        predictions = [[y if rng.random() < s else 1 - y for y in outcomes] for s in skill]
        m, _ = weighted_majority(predictions, outcomes, 0.5)
        best = min(sum(p != y for p, y in zip(pred, outcomes)) for pred in predictions)
        bound = (best + math.log2(n)) / math.log2(4 / 3)
        worst_ratio = max(worst_ratio, m / bound)
    print(f"Across 300 random tests, the largest \"actual mistakes ÷ theoretical bound\" is {worst_ratio:.2f} (as long as it stays at or below 1, the guarantee holds)")
except NotImplementedError:
    print("✏️ Finish weighted_majority above first, then come back and run this cell.")

# %% [markdown]
# ## 4. Gradient descent
#
# ### First, take a walk on a curve
#
# This is the code next to the visualization on the website: start at x, take a step of "eta × slope" downhill each time, and stop once the slope is flat enough.
# Try different learning rates on f(x) = (x − 3)² + 1 (its derivative is 2(x − 3)).

# %%
def gradient_descent(df, x, eta, steps=30):
    """One-dimensional gradient descent: df is the derivative; returns x after the walk."""
    for _ in range(steps):
        g = df(x)                   # the slope under your feet
        if abs(g) < 0.001:          # flat enough: we're at the bottom
            return x
        x = x - eta * g             # take a small step downhill
    return x


def bowl_slope(x):
    return 2 * (x - 3)


for eta in (0.01, 0.25, 0.5, 0.75, 1.0, 1.1):
    print(f"eta = {eta:<4}: starting from 0, it ends at x = {gradient_descent(bowl_slope, 0, eta):.4f}")

# %% [markdown]
# The bottom is at x = 3. eta = 0.01 is too small, and after 30 steps it's still halfway there; 0.25, 0.5 and 0.75 all make it (0.75 gets there by zigzagging);
# eta = 1.0 bounces back and forth between 0 and 6, and after 30 steps it happens to land back on 0; eta = 1.1 jumps farther with every step and diverges.

# %% [markdown]
# ### Finding the line that fits the data best
#
# Given some data points (xᵢ, yᵢ), we want a line y = w·x + b that makes the **mean squared error**
#
# L(w, b) = (1/n) · Σ (w·xᵢ + b − yᵢ)²
#
# as small as possible. Differentiating with respect to w and b separately gives the gradient:
#
# - ∂L/∂w = (2/n) · Σ (w·xᵢ + b − yᵢ) · xᵢ
# - ∂L/∂b = (2/n) · Σ (w·xᵢ + b − yᵢ)
#
# Gradient descent starts at w = b = 0, and each step moves `eta` times "the opposite direction of the gradient": w ← w − eta·∂L/∂w, b ← b − eta·∂L/∂b.
#
# This problem actually has a closed-form answer (`fit_line_exact` below), so we can use it to check whether gradient descent ends up in the right place.

# %%
def mse(xs, ys, w, b):
    return sum((w * x + b - y) ** 2 for x, y in zip(xs, ys)) / len(xs)


def fit_line_exact(xs, ys):
    """The closed-form least-squares answer: w = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)², b = ȳ − w·x̄."""
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    w = sxy / sxx
    return w, my - w * mx


print(fit_line_exact([1, 2, 3], [2, 3, 5]))

# %% [markdown]
# ✏️ Complete `fit_line_gd(xs, ys, eta, steps)`: start from w = b = 0, do `steps` steps of gradient descent, and return `(w, b)`.

# %% site
def fit_line_gd(xs, ys, eta=0.1, steps=2000):
    """Use gradient descent to find the line y = w·x + b with the smallest mean squared error; returns (w, b)."""
    ### BEGIN SOLUTION
    n = len(xs)
    w = b = 0.0
    for _ in range(steps):
        grad_w = grad_b = 0.0
        for x, y in zip(xs, ys):
            err = w * x + b - y                 # how far off the prediction is for this point
            grad_w += 2 * err * x / n
            grad_b += 2 * err / n
        w -= eta * grad_w                       # take a small step downhill
        b -= eta * grad_b
    return w, b
    ### END SOLUTION

# %%
def gd_rounded(xs, ys):
    w, b = fit_line_gd(xs, ys)
    return round(w, 3), round(b, 3)


def gd_matches_exact(xs, ys):
    """Is the gradient-descent answer within 0.001 of the closed-form answer?"""
    w, b = fit_line_gd(xs, ys)
    ew, eb = fit_line_exact(xs, ys)
    return abs(w - ew) < 1e-3 and abs(b - eb) < 1e-3


def make_line_case(rng):
    while True:
        xs = [round(rng.uniform(-1, 1), 2) for _ in range(rng.randint(3, 10))]
        mx = sum(xs) / len(xs)
        if sum((x - mx) ** 2 for x in xs) / len(xs) > 0.1:     # the x values can't be bunched up, or almost any line would fit about as well
            break
    a, c = rng.uniform(-3, 3), rng.uniform(-2, 2)
    return (xs, [round(a * x + c + rng.gauss(0, 0.3), 2) for x in xs])


check(gd_rounded, [
    (([1, 2, 3], [2, 3, 5]), (1.5, 0.333)),
    (([0, 1], [1, 3]), (2.0, 1.0)),                  # two points determine a line
    (([-1, 0, 1], [4, 4, 4]), (0.0, 4.0)),           # a horizontal line
], name="fit_line_gd")
check(gd_matches_exact, random_cases(make_line_case, lambda xs, ys: True, count=100), name="fit_line_gd")

# %% [markdown]
# ### Small experiment: a learning rate that's too small, just right, or too big
#
# On the same data, try different values of `eta` and see what the mean squared error becomes after 10, 100 and 1000 steps.

# %%
try:
    xs, ys = [1, 2, 3, 4, 5], [2.1, 3.9, 6.2, 7.8, 10.1]
    best = mse(xs, ys, *fit_line_exact(xs, ys))
    print(f"Mean squared error of the closed-form answer: {best:.4f}")
    for eta in (0.001, 0.02, 0.06, 0.1):
        row = []
        for steps in (10, 100, 1000):
            err = mse(xs, ys, *fit_line_gd(xs, ys, eta, steps))
            row.append(f"{err:.4f}" if err < 1e6 else "blew up")
        print(f"eta = {eta:<5}: 10 steps {row[0]:>10}, 100 steps {row[1]:>10}, 1000 steps {row[2]:>10}")
except NotImplementedError:
    print("✏️ Finish fit_line_gd above first, then come back and run this cell.")

# %% [markdown]
# When `eta` is too small, you're still halfway there after a thousand steps; a moderate `eta` gets close to the closed-form answer quickly; when `eta` is too big, every step jumps over the bottom and lands farther away, and the error simply blows up.
#
# You may notice that the same `eta = 0.1` worked fine in the tests in the previous cell (where x stayed between −1 and 1) but blows up here (where x runs from 1 to 5).
# "How big is too big" depends on the range of the data: the larger x is, the steeper the error function's slopes, and the smaller the learning rate you can use.
# That's why in practice people often rescale the data to similar ranges before starting gradient descent. The interactive visualization on the website lets you adjust the learning rate by hand and see the same thing happen.

# %% [markdown]
# ## 5. Challenge: integer square roots with Newton's method
#
# The pattern from LeetCode [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/): given a non-negative integer x, return ⌊√x⌋ without using a built-in square root.
#
# Gradient descent steps "slope × a fixed η" each time; **Newton's method** goes one step further and uses the slope to work out exactly how far to go to "land where the tangent line crosses 0."
# To find a root of r² − x = 0, one Newton step is r ← r − (r² − x) / (2r) = (r + x / r) / 2.
#
# An integer-only version: start at r = x, and as long as r · r > x, set r = (r + x // r) // 2.
# It closes in from above, and the first time r · r ≤ x, r is the answer. Each step roughly doubles the number of correct digits, so it's very fast.
#
# ✏️ Complete `int_sqrt(x)` without using `math.isqrt` or `** 0.5`.

# %%
def int_sqrt(x):
    """Return ⌊√x⌋, using Newton's method with integer arithmetic only."""
    ### BEGIN SOLUTION
    if x < 2:
        return x
    r = x
    while r * r > x:
        r = (r + x // r) // 2       # one Newton step: average r and x / r
    return r
    ### END SOLUTION

# %%
def int_sqrt_brute(x):
    """Brute force: try 0, 1, 2, ... one at a time."""
    r = 0
    while (r + 1) * (r + 1) <= x:
        r += 1
    return r


check(int_sqrt, [((0,), 0), ((1,), 1), ((2,), 1), ((3,), 1), ((4,), 2), ((8,), 2), ((9,), 3),
                 ((15,), 3), ((16,), 4), ((2 ** 31 - 1,), 46340)])
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 3000),), int_sqrt_brute))
check(int_sqrt, random_cases(lambda rng: (rng.randint(0, 10 ** 30),), math.isqrt, seed=69))

# %% [markdown]
# ## What's next
#
# - Related problems: LeetCode [69. Sqrt(x)](https://leetcode.com/problems/sqrtx/) (the challenge above) and
#   [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) (just like the assignment step of k-means, it compares squared distances).
# - The next notebook is `ch34-np-completeness.ipynb`: some problems have no known fast solution. You'll learn how to "check an answer" and how to "reduce" one problem to another.
