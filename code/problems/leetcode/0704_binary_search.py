"""
LeetCode 704. Binary Search
題目連結：https://leetcode.com/problems/binary-search/
用到的演算法：二分搜尋
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    在一個由小到大排好、沒有重複數字的陣列裡找 target，找到就回傳它的位置，找不到就回傳 -1。

解題想法：
    用 lo 和 hi 圍出「答案還有可能在的範圍」，每次看正中間的 nums[mid]。
    如果 nums[mid] 比 target 小，因為陣列是排好的，mid 和它左邊的數字全都太小，可以放心把 lo 移到 mid + 1；
    如果比 target 大，同樣的道理，把 hi 移到 mid - 1。
    每看一次，範圍就少掉一半；當 lo 跑到 hi 的右邊，範圍空了，就能確定 target 不在陣列裡。

時間複雜度：O(log n)；空間複雜度：O(1)
"""
from typing import List


class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:                     # 包含等號：lo == hi 時範圍裡還剩一個數字要檢查
            # 和 (lo + hi) // 2 的結果一樣；Python 不會溢位，但這個寫法換到其他語言也安全
            mid = lo + (hi - lo) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1                # mid 和它左邊都太小了
            else:
                hi = mid - 1                # mid 和它右邊都太大了
        return -1                           # 範圍空了，target 不在陣列裡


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


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.search([], 5) == -1                  # 空陣列
    assert sol.search([4], 4) == 0                  # 只有一個數字，而且找得到
    assert sol.search([4], 3) == -1                 # 只有一個數字，目標比較小
    assert sol.search([4], 8) == -1                 # 只有一個數字，目標比較大
    nums = [-8, -3, 0, 2, 7, 11, 20]
    assert sol.search(nums, -8) == 0                # 第一個
    assert sol.search(nums, 20) == 6                # 最後一個
    assert sol.search(nums, 2) == 3                 # 正中間
    assert sol.search(nums, 5) == -1                # 夾在兩個數字之間
    assert sol.search(nums, -100) == -1             # 比全部都小
    assert sol.search(nums, 100) == -1              # 比全部都大

    # 2. 隨機測試：和一個一個找的方法比對
    rng = random.Random(704)
    for _ in range(300):
        nums = sorted(rng.sample(range(-60, 60), rng.randint(0, 25)))
        for target in range(-62, 62):
            assert sol.search(nums, target) == _brute_force(nums, target), (nums, target)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
