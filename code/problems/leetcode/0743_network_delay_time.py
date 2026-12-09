"""
LeetCode 743. Network Delay Time
題目連結：https://leetcode.com/problems/network-delay-time/
用到的演算法：Dijkstra 最短路徑
網站教學：https://algorithm.sectools.tw/graph/dijkstra/

題目在問什麼（用我們自己的話）：
    有 n 個節點（編號 1 到 n），以及一些「從 u 傳到 v 要花 w 的時間」的單向連線。
    從節點 k 發出訊號，最少要多久，所有節點才都會收到？只要有任何節點收不到，就回傳 -1。

解題想法：
    每個節點最早收到訊號的時間，就是從 k 到它的最短路徑長度；所有節點都收到的時間，就是其中最大的那一個。
    傳遞時間都不是負數，所以可以用 Dijkstra：每次從優先佇列取出「目前最近、還沒確定」的節點，
    它的距離就不會再變短了，接著用它去鬆弛（relax）每一條往外的連線。
    同一個節點可能被放進優先佇列好幾次；取出時如果它已經確定過了，就直接跳過那筆過期的紀錄。
    最後只要還有節點的距離是無限大，就代表訊號傳不到它。

時間複雜度：O((V + E) log V)，V 是節點數、E 是連線數；空間複雜度：O(V + E)
"""
import heapq
from typing import List


class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        # 鄰接串列：graph[u] 裡放著 (v, w)，代表從 u 傳到 v 要花 w 的時間（節點編號從 1 開始）
        graph = [[] for _ in range(n + 1)]
        for u, v, w in times:
            graph[u].append((v, w))

        INF = float("inf")
        dist = [INF] * (n + 1)          # dist[v]：目前知道從 k 傳到 v 最快要多久
        done = [False] * (n + 1)        # done[v]：v 的最短距離是不是已經確定了
        dist[k] = 0
        heap = [(0, k)]                 # 優先佇列，每次都能取出距離最小的節點
        while heap:
            d, u = heapq.heappop(heap)
            if done[u]:
                continue                # 過期的紀錄：u 早就確定了
            done[u] = True
            for v, w in graph[u]:
                if d + w < dist[v]:     # 鬆弛：經過 u 再到 v 比較快的話，就更新
                    dist[v] = d + w
                    heapq.heappush(heap, (dist[v], v))

        longest = max(dist[1:])         # 最晚收到訊號的那個節點
        return longest if longest != INF else -1


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(times: List[List[int]], n: int, k: int) -> int:
    """不用優先佇列的慢方法 Bellman-Ford：把每一條連線都鬆弛一遍，重複 n - 1 輪。"""
    INF = float("inf")
    dist = [INF] * (n + 1)
    dist[k] = 0
    for _ in range(n - 1):
        for u, v, w in times:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    longest = max(dist[1:])
    return longest if longest != INF else -1


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.networkDelayTime([], 1, 1) == 0                              # 只有自己一個節點
    assert sol.networkDelayTime([], 2, 1) == -1                             # 沒有任何連線
    assert sol.networkDelayTime([[2, 1, 5]], 2, 1) == -1                    # 連線方向相反，傳不過去
    assert sol.networkDelayTime([[1, 2, 4], [2, 3, 6]], 3, 1) == 10         # 一路傳下去
    assert sol.networkDelayTime([[1, 3, 10], [1, 2, 2], [2, 3, 3]], 3, 1) == 5   # 繞路比直達快
    assert sol.networkDelayTime([[1, 2, 7], [2, 1, 7]], 2, 2) == 7          # 有環也沒關係
    assert sol.networkDelayTime([[1, 2, 0], [2, 3, 0]], 3, 1) == 0          # 傳遞時間可以是 0
    assert sol.networkDelayTime([[1, 2, 1], [1, 3, 9], [2, 3, 1], [3, 4, 2]], 4, 1) == 4

    # 2. 隨機測試：和 Bellman-Ford 比對
    rng = random.Random(743)
    for _ in range(400):
        n = rng.randint(1, 8)
        pairs = [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]
        chosen = rng.sample(pairs, rng.randint(0, len(pairs)))
        times = [[u, v, rng.randint(0, 10)] for u, v in chosen]
        k = rng.randint(1, n)
        assert sol.networkDelayTime(times, n, k) == _brute_force(times, n, k), (times, n, k)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
