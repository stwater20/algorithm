"""
二分搜尋模板：lower_bound / upper_bound、對答案二分搜尋、浮點數二分搜尋、旋轉陣列
相關教學：https://algorithm.sectools.tw/searching/binary-search/

什麼時候用：
    1. 陣列已經排好序，要找「第一個 >= x」或「第一個 > x」的位置。
    2. 答案有單調性：判斷式 ok(x) 隨著 x 變大，一旦從 False 變成 True 就一直是 True
       （例如「每段的和限制在 x 以內，切得出來嗎？」），可以對答案二分搜尋，找第一個 True。
    整份檔案都用「左閉右開」的範圍 [lo, hi)：迴圈條件是 lo < hi，結束時答案就在 lo。

複雜度（時間 / 空間）：
    lower_bound / upper_bound    O(log n)           O(1)
    first_true                   O(log(hi - lo))    O(1)    指的是呼叫 ok 的次數
    float_search                 O(iterations)      O(1)    每做一次，範圍縮小一半
    search_rotated               O(log n)           O(1)

用法：i = lower_bound([1, 3, 3, 5], 3)   # 1
"""
import bisect
from typing import Callable, List, Optional


# ------------------------------------------------------------
# 1. lower_bound / upper_bound（左閉右開）
# ------------------------------------------------------------
def lower_bound(a: List, x, lo: int = 0, hi: Optional[int] = None) -> int:
    """在排好序的 a[lo:hi] 裡，找第一個 >= x 的位置；全部都 < x 時回傳 hi。"""
    if hi is None:
        hi = len(a)
    while lo < hi:
        mid = (lo + hi) // 2        # Python 的整數不會溢位；C/C++ 要寫 lo + (hi - lo) / 2
        if a[mid] < x:
            lo = mid + 1            # mid 太小，答案一定在它右邊
        else:
            hi = mid                # mid 有可能就是答案，所以保留它
    return lo


def upper_bound(a: List, x, lo: int = 0, hi: Optional[int] = None) -> int:
    """找第一個 > x 的位置。和 lower_bound 只差在比較時多了等號。"""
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
# 2. 標準函式庫 bisect：和上面一一對應，用 C 寫的，比較快
# ------------------------------------------------------------
#   bisect.bisect_left(a, x)    就是 lower_bound(a, x)
#   bisect.bisect_right(a, x)   就是 upper_bound(a, x)
#   bisect.insort(a, x)         把 x 插進 a 並維持排序（找位置 O(log n)，插入本身 O(n)）
#   注意：bisect 的 key= 參數要 Python 3.10 以上；舊版請先另外做一個「鍵」的串列來搜尋。
def count_between(a: List, left, right) -> int:
    """排好序的 a 裡，有幾個數落在 [left, right] 之間。"""
    return bisect.bisect_right(a, right) - bisect.bisect_left(a, left)


def index_of(a: List, x) -> int:
    """回傳 x 第一次出現的位置，沒有就回傳 -1。"""
    i = bisect.bisect_left(a, x)
    return i if i < len(a) and a[i] == x else -1


# ------------------------------------------------------------
# 3. 對答案二分搜尋：找第一個讓 ok(x) 成立的 x
# ------------------------------------------------------------
def first_true(lo: int, hi: int, ok: Callable[[int], bool]) -> int:
    """在 [lo, hi) 裡找第一個 ok(x) 為 True 的 x；都不成立時回傳 hi。ok 必須長得像 F F F T T T。"""
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_largest_part(nums: List[int], k: int) -> int:
    """範例：把非負整數陣列切成至多 k 個連續段，讓「最大的那段和」盡量小，回傳這個最小值。"""
    def ok(limit: int) -> bool:
        # 每段的和都不超過 limit 的話，從左往右能塞就塞，看最少需要幾段
        parts, total = 1, 0
        for x in nums:
            if x > limit:
                return False
            if total + x > limit:
                parts, total = parts + 1, 0
            total += x
        return parts <= k

    # limit 越大越容易切，所以 ok 是單調的；limit = sum(nums) 時一定切得出來
    return first_true(0, sum(nums) + 1, ok)


# ------------------------------------------------------------
# 4. 浮點數二分搜尋：固定做幾次，不要用 while hi - lo > eps
# ------------------------------------------------------------
def float_search(lo: float, hi: float, ok: Callable[[float], bool], iterations: int = 100) -> float:
    """回傳 ok 從 False 變 True 的分界點（近似值）。

    浮點數的精度有限，eps 設得太小時 hi - lo 可能永遠降不下去，迴圈就停不下來；
    固定做 100 次，範圍會縮小成原本的 2 的 -100 次方，早就超過 double 能表示的精度了。
    """
    for _ in range(iterations):
        mid = (lo + hi) / 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


# ------------------------------------------------------------
# 5. 旋轉過的遞增陣列，例如 [4, 5, 6, 1, 2, 3]（元素都不相同）
# ------------------------------------------------------------
def rotation_point(a: List[int]) -> int:
    """最小值的位置。它和它右邊的數都 <= a[-1]，左邊的數都 > a[-1]，正好是 F F F T T T。"""
    return first_true(0, len(a), lambda i: a[i] <= a[-1])


def search_rotated(a: List[int], target: int) -> int:
    """在旋轉過的遞增陣列裡找 target 的位置，找不到回傳 -1。"""
    if not a:
        return -1
    k = rotation_point(a)
    # a[k:] 和 a[:k] 各自都是遞增的；target <= a[-1] 的話，它只可能在右邊那一段
    lo, hi = (k, len(a)) if target <= a[-1] else (0, k)
    i = lower_bound(a, target, lo, hi)
    return i if i < hi and a[i] == target else -1


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import itertools
import random


def _self_test() -> None:
    assert lower_bound([], 5) == 0 and upper_bound([1, 3, 3, 5], 3) == 3
    assert count_between([1, 3, 3, 5, 8], 2, 5) == 3 and index_of([1, 3], 2) == -1
    assert first_true(0, 10, lambda m: m * m > 50) == 8     # 第一個平方超過 50 的整數
    assert abs(float_search(0, 2, lambda x: x * x >= 2) - 2 ** 0.5) < 1e-12
    assert search_rotated([4, 5, 6, 1, 2, 3], 6) == 2 and search_rotated([2, 1], 3) == -1

    rng = random.Random(704)
    for _ in range(500):
        a = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 15)))
        x = rng.randint(-2, 22)
        assert lower_bound(a, x) == bisect.bisect_left(a, x)
        assert upper_bound(a, x) == bisect.bisect_right(a, x)
        assert index_of(a, x) == (a.index(x) if x in a else -1)
        # 旋轉陣列：和 list.index 比對
        b = sorted(set(a))
        r = rng.randint(0, len(b))
        rotated = b[r:] + b[:r]
        assert search_rotated(rotated, x) == (rotated.index(x) if x in rotated else -1)
        # 切段問題：把所有切法都試一遍
        nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 7))]
        k = rng.randint(1, len(nums))
        brute = min(
            max(sum(nums[i:j]) for i, j in zip((0,) + cuts, cuts + (len(nums),)))
            for c in range(k) for cuts in itertools.combinations(range(1, len(nums)), c)
        )
        assert min_largest_part(nums, k) == brute
        # 浮點數：立方根
        c = rng.uniform(0, 1000)
        assert abs(float_search(0, max(1.0, c), lambda t: t ** 3 >= c) - c ** (1 / 3)) < 1e-9


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
