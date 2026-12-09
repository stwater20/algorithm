"""
LeetCode 164. Maximum Gap
題目連結：https://leetcode.com/problems/maximum-gap/
用到的演算法：桶子排序的想法 + 鴿籠原理（只記每個桶子的最小值與最大值）
網站教學：https://algorithm.sectools.tw/sorting/linear-time-sorting/

題目在問什麼（用我們自己的話）：
    給你一串非負整數，請回答：如果把它們由小到大排好，相鄰兩個數字的差距最大是多少？
    數字少於兩個時回答 0。題目希望用線性的時間和空間完成，所以不能直接排序。

解題想法：
    設最小值 lo、最大值 hi，一共 n 個數字。排好之後有 n − 1 個間隔，加起來剛好是 hi − lo，
    所以最大的間隔「至少」是平均值 (hi − lo) / (n − 1)。
    把 [lo, hi] 切成寬度 size = max(1, (hi − lo) // (n − 1)) 的桶子（size 不超過平均間隔）。
    同一個桶子裡的兩個數字，差距一定小於 size，也就小於最大間隔，不可能是答案。
    所以答案只會出現在「某個桶子的最大值」和「下一個非空桶子的最小值」之間。
    每個桶子只需要記住最小值和最大值，最後從左到右掃一遍，比較相鄰的非空桶子就好。
    這和桶子排序一樣是「先依照值分桶」，但我們連桶子裡面都不用排序。

時間複雜度：O(n)；空間複雜度：O(n)（桶子的數量不超過 n）
"""
import random
from typing import List


class Solution:
    def maximumGap(self, nums: List[int]) -> int:
        n = len(nums)
        if n < 2:
            return 0
        lo, hi = min(nums), max(nums)
        if lo == hi:
            return 0                                # 全部一樣，差距都是 0
        size = max(1, (hi - lo) // (n - 1))         # 桶子寬度不超過平均間隔
        count = (hi - lo) // size + 1               # 桶子的數量
        mins = [None] * count
        maxs = [None] * count
        for x in nums:
            b = (x - lo) // size
            if mins[b] is None or x < mins[b]:
                mins[b] = x
            if maxs[b] is None or x > maxs[b]:
                maxs[b] = x
        best, prev = 0, lo                          # prev：上一個非空桶子的最大值
        for b in range(count):
            if mins[b] is None:
                continue                            # 空桶子跳過，間隔會跨過它
            best = max(best, mins[b] - prev)
            prev = maxs[b]
        return best


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(nums: List[int]) -> int:
    """最直接的做法：排好之後看每一對相鄰的數字。"""
    s = sorted(nums)
    return max((s[i + 1] - s[i] for i in range(len(s) - 1)), default=0)


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.maximumGap([]) == 0                              # 沒有數字
    assert sol.maximumGap([8]) == 0                             # 只有一個數字
    assert sol.maximumGap([6, 6, 6]) == 0                       # 全部一樣
    assert sol.maximumGap([2, 9]) == 7                          # 兩個數字
    assert sol.maximumGap([4, 1, 10, 7]) == 3                   # 間隔都一樣：1, 4, 7, 10
    assert sol.maximumGap([1, 2, 3, 100]) == 97                 # 最大間隔跨過一大段空桶子
    assert sol.maximumGap([0, 1000000000]) == 1000000000        # 數字很大也沒問題

    # 2. 隨機測試：和「排好再比較」的做法比對
    rng = random.Random(164)
    for _ in range(1000):
        limit = rng.choice([3, 50, 10 ** 9])
        nums = [rng.randint(0, limit) for _ in range(rng.randint(0, 40))]
        assert sol.maximumGap(nums) == _brute_force(nums), nums

    # 3. 大量資料
    big = [rng.randint(0, 10 ** 9) for _ in range(100000)]
    assert sol.maximumGap(big) == _brute_force(big)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
