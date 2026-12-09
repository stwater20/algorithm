"""
LeetCode 300. Longest Increasing Subsequence
題目連結：https://leetcode.com/problems/longest-increasing-subsequence/
用到的演算法：動態規劃的想法，加上二分搜尋加速（「每種長度的結尾最小可以多小」）
網站教學：https://algorithm.sectools.tw/techniques/dynamic-programming/

題目在問什麼（用我們自己的話）：
    從一串整數裡挑出一些數字（不能改變原本的先後順序），讓它們「嚴格遞增」，最長可以挑幾個？

解題想法：
    最直接的動態規劃：best[i] 表示「以第 i 個數字結尾」的最長遞增子序列長度，
    它等於 1 + max(best[j])，其中 j 在 i 前面而且 nums[j] < nums[i]。這樣是 O(n²)，測試裡的 _brute_force 就是這個寫法。

    更快的做法換一個角度記錄：tails[k] 表示「長度為 k + 1 的遞增子序列，結尾最小可以是多少」。
    結尾越小越好，因為後面的數字比較容易接上去。tails 一定是遞增的，所以每看到一個新數字 x，
    就用二分搜尋找到 tails 裡第一個 ≥ x 的位置：
      - 找不到（x 比所有結尾都大）：x 可以接在最長的那一條後面，tails 多一格。
      - 找到了：把那個結尾換成 x，同樣長度的子序列現在有了更小的結尾。
    最後 tails 的長度就是答案。注意 tails 本身不一定是一個真正的子序列，它只是每種長度的「最佳結尾」紀錄。

時間複雜度：O(n log n)；空間複雜度：O(n)
"""
from bisect import bisect_left
from typing import List


class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        tails = []                          # tails[k]：長度 k + 1 的遞增子序列，最小的結尾
        for x in nums:
            k = bisect_left(tails, x)       # 第一個 ≥ x 的位置（用 bisect_left，相等的數字不能接成「嚴格」遞增）
            if k == len(tails):
                tails.append(x)             # x 比所有結尾都大：最長的那一條可以再長一格
            else:
                tails[k] = x                # 長度 k + 1 的子序列，找到了更小的結尾
        return len(tails)


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(nums: List[int]) -> int:
    """O(n²) 的動態規劃：best[i] 是以 nums[i] 結尾的最長遞增子序列長度。"""
    best = []
    for i, x in enumerate(nums):
        best.append(1 + max((best[j] for j in range(i) if nums[j] < x), default=0))
    return max(best, default=0)


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.lengthOfLIS([5]) == 1
    assert sol.lengthOfLIS([3, 1, 4, 1, 5, 9, 2, 6]) == 4      # 例如 1, 4, 5, 9 或 3, 4, 5, 6
    assert sol.lengthOfLIS([8, 6, 4, 2]) == 1                  # 一路往下：只能挑一個
    assert sol.lengthOfLIS([2, 4, 6, 8, 10]) == 5              # 本來就遞增
    assert sol.lengthOfLIS([4, 4, 4]) == 1                     # 一樣大不算遞增
    assert sol.lengthOfLIS([1, 3, 2, 3, 1, 4]) == 4            # 1, 2, 3, 4
    assert sol.lengthOfLIS([-3, -7, -1, -5, 0]) == 3           # 負數也可以：-3, -1, 0

    # 2. 隨機測試：和 O(n²) 的寫法比對
    import random
    rng = random.Random(300)
    for _ in range(500):
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(1, 40))]
        assert sol.lengthOfLIS(nums) == _brute_force(nums), nums

    # 3. 大資料：O(n log n) 一下子就算完
    big = list(range(0, 200000, 2)) + list(range(1, 200000, 2))
    assert sol.lengthOfLIS(big) == 100001                      # 全部的偶數，最後再接上 199999

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
