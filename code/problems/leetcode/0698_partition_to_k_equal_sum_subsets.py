"""
LeetCode 698. Partition to K Equal Sum Subsets
題目連結：https://leetcode.com/problems/partition-to-k-equal-sum-subsets/
用到的演算法：位元遮罩動態規劃（bitmask DP）；子集合加總類的 NP 完備問題
網站教學：https://algorithm.sectools.tw/topics/np-completeness/

題目在問什麼（用我們自己的話）：
    給一串正整數和一個數字 k，問能不能把所有數字分成 k 組（每個數字剛好屬於一組），
    讓每一組的總和都一樣。數字最多十幾個。

解題想法：
    這是子集合加總的親戚，一般情況下是 NP 完備的，所以不要期待多項式時間的解法；
    好在數字很少，可以用 2ⁿ 個「哪些數字已經用掉」的狀態來做動態規劃。
    每組的目標是 side = total / k（不能整除就直接回答否）。
    我們一組一組地裝：fill[mask] 記錄「用掉 mask 這些數字之後，目前正在裝的那一組已經裝了多少」，
    做不到的狀態記成 -1。關鍵觀察是：只要知道 mask，前面裝滿了幾組、現在這組裝了多少就完全確定了
    （因為 mask 的總和固定，fill = mask 的總和 mod side），所以每個 mask 只需要記一個數字。
    從一個做得到的狀態出發，試著再放一個還沒用過的數字，只要不會讓這一組超過 side 就可以；
    剛好裝滿就歸零，開始下一組。最後看「全部用掉」的狀態是不是剛好裝滿（fill == 0）。

時間複雜度：O(n · 2ⁿ)；空間複雜度：O(2ⁿ)
"""
import itertools
import random
from typing import List


class Solution:
    def canPartitionKSubsets(self, nums: List[int], k: int) -> bool:
        total = sum(nums)
        if k <= 0 or total % k:
            return False                    # 總和不能被 k 整除，一定分不了
        side = total // k
        if max(nums) > side:
            return False                    # 有一個數字自己就超過一組的目標
        n = len(nums)
        fill = [-1] * (1 << n)              # -1 表示這個狀態做不到
        fill[0] = 0
        for mask in range(1 << n):
            if fill[mask] < 0:
                continue
            for i in range(n):
                nxt = mask | (1 << i)
                if nxt == mask or fill[nxt] >= 0:
                    continue                # 數字 i 已經用過，或 nxt 早就確定做得到
                if fill[mask] + nums[i] <= side:
                    fill[nxt] = (fill[mask] + nums[i]) % side   # 剛好裝滿就歸零，開始下一組
        return fill[(1 << n) - 1] == 0


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(nums: List[int], k: int) -> bool:
    """把每個數字分給 k 組中的一組，試遍 kⁿ 種分法。"""
    for owner in itertools.product(range(k), repeat=len(nums)):
        sums = [0] * k
        for x, o in zip(nums, owner):
            sums[o] += x
        if len(set(sums)) == 1:
            return True
    return False


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.canPartitionKSubsets([6, 1, 5, 2, 4, 3], 3)          # 總和 21，每組 7：6+1、5+2、4+3
    assert sol.canPartitionKSubsets([9], 1)                         # 只有一組：一定可以
    assert not sol.canPartitionKSubsets([1, 2, 3, 5], 2)            # 總和 11 是奇數
    assert not sol.canPartitionKSubsets([4, 4, 4, 3, 5], 4)         # 每組要 5，可是 4 找不到 1 來配
    assert not sol.canPartitionKSubsets([10, 1, 1, 1, 1, 1, 1], 2)  # 10 比一組的目標 8 還大
    assert sol.canPartitionKSubsets([3, 3, 3, 3], 4)                # 每個數字自成一組
    assert sol.canPartitionKSubsets([2, 2, 2, 2, 3, 3], 2)          # 2+2+3、2+2+3
    assert not sol.canPartitionKSubsets([2, 2, 2, 2, 3, 3], 3)      # 每組要 14/3，不是整數

    # 2. 隨機測試：和暴力法比對
    rng = random.Random(698)
    for _ in range(400):
        nums = [rng.randint(1, 8) for _ in range(rng.randint(1, 7))]
        k = rng.randint(1, 4)
        assert sol.canPartitionKSubsets(nums, k) == _brute_force(nums, k), (nums, k)

    # 3. 數字最多時（16 個）也要很快
    big = [rng.randint(1, 50) for _ in range(16)]
    sol.canPartitionKSubsets(big, 4)
    assert sol.canPartitionKSubsets([5] * 16, 8)
    assert sol.canPartitionKSubsets([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16], 4)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
