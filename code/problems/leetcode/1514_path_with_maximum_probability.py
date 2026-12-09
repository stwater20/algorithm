"""
LeetCode 1514. Path with Maximum Probability
題目連結：https://leetcode.com/problems/path-with-maximum-probability/
用到的演算法：Dijkstra 最短路徑（改成找成功機率最大的路）
網站教學：https://algorithm.sectools.tw/graph/dijkstra/

題目在問什麼（用我們自己的話）：
    一張無向圖上，每條邊都有一個「成功通過」的機率，一條路的成功機率是沿路每條邊的機率相乘。
    從 start_node 走到 end_node，請回傳成功機率最大的那條路的機率；走不到就回傳 0。

解題想法：
    這是把 Dijkstra 反過來用：不是找總長度最小的路，而是找機率乘積最大的路。
    機率都在 0 到 1 之間，路上每多一條邊，乘起來的機率只會變小或不變，
    就像一般的路每多一段只會變長一樣，所以「目前機率最大的點，之後不可能再被改得更大」，Dijkstra 的道理依然成立。
    Python 的 heapq 每次取出最小值，我們把機率加上負號再放進去，就能每次先取出機率最大的點。
    第一次取出終點時就是答案；優先佇列空了都還沒遇到終點，就代表走不到。

時間複雜度：O((V + E) log V)，V 是節點數、E 是邊數；空間複雜度：O(V + E)
"""
import heapq
from typing import List


class Solution:
    def maxProbability(self, n: int, edges: List[List[int]], succProb: List[float], start_node: int, end_node: int) -> float:
        # 無向圖：每條邊兩個方向都要加進鄰接串列
        graph = [[] for _ in range(n)]
        for (u, v), p in zip(edges, succProb):
            graph[u].append((v, p))
            graph[v].append((u, p))

        best = [0.0] * n                # best[v]：目前知道走到 v 的最大成功機率
        done = [False] * n              # done[v]：v 的答案是不是已經確定了
        best[start_node] = 1.0          # 待在起點不用經過任何邊，機率是 1
        heap = [(-1.0, start_node)]     # 存「負的機率」，最小堆積就會先取出機率最大的點
        while heap:
            neg_p, u = heapq.heappop(heap)
            if done[u]:
                continue                # 過期的紀錄，跳過
            done[u] = True
            p = -neg_p
            if u == end_node:
                return p                # 終點確定了，這就是答案
            for v, edge_p in graph[u]:
                cand = p * edge_p       # 經過 u 再走這條邊到 v 的成功機率
                if cand > best[v]:
                    best[v] = cand
                    heapq.heappush(heap, (-cand, v))
        return 0.0                      # 走不到終點


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import math
import random


def _close(a: float, b: float) -> bool:
    """浮點數相乘的順序不同，結果可能有極小的差異，所以比較時容許一點點誤差。"""
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def _brute_force(n: int, edges: List[List[int]], succProb: List[float],
                 start_node: int, end_node: int) -> float:
    """不用優先佇列的慢方法 Floyd-Warshall：算出任兩點之間的最大成功機率。
    機率都不超過 1，繞圈只會讓機率變小，所以這個方法在這裡一樣正確。"""
    best = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for (u, v), p in zip(edges, succProb):
        best[u][v] = max(best[u][v], p)
        best[v][u] = max(best[v][u], p)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if best[i][k] * best[k][j] > best[i][j]:
                    best[i][j] = best[i][k] * best[k][j]
    return best[start_node][end_node]


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    # 0 → 1 → 3 的機率是 0.9 × 0.8 = 0.72，比直接 0 → 3 的 0.5 還高
    assert _close(sol.maxProbability(4, [[0, 1], [1, 3], [0, 3], [2, 3]], [0.9, 0.8, 0.5, 0.99], 0, 3), 0.72)
    assert _close(sol.maxProbability(2, [[1, 0]], [0.3], 0, 1), 0.3)        # 無向圖：反方向也能走
    assert _close(sol.maxProbability(2, [[0, 1]], [0.0], 0, 1), 0.0)        # 機率 0 的邊等於走不過去
    assert _close(sol.maxProbability(4, [[0, 1], [2, 3]], [0.7, 0.7], 0, 3), 0.0)   # 兩塊不相連
    assert _close(sol.maxProbability(3, [[0, 1], [1, 2]], [1.0, 1.0], 0, 2), 1.0)   # 一定成功的路
    assert _close(sol.maxProbability(3, [], [], 0, 2), 0.0)                 # 完全沒有邊

    # 2. 隨機測試：和 Floyd-Warshall 比對
    rng = random.Random(1514)
    for _ in range(400):
        n = rng.randint(2, 8)
        pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
        chosen = rng.sample(pairs, rng.randint(0, len(pairs)))
        edges = [[u, v] if rng.random() < 0.5 else [v, u] for u, v in chosen]
        probs = [rng.choice((0.0, 1.0)) if rng.random() < 0.1 else rng.random() for _ in edges]
        start_node, end_node = rng.sample(range(n), 2)
        got = sol.maxProbability(n, edges, probs, start_node, end_node)
        expected = _brute_force(n, edges, probs, start_node, end_node)
        assert _close(got, expected), (n, edges, probs, start_node, end_node, got, expected)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
