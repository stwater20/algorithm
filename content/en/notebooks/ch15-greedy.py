# %% [markdown]
# # Greedy Algorithms
#
# Companion article on the website: [Greedy Algorithms](https://algorithm.sectools.tw/en/techniques/greedy/)
#
# 1. First, a look at greedy change-making: when it's right and when it's wrong
# 2. Write `select_activities` yourself: activity selection, always picking the one that finishes earliest
# 3. Write `first_counterexample` yourself: find the smallest amount where greedy change-making goes wrong
# 4. Write `huffman_code` yourself: build a Huffman code with a priority queue
# 5. Challenge: the fewest intervals to remove (the LeetCode 435 pattern)

# %% [include] _check.py

# %% [markdown]
# ## 1. A look at greedy change-making
#
# "Always take the largest coin that doesn't exceed what's left" is the most natural way to make change.
# With coins of 1, 5, 10 and 50 (Taiwan's coins, for example), this method always uses the fewest coins; but with coins of 1, 3 and 4, it goes wrong.

# %%
def greedy_change(coins, amount):
    """Greedy change-making: return the coins taken (largest first)."""
    taken = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            taken.append(c)
            amount -= c
    return taken


print("Coins 1, 5, 10, 50, making 68:", greedy_change([1, 5, 10, 50], 68))
print("Coins {1, 3, 4}, making 6:", greedy_change([1, 3, 4], 6), "← that's 3 coins, but 3 + 3 needs only 2")

# %% [markdown]
# A greedy algorithm only looks at the best choice right in front of it, and never goes back once it has chosen. Whether it's correct depends entirely on whether the problem has the "greedy-choice property,"
# and that has to be proved separately. Feeling reasonable doesn't make it right.

# %% [markdown]
# ## 2. Activity selection
#
# Several activities want to borrow the same classroom. Each activity is an interval `(start, finish)` (times are never negative), and the room is free the moment an activity finishes (so `(1, 3)` and `(3, 5)` don't clash).
# Write `select_activities(intervals)` that returns a set of activities that **don't overlap and is as large as possible** (a list, in any order).
#
# Hint: sort by finish time, then scan from the start; pick an activity whenever its start time is not earlier than "the finish time of the last activity picked."

# %% site
def select_activities(intervals):
    """Return as many non-overlapping activities as possible. Each activity is (start, finish)."""
    ### BEGIN SOLUTION
    order = sorted(intervals, key=lambda a: a[1])  # sort by finish time
    chosen = []
    last_finish = 0                                # latest finish among chosen activities
    for start, finish in order:
        if start >= last_finish:                   # no clash with anything chosen
            chosen.append((start, finish))
            last_finish = finish
    return chosen
    ### END SOLUTION

# %%
def compatible(acts):
    acts = sorted(acts)
    return all(acts[k][1] <= acts[k + 1][0] for k in range(len(acts) - 1))


def activities_report(intervals):
    """Return (how many were chosen, are they non-overlapping, did they all come from the input)."""
    chosen = select_activities(intervals)
    pool = list(intervals)
    all_from_input = True
    for iv in chosen:
        if tuple(iv) in pool:
            pool.remove(tuple(iv))
        else:
            all_from_input = False
    return len(chosen), compatible(chosen), all_from_input


def max_activities_brute(intervals):
    """Brute force: try every subset (only runs fast when there are few activities)."""
    best = 0
    n = len(intervals)
    for mask in range(1 << n):
        pick = [intervals[i] for i in range(n) if mask >> i & 1]
        if len(pick) > best and compatible(pick):
            best = len(pick)
    return best


def make_intervals(rng):
    out = []
    for _ in range(rng.randint(0, 10)):
        s = rng.randint(0, 15)
        out.append((s, s + rng.randint(1, 6)))
    return (out,)


check(activities_report, [
    (([],), (0, True, True)),
    (([(2, 3)],), (1, True, True)),
    (([(0, 2), (1, 5), (2, 7), (3, 4), (4, 6), (5, 11), (6, 9), (8, 10), (9, 14), (10, 13)],), (5, True, True)),
    (([(0, 10), (1, 3), (3, 5), (5, 7), (7, 9), (10, 12)],), (5, True, True)),
    (([(1, 4), (1, 4), (1, 4)],), (1, True, True)),
], name="select_activities")
check(activities_report, random_cases(make_intervals, lambda iv: (max_activities_brute(iv), True, True)), name="select_activities")

# %% [markdown]
# ## 3. When does greedy change-making go wrong?
#
# Write `first_counterexample(coins, limit)`: among the amounts 1 to `limit`, find the **smallest** amount
# for which greedy change-making uses more coins than the fewest possible; if there isn't one, return `None`. The coins always include a 1, so every amount can be made.
#
# `greedy_change` (the cell above) and `fewest_coins` (the fewest coins, computed with dynamic programming as in chapter 14) are ready for you below. You only need to put them together.

# %%
def fewest_coins(coins, amount):
    """Dynamic programming: the fewest coins that make amount (there's a 1 coin, so it can always be made)."""
    need = [0] + [amount + 1] * amount
    for a in range(1, amount + 1):
        need[a] = 1 + min(need[a - c] for c in coins if c <= a)
    return need[amount]


def first_counterexample(coins, limit):
    """Return the smallest amount in 1..limit where greedy change-making doesn't use the fewest coins; return None if there's none."""
    ### BEGIN SOLUTION
    for amount in range(1, limit + 1):
        if len(greedy_change(coins, amount)) > fewest_coins(coins, amount):
            return amount
    return None
    ### END SOLUTION

# %%
def counterexample_brute(coins, limit):
    """Another way: first compute the fewest coins for every amount, then compare one by one."""
    best = {0: 0}
    for a in range(1, limit + 1):
        best[a] = min(best[a - c] + 1 for c in coins if c <= a)
    for a in range(1, limit + 1):
        left, used = a, 0
        for c in sorted(coins, reverse=True):
            used += left // c
            left %= c
        if used > best[a]:
            return a
    return None


check(first_counterexample, [
    (([1, 3, 4], 20), 6),
    (([1, 5, 10, 50], 200), None),
    (([1, 5, 10, 20, 25], 100), 40),
    (([1, 2], 10), None),
    (([1, 7, 10], 30), 14),
])
check(first_counterexample, random_cases(
    lambda rng: ([1] + rng.sample(range(2, 16), rng.randint(1, 3)), 60),
    counterexample_brute,
))

# %% [markdown]
# Interestingly, in the real world, most countries design their coin values so that greedy change-making is always right.
# A coin system where "greedy is the best solution" is called a **canonical coin system**.

# %% [markdown]
# ## 4. Huffman coding
#
# You're given how often each character appears, `freq` (a dict). Write `huffman_code(freq)` that returns each character's code (a dict whose values are strings made of `'0'` and `'1'`).
#
# How: start with each character as its own tiny tree, and put them all into a priority queue (`heapq`). Each time, take out the two trees with the smallest counts and hang them under a new node
# (the left edge is 0 and the right edge is 1). The new node's count is the sum of the two; put it back in the queue, until only one tree is left. Finally, walk from the root to every leaf: the 0s and 1s along the way are the code.
#
# Small reminders:
# - When `heapq` compares tuples and the counts are equal, it moves on to the second field. So put an increasing serial number in the second field, `(count, number, tree)`, to avoid comparing two trees directly.
# - If there's only one kind of character, give it the code `'0'`.

# %% site
import heapq


def huffman_code(freq):
    """Return {character: code}, where each code is a string of only '0' and '1'."""
    ### BEGIN SOLUTION
    if len(freq) == 1:
        return {ch: "0" for ch in freq}
    heap = [(cnt, k, ch)                        # each character is a tiny tree
            for k, (ch, cnt) in enumerate(freq.items())]
    heapq.heapify(heap)                         # leaves are the characters; internal nodes are (left, right)
    order = len(heap)
    while len(heap) > 1:
        c1, _, x = heapq.heappop(heap)          # the two trees with the smallest counts
        c2, _, y = heapq.heappop(heap)
        z = (x, y)                              # new node: x on the left (0), y on the right (1)
        heapq.heappush(heap, (c1 + c2, order, z))
        order += 1
    codes = {}

    def walk(node, path):
        if isinstance(node, tuple):             # internal node: left is 0, right is 1
            walk(node[0], path + "0")
            walk(node[1], path + "1")
        else:
            codes[node] = path

    walk(heap[0][2], "")
    return codes
    ### END SOLUTION

# %%
from collections import Counter


def prefix_free(codes):
    words = sorted(codes.values())
    return all(not words[k + 1].startswith(words[k]) for k in range(len(words) - 1))


def huffman_report(freq):
    """Return (does every character have a code, is it a prefix code, total number of bits)."""
    codes = huffman_code(freq)
    ok = set(codes) == set(freq) and all(c and set(c) <= {"0", "1"} for c in codes.values())
    return ok, prefix_free(codes), sum(freq[ch] * len(codes[ch]) for ch in freq) if ok else -1


def optimal_bits(freq):
    """Another way to compute it: keep adding the two smallest numbers; the total of all those sums is the fewest bits."""
    if len(freq) == 1:
        return sum(freq.values())
    w = sorted(freq.values())
    total = 0
    while len(w) > 1:
        s = w[0] + w[1]
        total += s
        w = sorted(w[2:] + [s])
    return total


check(huffman_report, [
    ((Counter("she sells sea shells"),), (True, True, 49)),
    ((Counter("abracadabra"),), (True, True, 23)),
    ((Counter("abcdefgh"),), (True, True, 24)),
    ((Counter("aaaa"),), (True, True, 4)),
    (({"x": 16, "y": 8, "z": 4, "w": 2, "v": 1},), (True, True, 56)),
], name="huffman_code")
check(huffman_report, random_cases(
    lambda rng: ({chr(97 + k): rng.randint(1, 30) for k in range(rng.randint(1, 9))},),
    lambda f: (True, True, optimal_bits(f)),
), name="huffman_code")

# %%
try:
    sentence = "she sells sea shells"
    codes = huffman_code(Counter(sentence))
    encoded = "".join(codes[ch] for ch in sentence)
    for ch, code in sorted(codes.items(), key=lambda kv: (len(kv[1]), kv[1])):
        print(f"{ch!r}: {code}")
    print(f"The whole sentence encodes to {len(encoded)} bits: {encoded}")
    print(f"With 3 bits for every character, it would take {3 * len(sentence)} bits.")
except NotImplementedError:
    print("✏️ Finish huffman_code above first, then come back and run this cell.")

# %% [markdown]
# ## 5. Challenge: the fewest intervals to remove
#
# Given some intervals, what is the fewest you have to remove so that the rest don't overlap at all (endpoints that just touch don't count as overlapping)?
# This is the pattern of LeetCode [435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/).
#
# Hint: removing as few as possible means keeping as many as possible. And isn't "the most non-overlapping intervals you can keep" just activity selection?

# %%
def min_removals(intervals):
    """Return the fewest intervals to remove so that the rest don't overlap."""
    ### BEGIN SOLUTION
    kept, last_finish = 0, float("-inf")
    for start, finish in sorted(intervals, key=lambda iv: iv[1]):
        if start >= last_finish:
            kept += 1
            last_finish = finish
    return len(intervals) - kept
    ### END SOLUTION

# %%
check(min_removals, [
    (([],), 0),
    (([(0, 4), (4, 8)],), 0),
    (([(0, 4), (1, 3), (2, 6), (5, 7)],), 2),
    (([(3, 5), (3, 5), (3, 5), (3, 5)],), 3),
    (([(-5, -1), (-3, 2), (0, 1)],), 1),
])
check(min_removals, random_cases(make_intervals, lambda iv: len(iv) - max_activities_brute(iv)))

# %% [markdown]
# ## What's next
#
# - LeetCode: [435. Non-overlapping Intervals](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0435_non_overlapping_intervals.py), [455. Assign Cookies](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0455_assign_cookies.py)
# - If you want to know when greedy change-making goes wrong, the dynamic programming version of fewest coins is in `ch14-dynamic-programming.ipynb`.
# - The next notebook is `ch16-amortized-analysis.ipynb`: operations that are occasionally expensive but usually cheap, so how much do they really cost on average?
