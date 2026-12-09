"""
LeetCode 1584. Min Cost to Connect All Points
題目連結：https://leetcode.com/problems/min-cost-to-connect-all-points/
用到的演算法：最小生成樹（稠密圖上 O(V²) 的 Prim）
網站教學：https://algorithm.sectools.tw/graph/minimum-spanning-trees/

題目在問什麼（用我們自己的話）：
    平面上有一些整數座標的點，任兩點之間都可以直接連線，成本是兩點的曼哈頓距離 |x₁ − x₂| + |y₁ − y₂|。
    要讓所有的點彼此相通（可以經過別的點），最少要花多少成本？

解題想法：
    把點當成圖上的點、任兩點之間都有一條邊，問的就是這張完全圖的最小生成樹的總權重。
    完全圖有 V(V − 1) / 2 條邊，V = 1000 時大約五十萬條。Kruskal 得先把它們全部建出來再排序，
    要 O(V² log V) 的時間和 O(V²) 的記憶體。
    網站上 Prim 的陣列版本更適合這裡：每個點記一個 key（目前接到樹上最少要多少），
    每一輪掃過所有樹外的點挑出 key 最小的接上去，再用它更新其他樹外點的 key。
    邊根本不需要存下來，需要時當場算距離就好。一共 V 輪、每輪 O(V)，正好是 O(V²)。

時間複雜度：O(V²)；空間複雜度：O(V)。
"""
import random
from typing import List


class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        INF = float("inf")
        key = [INF] * n                         # 接到樹上最少要多少
        in_tree = [False] * n
        key[0] = 0
        total = 0
        for _ in range(n):
            u = -1
            for x in range(n):                  # 找出 key 最小的樹外點
                if not in_tree[x] and (u == -1 or key[x] < key[u]):
                    u = x
            in_tree[u] = True
            total += key[u]
            ux, uy = points[u]
            for v in range(n):                  # 用 u 更新每個樹外點的 key
                if not in_tree[v]:
                    d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                    if d < key[v]:
                        key[v] = d
        return total


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(points: List[List[int]]) -> int:
    """Kruskal：建出所有的邊、排序，再用不相交集合一條一條挑。"""
    n = len(points)
    edges = sorted((abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]), i, j)
                   for i in range(n) for j in range(i + 1, n))
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    for w, i, j in edges:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
            total += w
    return total


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.minCostConnectPoints([[0, 0]]) == 0
    assert sol.minCostConnectPoints([[0, 0], [3, 4]]) == 7
    assert sol.minCostConnectPoints([[0, 0], [2, 0], [2, 2], [0, 2]]) == 6      # 正方形的三個邊
    assert sol.minCostConnectPoints([[1, 1], [1, 1], [5, 1]]) == 4              # 重疊的點
    assert sol.minCostConnectPoints([[-3, 0], [0, 0], [3, 0], [0, 5]]) == 11    # 十字形

    # 2. 隨機測試：和 Kruskal 比對
    rng = random.Random(1584)
    for _ in range(1500):
        pts = [[rng.randint(-20, 20), rng.randint(-20, 20)] for _ in range(rng.randint(1, 12))]
        assert sol.minCostConnectPoints(pts) == _brute_force(pts), pts

    # 3. 大資料：題目上限的 1000 個點
    big = [[rng.randint(-10 ** 6, 10 ** 6), rng.randint(-10 ** 6, 10 ** 6)] for _ in range(1000)]
    assert sol.minCostConnectPoints(big) == _brute_force(big)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
