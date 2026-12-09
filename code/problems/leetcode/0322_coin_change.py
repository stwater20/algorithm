"""
LeetCode 322. Coin Change
題目連結：https://leetcode.com/problems/coin-change/
用到的演算法：動態規劃（由下而上填表：湊出每個金額最少要幾枚硬幣）
網站教學：https://algorithm.sectools.tw/techniques/dynamic-programming/

題目在問什麼（用我們自己的話）：
    給你幾種硬幣的面額（每一種都可以用無限多枚）和一個金額，最少要幾枚硬幣才能剛好湊出這個金額？
    怎麼樣都湊不出來的話，回傳 -1。

解題想法：
    直覺的「每次拿最大的硬幣」在某些面額下會出錯：面額是 1、3、4 時，湊 6 元會拿成 4 + 1 + 1（三枚），
    其實 3 + 3 只要兩枚。所以我們不猜，而是把每個金額的答案都算出來。
    need[a] 表示湊出金額 a 最少要幾枚。想一想「最後放進去的那一枚」：如果它的面額是 c，
    前面就必須先湊出 a - c，所以 need[a] = min(need[a - c] + 1)，對所有不超過 a 的面額取最小值。
    need[0] = 0（什麼都不用放），金額由小到大填，需要的 need[a - c] 一定已經算好了。
    湊不出來的金額先記成「無限大」，最後如果 need[amount] 還是無限大，就回傳 -1。

時間複雜度：O(amount × 面額的種類數)；空間複雜度：O(amount)
"""
from typing import List


class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        INF = amount + 1                     # 任何湊得出來的答案都不會超過 amount 枚，所以 amount + 1 可以當作「無限大」
        need = [0] + [INF] * amount          # need[a]：湊出金額 a 最少要幾枚
        for a in range(1, amount + 1):
            for c in coins:
                if c <= a and need[a - c] + 1 < need[a]:
                    need[a] = need[a - c] + 1    # 最後一枚放 c，前面湊出 a - c
        return -1 if need[amount] == INF else need[amount]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(coins: List[int], amount: int) -> int:
    """一層一層往外試：第 k 層是「用 k 枚硬幣能湊出的所有金額」（也就是廣度優先搜尋）。"""
    reach, k = {0}, 0
    while reach:
        if amount in reach:
            return k
        reach = {s + c for s in reach for c in coins if s + c <= amount}
        k += 1
    return -1


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.coinChange([1, 5, 10, 50], 68) == 6          # 台灣硬幣：50 + 10 + 5 + 1 + 1 + 1
    assert sol.coinChange([1, 3, 4], 6) == 2                # 貪婪會拿 4 + 1 + 1，正解是 3 + 3
    assert sol.coinChange([4, 6], 9) == -1                  # 兩種都是偶數，湊不出奇數
    assert sol.coinChange([3], 0) == 0                      # 金額 0：一枚都不用
    assert sol.coinChange([7], 7) == 1
    assert sol.coinChange([2, 5], 3) == -1
    assert sol.coinChange([2, 5], 11) == 4                  # 5 + 2 + 2 + 2
    assert sol.coinChange([9, 6, 5, 1], 11) == 2            # 6 + 5

    # 2. 隨機測試：和暴力法比對
    import random
    rng = random.Random(322)
    for _ in range(500):
        coins = rng.sample(range(1, 20), rng.randint(1, 5))
        amount = rng.randint(0, 60)
        assert sol.coinChange(coins, amount) == _brute_force(coins, amount), (coins, amount)

    # 3. 比較大的金額也要很快
    assert sol.coinChange([1, 5, 10, 50], 10000) == 200

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
