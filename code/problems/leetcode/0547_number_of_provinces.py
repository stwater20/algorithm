"""
LeetCode 547. Number of Provinces
題目連結：https://leetcode.com/problems/number-of-provinces/
用到的演算法：不相交集合（Union-Find，按秩合併 + 路徑壓縮）
網站教學：https://algorithm.sectools.tw/advanced-ds/disjoint-sets/

題目在問什麼（用我們自己的話）：
    有 n 座城市，用一張 n × n 的表格告訴你哪兩座城市之間有直接的道路（1 代表有、0 代表沒有，表格左右對稱）。
    彼此能夠直接或間接到達的城市算成同一個「省」，請問一共有幾個省？

解題想法：
    「省」就是圖的連通塊。一開始每座城市自己一組，總共 n 組；
    掃過表格的右上半部，每看到一條道路就把兩座城市所在的組合併，
    如果它們原本不在同一組（union 真的有合併），組數就少 1。最後剩下的組數就是答案。
    union 用「秩小的樹接到秩大的樹底下」，find 順便把路上的點都直接接到樹根，
    兩個技巧一起用，每次操作平均幾乎是常數時間。

時間複雜度：O(n² α(n))，主要花在掃過整張 n × n 的表格；空間複雜度：O(n)
"""
import random
from typing import List


class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        parent = list(range(n))     # 一開始每座城市自己一組，自己就是代表
        rank = [0] * n

        def find(x: int) -> int:
            root = x
            while parent[root] != root:
                root = parent[root]
            while parent[x] != root:            # 路徑壓縮：路上的點都直接指向樹根
                parent[x], x = root, parent[x]
            return root

        def union(a: int, b: int) -> bool:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False                    # 本來就在同一個省
            if rank[ra] < rank[rb]:             # 按秩合併：矮的樹接到高的樹底下
                ra, rb = rb, ra
            parent[rb] = ra
            if rank[ra] == rank[rb]:
                rank[ra] += 1
            return True

        provinces = n
        for i in range(n):
            for j in range(i + 1, n):           # 表格左右對稱，看右上半部就夠了
                if isConnected[i][j] and union(i, j):
                    provinces -= 1
        return provinces


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(isConnected: List[List[int]]) -> int:
    """對照用：從每一座還沒走過的城市出發，把走得到的城市都標記起來。"""
    n = len(isConnected)
    seen = [False] * n
    count = 0
    for s in range(n):
        if seen[s]:
            continue
        count += 1
        seen[s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in range(n):
                if isConnected[u][v] and not seen[v]:
                    seen[v] = True
                    stack.append(v)
    return count


def _random_matrix(rng: random.Random, n: int, density: float) -> List[List[int]]:
    m = [[0] * n for _ in range(n)]
    for i in range(n):
        m[i][i] = 1
        for j in range(i + 1, n):
            if rng.random() < density:
                m[i][j] = m[j][i] = 1
    return m


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.findCircleNum([[1]]) == 1                                    # 只有一座城市
    assert sol.findCircleNum([[1, 0], [0, 1]]) == 2                         # 兩座城市互不相連
    assert sol.findCircleNum([[1, 1], [1, 1]]) == 1
    assert sol.findCircleNum([[1, 1, 0], [1, 1, 0], [0, 0, 1]]) == 2
    assert sol.findCircleNum([[1, 0, 0, 1], [0, 1, 1, 0], [0, 1, 1, 1], [1, 0, 1, 1]]) == 1   # 間接相連也算同一省
    assert sol.findCircleNum([[1 if i == j else 0 for j in range(6)] for i in range(6)]) == 6

    # 2. 隨機測試：和直接走訪的做法比對
    rng = random.Random(547)
    for _ in range(400):
        n = rng.randint(1, 25)
        m = _random_matrix(rng, n, rng.choice([0.02, 0.08, 0.2, 0.5]))
        assert sol.findCircleNum(m) == _brute_force(m), m

    # 3. 最大的資料量：200 座城市排成一條長鏈，仍然是一個省
    n = 200
    chain = [[1 if abs(i - j) <= 1 else 0 for j in range(n)] for i in range(n)]
    assert sol.findCircleNum(chain) == 1

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
