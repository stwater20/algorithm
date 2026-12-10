# %% [markdown]
# # Augmenting Data Structures
#
# Companion article on the website: [Augmenting Data Structures](https://algorithm.sectools.tw/en/advanced-ds/augmenting/)
#
# 1. Getting ready: nodes that store an extra `size`, and interval nodes that store an extra `max`
# 2. Write `select` and `rank` yourself: which key is the k-th smallest, and what place am I in?
# 3. Write `left_rotate` yourself: how `size` has to change after a rotation
# 4. Write `interval_overlap` yourself: find an interval that overlaps the query
# 5. Challenge: booking a meeting room (LeetCode 729 My Calendar I)

# %% [include] _check.py

# %% [markdown]
# ## 1. Getting ready: storing a little extra in each node
#
# This notebook has two kinds of trees.
#
# - **Order-statistic tree**: an ordinary binary search tree where every node also stores `size`, "the number of nodes in the subtree rooted here."
#   The helper `size(x)` returns 0 when `x` is `None`, so you don't have to keep checking for empty children.
# - **Interval tree**: every node stores a closed interval `[lo, hi]` (both ends included), arranged as a binary search tree by `lo`,
#   and also stores `max`, "the latest end time of all the intervals in this subtree."
#
# To keep the code short, every insert here is an ordinary binary search tree insert with no red-black repair;
# as long as the data is shuffled before inserting, the tree won't get too tall. The website explains that the extra fields can be maintained just as well in a red-black tree.
# `show` prints a tree sideways: right subtree on top, left subtree below. Tilt your head 90 degrees to the left and it looks the way trees are usually drawn.

# %%
class Node:
    """A node of an order-statistic tree: it also stores size, the number of nodes in the subtree rooted here."""

    def __init__(self, key, left=None, right=None):
        self.key = key
        self.left = left
        self.right = right
        self.size = 1 + size(left) + size(right)

    def __repr__(self):
        return f"Node({self.key}, size={self.size})"


def size(x):
    """An empty subtree has size 0."""
    return x.size if x is not None else 0


def os_insert(root, key):
    """An ordinary binary search tree insert that adds one to size at every node along the way. Returns the root. Equal keys go right."""
    y, x = None, root
    while x is not None:
        x.size += 1                     # key will live in x's subtree
        y, x = x, (x.left if key < x.key else x.right)
    if y is None:
        return Node(key)
    if key < y.key:
        y.left = Node(key)
    else:
        y.right = Node(key)
    return root


def build_os(keys):
    root = None
    for k in keys:
        root = os_insert(root, k)
    return root


def balanced_os(sorted_keys):
    """Turn sorted keys into a well-balanced order-statistic tree (the middle key becomes the root)."""
    if not sorted_keys:
        return None
    m = (len(sorted_keys) - 1) // 2
    return Node(sorted_keys[m], balanced_os(sorted_keys[:m]), balanced_os(sorted_keys[m + 1:]))


def inorder_keys(x):
    return inorder_keys(x.left) + [x.key] + inorder_keys(x.right) if x is not None else []


def show(x, indent=0, label="root"):
    """Print the tree sideways, with each node's size after it."""
    if x is None:
        if indent == 0:
            print("(empty tree)")
        return
    show(x.right, indent + 1, "R")
    print("      " * indent + f"{label}─ {x.key} (s={x.size})")
    show(x.left, indent + 1, "L")


class INode:
    """A node of an interval tree: the closed interval [lo, hi], plus max = the latest end time in the subtree."""

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi
        self.left = self.right = None
        self.max = hi

    def __repr__(self):
        return f"[{self.lo}, {self.hi}]"


def it_insert(root, lo, hi):
    """Insert the interval [lo, hi] by its left endpoint lo, updating max along the way. Returns the root."""
    y, x = None, root
    while x is not None:
        x.max = max(x.max, hi)          # the new interval will live in x's subtree
        y, x = x, (x.left if lo < x.lo else x.right)
    if y is None:
        return INode(lo, hi)
    if lo < y.lo:
        y.left = INode(lo, hi)
    else:
        y.right = INode(lo, hi)
    return root


def build_it(intervals):
    root = None
    for lo, hi in intervals:
        root = it_insert(root, lo, hi)
    return root


def show_it(x, indent=0, label="root"):
    if x is None:
        if indent == 0:
            print("(empty tree)")
        return
    show_it(x.right, indent + 1, "R")
    print("      " * indent + f"{label}─ [{x.lo}, {x.hi}] (max {x.max})")
    show_it(x.left, indent + 1, "L")


example = balanced_os([8, 15, 21, 27, 33, 40, 46, 52, 59, 64, 71, 78])
show(example)
print()
SCHEDULE = [(1, 4), (3, 9), (6, 7), (9, 12), (11, 14), (13, 22), (16, 18), (20, 21), (24, 28), (26, 30)]
schedule = build_it([SCHEDULE[i] for i in (4, 1, 7, 0, 2, 5, 8, 3, 6, 9)])
show_it(schedule)

# %% [markdown]
# ## 2. `select` and `rank`
#
# - `select(x, k)`: return the node with the **k-th smallest** key in the subtree rooted at `x` (k starts at 1, and 1 ≤ k ≤ `size(x)` is guaranteed).
#   At each node, first compute `r = size(x.left) + 1`, which is x's place within this subtree:
#   if k equals r, it's x; if k is smaller, go left and keep k; if k is larger, go right and look for the (k − r)-th smallest instead.
# - `rank(root, key)`: return where `key` ranks in the whole tree, counting from the smallest (starting at 1); if `key` isn't in the tree, return `None`. In this exercise all keys are distinct.
#   Walk down from the root looking for `key`, counting "how many numbers are smaller than key" along the way: when you go right, x and its left subtree are all smaller than key, so add them in;
#   when you go left, add nothing; when you find key, add its own left subtree and itself.
#
# Both functions walk a single path down from the root, so they take O(h) time.

# %% site
def select(x, k):
    """Return the node with the k-th smallest key in the subtree rooted at x (k starts at 1)."""
    ### BEGIN SOLUTION
    while True:
        r = size(x.left) + 1            # x is the r-th smallest in this subtree
        if k == r:
            return x
        if k < r:
            x = x.left                  # the answer is on the left, where it's also the k-th smallest
        else:
            k -= r                      # skip the left subtree and x itself, r in all
            x = x.right
    ### END SOLUTION


def rank(root, key):
    """Return where key ranks in the whole tree, counting from the smallest (starting at 1); return None if it isn't there."""
    ### BEGIN SOLUTION
    r, x = 0, root
    while x is not None:
        if key < x.key:
            x = x.left                  # x and its right subtree are larger than key: add nothing
        elif key > x.key:
            r += size(x.left) + 1       # x and its left subtree are smaller than key
            x = x.right
        else:
            return r + size(x.left) + 1
    return None
    ### END SOLUTION

# %%
EXAMPLE_KEYS = [8, 15, 21, 27, 33, 40, 46, 52, 59, 64, 71, 78]
check(lambda keys, k: select(balanced_os(keys), k).key, [
    ((EXAMPLE_KEYS, 1), 8),
    ((EXAMPLE_KEYS, 5), 33),
    ((EXAMPLE_KEYS, 7), 46),
    ((EXAMPLE_KEYS, 12), 78),
    (([42], 1), 42),
    (([1, 2, 3, 4, 5, 6, 7], 6), 6),
], name="select (the tree from the website)")
check(lambda keys, key: rank(balanced_os(keys), key), [
    ((EXAMPLE_KEYS, 8), 1),
    ((EXAMPLE_KEYS, 46), 7),
    ((EXAMPLE_KEYS, 78), 12),
    ((EXAMPLE_KEYS, 59), 9),
    ((EXAMPLE_KEYS, 50), None),
    (([], 3), None),
], name="rank (the tree from the website)")


def make_os_case(rng):
    n = rng.randint(1, 60)
    keys = rng.sample(range(200), n)
    k = rng.randint(1, n)
    probe = rng.choice(keys) if rng.random() < 0.7 else rng.randrange(200)
    return (keys, k, probe)


def os_answers(keys, k, probe):
    ordered = sorted(keys)
    return (ordered[k - 1], ordered.index(probe) + 1 if probe in ordered else None)


check(lambda keys, k, probe: (select(build_os(keys), k).key, rank(build_os(keys), probe)),
      random_cases(make_os_case, os_answers), name="select + rank (random trees)")

# %% [markdown]
# ## 3. Keeping `size` correct during a rotation
#
# A red-black tree rotates while it repairs itself, and `size` must still be correct afterwards. Write `left_rotate(x)`: x's right child y moves up,
# x becomes y's left child, and y's old left subtree β moves over to x's right. Return y, the new root of this subtree (the caller hooks it back up to the parent).
#
# Think about which nodes' `size` changes. The total number of nodes in the subtree is the same, so **y's new size is x's old size**;
# x is now left with only α, β and itself, so recompute it from its children's sizes. Every other node's subtree is unchanged, so leave it alone.
# Watch the order: hand x's old size to y first, then recompute x.

# %% site
def left_rotate(x):
    """Rotate left at x (x.right is guaranteed not to be None) and return the new subtree root, keeping size correct."""
    ### BEGIN SOLUTION
    y = x.right
    x.right = y.left                    # β moves over to x's right
    y.left = x                          # x becomes y's left child
    y.size = x.size                     # the subtree's node count hasn't changed
    x.size = size(x.left) + size(x.right) + 1
    return y
    ### END SOLUTION

# %%
def to_sized(x):
    """Turn the tree into nested (key, size, left, right) tuples, to compare shape and sizes easily."""
    return None if x is None else (x.key, x.size, to_sized(x.left), to_sized(x.right))


def rotate_at(root, key):
    """Find the node holding key, call left_rotate, then hook the new subtree root back under the parent."""
    parent, x = None, root
    while x.key != key:
        parent, x = x, (x.left if key < x.key else x.right)
    y = left_rotate(x)
    if parent is None:
        return y
    if parent.left is x:
        parent.left = y
    else:
        parent.right = y
    return root


def rotate_brute(keys, key):
    """The reference answer: look only at the shape, rotate, then recompute every size from scratch."""
    def shape(x):
        return None if x is None else [x.key, shape(x.left), shape(x.right)]

    def rot(t):
        if t[0] == key:
            k, a, (yk, b, c) = t
            return [yk, [k, a, b], c]
        if key < t[0]:
            return [t[0], rot(t[1]), t[2]]
        return [t[0], t[1], rot(t[2])]

    def sized(t):
        if t is None:
            return None
        left, right = sized(t[1]), sized(t[2])
        return (t[0], 1 + (left[1] if left else 0) + (right[1] if right else 0), left, right)

    return sized(rot(shape(build_os(keys))))


check(lambda keys, key: to_sized(rotate_at(build_os(keys), key)), [
    (([2, 1, 4, 3, 5], 2), (4, 5, (2, 3, (1, 1, None, None), (3, 1, None, None)), (5, 1, None, None))),
    (([1, 2], 1), (2, 2, (1, 1, None, None), None)),
    (([10, 5, 20, 15, 30, 12], 10), rotate_brute([10, 5, 20, 15, 30, 12], 10)),
    (([10, 5, 7, 20], 5), rotate_brute([10, 5, 7, 20], 5)),
], name="left_rotate (fixed examples)")


def make_rotate_case(rng):
    while True:
        keys = rng.sample(range(100), rng.randint(2, 30))
        stack, cands = [build_os(keys)], []
        while stack:
            x = stack.pop()
            if x.right is not None:
                cands.append(x.key)         # only nodes with a right child can rotate left
            stack += [c for c in (x.left, x.right) if c is not None]
        if cands:
            return (keys, rng.choice(cands))


check(lambda keys, key: to_sized(rotate_at(build_os(keys), key)),
      random_cases(make_rotate_case, rotate_brute), name="left_rotate (random trees)")

# %% [markdown]
# ## 4. `interval_overlap`: find an overlapping interval
#
# `interval_overlap(root, lo, hi)` returns **any** node in the tree whose interval overlaps the query `[lo, hi]`; if there is none, it returns `None`.
# Two closed intervals `[a, b]` and `[lo, hi]` overlap exactly when `a <= hi and lo <= b`.
#
# Start at the root. As long as the current node doesn't overlap, pick a direction:
# if the left child exists and the left subtree's `max` is not less than `lo`, go left; otherwise go right. Reaching `None` means there's no overlap.
#
# The website explains why, when going left finds nothing, the right side can't have anything either. Only one path is walked, so this takes O(h) time.

# %% site
def overlaps(x, lo, hi):
    """Does node x's interval intersect [lo, hi]?"""
    return x.lo <= hi and lo <= x.hi


def interval_overlap(root, lo, hi):
    """Return any node that overlaps [lo, hi], or None if there isn't one."""
    ### BEGIN SOLUTION
    x = root
    while x is not None and not overlaps(x, lo, hi):
        if x.left is not None and x.left.max >= lo:
            x = x.left                  # something on the left lasts past lo
        else:
            x = x.right                 # everything on the left ends before lo
    return x
    ### END SOLUTION

# %%
def search_report(intervals, lo, hi):
    """Return (found one?, is what we found really overlapping and in the tree?)."""
    root = build_it(intervals)
    x = interval_overlap(root, lo, hi)
    if x is None:
        return (False, True)
    return (True, (x.lo, x.hi) in intervals and overlaps(x, lo, hi))


def search_brute(intervals, lo, hi):
    return (any(a <= hi and lo <= b for a, b in intervals), True)


ORDER = [SCHEDULE[i] for i in (4, 1, 7, 0, 2, 5, 8, 3, 6, 9)]
check(lambda lo, hi: interval_overlap(build_it(ORDER), lo, hi), [
    ((23, 23), None),
    ((31, 40), None),
    ((0, 0), None),
], name="interval_overlap (queries that miss)")
check(lambda lo, hi: repr(interval_overlap(build_it(ORDER), lo, hi)), [
    ((15, 16), "[13, 22]"),
    ((22, 23), "[13, 22]"),
    ((5, 5), "[3, 9]"),
    ((29, 35), "[26, 30]"),
], name="interval_overlap (the intervals from the website)")


def make_interval_case(rng):
    intervals = []
    for _ in range(rng.randint(0, 25)):
        a = rng.randint(0, 60)
        intervals.append((a, a + rng.randint(0, 8)))
    lo = rng.randint(-5, 70)
    return (intervals, lo, lo + rng.randint(0, 6))


check(search_report, random_cases(make_interval_case, search_brute, count=400), name="interval_overlap (random intervals)")

# %% [markdown]
# ## 5. Challenge: booking a meeting room (the LeetCode 729 My Calendar I problem)
#
# Write a `MyCalendar` class. `book(start, end)` tries to book the time `[start, end)` (start included, end not included; start < end, both integers):
# if it overlaps any booking that already succeeded, reject it and return `False`; otherwise record it and return `True`.
#
# Hint: use the interval tree from above. For integers, `[start, end)` contains exactly the same time points as the closed interval `[start, end - 1]`,
# so first check with `interval_overlap`, and if there's no overlap, add it with `it_insert`. Each booking takes O(h).

# %%
class MyCalendar:
    def __init__(self):
        ### BEGIN SOLUTION
        self.root = None
        ### END SOLUTION

    def book(self, start, end):
        ### BEGIN SOLUTION
        if interval_overlap(self.root, start, end - 1) is not None:
            return False                # clashes with a slot that's already booked
        self.root = it_insert(self.root, start, end - 1)
        return True
        ### END SOLUTION

# %%
def run_calendar(requests):
    cal = MyCalendar()
    return [cal.book(s, e) for s, e in requests]


def calendar_brute(requests):
    booked, out = [], []
    for s, e in requests:
        ok = all(e <= a or b <= s for a, b in booked)
        out.append(ok)
        if ok:
            booked.append((s, e))
    return out


check(run_calendar, [
    (([(3, 8), (6, 9), (8, 12)],), [True, False, True]),          # ending at 8 and starting at 8 don't clash
    (([(5, 6), (5, 6), (4, 5), (6, 7)],), [True, False, True, True]),
    (([(0, 100), (50, 51), (100, 101), (-5, 0)],), [True, False, True, True]),
    (([],), []),
], name="MyCalendar (worked examples)")


def make_calendar_case(rng):
    reqs = []
    for _ in range(rng.randint(0, 40)):
        s = rng.randint(0, 100)
        reqs.append((s, s + rng.randint(1, 12)))
    return (reqs,)


check(run_calendar, random_cases(make_calendar_case, calendar_brute, count=300), name="MyCalendar (random bookings)")

# %% [markdown]
# ## What's next
#
# - LeetCode: [729. My Calendar I](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0729_my_calendar_i.py) (solution comments are in Chinese)
# - For more order-statistics practice, go back and rewrite LeetCode 230 (Kth Smallest Element in a BST) with the `select` idea: once every node stores its subtree size, you don't have to traverse the whole tree.
# - The next notebook is `ch18-b-trees.ipynb`: put many keys in one node to make the tree short and wide, a good fit for data stored on disk.
