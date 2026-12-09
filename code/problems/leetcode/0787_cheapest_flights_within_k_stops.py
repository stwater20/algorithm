"""
LeetCode 787. Cheapest Flights Within K Stops
題目連結：https://leetcode.com/problems/cheapest-flights-within-k-stops/
用到的演算法：Bellman–Ford（限制輪數）
網站教學：https://algorithm.sectools.tw/graph/shortest-paths/

題目在問什麼（用我們自己的話）：
    有 n 個城市（編號 0 到 n - 1）和一些單程機票 [u, v, price]。
    從 src 飛到 dst，中途最多只能轉機 k 次（也就是最多搭 k + 1 段航班），最便宜要多少錢？做不到就回傳 -1。

解題想法：
    Bellman–Ford 有一個好性質：做完第 t 輪之後，「最多用 t 條邊」的最短路徑都已經找到了。
    「最多轉機 k 次」就是「最多 k + 1 條邊」，所以只要做 k + 1 輪，而不是 n - 1 輪。
    要小心的是：如果在同一輪裡直接修改 cost，剛更新的城市可能馬上又被拿去鬆弛下一張機票，
    一輪之內就連搭了好幾段，邊數的限制就失效了。所以每一輪都先複製一份上一輪的 cost（prev），
    鬆弛時只從 prev 出發，新的結果寫進 cost。

時間複雜度：O(k · (n + E))，E 是機票的張數（每一輪複製一次陣列、看過每張機票一次）；空間複雜度：O(n)
"""
from typing import List


class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        INF = float("inf")
        cost = [INF] * n                # cost[v]：目前知道「最多搭 t 段」飛到 v 的最低價格
        cost[src] = 0
        for _ in range(k + 1):          # 第 t 輪結束時，最多搭 t 段的答案都對了
            prev = cost[:]              # 只從上一輪的結果出發，一輪最多多搭一段
            for u, v, price in flights:
                if prev[u] + price < cost[v]:
                    cost[v] = prev[u] + price
        return -1 if cost[dst] == INF else cost[dst]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
    """把每一種「最多搭 k + 1 段」的搭法都試一遍（只適合很小的資料）。"""
    best = float("inf")

    def fly(city, spent, legs):
        nonlocal best
        if city == dst:
            best = min(best, spent)
        if legs == k + 1:
            return
        for u, v, price in flights:
            if u == city:
                fly(v, spent + price, legs + 1)

    fly(src, 0, 0)
    return -1 if best == float("inf") else best


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.findCheapestPrice(3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1) == 200   # 轉一次比直飛便宜
    assert sol.findCheapestPrice(3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0) == 500   # 不准轉機
    assert sol.findCheapestPrice(4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 9]], 0, 3, 1) == 9  # 便宜的路要轉兩次
    assert sol.findCheapestPrice(4, [[0, 1, 1], [1, 2, 1], [2, 3, 1]], 0, 3, 1) == -1          # 轉機次數不夠
    assert sol.findCheapestPrice(2, [[1, 0, 5]], 0, 1, 3) == -1                                # 方向不對
    assert sol.findCheapestPrice(4, [[0, 1, 1], [1, 2, 1], [0, 2, 5], [2, 3, 1]], 0, 3, 1) == 6  # 同一輪不能連搭
    assert sol.findCheapestPrice(3, [[0, 1, 2], [1, 0, 2], [1, 2, 3]], 0, 2, 2) == 5          # 有環也沒關係

    # 2. 隨機測試：和暴力解比對
    rng = random.Random(787)
    for _ in range(400):
        n = rng.randint(2, 6)
        pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
        chosen = rng.sample(pairs, rng.randint(0, min(12, len(pairs))))
        flights = [[u, v, rng.randint(1, 30)] for u, v in chosen]
        src, dst = rng.sample(range(n), 2)
        k = rng.randint(0, 4)
        assert sol.findCheapestPrice(n, flights, src, dst, k) == _brute_force(n, flights, src, dst, k), (n, flights, src, dst, k)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
