"""
LeetCode 1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance
題目連結：https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/
用到的演算法：Floyd–Warshall 全點對最短路徑
網站教學：https://algorithm.sectools.tw/graph/all-pairs-shortest-paths/

題目在問什麼（用我們自己的話）：
    有 n 個城市（編號 0 到 n - 1）和一些雙向道路 [u, v, w]，w 是正整數。
    對每個城市，數一數「最短距離不超過 distanceThreshold」的其他城市有幾個；
    回傳這個數字最小的城市，有好幾個一樣少時，回傳編號最大的那一個。

解題想法：
    每個城市都要知道它到其他所有城市的最短距離，這正是全點對最短路徑。
    城市最多只有 100 個，Floyd–Warshall 的三層迴圈大約一百萬次，很快就做完，而且程式最短。
    雙向道路就是兩條方向相反的邊；同一對城市之間有好幾條路時，留下最短的那一條。
    注意最外層的迴圈一定是中繼點 k：開放一個新的中繼點之後，整張表都要重新檢查一次。
    最後從編號小的城市往大的看，遇到「鄰居數 <= 目前最少」就換成它，平手時自然會留下編號最大的。

時間複雜度：O(n³)；空間複雜度：O(n²)
"""
from typing import List


class Solution:
    def findTheCity(self, n: int, edges: List[List[int]], distanceThreshold: int) -> int:
        INF = float("inf")
        d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
        for u, v, w in edges:           # 雙向道路：兩個方向都要填
            d[u][v] = min(d[u][v], w)
            d[v][u] = min(d[v][u], w)
        for k in range(n):              # k 一定要在最外層
            dk = d[k]
            for i in range(n):
                di, dik = d[i], d[i][k]
                if dik == INF:
                    continue            # i 到不了 k，經過 k 不會有幫助
                for j in range(n):
                    if dik + dk[j] < di[j]:
                        di[j] = dik + dk[j]
        best_city, best_count = -1, n + 1
        for i in range(n):
            count = sum(1 for j in range(n) if j != i and d[i][j] <= distanceThreshold)
            if count <= best_count:     # 用 <=：平手時，編號大的會蓋掉編號小的
                best_city, best_count = i, count
        return best_city


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(n: int, edges: List[List[int]], distanceThreshold: int) -> int:
    """從每個城市出發跑一次 Bellman–Ford（不用 Floyd–Warshall），再照題意挑城市。"""
    INF = float("inf")
    counts = []
    for s in range(n):
        dist = [INF] * n
        dist[s] = 0
        for _ in range(n - 1):
            for u, v, w in edges:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                if dist[v] + w < dist[u]:
                    dist[u] = dist[v] + w
        counts.append(sum(1 for t in range(n) if t != s and dist[t] <= distanceThreshold))
    fewest = min(counts)
    return max(i for i in range(n) if counts[i] == fewest)


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.findTheCity(2, [], 5) == 1                                        # 沒有路：平手取編號大的
    assert sol.findTheCity(3, [[0, 1, 2], [1, 2, 2]], 3) == 2                    # 中間的城市鄰居最多
    assert sol.findTheCity(3, [[0, 1, 2], [1, 2, 2]], 4) == 2                    # 大家都互通，平手取最大
    assert sol.findTheCity(4, [[0, 1, 1], [1, 2, 1], [2, 3, 5]], 2) == 3         # 3 離大家都很遠
    assert sol.findTheCity(3, [[0, 1, 9], [0, 1, 1], [1, 2, 9]], 1) == 2         # 重複的路留最短的
    assert sol.findTheCity(4, [[0, 1, 3], [1, 2, 3], [0, 3, 1], [3, 2, 1]], 2) == 1   # 繞路比直達近

    # 2. 隨機測試：和暴力解比對
    rng = random.Random(1334)
    for _ in range(300):
        n = rng.randint(2, 8)
        pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
        edges = [[u, v, rng.randint(1, 10)] for u, v in rng.sample(pairs, rng.randint(0, len(pairs)))]
        threshold = rng.randint(1, 20)
        assert sol.findTheCity(n, edges, threshold) == _brute_force(n, edges, threshold), (n, edges, threshold)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
