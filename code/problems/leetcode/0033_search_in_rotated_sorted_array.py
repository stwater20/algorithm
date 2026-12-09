"""
LeetCode 33. Search in Rotated Sorted Array
題目連結：https://leetcode.com/problems/search-in-rotated-sorted-array/
用到的演算法：二分搜尋
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    一個原本由小到大排好、數字都不重複的陣列，被從某個位置切開、前後兩段對調了（也可能完全沒動）。
    請用 O(log n) 的時間找出 target 的位置，找不到就回傳 -1。

解題想法：
    整個陣列已經不是排好的了，但從 mid 切開時，左半 [lo, mid] 和右半 [mid, hi] 至少有一邊仍然是排好的。
    怎麼知道是哪一邊？如果 nums[lo] <= nums[mid]，左半中間沒有「斷崖」，就是排好的；否則就是右半排好。
    對排好的那一半，只要看它的兩端，就能確定 target 在不在裡面：在的話往那邊找，不在就去另一半找。
    每一輪一樣丟掉一半的範圍，所以仍然是 O(log n)。

時間複雜度：O(log n)；空間複雜度：O(1)
"""
from typing import List


class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = lo + (hi - lo) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                # 左半 nums[lo..mid] 是排好的
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1            # target 落在排好的左半裡
                else:
                    lo = mid + 1            # 不在左半，那就只可能在右半
            else:
                # 右半 nums[mid..hi] 是排好的
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1            # target 落在排好的右半裡
                else:
                    hi = mid - 1            # 不在右半，那就只可能在左半
        return -1


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(nums: List[int], target: int) -> int:
    """最直接的做法：從頭到尾一個一個找。"""
    for i, x in enumerate(nums):
        if x == target:
            return i
    return -1


def _rotate(nums: List[int], r: int) -> List[int]:
    """把排好的陣列從位置 r 切開，前後兩段對調。"""
    return nums[r:] + nums[:r]


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.search([], 1) == -1                  # 空陣列
    assert sol.search([5], 5) == 0                  # 只有一個數字，找得到
    assert sol.search([5], 2) == -1                 # 只有一個數字，找不到
    assert sol.search([9, 3], 3) == 1               # 兩個數字、有旋轉
    assert sol.search([9, 3], 9) == 0
    assert sol.search([1, 2, 3, 4, 5], 4) == 3      # 完全沒有旋轉
    nums = [30, 40, 50, 10, 20]                     # 斷崖在 50 和 10 之間
    assert sol.search(nums, 30) == 0
    assert sol.search(nums, 50) == 2
    assert sol.search(nums, 10) == 3
    assert sol.search(nums, 20) == 4
    assert sol.search(nums, 35) == -1               # 夾在中間但不存在
    assert sol.search(nums, 5) == -1                # 比全部都小
    assert sol.search(nums, 60) == -1               # 比全部都大
    assert sol.search([2, 3, 4, 5, 6, 1], 1) == 5   # 最小的數字在最後面

    # 2. 隨機測試：每一種旋轉位置、每一個可能的 target 都試試看
    rng = random.Random(33)
    for _ in range(200):
        base = sorted(rng.sample(range(-50, 50), rng.randint(0, 15)))
        for r in range(max(1, len(base))):
            nums = _rotate(base, r)
            for target in range(-52, 52):
                assert sol.search(nums, target) == _brute_force(nums, target), (nums, target)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
