# %% [markdown]
# # Heapsort
#
# Companion article: [Heapsort](https://algorithm.sectools.tw/en/sorting/heapsort/)
#
# 1. Seeing an array as a tree: where parents and children live
# 2. Write `sift_down` yourself
# 3. Write `build_max_heap` and `heap_sort` yourself
# 4. Write a max-heap priority queue yourself: `heap_push`, `heap_pop_max`
# 5. Challenge: numbers arrive one at a time; report the k-th largest after each one (LeetCode 703 style)
# 6. Small experiment: does building a heap bottom-up really take only O(n)?

# %% [include] _check.py

# %% [markdown]
# ## 1. Seeing an array as a tree
#
# With positions counted from 0, the children of position `k` are at `2k + 1` and `2k + 2`, and its parent is at `(k - 1) // 2`.
# Below, we print a max-heap level by level, then list the children of every position.

# %%
import heapq


def parent(k):
    return (k - 1) // 2


def children(k, n):
    """The children (positions) of position k in a heap of length n."""
    return [c for c in (2 * k + 1, 2 * k + 2) if c < n]


def show_tree(a):
    """Print the array level by level to see which tree it corresponds to."""
    level, start = 0, 0
    while start < len(a):
        row = a[start:start + 2 ** level]
        print(f"Level {level} (positions {start}-{start + len(row) - 1}): {row}")
        start += 2 ** level
        level += 1


def is_max_heap(a, n=None):
    """Whether the first n numbers of a form a max-heap: no parent is smaller than its children."""
    n = len(a) if n is None else n
    return all(a[parent(k)] >= a[k] for k in range(1, n))


demo = [9, 4, 7, 3, 1, 2]
show_tree(demo)
for k in range(len(demo)):
    kids = [demo[c] for c in children(k, len(demo))]
    print(f"{demo[k]} at position {k}: children are {kids if kids else '(none, it is a leaf)'}")
print("Is it a max-heap?", is_max_heap(demo))

# %% [markdown]
# ## 2. Write `sift_down` yourself
#
# Assumption: both subtrees under position `i` are already max-heaps; only `a[i]` itself might be too small.
# Method: find the larger child. If `a[i]` is smaller than it, swap them, then continue from the new position until no swap is needed or there are no children left.
#
# Only look at `a[0..n-1]` (treat everything from `n` on as if it isn't there), and return the total number of swaps. The experiment in section 6 uses it.

# %% site
def sift_down(a, i, n):
    """Sift a[i] down to its proper place within a[0..n-1] (modifies a directly); return the number of swaps."""
    ### BEGIN SOLUTION
    swaps = 0
    while 2 * i + 1 < n:                    # i still has a child
        c = 2 * i + 1                       # assume the left child is larger
        if c + 1 < n and a[c + 1] > a[c]:
            c += 1                          # the right child is larger
        if a[c] <= a[i]:
            break                           # the max-heap rule already holds
        a[i], a[c] = a[c], a[i]
        i = c
        swaps += 1
    return swaps
    ### END SOLUTION

# %%
def subtree(i, n):
    """All positions under position i (including i)."""
    out, todo = [], [i]
    while todo:
        k = todo.pop()
        if k < n:
            out.append(k)
            todo += [2 * k + 1, 2 * k + 2]
    return set(out)


def sift_down_works(a, i, n):
    """Call your sift_down and check that everything under i became a max-heap, and no other position was touched."""
    before = list(a)
    sift_down(a, i, n)
    inside = subtree(i, n)
    return (sorted(a) == sorted(before)
            and all(a[k] == before[k] for k in range(len(a)) if k not in inside)
            and all(a[parent(k)] >= a[k] for k in inside if k != i))


def make_sift_case(rng):
    """First build a valid max-heap, then replace one position with a random number (usually too small)."""
    a = [-x for x in (rng.randint(0, 50) for _ in range(rng.randint(1, 20)))]
    heapq.heapify(a)                        # a min-heap of the negated numbers is a max-heap of the originals
    a = [-x for x in a]
    i = rng.randint(0, len(a) - 1)
    a[i] = rng.randint(0, 50)
    return (a, i, len(a))


# First, the swap counts: 1 swaps with 9, then with 7, so 2 swaps in total
check(sift_down, [
    (([1, 9, 8, 7, 6, 5, 4], 0, 7), 2),
    (([9, 8, 7], 0, 3), 0),
    (([5], 0, 1), 0),
    (([2, 1, 30, 40], 0, 2), 0),            # only the first 2 count: 2's only child is 1
])
check(sift_down_works, random_cases(make_sift_case, lambda a, i, n: True), name="sift_down")

# %% [markdown]
# ## 3. Write `build_max_heap` and `heap_sort` yourself
#
# - Building: start at the last position with a child, `n // 2 - 1`, and work backward, calling `sift_down` once for each position.
# - Sorting: swap the root (the maximum) with the heap's last slot, shrink the heap by one, then `sift_down` the root. Repeat until one number is left.

# %% site
def build_max_heap(a):
    """Rearrange a into a max-heap in place, and return a."""
    ### BEGIN SOLUTION
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):     # bottom-up
        sift_down(a, i, n)
    return a
    ### END SOLUTION


def heap_sort(a):
    """Sort a from small to large with heapsort (in place), and return a."""
    ### BEGIN SOLUTION
    build_max_heap(a)
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]         # move the largest to the heap's last slot
        sift_down(a, 0, end)                # heap shrinks by one; repair the root
    return a
    ### END SOLUTION

# %%
def build_works(a):
    b = build_max_heap(list(a))
    return b is not None and is_max_heap(b) and sorted(b) == sorted(a)


check(build_works, [(([],), True), (([2, 9, 4, 7, 1, 8],), True), (([1, 2, 3, 4, 5, 6, 7],), True)], name="build_max_heap")
check(build_works, random_cases(lambda rng: ([rng.randint(0, 30) for _ in range(rng.randint(0, 30))],), lambda a: True),
      name="build_max_heap")
check(heap_sort, [
    (([],), []),
    (([7],), [7]),
    (([4, 1, 7, 3, 9, 2],), [1, 2, 3, 4, 7, 9]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([5, 4, 3, 2, 1],), [1, 2, 3, 4, 5]),
])
check(heap_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],), sorted))

# %% [markdown]
# ## 4. A max-heap priority queue
#
# - `heap_push(h, x)`: append `x` at the end, and as long as it is larger than its parent, swap it upward (float up).
# - `heap_pop_max(h)`: remember the root, move the last number to the root, shorten the list by one, then `sift_down`. If the heap is empty, return `None`.
#
# The test simulates a series of operations and checks after every step that `h` is still a max-heap.

# %%
def heap_push(h, x):
    """Put x into the max-heap h (modifies h directly)."""
    ### BEGIN SOLUTION
    h.append(x)
    k = len(h) - 1
    while k > 0 and h[(k - 1) // 2] < h[k]:
        p = (k - 1) // 2
        h[k], h[p] = h[p], h[k]             # larger than the parent: swap upward
        k = p
    ### END SOLUTION


def heap_pop_max(h):
    """Remove and return the maximum of the max-heap h (modifies h directly); return None if h is empty."""
    ### BEGIN SOLUTION
    if not h:
        return None
    top = h[0]
    last = h.pop()
    if h:
        h[0] = last                         # move the last item to the root
        sift_down(h, 0, len(h))
    return top
    ### END SOLUTION

# %%
def run_ops(ops):
    """Run the operations in order: ('push', x) or ('pop',). Return the result of every pop; if the list stops being a heap after some step, return 'no longer a heap'."""
    h, out = [], []
    for op in ops:
        if op[0] == "push":
            heap_push(h, op[1])
        else:
            out.append(heap_pop_max(h))
        if not is_max_heap(h):
            return "no longer a heap"
    return out


def run_ops_brute(ops):
    """For comparison: an ordinary list, finding the maximum on every pop."""
    items, out = [], []
    for op in ops:
        if op[0] == "push":
            items.append(op[1])
        else:
            out.append(items.pop(items.index(max(items))) if items else None)
    return out


def make_ops(rng):
    return ([("push", rng.randint(0, 40)) if rng.random() < 0.6 else ("pop",) for _ in range(rng.randint(1, 40))],)


check(run_ops, [
    (([("pop",)],), [None]),
    (([("push", 3), ("push", 8), ("push", 5), ("pop",), ("pop",), ("pop",), ("pop",)],), [8, 5, 3, None]),
    (([("push", 4), ("push", 4), ("pop",), ("push", 9), ("pop",), ("pop",)],), [4, 9, 4]),
], name="heap_push / heap_pop_max")
check(run_ops, random_cases(make_ops, run_ops_brute), name="heap_push / heap_pop_max")

# %% [markdown]
# ## 5. Challenge: the k-th largest, at every moment
#
# Numbers arrive one at a time. After each arrival, report "the k-th largest number so far" (report `None` while there are fewer than k numbers).
# This is the pattern of LeetCode [703. Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/);
# [347. Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) uses the same idea.
#
# Hint: use Python's `heapq` (a min-heap) to keep "the current top k". The root `h[0]` is the k-th largest, which is also the cutoff.
# When a new number beats the cutoff, replace the cutoff with `heapq.heapreplace`. Each number costs only O(log k).

# %%
def kth_largest_stream(k, stream):
    """Return a list whose i-th element is the k-th largest among the first i + 1 numbers of stream (None if there are fewer than k)."""
    ### BEGIN SOLUTION
    h = []                                  # a min-heap of at most k items: the current top k
    out = []
    for x in stream:
        if len(h) < k:
            heapq.heappush(h, x)
        elif x > h[0]:
            heapq.heapreplace(h, x)         # kick out the cutoff and let the new number in
        out.append(h[0] if len(h) == k else None)
    return out
    ### END SOLUTION

# %%
def kth_largest_brute(k, stream):
    out = []
    for i in range(len(stream)):
        seen = sorted(stream[:i + 1], reverse=True)
        out.append(seen[k - 1] if len(seen) >= k else None)
    return out


check(kth_largest_stream, [
    ((1, []), []),
    ((1, [3, 1, 4]), [3, 3, 4]),
    ((3, [5, 2, 8, 1, 9, 6]), [None, None, 2, 2, 5, 6]),
    ((2, [7, 7, 7]), [None, 7, 7]),
])
check(kth_largest_stream, random_cases(
    lambda rng: (rng.randint(1, 5), [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]),
    kth_largest_brute,
))

# %% [markdown]
# ## 6. Small experiment: does building a heap bottom-up really take only O(n)?
#
# We take data that is already sorted from small to large (the hardest case for a max-heap) and compare the number of swaps for two ways of building a heap:
#
# - Bottom-up: using your `sift_down`.
# - Inserting one at a time: every new number has to float up (here we write a separate version that counts the swaps).

# %%
def swaps_bottom_up(data):
    a, total = list(data), 0
    for i in range(len(a) // 2 - 1, -1, -1):
        total += sift_down(a, i, len(a))
    return total


def swaps_one_by_one(data):
    h, total = [], 0
    for x in data:
        h.append(x)
        k = len(h) - 1
        while k > 0 and h[(k - 1) // 2] < h[k]:
            h[k], h[(k - 1) // 2] = h[(k - 1) // 2], h[k]
            k = (k - 1) // 2
            total += 1
    return total


try:
    for n in [1000, 10000, 100000]:
        data = list(range(n))
        up, one = swaps_bottom_up(data), swaps_one_by_one(data)
        print(f"n = {n:>6}: bottom-up {up:>8,} swaps (about {up / n:.2f} n); one at a time {one:>9,} swaps (about {one / n:.2f} n)")
except (NotImplementedError, TypeError):
    print("✏️ Finish sift_down above first (remember to return the number of swaps), then come back and run this cell.")

# %% [markdown]
# The bottom-up swap count always stays below n, and when n grows 10 times, the count grows about 10 times too: that's O(n).
# With one-at-a-time insertion, each number floats up about log n levels on average, so the ratio to n slowly keeps growing: that's O(n log n).
#
# ## What's next
#
# - LeetCode: [347. Top K Frequent Elements](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0347_top_k_frequent_elements.py), [703. Kth Largest Element in a Stream](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0703_kth_largest_element_in_a_stream.py), [215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py) (solution comments are in Chinese)
# - The next notebook is `ch07-quick-sort.ipynb`: a completely different idea, where you first split into two groups and then sort each one.
