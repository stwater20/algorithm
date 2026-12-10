# %% [markdown]
# # Hash Tables
#
# Companion article: [Hash Tables](https://algorithm.sectools.tw/en/data-structures/hash-tables/)
#
# 1. Direct-address tables: the simplest approach when the range of keys is small
# 2. Hash functions: division, multiplication, and why m needs to be chosen with care
# 3. Practice: a hash set with chaining, `ChainedHashSet` (which grows by itself)
# 4. Practice: a hash set with open addressing, `OpenAddressSet` (linear probing, double hashing, tombstones)
# 5. Small experiment: the higher the load factor, how many cells does a search probe?
# 6. Challenge: Two Sum (LeetCode 1 style)

# %% [include] _check.py

# %% [markdown]
# ## 1. Direct-address tables
#
# If every key is an integer from 0 to U − 1 and U isn't large, the most direct approach is to create an array of length U and put key k in cell k.
# Insert, search and delete each take a single step. The problem: when U is huge (say, every possible ID number) but the actual keys are few, the array becomes too big to store, and it's almost entirely empty.

# %%
class DirectAddressTable:
    def __init__(self, universe):
        self.slots = [None] * universe

    def insert(self, key, value):
        self.slots[key] = value

    def search(self, key):
        return self.slots[key]

    def delete(self, key):
        self.slots[key] = None


seats = DirectAddressTable(50)               # seat numbers 0 to 49
seats.insert(7, "Annie")
seats.insert(23, "Yun")
print("Seat 7 is", seats.search(7), "; seat 23 is", seats.search(23), "; seat 8 is", seats.search(8))
print("We created", len(seats.slots), "cells, but only 2 are actually used")

# %% [markdown]
# ## 2. Hash functions
#
# A hash function h squeezes a huge space of keys into slot numbers from 0 to m − 1. Two classic approaches:
#
# - **Division**: h(k) = k mod m. It's best to choose an m that has nothing to do with patterns in the data (a prime is the usual advice), rather than 10 or a power of 2.
# - **Multiplication**: h(k) = ⌊m · (fractional part of k·A)⌋, where A is a constant between 0 and 1, often (√5 − 1)/2 ≈ 0.618. It's much less fussy about m.
#
# The keys below are all multiples of 10 (prices and scores often look like this). Let's see which slots they land in.

# %%
import math

A_GOLD = (math.sqrt(5) - 1) / 2


def h_div(k, m):
    return k % m


def h_mul(k, m, a=A_GOLD):
    return int(m * ((k * a) % 1))


def bucket_sizes(keys, m, h):
    sizes = [0] * m
    for k in keys:
        sizes[h(k, m)] += 1
    return sizes


keys = list(range(10, 401, 10))              # 40 multiples of 10
print("Division, m = 10:      ", bucket_sizes(keys, 10, h_div))
print("Division, m = 11:      ", bucket_sizes(keys, 11, h_div))
print("Multiplication, m = 10:", bucket_sizes(keys, 10, h_mul))

# %% [markdown]
# With m = 10, every key piles into slot 0, and the hash table degenerates into one long list. Switch to 11, which shares no common factor with 10, or use multiplication instead, and the keys spread out.
#
# Strings can be hashed too: treat each character as a number and combine them like the digits of a multi-digit number, taking the remainder as you go so the number never gets too large.

# %%
def hash_string(s, m, base=131):
    h = 0
    for ch in s:
        h = (h * base + ord(ch)) % m
    return h


for word in ["apple", "banana", "cherry", "café"]:
    print(f"{word!r} → slot {hash_string(word, 101)}")

# %% [markdown]
# Python's built-in `hash()` is a hash function too. An integer's hash value is usually the integer itself; a string's hash value changes randomly every time Python starts.
# That's to stop anyone from deliberately picking a big batch of colliding strings to slow a server down. "Randomness" is the best shield against malicious input, in the same spirit as the universal hashing discussed in the article for this chapter.
#
# ## 3. Practice: a hash set with chaining
#
# Each slot is a Python list (standing in for a linked list). To keep the lists short, whenever the number of keys exceeds the number of slots (load factor α > 1),
# double the number of slots and place every key again (rehash).
#
# - `add(key)`: if the key is already there, return `False`; otherwise insert it and return `True`, growing the table if needed.
# - `contains(key)`: whether the key is present.
# - `remove(key)`: if the key is there, remove it and return `True`; otherwise return `False`.
#
# Slot numbers are computed with `hash(key) % len(self.buckets)`, so strings and tuples can go in as well.

# %% site
class ChainedHashSet:
    """A hash set that handles collisions by chaining; the number of slots doubles once α goes above 1."""

    def __init__(self, m=8):
        self.buckets = [[] for _ in range(m)]
        self.n = 0

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def contains(self, key):
        ### BEGIN SOLUTION
        return key in self._bucket(key)      # only look at this one slot's list
        ### END SOLUTION

    def add(self, key):
        ### BEGIN SOLUTION
        bucket = self._bucket(key)
        if key in bucket:
            return False
        bucket.append(key)
        self.n += 1
        if self.n > len(self.buckets):       # α > 1: double the slots and redistribute
            old = self.buckets
            self.buckets = [[] for _ in range(2 * len(old))]
            for b in old:
                for k in b:
                    self._bucket(k).append(k)
        return True
        ### END SOLUTION

    def remove(self, key):
        ### BEGIN SOLUTION
        bucket = self._bucket(key)
        if key not in bucket:
            return False
        bucket.remove(key)
        self.n -= 1
        return True
        ### END SOLUTION

    def __len__(self):
        return self.n

# %%
def run_set(make, ops):
    """Run ops in order and return each operation's result, plus all keys left in the set, sorted."""
    s, out = make(), []
    for op, key in ops:
        out.append(getattr(s, op)(key))
    alive = sorted(k for k in range(-60, 61) if s.contains(k))
    return out, alive, len(s)


def run_set_brute(ops):
    s, out = set(), []
    for op, key in ops:
        if op == "add":
            out.append(key not in s)
            s.add(key)
        elif op == "remove":
            out.append(key in s)
            s.discard(key)
        else:
            out.append(key in s)
    return out, sorted(s), len(s)


def make_set_ops(rng, length=60, lo=-60, hi=60):
    return [(rng.choice(["add", "add", "contains", "remove"]), rng.randint(lo, hi)) for _ in range(rng.randint(0, length))]


def run_chained(ops):
    return run_set(lambda: ChainedHashSet(4), ops)


check(run_chained, [
    (([],), ([], [], 0)),
    (([("add", 5), ("add", 5), ("contains", 5), ("remove", 5), ("contains", 5)],), ([True, False, True, True, False], [], 0)),
    (([("add", k) for k in range(10)],), ([True] * 10, list(range(10)), 10)),
    (([("add", -3), ("add", 13), ("remove", 7), ("contains", 13)],), ([True, True, False, True], [-3, 13], 2)),
], name="ChainedHashSet")
check(run_chained, random_cases(lambda rng: (make_set_ops(rng),), run_set_brute), name="ChainedHashSet")


def grows():
    s = ChainedHashSet(4)
    for k in range(100):
        s.add(k)
    return len(s.buckets) >= 100 and max(len(b) for b in s.buckets) <= 3


check(grows, [((), True)], name="ChainedHashSet grows by itself")

# %% [markdown]
# ## 4. Practice: a hash set with open addressing
#
# Every key is stored directly in an array of length m. The position of probe number i is given to you by `_probe(key, i)` (already written):
#
# - Linear probing: (h₁(k) + i) mod m
# - Double hashing: (h₁(k) + i · h₂(k)) mod m, where h₂(k) = 1 + (k mod (m − 1)). m is prime, so h₂(k) is coprime to m and the probe sequence visits every cell.
#
# When deleting, you can't just clear the cell; leave a tombstone `DELETED` instead. A search that meets a tombstone keeps looking, while an insertion may reuse the tombstone's cell.
#
# - `contains(key)`: follow the probe sequence; return `True` when you meet key and `False` when you meet an empty cell (`None`). If you've gone through all m cells, also return `False`.
# - `add(key)`: if the key is already there, return `False`. Otherwise put it in the **first** empty cell or tombstone along the probe sequence and return `True`; if every cell holds a key, `raise OverflowError`.
# - `remove(key)`: if you find it, replace it with a tombstone and return `True`; otherwise return `False`.

# %% site
DELETED = object()                           # tombstone: a one-of-a-kind marker


class OpenAddressSet:
    """A hash set with open addressing (integers only), using either linear probing or double hashing."""

    def __init__(self, m=11, strategy="linear"):
        self.slots = [None] * m
        self.strategy = strategy
        self.n = 0

    def _probe(self, key, i):
        m = len(self.slots)
        step = 1 if self.strategy == "linear" else 1 + key % (m - 1)
        return (key % m + i * step) % m

    def contains(self, key):
        ### BEGIN SOLUTION
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None:        # an empty cell: the key can't be in the table
                return False
            if self.slots[j] == key:         # tombstones and other keys aren't equal, so we keep looking
                return True
        return False
        ### END SOLUTION

    def add(self, key):
        ### BEGIN SOLUTION
        if self.contains(key):
            return False
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None or self.slots[j] is DELETED:
                self.slots[j] = key
                self.n += 1
                return True
        raise OverflowError("the table is full")
        ### END SOLUTION

    def remove(self, key):
        ### BEGIN SOLUTION
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None:
                return False
            if self.slots[j] == key:
                self.slots[j] = DELETED      # leave a tombstone; don't reset it to None
                self.n -= 1
                return True
        return False
        ### END SOLUTION

    def __len__(self):
        return self.n

# %%
def run_open(ops, strategy, m=11):
    def safe_add(s):
        def add(key):
            try:
                return s.add(key)
            except OverflowError:
                return "full"
        return add

    s, out = OpenAddressSet(m, strategy), []
    for op, key in ops:
        out.append(safe_add(s)(key) if op == "add" else getattr(s, op)(key))
    alive = sorted(k for k in range(0, 100) if s.contains(k))
    return out, alive, len(s)


def run_open_brute(ops, strategy, m=11):
    s, out = set(), []
    for op, key in ops:
        if op == "add":
            if key in s:
                out.append(False)
            elif len(s) == m:
                out.append("full")
            else:
                s.add(key)
                out.append(True)
        elif op == "remove":
            out.append(key in s)
            s.discard(key)
        else:
            out.append(key in s)
    return out, sorted(s), len(s)


def make_open_case(rng):
    m = rng.choice([5, 7, 11])
    ops = make_set_ops(rng, length=50, lo=0, hi=40)
    return (ops, rng.choice(["linear", "double"]), m)


check(run_open, [
    (([("add", 12), ("add", 23), ("add", 34), ("contains", 34)], "linear"), ([True, True, True, True], [12, 23, 34], 3)),
    (([("add", 12), ("add", 23), ("add", 34), ("remove", 23), ("contains", 34)], "linear"), ([True, True, True, True, True], [12, 34], 2)),
    (([("add", 12), ("add", 23), ("remove", 12), ("add", 23), ("add", 45)], "double"), ([True, True, True, False, True], [23, 45], 2)),
    (([("add", k) for k in range(6)] + [("add", 99)], "linear", 5), ([True] * 5 + ["full", "full"], [0, 1, 2, 3, 4], 5)),
    (([("add", 1), ("remove", 1), ("remove", 1), ("contains", 1)], "double"), ([True, True, False, False], [], 0)),
], name="OpenAddressSet")
check(run_open, random_cases(make_open_case, run_open_brute), name="OpenAddressSet")

# %% [markdown]
# The second test is exactly why tombstones exist: 34 was placed by going around 23's cell, and then 23 gets deleted.
# If deletion cleared the cell, a search for 34 would stop at that empty cell and wrongly conclude that 34 isn't in the table.
#
# ## 5. Small experiment: the higher the load factor, how many cells does a search probe?
#
# This cell builds its own simple open-addressing table (it doesn't need your code), fills it up bit by bit, and measures how many cells "searching for a key that isn't there" probes on average.
# In theory, in the ideal case where "every key's probe sequence looks like a random permutation," it's about 1/(1 − α); because of clustering, linear probing takes about ½(1 + 1/(1 − α)²).

# %%
def failed_search_cost(m, alpha, strategy, rng, samples=2000):
    table = [False] * m

    def probe(k, i):
        step = 1 if strategy == "linear" else 1 + k % (m - 1)
        return (k % m + i * step) % m

    for _ in range(int(alpha * m)):
        k = rng.randrange(10 ** 9)
        i = 0
        while table[probe(k, i)]:
            i += 1
        table[probe(k, i)] = True
    total = 0
    for _ in range(samples):
        k = rng.randrange(10 ** 9)
        i = 0
        while table[probe(k, i)]:
            i += 1
        total += i + 1                       # count the final empty cell too
    return total / samples


rng = random.Random(11)
m = 4001
print("  α    linear probing (theory)   double hashing (theory)")
for alpha in [0.25, 0.5, 0.75, 0.9]:
    lin = failed_search_cost(m, alpha, "linear", rng)
    dbl = failed_search_cost(m, alpha, "double", rng)
    print(f"{alpha:5.2f}  {lin:6.2f} ({0.5 * (1 + 1 / (1 - alpha) ** 2):6.2f})          {dbl:6.2f} ({1 / (1 - alpha):5.2f})")

# %% [markdown]
# At α = 0.5 both methods are still comfortable; by α = 0.9, linear probing already costs several times as much as double hashing.
# Python's `dict` uses open addressing too, and it grows the table once it's about two-thirds full, keeping α within a small range at all times.
#
# ## 6. Challenge: Two Sum (LeetCode 1 style)
#
# [LeetCode 1. Two Sum](https://leetcode.com/problems/two-sum/), in our own words: in a list of integers, find two different positions i < j such that `nums[i] + nums[j] == target`.
#
# To make the answer unique, the rule here is: return the pair with the **smallest j**; if several share that j, return the one with the **smallest i**. If there's no such pair, return `None`.
#
# Two nested loops take O(n²). Instead, use a dictionary to remember "where each number you've seen first appeared," and scan once from left to right:
# when you see `nums[j]`, just ask whether `target - nums[j]` is in the dictionary, and the whole thing finishes in O(n) time on average.

# %%
def two_sum(nums, target):
    """Return (i, j) with i < j and nums[i] + nums[j] == target, following the rule above. Return None if there's no such pair."""
    ### BEGIN SOLUTION
    first_seen = {}                          # value → position where it first appeared
    for j, x in enumerate(nums):
        need = target - x
        if need in first_seen:
            return (first_seen[need], j)
        if x not in first_seen:              # record only the first position, so i is as small as possible
            first_seen[x] = j
    return None
    ### END SOLUTION

# %%
def two_sum_brute(nums, target):
    for j in range(len(nums)):
        for i in range(j):
            if nums[i] + nums[j] == target:
                return (i, j)
    return None


check(two_sum, [
    (([2, 7, 11, 15], 9), (0, 1)),
    (([3, 3], 6), (0, 1)),
    (([1, 2, 3], 7), None),
    (([], 0), None),
    (([5], 10), None),
    (([4, 1, 4, 4], 8), (0, 2)),
    (([-3, 8, 5, 3], 0), (0, 3)),
])
check(two_sum, random_cases(lambda rng: ([rng.randint(-10, 10) for _ in range(rng.randint(0, 25))], rng.randint(-15, 15)), two_sum_brute))

# %% [markdown]
# A speed test: a hundred thousand numbers, with the answer at the very end. The O(n) version finishes in the blink of an eye; the O(n²) version would need about five billion comparisons and could take several minutes.

# %%
import time

try:
    big = list(range(0, 200000, 2)) + [7]   # a hundred thousand even numbers, then the only odd number at the end
    start = time.perf_counter()
    answer = two_sum(big, 199998 + 7)
    print(f"The answer is {answer}, found in {(time.perf_counter() - start) * 1000:.1f} ms")
except NotImplementedError:
    print("✏️ Finish two_sum above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - LeetCode: [1. Two Sum](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0001_two_sum.py), [705. Design HashSet](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0705_design_hashset.py), [146. LRU Cache](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0146_lru_cache.py) (a hash table plus the doubly linked list from Chapter 10). The solution files' comments are in Traditional Chinese.
# - The next notebook is `ch12-binary-search-trees.ipynb`: hash tables are fast, but they can't walk through keys "in order of size"; binary search trees can.
