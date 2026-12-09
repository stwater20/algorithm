"""
LeetCode 34. Find First and Last Position of Element in Sorted Array
題目連結：https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/
用到的演算法：二分搜尋（lower_bound / upper_bound）
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    陣列由小到大排好，但可能有重複的數字。請找出 target 第一次和最後一次出現的位置，
    找不到就回傳 [-1, -1]，而且希望只花 O(log n) 的時間。

解題想法：
    「先找到一個，再往兩邊慢慢走」在全部都一樣時會變成 O(n)，所以改用二分搜尋直接找兩條分界線：
    lower_bound 找第一個「大於或等於 target」的位置，upper_bound 找第一個「大於 target」的位置。
    兩個函式都在找「第一個符合條件的位置」，用半開區間 [lo, hi)：lo 左邊的都不符合，hi 和它右邊的都符合，
    lo 和 hi 相遇的地方就是分界線。
    如果 lower_bound 指到的不是 target，代表 target 不存在；否則答案就是 [lower_bound, upper_bound - 1]。

時間複雜度：O(log n)；空間複雜度：O(1)
"""
from typing import List


class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        first = self._lower_bound(nums, target)
        if first == len(nums) or nums[first] != target:
            return [-1, -1]                 # target 根本不在陣列裡
        last = self._upper_bound(nums, target) - 1
        return [first, last]

    def _lower_bound(self, nums: List[int], target: int) -> int:
        """回傳第一個「大於或等於 target」的位置；如果全部都比 target 小，回傳 len(nums)。"""
        lo, hi = 0, len(nums)               # 半開區間 [lo, hi)，答案也可能是 len(nums)
        while lo < hi:
            mid = lo + (hi - lo) // 2
            if nums[mid] < target:
                lo = mid + 1                # mid 不符合條件，答案一定在它右邊
            else:
                hi = mid                    # mid 符合條件，它可能就是答案，所以把它留在範圍的邊上
        return lo

    def _upper_bound(self, nums: List[int], target: int) -> int:
        """回傳第一個「大於 target」的位置；如果沒有任何數字大於 target，回傳 len(nums)。"""
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = lo + (hi - lo) // 2
            if nums[mid] <= target:         # 和 lower_bound 唯一的差別：等於 target 也算「還不夠大」
                lo = mid + 1
            else:
                hi = mid
        return lo


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import bisect
import random


def _brute_force(nums: List[int], target: int) -> List[int]:
    """最直接的做法：把所有等於 target 的位置找出來，取第一個和最後一個。"""
    positions = [i for i, x in enumerate(nums) if x == target]
    if not positions:
        return [-1, -1]
    return [positions[0], positions[-1]]


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.searchRange([], 3) == [-1, -1]                   # 空陣列
    assert sol.searchRange([6], 6) == [0, 0]                    # 只有一個數字，找得到
    assert sol.searchRange([6], 5) == [-1, -1]                  # 只有一個數字，找不到
    assert sol.searchRange([3, 3, 3, 3, 3], 3) == [0, 4]        # 全部都是 target
    nums = [1, 2, 2, 2, 5, 9, 9]
    assert sol.searchRange(nums, 2) == [1, 3]                   # 中間的一段
    assert sol.searchRange(nums, 1) == [0, 0]                   # 最前面，只出現一次
    assert sol.searchRange(nums, 9) == [5, 6]                   # 最後面的一段
    assert sol.searchRange(nums, 4) == [-1, -1]                 # 夾在中間但不存在
    assert sol.searchRange(nums, 0) == [-1, -1]                 # 比全部都小
    assert sol.searchRange(nums, 10) == [-1, -1]                # 比全部都大

    # 2. 隨機測試：數字範圍很小，所以會有很多重複
    rng = random.Random(34)
    for _ in range(300):
        nums = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 30)))
        for target in range(-1, 11):
            assert sol.searchRange(nums, target) == _brute_force(nums, target), (nums, target)
            # 兩個小幫手也和 Python 內建的 bisect 比對一下
            assert sol._lower_bound(nums, target) == bisect.bisect_left(nums, target)
            assert sol._upper_bound(nums, target) == bisect.bisect_right(nums, target)

    # 3. 很長而且全部一樣的陣列：一樣只需要 O(log n)
    assert sol.searchRange([7] * 100000, 7) == [0, 99999]

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
