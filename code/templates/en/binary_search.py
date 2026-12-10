"""
Binary search templates: lower_bound / upper_bound, searching on the answer, floats, rotated arrays
Lesson: https://algorithm.sectools.tw/en/searching/binary-search/

When to use this:
    1. The array is sorted, and you want the position of the first item >= x (or the first item > x).
    2. The answer is monotonic: as x grows, a check ok(x) may flip from False to True, and once it's True
       it stays True (for example, "can I split the array so every part sums to at most x?").
       Then you can binary search on the answer and find the first True.
    The whole file uses half-open ranges [lo, hi), which include lo but not hi.
    The loop runs while lo < hi, and when it ends, the answer is lo.

Complexity (time / space):
    lower_bound / upper_bound    O(log n)           O(1)
    first_true                   O(log(hi - lo))    O(1)    counts calls to ok
    float_search                 O(iterations)      O(1)    each step cuts the range in half
    search_rotated               O(log n)           O(1)

Usage: i = lower_bound([1, 3, 3, 5], 3)   # 1
"""
import bisect
from typing import Callable, List, Optional


# ------------------------------------------------------------
# 1. lower_bound / upper_bound (half-open ranges)
# ------------------------------------------------------------
def lower_bound(a: List, x, lo: int = 0, hi: Optional[int] = None) -> int:
    """Find the first position in the sorted slice a[lo:hi] whose value is >= x (hi if there is none)."""
    if hi is None:
        hi = len(a)
    while lo < hi:
        mid = (lo + hi) // 2        # Python integers never overflow; in C/C++ write lo + (hi - lo) / 2
        if a[mid] < x:
            lo = mid + 1            # mid is too small, so the answer must be to its right
        else:
            hi = mid                # mid might be the answer, so keep it in range
    return lo


def upper_bound(a: List, x, lo: int = 0, hi: Optional[int] = None) -> int:
    """Find the first position whose value is > x. The only change from lower_bound is <= instead of <."""
    if hi is None:
        hi = len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    return lo


# ------------------------------------------------------------
# 2. The standard library's bisect: same as the functions above, but faster because it's written in C
# ------------------------------------------------------------
#   bisect.bisect_left(a, x)    is lower_bound(a, x)
#   bisect.bisect_right(a, x)   is upper_bound(a, x)
#   bisect.insort(a, x)         inserts x and keeps a sorted (finding the spot: O(log n); inserting: O(n))
#   Heads-up: bisect's key= argument needs Python 3.10 or later.
#   On older versions, build a separate list of keys and search that instead.
def count_between(a: List, left, right) -> int:
    """How many values in the sorted list a fall between left and right (inclusive)."""
    return bisect.bisect_right(a, right) - bisect.bisect_left(a, left)


def index_of(a: List, x) -> int:
    """Return the position where x first appears, or -1 if it isn't there."""
    i = bisect.bisect_left(a, x)
    return i if i < len(a) and a[i] == x else -1


# ------------------------------------------------------------
# 3. Binary search on the answer: find the first x that makes ok(x) true
# ------------------------------------------------------------
def first_true(lo: int, hi: int, ok: Callable[[int], bool]) -> int:
    """Find the first x in [lo, hi) where ok(x) is True, or return hi if there is none.

    ok must look like F F F T T T as x goes up.
    """
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_largest_part(nums: List[int], k: int) -> int:
    """Example: split nums (all non-negative) into at most k contiguous parts.

    Make the largest part sum as small as possible, and return that smallest value.
    """
    def ok(limit: int) -> bool:
        # If no part may go over limit, fill each part as much as you can from left to right,
        # and count how many parts that takes
        parts, total = 1, 0
        for x in nums:
            if x > limit:
                return False
            if total + x > limit:
                parts, total = parts + 1, 0
            total += x
        return parts <= k

    # A bigger limit is always easier to meet, so ok is monotonic; limit = sum(nums) always works
    return first_true(0, sum(nums) + 1, ok)


# ------------------------------------------------------------
# 4. Floating-point binary search: run a fixed number of steps instead of while hi - lo > eps
# ------------------------------------------------------------
def float_search(lo: float, hi: float, ok: Callable[[float], bool], iterations: int = 100) -> float:
    """Return (approximately) the point where ok flips from False to True.

    Floating-point numbers have limited precision. If eps is too small, hi - lo may never get
    below it, and the loop never stops. Running exactly 100 steps shrinks the range by a factor
    of 2 to the 100th power, which is far beyond what a double can even represent.
    """
    for _ in range(iterations):
        mid = (lo + hi) / 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


# ------------------------------------------------------------
# 5. A rotated increasing array, such as [4, 5, 6, 1, 2, 3] (all values distinct)
# ------------------------------------------------------------
def rotation_point(a: List[int]) -> int:
    """Position of the smallest value.

    It and everything to its right are <= a[-1]; everything to its left is > a[-1].
    That is exactly the F F F T T T shape.
    """
    return first_true(0, len(a), lambda i: a[i] <= a[-1])


def search_rotated(a: List[int], target: int) -> int:
    """Find the position of target in a rotated increasing array, or return -1 if it isn't there."""
    if not a:
        return -1
    k = rotation_point(a)
    # a[k:] and a[:k] are each increasing. If target <= a[-1], it can only be in the right-hand part
    lo, hi = (k, len(a)) if target <= a[-1] else (0, k)
    i = lower_bound(a, target, lo, hi)
    return i if i < hi and a[i] == target else -1


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import itertools
import random


def _self_test() -> None:
    assert lower_bound([], 5) == 0 and upper_bound([1, 3, 3, 5], 3) == 3
    assert count_between([1, 3, 3, 5, 8], 2, 5) == 3 and index_of([1, 3], 2) == -1
    assert first_true(0, 10, lambda m: m * m > 50) == 8     # the first integer whose square is over 50
    assert abs(float_search(0, 2, lambda x: x * x >= 2) - 2 ** 0.5) < 1e-12
    assert search_rotated([4, 5, 6, 1, 2, 3], 6) == 2 and search_rotated([2, 1], 3) == -1

    rng = random.Random(704)
    for _ in range(500):
        a = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 15)))
        x = rng.randint(-2, 22)
        assert lower_bound(a, x) == bisect.bisect_left(a, x)
        assert upper_bound(a, x) == bisect.bisect_right(a, x)
        assert index_of(a, x) == (a.index(x) if x in a else -1)
        # Rotated arrays: compare with list.index
        b = sorted(set(a))
        r = rng.randint(0, len(b))
        rotated = b[r:] + b[:r]
        assert search_rotated(rotated, x) == (rotated.index(x) if x in rotated else -1)
        # Splitting problem: try every possible way to cut
        nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 7))]
        k = rng.randint(1, len(nums))
        brute = min(
            max(sum(nums[i:j]) for i, j in zip((0,) + cuts, cuts + (len(nums),)))
            for c in range(k) for cuts in itertools.combinations(range(1, len(nums)), c)
        )
        assert min_largest_part(nums, k) == brute
        # Floating point: cube roots
        c = rng.uniform(0, 1000)
        assert abs(float_search(0, max(1.0, c), lambda t: t ** 3 >= c) - c ** (1 / 3)) < 1e-9


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
