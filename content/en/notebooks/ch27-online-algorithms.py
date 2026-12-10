# %% [markdown]
# # Online Algorithms
#
# Companion article on the website: [Online Algorithms](https://algorithm.sectools.tw/en/topics/online-algorithms/)
#
# An online algorithm only ever sees "now": data arrives one piece at a time, and each piece needs a decision right away, without waiting to see everything first.
# We use "the best plan, known only in hindsight" (the offline optimum, OPT) as a yardstick and measure how much an online strategy can lose at most.
#
# 1. Rent a shared bike or buy one: write `rent_or_buy_cost` yourself, then find the worst ratio
# 2. Search lists: write `mtf_cost` (the cost of Move-to-Front)
# 3. Caching: write `lru_misses` and `opt_misses`, and compare OPT with a brute-force search
# 4. Challenge: an O(1) LRU cache (the LeetCode 146 problem type)
# 5. A small experiment: how badly can an adversary hurt LRU?

# %% [include] _check.py

# %% [markdown]
# ## 1. Rent a shared bike or buy one
#
# Renting a shared bike costs `rent` dollars a day, and buying a bike costs `buy` dollars. You don't know how many days you'll ride in total: only each morning do you find out whether you're riding today.
#
# A strategy can be described by "the day you plan to buy": `buy_day = x` means you rent for the first x − 1 days, then on day x (if you're still riding that day) you buy the bike, and riding is free after that.
# `buy_day = None` means you only ever rent and never buy.
#
# Write `rent_or_buy_cost(days, buy_day, rent, buy)`: if you actually ride for `days` days, how much does this strategy cost in total?
#
# Hint: split it into two cases, "you stopped riding before the buy day" and "you rode on the buy day."

# %% site
def rent_or_buy_cost(days, buy_day, rent, buy):
    """Total cost when you ride for days days and plan to buy on day buy_day (None means always rent)."""
    ### BEGIN SOLUTION
    if buy_day is None or days < buy_day:
        return rent * days                  # stopped riding before the buy day: it's all rent
    return rent * (buy_day - 1) + buy       # rent for buy_day − 1 days, buy on day buy_day
    ### END SOLUTION


def offline_best(days, rent, buy):
    """Wisdom in hindsight: the cheapest cost once you know you'll ride days days."""
    return min(rent * days, buy)

# %%
def _simulate(days, buy_day, rent, buy):
    """The most direct reference: simulate one day at a time."""
    spent, owned = 0, False
    for t in range(1, days + 1):
        if owned:
            continue
        if buy_day is not None and t == buy_day:
            spent += buy
            owned = True
        else:
            spent += rent
    return spent


check(rent_or_buy_cost, [
    ((3, 10, 50, 500), 150),        # ride only 3 days, before the buy day
    ((10, 10, 50, 500), 950),       # stop riding right after the buy day
    ((30, 10, 50, 500), 950),       # once you own it, riding costs nothing however long you go
    ((5, 1, 50, 500), 500),         # buy on day one
    ((7, None, 50, 500), 350),      # always rent
    ((1, 2, 40, 120), 40),
])
check(rent_or_buy_cost, random_cases(
    lambda rng: (rng.randint(1, 40), rng.choice([None] + list(range(1, 41))), rng.randint(1, 60), rng.randint(1, 900)),
    _simulate,
))

# %% [markdown]
# ### Which day is best to buy?
#
# A strategy's **competitive ratio** is the largest value of "online cost ÷ offline optimal cost" over all possible futures.
# The cell below tries every buy day (looking at futures of up to 60 days) and uses fractions to compute the exact worst ratio.
# You'll see that buying on day `buy / rent` (the break-even strategy) has the smallest worst ratio, and it's below 2.

# %%
from fractions import Fraction


def worst_ratio(buy_day, rent, buy, max_days=60):
    """Over every future from 1 to max_days days, find the worst ratio and which future causes it."""
    worst, when = Fraction(0), 0
    for days in range(1, max_days + 1):
        r = Fraction(rent_or_buy_cost(days, buy_day, rent, buy), offline_best(days, rent, buy))
        if r > worst:
            worst, when = r, days
    return worst, when


try:
    rent, buy = 50, 500
    for x in [1, 3, 5, 8, 9, 10, 11, 12, 15, 20, None]:
        r, when = worst_ratio(x, rent, buy)
        name = "always rent  " if x is None else f"buy on day {x:>2}"
        print(f"{name}: worst ratio {float(r):.3f} (when you ride {when} day{'' if when == 1 else 's'})")
except NotImplementedError:
    print("✏️ Finish rent_or_buy_cost above first, then come back and run this cell.")

# %% [markdown]
# The worst ratio of "always rent" grows along with `max_days` (try changing 60 to 600), so it has no fixed competitive ratio at all.
# Buying on day 10 has a worst ratio of (450 + 500) / 500 = 1.9 = 2 − 1/10: this is what the website means by "the break-even strategy is 2-competitive."
#
# ## 2. Search lists: Move-to-Front
#
# A list holds a few items. Each time someone asks for an item `x`, you start at the front and check one position at a time:
# finding it in position i (counting from 1) costs i units of effort.
#
# The rule of **Move-to-Front (MTF)** is: once you find `x`, move it to the front of the list (here we assume moving is free).
# Write `mtf_cost(items, requests)`: starting from the list `items`, handle `requests` in order and return the total search cost. Don't modify the `items` you were given.

# %% site
def mtf_cost(items, requests):
    """Handle requests in order: finding position i costs i, then move the item to the front. Return the total cost."""
    ### BEGIN SOLUTION
    lst = list(items)                    # make a copy so the list passed in stays untouched
    total = 0
    for x in requests:
        i = lst.index(x)                 # search from the front; position i (from 0) costs i + 1
        total += i + 1
        lst.insert(0, lst.pop(i))        # move it to the front
    return total
    ### END SOLUTION

# %%
def _mtf_by_recency(items, requests):
    """Another way to compute it: the MTF list is really just the items ordered by when each was last requested.
    Position of x = 1 + the number of items requested more recently than x (if x has never been requested, also add the never-requested items originally in front of it)."""
    last = {}
    total = 0
    for t, x in enumerate(requests):
        if x in last:
            pos = 1 + sum(1 for y, s in last.items() if s > last[x])
        else:
            pos = 1 + len(last) + sum(1 for y in items[:items.index(x)] if y not in last)
        total += pos
        last[x] = t
    return total


check(mtf_cost, [
    ((["A", "B", "C"], []), 0),
    ((["A", "B", "C"], ["A"]), 1),
    ((["A", "B", "C"], ["C", "C", "C"]), 3 + 1 + 1),
    ((["A", "B", "C", "D"], ["D", "C", "D", "C"]), 4 + 4 + 2 + 2),
    ((["A", "B", "C", "D", "E", "F"], ["C", "E", "C", "F", "C", "E"]), 3 + 5 + 2 + 6 + 2 + 3),
])
check(mtf_cost, random_cases(
    lambda rng: (lambda items: (items, [rng.choice(items) for _ in range(rng.randint(0, 25))]))(
        [chr(65 + i) for i in range(rng.randint(1, 8))]),
    _mtf_by_recency,
))

# %% [markdown]
# ### How it compares with other methods
#
# - **Static**: never rearrange the list.
# - **Transpose**: once you find the item, swap it with the one just before it.
#
# The worst requests for Transpose alternate between the last two items: they keep swapping with each other and stay stuck at the back forever.
# MTF, on the other hand, pays more only the first time, and after that each request costs just 2.

# %%
def access(lst, x, rule):
    """Access x once (modifying lst in place) and return the cost. Same as the code next to the website's visualization."""
    i = 0
    while lst[i] != x:  # scan from the front; finding it costs i + 1
        i += 1
    if i == 0:
        return 1  # already at the front, nothing to move
    if rule == "mtf":
        lst.insert(0, lst.pop(i))  # MTF: move it to the front
    else:  # Transpose: swap with the one before it
        lst[i - 1], lst[i] = lst[i], lst[i - 1]
    return i + 1


def transpose_cost(items, requests):
    lst = list(items)
    return sum(access(lst, x, "transpose") for x in requests)


def static_cost(items, requests):
    return sum(items.index(x) + 1 for x in requests)


items = [chr(65 + i) for i in range(10)]          # A to J
tests = {
    "last two in turn": ["J", "I"] * 50,
    "random": [random.Random(27).choice(items) for _ in range(100)],
    "same one often": (["G"] * 4 + ["B"]) * 20,
}
try:
    for label, reqs in tests.items():
        print(f"{label:<16} MTF {mtf_cost(items, reqs):>4}   Transpose {transpose_cost(items, reqs):>4}   static {static_cost(items, reqs):>4}")
except NotImplementedError:
    print("✏️ Finish mtf_cost above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Caching: LRU and OPT
#
# The cache holds at most `k` pages. Each request needs one page: if it's already in the cache, that's a **hit**; if not, it's a **miss**,
# and the page has to be brought in, which means evicting a page first if the cache is full. We only count misses.
#
# - **LRU** (Least Recently Used): evict the page that has gone unused the longest.
# - **OPT** (furthest in future): peek at the future and evict the page whose next use is the latest; a page that will never be used again is the best one to evict.
#
# Here's FIFO for free, as a reference. Write `lru_misses(requests, k)` and `opt_misses(requests, k)`.

# %%
def fifo_misses(requests, k):
    """FIFO: evict the page that was brought in earliest."""
    cache, order, misses = set(), [], 0
    for p in requests:
        if p in cache:
            continue
        misses += 1
        if len(cache) == k:
            cache.remove(order.pop(0))
        cache.add(p)
        order.append(p)
    return misses

# %% [markdown]
# The code next to the website's visualization writes all three strategies with the same skeleton, `count_misses`: the only difference is how `pick_victim` chooses the page to evict.
# Here `cache` is kept in the order pages were brought in, so FIFO just picks the page at the front; OPT's `opt_victim` peeks at the future requests.

# %%
def count_misses(requests, k, pick_victim):
    cache, misses = [], 0
    for t, p in enumerate(requests):
        if p in cache:
            continue  # hit: nothing to do
        misses += 1  # miss: p has to be brought in
        if len(cache) == k:  # the cache is full, so evict a page first
            cache.remove(pick_victim(cache, requests, t))
        cache.append(p)  # put it in the cache
    return misses


def lru_victim(cache, requests, t):
    last = {q: max(s for s in range(t) if requests[s] == q) for q in cache}
    return min(cache, key=last.get)


def fifo_victim(cache, requests, t):
    return cache[0]


def opt_victim(cache, requests, t):
    def next_use(q):
        for s in range(t + 1, len(requests)):
            if requests[s] == q:
                return s
        return len(requests)  # never used again: treat it as the latest of all
    return max(cache, key=next_use)


reqs = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
for pick in (lru_victim, fifo_victim, opt_victim):
    print(f"{pick.__name__:<12} {count_misses(reqs, 3, pick)} misses")
print("The other way of writing FIFO also gets", fifo_misses(reqs, 3), "misses")

# %% [markdown]
# Now it's your turn: without the skeleton, write the miss counts for LRU and OPT directly.

# %% site
def lru_misses(requests, k):
    """LRU: on a miss with a full cache, evict the page that has gone unused the longest. Return the number of misses."""
    ### BEGIN SOLUTION
    last_used = {}                       # each page in the cache → when it was last used
    misses = 0
    for t, p in enumerate(requests):
        if p not in last_used:
            misses += 1
            if len(last_used) == k:
                victim = min(last_used, key=last_used.get)
                del last_used[victim]
        last_used[p] = t                 # a hit or a fresh arrival: either way, mark it "just used"
    return misses
    ### END SOLUTION


def opt_misses(requests, k):
    """OPT: on a miss with a full cache, evict the page whose next use is the latest. Return the number of misses."""
    ### BEGIN SOLUTION
    cache, misses = set(), 0
    for t, p in enumerate(requests):
        if p in cache:
            continue
        misses += 1
        if len(cache) == k:
            def next_use(q):
                for s in range(t + 1, len(requests)):
                    if requests[s] == q:
                        return s
                return float("inf")      # never used again
            cache.remove(max(cache, key=next_use))
        cache.add(p)
    return misses
    ### END SOLUTION

# %%
def _lru_reference(requests, k):
    """For comparison: simulate LRU with a list kept in order from oldest to newest."""
    order, misses = [], 0
    for p in requests:
        if p in order:
            order.remove(p)
        else:
            misses += 1
            if len(order) == k:
                order.pop(0)
        order.append(p)
    return misses


def _opt_brute(requests, k):
    """For comparison: try every choice of "which page to evict on each miss" and take the fewest misses."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def best(i, cache):
        if i == len(requests):
            return 0
        p = requests[i]
        if p in cache:
            return best(i + 1, cache)
        if len(cache) < k:
            return 1 + best(i + 1, cache | {p})
        return 1 + min(best(i + 1, (cache - {q}) | {p}) for q in cache)

    return best(0, frozenset())


def _make_paging_case(rng):
    pages = rng.randint(2, 6)
    return ([rng.randint(1, pages) for _ in range(rng.randint(0, 12))], rng.randint(1, 4))


check(lru_misses, [
    (([], 3), 0),
    (([1, 1, 1], 1), 1),
    (([1, 2, 3, 1, 2, 3], 3), 3),
    (([1, 2, 3, 4, 1, 2, 3, 4], 3), 8),            # cycling through k + 1 pages: every request misses
    (([1, 2, 1, 3, 1, 4], 2), 4),
    (([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3), 10),
])
check(lru_misses, random_cases(_make_paging_case, _lru_reference))
check(opt_misses, [
    (([], 2), 0),
    (([1, 2, 3, 1, 2, 3], 3), 3),
    (([1, 2, 3, 4, 1, 2, 3, 4], 3), 5),
    (([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3), 7),
    (([1, 2, 1, 3, 1, 4], 2), 4),
])
check(opt_misses, random_cases(_make_paging_case, _opt_brute))
check(lru_misses, random_cases(_make_paging_case, lambda r, k: count_misses(r, k, lru_victim), seed=146), name="lru_misses (against the skeleton version)")
check(opt_misses, random_cases(_make_paging_case, lambda r, k: count_misses(r, k, opt_victim), seed=146), name="opt_misses (against the skeleton version)")

# %% [markdown]
# OPT agrees with the brute-force search every single time: "evict the page that will be needed again latest" really is the best choice.
# The website explains why with an "exchange argument."
#
# ## 4. Challenge: an O(1) LRU cache
#
# A real-world LRU cache has to do two things in O(1) time:
#
# - `get(key)`: if key is in the cache, return its value and mark it as "just used"; otherwise return −1.
# - `put(key, value)`: insert or update an entry and also mark it as "just used"; if that pushes the cache over capacity, evict the entry that has gone unused the longest.
#
# This is exactly the LeetCode [146. LRU Cache](https://leetcode.com/problems/lru-cache/) problem type.
# The approach is "a hash table plus a doubly linked list": the hash table takes you straight from a key to its node in the linked list;
# the linked list runs from oldest to newest, with the oldest at the front, and moving a node only means changing a few pointers.
#
# Hint: put a "sentinel" node that holds no data at each end of the list, so inserting and removing never need special cases at the edges.
# (Python's `collections.OrderedDict` can do this too, but try wiring up the pointers yourself first.)

# %%
class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        ### BEGIN SOLUTION
        self.capacity = capacity
        self.table = {}                              # key → node
        self.head, self.tail = _Node(), _Node()      # sentinels: right after head is the oldest, right before tail is the newest
        self.head.next, self.tail.prev = self.tail, self.head
        ### END SOLUTION

    def _unlink(self, node):
        ### BEGIN SOLUTION
        node.prev.next, node.next.prev = node.next, node.prev
        ### END SOLUTION

    def _append(self, node):
        """Attach the node in the newest position (just before tail)."""
        ### BEGIN SOLUTION
        last = self.tail.prev
        last.next, node.prev = node, last
        node.next, self.tail.prev = self.tail, node
        ### END SOLUTION

    def get(self, key):
        ### BEGIN SOLUTION
        node = self.table.get(key)
        if node is None:
            return -1
        self._unlink(node)                           # just used: move it to the newest position
        self._append(node)
        return node.value
        ### END SOLUTION

    def put(self, key, value):
        ### BEGIN SOLUTION
        node = self.table.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
        else:
            node = _Node(key, value)
            self.table[key] = node
        self._append(node)
        if len(self.table) > self.capacity:
            oldest = self.head.next                  # the entry unused for the longest time
            self._unlink(oldest)
            del self.table[oldest.key]
        ### END SOLUTION

# %%
def run_cache(capacity, ops):
    """Run ops in order (("put", key, value) or ("get", key)) and return the result of each get."""
    cache, out = LRUCache(capacity), []
    for op in ops:
        if op[0] == "put":
            cache.put(op[1], op[2])
        else:
            out.append(cache.get(op[1]))
    return out


def _cache_reference(capacity, ops):
    """For comparison: keep (key, value) pairs in a list from oldest to newest and search from the front every time. Slow but straightforward."""
    items, out = [], []
    for op in ops:
        found = [kv for kv in items if kv[0] == op[1]]
        if found:
            items.remove(found[0])
        if op[0] == "put":
            items.append((op[1], op[2]))
            if len(items) > capacity:
                items.pop(0)
        else:
            if found:
                items.append(found[0])
            out.append(found[0][1] if found else -1)
    return out


def _make_cache_case(rng):
    ops = []
    for _ in range(rng.randint(1, 30)):
        key = rng.randint(1, 6)
        ops.append(("put", key, rng.randint(0, 99)) if rng.random() < 0.5 else ("get", key))
    return (rng.randint(1, 4), ops)


check(run_cache, [
    ((1, [("get", 1)]), [-1]),
    ((1, [("put", 1, 10), ("get", 1), ("put", 2, 20), ("get", 1), ("get", 2)]), [10, -1, 20]),
    ((2, [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2), ("get", 1), ("get", 3)]), [1, -1, 1, 3]),
    ((2, [("put", 1, 1), ("put", 1, 5), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2)]), [5, -1]),
], name="LRUCache")
check(run_cache, random_cases(_make_cache_case, _cache_reference), name="LRUCache")

# %% [markdown]
# ## 5. A small experiment: how badly can an adversary hurt LRU?
#
# A deterministic online strategy has a weak spot: its next move is predictable. If the requests just cycle through k + 1 pages,
# always asking for "the page that was just evicted," LRU never gets a single hit, while OPT misses only about once every k requests.
# That is the intuition behind "no deterministic strategy can have a competitive ratio better than k."
#
# Also try requests "with locality" (a page used recently is likely to be needed again soon): there, LRU usually does very well, which is why it's so popular in practice.

# %%
def local_requests(n, pages, rng):
    reqs = []
    for _ in range(n):
        if reqs and rng.random() < 0.6:
            reqs.append(reqs[-rng.randint(1, min(3, len(reqs)))])     # repeat a recently used page
        else:
            reqs.append(rng.randint(1, pages))
    return reqs


rng = random.Random(2027)
try:
    for k in [2, 4, 8]:
        cyclic = [t % (k + 1) for t in range(240)]
        local = local_requests(240, 3 * k, rng)
        uniform = [rng.randint(1, 2 * k) for _ in range(240)]
        rows = []
        for label, reqs in [("cycle k+1 pages", cyclic), ("with locality", local), ("fully random", uniform)]:
            lru, fifo, opt = lru_misses(reqs, k), fifo_misses(reqs, k), opt_misses(reqs, k)
            rows.append(f"  {label:<16} LRU {lru:>3}   FIFO {fifo:>3}   OPT {opt:>3}   LRU / OPT ≈ {lru / max(opt, 1):.2f}")
        print(f"k = {k}")
        print("\n".join(rows))
except NotImplementedError:
    print("✏️ Finish lru_misses and opt_misses above first, then come back and run this cell.")

# %% [markdown]
# In the "cycle k + 1 pages" row, LRU misses every time, and the LRU / OPT ratio grows along with k; the longer the request sequence, the closer this ratio gets to k. An adversary really can push a deterministic strategy right up to its worst-case guarantee.
# But with requests that have locality, the gap between LRU and OPT is much smaller. The competitive ratio is a worst-case guarantee, and the real world is usually much kinder.
#
# ## What's next
#
# - LeetCode: [146. LRU Cache](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0146_lru_cache.py)
# - The next notebook is `ch28-matrix-operations.ipynb`: solving systems of linear equations, LU decomposition, and matrix inverses.
