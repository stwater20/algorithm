"""
Sorting templates: merge sort, three-way quicksort, counting sort, multi-key sorting, inversion counting
Lessons: https://algorithm.sectools.tw/en/sorting/merge-sort/
         https://algorithm.sectools.tw/en/sorting/quick-sort/

When to use this:
    Most of the time, just call sorted() or list.sort(). It's a stable O(n log n) sort written in C,
    so it's very fast. This file is for problems where the sorting process itself is the answer:
    counting inversions while you merge, reaching O(n + k) when the values fall in a small range,
    or making up your own rule for "who goes first."

Complexity (time / space):
    merge_sort_count    O(n log n)    O(n)        stable, no recursion, counts inversions along the way
    quick_sort          O(n log n)    O(log n)    expected; random pivot, fine with many duplicates
    counting_sort       O(n + k)      O(n + k)    k is the size of the value range

Usage: merge_sort([("b", 2), ("a", 2)], key=lambda p: p[1])  # equal keys keep their original order
"""
import random
from functools import cmp_to_key
from typing import Callable, List, Optional, Tuple


# ------------------------------------------------------------
# 1. Merge sort (bottom-up, stable) that also counts inversions
# ------------------------------------------------------------
def merge_sort_count(a: List, key: Optional[Callable] = None) -> Tuple[List, int]:
    """Bottom-up merge sort (stable). Returns (a new sorted list, the number of inversions).

    An inversion is a pair i < j where the key of a[i] is greater than the key of a[j]. The count
    also tells you the fewest swaps of neighbors you need to sort the list. The idea: merge runs
    of length 1 in pairs, then runs of length 2, 4, 8, and so on.
    """
    src = [(key(x) if key else x, x) for x in a]    # compute each key once; merging only compares keys
    n = len(src)
    dst = src[:]
    inversions = 0
    width = 1
    while width < n:
        for lo in range(0, n, 2 * width):
            mid, hi = min(lo + width, n), min(lo + 2 * width, n)
            i, j = lo, mid
            for t in range(lo, hi):
                # "On a tie, take from the left" is what makes it stable: whoever came first stays first
                if i < mid and (j >= hi or src[i][0] <= src[j][0]):
                    dst[t] = src[i]
                    i += 1
                else:
                    # src[j] is smaller than the mid - i items still waiting in the left run,
                    # and all of them came before it: that's mid - i inversions
                    inversions += mid - i
                    dst[t] = src[j]
                    j += 1
        src, dst = dst, src         # this round's output becomes next round's input
        width *= 2
    return [x for _, x in src], inversions


def merge_sort(a: List, key: Optional[Callable] = None) -> List:
    """Just the sorted result. Works like sorted(a, key=...)."""
    return merge_sort_count(a, key)[0]


def count_inversions(a: List) -> int:
    """Just the number of inversions."""
    return merge_sort_count(a)[1]


# ------------------------------------------------------------
# 2. Randomized three-way quicksort (uses its own stack, so it never hits the recursion limit)
# ------------------------------------------------------------
def quick_sort(a: List) -> None:
    """Sorts a in place.

    The three-way split gathers everything equal to the pivot in the middle,
    so you never have to touch those again.
    """
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = a[random.randint(lo, hi)]   # a random pivot avoids the worst case on already-sorted input
        lt, i, gt = lo, lo, hi
        # We keep this true the whole time: a[lo:lt] < pivot, a[lt:i] == pivot, a[gt+1:hi+1] > pivot
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1             # the value we just swapped in hasn't been checked yet, so i stays put
            else:
                i += 1
        # Push the longer part first and the shorter part last. The shorter part gets popped first,
        # so the stack never holds more than O(log n) entries
        if lt - lo > hi - gt:
            stack += [(lo, lt - 1), (gt + 1, hi)]
        else:
            stack += [(gt + 1, hi), (lo, lt - 1)]


# ------------------------------------------------------------
# 3. Counting sort: for integers in a small range
# ------------------------------------------------------------
def counting_sort(a: List[int], lo: int, hi: int) -> List[int]:
    """Every value in a is between lo and hi (inclusive).

    Count how often each value appears, then write the values back from smallest to largest.
    """
    count = [0] * (hi - lo + 1)
    for x in a:
        count[x - lo] += 1
    out = []
    for offset, c in enumerate(count):
        out.extend([lo + offset] * c)
    return out


# ------------------------------------------------------------
# 4. Sorting by several keys: key= and functools.cmp_to_key
# ------------------------------------------------------------
def by_score_desc_then_name(records: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
    """(name, score) pairs: highest score first; on a tie, names in alphabetical order."""
    # For bigger numbers first, negate them in the key. Tuples compare field by field, from the left
    return sorted(records, key=lambda r: (-r[1], r[0]))


def by_name_desc_then_score(records: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
    """Names from Z to A; on a tie, scores from low to high.

    You can't negate a string, so sort twice instead. This works because sorting is stable.
    """
    out = sorted(records, key=lambda r: r[1])         # sort by the secondary key first
    out.sort(key=lambda r: r[0], reverse=True)       # then by the main key; reverse=True is still stable
    return out


def largest_concatenation(nums: List[int]) -> str:
    """Join non-negative integers into the biggest possible number: [3, 30, 34] becomes "34330"."""
    def compare(x: str, y: str) -> int:
        # A negative result means x goes first: check whether "x then y" or "y then x" is bigger
        if x + y == y + x:
            return 0
        return -1 if x + y > y + x else 1

    result = "".join(sorted(map(str, nums), key=cmp_to_key(compare)))
    return "0" if result.startswith("0") else result   # if everything is 0, keep a single 0


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
def _self_test() -> None:
    assert merge_sort([]) == [] and counting_sort([], 0, 5) == [] and count_inversions([]) == 0
    scores = [("bo", 90), ("al", 85), ("cy", 90)]
    assert by_score_desc_then_name(scores) == [("bo", 90), ("cy", 90), ("al", 85)]
    assert by_name_desc_then_score([("a", 2), ("b", 9), ("a", 1)]) == [("b", 9), ("a", 1), ("a", 2)]
    assert largest_concatenation([3, 30, 34, 5, 9]) == "9534330"
    assert largest_concatenation([0, 0]) == "0"
    assert count_inversions([2, 4, 1, 3, 5]) == 3 and count_inversions([5, 4, 3, 2, 1]) == 10

    rng = random.Random(912)
    for _ in range(400):
        n = rng.randint(0, 60)
        a = [rng.randint(-5, 5) for _ in range(n)]          # a small range on purpose: lots of duplicates
        assert merge_sort(a) == sorted(a)
        b = a[:]
        quick_sort(b)
        assert b == sorted(a)
        assert counting_sort(a, -5, 5) == sorted(a)
        brute = sum(1 for i in range(n) for j in range(i + 1, n) if a[i] > a[j])
        assert count_inversions(a) == brute
        # Stability: sort by the first field only. Among equal keys, the second field
        # (the original position) must stay in increasing order
        pairs = [(x, i) for i, x in enumerate(a)]
        assert merge_sort(pairs, key=lambda p: p[0]) == sorted(pairs, key=lambda p: p[0])
        records = [(rng.choice("abc"), rng.randint(0, 3)) for _ in range(rng.randint(0, 8))]
        want = sorted(records, key=lambda r: (r[0], -r[1]), reverse=True)
        assert by_name_desc_then_score(records) == want

    big = list(range(20000, 0, -1)) + [7] * 20000           # sorted backward, plus lots of duplicates
    quick_sort(big)
    assert big == sorted(big)


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
