"""
Everyday data structures: heapq, monotonic stacks/queues, prefix sums, Fenwick trees, collections tips
Lessons: https://algorithm.sectools.tw/en/sorting/heapsort/
         https://algorithm.sectools.tw/en/data-structures/elementary/

When to use this:
    Use a heap to keep grabbing the smallest / largest item, a monotonic stack for "the first bigger
    value to my right," a monotonic queue for "the maximum of every window," and prefix sums for lots of
    range sums. If values change between range-sum queries, use a Fenwick tree.

Complexity (time / space):
    heappush / heappop           O(log n)      O(1)
    top_k_largest                O(n log k)    O(k)
    merge_k_sorted               O(N log k)    O(N)    N is the total length of all the lists
    next_greater                 O(n)          O(n)    each position is pushed and popped at most once
    sliding_window_max           O(n)          O(k)
    build_prefix / rect_sum      O(n)          O(n)    after building the table, each query is O(1)
    Fenwick add / prefix_sum     O(log n)      O(n)

Usage: fw = Fenwick(10); fw.add(3, 5); fw.range_sum(0, 4)   # 5
"""
import heapq
from collections import deque
from typing import List


# ------------------------------------------------------------
# 1. heapq: Python only has a min-heap, and heap[0] is always the smallest value
# ------------------------------------------------------------
#   heapq.heappush(heap, x)              add an item, O(log n)
#   heapq.heappop(heap)                  remove the smallest item, O(log n)
#   heapq.heapify(nums)                  turn an existing list into a heap in place, O(n)
#   heappush(heap, -x) / -heappop(heap)  max-heap: negate on the way in, negate again on the way out
#   heappush(heap, (pri, idx, item))     idx breaks ties, so item itself never gets compared
def top_k_largest(nums: List[int], k: int) -> List[int]:
    """The k largest numbers, from largest to smallest.

    Keep a min-heap of size k. Its top is the bar to beat: the k-th largest value so far.
    """
    if k <= 0:
        return []
    heap = []
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)      # pop the top and push x in one step (faster than two calls)
    return sorted(heap, reverse=True)       # you could also write heapq.nlargest(k, nums)


def merge_k_sorted(lists: List[List[int]]) -> List[int]:
    """Merge k lists that are already sorted. The heap holds (value, which list, position in that list)."""
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        val, i, j = heapq.heappop(heap)
        out.append(val)
        if j + 1 < len(lists[i]):           # refill with the next number from the same list
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out                              # if you only need the result, list(heapq.merge(*lists)) works too


# ------------------------------------------------------------
# 2. Monotonic stacks and monotonic queues
# ------------------------------------------------------------
def next_greater(nums: List[int]) -> List[int]:
    """ans[i]: where the first bigger number to the right of nums[i] sits, or -1 if there is none."""
    ans = [-1] * len(nums)
    stack = []                  # positions awaiting an answer; values never increase from bottom to top
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = i            # x is the "first bigger value to the right" they were waiting for
        stack.append(i)
    return ans


def sliding_window_max(nums: List[int], k: int) -> List[int]:
    """The maximum of every contiguous window of length k."""
    dq = deque()                # positions; values decrease front to back, so the front is the max
    out = []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()            # no bigger than x and leaves sooner, so it can never be the max again
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()        # the front position has slid out of the window
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


# ------------------------------------------------------------
# 3. Prefix sums (1D and 2D): both use half-open ranges
# ------------------------------------------------------------
def build_prefix(nums: List[int]) -> List[int]:
    """prefix[i] is the sum of the first i numbers, so the sum of nums[l:r] is prefix[r] - prefix[l]."""
    prefix = [0] * (len(nums) + 1)
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x
    return prefix


def build_prefix_2d(grid: List[List[int]]) -> List[List[int]]:
    """P[r][c] is the sum of the top-left block that is r rows tall and c columns wide."""
    rows, cols = len(grid), (len(grid[0]) if grid else 0)
    P = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            # the block above + the block to the left - the top-left corner (counted twice) + this cell
            P[r + 1][c + 1] = P[r][c + 1] + P[r + 1][c] - P[r][c] + grid[r][c]
    return P


def rect_sum(P: List[List[int]], r1: int, c1: int, r2: int, c2: int) -> int:
    """The sum of the rectangle covering rows r1 to r2-1 and columns c1 to c2-1."""
    return P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]


# ------------------------------------------------------------
# 4. Fenwick tree (binary indexed tree): add to a single position, query prefix sums
# ------------------------------------------------------------
class Fenwick:
    """Uses 0-based indexes on the outside and 1-based inside.

    Starting at 1 is what makes the i & (-i) jumps work (i & (-i) is the lowest set bit of i).
    """

    def __init__(self, n: int) -> None:
        self.n = n
        self.tree = [0] * (n + 1)

    def add(self, i: int, delta: int) -> None:
        """nums[i] += delta."""
        i += 1
        while i <= self.n:
            self.tree[i] += delta
            i += i & (-i)       # add the lowest set bit: jump to the next cell whose range covers i

    def prefix_sum(self, i: int) -> int:
        """nums[0] + ... + nums[i-1]."""
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & (-i)       # remove the lowest set bit: jump to the previous chunk
        return total

    def range_sum(self, left: int, right: int) -> int:
        """The sum of nums[left:right]."""
        return self.prefix_sum(right) - self.prefix_sum(left)


# ------------------------------------------------------------
# 5. collections cheat sheet
# ------------------------------------------------------------
#   Counter: count things
#     cnt = Counter("banana")       → a appears 3 times, n twice, b once
#     cnt.most_common(2)            → [('a', 3), ('n', 2)]
#     cnt["z"]                      → 0 (a key you've never seen returns 0 instead of raising an error)
#     Counter(s) == Counter(t)      → s and t use exactly the same letters (they are anagrams)
#   defaultdict: fills in a starting value the first time you touch a key
#     graph = defaultdict(list); graph[u].append(v)
#     freq = defaultdict(int); freq[x] += 1
#   deque: O(1) adds and removes at both ends (list.pop(0) is O(n), so a list makes a slow queue)
#     dq.append(x) / dq.appendleft(x) / dq.pop() / dq.popleft()
#     deque(maxlen=k)               → keeps only the last k items you added


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import random


def _self_test() -> None:
    assert top_k_largest([5, 1, 9, 3, 7], 3) == [9, 7, 5] and top_k_largest([1], 0) == []
    assert merge_k_sorted([[1, 4], [], [2, 3, 9]]) == [1, 2, 3, 4, 9]
    assert next_greater([2, 1, 2, 4, 3]) == [3, 2, 3, -1, -1]
    assert sliding_window_max([1, 3, -1, -3, 5, 3], 3) == [3, 3, 5, 5]
    heap = [-x for x in [3, 8, 1]]          # max-heap: negate everything
    heapq.heapify(heap)
    assert [-heapq.heappop(heap) for _ in range(3)] == [8, 3, 1]

    rng = random.Random(239)
    for _ in range(300):
        n = rng.randint(0, 20)
        nums = [rng.randint(-5, 5) for _ in range(n)]
        k = rng.randint(0, n + 1)
        assert top_k_largest(nums, k) == sorted(nums, reverse=True)[:k]
        lists = [sorted(rng.sample(range(20), rng.randint(0, 4))) for _ in range(rng.randint(0, 4))]
        assert merge_k_sorted(lists) == sorted(x for lst in lists for x in lst)
        assert next_greater(nums) == [next((j for j in range(i + 1, n) if nums[j] > nums[i]), -1)
                                      for i in range(n)]
        if 1 <= k <= n:
            assert sliding_window_max(nums, k) == [max(nums[i:i + k]) for i in range(n - k + 1)]
        # Prefix sums and the Fenwick tree: compare once, then change values at random;
        # the Fenwick tree's range sums must keep up
        prefix, fw = build_prefix(nums), Fenwick(n)
        for i, x in enumerate(nums):
            fw.add(i, x)
        left, right = sorted(rng.choices(range(n + 1), k=2))
        assert prefix[right] - prefix[left] == fw.range_sum(left, right) == sum(nums[left:right])
        for _ in range(10 if n else 0):
            i, d = rng.randrange(n), rng.randint(-3, 3)
            nums[i] += d
            fw.add(i, d)
            left, right = sorted(rng.choices(range(n + 1), k=2))
            assert fw.range_sum(left, right) == sum(nums[left:right])
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        grid = [[rng.randint(-5, 5) for _ in range(cols)] for _ in range(rows)]
        P = build_prefix_2d(grid)
        r1, c1 = rng.randint(0, rows), rng.randint(0, cols)
        r2, c2 = rng.randint(r1, rows), rng.randint(c1, cols)
        assert rect_sum(P, r1, c1, r2, c2) == sum(sum(row[c1:c2]) for row in grid[r1:r2])


if __name__ == "__main__":
    _self_test()
    print("All tests passed ✓")
