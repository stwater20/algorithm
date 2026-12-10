# %% [markdown]
# # Merge Sort
#
# Companion article: [Merge Sort](https://algorithm.sectools.tw/en/sorting/merge-sort/)
#
# 1. See "splitting" and "merging" in text
# 2. Write `merge` yourself: combine two sorted lists
# 3. Write `merge_sort` yourself
# 4. Challenge: count inversions in O(n log n) with merge sort (a CPE-style problem)
# 5. A small experiment: how big is the gap between O(n²) and O(n log n)?

# %% [include] _check.py

# %% [markdown]
# ## 1. First, watch it move
#
# Each extra level of indentation means the recursion has gone one level deeper. For now we borrow Python's built-in `heapq.merge` to do the merging; in the next section you will write your own.

# %%
import heapq


def merge_sort_trace(a, depth=0):
    pad = "    " * depth
    if len(a) <= 1:
        print(f"{pad}{a} has just one number, so it is already sorted")
        return list(a)
    mid = len(a) // 2
    print(f"{pad}Split {a} → {a[:mid]} and {a[mid:]}")
    left = merge_sort_trace(a[:mid], depth + 1)
    right = merge_sort_trace(a[mid:], depth + 1)
    merged = list(heapq.merge(left, right))
    print(f"{pad}Merge {left} + {right} → {merged}")
    return merged


merge_sort_trace([38, 27, 43, 3, 9, 82, 10])

# %% [markdown]
# ## 2. Merge two sorted lists
#
# Get two fingers ready, one pointing at the start of `left` and one at the start of `right`. Each time, compare the two numbers your fingers point at, put the smaller one into the result, and move that finger one step forward.
# Once one side runs out, attach whatever is left on the other side to the end.

# %% site
def merge(left, right):
    """left and right are both sorted from small to large. Merge them into a new sorted list and return it."""
    ### BEGIN SOLUTION
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:       # on a tie, take from the left first so the sort stays stable
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])           # one side is used up, so attach the rest of the other side
    result.extend(right[j:])
    return result
    ### END SOLUTION

# %%
check(merge, [
    (([], []), []),
    (([1, 4], []), [1, 4]),
    (([], [2, 3]), [2, 3]),
    (([2, 5, 8], [1, 6, 7, 9]), [1, 2, 5, 6, 7, 8, 9]),
    (([1, 1, 3], [1, 2]), [1, 1, 1, 2, 3]),
])
check(merge, random_cases(
    lambda rng: (sorted(rng.randint(0, 30) for _ in range(rng.randint(0, 10))),
                 sorted(rng.randint(0, 30) for _ in range(rng.randint(0, 10)))),
    lambda x, y: sorted(x + y),
))

# %% [markdown]
# ## 3. Merge sort
#
# With `merge` in hand, merge sort comes down to three things: if only one number (or none) is left, return it as is; otherwise split the list in half, sort each half, and merge them.

# %% site
def merge_sort(a):
    """Return a new list sorted from small to large (a itself is not changed)."""
    ### BEGIN SOLUTION
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    return merge(merge_sort(a[:mid]), merge_sort(a[mid:]))
    ### END SOLUTION

# %%
check(merge_sort, [
    (([],), []),
    (([7],), [7]),
    (([38, 27, 43, 3, 9, 82, 10],), [3, 9, 10, 27, 38, 43, 82]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([4, 3, 2, 1],), [1, 2, 3, 4]),
])
check(merge_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],), sorted))

# %% [markdown]
# ## 4. Challenge: count inversions in O(n log n)
#
# The number of inversions is the number of pairs where "an earlier number is bigger than a later one." The most direct way is two nested loops that check every pair, which takes O(n²); when the data has hundreds of thousands of items, you need something faster.
#
# The key observation: while merging, if `right[j]` on the right is smaller than `left[i]` on the left, then every number in `left[i:]` is bigger than `right[j]`,
# so you can count `len(left) - i` inversions in one go.
#
# This is exactly how to solve [UVa 10810 Ultra-QuickSort](https://onlinejudge.org/external/108/10810.pdf), a problem from Taiwan's CPE programming exam.

# %%
def count_inversions(a):
    """Return how many pairs (i, j) in a have i < j and a[i] > a[j]. Do it in O(n log n)."""
    ### BEGIN SOLUTION
    def sort_count(arr):
        if len(arr) <= 1:
            return list(arr), 0
        mid = len(arr) // 2
        left, x = sort_count(arr[:mid])
        right, y = sort_count(arr[mid:])
        merged, cross = [], 0
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                cross += len(left) - i    # everything in left[i:] is bigger than right[j]
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged, x + y + cross

    return sort_count(list(a))[1]
    ### END SOLUTION

# %%
def inversions_brute(a):
    return sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])


check(count_inversions, [(([],), 0), (([1, 2, 3],), 0), (([3, 2, 1],), 3), (([2, 4, 1, 3, 5],), 3), (([2, 2, 1],), 2)])
check(count_inversions, random_cases(lambda rng: ([rng.randint(0, 9) for _ in range(rng.randint(0, 40))],), inversions_brute))

# %% [markdown]
# A speed test: if your version is O(n log n), twenty thousand numbers should finish in the blink of an eye. If it is O(n²), you will be waiting for quite a while.

# %%
import time

big = [random.randint(0, 10**9) for _ in range(20000)]
try:
    start = time.perf_counter()
    result = count_inversions(big)
    print(f"Twenty thousand numbers have {result:,} inversions; that took {(time.perf_counter() - start) * 1000:.0f} ms")
except NotImplementedError:
    print("✏️ Finish count_inversions above first, then come back and run this cell.")

# %% [markdown]
# ## 5. A small experiment: how big is the gap between O(n²) and O(n log n)?
#
# Let's put insertion sort, your merge sort and Python's built-in `sorted` side by side. Each time, the amount of data doubles.

# %%
def insertion_sort(a):
    a = list(a)
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def timed(func, data):
    start = time.perf_counter()
    try:
        func(data)
    except NotImplementedError:
        return None
    return (time.perf_counter() - start) * 1000


for n in [500, 1000, 2000]:
    data = [random.random() for _ in range(n)]
    row = [f"n = {n:>4}"]
    for label, func in [("insertion sort", insertion_sort), ("merge sort", merge_sort), ("built-in sorted", sorted)]:
        ms = timed(func, data)
        row.append(f"{label} {'(not written yet)' if ms is None else f'{ms:7.2f} ms'}")
    print("   ".join(row))

# %% [markdown]
# Each time n doubles, insertion sort takes about four times as long, while merge sort takes only a little more than twice as long.
# Python's built-in `sorted` uses Timsort, which combines merge sort and insertion sort and is written in C, so it is much faster.
#
# ## What's next
#
# - CPE problem: [our solution to UVa 10810](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10810_ultra_quicksort.py) (comments in Chinese)
# - LeetCode: [88. Merge Sorted Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0088_merge_sorted_array.py), [148. Sort List](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0148_sort_list.py), [493. Reverse Pairs](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0493_reverse_pairs.py) (our solutions; comments in Chinese)
# - The next notebook is `ch02c-bubble-sort.ipynb`: it looks at just two neighbors at a time, and you will get to know it again through the lens of inversions.
