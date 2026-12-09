"""
LeetCode 435. Non-overlapping Intervals
題目連結：https://leetcode.com/problems/non-overlapping-intervals/
用到的演算法：貪婪演算法（活動選擇：依照結束時間排序，每次留下最早結束的）
網站教學：https://algorithm.sectools.tw/techniques/greedy/

題目在問什麼（用我們自己的話）：
    給你一些區間，最少要拿掉幾個，剩下的區間才會兩兩不重疊？兩個區間只有端點碰在一起，不算重疊。

解題想法：
    「拿掉的越少」就是「留下的越多」，所以這題等於問：最多能留下幾個互不重疊的區間？
    這正是活動選擇問題。依照結束時間由早到晚排序，從頭掃過去，只要這個區間的開始不早於上一個留下的區間的結束，
    就把它留下來。為什麼挑最早結束的不會吃虧？任何一組最好的答案，都可以把它的第一個區間換成「結束最早的那一個」：
    換上去的區間結束得更早，不會和後面的區間撞在一起，留下的數量也沒有變少。換完之後，剩下的部分又是同一種問題，
    所以每一步都這樣選，最後留下的數量就是最多的。答案是「全部的個數 − 留下的個數」。

時間複雜度：O(n log n)（排序）；空間複雜度：O(n)（排序用的空間）
"""
from typing import List


class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        kept = 0
        last_end = float("-inf")                        # 上一個留下的區間在哪裡結束
        for start, end in sorted(intervals, key=lambda iv: iv[1]):
            if start >= last_end:                       # 和已經留下的都不衝突
                kept += 1
                last_end = end
        return len(intervals) - kept


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(intervals: List[List[int]]) -> int:
    """試遍所有「要留下哪些」的組合，找出最多能留下幾個互不重疊的區間。"""
    n, best = len(intervals), 0
    for mask in range(1 << n):
        pick = sorted(intervals[i] for i in range(n) if mask >> i & 1)
        if all(pick[k][1] <= pick[k + 1][0] for k in range(len(pick) - 1)):
            best = max(best, len(pick))
    return n - best


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.eraseOverlapIntervals([[0, 4]]) == 0
    assert sol.eraseOverlapIntervals([[0, 4], [4, 8], [8, 9]]) == 0       # 端點相接不算重疊
    assert sol.eraseOverlapIntervals([[0, 10], [1, 3], [3, 5], [6, 9]]) == 1   # 拿掉長長的 [0, 10]
    assert sol.eraseOverlapIntervals([[5, 6], [5, 6], [5, 6]]) == 2       # 一模一樣的只能留一個
    assert sol.eraseOverlapIntervals([[-6, -2], [-4, 1], [-1, 0]]) == 1   # 負數也可以
    assert sol.eraseOverlapIntervals([[0, 5], [4, 7], [6, 11]]) == 1      # 留下 [0, 5] 和 [6, 11]

    # 2. 隨機測試：和暴力法比對
    import random
    rng = random.Random(435)
    for _ in range(500):
        intervals = []
        for _ in range(rng.randint(1, 10)):
            s = rng.randint(-10, 10)
            intervals.append([s, s + rng.randint(1, 6)])
        assert sol.eraseOverlapIntervals(intervals) == _brute_force(intervals), intervals

    # 3. 大資料：十萬個區間
    big = [[i, i + 2] for i in range(100000)]           # 每個都和下一個重疊，最多只能留一半
    assert sol.eraseOverlapIntervals(big) == 50000

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
