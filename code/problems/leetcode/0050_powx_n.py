"""
LeetCode 50. Pow(x, n)
題目連結：https://leetcode.com/problems/powx-n/
用到的演算法：分治法（快速冪，反覆平方）
網站教學：https://algorithm.sectools.tw/basics/divide-and-conquer/

題目在問什麼（用我們自己的話）：
    自己實作 x 的 n 次方，x 是浮點數，n 是整數（可能是負數，絕對值可以到二十億左右），不能直接用內建的次方運算。

解題想法：
    一個一個乘要做 |n| 次，n 到二十億時太慢了。分治法的想法是「一半一半地算」：
        n 是偶數時，xⁿ = (x^(n/2))²；
        n 是奇數時，xⁿ = (x^(n//2))² · x。
    每次把 n 砍半，只要算一次 x^(n//2) 再平方，遞迴式是 T(n) = T(n/2) + O(1) = O(log n)。
    （如果寫成 x^(n/2) · x^(n/2) 呼叫兩次，就變成 T(n) = 2T(n/2) + O(1) = O(n)，白白浪費了分治的好處。）

    這裡寫成迴圈版本：把 n 寫成二進位，從最低位開始看，
    每一輪 x 自己平方一次（x、x²、x⁴、x⁸……），當這一位是 1 時，就把目前的 x 乘進答案。
    n 是負數時，先算 (1/x)^(-n)。

時間複雜度：O(log |n|)；空間複雜度：O(1)
"""
import math
import random


class Solution:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            x, n = 1 / x, -n                # x 的負 n 次方 = (1/x) 的 n 次方
        result = 1.0
        while n:
            if n & 1:                       # 二進位的這一位是 1：把目前的 x 乘進答案
                result *= x
            x *= x                          # x、x²、x⁴、x⁸……
            n >>= 1
        return result


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _recursive(x: float, n: int) -> float:
    """遞迴版的分治法，和迴圈版互相對答案。"""
    if n < 0:
        return 1 / _recursive(x, -n)
    if n == 0:
        return 1.0
    half = _recursive(x, n // 2)            # 只算一次，再平方
    return half * half * (x if n % 2 else 1)


def _brute_force(x: float, n: int) -> float:
    """一個一個乘（只用在 n 很小的時候）。"""
    result = 1.0
    for _ in range(abs(n)):
        result *= x
    return 1 / result if n < 0 else result


def _close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.myPow(2.0, 10) == 1024.0
    assert sol.myPow(2.0, 0) == 1.0                             # 任何非零的數的 0 次方是 1
    assert sol.myPow(0.0, 5) == 0.0
    assert _close(sol.myPow(2.0, -2), 0.25)                      # 負的次方
    assert _close(sol.myPow(-2.0, 3), -8.0)                      # 負的底數、奇數次方
    assert _close(sol.myPow(-2.0, 4), 16.0)
    assert _close(sol.myPow(1.0, -(2 ** 31)), 1.0)               # n 是最小的 32 位元整數
    assert _close(sol.myPow(-1.0, 2 ** 31 - 1), -1.0)
    assert _close(sol.myPow(1.00001, 123456), 1.00001 ** 123456)

    # 2. 隨機測試：和一個一個乘、遞迴版、內建次方互相對答案
    rng = random.Random(50)
    for _ in range(500):
        x = rng.uniform(-3, 3)
        n = rng.randint(-20, 20)
        if abs(x) < 1e-3:
            continue
        got = sol.myPow(x, n)
        assert _close(got, _brute_force(x, n)), (x, n)
        assert _close(got, _recursive(x, n)), (x, n)
        assert _close(got, x ** n), (x, n)

    # 3. 很大的 n：O(log n) 一下子就算完。挑一個答案落在 0.01～100 之間的 x（題目保證答案不會太大）。
    #    反覆平方會把浮點數的誤差放大到大約 n 倍，所以這裡的容許誤差放寬一些。
    for _ in range(200):
        n = rng.choice([-1, 1]) * rng.randint(10 ** 6, 2 ** 31 - 1)
        x = rng.uniform(0.01, 100) ** (1 / n)
        assert math.isclose(sol.myPow(x, n), x ** n, rel_tol=1e-5), (x, n)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
