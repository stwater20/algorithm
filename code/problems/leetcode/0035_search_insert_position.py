"""
LeetCode 35. Search Insert Position
題目連結：https://leetcode.com/problems/search-insert-position/
用到的演算法：二分搜尋
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    在一個由小到大排好、沒有重複數字的陣列裡找 target：找到就回傳它的位置；
    找不到的話，就回傳「把 target 插進去之後陣列仍然排好」的那個位置。

解題想法：
    程式和一般的二分搜尋（704 題）幾乎一模一樣，差別只在找不到時要回傳什麼。
    搜尋的過程中，一直有兩件事成立：lo 左邊的數字都比 target 小，hi 右邊的數字都比 target 大。
    迴圈結束時 lo = hi + 1，這兩塊範圍剛好接在一起、中間沒有空隙，
    所以 lo 正是第一個比 target 大的位置，也就是 target 該插進去的地方（可能是 len(nums)，代表放在最後面）。

時間複雜度：O(log n)；空間複雜度：O(1)
"""
from typing import List


class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = lo + (hi - lo) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1        # 維持「lo 左邊都比 target 小」
            else:
                hi = mid - 1        # 維持「hi 右邊都比 target 大」
        # 沒找到：lo 左邊都比 target 小，lo 和它右邊都比 target 大，所以 target 該放在 lo
        return lo


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import bisect
import random


def _brute_force(nums: List[int], target: int) -> int:
    """最直接的做法：從頭找第一個「大於或等於 target」的位置，都沒有就是放在最後面。"""
    for i, x in enumerate(nums):
        if x >= target:
            return i
    return len(nums)


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.searchInsert([], 3) == 0             # 空陣列：放在位置 0
    assert sol.searchInsert([10], 9) == 0           # 比唯一的數字小：放在最前面
    assert sol.searchInsert([10], 10) == 0          # 找得到
    assert sol.searchInsert([10], 11) == 1          # 比唯一的數字大：放在最後面
    nums = [-6, -2, 4, 9, 15]
    assert sol.searchInsert(nums, -100) == 0        # 比全部都小
    assert sol.searchInsert(nums, 100) == 5         # 比全部都大，答案是 len(nums)
    assert sol.searchInsert(nums, 0) == 2           # 夾在 -2 和 4 之間
    assert sol.searchInsert(nums, 9) == 3           # 找得到
    assert sol.searchInsert(nums, 14) == 4          # 夾在最後兩個數字之間

    # 2. 隨機測試：和暴力解、Python 內建的 bisect_left 比對
    rng = random.Random(35)
    for _ in range(300):
        nums = sorted(rng.sample(range(-60, 60), rng.randint(0, 25)))
        for target in range(-62, 62):
            expected = _brute_force(nums, target)
            assert expected == bisect.bisect_left(nums, target)
            assert sol.searchInsert(nums, target) == expected, (nums, target)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
