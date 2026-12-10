# %% [markdown]
# # B-Trees
#
# Companion article on the website: [B-Trees](https://algorithm.sectools.tw/en/advanced-ds/b-trees/)
#
# 1. Getting ready: B-tree nodes, printing the whole tree, and a helper that checks the rules
# 2. Write `search` yourself: find a key, and count how many nodes you read along the way
# 3. Write `split_child` yourself: split a full child into two halves
# 4. Write `insert` yourself: walk down, splitting any full node before you step into it
# 5. Challenge: the range query `range_keys` (the LeetCode 938 problem type)
# 6. A small experiment: as t grows, how short does the tree get?

# %% [include] _check.py

# %% [markdown]
# ## 1. Getting ready: nodes, printing the tree, checking the rules
#
# We describe a B-tree by its "minimum degree" t (t ≥ 2):
#
# - Each node's `keys` are sorted from smallest to largest, with at most 2t − 1 of them; every node except the root has at least t − 1.
# - A node that isn't a leaf has exactly one more entry in `children` than in `keys`; the keys under the i-th child all lie between `keys[i − 1]` and `keys[i]`.
# - All the leaves are on the same level.
#
# The cell below sets up the node class and a few helpers. You don't need to change anything; just run it.

# %%
class Node:
    """A B-tree node: keys are sorted from smallest to largest; if it isn't a leaf, children has one more entry than keys."""

    def __init__(self, leaf=True):
        self.leaf = leaf
        self.keys = []
        self.children = []


class BTree:
    """A B-tree with minimum degree t. It starts with just an empty root (which is also a leaf)."""

    def __init__(self, t):
        if t < 2:
            raise ValueError("t must be at least 2")
        self.t = t
        self.root = Node(leaf=True)


def show(tree):
    """Print the whole tree one level at a time."""
    level, depth = [tree.root], 0
    while level:
        print(f"Level {depth}: " + "   ".join("[" + " ".join(map(str, x.keys)) + "]" for x in level))
        level = [c for x in level for c in x.children]
        depth += 1


def make_tree(t, layout):
    """Assemble a tree directly from nested (keys, [children]) pairs, handy for tests."""
    def build(spec):
        keys, kids = spec
        x = Node(leaf=not kids)
        x.keys = list(keys)
        x.children = [build(k) for k in kids]
        return x
    tree = BTree(t)
    tree.root = build(layout)
    return tree


def to_layout(x):
    """Turn a node back into the (keys, [children]) form, handy for checking whether two trees look the same."""
    return (list(x.keys), [to_layout(c) for c in x.children])


def inorder(tree):
    """List every key in the tree from smallest to largest."""
    out = []

    def walk(x):
        for i, k in enumerate(x.keys):
            if not x.leaf:
                walk(x.children[i])
            out.append(k)
        if not x.leaf:
            walk(x.children[-1])
    walk(tree.root)
    return out


def is_valid(tree):
    """Check every B-tree rule; return True if they all hold."""
    t, leaf_depths = tree.t, set()

    def ok(x, depth, lo, hi, is_root):
        n = len(x.keys)
        if n > 2 * t - 1 or (not is_root and n < t - 1) or (is_root and n == 0 and not x.leaf):
            return False
        if any(x.keys[i] >= x.keys[i + 1] for i in range(n - 1)):
            return False
        if any((lo is not None and k <= lo) or (hi is not None and k >= hi) for k in x.keys):
            return False
        if x.leaf:
            leaf_depths.add(depth)
            return not x.children
        if len(x.children) != n + 1:
            return False
        bounds = [lo] + x.keys + [hi]
        return all(ok(c, depth + 1, bounds[i], bounds[i + 1], False) for i, c in enumerate(x.children))

    return ok(tree.root, 0, None, None, True) and len(leaf_depths) <= 1


def random_btree(rng, t, height=None):
    """Generate a random valid B-tree: pick the shape first, then fill in sorted keys in inorder."""
    height = rng.randint(0, 2) if height is None else height

    def shape(depth, is_root):
        x = Node(leaf=(depth == height))
        if x.leaf:
            x.keys = [None] * rng.randint(1 if is_root else t - 1, 2 * t - 1)
        else:
            x.children = [shape(depth + 1, False) for _ in range(rng.randint(2 if is_root else t, 2 * t))]
            x.keys = [None] * (len(x.children) - 1)
        return x

    root = shape(0, True)
    slots = []

    def collect(x):
        for i in range(len(x.keys)):
            if not x.leaf:
                collect(x.children[i])
            slots.append((x, i))
        if not x.leaf:
            collect(x.children[-1])
    collect(root)
    values = sorted(rng.sample(range(1, 10 * len(slots) + 10), len(slots)))
    for (x, i), v in zip(slots, values):
        x.keys[i] = v
    tree = BTree(t)
    tree.root = root
    return tree


SAMPLE = make_tree(2, ([30, 60], [([10, 20], []), ([40, 50], []), ([70, 80, 90], [])]))
show(SAMPLE)
print("Follows the rules?", is_valid(SAMPLE), "  In order:", inorder(SAMPLE))

# %% [markdown]
# ## 2. Write `search` yourself
#
# Start at the root: scan the node from left to right for the first key that is "not smaller than k." If it equals k, you've found it;
# otherwise, if this node is a leaf, k isn't there; if not, go down into the matching child.
#
# In a real database, each node you reach means "reading one block from disk." Return `(found it?, number of nodes read)`.

# %% site
def search(tree, k):
    """Look for k in the B-tree and return (True or False, number of nodes read)."""
    ### BEGIN SOLUTION
    x, reads = tree.root, 0
    while True:
        reads += 1                      # read one node (one disk read)
        i = 0
        while i < len(x.keys) and k > x.keys[i]:
            i += 1
        if i < len(x.keys) and x.keys[i] == k:
            return True, reads
        if x.leaf:
            return False, reads
        x = x.children[i]               # only this child can hold k
    ### END SOLUTION

# %%
def depth_and_height(tree, k):
    """For comparison: the depth of the node holding k (None if it isn't in the tree), and the height of the whole tree."""
    level, depth, where = [tree.root], 0, None
    while True:
        if where is None and any(k in x.keys for x in level):
            where = depth
        if level[0].leaf:
            return where, depth
        level = [c for x in level for c in x.children]
        depth += 1


def expected_search(tree, k):
    where, height = depth_and_height(tree, k)
    return (True, where + 1) if where is not None else (False, height + 1)


def make_search_case(rng):
    tree = random_btree(rng, rng.randint(2, 4))
    keys = inorder(tree)
    k = rng.choice(keys) if rng.random() < 0.6 else rng.randint(0, max(keys) + 5)
    return (tree, k)


check(search, [
    ((SAMPLE, 30), (True, 1)),
    ((SAMPLE, 50), (True, 2)),
    ((SAMPLE, 55), (False, 2)),
    ((SAMPLE, 95), (False, 2)),
    ((BTree(3), 7), (False, 1)),
])
check(search, random_cases(make_search_case, expected_search))

# %% [markdown]
# ## 3. Write `split_child` yourself
#
# `x.children[i]` is already full (exactly 2t − 1 keys), and `x` itself isn't full yet. Split that child into two halves:
#
# - The key in the middle (index t − 1, counting from 0) moves up into `x`, at position `x.keys[i]`;
# - the t − 1 keys to its left stay in the original node, and the t − 1 keys to its right go into a new node, which becomes `x.children[i + 1]`;
# - if the child isn't a leaf, its 2t children are divided half and half too.

# %% site
def split_child(tree, x, i):
    """x.children[i] is full: split it into two halves and move the median up into x."""
    ### BEGIN SOLUTION
    t = tree.t
    y = x.children[i]
    z = Node(leaf=y.leaf)
    median = y.keys[t - 1]
    z.keys = y.keys[t:]                 # the right half's t − 1 keys
    y.keys = y.keys[:t - 1]             # the left half's t − 1 keys
    if not y.leaf:
        z.children = y.children[t:]     # the children are divided half and half too
        y.children = y.children[:t]
    x.keys.insert(i, median)            # the median moves up
    x.children.insert(i + 1, z)
    ### END SOLUTION

# %%
def split_result(t, layout, i):
    tree = make_tree(t, layout)
    split_child(tree, tree.root, i)
    return to_layout(tree.root)


def split_keeps_rules(t, layout, i):
    """After the split: every rule still holds, no key is lost, the parent has one more key, and each half has t − 1 keys."""
    tree = make_tree(t, layout)
    before = inorder(tree)
    n = len(tree.root.keys)
    split_child(tree, tree.root, i)
    root = tree.root
    return (is_valid(tree) and inorder(tree) == before and len(root.keys) == n + 1
            and len(root.children[i].keys) == t - 1 and len(root.children[i + 1].keys) == t - 1)


def make_split_case(rng):
    """The parent isn't full and the i-th child is exactly full; the children may be leaves, or have one more level of leaves below."""
    t = rng.randint(2, 4)
    leafy = rng.random() < 0.5
    n_kids = rng.randint(1, 2 * t - 1)          # the parent has at most 2t − 2 keys, so there's room
    i = rng.randrange(n_kids)

    def node(full, leaf):
        count = 2 * t - 1 if full else rng.randint(t - 1, 2 * t - 1)
        kids = [] if leaf else [node(False, True) for _ in range(count + 1)]
        return ([None] * count, kids)

    layout = ([None] * (n_kids - 1), [node(j == i, leafy) for j in range(n_kids)])
    counter = [10]

    def fill(spec):                             # fill in 10, 20, 30, ... in inorder
        keys, kids = spec
        for j in range(len(keys)):
            if kids:
                fill(kids[j])
            keys[j] = counter[0]
            counter[0] += 10
        if kids:
            fill(kids[-1])
    fill(layout)
    return (t, layout, i)


check(split_result, [
    ((2, ([20], [([10], []), ([30, 40, 50], [])]), 1), ([20, 40], [([10], []), ([30], []), ([50], [])])),
    ((2, ([50], [([10, 20, 30], []), ([60], [])]), 0), ([20, 50], [([10], []), ([30], []), ([60], [])])),
    ((3, ([], [([1, 2, 3, 4, 5], [])]), 0), ([3], [([1, 2], []), ([4, 5], [])])),
], name="split_child")
check(split_keeps_rules, random_cases(make_split_case, lambda t, layout, i: True), name="split_child")

# %% [markdown]
# ## 4. Write `insert` yourself
#
# This is the most important B-tree operation. The approach is "walk all the way down, splitting before you step":
#
# 1. If the root is already full, first make a new empty root, make the old root its only child, and call `split_child` on it. This is the only place the tree grows taller.
# 2. Walk down from the root. At each node, find the child k should go to; if that child is already full, call `split_child` first,
#    then check whether k should go to the left half or the right half of the split.
# 3. When you reach a leaf, insert k in sorted order. Every full node along the way was already split, so there's guaranteed to be room here.
#
# The keys in the test data are all distinct.

# %% site
def insert(tree, k):
    """Insert k into the B-tree (k isn't in the tree yet)."""
    ### BEGIN SOLUTION
    t = tree.t
    if len(tree.root.keys) == 2 * t - 1:     # the root is full: the tree grows a level
        old = tree.root
        tree.root = Node(leaf=False)
        tree.root.children.append(old)
        split_child(tree, tree.root, 0)
    x = tree.root
    while not x.leaf:
        i = 0
        while i < len(x.keys) and k > x.keys[i]:
            i += 1
        if len(x.children[i].keys) == 2 * t - 1:
            split_child(tree, x, i)          # split first, then go down
            if k > x.keys[i]:
                i += 1
        x = x.children[i]
    i = 0
    while i < len(x.keys) and k > x.keys[i]:
        i += 1
    x.keys.insert(i, k)                      # the leaf is sure to have room
    ### END SOLUTION

# %%
def build(t, keys):
    tree = BTree(t)
    for k in keys:
        insert(tree, k)
    return tree


def insert_layout(t, keys):
    return to_layout(build(t, keys).root)


def insert_summary(t, keys):
    tree = build(t, keys)
    return is_valid(tree), inorder(tree)


check(insert_layout, [
    ((2, [5, 15, 25, 35, 45, 55]), ([15, 35], [([5], []), ([25], []), ([45, 55], [])])),
    ((2, [7]), ([7], [])),
    ((3, [4, 2, 5, 1, 3]), ([1, 2, 3, 4, 5], [])),
    ((3, [4, 2, 5, 1, 3, 6]), ([3], [([1, 2], []), ([4, 5, 6], [])])),
], name="insert")
check(insert_summary, random_cases(
    lambda rng: (rng.randint(2, 5), rng.sample(range(1000), rng.randint(0, 150))),
    lambda t, keys: (True, sorted(keys)),
), name="insert")

# %% [markdown]
# ## 5. Challenge: the range query `range_keys`
#
# One of the most common database questions is "find all the data between lo and hi," such as the orders from a particular week.
# Return every key k in the tree with lo ≤ k ≤ hi (from smallest to largest).
#
# Requirement: don't walk the whole tree. If every key under some child is smaller than lo, or every one is larger than hi, skip that child entirely.
# That way you visit only O(h + number of results) nodes. The same problem type on a binary search tree is
# LeetCode [938. Range Sum of BST](https://leetcode.com/problems/range-sum-of-bst/): just change "collect" to "add up."
#
# Hint: in node x, every key under the i-th child lies between `keys[i − 1]` and `keys[i]`.

# %%
def range_keys(tree, lo, hi):
    """Return every key k in the B-tree with lo ≤ k ≤ hi (from smallest to largest), visiting only the nodes that matter."""
    ### BEGIN SOLUTION
    out = []

    def walk(x):
        for i, k in enumerate(x.keys):
            if not x.leaf and k > lo:       # the i-th child's keys are all smaller than k, so answers are possible only if k > lo
                walk(x.children[i])
            if lo <= k <= hi:
                out.append(k)
            if k > hi:                      # later keys and children are all bigger, so stop looking
                return
        if not x.leaf:
            walk(x.children[-1])
    walk(tree.root)
    return out
    ### END SOLUTION

# %%
def make_range_case(rng):
    tree = random_btree(rng, rng.randint(2, 4))
    keys = inorder(tree)
    a, b = rng.randint(0, max(keys) + 5), rng.randint(0, max(keys) + 5)
    return (tree, min(a, b), max(a, b))


check(range_keys, [
    ((SAMPLE, 25, 75), [30, 40, 50, 60, 70]),
    ((SAMPLE, 0, 5), []),
    ((SAMPLE, 90, 90), [90]),
    ((SAMPLE, 1, 100), [10, 20, 30, 40, 50, 60, 70, 80, 90]),
])
check(range_keys, random_cases(make_range_case, lambda tree, lo, hi: [k for k in inorder(tree) if lo <= k <= hi]))

# %% [markdown]
# ## 6. A small experiment: as t grows, how short does the tree get?
#
# Insert the same 20,000 random keys into B-trees with different values of t, and look at the height and the number of nodes.
# In theory, the height is at most log_t((n + 1) / 2); in practice, nodes are usually fuller than the minimum, so the tree comes out a little shorter.

# %%
import math

n = 20000
data = random.Random(18).sample(range(10 * n), n)
try:
    for t in (2, 4, 16, 64, 256):
        tree = build(t, data)
        level, height, nodes = [tree.root], 0, 0
        while True:
            nodes += len(level)
            if level[0].leaf:
                break
            level = [c for x in level for c in x.children]
            height += 1
        bound = math.floor(math.log((n + 1) / 2, t))
        print(f"t = {t:>3}: height {height} (theoretical limit {bound}), {nodes:>5} nodes in all, {n / nodes:6.1f} keys per node on average")
except NotImplementedError:
    print("✏️ Finish insert above first, then come back and run this cell.")

# %% [markdown]
# As t goes from 2 to 256, the height drops from about ten levels all the way down to just one. In a real database, one node is exactly one disk block (16 KB, for example),
# and t is usually in the hundreds, so even with a billion records you only need to read three or four blocks. That's why B-trees exist.
#
# ## What's next
#
# - This chapter has no directly matching solved problem; for the range query problem type, try LeetCode 938 (the binary search tree version).
# - The next notebook is `ch19-disjoint-sets.ipynb`: use a forest to quickly answer "are these two things in the same group?"
