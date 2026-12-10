# %% [markdown]
# # Binary Search Trees
#
# Companion article on the website: [Binary Search Trees](https://algorithm.sectools.tw/en/data-structures/binary-search-trees/)
#
# 1. Getting ready: nodes, a tree-printing helper, and a look at how a search moves
# 2. Write `insert` and `inorder` yourself
# 3. Write `minimum` and `successor` yourself: who comes next?
# 4. Write `delete` yourself: three cases
# 5. Challenge: check whether a tree is a binary search tree (LeetCode 98)
# 6. A small experiment: how tall do trees get from sorted versus shuffled input?

# %% [include] _check.py

# %% [markdown]
# ## 1. Getting ready: nodes and a tree-printing helper
#
# Each node remembers its own `key` and its left and right children. To keep the code short, every function
# in this notebook follows the pattern "take the root of a subtree, return the root after the work is done,"
# and nodes don't store their parent.
#
# `show` prints a tree sideways: **the right subtree on top, the left subtree below**, and each step of indentation
# to the right means one level further down. Tilt your head 90 degrees to the left and it looks like the usual drawing.

# %%
from collections import deque


class Node:
    def __init__(self, key, left=None, right=None):
        self.key = key
        self.left = left
        self.right = right

    def __repr__(self):
        return f"Node({self.key})"


def show(root, indent=0, label="root"):
    """Print the tree sideways: right subtree on top, left subtree below."""
    if root is None:
        if indent == 0:
            print("(empty tree)")
        return
    show(root.right, indent + 1, "R")
    print("      " * indent + f"{label}─ {root.key}")
    show(root.left, indent + 1, "L")


def from_nested(t):
    """Build a tree from nested (key, left, right) tuples; a bare number is a leaf, and None means empty."""
    if t is None:
        return None
    if not isinstance(t, tuple):
        return Node(t)
    key, left, right = t
    return Node(key, from_nested(left), from_nested(right))


def to_nested(root):
    """The reverse of from_nested: turn a tree back into nested tuples, so shapes are easy to compare."""
    if root is None:
        return None
    if root.left is None and root.right is None:
        return root.key
    return (root.key, to_nested(root.left), to_nested(root.right))


def height(root):
    """Tree height: the number of edges on the longest path down from the root (an empty tree is -1).
    It counts level by level, so even a long chain won't hit the recursion limit."""
    h, level = -1, [root] if root is not None else []
    while level:
        h += 1
        level = [c for x in level for c in (x.left, x.right) if c is not None]
    return h


def search_trace(root, key):
    """Search for key and print the path as we go."""
    x, steps = root, 0
    while x is not None:
        steps += 1
        if key == x.key:
            print(f"  {key} == {x.key}, found it! {steps} comparison(s) in total.")
            return x
        go_left = key < x.key
        print(f"  {key} {'<' if go_left else '>'} {x.key}, go {'left' if go_left else 'right'}")
        x = x.left if go_left else x.right
    print(f"  Reached an empty spot, so {key} is not in the tree ({steps} comparison(s)).")
    return None


# ---- The three helpers below are for testing and don't depend on the functions you're about to write ----
def build_reference(keys):
    """Insert keys one by one into an empty tree (equal keys go right)."""
    root = None
    for k in keys:
        if root is None:
            root = Node(k)
            continue
        x = root
        while True:
            side = "left" if k < x.key else "right"
            if getattr(x, side) is None:
                setattr(x, side, Node(k))
                break
            x = getattr(x, side)
    return root


def inorder_reference(root):
    """An inorder traversal that uses its own stack."""
    out, stack, x = [], [], root
    while stack or x is not None:
        while x is not None:
            stack.append(x)
            x = x.left
        x = stack.pop()
        out.append(x.key)
        x = x.right
    return out


def nodes_of(root):
    """Every node in the tree (the order doesn't matter)."""
    out, todo = [], [root] if root is not None else []
    while todo:
        x = todo.pop()
        out.append(x)
        todo += [c for c in (x.left, x.right) if c is not None]
    return out


example = from_nested((50, (30, (18, None, 25), (41, 36, 47)), (72, (61, None, 66), 85)))
show(example)
print("Height:", height(example))
print("Looking for 47:")
search_trace(example, 47)
print("Looking for 44:")
search_trace(example, 44)

# %% [markdown]
# ## 2. Write `insert` and `inorder` yourself
#
# **Inserting** is just "searching until you come up empty": walk down from the root, going left when the key is smaller
# and right otherwise, and when you reach an empty spot, hang the new node there.
# If the tree is empty, the new node becomes the root. Here we agree that **equal keys go right**.
#
# **Inorder traversal** means: finish the left subtree, then record the node itself, then walk the right subtree.
# For a binary search tree, the result always comes out sorted from smallest to largest.
#
# Hint: write `insert` with a loop, so that even sorted data that grows into a long chain won't hit the recursion limit.
# Inside the loop, let `y` trail one step behind `x`; when `x` falls off the tree, `y` is the new node's parent.

# %% site
def insert(root, key):
    """Insert key into the binary search tree rooted at root and return the root afterwards. Equal keys go right."""
    ### BEGIN SOLUTION
    y, x = None, root
    while x is not None:                # follow the search path down
        y, x = x, (x.left if key < x.key else x.right)
    if y is None:
        return Node(key)                # empty tree: the new node is the root
    if key < y.key:
        y.left = Node(key)              # hang it on y's left
    else:
        y.right = Node(key)             # equal keys go right too
    return root
    ### END SOLUTION


def inorder(root):
    """Return the list of keys in inorder: left subtree, the node itself, right subtree."""
    ### BEGIN SOLUTION
    result = []

    def walk(x):
        if x is None:
            return
        walk(x.left)
        result.append(x.key)            # record ourselves only after the left side is done
        walk(x.right)

    walk(root)
    return result
    ### END SOLUTION

# %%
def build(keys):
    """Insert keys one by one into an empty tree."""
    root = None
    for k in keys:
        root = insert(root, k)
    return root


check(lambda keys: to_nested(build(keys)), [
    (([],), None),
    (([7],), 7),
    (([50, 30, 72, 18, 41],), (50, (30, 18, 41), 72)),
    (([1, 2, 3],), (1, None, (2, None, 3))),
    (([5, 5],), (5, None, 5)),
], name="insert (checking the tree's shape)")
check(lambda keys: inorder(build(keys)), [
    (([],), []),
    (([50, 30, 72, 18, 41, 61, 85],), [18, 30, 41, 50, 61, 72, 85]),
    (([3, 1, 3, 2, 1],), [1, 1, 2, 3, 3]),
], name="insert + inorder")
check(lambda keys: inorder(build(keys)),
      random_cases(lambda rng: ([rng.randint(0, 50) for _ in range(rng.randint(0, 40))],), sorted),
      name="insert + inorder")

# %% [markdown]
# ## 3. `minimum` and `successor`
#
# - `minimum(root)`: go left all the way down and return the smallest key; return `None` if the tree is empty.
# - `successor(root, key)`: return "the smallest key in the tree that is larger than `key`", or `None` if there isn't one. `key` doesn't have to be in the tree.
#
# The website shows the approach "if there's a right subtree, take its minimum; otherwise climb up," which needs parent pointers.
# There's a way without parents, too: walk down from the root, and every time you **turn left**, the current node is larger than `key`
# and becomes a candidate. Walk all the way down, and the last candidate is the answer. Think about why a node where you turn right can never be the answer.

# %% site
def minimum(root):
    """Return the smallest key in the tree; return None for an empty tree."""
    ### BEGIN SOLUTION
    if root is None:
        return None
    x = root
    while x.left is not None:           # go left all the way down
        x = x.left
    return x.key
    ### END SOLUTION


def successor(root, key):
    """Return the smallest key in the tree that is larger than key, or None if there isn't one."""
    ### BEGIN SOLUTION
    best = None
    x = root
    while x is not None:
        if key < x.key:
            best = x.key                # x is larger than key: a candidate; a better one can only be on the left
            x = x.left
        else:
            x = x.right                 # x is not larger than key: the answer must be on the right
    return best
    ### END SOLUTION

# %%
check(minimum, [((None,), None), ((example,), 18), ((from_nested((5, None, 9)),), 5)])
check(successor, [
    ((example, 30), 36),                # has a right subtree: the smallest key in it
    ((example, 47), 50),                # no right subtree: the last ancestor where we turned left
    ((example, 25), 30),
    ((example, 85), None),              # the largest key has no successor
    ((example, 44), 47),                # you can ask even if key isn't in the tree
    ((example, 0), 18),
    ((None, 3), None),
])


def make_successor_case(rng):
    keys = rng.sample(range(100), rng.randint(0, 25))
    return (build_reference(keys), rng.randint(-5, 105))


def successor_brute(root, key):
    bigger = [k for k in inorder_reference(root) if k > key]
    return min(bigger) if bigger else None


check(successor, random_cases(make_successor_case, successor_brute))

# %% [markdown]
# ## 4. Write `delete` yourself
#
# Delete a node z whose key equals `key`, and return the root afterwards. If `key` isn't in the tree, leave the tree as it is.
#
# 1. **z has no left child**: let the right subtree take over z's position (return `z.right`).
# 2. **z has no right child**: let the left subtree take over z's position (return `z.left`).
# 3. **z has two children**: find the smallest node y in the right subtree (z's successor).
#    - If y is not z's right child: first let y's right subtree take over y's old position, then let y adopt z's right subtree.
#    - Then y adopts z's left subtree, and y moves into z's position (return y).
#
# Please move the node y itself into place; **don't** copy y's key into z. The tests below check that every node that remains
# still holds the key it started with.

# %% site
def delete(root, key):
    """Delete one node whose key equals key (if there is one) and return the root afterwards."""
    ### BEGIN SOLUTION
    if root is None:
        return None                     # key is not in the tree
    if key < root.key:                  # delete from the left subtree
        root.left = delete(root.left, key)
    elif key > root.key:                # delete from the right subtree
        root.right = delete(root.right, key)
    elif root.left is None:             # case 1: no left child
        return root.right
    elif root.right is None:            # case 2: no right child
        return root.left
    else:                               # case 3: the successor y takes over
        parent, y = root, root.right
        while y.left is not None:       # go left all the way down the right subtree
            parent, y = y, y.left
        if parent is not root:          # y is not z's right child
            parent.left = y.right       # y's right subtree takes y's old position
            y.right = root.right        # y adopts z's right subtree
        y.left = root.left              # y adopts z's left subtree
        return y                        # y moves into z's position
    return root
    ### END SOLUTION

# %%
def delete_shape(t, key):
    return to_nested(delete(from_nested(t), key))


check(delete_shape, [
    ((50, 50), None),                                                   # just the root
    (((50, (30, 18, 41), 72), 18), (50, (30, None, 41), 72)),           # a leaf
    (((50, (30, None, 41), 72), 30), (50, 41, 72)),                     # no left child
    (((50, (30, 18, None), 72), 30), (50, 18, 72)),                     # no right child
    (((50, (30, 18, 41), (72, None, 85)), 50), (72, (30, 18, 41), 85)),  # the successor is the right child
    (((50, 30, (80, (60, None, 70), 90)), 50), (60, 30, (80, 70, 90))),  # the successor is deeper down
    (((50, 30, 72), 99), (50, 30, 72)),                                 # not in the tree
], name="delete (checking shapes)")


def delete_works(keys, removes):
    """Delete each key in removes in turn, then check: the inorder traversal is right, and no node had a key "copied" into it."""
    root = build_reference(keys)
    owner = {id(x): x.key for x in nodes_of(root)}
    for k in removes:
        root = delete(root, k)
    left = nodes_of(root)
    same_keys = all(owner.get(id(x)) == x.key for x in left)
    return inorder_reference(root), same_keys


def make_delete_case(rng):
    keys = rng.sample(range(60), rng.randint(0, 30))
    removes = [rng.choice(keys) if keys and rng.random() < 0.8 else rng.randint(0, 59) for _ in range(rng.randint(0, 15))]
    return (keys, removes)


check(delete_works, random_cases(make_delete_case, lambda keys, removes: (sorted(set(keys) - set(removes)), True)),
      name="delete (random inserts and deletes)")

# %% [markdown]
# ## 5. Challenge: is this a binary search tree?
#
# Given a binary tree, decide whether it is a **strict** binary search tree: every key in a node's left subtree is smaller than the node's key,
# and every key in its right subtree is larger (equal keys are not allowed).
# This is exactly the kind of problem in LeetCode [98. Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/).
#
# Watch out for the trap mentioned on the website: checking only "my left child is smaller and my right child is larger" is not enough.
# Hint: as you walk down, carry along "the range the keys in this subtree must fall into." Going left, the upper bound becomes the current key; going right, the lower bound becomes the current key.

# %%
def is_valid_bst(root):
    """Return True if root is a strict binary search tree, otherwise False. An empty tree counts as one."""
    ### BEGIN SOLUTION
    def ok(x, low, high):               # every key in x's subtree must lie strictly between low and high
        if x is None:
            return True
        if (low is not None and x.key <= low) or (high is not None and x.key >= high):
            return False
        return ok(x.left, low, x.key) and ok(x.right, x.key, high)

    return ok(root, None, None)
    ### END SOLUTION

# %%
check(lambda t: is_valid_bst(from_nested(t)), [
    ((None,), True),
    ((7,), True),
    (((50, (30, 18, 41), 72),), True),
    (((50, (30, 20, 60), 70),), False),     # 60 wandered into 50's left subtree
    (((5, 5, None),), False),               # equal keys are not allowed
    (((5, None, 5),), False),
    (((10, 5, (15, 6, 20)),), False),       # 6 wandered into 10's right subtree
], name="is_valid_bst")


def random_shape(rng, n):
    """Grow a random binary tree with n nodes; the keys are filled in later."""
    if n == 0:
        return None
    root = Node(None)
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = Node(None)
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def make_valid_case(rng):
    n = rng.randint(0, 15)
    root = random_shape(rng, n)
    keys = sorted(rng.sample(range(40), n))
    if rng.random() < 0.5:                   # half the time: fill in sorted keys in inorder, which is always valid
        stack, x, i = [], root, 0
        while stack or x is not None:
            while x is not None:
                stack.append(x)
                x = x.left
            x = stack.pop()
            x.key, i = keys[i], i + 1
            x = x.right
    else:                                    # the other half: fill in anything; it may or may not be valid
        for x in nodes_of(root):
            x.key = rng.randint(0, 12)
    return (root,)


def valid_brute(root):
    keys = inorder_reference(root)
    return all(a < b for a, b in zip(keys, keys[1:]))


check(is_valid_bst, random_cases(make_valid_case, valid_brute))

# %% [markdown]
# ## 6. A small experiment: how tall does the tree get?
#
# Insert 1 to n once in "sorted order" and once in "shuffled order," and compare the heights. The shuffled order is tried 20 times and averaged.

# %%
import math

try:
    for n in [10, 100, 500, 1000]:
        sorted_h = height(build(range(1, n + 1)))
        heights = []
        for _ in range(20):
            keys = list(range(1, n + 1))
            random.shuffle(keys)
            heights.append(height(build(keys)))
        avg = sum(heights) / len(heights)
        print(f"n = {n:>4}: sorted order height {sorted_h:>4}; shuffled order average height {avg:5.1f} (tallest {max(heights)}); log₂ n ≈ {math.log2(n):4.1f}")
except NotImplementedError:
    print("✏️ Finish insert above first, then come back and run this cell.")

# %% [markdown]
# Sorted order turns the tree into a chain, so its height is always n − 1. With a shuffled order the height is only about two or three times log₂ n, and it grows very slowly.
# Real-world data is often sorted or nearly sorted, which is why the next chapter teaches trees to "keep themselves balanced."
#
# ## What's next
#
# - LeetCode: [98. Validate Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0098_validate_binary_search_tree.py), [230. Kth Smallest Element in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0230_kth_smallest_element_in_a_bst.py), [450. Delete Node in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0450_delete_node_in_a_bst.py), [701. Insert into a Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0701_insert_into_a_binary_search_tree.py) (solution comments are in Chinese)
# - The next notebook is `ch13-red-black-trees.ipynb`: we paint the nodes with colors so the tree never grows lopsided.
