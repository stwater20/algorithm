# %% [markdown]
# # Quicksort
#
# Companion article: [Quicksort](https://algorithm.sectools.tw/en/sorting/quick-sort/)
#
# 1. Watch every step of "partitioning" in text
# 2. Write `partition` yourself
# 3. Write `quick_sort` yourself
# 4. Challenge: quickselect, finding the k-th smallest number (a LeetCode favorite)
# 5. Small experiment: why choose the pivot at random?
# 6. Bonus: three-way partitioning for lots of duplicates (LeetCode 75 style)

# %% [include] _check.py

# %% [markdown]
# ## 1. First, see how "partitioning" moves
#
# The rightmost number is the pivot. `j` checks every number from left to right; `i` marks "where the next number smaller than the pivot should go".

# %%
def partition_trace(a, lo, hi):
    pivot = a[hi]
    i = lo
    print(f"pivot = {pivot}, at the start: {a}")
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            print(f"  j = {j}: {a[i]} is smaller than {pivot}, swapped into position i = {i} → {a}")
            i += 1
        else:
            print(f"  j = {j}: {a[j]} is not smaller than {pivot}, stays where it is")
    a[i], a[hi] = a[hi], a[i]
    print(f"Finally, put the pivot at position {i} → {a}")
    return i


partition_trace([7, 2, 9, 4, 1, 6], 0, 5)

# %% [markdown]
# ## 2. Write `partition` yourself
#
# Using `a[hi]` as the pivot, rearrange the range `a[lo..hi]`: numbers smaller than the pivot go to the left, everything else to the right. Finally, return the position where the pivot ends up.

# %% site
def partition(a, lo, hi):
    """Partition a[lo..hi] around the pivot a[hi]; return the pivot's final position."""
    ### BEGIN SOLUTION
    pivot = a[hi]
    i = lo                              # everything left of i is smaller than pivot
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]           # put the pivot in its place
    return i
    ### END SOLUTION

# %%
def partition_works(a, lo, hi):
    """Check that partition's result means "everything on the left is smaller, nothing on the right is smaller"."""
    original, pivot = list(a), a[hi]
    p = partition(a, lo, hi)
    return (lo <= p <= hi and a[p] == pivot
            and all(x < pivot for x in a[lo:p])
            and all(x >= pivot for x in a[p + 1:hi + 1])
            and sorted(a[lo:hi + 1]) == sorted(original[lo:hi + 1])
            and a[:lo] == original[:lo] and a[hi + 1:] == original[hi + 1:])


def make_partition_case(rng):
    a = [rng.randint(0, 9) for _ in range(rng.randint(1, 12))]
    lo = rng.randint(0, len(a) - 1)
    return (a, lo, rng.randint(lo, len(a) - 1))


check(partition_works, [(([7, 2, 9, 4, 1, 6], 0, 5), True), (([5], 0, 0), True)], name="partition")
check(partition_works, random_cases(make_partition_case, lambda a, lo, hi: True), name="partition")

# %% [markdown]
# ## 3. Write `quick_sort` yourself
#
# After partitioning, the pivot is already in its final position. Then you just use the same method on the two pieces to its left and right.

# %% site
def quick_sort(a, lo=0, hi=None):
    """Sort a from small to large with quicksort (modifies a directly), and return a."""
    if hi is None:
        hi = len(a) - 1
    ### BEGIN SOLUTION
    if lo < hi:
        p = partition(a, lo, hi)
        quick_sort(a, lo, p - 1)        # left of the pivot
        quick_sort(a, p + 1, hi)        # right of the pivot
    return a
    ### END SOLUTION

# %%
check(quick_sort, [
    (([],), []),
    (([7],), [7]),
    (([7, 2, 9, 4, 1, 6],), [1, 2, 4, 6, 7, 9]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([1, 2, 3, 4],), [1, 2, 3, 4]),
])
check(quick_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],), sorted))

# %% [markdown]
# ## 4. Challenge: quickselect
#
# If all you want is "the k-th smallest number", you don't need to sort the whole list. After partitioning, look at where the pivot landed:
# if it's exactly the k-th, you've found it; if it's left of k, search only the right part; if it's right of k, search only the left part.
# You only handle one side each time, so on average it takes just O(n). LeetCode [215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) is exactly this kind of problem.
#
# Hint: swap a randomly chosen position with `a[hi]` before calling your `partition`, and you'll avoid the worst case.

# %%
def quickselect(a, k):
    """Return the k-th smallest number in a (k counts from 0), without modifying the original a."""
    ### BEGIN SOLUTION
    a = list(a)
    lo, hi = 0, len(a) - 1
    while True:
        r = random.randint(lo, hi)      # pick a random pivot to avoid the worst case
        a[r], a[hi] = a[hi], a[r]
        p = partition(a, lo, hi)
        if p == k:
            return a[p]
        if p < k:
            lo = p + 1
        else:
            hi = p - 1
    ### END SOLUTION

# %%
check(quickselect, [(([5], 0), 5), (([3, 1, 2], 0), 1), (([3, 1, 2], 2), 3), (([4, 4, 1, 4], 2), 4)])
check(quickselect, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 30) for _ in range(rng.randint(1, 30))]),
    lambda a, k: sorted(a)[k],
))

# %% [markdown]
# ## 5. Small experiment: why choose the pivot at random?
#
# Let's count comparisons. When the data is already sorted, "always pick the rightmost" picks the largest number every time, and the splits are terribly uneven.

# %%
def quick_sort_comparisons(data, randomized):
    a = list(data)
    comparisons = 0

    def sort(lo, hi):
        nonlocal comparisons
        if lo >= hi:
            return
        if randomized:
            r = random.randint(lo, hi)
            a[r], a[hi] = a[hi], a[r]
        pivot, i = a[hi], lo
        for j in range(lo, hi):
            comparisons += 1
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        sort(lo, i - 1)
        sort(i + 1, hi)

    sort(0, len(a) - 1)
    return comparisons


n = 400
for label, data in {"Shuffled": random.sample(range(n), n), "Already sorted": list(range(n))}.items():
    fixed = quick_sort_comparisons(data, randomized=False)
    rand = quick_sort_comparisons(data, randomized=True)
    print(f"{label}: rightmost pivot {fixed:>6,} comparisons; random pivot {rand:>6,} comparisons")
print(f"For reference: n(n − 1) / 2 = {n * (n - 1) // 2:,}, n log₂ n ≈ {round(n * 8.64):,}")

# %% [markdown]
# With sorted data and a fixed pivot, the number of comparisons is exactly n(n − 1) / 2, the worst-case O(n²). With a random pivot, we're back at the O(n log n) level.
#
# A small reminder: Python's default recursion limit is about 1000 levels. In the worst case, quicksort's recursion depth is as large as n,
# so when solving problems, be sure to choose the pivot at random, or rewrite it as a loop.

# %% [markdown]
# ## 6. Bonus: three-way partitioning
#
# When the data has lots of duplicates, splitting a range into three groups, "smaller than the pivot, equal to the pivot, larger than the pivot", is much faster:
# once split, the whole "equal" group is in place, and the recursive calls on both sides never touch it again.
#
# Write `partition3(a, lo, hi, pivot)`: rearrange `a[lo..hi]` and return `(lt, gt)` so that
# everything in `a[lo..lt-1]` is smaller than `pivot`, everything in `a[lt..gt]` equals `pivot`, and everything in `a[gt+1..hi]` is larger than `pivot`.
#
# Hint: use three pointers, `lt`, `i` and `gt`. If `a[i]` is smaller, swap it with `a[lt]` and move both right; if it's larger, swap it with `a[gt]` and move `gt` left,
# but leave `i` alone (the number that came over hasn't been examined yet); if it's equal, move only `i` right.
# LeetCode [75. Sort Colors](https://leetcode.com/problems/sort-colors/) is the special case with only the three values 0, 1 and 2.

# %%
def partition3(a, lo, hi, pivot):
    """Split a[lo..hi] into groups smaller than, equal to and larger than pivot (pivot is some value in the range); return (lt, gt)."""
    ### BEGIN SOLUTION
    lt, i, gt = lo, lo, hi
    while i <= gt:
        if a[i] < pivot:
            a[lt], a[i] = a[i], a[lt]
            lt += 1
            i += 1
        elif a[i] > pivot:
            a[i], a[gt] = a[gt], a[i]
            gt -= 1                         # the swapped-in number is unexamined, so i stays
        else:
            i += 1
    return lt, gt
    ### END SOLUTION

# %%
def partition3_works(a, lo, hi, pivot):
    """Check that the three groups are right and nothing outside the range was touched."""
    original = list(a)
    lt, gt = partition3(a, lo, hi, pivot)
    return (lo <= lt <= gt <= hi
            and all(x < pivot for x in a[lo:lt])
            and all(x == pivot for x in a[lt:gt + 1])
            and all(x > pivot for x in a[gt + 1:hi + 1])
            and sorted(a[lo:hi + 1]) == sorted(original[lo:hi + 1])
            and a[:lo] == original[:lo] and a[hi + 1:] == original[hi + 1:])


def make_partition3_case(rng):
    a = [rng.randint(0, 4) for _ in range(rng.randint(1, 15))]
    lo = rng.randint(0, len(a) - 1)
    hi = rng.randint(lo, len(a) - 1)
    return (a, lo, hi, a[rng.randint(lo, hi)])


check(partition3_works, [
    (([2, 0, 2, 1, 1, 0], 0, 5, 1), True),
    (([7, 7, 7], 0, 2, 7), True),
    (([3], 0, 0, 3), True),
    (([9, 5, 1, 5, 9], 1, 3, 5), True),
], name="partition3")
check(partition3_works, random_cases(make_partition3_case, lambda a, lo, hi, p: True), name="partition3")

# %% [markdown]
# With `partition3` in hand, three-way quicksort takes only a few lines. We also use the trick "recurse on the shorter side and leave the longer side to a loop",
# so the recursion depth is at most log₂ n. Finally, a comparison: how different are two-way and three-way partitioning when the data is full of duplicates?

# %%
import time


def quick_sort_3way(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    while lo < hi:
        lt, gt = partition3(a, lo, hi, a[random.randint(lo, hi)])
        if lt - lo < hi - gt:               # left side is shorter: recurse on it, leave the right side to the loop
            quick_sort_3way(a, lo, lt - 1)
            lo = gt + 1
        else:
            quick_sort_3way(a, gt + 1, hi)
            hi = lt - 1
    return a


def timed_ms(func, data):
    start = time.perf_counter()
    func(list(data))
    return (time.perf_counter() - start) * 1000


try:
    cases = {"All the same (n = 600)": [7] * 600, "Only 3 values (n = 600)": [random.randint(0, 2) for _ in range(600)]}
    for label, data in cases.items():
        print(f"{label}: two-way {timed_ms(quick_sort, data):6.1f} ms; three-way {timed_ms(quick_sort_3way, data):6.1f} ms")
    big = [random.randint(0, 2) for _ in range(200000)]
    ok = quick_sort_3way(list(big)) == sorted(big)
    print(f"Three-way partitioning on 200,000 numbers with only 3 values: {'correct result' if ok else 'wrong result, take another look'}, took {timed_ms(quick_sort_3way, big):.0f} ms")
except NotImplementedError:
    print("✏️ Finish quick_sort and partition3 above first, then come back and run this cell.")

# %% [markdown]
# When every number is the same, two-way partitioning puts only one number in place each round, which is O(n²); three-way partitioning is done after a single pass.
# (We don't dare make n large for two-way partitioning: its recursion depth equals n, and going past Python's limit of about 1000 levels causes an error.)
#
# ## What's next
#
# - CPE problem (CPE is a programming proficiency exam held in Taiwan that uses UVa problems): [a solution to UVa 10041](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10041_vitos_family.py)
# - LeetCode: [75. Sort Colors](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0075_sort_colors.py), [215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py), [912. Sort an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0912_sort_an_array.py) (solution comments are in Chinese)
# - The next notebook is `ch08-linear-time-sorting.ipynb`: sorting without comparing at all.
