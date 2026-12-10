# %% [markdown]
# # Fibonacci Heaps
#
# Companion article on the website: [Fibonacci Heaps](https://algorithm.sectools.tw/en/advanced-ds/fibonacci-heaps/)
#
# 1. Setup: nodes, the root list, and ready-made insert, union and extract_min
# 2. Write `consolidate` yourself: leave at most one tree of each degree (the heart of extract-min)
# 3. Write `decrease_key` yourself: cut it off, mark, and cascade
# 4. Challenge: Dijkstra with a Fibonacci heap (the LeetCode 743 pattern)
# 5. A small experiment: does the largest degree really stay under log_φ n? And how does it race against heapq?

# %% [include] _check.py

# %% [markdown]
# ## 1. Setup: nodes and the root list
#
# A Fibonacci heap is a collection of trees in "min-heap order" (no node is bigger than its children), with all the tree roots lined up in a root list
# and `heap.min` pointing to the smallest root. Each node also has a `mark` that records "since becoming someone's child, has it lost a child?"
#
# To keep the code readable, we store the root list and the children in Python lists. A real implementation uses circular doubly linked lists,
# which is what makes cutting out a node or joining two lists truly O(1).
#
# The cell below is already written; just run it. `extract_min` calls the `consolidate` you'll write in the next section.

# %%
import math


class FibNode:
    def __init__(self, key, value=None):
        self.key = key
        self.value = value          # optional extra data, such as a vertex in a graph
        self.parent = None
        self.children = []
        self.mark = False

    @property
    def degree(self):
        return len(self.children)


class FibHeap:
    def __init__(self):
        self.roots = []             # the root list
        self.min = None             # points to the smallest root
        self.n = 0                  # total number of nodes


def insert(heap, key, value=None):
    """Make a one-node tree and drop it straight into the root list: O(1). Returns the node, which decrease_key needs later."""
    x = FibNode(key, value)
    heap.roots.append(x)
    heap.n += 1
    if heap.min is None or key < heap.min.key:
        heap.min = x
    return x


def union(h1, h2):
    """Combine two heaps into one: just join the two root lists, O(1)."""
    h = FibHeap()
    h.roots = h1.roots + h2.roots
    h.n = h1.n + h2.n
    h.min = min((m for m in (h1.min, h2.min) if m is not None), key=lambda x: x.key, default=None)
    return h


def link(y, x):
    """Link root y under root x (the caller has already made sure x.key ≤ y.key)."""
    y.parent = x
    y.mark = False
    x.children.append(y)


def extract_min(heap):
    """Remove and return the smallest node; after moving its children onto the root list, hand things over to consolidate."""
    z = heap.min
    if z is None:
        return None
    for c in z.children:            # move the children to the root list and clear their marks
        c.parent = None
        c.mark = False
        heap.roots.append(c)
    z.children = []
    heap.roots.remove(z)
    heap.n -= 1
    if heap.roots:
        consolidate(heap)
    else:
        heap.min = None
    return z


def show(heap):
    """Print each tree as key(child, child, ...), with a * after marked nodes."""
    def text(x):
        star = "*" if x.mark else ""
        return f"{x.key}{star}" + (f"({', '.join(text(c) for c in x.children)})" if x.children else "")
    print("Root list: " + "   ".join(text(r) for r in heap.roots) + f"    (min = {heap.min.key if heap.min else None})")


def verify(heap):
    """Check heap order, parent pointers, no marks on roots, min pointing to the smallest root, and the node count."""
    count = 0
    stack = list(heap.roots)
    for r in heap.roots:
        if r.parent is not None or r.mark:
            return False
    while stack:
        x = stack.pop()
        count += 1
        for c in x.children:
            if c.parent is not x or c.key < x.key:
                return False
            stack.append(c)
    if count != heap.n:
        return False
    return heap.min is None if not heap.roots else heap.min.key == min(r.key for r in heap.roots)


demo = FibHeap()
for k in [14, 6, 21, 9, 3]:
    insert(demo, k)
show(demo)

# %% [markdown]
# ## 2. Write `consolidate` yourself
#
# After extract-min removes the smallest root, the root list may be long. `consolidate` tidies it up so that "each degree has at most one tree":
#
# 1. Set up a table `A` (a dict works fine): `A[d]` records the tree seen so far whose degree is d.
# 2. Look at each tree x in the root list in turn. As long as `A[degree of x]` already holds a tree y, merge the two: the tree with the bigger root goes under the other one via `link`,
#    the degree goes up by 1 after the merge, and then check whether the new degree collides with another tree.
# 3. Once you've looked at everything, the trees left in `A` form the new root list; find the new `heap.min` while you're at it.
#
# A small reminder: loop over a copy of "the root list as it was at the start," because `heap.roots` is about to be replaced.

# %% site
def consolidate(heap):
    """Tidy the root list: merge trees of equal degree in pairs until each degree has at most one tree; then update heap.min."""
    ### BEGIN SOLUTION
    A = {}                                  # degree → root of that tree
    for w in list(heap.roots):
        x = w
        while x.degree in A:
            y = A.pop(x.degree)             # the other tree with the same degree
            if y.key < x.key:
                x, y = y, x                 # make x the tree with the smaller root
            link(y, x)                      # x's degree goes up by 1, so check again
        A[x.degree] = x
    heap.roots = list(A.values())
    heap.min = min(heap.roots, key=lambda r: r.key)
    ### END SOLUTION

# %%
def fib_sort(keys):
    """Insert everything, then extract_min one at a time: the result should come out sorted from smallest to largest."""
    heap = FibHeap()
    for k in keys:
        insert(heap, k)
    return [extract_min(heap).key for _ in keys]


def degrees_distinct(keys):
    """After every extract_min, the structure is valid and no two roots have the same degree."""
    heap = FibHeap()
    for k in keys:
        insert(heap, k)
    while heap.n:
        extract_min(heap)
        degs = [r.degree for r in heap.roots]
        if not verify(heap) or len(degs) != len(set(degs)):
            return False
    return True


check(fib_sort, [
    (([],), []),
    (([5],), [5]),
    (([14, 6, 21, 9, 3],), [3, 6, 9, 14, 21]),
    (([2, 2, 1, 2],), [1, 2, 2, 2]),
], name="consolidate")
check(fib_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 60))],), sorted), name="consolidate")
check(degrees_distinct, random_cases(lambda rng: ([rng.randint(0, 99) for _ in range(rng.randint(1, 60))],), lambda keys: True), name="consolidate")

# %% [markdown]
# Try taking the minimum out of the `demo` heap from above, and see how many trees are left after consolidating:

# %%
try:
    print("Took out", extract_min(demo).key)
    show(demo)
except NotImplementedError:
    print("✏️ Finish consolidate above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Write `decrease_key` yourself
#
# Change node x's key to a smaller value k:
#
# 1. If x is a root, or k is still not smaller than its parent, you're done once the number is changed.
# 2. Otherwise, `cut(heap, x)`: remove x from among the children of its parent y, put it in the root list, and clear x's mark.
#    Then `cascading_cut(heap, y)`:
#    - y is a root: do nothing.
#    - y isn't marked yet: mark it, and stop.
#    - y is already marked: `cut` y off too, then keep going with `cascading_cut` on y's former parent.
# 3. Finally, if k is smaller than `heap.min`, update `heap.min`.
#
# You can write `cascading_cut` with a loop or with recursion.

# %% site
def cut(heap, x):
    """Cut x off from under its parent and put it in the root list."""
    ### BEGIN SOLUTION
    y = x.parent
    y.children.remove(x)
    x.parent = None
    x.mark = False
    heap.roots.append(x)
    ### END SOLUTION


def cascading_cut(heap, y):
    """y just lost a child: the first time, mark it; the second time, cut y off too, and keep going up."""
    ### BEGIN SOLUTION
    while y.parent is not None:
        if not y.mark:
            y.mark = True
            return
        z = y.parent
        cut(heap, y)
        y = z
    ### END SOLUTION


def decrease_key(heap, x, k):
    """Change node x's key to a smaller value k."""
    if k > x.key:
        raise ValueError("decrease_key can only make a key smaller")
    ### BEGIN SOLUTION
    x.key = k
    y = x.parent
    if y is not None and x.key < y.key:     # heap order is broken: cut it off
        cut(heap, x)
        cascading_cut(heap, y)
    if x.key < heap.min.key:
        heap.min = x
    ### END SOLUTION

# %%
def preset():
    """The same example heap as the website's visualization: 12 and 18 are already marked. Returns (heap, {key: node})."""
    heap, nodes = FibHeap(), {}

    def mk(key, mark, kids):
        x = FibNode(key)
        x.mark = mark
        nodes[key] = x
        for c in kids:
            c.parent = x
            x.children.append(c)
        heap.n += 1
        return x
    a = mk(5, False, [mk(12, True, [mk(18, True, [mk(30, False, [])]), mk(15, False, [])]), mk(9, False, [mk(14, False, [])]), mk(7, False, [])])
    b = mk(2, False, [mk(8, False, [])])
    heap.roots = [a, b, mk(26, False, [])]
    heap.min = b
    return heap, nodes


def after_decrease(old, new):
    """Run one decrease_key on the example heap and return (keys of all roots, keys of marked nodes, minimum)."""
    heap, nodes = preset()
    decrease_key(heap, nodes[old], new)
    marked, stack = [], list(heap.roots)
    while stack:
        x = stack.pop()
        if x.mark:
            marked.append(x.key)
        stack += x.children
    return sorted(r.key for r in heap.roots), sorted(marked), heap.min.key


def simulate(ops):
    """Run a sequence of operations and return the key taken out by each extract; return None as soon as the structure breaks."""
    heap, handles, out = FibHeap(), [], []
    for op in ops:
        if op[0] == "insert":
            handles.append(insert(heap, op[1]))
        elif op[0] == "extract":
            z = extract_min(heap)
            out.append(None if z is None else z.key)
            if z is not None:
                z.parent = "removed"        # leave a note so later decreases skip this node
        else:
            _, i, delta = op
            if i < len(handles) and handles[i].parent != "removed":
                decrease_key(heap, handles[i], handles[i].key - delta)
        if not verify(heap):
            return None
    return out


def brute_simulate(ops):
    alive, out, keys = {}, [], []
    for op in ops:
        if op[0] == "insert":
            alive[len(keys)] = op[1]
            keys.append(op[1])
        elif op[0] == "extract":
            if alive:
                i = min(alive, key=lambda j: (alive[j], j))
                out.append(alive.pop(i))
            else:
                out.append(None)
        else:
            _, i, delta = op
            if i in alive:
                alive[i] -= delta
    return out


def make_ops(rng):
    """A key's last three digits are its insertion order, and decreases are multiples of 1000, so no two keys are ever equal and the extraction order is well defined."""
    ops, inserted = [], 0
    for _ in range(rng.randint(1, 80)):
        r = rng.random()
        if r < 0.45 or not inserted:
            ops.append(("insert", rng.randint(0, 500) * 1000 + inserted))
            inserted += 1
        elif r < 0.7:
            ops.append(("extract",))
        else:
            ops.append(("decrease", rng.randrange(inserted), rng.randint(0, 200) * 1000))
    return (ops,)


check(after_decrease, [
    ((30, 1), ([1, 2, 5, 12, 18, 26], [], 1)),
    ((15, 10), ([2, 5, 10, 12, 26], [18], 2)),
    ((14, 11), ([2, 5, 26], [12, 18], 2)),
    ((7, 4), ([2, 4, 5, 26], [12, 18], 2)),
    ((9, 3), ([2, 3, 5, 26], [12, 18], 2)),
    ((5, 1), ([1, 2, 26], [12, 18], 1)),
], name="decrease_key")
check(simulate, random_cases(make_ops, brute_simulate), name="decrease_key")

# %% [markdown]
# ## 4. Challenge: Dijkstra with a Fibonacci heap
#
# The most famous use of the Fibonacci heap is bringing Dijkstra's algorithm down to O(E + V log V) in theory:
# each edge causes at most one `decrease_key` (O(1) amortized), and each vertex goes through `extract_min` at most once (O(log V) amortized).
#
# Write `dijkstra(n, edges, source)`: vertices are numbered 0 to n − 1, and `edges` holds directed edges `(u, v, w)` with w ≥ 0.
# Return a list of length n whose i-th entry is the shortest distance from source to i, or `None` if i can't be reached.
#
# How to do it: start with just source in the heap; `insert` a vertex the first time you reach it, and `decrease_key` whenever you find a shorter path later.
# This is the core of LeetCode [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/) (which asks for the largest of all the distances).

# %%
def dijkstra(n, edges, source):
    """Return the shortest distance from source to every vertex; unreachable vertices get None."""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [None] * n
    handle = [None] * n                     # each vertex's node in the heap
    done = [False] * n
    heap = FibHeap()
    dist[source] = 0
    handle[source] = insert(heap, 0, source)
    while heap.n:
        z = extract_min(heap)
        u = z.value
        done[u] = True
        for v, w in adj[u]:
            if done[v]:
                continue
            nd = dist[u] + w
            if dist[v] is None:             # reaching v for the first time
                dist[v] = nd
                handle[v] = insert(heap, nd, v)
            elif nd < dist[v]:              # found a shorter path
                dist[v] = nd
                decrease_key(heap, handle[v], nd)
    return dist
    ### END SOLUTION

# %%
def bellman_ford(n, edges, source):
    """For comparison: the slowest but easiest-to-follow shortest-path method."""
    dist = [None] * n
    dist[source] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] is not None and (dist[v] is None or dist[u] + w < dist[v]):
                dist[v] = dist[u] + w
    return dist


def make_graph(rng):
    n = rng.randint(1, 15)
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20)) for _ in range(rng.randint(0, 40))]
    return (n, edges, rng.randrange(n))


check(dijkstra, [
    ((1, [], 0), [0]),
    ((3, [(0, 1, 5)], 0), [0, 5, None]),
    ((4, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 7)], 0), [0, 3, 1, 4]),
    ((3, [(0, 1, 0), (1, 2, 0)], 2), [None, None, 0]),
])
check(dijkstra, random_cases(make_graph, bellman_ford))

# %% [markdown]
# ## 5. A small experiment: the largest degree, and a race against heapq
#
# A Fibonacci heap guarantees that with n nodes, no node's degree exceeds log_φ n (where φ ≈ 1.618 is the golden ratio).
# We run a long sequence of random operations and record the largest degree that shows up. Then, on the same data, we compare how long it takes to sort with it versus Python's built-in `heapq` (a binary heap).

# %%
import heapq
import time

try:
    rng = random.Random(1910)
    heap, handles, worst = FibHeap(), [], []
    for step in range(30000):
        r = rng.random()
        if r < 0.5 or heap.n == 0:
            handles.append(insert(heap, rng.randint(0, 10 ** 6)))
        elif r < 0.75:
            extract_min(heap).parent = "gone"   # leave a note: this node has left the heap
        else:
            x = rng.choice(handles)
            if x.parent != "gone":
                decrease_key(heap, x, x.key - rng.randint(0, 1000))
        if step % 5000 == 4999 and heap.n:
            biggest = max(r.degree for r in heap.roots)
            worst.append((heap.n, biggest, math.log(heap.n) / math.log((1 + 5 ** 0.5) / 2)))
    for n_now, d, bound in worst:
        print(f"n = {n_now:>5}: largest root degree {d:>2}, theoretical bound log_φ n ≈ {bound:5.1f}")

    data = [rng.random() for _ in range(20000)]
    t0 = time.perf_counter()
    fib_sort(data)
    t1 = time.perf_counter()
    h = list(data)
    heapq.heapify(h)
    [heapq.heappop(h) for _ in range(len(data))]
    t2 = time.perf_counter()
    print(f"Sorting 20000 numbers: Fibonacci heap {t1 - t0:.3f} s, heapq {t2 - t1:.3f} s")
except NotImplementedError:
    print("✏️ Finish consolidate and decrease_key above first, then come back and run this cell.")

# %% [markdown]
# The largest degree stays well below the theoretical bound, which is exactly the guarantee the Fibonacci-number proof gives us.
# And `heapq` is dozens of times faster: partly because it's written in C, but even in the same language, a binary heap lives in one contiguous array
# and needs no pile of pointers, so its constant factors are much smaller. The value of the Fibonacci heap lies in its "theoretical bounds," especially when there are a great many decrease-keys;
# for everyday programming and problem solving, `heapq` plus the trick of "skipping stale entries when they're popped" works great.
#
# ## What's next
#
# - Dijkstra solution: [LeetCode 743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py)
# - The next notebook is `ext-van-emde-boas.ipynb`: when the keys are all smallish integers, you can push below even O(log n).
