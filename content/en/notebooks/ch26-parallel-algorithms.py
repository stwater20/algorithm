# %% [markdown]
# # Parallel Algorithms
#
# Companion article on the website: [Parallel Algorithms](https://algorithm.sectools.tw/en/topics/parallel-algorithms/)
#
# 1. Draw a parallel program as a computation DAG and work out its work and span
# 2. Write your own greedy scheduler: with only p processors, how many steps does it take?
# 3. Race conditions: list every interleaving of two workers and see which answers come out
# 4. Parallel merge sort: use plain Python to simulate "at the same time" and measure how short the span gets
# 5. Challenge: LeetCode 1114 Print in Order (use `threading.Event` to put things in order)
# 6. A small experiment: really start several threads, watch a race condition happen, then fix it with a `Lock`
#
# A quick note: CPython lets only one thread run Python code at a time (this is called the GIL),
# so this notebook is about the **structure** and the **analysis** of parallel programs, not about getting real speedups in Python.

# %% [include] _check.py

# %% [markdown]
# ## 0. Drawing PFib as a computation DAG
#
# Here is `pfib` from the website (`spawn` and `sync` are written as comments; remove the comments and it's an ordinary recursion):
#
# ```python
# def pfib(n):
#     if n <= 1:
#         return n
#     x = pfib(n - 1)   # spawn: this call can go to another processor
#     y = pfib(n - 2)   # meanwhile, compute this one yourself
#     # sync: wait for the spawned call to finish before using x
#     return x + y
# ```
#
# Each call to `pfib(k)` (k ≥ 2) is cut into three strands, runs of instructions with nothing in between:
# `k` (check k ≤ 1, then spawn), `k′` (call pfib(k − 2) yourself), and `k+` (add after the sync).
# The function `fib_dag(n)` below builds this graph, with nodes numbered the same way as in the website's figure.
# A graph is written as `(number of nodes, edges)`, and a pair `(u, v)` in `edges` means "v has to wait until u is done before it can start."

# %%
def fib_dag(n):
    """Return the computation DAG of PFib(n): (number of nodes, edges, label of each node)."""
    labels, edges = [], []

    def build(k):
        if k <= 1:
            labels.append(str(k))
            v = len(labels) - 1
            return v, v
        a = len(labels)
        labels.append(str(k))           # first strand: check k, spawn pfib(k − 1)
        left = build(k - 1)
        b = len(labels)
        labels.append(f"{k}′")          # second strand: call pfib(k − 2) yourself
        right = build(k - 2)
        d = len(labels)
        labels.append(f"{k}+")          # third strand: after the sync, add the two answers
        edges.extend([(a, b), (a, left[0]), (b, right[0]), (left[1], d), (right[1], d)])
        return a, d                     # the first and last strands of this call

    build(n)
    return len(labels), edges, labels


n_nodes, edges, labels = fib_dag(3)
print("PFib(3) has", n_nodes, "nodes:", labels)
print("Edges:", [(labels[u], labels[v]) for u, v in edges])

# %% [markdown]
# ## 1. Work and span
#
# - **Work** T₁: the number of nodes, which is how many steps it takes with only one processor.
# - **Span** T∞: how many nodes lie on the longest path, which is the number of steps no amount of processors can save you.
#
# Please finish `work_and_span(n_nodes, edges)` so that it returns `(work, span)`.
# Hint: the node numbers are **not necessarily** in dependency order. You can first decide the processing order with
# "add a node to the queue once its in-degree drops to zero" (Kahn's topological sort), and then update `longest[v]`
# (how many nodes are on the longest path ending at v) as you go. When there are no nodes at all, the span is 0.

# %% site
def work_and_span(n_nodes, edges):
    """Return (work, span): the work is the number of nodes, the span is how many nodes are on the longest path."""
    ### BEGIN SOLUTION
    succs = [[] for _ in range(n_nodes)]
    indegree = [0] * n_nodes
    for u, v in edges:
        succs[u].append(v)
        indegree[v] += 1
    longest = [1] * n_nodes          # longest[v]: how many nodes are on the longest path ending at v
    queue = [v for v in range(n_nodes) if indegree[v] == 0]
    for u in queue:                  # topological order: everything u depends on has been handled
        for v in succs[u]:
            longest[v] = max(longest[v], longest[u] + 1)
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    return n_nodes, max(longest, default=0)
    ### END SOLUTION

# %%
def brute_span(n_nodes, edges):
    """The slow way: start from every node, walk every path, and keep the longest one."""
    succs = [[] for _ in range(n_nodes)]
    for u, v in edges:
        succs[u].append(v)

    def walk(v):
        return 1 + max((walk(w) for w in succs[v]), default=0)

    return n_nodes, max((walk(v) for v in range(n_nodes)), default=0)


def random_dag(rng):
    """A random DAG: pick a hidden order first and only connect earlier to later; then shuffle the numbers."""
    n = rng.randint(0, 8)
    order = rng.sample(range(n), n)
    edges = [(order[i], order[j]) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.35]
    return (n, edges)


check(work_and_span, [
    ((*fib_dag(2)[:2],), (5, 4)),
    ((*fib_dag(5)[:2],), (29, 10)),
    ((0, []), (0, 0)),
    ((3, []), (3, 1)),                               # three unrelated jobs
    ((4, [(3, 2), (2, 1), (1, 0)]), (4, 4)),        # a chain, numbered backward
    ((5, [(0, 4), (1, 4), (2, 4), (3, 4)]), (5, 2)),
])
check(work_and_span, random_cases(random_dag, brute_span))

# %% [markdown]
# Once that works, see how the parallelism T₁ / T∞ of PFib(n) changes as n grows:
# the work grows exponentially like the Fibonacci numbers, but the span is only 2n, so the parallelism grows very fast.

# %%
try:
    for n in range(2, 13, 2):
        n_nodes, edges, _ = fib_dag(n)
        work, span = work_and_span(n_nodes, edges)
        print(f"PFib({n:>2}): work {work:>4}, span {span:>2}, parallelism ≈ {work / span:6.1f}")
except NotImplementedError:
    print("✏️ Finish work_and_span above first, then come back and run this cell.")

# %% [markdown]
# ## 2. A greedy scheduler
#
# With only `p` processors, a greedy scheduler does the same thing at every step:
# it takes the nodes whose prerequisites are all done (the ready nodes) and runs up to `p` of them, **smallest number first**.
#
# - If `p` or more nodes are ready: this is a **complete step**, and every processor has something to do.
# - If fewer than `p` are ready: this is an **incomplete step**; they all run, and some processors sit idle.
#
# Please finish `greedy_steps(n_nodes, edges, p)` so that it returns how many steps it takes to finish everything.
# The figure on the website is drawn step by step with exactly this rule, so you can compare your results with PFib(5).

# %% site
def greedy_steps(n_nodes, edges, p):
    """Greedy scheduling: at each step, run up to p ready nodes (smaller numbers first); return the number of steps."""
    ### BEGIN SOLUTION
    waiting = [0] * n_nodes        # how many prerequisites are still unfinished
    succs = [[] for _ in range(n_nodes)]
    for u, v in edges:
        waiting[v] += 1
        succs[u].append(v)
    ready = [v for v in range(n_nodes) if waiting[v] == 0]
    steps = 0
    while ready:
        steps += 1
        ready.sort()               # smaller numbers go first
        if len(ready) >= p:        # complete step: all p processors are busy
            run, ready = ready[:p], ready[p:]
        else:                      # incomplete step: run them all; some sit idle
            run, ready = ready, []
        for u in run:
            for v in succs[u]:
                waiting[v] -= 1
                if waiting[v] == 0:
                    ready.append(v)
    return steps
    ### END SOLUTION

# %%
def brute_greedy(n_nodes, edges, p):
    """The slow way: at every step, scan all the nodes again to find the ready ones."""
    done = [False] * n_nodes
    steps = 0
    while not all(done):
        ready = [v for v in range(n_nodes) if not done[v] and all(done[u] for u, w in edges if w == v)]
        for v in ready[:p]:
            done[v] = True
        steps += 1
    return steps


def random_schedule(rng):
    n, edges = random_dag(rng)
    return (n, edges, rng.randint(1, 4))


PFIB5 = fib_dag(5)[:2]
check(greedy_steps, [
    ((*PFIB5, 1), 29),          # one processor: one node per step, equal to the work
    ((*PFIB5, 2), 16),
    ((*PFIB5, 3), 13),
    ((*PFIB5, 6), 10),          # enough processors: equal to the span
    ((0, [], 3), 0),
    ((5, [], 2), 3),            # five independent jobs, two processors: 2 + 2 + 1
    ((4, [(0, 1), (1, 2), (2, 3)], 4), 4),
])
check(greedy_steps, random_cases(random_schedule, brute_greedy))

# %% [markdown]
# Next, let's check the most important theorem of this chapter: the number of greedy steps T_p always satisfies
#
# max(⌈T₁ / p⌉, T∞) ≤ T_p ≤ T₁ / p + T∞
#
# The left side is the lower bound that no schedule can escape (the work law and the span law); the right side is the greedy scheduler's guarantee.

# %%
import math

try:
    rng = random.Random(26)
    count = 0
    for _ in range(2000):
        n, edges = random_dag(rng)
        p = rng.randint(1, 5)
        work, span = work_and_span(n, edges)
        t = greedy_steps(n, edges, p)
        assert max(math.ceil(work / p), span) <= t <= work / p + span, (n, edges, p)
        count += 1
    print(f"All {count} random examples satisfy max(⌈T₁/p⌉, T∞) ≤ T_p ≤ T₁/p + T∞.")
    n_nodes, edges, _ = fib_dag(8)
    work, span = work_and_span(n_nodes, edges)
    print(f"PFib(8): T₁ = {work}, T∞ = {span}, parallelism ≈ {work / span:.1f}")
    for p in (1, 2, 4, 8, 16, 32):
        t = greedy_steps(n_nodes, edges, p)
        print(f"  p = {p:>2}: T_p = {t:>3}, speedup {work / t:5.2f}x, bound T₁/p + T∞ = {work / p + span:6.1f}")
except NotImplementedError:
    print("✏️ Finish work_and_span and greedy_steps above first, then come back and run this cell.")

# %% [markdown]
# When p is much smaller than the parallelism, the speedup is almost exactly p; once p gets close to or passes the parallelism, the span holds the speedup back.
#
# ## 3. Race conditions: every interleaving
#
# Two workers, A and B, share a variable `x`, and each has their own register `r` that starts at 0. Each worker's program is a list of actions:
#
# | Action | Meaning |
# | --- | --- |
# | `"read"` | r = x (copy x into your own register) |
# | `"add1"` | r = r + 1 |
# | `"double"` | r = r * 2 |
# | `"write"` | x = r (write the register back to x) |
#
# Each worker's actions must happen in order, but the two workers can be interleaved in any way.
# Please finish `all_outcomes(prog_a, prog_b, x0)`: try **every** interleaving and return the values `x` can end up with (sorted, no duplicates).
# Hint: use recursion. The state is "how far A has gotten, how far B has gotten, the current x, and both registers," and at each step you decide who does the next action.

# %%
def apply(op, x, r):
    """Carry out one action and return the new (x, r). x is the shared variable; r is this worker's own register."""
    if op == "read":
        return x, x
    if op == "add1":
        return x, r + 1
    if op == "double":
        return x, r * 2
    if op == "write":
        return r, r
    raise ValueError(f"Unknown action: {op}")

# %% site
def all_outcomes(prog_a, prog_b, x0):
    """Try every interleaving of A's and B's actions and return the possible final values of x (sorted)."""
    ### BEGIN SOLUTION
    results = set()

    def go(i, j, x, ra, rb):
        if i == len(prog_a) and j == len(prog_b):
            results.add(x)                     # both workers are done
            return
        if i < len(prog_a):                    # give the next action to A
            nx, nra = apply(prog_a[i], x, ra)
            go(i + 1, j, nx, nra, rb)
        if j < len(prog_b):                    # or give it to B
            nx, nrb = apply(prog_b[j], x, rb)
            go(i, j + 1, nx, ra, nrb)

    go(0, 0, x0, 0, 0)
    return sorted(results)
    ### END SOLUTION

# %%
import itertools


def brute_outcomes(prog_a, prog_b, x0):
    """The slow way: choose A's positions out of all positions, then run everything step by step in that order."""
    n = len(prog_a) + len(prog_b)
    results = set()
    for spots in itertools.combinations(range(n), len(prog_a)):
        x, regs, pos = x0, [0, 0], [0, 0]
        for k in range(n):
            w = 0 if k in spots else 1
            prog = prog_a if w == 0 else prog_b
            x, regs[w] = apply(prog[pos[w]], x, regs[w])
            pos[w] += 1
        results.add(x)
    return sorted(results)


OPS = ["read", "add1", "double", "write"]


def random_programs(rng):
    a = [rng.choice(OPS) for _ in range(rng.randint(0, 4))]
    b = [rng.choice(OPS) for _ in range(rng.randint(0, 4))]
    return (a, b, rng.randint(0, 5))


INC = ["read", "add1", "write"]
check(all_outcomes, [
    ((INC, INC, 10), [11, 12]),                              # the website's example: one increment lost, or correct
    ((["read", "double", "write"], INC, 3), [4, 6, 7, 8]),   # add then double, double then add, or overwrite each other
    ((INC, [], 5), [6]),                                     # with only one worker, there is no race
    (([], [], 7), [7]),
    ((INC + INC, INC, 0), [1, 2, 3]),
])
check(all_outcomes, random_cases(random_programs, brute_outcomes))

# %% [markdown]
# Two workers each do `x = x + 1` once, and yet the result can be 11. Whenever two parallel pieces of work write to the same location, this can happen.
# Let's count: out of the 20 interleavings, how many are correct?

# %%
ok = 0
for spots in itertools.combinations(range(6), 3):
    order = "".join("A" if k in spots else "B" for k in range(6))
    x, regs, pos = 10, [0, 0], [0, 0]
    for ch in order:
        w = 0 if ch == "A" else 1
        x, regs[w] = apply(INC[pos[w]], x, regs[w])
        pos[w] += 1
    ok += x == 12
    print(order, "→", x, "correct" if x == 12 else "one increment lost")
print(f"Out of 20 interleavings, only {ok} are correct.")

# %% [markdown]
# ## 4. Parallel merge sort
#
# The two recursive calls of merge sort can run at the same time, but if the merge still compares one element at a time, the span is at least Θ(n)
# and the parallelism is only Θ(log n). The idea of a parallel merge is:
#
# 1. Let `a` be the longer list, and take the number `x` right in its middle.
# 2. Use binary search to find how many numbers in `b` are smaller than `x`, and cut `b` into two parts.
# 3. Merge "the two parts below x" and "the two parts at or above x" separately; these two jobs **can run at the same time**, and `x` goes in between.
#
# Each recursive call gets at most 3/4 of the data, so the span of the merge is Θ(log² n), and the span of parallel merge sort is Θ(log³ n).
# Below we simulate this in plain Python: besides its result, each function also returns its "work" and "span" (measured in comparisons).
# For two calls that can run at the same time, the works add up and the span is the larger of the two.

# %%
import bisect


def p_merge(a, b):
    """Merge a and b (both already sorted) in parallel; return (result, work, span)."""
    if len(a) < len(b):
        a, b = b, a                              # make a the longer one
    if not a:
        return [], 0, 0
    mid = len(a) // 2
    x = a[mid]
    k = bisect.bisect_left(b, x)                 # everything in b[:k] is smaller than x
    cost = 1 + math.ceil(math.log2(len(b) + 1))  # comparisons made by the binary search
    left, w1, s1 = p_merge(a[:mid], b[:k])       # spawn
    right, w2, s2 = p_merge(a[mid + 1:], b[k:])  # runs at the same time as the line above
    # sync
    return left + [x] + right, w1 + w2 + cost, max(s1, s2) + cost


def p_merge_sort(a, parallel_merge=True):
    """Parallel merge sort; returns (result, work, span). With parallel_merge=False it uses the one-at-a-time merge instead."""
    if len(a) <= 1:
        return a[:], 1, 1
    half = len(a) // 2
    left, w1, s1 = p_merge_sort(a[:half], parallel_merge)   # spawn
    right, w2, s2 = p_merge_sort(a[half:], parallel_merge)  # runs at the same time as the line above
    # sync
    if parallel_merge:
        merged, w3, s3 = p_merge(left, right)
    else:
        merged, w3, s3 = sorted(left + right), len(a), len(a)  # ordinary merge: one comparison per step
    return merged, w1 + w2 + w3, max(s1, s2) + s3


rng = random.Random(2026)
print("     n | work (parallel merge) | span (ordinary merge) | span (parallel merge) | parallelism (parallel merge)")
for e in range(4, 15, 2):
    n = 2 ** e
    data = [rng.randint(0, 10 ** 6) for _ in range(n)]
    result, work, span = p_merge_sort(data)
    assert result == sorted(data)
    _, _, span_serial = p_merge_sort(data, parallel_merge=False)
    print(f"{n:>6} | {work:>21} | {span_serial:>21} | {span:>21} | {work / span:>28.1f}")

# %% [markdown]
# The span of the ordinary merge is about 2n: every time n grows 4 times, so does the span. The span of the parallel merge grows much more slowly,
# so the parallelism keeps climbing as n grows. When n is tiny, the extra cost of the binary searches actually makes the parallel merge's span a little bigger,
# but as soon as n gets a bit larger, it pulls far ahead. (To keep things readable, this code uses slices like `a[:mid]`; a real implementation would pass indices and never copy the lists.)
#
# ## 5. Challenge: LeetCode 1114 Print in Order
#
# The problem in our own words: a class has three methods, `first`, `second`, and `third`, which are called from three different threads,
# and **any of the threads might start first**. Make sure the output always comes out in the order first, second, third.
#
# This is exactly two edges of a computation DAG: first → second → third.
# You can build an edge with `threading.Event`: call `set()` when the earlier piece is done, and `wait()` before the later piece starts.
# Please finish `Foo` below. Each method receives a function that "prints something"; calling it counts as printing.

# %%
import threading


class Foo:
    def __init__(self):
        ### BEGIN SOLUTION
        self.first_done = threading.Event()
        self.second_done = threading.Event()
        ### END SOLUTION

    def first(self, print_first):
        ### BEGIN SOLUTION
        print_first()
        self.first_done.set()        # the edge first → second
        ### END SOLUTION

    def second(self, print_second):
        ### BEGIN SOLUTION
        self.first_done.wait()       # wait for first to finish
        print_second()
        self.second_done.set()       # the edge second → third
        ### END SOLUTION

    def third(self, print_third):
        ### BEGIN SOLUTION
        self.second_done.wait()      # wait for second to finish
        print_third()
        ### END SOLUTION

# %%
import time


def test_foo(rounds=20):
    """Start the three threads in all 6 possible orders, several times each, and check the printed order."""
    rng = random.Random(1114)
    for start_order in itertools.permutations(["first", "second", "third"]):
        for _ in range(rounds):
            out, errors = [], []
            try:
                foo = Foo()
            except NotImplementedError:
                print("✏️ Foo is still waiting for your code. Once you've written it, just run this cell again.")
                return False

            def worker(name, delay):
                time.sleep(delay)
                try:
                    getattr(foo, name)(lambda: out.append(name))
                except NotImplementedError:
                    errors.append(name)

            threads = [threading.Thread(target=worker, args=(name, rng.random() / 500), daemon=True)
                       for name in start_order]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=2)
            if errors:
                print("✏️ Foo is still waiting for your code. Once you've written it, just run this cell again.")
                return False
            if any(t.is_alive() for t in threads):
                print(f"✗ With start order {start_order}, a thread kept waiting and may be stuck. Check that set() actually gets called.")
                return False
            if out != ["first", "second", "third"]:
                print(f"✗ With start order {start_order}, the printed order was {out}.")
                return False
    print(f"✓ All 6 start orders, {rounds} times each, printed in the right order. Well done!")
    return True


test_foo()

# %% [markdown]
# ## 6. A small experiment: really starting several threads
#
# Here 4 threads each add 1 to a shared counter 2000 times. To make it easier for something to sneak in between the "read" and the "write,"
# we put `time.sleep(0)` in the middle, which means "I'm happy to let someone else run for a moment."
# The unprotected version will very likely lose some counts; once a `Lock` wraps "read, add, write" into one piece that can't be interrupted, it is always right.
# The result may be different every time you run it, and that is exactly what makes race conditions so troublesome.

# %%
def count_with_threads(use_lock, workers=4, times=2000):
    counter = {"x": 0}
    lock = threading.Lock()

    def unsafe():
        for _ in range(times):
            r = counter["x"]          # read
            time.sleep(0)             # give other threads a chance to sneak in
            counter["x"] = r + 1      # add 1 and write it back

    def safe():
        for _ in range(times):
            with lock:                # only one thread can be in here at a time
                r = counter["x"]
                time.sleep(0)
                counter["x"] = r + 1

    threads = [threading.Thread(target=safe if use_lock else unsafe) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter["x"]


expected = 4 * 2000
got = count_with_threads(use_lock=False)
if got == expected:
    print(f"Without a Lock: this time it happened to come out as {got}. Lucky! Run it a few more times and you'll usually see some counts go missing.")
else:
    print(f"Without a Lock: it should be {expected}, but it's only {got}, so {expected - got} counts went missing.")
print(f"With a Lock: got {count_with_threads(use_lock=True)} (it should be {expected}).")

# %% [markdown]
# The Lock fixes the answer, but it also makes the threads wait in line at the counter, so much of the benefit of parallelism is lost.
# A better approach is usually to rewrite the algorithm: let each thread add up its own subtotal in its own variable, and add the subtotals together at the end,
# so nobody ever fights over the same location.
#
# ## What's next
#
# - LeetCode problem: [a solution to 1114. Print in Order](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1114_print_in_order.py)
# - The next notebook is `ch27-online-algorithms.ipynb`: when data arrives one piece at a time and you must decide on each piece right away, how can an algorithm avoid losing too badly?
