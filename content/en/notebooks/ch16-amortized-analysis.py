# %% [markdown]
# # Amortized Analysis
#
# Companion article on the website: [Amortized Analysis](https://algorithm.sectools.tw/en/techniques/amortized-analysis/)
#
# 1. First, some counting: a stack that can pop many elements at once (multipop)
# 2. Write `increment` yourself: add one to a binary counter and return how many bits flipped
# 3. Write `DynamicArray` yourself: a dynamic table that doubles when full and shrinks when only a quarter is left
# 4. Challenge: build a queue from two stacks (the LeetCode 232 pattern)
# 5. Challenge: how many days until it gets warmer (the LeetCode 739 pattern, monotonic stack)

# %% [include] _check.py

# %% [markdown]
# ## 1. Some counting first: the multipop stack
#
# Besides `push` and `pop`, this stack has one more operation, `multipop(k)`: pop k elements at once (or everything, if there aren't enough).
# A single `multipop` can cost as much as n; but each element "goes in once and comes out at most once,"
# so however the operations are arranged, n operations never cost more than 2n in total. This is **aggregate analysis**.

# %%
def run_stack_ops(ops):
    """Run a sequence of operations and return the total actual cost. push costs 1; pop and multipop cost 1 per element popped."""
    stack, cost = [], 0
    for op in ops:
        if op[0] == "push":
            stack.append(op[1])
            cost += 1
        else:
            k = 1 if op[0] == "pop" else op[1]
            popped = min(k, len(stack))
            del stack[len(stack) - popped:]
            cost += popped
    return cost


rng = random.Random(16)
for trial in range(5):
    ops = []
    for _ in range(1000):
        r = rng.random()
        ops.append(("push", 0) if r < 0.6 else ("pop",) if r < 0.8 else ("multipop", rng.randint(1, 50)))
    print(f"Run {trial + 1}: 1000 operations cost {run_stack_ops(ops)} in total, no more than 2 × 1000 = 2000")

# %% [markdown]
# ## 2. A binary counter
#
# `bits` is a list of only 0s and 1s, with `bits[0]` as the lowest bit. Write `increment(bits)`: change `bits` in place so the number it represents goes up by one
# (wrapping around to 0 when every bit is 1), and return how many bits were flipped in total.
#
# Hint: start from the lowest bit; each 1 you meet flips to 0 (a carry), until you reach the first 0, which flips to 1, and you're done.

# %% site
def increment(bits):
    """Add one to the number represented by bits (bits[0] is the lowest bit) and return how many bits flipped."""
    ### BEGIN SOLUTION
    i = 0
    while i < len(bits) and bits[i] == 1:
        bits[i] = 0                     # flip 1 to 0 and carry to the next bit
        i += 1
    if i < len(bits):
        bits[i] = 1                     # flip the first 0 to 1 and stop
        return i + 1
    return i                            # all 1s: overflow, wrap around to 0
    ### END SOLUTION

# %%
def increment_report(bits):
    flips = increment(bits)
    return bits, flips


def increment_brute(bits):
    k = len(bits)
    value = sum(b << i for i, b in enumerate(bits))
    after = [((value + 1) % (1 << k)) >> i & 1 for i in range(k)]
    return after, sum(x != y for x, y in zip(bits, after))


check(increment_report, [
    (([0, 0, 0],), ([1, 0, 0], 1)),
    (([1, 1, 0],), ([0, 0, 1], 3)),
    (([1, 1, 1],), ([0, 0, 0], 3)),
    (([0, 1, 1, 0],), ([1, 1, 1, 0], 1)),
    (([1],), ([0], 1)),
], name="increment")
check(increment_report, random_cases(lambda rng: ([rng.randint(0, 1) for _ in range(rng.randint(1, 10))],), increment_brute), name="increment")

# %%
try:
    for n in [10, 100, 1000, 10000]:
        bits = [0] * 20
        total = sum(increment(bits) for _ in range(n))
        print(f"Adding one {n:>5} times from 0: {total:>5} bits flipped in all, {total / n:.4f} per increment on average (always less than 2)")
except NotImplementedError:
    print("✏️ Finish increment above first, then come back and run this cell.")

# %% [markdown]
# ## 3. A dynamic table
#
# Complete `push` and `pop` in `DynamicArray`. We use a list `slots` whose length equals the capacity to simulate "a fixed-size block of memory,"
# and keep a running total of the actual cost in `cost`: putting an element in or taking one out costs 1, and moving each element during a move also costs 1.
#
# - `push(x)`: if the table is full (`num == capacity`), first switch to a new table with double the capacity (capacity 1 if it was 0), move the old elements over, then put x in.
# - `pop()`: take out the last element and return it. Afterward, if `capacity > 1` and `num` is down to a quarter of the capacity or less (`4 * num <= capacity`),
#   switch to a new table with half the capacity and move the remaining elements over.

# %% site
class DynamicArray:
    def __init__(self):
        self.capacity = 0
        self.slots = []          # always as long as capacity; unused slots hold None
        self.num = 0             # how many elements it holds right now
        self.cost = 0            # running total of the actual cost

    def _move_to(self, new_capacity):
        """Switch to a table with a new capacity and move the current elements over (cost 1 per element moved)."""
        new_slots = [None] * new_capacity
        for i in range(self.num):
            new_slots[i] = self.slots[i]
        self.cost += self.num
        self.slots, self.capacity = new_slots, new_capacity

    def push(self, x):
        ### BEGIN SOLUTION
        if self.num == self.capacity:                 # full: move into a table twice as big
            self._move_to(max(1, 2 * self.capacity))
        self.slots[self.num] = x
        self.num += 1
        self.cost += 1
        ### END SOLUTION

    def pop(self):
        ### BEGIN SOLUTION
        self.num -= 1
        x = self.slots[self.num]
        self.slots[self.num] = None
        self.cost += 1
        if self.capacity > 1 and 4 * self.num <= self.capacity:   # only a quarter left: shrink to half
            self._move_to(self.capacity // 2)
        return x
        ### END SOLUTION

# %%
def table_report(ops):
    """Run a sequence of operations and return (values popped, final contents, final capacity, total cost)."""
    t = DynamicArray()
    popped = [t.pop() if op[0] == "pop" else t.push(op[1]) for op in ops]
    return [x for op, x in zip(ops, popped) if op[0] == "pop"], t.slots[:t.num], t.capacity, t.cost


def table_reference(ops):
    """Another way: just keep track of the numbers without actually moving anything."""
    cap, data, cost, out = 0, [], 0, []
    for op in ops:
        if op[0] == "push":
            if len(data) == cap:
                cost += len(data)
                cap = max(1, 2 * cap)
            data.append(op[1])
            cost += 1
        else:
            out.append(data.pop())
            cost += 1
            if cap > 1 and 4 * len(data) <= cap:
                cost += len(data)
                cap //= 2
    return out, data, cap, cost


def make_ops(rng):
    ops, size = [], 0
    for _ in range(rng.randint(0, 60)):
        if size and rng.random() < 0.45:
            ops.append(("pop",))
            size -= 1
        else:
            ops.append(("push", rng.randint(0, 99)))
            size += 1
    return (ops,)


check(table_report, [
    (([],), ([], [], 0, 0)),
    (([("push", 7)],), ([], [7], 1, 1)),
    (([("push", 1), ("push", 2), ("push", 3)],), ([], [1, 2, 3], 4, 6)),
    (([("push", 1), ("push", 2), ("push", 3), ("pop",), ("pop",)],), ([3, 2], [1], 2, 9)),
    (([("push", 5), ("pop",)],), ([5], [], 1, 2)),
], name="DynamicArray")
check(table_report, random_cases(make_ops, table_reference), name="DynamicArray")

# %%
def within_three(ops):
    """However the operations are arranged, the total cost never exceeds 3 × the number of operations."""
    return table_report(ops)[3] <= 3 * len(ops)


check(within_three, random_cases(make_ops, lambda ops: True), name="total cost ≤ 3 × number of operations")

# %% [markdown]
# ## 4. Challenge: build a queue from two stacks
#
# A queue is "first in, first out," and a stack is "last in, first out." Using only two stacks (Python lists, with just `append` and `pop()`),
# build a queue: `push(x)` adds x to the back of the line, `pop()` removes and returns the element at the front, `peek()` looks at the front without removing it, and `empty()` says whether the queue is empty.
# This is the pattern of LeetCode [232. Implement Queue using Stacks](https://leetcode.com/problems/implement-queue-using-stacks/).
#
# Hint: new elements always go into `inbox`. When you need to take something out and `outbox` is empty, pour all of `inbox` into `outbox` (which reverses the order, exactly as needed).
# Pouring many elements at once looks expensive, but each element is poured at most once in its lifetime, so every operation has O(1) amortized cost.
# When you pour, add the number of elements poured to `self.moves`; the tests check that it never exceeds the number of pushes.

# %%
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []
        self.moves = 0                     # total number of elements poured from inbox into outbox

    def push(self, x):
        ### BEGIN SOLUTION
        self.inbox.append(x)
        ### END SOLUTION

    def _refill(self):
        ### BEGIN SOLUTION
        if not self.outbox:                # pour only when outbox is empty, so the order stays right
            while self.inbox:
                self.outbox.append(self.inbox.pop())
                self.moves += 1
        ### END SOLUTION

    def pop(self):
        self._refill()
        return self.outbox.pop()

    def peek(self):
        self._refill()
        return self.outbox[-1]

    def empty(self):
        return not self.inbox and not self.outbox

# %%
from collections import deque


def queue_report(ops):
    """Return (the result of each pop/peek/empty, whether moves stayed within the number of pushes)."""
    q, out = TwoStackQueue(), []
    for op in ops:
        if op[0] == "push":
            q.push(op[1])
        else:
            out.append(getattr(q, op[0])())
    pushes = sum(op[0] == "push" for op in ops)
    return out, q.moves <= pushes


def queue_reference(ops):
    d, out = deque(), []
    for op in ops:
        if op[0] == "push":
            d.append(op[1])
        elif op[0] == "pop":
            out.append(d.popleft())
        elif op[0] == "peek":
            out.append(d[0])
        else:
            out.append(not d)
    return out, True


def make_queue_ops(rng):
    ops, size = [], 0
    for _ in range(rng.randint(0, 40)):
        r = rng.random()
        if size and r < 0.35:
            ops.append(("pop",))
            size -= 1
        elif size and r < 0.5:
            ops.append(("peek",))
        elif r < 0.55:
            ops.append(("empty",))
        else:
            ops.append(("push", rng.randint(0, 99)))
            size += 1
    return (ops,)


check(queue_report, [
    (([("empty",)],), ([True], True)),
    (([("push", 1), ("pop",), ("push", 2), ("push", 3), ("pop",), ("peek",), ("empty",)],), ([1, 2, 3, False], True)),
    (([("push", 4), ("push", 8), ("peek",), ("pop",), ("push", 15), ("pop",), ("pop",), ("empty",)],), ([4, 4, 8, 15, True], True)),
], name="TwoStackQueue")
check(queue_report, random_cases(make_queue_ops, queue_reference), name="TwoStackQueue")

# %% [markdown]
# ## 5. Challenge: how many days until it gets warmer
#
# Given each day's temperature `temps`, return a list whose i-th number is "starting from day i, how many more days until a higher temperature," or 0 if that never happens.
# This is the pattern of LeetCode [739. Daily Temperatures](https://leetcode.com/problems/daily-temperatures/).
#
# Hint: use a stack to remember the days that "haven't found a warmer day yet" (temperatures get lower from bottom to top). When a new day comes, pop every colder day off the top of the stack;
# each one's answer is the distance between the two days. The while loop might look like it could run many times, but each day is pushed at most once and popped at most once, so the total is O(n). That's aggregate analysis at work.

# %%
def days_until_warmer(temps):
    """Return, for each day, how many more days until a higher temperature (0 if never)."""
    ### BEGIN SOLUTION
    answer = [0] * len(temps)
    waiting = []                                   # days still waiting (indexes); temperatures decrease from bottom to top
    for day, t in enumerate(temps):
        while waiting and temps[waiting[-1]] < t:  # today is warmer: their wait is over
            prev = waiting.pop()
            answer[prev] = day - prev
        waiting.append(day)
    return answer
    ### END SOLUTION

# %%
def warmer_brute(temps):
    n = len(temps)
    return [next((j - i for j in range(i + 1, n) if temps[j] > temps[i]), 0) for i in range(n)]


check(days_until_warmer, [
    (([],), []),
    (([25],), [0]),
    (([20, 21, 22],), [1, 1, 0]),
    (([22, 21, 20],), [0, 0, 0]),
    (([18, 16, 17, 16, 19, 18],), [4, 1, 2, 1, 0, 0]),
    (([24, 24, 25],), [2, 1, 0]),
])
check(days_until_warmer, random_cases(lambda rng: ([rng.randint(10, 20) for _ in range(rng.randint(0, 30))],), warmer_brute))

# %%
import time

try:
    temps = [random.randint(0, 40) for _ in range(200000)]
    start = time.perf_counter()
    days_until_warmer(temps)
    print(f"Two hundred thousand days of temperatures took only {(time.perf_counter() - start) * 1000:.0f} ms: each day goes on and off the stack at most once.")
except NotImplementedError:
    print("✏️ Finish days_until_warmer above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - This chapter doesn't have solutions of its own, but "monotonic stack" and "queue from two stacks" are both very common LeetCode patterns, and they're well worth a second look through the lens of amortization.
# - The next notebook is `ch17-augmenting-data-structures.ipynb`: store a bit more information in a familiar data structure, and it can answer many more kinds of questions.
