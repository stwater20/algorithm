# %% [markdown]
# # van Emde Boas Trees
#
# Companion article on the website: [van Emde Boas Trees](https://algorithm.sectools.tw/en/advanced-ds/van-emde-boas/)
#
# 1. Getting ready: `high`, `low`, `index`, and the plainest possible bit vector
# 2. Write `TwoLevel.successor` yourself: √u clusters plus one summary
# 3. Write `veb_insert` yourself: keep the minimum outside, and recurse only once per level
# 4. Write `veb_successor` yourself
# 5. Challenge: a seat reservation system built on a vEB tree (the LeetCode 1845 problem type)
# 6. A small experiment: is the recursion depth really log log u?

# %% [include] _check.py

# %% [markdown]
# ## 1. Getting ready: splitting a number in two
#
# Every key is an integer from 0 to u − 1, and u is a power of 2. Think of u as √u "clusters," each in charge of √u consecutive numbers:
#
# - `high(x)`: which cluster x is in, the quotient of x divided by the cluster size;
# - `low(x)`: x's position within its cluster, the remainder;
# - `index(h, l)`: going the other way, combine a cluster number and a position within the cluster back into the original number.
#
# If u isn't a perfect square (for example, 2⁵ = 32), make the cluster size 2^⌊k/2⌋ and the number of clusters 2^⌈k/2⌉.

# %%
def split_sizes(u):
    """Return (number of clusters, size of each cluster). u must be a power of 2 and at least 4."""
    k = u.bit_length() - 1
    return 1 << ((k + 1) // 2), 1 << (k // 2)


def bitvector_successor(bits, x):
    """The plainest approach: scan slot by slot starting at x + 1, looking at up to u slots in the worst case."""
    for y in range(x + 1, len(bits)):
        if bits[y]:
            return y
    return None


upper, lower = split_sizes(16)
x = 13
print(f"u = 16: {upper} clusters, {lower} numbers per cluster")
print(f"high({x}) = {x // lower}, low({x}) = {x % lower}, combined back: {x // lower} × {lower} + {x % lower} = {x}")
bits = [False] * 16
for v in (1, 4, 6, 9, 11, 14):
    bits[v] = True
print("Bit vector:", "".join("1" if b else "0" for b in bits), "  successor(6) =", bitvector_successor(bits, 6))

# %% [markdown]
# ## 2. Write `TwoLevel.successor` yourself
#
# "Stack a layer" on top of the bit vector: `summary[h]` records whether cluster h contains at least one 1. To find the successor of x:
#
# 1. First search x's own cluster, starting from `low(x) + 1`; if you find one, that's the answer.
# 2. If not, search `summary` for the first non-empty cluster h' after `high(x)`.
# 3. The answer is the first 1 in cluster h'.
#
# Each step looks at no more than √u slots, so this is O(√u). Much better than O(u), but not good enough yet; the vEB tree in the next section turns it into O(log log u).

# %% site
class TwoLevel:
    def __init__(self, u):
        self.u = u
        self.upper, self.lower = split_sizes(u)
        self.bits = [False] * u
        self.summary = [False] * self.upper

    def insert(self, x):
        self.bits[x] = True
        self.summary[x // self.lower] = True

    def delete(self, x):
        self.bits[x] = False
        h = x // self.lower
        start = h * self.lower
        self.summary[h] = any(self.bits[start:start + self.lower])

    def successor(self, x):
        """Return the smallest element larger than x, or None if there isn't one."""
        ### BEGIN SOLUTION
        h, l = divmod(x, self.lower)
        for j in range(l + 1, self.lower):              # 1. search onward in x's own cluster
            if self.bits[h * self.lower + j]:
                return h * self.lower + j
        for g in range(h + 1, self.upper):              # 2. the next non-empty cluster
            if self.summary[g]:
                for j in range(self.lower):             # 3. the first 1 in that cluster
                    if self.bits[g * self.lower + j]:
                        return g * self.lower + j
        return None
        ### END SOLUTION

# %%
def two_level_answers(u, members):
    s = TwoLevel(u)
    for v in members:
        s.insert(v)
    return [s.successor(x) for x in range(u)]


def brute_answers(u, members):
    return [min((v for v in members if v > x), default=None) for x in range(u)]


def make_set(rng):
    u = 1 << rng.randint(2, 7)
    return (u, rng.sample(range(u), rng.randint(0, u)))


check(two_level_answers, [
    ((16, [1, 4, 6, 9, 11, 14]), [1, 4, 4, 4, 6, 6, 9, 9, 9, 11, 11, 14, 14, 14, None, None]),
    ((4, []), [None, None, None, None]),
    ((32, [31]), [31] * 31 + [None]),
], name="TwoLevel.successor")
check(two_level_answers, random_cases(make_set, brute_answers), name="TwoLevel.successor")

# %% [markdown]
# ## 3. The structure of a van Emde Boas tree
#
# Take the idea from the previous section and make it "recursive": every cluster and the summary are themselves (smaller) vEB trees.
# Then add one crucial small change: **every tree remembers its own `min` and `max` directly, and `min` is not stored in any cluster.**
#
# This cell holds the structure itself, `member`, and deletion with `veb_delete` (the article explains the idea behind it). Just run it.

# %%
class VEB:
    def __init__(self, u):
        self.u = u
        self.min = None
        self.max = None
        if u > 2:
            self.upper, self.lower = split_sizes(u)
            self.summary = VEB(self.upper)
            self.cluster = [VEB(self.lower) for _ in range(self.upper)]

    def high(self, x):
        return x // self.lower

    def low(self, x):
        return x % self.lower

    def index(self, h, l):
        return h * self.lower + l


def veb_member(V, x):
    if x == V.min or x == V.max:
        return True
    if V.u == 2:
        return False
    return veb_member(V.cluster[V.high(x)], V.low(x))


def veb_delete(V, x):
    """Delete x (x is guaranteed to be in the set before the call)."""
    if V.min == V.max:                      # only one element left
        V.min = V.max = None
        return
    if V.u == 2:                            # size 2, holding exactly the two elements 0 and 1
        V.min = V.max = 1 - x
        return
    if x == V.min:                          # deleting the minimum: borrow one from the first non-empty cluster
        first = V.summary.min
        x = V.index(first, V.cluster[first].min)
        V.min = x
    h = V.high(x)
    veb_delete(V.cluster[h], V.low(x))
    if V.cluster[h].min is None:            # the cluster is now empty, so delete it from the summary too
        veb_delete(V.summary, h)
        if x == V.max:
            last = V.summary.max
            V.max = V.min if last is None else V.index(last, V.cluster[last].max)
    elif x == V.max:
        V.max = V.index(h, V.cluster[h].max)


def contents(V):
    return [x for x in range(V.u) if veb_member(V, x)]

# %% [markdown]
# ### Write `veb_insert` yourself
#
# 1. If the tree is empty, set both `min` and `max` to x, and you're done. (You don't touch a single cluster!)
# 2. If x is smaller than `min`, swap them: x becomes the new `min`, and the old `min` is what goes down instead.
# 3. If u > 2: let h = `high(x)` and l = `low(x)`.
#    - If cluster h is empty: first call `veb_insert(summary, h)`, then set cluster h's `min` and `max` directly to l (one step, no recursion).
#    - If cluster h isn't empty: call `veb_insert(cluster[h], l)`.
# 4. If x is larger than `max`, update `max`.
#
# Whichever case happens, each level makes only one real recursive call, so this is O(log log u). The test data guarantees that x isn't already in the tree.

# %% site
def veb_insert(V, x):
    """Insert x into the vEB tree V (x isn't in V yet)."""
    ### BEGIN SOLUTION
    if V.min is None:                       # empty: done in one step
        V.min = V.max = x
        return
    if x < V.min:                           # the new minimum stays outside; the old one goes down
        V.min, x = x, V.min
    if V.u > 2:
        h, l = V.high(x), V.low(x)
        if V.cluster[h].min is None:
            veb_insert(V.summary, h)        # the only recursion: record that cluster h has something
            V.cluster[h].min = V.cluster[h].max = l
        else:
            veb_insert(V.cluster[h], l)     # the only recursion: put it in cluster h
    if x > V.max:
        V.max = x
    ### END SOLUTION

# %%
def build_veb(u, members):
    V = VEB(u)
    for v in members:
        veb_insert(V, v)
    return V


def insert_result(u, members):
    V = build_veb(u, members)
    return contents(V), V.min, V.max


check(insert_result, [
    ((16, [9, 3, 10]), ([3, 9, 10], 3, 10)),
    ((16, [7]), ([7], 7, 7)),
    ((2, [1, 0]), ([0, 1], 0, 1)),
    ((16, []), ([], None, None)),
], name="veb_insert")
check(insert_result, random_cases(
    lambda rng: (lambda u: (u, rng.sample(range(u), rng.randint(0, u))))(1 << rng.randint(1, 8)),
    lambda u, members: (sorted(members), min(members, default=None), max(members, default=None)),
), name="veb_insert")

# %% [markdown]
# ## 4. Write `veb_successor` yourself
#
# 1. A tree of size 2: the answer is 1 only when "x is 0 and max is 1"; otherwise there's no successor.
# 2. If x is smaller than `min`, the answer is `min`.
# 3. Let h = `high(x)` and l = `low(x)`. If cluster h's `max` exists and is larger than l, the answer is in cluster h:
#    `index(h, veb_successor(cluster[h], l))`.
# 4. Otherwise, find the successor h' of h in the summary; if there isn't one, there's no answer, and if there is, the answer is `index(h', cluster[h'].min)`.
#
# Only one of steps 3 and 4 ever happens, so each level makes just one recursive call here too.

# %% site
def veb_successor(V, x):
    """Return the smallest element of V larger than x, or None if there isn't one."""
    ### BEGIN SOLUTION
    if V.u == 2:
        return 1 if x == 0 and V.max == 1 else None
    if V.min is not None and x < V.min:
        return V.min
    h, l = V.high(x), V.low(x)
    max_low = V.cluster[h].max
    if max_low is not None and l < max_low:         # the answer is in x's own cluster
        return V.index(h, veb_successor(V.cluster[h], l))
    nxt = veb_successor(V.summary, h)               # the next non-empty cluster
    if nxt is None:
        return None
    return V.index(nxt, V.cluster[nxt].min)
    ### END SOLUTION

# %%
def veb_answers(u, members):
    V = build_veb(u, members)
    return [veb_successor(V, x) for x in range(u)]


def mixed_ops(u, ops):
    """Inserts, deletes and queries mixed together: return the answer to every query."""
    V, out = VEB(u), []
    for op, x in ops:
        if op == "add" and not veb_member(V, x):
            veb_insert(V, x)
        elif op == "remove" and veb_member(V, x):
            veb_delete(V, x)
        elif op == "next":
            out.append(veb_successor(V, x))
    return out


def brute_mixed(u, ops):
    have, out = set(), []
    for op, x in ops:
        if op == "add":
            have.add(x)
        elif op == "remove":
            have.discard(x)
        elif op == "next":
            out.append(min((v for v in have if v > x), default=None))
    return out


check(veb_answers, [
    ((16, [1, 4, 6, 9, 11, 14]), [1, 4, 4, 4, 6, 6, 9, 9, 9, 11, 11, 14, 14, 14, None, None]),
    ((16, []), [None] * 16),
    ((2, [1]), [1, None]),
], name="veb_successor")
check(veb_answers, random_cases(make_set, brute_answers), name="veb_successor")
check(mixed_ops, random_cases(
    lambda rng: (lambda u: (u, [(rng.choice(["add", "add", "remove", "next"]), rng.randrange(u)) for _ in range(rng.randint(0, 80))]))(1 << rng.randint(1, 8)),
    brute_mixed,
), name="veb_successor")

# %% [markdown]
# ## 5. Challenge: a seat reservation system
#
# A classroom has n seats (numbered 1 to n), all empty at the start. Write a class with these methods:
#
# - `reserve()`: reserve "the empty seat with the smallest number" and return its number.
# - `unreserve(seat)`: cancel the reservation for a seat, making it empty again.
# - `reserve_from(k)`: reserve "the smallest-numbered empty seat whose number is at least k" and return its number; if there's no such seat, return -1.
#
# The first two operations are the LeetCode [1845. Seat Reservation Manager](https://leetcode.com/problems/seat-reservation-manager/) problem;
# the third needs a "successor" query, which a binary heap can't help with, so it's the perfect job for a vEB tree.
# The tests guarantee that whenever `reserve()` is called there's still an empty seat, and that any seat passed to `unreserve` is currently reserved.
#
# Hint: store the "empty seats" in a vEB tree. For the universe size, use "the smallest power of 2 larger than n." "At least k" is the same as "larger than k − 1."

# %%
class SeatManager:
    def __init__(self, n):
        ### BEGIN SOLUTION
        u = 2
        while u <= n:
            u *= 2
        self.n = n
        self.free = VEB(u)
        for seat in range(1, n + 1):        # every seat starts out empty
            veb_insert(self.free, seat)
        ### END SOLUTION

    def reserve(self):
        ### BEGIN SOLUTION
        seat = self.free.min
        veb_delete(self.free, seat)
        return seat
        ### END SOLUTION

    def unreserve(self, seat):
        ### BEGIN SOLUTION
        veb_insert(self.free, seat)
        ### END SOLUTION

    def reserve_from(self, k):
        ### BEGIN SOLUTION
        if k > self.n:                      # seat numbers only go up to n
            return -1
        seat = veb_successor(self.free, k - 1)
        if seat is None:
            return -1
        veb_delete(self.free, seat)
        return seat
        ### END SOLUTION

# %%
def run_seats(n, ops):
    m, out = SeatManager(n), []
    for op in ops:
        if op[0] == "reserve":
            out.append(m.reserve())
        elif op[0] == "from":
            out.append(m.reserve_from(op[1]))
        else:
            m.unreserve(op[1])
            out.append(None)
    return out


def brute_seats(n, ops):
    free, out = set(range(1, n + 1)), []
    for op in ops:
        if op[0] == "reserve":
            seat = min(free)
            free.remove(seat)
            out.append(seat)
        elif op[0] == "from":
            seat = min((s for s in free if s >= op[1]), default=-1)
            free.discard(seat)
            out.append(seat)
        else:
            free.add(op[1])
            out.append(None)
    return out


def make_seat_ops(rng):
    n = rng.randint(1, 40)
    free, taken, ops = set(range(1, n + 1)), set(), []
    for _ in range(rng.randint(0, 60)):
        r = rng.random()
        if r < 0.4 and free:
            seat = min(free)
            ops.append(("reserve",))
        elif r < 0.7:
            k = rng.randint(1, n + 2)
            seat = min((s for s in free if s >= k), default=None)
            ops.append(("from", k))
        elif taken:
            seat = rng.choice(sorted(taken))
            ops.append(("unreserve", seat))
            taken.remove(seat)
            free.add(seat)
            continue
        else:
            continue
        if seat is not None:
            free.remove(seat)
            taken.add(seat)
    return (n, ops)


check(run_seats, [
    ((5, [("reserve",), ("reserve",), ("unreserve", 1), ("reserve",), ("from", 4), ("from", 4), ("from", 5)]), [1, 2, None, 1, 4, 5, -1]),
    ((1, [("from", 2), ("reserve",)]), [-1, 1]),
], name="SeatManager")
check(run_seats, random_cases(make_seat_ops, brute_seats), name="SeatManager")

# %% [markdown]
# ## 6. A small experiment: recursion depth
#
# We quietly swap `veb_successor` for a version that counts levels (it calls the original function inside), and see how deep it goes as the universe grows.
# As u goes from 2⁴ to 2¹⁶, four thousand times bigger, the depth only goes from 3 to 5: each extra level doubles the number of "digits" in the universe.

# %%
def deepest_call(u, count=300, seed=20):
    rng = random.Random(seed)
    V = VEB(u)
    for v in rng.sample(range(u), min(count, u // 2)):
        veb_insert(V, v)
    original = globals()["veb_successor"]
    depth = best = 0

    def counting(T, x):
        nonlocal depth, best
        depth += 1
        best = max(best, depth)
        try:
            return original(T, x)
        finally:
            depth -= 1

    globals()["veb_successor"] = counting
    try:
        for x in rng.sample(range(u), min(u, 2000)):
            counting(V, x)
    finally:
        globals()["veb_successor"] = original
    return best


try:
    for k in (4, 8, 16):
        print(f"u = 2^{k:<2} ({1 << k:>6,}): deepest {deepest_call(1 << k)} levels, log₂ log₂ u = {k.bit_length() - 1}")
except NotImplementedError:
    print("✏️ Finish veb_insert and veb_successor above first, then come back and run this cell.")

# %% [markdown]
# The depth is about log₂ log₂ u (plus one more level, because the recursion finally reaches a tiny tree of size 2). Even with a universe as big as 2³², it takes only five or six levels.
# The price is space: just creating the u = 2¹⁶ tree above means preparing tens of thousands of small objects, no matter how many numbers it holds.
# The hash table version and the y-fast trie mentioned at the end of the article exist to solve exactly that problem.
#
# ## What's next
#
# - The ideas in this chapter pair well with problems like LeetCode 1845 (seat reservations), where "the integer range isn't large and you need to find the next free slot."
# - The next notebook is `ch20-elementary-graph-algorithms.ipynb`: on to Part VI, where we start finding answers on graphs.
