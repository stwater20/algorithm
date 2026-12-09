"""
LeetCode 53. Maximum Subarray
題目連結：https://leetcode.com/problems/maximum-subarray/
用到的演算法：Kadane 演算法（另附分治法 O(n log n) 的寫法對照）
網站教學：https://algorithm.sectools.tw/basics/divide-and-conquer/

題目在問什麼（用我們自己的話）：
    給一排有正有負的整數，挑出「連續、至少一個數字」的一段，讓總和最大，回傳這個最大的總和。

解題想法：
    從左到右走一趟，記住「一定要以目前這個數字結尾」的最大總和 cur。
    看到新的數字 x 時只有兩條路：接在前面那一段後面（cur + x），或是從 x 自己重新開始（x）。
    如果前面累積的 cur 是負的，背著它只會拖累，乾脆重新開始；否則就接下去。
    一路上看過最大的 cur，就是答案。每個數字只看一次，所以是 O(n)。

    分治法的想法也很值得一學：最好的那一段，要嘛完全在左半、要嘛完全在右半、要嘛跨過中間。
    跨過中間的那一種，從中間往左、往右各累加一次就能找到，所以 T(n) = 2T(n/2) + O(n) = O(n log n)。
    下面的 _divide_and_conquer 就是這個寫法，測試時拿它和 Kadane 互相對答案。

時間複雜度：O(n)；空間複雜度：O(1)
"""
import random
from typing import List


class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        cur = best = nums[0]                # 只有一個數字時，答案就是它
        for x in nums[1:]:
            cur = max(x, cur + x)           # 接下去，或是從 x 重新開始
            best = max(best, cur)           # 更新一路上看過的最佳紀錄
        return best


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(nums: List[int]) -> int:
    """最直接的做法：每一段都加加看（用累加避免 O(n³)）。"""
    best = nums[0]
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            best = max(best, s)
    return best


def _divide_and_conquer(nums: List[int], lo: int = 0, hi: int = None) -> int:
    """分治法：左半、右半、跨過中間，三者取最大。"""
    if hi is None:
        hi = len(nums) - 1
    if lo == hi:
        return nums[lo]
    mid = (lo + hi) // 2
    s, left_best = 0, float("-inf")
    for i in range(mid, lo - 1, -1):        # 從中間往左累加
        s += nums[i]
        left_best = max(left_best, s)
    s, right_best = 0, float("-inf")
    for j in range(mid + 1, hi + 1):        # 從中間往右累加
        s += nums[j]
        right_best = max(right_best, s)
    return max(_divide_and_conquer(nums, lo, mid), _divide_and_conquer(nums, mid + 1, hi), left_best + right_best)


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.maxSubArray([7]) == 7                            # 只有一個數字
    assert sol.maxSubArray([-7]) == -7                          # 只有一個負數
    assert sol.maxSubArray([-3, -1, -2]) == -1                  # 全部是負數：挑最大的那一個
    assert sol.maxSubArray([2, -4, 3, -1, 2, -3, 4, -6]) == 5   # 答案 3 - 1 + 2 - 3 + 4 跨過中間
    assert sol.maxSubArray([1, 2, 3, 4]) == 10                  # 全部是正數：整排都要
    assert sol.maxSubArray([0, 0, 0]) == 0
    assert sol.maxSubArray([5, -100, 6]) == 6                   # 中間的大負數把兩邊隔開

    # 2. 隨機測試：Kadane、分治法、暴力法三方對答案
    rng = random.Random(53)
    for _ in range(500):
        nums = [rng.randint(-30, 30) for _ in range(rng.randint(1, 40))]
        expected = _brute_force(nums)
        assert sol.maxSubArray(nums) == expected, nums
        assert _divide_and_conquer(nums) == expected, nums

    # 3. 大量資料：O(n) 的寫法一下子就完成
    big = [rng.randint(-10 ** 4, 10 ** 4) for _ in range(100000)]
    assert sol.maxSubArray(big) == _divide_and_conquer(big)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
