"""
LeetCode 1. Two Sum
題目連結：https://leetcode.com/problems/two-sum/
用到的演算法：雜湊表（Python 的 dict）
網站教學：https://algorithm.sectools.tw/data-structures/hash-tables/

題目在問什麼（用我們自己的話）：
    給你一串整數和一個目標值，找出兩個不同位置的數字，讓它們加起來剛好等於目標值，回傳這兩個位置。
    題目保證答案剛好只有一組。

解題想法：
    兩層迴圈把每一對都試一遍是 O(n²)。換個角度：從左到右看每一個數字 x 時，
    真正想問的是「前面有沒有出現過 target − x？」這是一個「查詢某個值在不在」的問題，正是雜湊表最擅長的事。
    準備一個字典，記錄「看過的數值 → 它的位置」。每看到一個新數字，先查字典裡有沒有它的另一半，
    有的話答案就出來了；沒有的話再把自己記進字典，留給後面的數字配對。
    先查再記，所以不會把同一個位置用兩次（例如 target = 6、x = 3 時，不會讓 3 和自己配）。

時間複雜度：平均 O(n)，每個數字只做一次查詢、一次記錄；空間複雜度：O(n)。
"""
import random
from typing import List


class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}                               # 看過的數值 → 它的位置
        for j, x in enumerate(nums):
            need = target - x
            if need in seen:                    # 前面出現過另一半：配對成功
                return [seen[need], j]
            seen[x] = j                         # 先查再記，避免自己和自己配
        return []                               # 題目保證一定有答案，這行只是保險


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(nums: List[int], target: int) -> List[int]:
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []


def _random_case(rng):
    """產生一組「剛好只有一個答案」的測資。"""
    while True:
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(2, 12))]
        i, j = sorted(rng.sample(range(len(nums)), 2))
        target = nums[i] + nums[j]
        pairs = [(a, b) for a in range(len(nums)) for b in range(a + 1, len(nums)) if nums[a] + nums[b] == target]
        if len(pairs) == 1:
            return nums, target


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.twoSum([2, 7, 11, 15], 9) == [0, 1]
    assert sol.twoSum([3, 2, 4], 6) == [1, 2]           # 3 不能和自己配
    assert sol.twoSum([3, 3], 6) == [0, 1]              # 兩個一樣的數字
    assert sol.twoSum([-4, 10, 1, 4], 0) == [0, 3]      # 負數
    assert sol.twoSum([0, 5, 0], 0) == [0, 2]

    # 2. 隨機測試：和兩層迴圈比對
    rng = random.Random(1)
    for _ in range(2000):
        nums, target = _random_case(rng)
        assert sol.twoSum(nums, target) == _brute_force(nums, target), (nums, target)

    # 3. 大資料：答案在最後面，O(n) 的寫法很快就完成
    big = list(range(0, 200000, 2)) + [7]
    assert sol.twoSum(big, 199998 + 7) == [99999, 100000]

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
