# %% [markdown]
# # Elementary Data Structures: Arrays, Stacks, Queues and Linked Lists
#
# Companion article: [Elementary Data Structures](https://algorithm.sectools.tw/en/data-structures/elementary/)
#
# 1. How a matrix sits in memory: the row-major position formula
# 2. Stacks: first, a complete example
# 3. Practice: write a queue on a circular array, `CircularQueue`
# 4. Practice: a doubly linked list with a sentinel, `DoublyLinkedList`
# 5. Practice: left-child, right-sibling (turning a tree with any number of children per node into one with two pointers per node)
# 6. Challenge: rearranging train cars (the pattern of UVa 514, a classic CPE problem)
# 7. Small experiment: why you shouldn't use `list.pop(0)` as a queue

# %% [include] _check.py

# %% [markdown]
# ## 1. How a matrix sits in memory
#
# Memory is just one long row of contiguous boxes. To fit a `rows × cols` matrix into it, the most common approach is **row-major** order:
# row 0 goes in first (left to right), then row 1, and so on, so `A[r][c]` lands in box `r * cols + c`.
# The opposite, **column-major** order, goes column by column, and the position is `c * rows + r`.

# %%
def row_major_index(r, c, rows, cols):
    return r * cols + c


def col_major_index(r, c, rows, cols):
    return c * rows + r


A = [[11, 12, 13, 14],
     [21, 22, 23, 24],
     [31, 32, 33, 34]]
rows, cols = len(A), len(A[0])
flat_row = [A[r][c] for r in range(rows) for c in range(cols)]
flat_col = [A[r][c] for c in range(cols) for r in range(rows)]
print("Flattened row-major:   ", flat_row)
print("Flattened column-major:", flat_col)
for r, c in [(0, 0), (1, 2), (2, 1)]:
    k1, k2 = row_major_index(r, c, rows, cols), col_major_index(r, c, rows, cols)
    print(f"A[{r}][{c}] = {A[r][c]}: box {k1} in row-major order ({flat_row[k1]}), box {k2} in column-major order ({flat_col[k2]})")

# %% [markdown]
# However big the matrix is, finding a position takes just one multiplication and one addition, so reading any box is O(1).
#
# ## 2. Stacks: first, a complete example
#
# A stack is "last-in, first-out (LIFO)": whatever went in last comes out first.
# Below it's built on a fixed-size array, where `top` is the position of the top element and is −1 when the stack is empty.
# The code in this section is already written. Read it and run it first; the queue coming up uses the same style.

# %%
class ArrayStack:
    """A stack built on a fixed-size array."""

    def __init__(self, capacity):
        self.data = [None] * capacity
        self.top = -1                        # position of the top element; −1 means empty

    def push(self, x):
        if self.top == len(self.data) - 1:
            raise OverflowError("stack is full (overflow)")
        self.top += 1
        self.data[self.top] = x

    def pop(self):
        if self.top == -1:
            raise IndexError("stack is empty (underflow)")
        self.top -= 1
        return self.data[self.top + 1]

    def __len__(self):
        return self.top + 1


s = ArrayStack(3)
for x in [4, 9, 2]:
    s.push(x)
print("Pushed 4, 9, 2 in that order; they come out in this order:", [s.pop(), s.pop(), s.pop()])
try:
    s.pop()
except IndexError as error:
    print("Popping once more:", error)

# %% [markdown]
# In everyday Python, just use a `list` with `append` and `pop()` as your stack; both are (amortized) O(1).
#
# ## 3. Practice: write a queue on a circular array
#
# A queue is "first-in, first-out (FIFO)". When you build one on an array, `head` points to the front element, `tail` points to the next free box, and `size` records how many elements there are.
# When either pointer reaches the end of the array, `% capacity` wraps it back to box 0, so no element ever has to be moved.
#
# - `enqueue(x)`: if it's full, `raise OverflowError`; otherwise put x at `tail`, move `tail` ahead one box, and add one to `size`.
# - `dequeue()`: if it's empty, `raise IndexError`; otherwise take the element at `head`, move `head` ahead one box, and subtract one from `size`.

# %% site
class CircularQueue:
    """A queue built on a fixed-size circular array."""

    def __init__(self, capacity):
        self.data = [None] * capacity
        self.head = 0                        # which box holds the front element
        self.tail = 0                        # which box the next new element goes in
        self.size = 0                        # how many elements there are right now

    def enqueue(self, x):
        """Put x at the back of the line; raise OverflowError if the queue is full."""
        ### BEGIN SOLUTION
        if self.size == len(self.data):
            raise OverflowError("queue is full (overflow)")
        self.data[self.tail] = x
        self.tail = (self.tail + 1) % len(self.data)   # at the end, wrap back to 0
        self.size += 1
        ### END SOLUTION

    def dequeue(self):
        """Remove and return the front element; raise IndexError if the queue is empty."""
        ### BEGIN SOLUTION
        if self.size == 0:
            raise IndexError("queue is empty (underflow)")
        x = self.data[self.head]
        self.data[self.head] = None          # not required, but lets the old value be reclaimed sooner
        self.head = (self.head + 1) % len(self.data)
        self.size -= 1
        return x
        ### END SOLUTION

    def __len__(self):
        return self.size

# %%
from collections import deque


def run_queue(capacity, ops):
    """Run ops in order and record the result of each one; finally, add how many elements are left in the queue."""
    q = CircularQueue(capacity)
    out = []
    for op in ops:
        if op[0] == "enq":
            try:
                q.enqueue(op[1])
                out.append("ok")
            except OverflowError:
                out.append("overflow")
        else:
            try:
                out.append(q.dequeue())
            except IndexError:
                out.append("underflow")
    out.append(len(q))
    return out


def run_queue_brute(capacity, ops):
    """Reference version: use Python's deque and check the capacity by hand."""
    q, out = deque(), []
    for op in ops:
        if op[0] == "enq":
            if len(q) == capacity:
                out.append("overflow")
            else:
                q.append(op[1])
                out.append("ok")
        else:
            out.append(q.popleft() if q else "underflow")
    out.append(len(q))
    return out


def make_queue_case(rng):
    ops = [("enq", rng.randint(0, 99)) if rng.random() < 0.55 else ("deq",) for _ in range(rng.randint(0, 40))]
    return (rng.randint(1, 6), ops)


check(run_queue, [
    ((3, [("enq", 1), ("enq", 2), ("deq",), ("enq", 3), ("enq", 4), ("deq",), ("deq",), ("deq",)]), ["ok", "ok", 1, "ok", "ok", 2, 3, 4, 0]),
    ((2, [("deq",)]), ["underflow", 0]),
    ((2, [("enq", 5), ("enq", 6), ("enq", 7)]), ["ok", "ok", "overflow", 2]),
    ((1, [("enq", 8), ("deq",), ("enq", 9), ("deq",), ("deq",)]), ["ok", 8, "ok", 9, "underflow", 0]),
], name="CircularQueue")
check(run_queue, random_cases(make_queue_case, run_queue_brute), name="CircularQueue")

# %% [markdown]
# ## 4. Practice: a doubly linked list with a sentinel
#
# Each node has three fields: `key`, `prev` and `next`. The list always contains a **sentinel**, `self.nil`, that holds no data:
# its `next` is the first node and its `prev` is the last node; when the list is empty, both point to itself.
# With a sentinel, neither inserting nor deleting needs special handling for edge cases like "the list is empty" or "we're deleting the first node."
#
# Please finish three methods:
#
# - `insert_after(p, key)`: attach a new node right after node `p` and return the new node. It only takes changing 4 pointers.
# - `search(key)`: start at `nil.next` and walk forward, returning the first node with a matching key; if there isn't one, return `self.nil`.
# - `delete(x)`: remove node `x` from the list. It only takes changing 2 pointers.

# %% site
class Node:
    def __init__(self, key):
        self.key = key
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """A doubly linked list with a sentinel."""

    def __init__(self):
        self.nil = Node(None)                # the sentinel: holds no data, always there
        self.nil.next = self.nil
        self.nil.prev = self.nil

    def insert_after(self, p, key):
        """Attach a new node right after node p and return the new node."""
        ### BEGIN SOLUTION
        x = Node(key)
        x.next = p.next                      # first the new node meets its neighbors
        x.prev = p
        p.next.prev = x                      # then the neighbors point to the new node
        p.next = x
        return x
        ### END SOLUTION

    def search(self, key):
        """Return the first node with a matching key; if there isn't one, return the sentinel self.nil."""
        ### BEGIN SOLUTION
        x = self.nil.next
        while x is not self.nil and x.key != key:
            x = x.next
        return x
        ### END SOLUTION

    def delete(self, x):
        """Remove node x (not the sentinel) from the list."""
        ### BEGIN SOLUTION
        x.prev.next = x.next
        x.next.prev = x.prev
        ### END SOLUTION

    def push_front(self, key):
        return self.insert_after(self.nil, key)

    def push_back(self, key):
        return self.insert_after(self.nil.prev, key)

    def to_list(self):
        out, x = [], self.nil.next
        while x is not self.nil:
            out.append(x.key)
            x = x.next
        return out

    def to_list_backward(self):
        out, x = [], self.nil.prev
        while x is not self.nil:
            out.append(x.key)
            x = x.prev
        return out

# %%
def run_list(ops):
    """Run ops in order. Return (the result of each operation, the list read front to back, the list read back to front and then reversed)."""
    lst, results = DoublyLinkedList(), []
    for op, key in ops:
        if op == "front":
            lst.push_front(key)
        elif op == "back":
            lst.push_back(key)
        elif op == "find":
            results.append(lst.search(key) is not lst.nil)
        else:  # "del": delete it if found, and report whether anything was deleted
            x = lst.search(key)
            if x is not lst.nil:
                lst.delete(x)
            results.append(x is not lst.nil)
    return results, lst.to_list(), lst.to_list_backward()[::-1]


def run_list_brute(ops):
    """Reference version: use a Python list."""
    a, results = [], []
    for op, key in ops:
        if op == "front":
            a.insert(0, key)
        elif op == "back":
            a.append(key)
        elif op == "find":
            results.append(key in a)
        else:
            results.append(key in a)
            if key in a:
                a.remove(key)                # removes the first occurrence
    return results, a, list(a)


def make_list_case(rng):
    return ([(rng.choice(["front", "back", "back", "find", "del"]), rng.randint(0, 6)) for _ in range(rng.randint(0, 30))],)


check(run_list, [
    (([],), ([], [], [])),
    (([("front", 1), ("front", 2), ("back", 3)],), ([], [2, 1, 3], [2, 1, 3])),
    (([("back", 5), ("del", 5), ("find", 5)],), ([True, False], [], [])),
    (([("back", 1), ("back", 2), ("back", 1), ("del", 1), ("find", 1)],), ([True, True], [2, 1], [2, 1])),
    (([("del", 9), ("front", 9)],), ([False], [9], [9])),
], name="DoublyLinkedList")
check(run_list, random_cases(make_list_case, run_list_brute), name="DoublyLinkedList")

# %% [markdown]
# ## 5. Practice: left-child, right-sibling
#
# In an ordinary rooted tree, each node can have a different number of children. The **left-child, right-sibling** representation lets every node get by with just two pointers:
# `left[u]` points to u's first child, and `right[u]` points to u's next sibling (`None` if there isn't one).
#
# Here a tree is given as a `children` dictionary: `children[u]` is the list of u's children (from left to right). A leaf may be missing from the dictionary, or it may map to an empty list.
#
# - (a) `to_lcrs(children, root)`: return two dictionaries, `(left, right)`, with an entry for **every** node in the tree (`None` where there's nothing).
# - (b) `height_lcrs(root, left, right)`: using only `left` and `right`, work out the height of the original tree (a tree that is just a root has height 0).
#
# Hint: u's children are exactly the nodes you pass when you "take `left` once, then keep following `right`."

# %%
def to_lcrs(children, root):
    """Convert child lists to left-child, right-sibling form and return (left, right)."""
    ### BEGIN SOLUTION
    left, right = {}, {}
    stack = [root]
    right[root] = None                       # the root has no siblings
    while stack:
        u = stack.pop()
        kids = children.get(u, [])
        left[u] = kids[0] if kids else None
        for i, c in enumerate(kids):
            right[c] = kids[i + 1] if i + 1 < len(kids) else None
            stack.append(c)
    return left, right
    ### END SOLUTION


def height_lcrs(root, left, right):
    """Using only left and right, work out the height of the original rooted tree."""
    ### BEGIN SOLUTION
    best = 0
    stack = [(root, 0)]
    while stack:
        u, d = stack.pop()
        best = max(best, d)
        c = left[u]
        while c is not None:                 # visit each of u's children
            stack.append((c, d + 1))
            c = right[c]
    return best
    ### END SOLUTION

# %%
def children_from_lcrs(root, left, right):
    """Turn (left, right) back into child lists, to check to_lcrs."""
    out = {}
    stack = [root]
    while stack:
        u = stack.pop()
        kids, c = [], left[u]
        while c is not None:
            kids.append(c)
            c = right[c]
        out[u] = kids
        stack.extend(kids)
    return out


def lcrs_round_trip(children, root):
    left, right = to_lcrs(children, root)
    nodes = {root} | {c for kids in children.values() for c in kids}
    return set(left) == nodes and set(right) == nodes and children_from_lcrs(root, left, right) == {u: children.get(u, []) for u in nodes}


def height_brute(children, root):
    kids = children.get(root, [])
    return 0 if not kids else 1 + max(height_brute(children, c) for c in kids)


def random_tree(rng):
    n = rng.randint(1, 15)
    children = {0: []}
    for v in range(1, n):
        p = rng.randrange(v)
        children.setdefault(p, []).append(v)
        children[v] = []
    return children, 0


sample = {"A": ["B", "C", "D"], "B": ["E", "F"], "D": ["G", "H", "I"]}
check(lcrs_round_trip, [((sample, "A"), True), (({}, "R"), True), (({"R": ["S"], "S": ["T"]}, "R"), True)], name="to_lcrs")
check(lcrs_round_trip, random_cases(random_tree, lambda c, r: True), name="to_lcrs")


def height_via_lcrs(children, root):
    return height_lcrs(root, *to_lcrs(children, root))


check(height_via_lcrs, [((sample, "A"), 2), (({}, "R"), 0), (({"R": ["S"], "S": ["T"]}, "R"), 2)], name="height_lcrs")
check(height_via_lcrs, random_cases(random_tree, height_brute), name="height_lcrs")

# %% [markdown]
# ## 6. Challenge: rearranging train cars (the UVa 514 pattern)
#
# Here's [UVa 514 Rails](https://onlinejudge.org/external/5/514.pdf), a classic that comes up often in CPE (a programming proficiency exam held in Taiwan that uses UVa problems), in our own words:
# train cars numbered 1, 2, …, n roll in from the east, in that order, into a station with "only one entrance," and then leave westward through that same entrance.
# The cars inside the station are like a pile of plates: only the car that came in last can leave first. Given a desired departure order `order`, can it be done?
#
# Think about it: the station is really a stack. Go through the cars in `order` one at a time: push cars that haven't entered yet into the station one by one
# until the car you want is on top; if it's already buried underneath, it can't be done.

# %%
def can_arrange(order):
    """order is a permutation of 1..n. Return whether one stack can produce this departure order."""
    ### BEGIN SOLUTION
    station = []                             # the station: a stack
    nxt = 1                                  # the next car that hasn't entered yet
    for want in order:
        while nxt <= want:                   # the car we want hasn't entered: push in every car up to it
            station.append(nxt)
            nxt += 1
        if station[-1] != want:              # the car we want is buried underneath and can't get out
            return False
        station.pop()
    return True
    ### END SOLUTION

# %%
def reachable_orders(n):
    """Reference version: try every way of "pushing in / sending out" and collect every departure order that's possible."""
    found = set()

    def go(nxt, station, out):
        if len(out) == n:
            found.add(tuple(out))
            return
        if nxt <= n:
            go(nxt + 1, station + [nxt], out)
        if station:
            go(nxt, station[:-1], out + [station[-1]])

    go(1, [], [])
    return found


_reachable = {n: reachable_orders(n) for n in range(1, 8)}


def make_rails_case(rng):
    n = rng.randint(1, 7)
    order = list(range(1, n + 1))
    rng.shuffle(order)
    return (order,)


check(can_arrange, [
    (([1, 2, 3, 4, 5],), True),
    (([5, 4, 3, 2, 1],), True),
    (([5, 4, 1, 2, 3],), False),
    (([3, 1, 2],), False),
    (([2, 1, 3],), True),
    (([1],), True),
])
check(can_arrange, random_cases(make_rails_case, lambda order: tuple(order) in _reachable[len(order)]))

# %% [markdown]
# A fun fact: among the permutations of length n, how many can be produced with one stack? Run the cell below and see whether you recognize this sequence.

# %%
print([len(_reachable[n]) for n in range(1, 8)])

# %% [markdown]
# 1, 2, 5, 14, 42, 132, 429, … These are the Catalan numbers, which also count "how many ways n pairs of parentheses can be correctly matched."
# A stack's "push in" and "take out" behave exactly like an opening and a closing parenthesis.
#
# ## 7. Small experiment: why you shouldn't use `list.pop(0)` as a queue
#
# After `list.pop(0)` removes the first element, every element behind it has to shift forward one box, which is O(n); `deque.popleft()` is O(1).
# The `CircularQueue` you wrote is O(1) too.

# %%
import time


def drain(make, pop_front, n):
    q = make(range(n))
    start = time.perf_counter()
    for _ in range(n):
        pop_front(q)
    return (time.perf_counter() - start) * 1000


for n in [10000, 40000]:
    t_list = drain(list, lambda q: q.pop(0), n)
    t_deque = drain(deque, lambda q: q.popleft(), n)
    print(f"n = {n:>6,}: list.pop(0) took {t_list:7.1f} ms; deque.popleft() took {t_deque:5.1f} ms")

try:
    q = CircularQueue(40000)
    for x in range(40000):
        q.enqueue(x)
    start = time.perf_counter()
    while len(q):
        q.dequeue()
    print(f"Your CircularQueue took {(time.perf_counter() - start) * 1000:.1f} ms to take out 40,000 elements")
except NotImplementedError:
    print("✏️ Finish CircularQueue above first, then come back and run this cell.")

# %% [markdown]
# When n becomes 4 times as big, the time for `list.pop(0)` grows by several factors of 4 (16 times in theory; that's the flavor of O(n²)), while `deque` only grows about 4 times (O(n)).
#
# ## What's next
#
# - CPE problem: [a solution to UVa 514 Rails](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva514_rails.py)
# - LeetCode: [20. Valid Parentheses](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0020_valid_parentheses.py), [232. Implement Queue using Stacks](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0232_implement_queue_using_stacks.py) (solution comments are in Chinese)
# - The next notebook is `ch11-hash-tables.ipynb`: finding things in O(1) time on average, without checking them one by one.
