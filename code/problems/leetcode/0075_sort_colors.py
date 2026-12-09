"""
LeetCode 75. Sort Colors
題目連結：https://leetcode.com/problems/sort-colors/
用到的演算法：快速排序的三向分割
網站教學：https://algorithm.sectools.tw/sorting/quick-sort/

題目在問什麼（用我們自己的話）：
    陣列裡只有 0、1、2 三種數字，分別代表三種顏色。請不要用內建的排序，
    直接在原陣列上把它們排成「全部的 0、全部的 1、全部的 2」。

解題想法：
    這就是快速排序的「分割」，只是基準點固定是 1，而且分成三群：比 1 小、等於 1、比 1 大。
    用三根指標把陣列分成四區：[0, lt) 都是 0，[lt, i) 都是 1，(gt, 結尾] 都是 2，[i, gt] 還沒看過。
    看到 0 就和 lt 交換，兩根指標一起往右；看到 2 就和 gt 交換、gt 往左，
    但 i 先不動，因為從後面換過來的數字還沒看過；看到 1 就直接往右走。
    每一步都讓「還沒看過」的區域少一格，所以從頭到尾只要走一遍就排好了。

時間複雜度：O(n)；空間複雜度：O(1)
"""
from typing import List


class Solution:
    def sortColors(self, nums: List[int]) -> None:
        lt = 0                  # nums[0 : lt]        都是 0
        i = 0                   # nums[lt : i]        都是 1
        gt = len(nums) - 1      # nums[gt + 1 :]      都是 2；nums[i : gt + 1] 還沒看過
        while i <= gt:
            if nums[i] == 0:
                # 換過來的 nums[lt] 一定是已經看過的 1（或就是自己），所以 i 也可以往右
                nums[lt], nums[i] = nums[i], nums[lt]
                lt += 1
                i += 1
            elif nums[i] == 2:
                nums[i], nums[gt] = nums[gt], nums[i]
                gt -= 1         # 從後面換過來的數字還沒看過，所以 i 先留在原地
            else:
                i += 1


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import itertools
import random


def _run(nums: List[int]) -> List[int]:
    """複製一份來排序，回傳排好之後的結果。"""
    arr = list(nums)
    result = Solution().sortColors(arr)
    assert result is None           # 直接修改原陣列，不需要回傳任何東西
    return arr


def _tests():
    # 1. 手挑的邊界情況
    cases = [
        [],                     # 空陣列
        [0],
        [1],
        [2],
        [2, 2, 2],              # 全部一樣
        [1, 0],
        [2, 1, 0],              # 完全相反
        [0, 0, 1, 1, 2, 2],     # 已經排好
        [1, 2, 0, 2, 1, 0, 1],  # 三種顏色交錯
    ]
    for nums in cases:
        assert _run(nums) == sorted(nums), nums

    # 2. 窮舉：長度 0 到 7 的所有排列組合（一共 3280 種）全部試一遍
    for length in range(8):
        for combo in itertools.product((0, 1, 2), repeat=length):
            nums = list(combo)
            assert _run(nums) == sorted(nums), nums

    # 3. 隨機的長陣列：和 sorted() 比對
    rng = random.Random(75)
    for _ in range(200):
        nums = [rng.randint(0, 2) for _ in range(rng.randint(0, 300))]
        assert _run(nums) == sorted(nums), nums

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
