# %% [markdown]
# # Red-Black Trees
#
# Companion article on the website: [Red-Black Trees](https://algorithm.sectools.tw/en/data-structures/red-black-trees/)
#
# 1. Getting ready: nodes, colors and a tree-printing helper
# 2. Write `check_rb` yourself: a health check for red-black trees
# 3. Write `left_rotate` and `right_rotate` yourself
# 4. Write `rb_insert` yourself: insert, then repair based on the uncle's color
# 5. Challenge: use a red-black tree as an ordered dictionary to count things and list them alphabetically (a CPE-style problem)
# 6. A small experiment: with sorted data, how tall do an ordinary binary search tree and a red-black tree get?

# %% [include] _check.py

# %% [markdown]
# ## 1. Getting ready
#
# - Each node has a `key`, a `color` (`RED` or `BLACK`), `left`, `right` and `parent`.
# - An empty child is `None`, which is the `nil` leaf from the website. **`None` always counts as black**, so `is_red(None)` is `False`.
# - A rotation may change the root, so the whole tree is wrapped in an `RBTree` object, and `tree.root` is the root node.
# - To make tests easy to write, `T(key, color, left, right)` describes a tree as nested tuples; `from_nested` turns that into real nodes, and `to_nested` turns it back.
#
# `show` prints a tree sideways (right subtree on top, left subtree below), with each node's color after it.

# %%
import math

RED, BLACK = "red", "black"


class Node:
    def __init__(self, key, color=RED, left=None, right=None, parent=None):
        self.key = key
        self.color = color
        self.left = left
        self.right = right
        self.parent = parent

    def __repr__(self):
        return f"Node({self.key}, {self.color})"


class RBTree:
    def __init__(self):
        self.root = None


def is_red(node):
    """None (a nil leaf) always counts as black."""
    return node is not None and node.color == RED


def T(key, color, left=None, right=None):
    """Describe a tree with nested tuples: (key, color, left subtree, right subtree)."""
    return (key, color, left, right)


def from_nested(spec):
    """Turn a tree described with T(...) into real nodes (parents are wired up too) and return an RBTree."""
    def build(t, parent):
        if t is None:
            return None
        key, color, left, right = t
        node = Node(key, color, parent=parent)
        node.left = build(left, node)
        node.right = build(right, node)
        return node

    tree = RBTree()
    tree.root = build(spec, None)
    return tree


def to_nested(node):
    """The reverse of from_nested."""
    if node is None:
        return None
    return (node.key, node.color, to_nested(node.left), to_nested(node.right))


def show(tree, node="root", indent=0, label="root"):
    """Print the tree sideways: right subtree on top, left subtree below."""
    if node == "root":
        node = tree.root
        if node is None:
            print("(empty tree)")
            return
    if node is None:
        return
    show(tree, node.right, indent + 1, "R")
    print("      " * indent + f"{label}─ {node.key}({node.color})")
    show(tree, node.left, indent + 1, "L")


def rb_search(tree, key):
    """An ordinary binary search tree search: return the node holding key, or None if it isn't there."""
    x = tree.root
    while x is not None and x.key != key:
        x = x.left if key < x.key else x.right
    return x


def inorder_keys(node):
    out, stack = [], []
    while stack or node is not None:
        while node is not None:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.key)
        node = node.right
    return out


def height(node):
    """The number of edges on the longest path down from the root (an empty tree is -1)."""
    h, level = -1, [node] if node is not None else []
    while level:
        h += 1
        level = [c for x in level for c in (x.left, x.right) if c is not None]
    return h


example = from_nested(T(20, BLACK, T(10, RED, T(5, BLACK), T(15, BLACK)), T(30, BLACK)))
show(example)

# %% [markdown]
# Here are some helpers the tests will use. None of them depend on the functions you're about to write:
#
# - `rb_ok_brute`: checks the five rules the most direct way, listing every path from the root to a nil and counting each one.
# - `parents_ok`: checks that every node's `parent` pointer is correct.
# - `random_valid_rb`: grows a random red-black tree that is guaranteed to be valid.

# %%
def all_paths(node):
    """List every path from node down to a nil (as lists of nodes)."""
    if node is None:
        return [[]]
    return [[node] + p for child in (node.left, node.right) for p in all_paths(child)]


def rb_ok_brute(tree):
    """If valid, return "the number of black nodes on every path from the root to a nil"; if not, return -1."""
    keys = inorder_keys(tree.root)
    if any(a >= b for a, b in zip(keys, keys[1:])):
        return -1                                       # smaller left, larger right
    if is_red(tree.root):
        return -1                                       # the root must be black
    counts = set()
    for path in all_paths(tree.root):
        if any(x.color not in (RED, BLACK) for x in path):
            return -1                                   # only red or black allowed
        if any(is_red(a) and is_red(b) for a, b in zip(path, path[1:])):
            return -1                                   # two reds in a row
        counts.add(sum(1 for x in path if x.color == BLACK))
    return counts.pop() if len(counts) == 1 else -1     # every path needs the same number of blacks


def parents_ok(tree):
    if tree.root is not None and tree.root.parent is not None:
        return False
    todo = [tree.root] if tree.root is not None else []
    while todo:
        x = todo.pop()
        for c in (x.left, x.right):
            if c is not None:
                if c.parent is not x:
                    return False
                todo.append(c)
    return True


def random_valid_rb(rng, max_bh=3):
    """Grow a random valid red-black tree (random shape and colors), with keys filled in inorder as 0, 10, 20, ..."""
    def black(b):                                       # a black root with b blacks on every path (itself included)
        return [BLACK, any_color(b - 1), any_color(b - 1)]

    def any_color(b):                                   # the root may be red or black; b blacks on every path
        if b == 0:
            return [RED, None, None] if rng.random() < 0.4 else None
        if rng.random() < 0.35:
            return [RED, black(b), black(b)]            # a red node's children must be black
        return black(b)

    b = rng.randint(0, max_bh)
    shape = black(b) if b > 0 else None
    counter = iter(range(0, 10000, 10))

    def fill(s):
        if s is None:
            return None
        left = fill(s[1])
        key = next(counter)
        return (key, s[0], left, fill(s[2]))

    return from_nested(fill(shape))

# %% [markdown]
# ## 2. Write `check_rb` yourself
#
# Write a function that gives a red-black tree a health check. If `tree` is a valid red-black tree (smaller left and larger right, only red and black, a black root, no two reds in a row,
# the same number of blacks on every path), return "the number of black nodes on every path from the root down to a nil" (counting the root but not the nil; when the root is black,
# this number equals the black-height bh(root) defined on the website). If any rule is broken, return `-1`. An empty tree returns 0.
#
# Hint: write a recursive helper `walk(x, low, high)` that returns "the number of blacks on every path" in the subtree rooted at `x`, or -1 if something is wrong.
# The subtree is healthy only when the left and right numbers match; `low` and `high` check smaller left, larger right (just like the challenge in the binary search tree notebook).

# %% site
def check_rb(tree):
    """For a valid red-black tree, return the number of black nodes on each root-to-nil path; otherwise return -1."""
    ### BEGIN SOLUTION
    def walk(x, low, high):
        if x is None:
            return 0                                    # nil: black, but not counted
        if x.color not in (RED, BLACK):
            return -1                                   # rule 1
        if (low is not None and x.key <= low) or (high is not None and x.key >= high):
            return -1                                   # smaller left, larger right is broken
        if is_red(x) and (is_red(x.left) or is_red(x.right)):
            return -1                                   # rule 4: two reds in a row
        a = walk(x.left, low, x.key)
        b = walk(x.right, x.key, high)
        if a < 0 or b < 0 or a != b:
            return -1                                   # rule 5: the two sides have different black counts
        return a + (1 if x.color == BLACK else 0)

    if is_red(tree.root):
        return -1                                       # rule 2: the root is black
    return walk(tree.root, None, None)
    ### END SOLUTION

# %%
check(lambda spec: check_rb(from_nested(spec)), [
    ((None,), 0),
    ((T(7, BLACK),), 1),
    ((T(7, RED),), -1),                                                     # the root is red
    ((T(20, BLACK, T(10, RED, T(5, BLACK), T(15, BLACK)), T(30, BLACK)),), 2),
    ((T(10, BLACK, T(5, RED), T(20, RED, None, T(30, RED))),), -1),         # website practice question (A): two reds in a row
    ((T(10, BLACK, T(5, BLACK), T(20, BLACK, None, T(30, BLACK))),), -1),   # website practice question (B): unequal black counts
    ((T(10, BLACK, T(5, BLACK), T(20, BLACK, None, T(30, RED))),), 2),      # making 30 red fixes it
    ((T(10, BLACK, T(20, RED), T(30, RED)),), -1),                          # smaller left, larger right is broken
    ((T(10, BLACK, T(5, "blue")),), -1),                                    # a strange color
], name="check_rb")


def make_rb_case(rng):
    tree = random_valid_rb(rng)
    nodes = [x for x in [tree.root] if x is not None]
    stack = list(nodes)
    while stack:
        x = stack.pop()
        for c in (x.left, x.right):
            if c is not None:
                nodes.append(c)
                stack.append(c)
    if nodes and rng.random() < 0.6:                    # 60% of the time, tamper with it a little
        x = rng.choice(nodes)
        if rng.random() < 0.7:
            x.color = RED if x.color == BLACK else BLACK    # flip a color
        else:
            y = rng.choice(nodes)
            x.key, y.key = y.key, x.key                     # swap two keys
    return (tree,)


check(check_rb, random_cases(make_rb_case, rb_ok_brute, count=400))

# %% [markdown]
# ## 3. Write the rotations yourself
#
# - `left_rotate(tree, x)`: x's right child y moves up, x becomes y's left child, and y's old left subtree moves over to x's right.
# - `right_rotate(tree, x)`: the mirror image, with left and right swapped.
#
# Don't forget three things: β's `parent` must become x; y must take over x's position under its parent (if x is the root, `tree.root` must become y);
# and finally x's `parent` is y. A rotation never changes any colors.

# %% site
def left_rotate(tree, x):
    """Rotate left at x. x.right is guaranteed not to be None."""
    ### BEGIN SOLUTION
    y = x.right
    x.right = y.left                    # β moves over to x's right
    if y.left is not None:
        y.left.parent = x
    y.parent = x.parent                 # y takes x's place under its parent
    if x.parent is None:
        tree.root = y
    elif x is x.parent.left:
        x.parent.left = y
    else:
        x.parent.right = y
    y.left = x                          # x becomes y's left child
    x.parent = y
    ### END SOLUTION


def right_rotate(tree, x):
    """Rotate right at x. x.left is guaranteed not to be None."""
    ### BEGIN SOLUTION
    y = x.left
    x.left = y.right                    # β moves over to x's left
    if y.right is not None:
        y.right.parent = x
    y.parent = x.parent
    if x.parent is None:
        tree.root = y
    elif x is x.parent.right:
        x.parent.right = y
    else:
        x.parent.left = y
    y.right = x                         # x becomes y's right child
    x.parent = y
    ### END SOLUTION

# %%
def rotate_result(spec, key, direction):
    tree = from_nested(spec)
    x = rb_search(tree, key)
    (left_rotate if direction == "L" else right_rotate)(tree, x)
    return to_nested(tree.root), parents_ok(tree)


def rotate_nested(t, key, direction):
    """Do the rotation directly on the nested tuples (for comparison)."""
    k, c, left, right = t
    if key < k:
        return (k, c, rotate_nested(left, key, direction), right)
    if key > k:
        return (k, c, left, rotate_nested(right, key, direction))
    if direction == "L":
        yk, yc, beta, gamma = right
        return (yk, yc, (k, c, left, beta), gamma)
    yk, yc, alpha, beta = left
    return (yk, yc, alpha, (k, c, beta, right))


demo = T(30, BLACK, T(15, BLACK), T(60, RED, T(45, BLACK, T(40, RED), T(50, RED)), T(75, BLACK)))
check(rotate_result, [
    ((demo, 30, "L"), (T(60, RED, T(30, BLACK, T(15, BLACK), T(45, BLACK, T(40, RED), T(50, RED))), T(75, BLACK)), True)),
    ((demo, 60, "R"), (T(30, BLACK, T(15, BLACK), T(45, BLACK, T(40, RED), T(60, RED, T(50, RED), T(75, BLACK)))), True)),
    ((T(1, BLACK, None, T(2, RED)), 1, "L"), (T(2, RED, T(1, BLACK)), True)),
    ((T(2, BLACK, T(1, RED)), 2, "R"), (T(1, RED, None, T(2, BLACK)), True)),
], name="rotations")


def make_rotate_case(rng):
    keys = rng.sample(range(100), rng.randint(2, 20))
    tree = RBTree()
    for k in keys:                                      # ordinary binary search tree inserts, with random colors
        node, y, x = Node(k, rng.choice([RED, BLACK])), None, tree.root
        while x is not None:
            y, x = x, (x.left if k < x.key else x.right)
        node.parent = y
        if y is None:
            tree.root = node
        elif k < y.key:
            y.left = node
        else:
            y.right = node
    stack, cands = [tree.root], []
    while stack:
        x = stack.pop()
        cands += [(x.key, "L")] if x.right is not None else []
        cands += [(x.key, "R")] if x.left is not None else []
        stack += [c for c in (x.left, x.right) if c is not None]
    key, direction = rng.choice(cands)
    return (to_nested(tree.root), key, direction)


check(rotate_result, random_cases(make_rotate_case, lambda spec, key, d: (rotate_nested(spec, key, d), True)), name="rotations")

# %% [markdown]
# ## 4. Write `rb_insert` yourself
#
# `rb_insert(tree, key)` inserts `key` (guaranteed not to be in the tree yet) into the red-black tree, repairs it, and returns **the new node**.
#
# 1. The first stage is already written: `bst_insert(tree, key)` hangs a new node z just like a binary search tree would, paints it red, sets its `parent`, and returns z.
# 2. While z's parent p is red (the grandparent g must exist): first check whether p is g's left or right child; the uncle u is g's other child.
#    - **Case 1**: u is red → paint p and u black, paint g red, set z = g, and keep checking.
#    - **Case 2**: u is black and z is an inner grandchild (the path bends) → set z = p and rotate at z to straighten the bend.
#    - **Case 3**: u is black and they form a straight line → paint z's parent black and g red, then rotate g the opposite way.
# 3. Finally, paint the root black.
#
# The helper `rotate(tree, x, to_left)` saves you from writing everything twice, once for each side: when p is g's left child, case 2 is a left rotation and case 3 is a right rotation;
# when p is the right child, it's the other way around. So first compute `left = p is g.left`; case 2 uses `rotate(tree, z, left)` and case 3 uses `rotate(tree, g, not left)`.
#
# The tests insert data in all kinds of orders and **run a full health check with `rb_ok_brute` after every single insert**. They also check the parent pointers and the height limit 2 log₂(n + 1).

# %%
def bst_insert(tree, key):
    """Stage one (already written): hang a new node like a binary search tree would, paint it red, and return it."""
    z = Node(key, RED)
    y, x = None, tree.root
    while x is not None:
        y = x
        x = x.left if key < x.key else x.right
    z.parent = y
    if y is None:
        tree.root = z
    elif key < y.key:
        y.left = z
    else:
        y.right = z
    return z


def rotate(tree, x, to_left):
    """Helper (already written): rotate left at x if to_left is True, otherwise rotate right."""
    if to_left:
        left_rotate(tree, x)
    else:
        right_rotate(tree, x)


def rb_insert(tree, key):
    """Insert key (guaranteed not to be in the tree) into the red-black tree, repair it, and return the new node."""
    ### BEGIN SOLUTION
    z = bst_insert(tree, key)           # ordinary insert, z painted red
    new = z
    while is_red(z.parent):             # two reds in a row: repair
        p = z.parent
        g = p.parent                    # p is red, so it isn't the root and a grandparent exists
        left = p is g.left              # is p on the grandparent's left?
        u = g.right if left else g.left     # the uncle
        if is_red(u):                   # case 1: the uncle is red → recolor
            p.color = u.color = BLACK
            g.color = RED
            z = g                       # the problem moves up two levels
        else:
            if z is (p.right if left else p.left):
                z = p                   # case 2: a bend → rotate at the parent to straighten it
                rotate(tree, z, left)
                p = z.parent
            p.color = BLACK             # case 3: a straight line → recolor, then rotate the grandparent the other way
            g.color = RED
            rotate(tree, g, not left)
    tree.root.color = BLACK             # the root is always black
    return new
    ### END SOLUTION

# %%
def insert_all(keys):
    tree = RBTree()
    for k in keys:
        rb_insert(tree, k)
    return tree


check(lambda keys: to_nested(insert_all(keys).root), [
    (([],), None),
    (([7],), T(7, BLACK)),
    (([1, 2, 3],), T(2, BLACK, T(1, RED), T(3, RED))),
    (([3, 1, 2],), T(2, BLACK, T(1, RED), T(3, RED))),                      # case 2 followed by case 3
    (([5, 10, 15, 20, 25, 30],),                                            # the practice question on the website
     T(10, BLACK, T(5, BLACK), T(20, RED, T(15, BLACK), T(25, BLACK, None, T(30, RED))))),
    (([40, 20, 60, 10, 30, 50, 70, 25, 35, 27],),                           # the website demo: cases 1, 2 and 3 all appear
     T(30, BLACK, T(20, RED, T(10, BLACK), T(25, BLACK, None, T(27, RED))),
       T(40, RED, T(35, BLACK), T(60, BLACK, T(50, RED), T(70, RED))))),
], name="rb_insert (checking shape and colors)")


def insert_and_audit(keys):
    """Run a full check after every insert; return (inorder traversal, all healthy?, returned the right new node?)."""
    tree, healthy, returned = RBTree(), True, True
    for i, k in enumerate(keys, start=1):
        node = rb_insert(tree, k)
        returned = returned and node is not None and node.key == k
        ok = rb_ok_brute(tree) >= 0 and parents_ok(tree)
        ok = ok and height(tree.root) + 1 <= 2 * math.log2(i + 1) + 1e-9
        healthy = healthy and ok
    return inorder_keys(tree.root), healthy, returned


def make_insert_case(rng):
    n = rng.randint(0, 60)
    keys = rng.sample(range(1000), n)
    style = rng.random()
    if style < 0.2:
        keys.sort()                                     # sorted
    elif style < 0.4:
        keys.sort(reverse=True)                         # reversed
    elif style < 0.5:
        keys.sort()
        keys = keys[::2] + keys[1::2]                   # every other key, then the rest
    return (keys,)


check(insert_and_audit, random_cases(make_insert_case, lambda keys: (sorted(keys), True, True), count=300),
      name="rb_insert (random orders, checked at every step)")

# %% [markdown]
# ## 5. Challenge: an ordered dictionary
#
# The most common use of a red-black tree is as a dictionary that "keeps its keys in sorted order," like C++'s `std::map` or Java's `TreeMap`.
#
# The setting: you have a list where the **first word** of each line is the name of a country, followed by a person's name. Count how many times each country appears,
# and return a list of `(country, count)` pairs in alphabetical order of the country names (Python's string comparison order).
# This is exactly the kind of problem in UVa [10420 List of Conquests](https://onlinejudge.org/external/104/10420.pdf), and a very common "count things, then list them alphabetically" problem in CPE (Taiwan's Collegiate Programming Examination).
#
# Solve it with your red-black tree: for each country you read, first look it up with `rb_search`. If it's there, add one to its count (you can store a `node.count` right on the node);
# if not, insert it with `rb_insert` and set its count to 1. Finally, one inorder traversal gives you the sorted answer. Don't use `dict` or `sorted`; let the red-black tree do the sorting for you.

# %%
def country_counts(lines):
    """lines is a list of strings, each starting with a country name. Return [(country, count), ...] sorted by country name."""
    ### BEGIN SOLUTION
    tree = RBTree()
    for line in lines:
        country = line.split()[0]
        node = rb_search(tree, country)
        if node is None:
            node = rb_insert(tree, country)
            node.count = 0
        node.count += 1
    result, stack, x = [], [], tree.root
    while stack or x is not None:      # inorder traversal: alphabetical order
        while x is not None:
            stack.append(x)
            x = x.left
        x = stack.pop()
        result.append((x.key, x.count))
        x = x.right
    return result
    ### END SOLUTION

# %%
check(country_counts, [
    (([],), []),
    ((["Taiwan Amy Lin"],), [("Taiwan", 1)]),
    ((["Spain Donna Elvira", "England Jane Doe", "Spain Donna Anna"],), [("England", 1), ("Spain", 2)]),
    ((["Japan A", "Italy B", "Japan C", "Brazil D", "Italy E", "Japan F"],), [("Brazil", 1), ("Italy", 2), ("Japan", 3)]),
    ((["Zambia X", "Austria Y", "Mexico Z"],), [("Austria", 1), ("Mexico", 1), ("Zambia", 1)]),
])

COUNTRIES = ["Taiwan", "Japan", "Korea", "Spain", "Italy", "France", "Brazil", "Chile", "Kenya", "Egypt",
             "Norway", "Peru", "India", "Nepal", "Oman", "Fiji", "Mali", "Laos", "Cuba", "Iran"]
NAMES = ["Amy", "Ben", "Chen", "Dora", "Eli", "Fang", "Gus", "Hana"]


def make_country_case(rng):
    k = rng.randint(1, len(COUNTRIES))
    pool = rng.sample(COUNTRIES, k)
    return ([f"{rng.choice(pool)} {rng.choice(NAMES)} {rng.choice(NAMES)}" for _ in range(rng.randint(0, 80))],)


def country_brute(lines):
    from collections import Counter
    return sorted(Counter(line.split()[0] for line in lines).items())


check(country_counts, random_cases(make_country_case, country_brute))

# %% [markdown]
# ## 6. A small experiment: sorted data
#
# Insert 1 to n in order into an ordinary binary search tree and into your red-black tree, compare their heights, and check them against the red-black tree's guarantee of 2 log₂(n + 1).

# %%
def plain_bst_height(keys):
    """The height of an ordinary binary search tree (with no balancing at all) after inserting keys in order."""
    root = None
    for k in keys:
        node, y, x = Node(k), None, root
        while x is not None:
            y, x = x, (x.left if k < x.key else x.right)
        if y is None:
            root = node
        elif k < y.key:
            y.left = node
        else:
            y.right = node
    return height(root)


try:
    small = insert_all(range(1, 11))
    print("The red-black tree after inserting 1 to 10 in order:")
    show(small)
    print()
    for n in [10, 100, 1000, 3000]:
        keys = list(range(1, n + 1))
        rb_h = height(insert_all(keys).root)
        print(f"n = {n:>4}: ordinary BST height {plain_bst_height(keys):>4}; red-black tree height {rb_h:>2}; guaranteed limit 2 log₂(n + 1) ≈ {2 * math.log2(n + 1):4.1f}")
except NotImplementedError:
    print("✏️ Finish rb_insert (and the rotations) above first, then come back and run this cell.")

# %% [markdown]
# With sorted data, an ordinary binary search tree grows into a long chain of height n − 1, while the red-black tree's height stays around one and a half times log₂ n, comfortably below the guaranteed limit.
#
# ## What's next
#
# - For more practice with ordered containers, go back to the problems from the binary search tree chapter: [98. Validate Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0098_validate_binary_search_tree.py), [450. Delete Node in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0450_delete_node_in_a_bst.py) (solution comments are in Chinese).
# - To make a red-black tree answer "which key is the k-th smallest?", see the Chapter 17 notebook, `ch17-augmenting-data-structures.ipynb`.
# - The next notebook is `ch14-dynamic-programming.ipynb`: break a big problem into overlapping smaller ones and remember the answers you've already worked out.
