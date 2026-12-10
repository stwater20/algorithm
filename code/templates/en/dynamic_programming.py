"""
Dynamic programming: memoization, bottom-up tables, LIS, LCS, 0/1 knapsack, coin change, edit distance
Lesson: https://algorithm.sectools.tw/en/techniques/dynamic-programming/

When to use this:
    A big problem breaks into smaller problems of the same shape, and the same small problem
    comes up many times. First pin down the state (what dp[i] means) and the transition (which
    cells dp[i] is computed from); after that, the code just fills in the table in order.
    Recursion plus memoization is the easiest to think about. If the recursion gets too deep,
    or you want to save memory, switch to a bottom-up loop.

Complexity (time / space):
    frog_memo / frog_table    O(n)          O(n)
    lis                       O(n log n)    O(n)
    lcs / edit_distance       O(n * m)      O(n * m)
    knapsack_01               O(n * W)      O(W)        W is the knapsack's capacity
    min_coins / count_ways    O(k * A)      O(A)        k is the number of coin types, A is the target amount

Usage: lis([3, 1, 4, 1, 5, 9, 2, 6])   # [1, 4, 5, 6] (there can be more than one answer; this is one of them)
"""
from bisect import bisect_left
from functools import lru_cache
from typing import List


# ------------------------------------------------------------
# 1. Memoization (lru_cache) and a 1D table: two ways to write the same problem
# ------------------------------------------------------------
# Example: a row of stones has heights h. A frog starts on stone 0 and jumps forward 1 or 2 stones
#          at a time. Each jump costs the height difference between the two stones.
#          What is the cheapest total cost to reach the last stone?
def frog_memo(h: List[int]) -> int:
    """Top-down: write the recursion straight from the definition; lru_cache remembers past answers."""
    @lru_cache(maxsize=None)        # remember everything; arguments must be hashable (use tuples, not lists)
    def best(i: int) -> int:
        """The cheapest cost to get from stone 0 to stone i."""
        if i == 0:
            return 0
        cost = best(i - 1) + abs(h[i] - h[i - 1])
        if i >= 2:
            cost = min(cost, best(i - 2) + abs(h[i] - h[i - 2]))
        return cost

    # The recursion goes about n levels deep. Once n passes a thousand or two,
    # call sys.setrecursionlimit first, or use the loop version below
    answer = best(len(h) - 1)
    best.cache_clear()              # with a cache on a global function, clear it before each new test case
    return answer


def frog_table(h: List[int]) -> int:
    """Bottom-up: dp[i] depends only on dp[i-1] and dp[i-2], so filling from left to right is enough."""
    dp = [0] * len(h)
    for i in range(1, len(h)):
        dp[i] = dp[i - 1] + abs(h[i] - h[i - 1])
        if i >= 2:
            dp[i] = min(dp[i], dp[i - 2] + abs(h[i] - h[i - 2]))
    return dp[-1]


# ------------------------------------------------------------
# 2. Longest increasing subsequence (LIS) in O(n log n), rebuilding one actual answer
# ------------------------------------------------------------
def lis(nums: List[int]) -> List[int]:
    """The longest *strictly* increasing subsequence.

    If equal values are allowed (non-decreasing), change bisect_left to bisect_right.
    """
    tails = []                      # tails[k]: smallest last value of an increasing subsequence of length k+1
    tails_at = []                   # where that last value sits in nums
    prev = [-1] * len(nums)         # prev[i]: where the item before nums[i] sits in its subsequence
    for i, x in enumerate(nums):
        k = bisect_left(tails, x)   # tails stays sorted, so binary search: x extends a length-k subsequence
        if k > 0:
            prev[i] = tails_at[k - 1]
        if k == len(tails):
            tails.append(x)
            tails_at.append(i)
        else:
            tails[k], tails_at[k] = x, i    # same length but a smaller ending, so it's easier to extend later
    out = []
    i = tails_at[-1] if tails_at else -1
    while i != -1:                  # start from the end of the longest one and follow prev backward
        out.append(nums[i])
        i = prev[i]
    return out[::-1]


# ------------------------------------------------------------
# 3. 2D tables: longest common subsequence (LCS) and edit distance
# ------------------------------------------------------------
def lcs(a: str, b: str) -> str:
    """Return one longest common subsequence.

    dp[i][j] is the LCS length of the first i characters of a and the first j characters of b.
    """
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]      # one extra row and column stand for the empty string
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    out = []
    i, j = n, m
    while i > 0 and j > 0:          # walk back from the bottom-right, always to the cell the answer came from
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


def edit_distance(a: str, b: str) -> int:
    """The fewest single-character inserts, deletes or replacements it takes to turn a into b."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i                # delete all of the first i characters of a
    for j in range(m + 1):
        dp[0][j] = j                # insert j characters, starting from the empty string
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]     # the last characters match, so leave them alone
            else:                   # in order: delete a[i-1], insert b[j-1], replace a[i-1] with b[j-1]
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    return dp[n][m]


# ------------------------------------------------------------
# 4. Knapsack and coin change: one 1D array, where the loop direction decides the meaning
# ------------------------------------------------------------
def knapsack_01(weights: List[int], values: List[int], capacity: int) -> int:
    """Take each item at most once without going over capacity. Returns the largest total value."""
    dp = [0] * (capacity + 1)       # dp[c]: the largest value you can get within capacity c
    for w, v in zip(weights, values):
        # Update capacities from large to small. At that moment, dp[c - w] hasn't been
        # updated for this item yet, so it still means "this item not taken," and each item
        # is counted at most once. If you went from small to large, dp[c - w] might already
        # include this item, and you could take it again and again. That turns the problem
        # into the unbounded knapsack, where every item has unlimited copies.
        for c in range(capacity, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[capacity]


def min_coins(coins: List[int], amount: int) -> int:
    """With unlimited coins of each type, the fewest coins that make amount (-1 if impossible)."""
    INF = float("inf")
    dp = [0] + [INF] * amount       # dp[a]: the fewest coins that make a
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1


def count_ways(coins: List[int], amount: int) -> int:
    """How many *combinations* add up to amount (1+2 and 2+1 count as the same one)."""
    dp = [1] + [0] * amount         # there is exactly one way to make 0: take nothing
    for c in coins:                 # coins in the outer loop: each combination is counted once, in coin order
        for a in range(c, amount + 1):      # small to large: the same coin can be used again
            dp[a] += dp[a - c]
    # Swap the two loops (amounts on the outside) and you count *orderings* instead:
    # 1+2 and 2+1 become two different ways
    return dp[amount]


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import itertools
import random


def _subsequences(seq) -> list:
    """List every subsequence (for brute-force checks, so keep the input very short)."""
    return [c for r in range(len(seq) + 1) for c in itertools.combinations(seq, r)]


def _is_sub(small, big) -> bool:
    it = iter(big)
    return all(x in it for x in small)     # "in" keeps consuming the iterator, so the order gets checked too


@lru_cache(maxsize=None)
def _edit_brute(a: str, b: str) -> int:
    """Recursion straight from the definition, comparing from the front (only for very short strings)."""
    if not a or not b:
        return len(a) + len(b)
    if a[0] == b[0]:
        return _edit_brute(a[1:], b[1:])
    return 1 + min(_edit_brute(a[1:], b), _edit_brute(a, b[1:]), _edit_brute(a[1:], b[1:]))


def _self_test() -> None:
    assert frog_memo([10, 30, 40, 20]) == frog_table([10, 30, 40, 20]) == 30
    assert lis([3, 1, 4, 1, 5, 9, 2, 6]) == [1, 4, 5, 6] and lis([]) == []
    assert lcs("dynamic", "programming") == "ami" and edit_distance("python", "typhoon") == 3
    assert edit_distance("", "abc") == 3 and edit_distance("taipei", "taichung") == 5
    assert min_coins([2], 3) == -1 and count_ways([1, 2, 5], 5) == 4

    rng = random.Random(1143)
    for _ in range(300):
        h = [rng.randint(0, 20) for _ in range(rng.randint(1, 10))]
        assert frog_memo(h) == frog_table(h)
        # LIS and LCS: the answer must really be a subsequence, and just as long as
        # what a brute force over every subsequence finds
        nums = [rng.randint(0, 6) for _ in range(rng.randint(0, 9))]
        inc = [c for c in _subsequences(nums) if all(x < y for x, y in zip(c, c[1:]))]
        assert tuple(lis(nums)) in inc and len(lis(nums)) == max(map(len, inc))
        a, b = ("".join(rng.choice("abc") for _ in range(rng.randint(0, 7))) for _ in range(2))
        common = lcs(a, b)
        assert _is_sub(common, a) and _is_sub(common, b)
        assert len(common) == max(len(c) for c in _subsequences(a) if _is_sub(c, b))
        assert edit_distance(a, b) == _edit_brute(a, b)
        # 0/1 knapsack: try every possible choice of items
        items = [(rng.randint(1, 6), rng.randint(0, 9)) for _ in range(rng.randint(0, 6))]
        cap = rng.randint(0, 15)
        fits = [pick for pick in _subsequences(items) if sum(w for w, _ in pick) <= cap]
        best = max(sum(v for _, v in pick) for pick in fits)
        assert knapsack_01([w for w, _ in items], [v for _, v in items], cap) == best
        # Coin change: list every combination of coins (order doesn't matter)
        coins, amount = rng.sample(range(1, 8), rng.randint(1, 3)), rng.randint(0, 15)
        combos = [c for r in range(amount + 1)
                  for c in itertools.combinations_with_replacement(coins, r) if sum(c) == amount]
        assert count_ways(coins, amount) == len(combos)
        assert min_coins(coins, amount) == (min(map(len, combos)) if combos else -1)


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
