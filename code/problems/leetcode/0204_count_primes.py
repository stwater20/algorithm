"""
LeetCode 204. Count Primes
題目連結：https://leetcode.com/problems/count-primes/
用到的演算法：埃拉托斯特尼篩法（Sieve of Eratosthenes）
網站教學：https://algorithm.sectools.tw/topics/number-theory/

題目在問什麼（用我們自己的話）：
    給你一個非負整數 n，回傳「嚴格小於 n」的質數有幾個。n 最大可以到五百萬。

解題想法：
    一個一個用試除法判斷，每個數要試到它的平方根，五百萬個數加起來太慢了。
    篩法改成「一次把整排的答案都算好」：準備一排格子代表 0 到 n − 1 是不是質數，先全部當作是；
    從 2 開始往上看，遇到還沒被劃掉的數 p，它一定是質數（比它小的質數都沒能整除它），
    接著把 p 的倍數全部劃掉。劃的時候可以從 p² 開始，因為 2p、3p、……、(p − 1)p 這些比較小的倍數，
    早就被更小的質數劃掉了；也因為這樣，p 只需要看到 √n 為止。
    Python 裡用 bytearray 存格子，並用切片 is_prime[p*p::p] 一次劃掉一整串，比一個一個設定快很多。

時間複雜度：O(n log log n)；空間複雜度：O(n)（每個格子一個位元組）
"""
import math
import random


class Solution:
    def countPrimes(self, n: int) -> int:
        if n < 3:
            return 0                                    # 小於 2 的數裡沒有質數
        is_prime = bytearray([1]) * n                   # is_prime[k] == 1 代表 k 目前看起來是質數
        is_prime[0] = is_prime[1] = 0
        for p in range(2, math.isqrt(n - 1) + 1):
            if is_prime[p]:
                # p 是質數：從 p² 開始，每隔 p 格劃掉一個
                is_prime[p * p::p] = bytes(len(range(p * p, n, p)))
        return sum(is_prime)


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(n: int) -> int:
    """一個一個用試除法判斷。"""
    return sum(1 for k in range(2, n) if all(k % d for d in range(2, math.isqrt(k) + 1)))


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.countPrimes(0) == 0
    assert sol.countPrimes(1) == 0
    assert sol.countPrimes(2) == 0          # 「小於 2」，所以 2 本身不算
    assert sol.countPrimes(3) == 1          # 只有 2
    assert sol.countPrimes(20) == 8         # 2 3 5 7 11 13 17 19
    assert sol.countPrimes(30) == 10
    assert sol.countPrimes(49) == 15        # 49 = 7² 不算在內
    assert sol.countPrimes(50) == 15

    # 2. 隨機測試：和試除法比對
    rng = random.Random(204)
    for _ in range(200):
        n = rng.randint(0, 3000)
        assert sol.countPrimes(n) == _brute_force(n), n

    # 3. 題目最大的範圍：五百萬也只要一下子
    assert sol.countPrimes(5_000_000) == 348513

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
