# %% [markdown]
# # Medians and Order Statistics
#
# Companion article: [Medians and Order Statistics](https://algorithm.sectools.tw/en/sorting/order-statistics/)
#
# 1. Write `min_max` yourself: find the minimum and maximum together in at most 3⌊n/2⌋ comparisons
# 2. Write `quickselect` yourself: a random pivot, O(n) on average
# 3. Write `mom_select` yourself: the median of medians, O(n) even in the worst case
# 4. Challenge: the k points closest to the origin (LeetCode 973 style)
# 5. Small experiment: how many comparisons does each of the three methods make?

# %% [include] _check.py

# %% [markdown]
# ## 1. Finding the minimum and maximum together
#
# To count how many comparisons your code makes, the test wraps every number in a `Counted` object. It works just like a number (you can use `<`, `>`, `min`, `max`),
# but every comparison gets recorded. Keep the number of comparisons at or below 3⌊n/2⌋.
#
# Hint: take the numbers two at a time. First compare the pair with each other; the smaller one is then compared only with the current minimum, and the larger one only with the current maximum.
# When n is odd, the first number is both the current minimum and the current maximum; when n is even, compare the first two first.

# %%
class Counted:
    """A wrapped number: every comparison with <, >, <= or >= gets recorded."""
    comparisons = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        Counted.comparisons += 1
        return self.v < other.v

    def __gt__(self, other):
        Counted.comparisons += 1
        return self.v > other.v

    def __le__(self, other):
        Counted.comparisons += 1
        return self.v <= other.v

    def __ge__(self, other):
        Counted.comparisons += 1
        return self.v >= other.v

    def __repr__(self):
        return repr(self.v)

# %% site
def min_max(a):
    """Return (minimum, maximum). a has at least one element. Use at most 3 * (len(a) // 2) comparisons."""
    ### BEGIN SOLUTION
    n = len(a)
    if n % 2 == 1:                          # odd count: the first one is both min and max
        mn = mx = a[0]
        start = 1
    else:                                   # even count: compare the first two
        mn, mx = a[0], a[1]
        if mx < mn:
            mn, mx = mx, mn
        start = 2
    for i in range(start, n - 1, 2):        # take them two at a time
        s, b = a[i], a[i + 1]
        if b < s:                           # the pair is compared with each other first
            s, b = b, s
        if s < mn:                          # the smaller only needs to challenge the current min
            mn = s
        if b > mx:                          # the larger only needs to challenge the current max
            mx = b
    return mn, mx
    ### END SOLUTION

# %%
def min_max_check(values):
    """Return (minimum, maximum, whether the number of comparisons stayed within 3⌊n/2⌋)."""
    Counted.comparisons = 0
    mn, mx = min_max([Counted(v) for v in values])
    return (mn.v, mx.v, Counted.comparisons <= 3 * (len(values) // 2))


check(min_max_check, [
    (([5],), (5, 5, True)),
    (([8, 3],), (3, 8, True)),
    (([31, 7, 58, 22, 90, 14, 66, 3, 45],), (3, 90, True)),
    (([31, 7, 58, 22, 90, 14, 66, 3, 45, 72],), (3, 90, True)),
    (([4, 4, 4, 4],), (4, 4, True)),
], name="min_max")
check(min_max_check, random_cases(
    lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(1, 40))],),
    lambda v: (min(v), max(v), True),
), name="min_max")

# %% [markdown]
# ## 2. Write `quickselect` yourself
#
# Return the number at **position k** (counting from 0) after sorting, without modifying the `a` that's passed in. Write it with a loop, not recursion:
# each round, partition around a randomly chosen pivot; if the pivot lands on k, return it; if it's left of k, look only at the right side, and vice versa.
#
# A small tip: the data may contain lots of duplicates. Three-way partitioning (smaller than, equal to, larger than the pivot) is the safest:
# when k falls in the "equal" group, the answer is the pivot.

# %% site
def quickselect(a, k):
    """Return the number at position k of a after sorting (k counts from 0), O(n) on average."""
    ### BEGIN SOLUTION
    a = list(a)
    lo, hi = 0, len(a) - 1                  # the answer is always somewhere in a[lo..hi]
    while True:
        pivot = a[random.randint(lo, hi)]
        lt, i, gt = lo, lo, hi              # three-way partition: < pivot | == pivot | > pivot
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1                     # the answer is in the smaller group
        elif k > gt:
            lo = gt + 1                     # the answer is in the larger group
        else:
            return pivot                    # it falls in the "equal" group
    ### END SOLUTION

# %%
check(quickselect, [
    (([7], 0), 7),
    (([9, 4, 7, 1, 8, 2], 2), 4),
    (([9, 4, 7, 1, 8, 2], 0), 1),
    (([9, 4, 7, 1, 8, 2], 5), 9),
    (([5, 5, 5, 5, 5], 3), 5),
    (([3, 1, 3, 1, 3], 1), 1),
])
check(quickselect, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 20) for _ in range(rng.randint(1, 40))]),
    lambda a, k: sorted(a)[k],
))
try:
    many = [7] * 100000                     # all the same: two-way partitioning becomes O(n²), three-way finishes in one round
    print("The median of 100,000 identical numbers is", quickselect(many, 50000))
except NotImplementedError:
    print("✏️ Finish quickselect above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Write `mom_select` yourself: the median of medians
#
# Steps:
# 1. When 5 or fewer numbers are left, just sort them and answer.
# 2. Split into groups of 5, sort each group, and take each group's median (for a group with fewer than 5, take the one at position `(len - 1) // 2`).
# 3. **Call `mom_select` recursively** on these medians to find their median, `x`.
# 4. Use `x` to split the data into three groups, smaller than `x`, equal to `x` and larger than `x`; see which group k falls in, and recurse only on that group (or return `x` directly).

# %% site
def mom_select(a, k):
    """Return the number at position k of a after sorting (k counts from 0), O(n) in the worst case."""
    ### BEGIN SOLUTION
    if len(a) <= 5:
        return sorted(a)[k]
    groups = [sorted(a[i:i + 5]) for i in range(0, len(a), 5)]
    medians = [g[(len(g) - 1) // 2] for g in groups]
    x = mom_select(medians, (len(medians) - 1) // 2)      # the median of medians
    less = [v for v in a if v < x]
    greater = [v for v in a if v > x]
    equal = len(a) - len(less) - len(greater)
    if k < len(less):
        return mom_select(less, k)
    if k < len(less) + equal:
        return x
    return mom_select(greater, k - len(less) - equal)
    ### END SOLUTION

# %%
check(mom_select, [
    (([7], 0), 7),
    (([9, 4, 7, 1, 8, 2], 2), 4),
    ((list(range(100, 0, -1)), 49), 50),
    (([2] * 30 + [1] * 30, 29), 1),
    (([2] * 30 + [1] * 30, 30), 2),
])
check(mom_select, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 50) for _ in range(rng.randint(1, 80))]),
    lambda a, k: sorted(a)[k],
))

# %% [markdown]
# ## 4. Challenge: the k points closest to the origin
#
# Given some points `[x, y]` in the plane and an integer `k`, return the `k` points closest to the origin (0, 0), in any order.
# This is the pattern of LeetCode [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/).
#
# Hint: no sorting needed. Run quickselect on "the squared distance x² + y²" so that the first k positions end up holding exactly the k closest points, O(n) on average.
# When points are at the same distance, any choice is fine; the test accepts every correct answer.

# %%
def k_closest(points, k):
    """Return the k points closest to the origin (1 ≤ k ≤ len(points)), in any order."""
    ### BEGIN SOLUTION
    pts = list(points)
    dist = lambda p: p[0] * p[0] + p[1] * p[1]
    lo, hi, target = 0, len(pts) - 1, k - 1  # make positions 0..k-1 hold exactly the k closest
    while lo < hi:
        r = random.randint(lo, hi)
        pts[r], pts[hi] = pts[hi], pts[r]
        pivot, i = dist(pts[hi]), lo
        for j in range(lo, hi):
            if dist(pts[j]) < pivot:
                pts[i], pts[j] = pts[j], pts[i]
                i += 1
        pts[i], pts[hi] = pts[hi], pts[i]
        if i == target:
            break
        if i < target:
            lo = i + 1
        else:
            hi = i - 1
    return pts[:k]
    ### END SOLUTION

# %%
from collections import Counter


def k_closest_ok(points, k):
    """Check the answer: exactly k points, all from the original points, and none of the chosen ones farther than any left out."""
    got = k_closest([list(p) for p in points], k)
    if got is None or len(got) != k:
        return False
    d = lambda p: p[0] * p[0] + p[1] * p[1]
    chosen, everything = Counter(map(tuple, got)), Counter(map(tuple, points))
    if chosen - everything:
        return False
    rest = list((everything - chosen).elements())
    return max(map(d, got)) <= min(map(d, rest), default=float("inf"))


check(k_closest_ok, [
    (([[1, 3], [-2, 2]], 1), True),
    (([[3, 3], [5, -1], [-2, 4]], 2), True),
    (([[0, 1], [1, 0], [0, -1]], 3), True),
    (([[2, 2], [2, 2], [1, 1]], 2), True),
], name="k_closest")
check(k_closest_ok, random_cases(
    lambda rng: (lambda pts: (pts, rng.randint(1, len(pts))))([[rng.randint(-6, 6), rng.randint(-6, 6)] for _ in range(rng.randint(1, 25))]),
    lambda pts, k: True,
), name="k_closest")

# %% [markdown]
# ## 5. Small experiment: how many comparisons does each method make?
#
# Count with `Counted`: to find the median of n distinct numbers, how many comparisons do `quickselect`, `mom_select` and "sort first" each make?

# %%
def comparisons_for(func, values):
    Counted.comparisons = 0
    func([Counted(v) for v in values])
    return Counted.comparisons


ROUNDS = 3                                  # 3 data sets per n, averaged, to reduce the effect of luck
for n in [1000, 10000, 50000]:
    samples = [random.sample(range(10 * n), n) for _ in range(ROUNDS)]
    mid = (n - 1) // 2
    row = [f"n = {n:>6}"]
    for label, func in [("quickselect", lambda a: quickselect(a, mid)),
                        ("mom_select", lambda a: mom_select(a, mid)),
                        ("sort first", lambda a: sorted(a)[mid])]:
        try:
            c = sum(comparisons_for(func, values) for values in samples) / ROUNDS
            row.append(f"{label} {c / n:5.1f} n")
        except NotImplementedError:
            row.append(f"{label} (not written yet)")
    print("   ".join(row))

# %% [markdown]
# For both selection algorithms, "comparisons ÷ n" stays near some constant and doesn't keep growing with n: that's linear time. The "sort first" column slowly grows along with log n.
# quickselect depends on luck, so its numbers jump around a bit from run to run; `mom_select` usually has a larger constant, and what it buys is the guarantee of "linear even in the worst case".
# Now and then `mom_select` uses especially few comparisons; that's because the median of medians happened to be the answer, so it finished early.
# (The three-way partition here can compare up to twice for each number it looks at, so quickselect's count comes out somewhat higher than the roughly 3.4n mentioned on the website.)
#
# ## What's next
#
# - CPE problems (CPE is a programming proficiency exam held in Taiwan that uses UVa problems): [a solution to UVa 10041](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10041_vitos_family.py) (the median of the households' positions), [a solution to UVa 10107](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10107_what_is_the_median.py)
# - LeetCode: [973. K Closest Points to Origin](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0973_k_closest_points_to_origin.py), [215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py) (solution comments are in Chinese)
# - The next notebook is `ch10-elementary-data-structures.ipynb`: stacks, queues and linked lists.
