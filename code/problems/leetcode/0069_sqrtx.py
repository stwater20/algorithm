"""
LeetCode 69. Sqrt(x)
題目連結：https://leetcode.com/problems/sqrtx/
用到的演算法：二分搜尋（對答案做二分搜尋）
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    給一個非負整數 x，回傳它的平方根「無條件捨去」之後的整數，也就是最大的整數 r，讓 r × r 不超過 x。
    不能直接呼叫內建的開根號或次方運算。

解題想法：
    把 r = 0, 1, 2, … 一個一個代進去問「r × r ≤ x 嗎？」，答案會是「是、是、…、是、否、否、…」：
    一旦某個 r 太大，更大的 r 只會更大。我們要找的是最後一個「是」，可以用二分搜尋。
    範圍從 [0, x] 開始（x 是 0 或 1 時，答案就是 x 本身；其他時候答案一定比 x 小）。
    因為要找「最後一個是」，符合時寫 lo = mid；為了讓範圍一定縮小，中間點取偏右的 (lo + hi + 1) // 2，
    否則只剩兩個數字時，mid 可能永遠等於 lo，迴圈就停不下來了。
    全程只用整數運算，所以就算 x 很大，也不會有浮點數的誤差。

時間複雜度：O(log x)；空間複雜度：O(1)
"""


class Solution:
    def mySqrt(self, x: int) -> int:
        lo, hi = 0, x                       # 答案一定在 [lo, hi] 裡
        while lo < hi:
            mid = (lo + hi + 1) // 2        # 偏右的中間點，lo = mid 時範圍才會縮小
            if mid * mid <= x:
                lo = mid                    # mid 符合，答案是 mid 或更大
            else:
                hi = mid - 1                # mid 太大，答案比 mid 小
        return lo


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(x: int) -> int:
    """最直接的做法：從 0 開始一個一個往上試。"""
    r = 0
    while (r + 1) * (r + 1) <= x:
        r += 1
    return r


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.mySqrt(0) == 0
    assert sol.mySqrt(1) == 1
    assert sol.mySqrt(2) == 1
    assert sol.mySqrt(3) == 1
    assert sol.mySqrt(4) == 2                       # 剛好是完全平方數
    assert sol.mySqrt(8) == 2                       # 差一點就到 9
    assert sol.mySqrt(9) == 3
    assert sol.mySqrt(2 ** 31 - 1) == 46340         # 題目允許的最大值
    assert sol.mySqrt(46340 * 46340) == 46340
    assert sol.mySqrt(46340 * 46340 - 1) == 46339

    # 2. 隨機測試：和一個一個試的方法比對
    rng = random.Random(69)
    for x in list(range(0, 2000)) + [rng.randint(0, 10 ** 7) for _ in range(300)]:
        assert sol.mySqrt(x) == _brute_force(x), x

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
