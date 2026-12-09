"""
LeetCode 875. Koko Eating Bananas
題目連結：https://leetcode.com/problems/koko-eating-bananas/
用到的演算法：二分搜尋（對答案做二分搜尋）
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    有好幾堆香蕉。Koko 每小時挑一堆來吃，最多吃 k 根；如果那一堆不到 k 根，吃完那一堆這個小時就結束了。
    她想在 h 小時內把香蕉全部吃完，請問每小時的 k 最小可以是多少？

解題想法：
    這次不是在陣列裡找數字，而是在「可能的速度 1、2、3……」裡找答案。
    速度越快，需要的時間只會越少，所以「來得及嗎？」的答案會是：某個速度以前都不行，從它開始都可以。
    這正是網站教學最後提到的單調性質，可以用二分搜尋找出第一個「來得及」的速度。
    速度最小是 1，最大不需要超過最大的那一堆，因為再快也是一小時只吃一堆。
    給定速度 k，吃完一堆 p 根需要 ⌈p / k⌉ 小時，把每一堆加起來，就知道來不來得及。

時間複雜度：O(n log m)，n 是堆數、m 是最大那一堆的根數；空間複雜度：O(1)
"""
from typing import List


class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        lo, hi = 1, max(piles)      # 答案一定在 [lo, hi] 裡；速度 max(piles) 一小時吃一堆，一定來得及
        while lo < hi:
            mid = lo + (hi - lo) // 2
            if self._hours_needed(piles, mid) <= h:
                hi = mid            # mid 來得及：答案可能就是 mid，也可能更小
            else:
                lo = mid + 1        # mid 來不及：比 mid 慢的速度更來不及
        return lo

    def _hours_needed(self, piles: List[int], speed: int) -> int:
        """用這個速度把全部的香蕉吃完，一共需要幾個小時。"""
        # (p + speed - 1) // speed 是「p 除以 speed、無條件進位」的整數寫法，不會有小數誤差
        return sum((p + speed - 1) // speed for p in piles)


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import math
import random


def _brute_force(piles: List[int], h: int) -> int:
    """最直接的做法：速度從 1 開始一個一個試，第一個來得及的就是答案。"""
    speed = 1
    while sum(math.ceil(p / speed) for p in piles) > h:
        speed += 1
    return speed


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.minEatingSpeed([1], 1) == 1
    assert sol.minEatingSpeed([10], 1) == 10        # 只有 1 小時：一小時就得吃完整堆
    assert sol.minEatingSpeed([10], 3) == 4         # 每小時 4 根：4 + 4 + 2，剛好 3 小時
    assert sol.minEatingSpeed([10], 10) == 1
    assert sol.minEatingSpeed([10], 1000) == 1      # 時間非常充裕，速度 1 就夠了
    assert sol.minEatingSpeed([6, 6, 6], 3) == 6    # 小時數等於堆數：速度至少要是最大的一堆
    assert sol.minEatingSpeed([6, 6, 6], 6) == 3
    assert sol.minEatingSpeed([6, 6, 6], 5) == 6    # 多出 2 小時也沒用：速度 5 還是要 6 小時
    assert sol.minEatingSpeed([10 ** 9], 2) == 5 * 10 ** 8
    assert sol.minEatingSpeed([10 ** 9] * 3, 10 ** 9) == 4
    assert _brute_force([10 ** 9] * 3, 10 ** 9) == 4

    # 2. 隨機測試：和一個一個試的方法比對
    rng = random.Random(875)
    for _ in range(500):
        piles = [rng.randint(1, 30) for _ in range(rng.randint(1, 8))]
        h = rng.randint(len(piles), len(piles) + 40)
        assert sol.minEatingSpeed(piles, h) == _brute_force(piles, h), (piles, h)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
