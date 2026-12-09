"""
LeetCode 1091. Shortest Path in Binary Matrix
題目連結：https://leetcode.com/problems/shortest-path-in-binary-matrix/
用到的演算法：廣度優先搜尋（BFS，8 個方向）
網站教學：https://algorithm.sectools.tw/graph/bfs/

題目在問什麼（用我們自己的話）：
    在 n × n 的方格裡，0 可以走、1 是牆。從左上角走到右下角，每一步可以走到周圍 8 格中的任何一格。
    最短的路一共會經過幾個格子（起點和終點都算）？走不到就回傳 -1。

解題想法：
    每走一步的代價都一樣，這正是 BFS 最擅長的情況：佇列先進先出，格子被取出的順序一定是由近到遠，
    所以第一次從佇列取出終點時，記下來的距離就是最短距離。
    和網站上的迷宮相比，唯一的不同是鄰居從上下左右 4 格，變成包含斜角的 8 格。
    題目數的是「經過幾格」，所以起點自己就算 1；如果起點或終點本身是牆，就直接回傳 -1。

時間複雜度：O(n²)；空間複雜度：O(n²)
"""
from collections import deque
from typing import List


class Solution:
    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:
        n = len(grid)
        if n == 0 or grid[0][0] != 0 or grid[n - 1][n - 1] != 0:
            return -1                       # 起點或終點是牆，一步都走不了

        # 周圍 8 個方向：上下左右，再加上 4 個斜角
        directions = (
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1), (0, 1),
            (1, -1), (1, 0), (1, 1),
        )

        # dist[r][c]：從起點走到 (r, c) 最少經過幾格；0 代表還沒被發現
        dist = [[0] * n for _ in range(n)]
        dist[0][0] = 1
        queue = deque([(0, 0)])
        while queue:
            r, c = queue.popleft()
            if r == n - 1 and c == n - 1:
                return dist[r][c]           # 第一次取出終點，這就是最短距離
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if (0 <= nr < n and 0 <= nc < n
                        and grid[nr][nc] == 0 and dist[nr][nc] == 0):
                    dist[nr][nc] = dist[r][c] + 1   # 放進佇列的當下就記下距離，也等於標記為已發現
                    queue.append((nr, nc))
        return -1                           # 佇列空了還沒走到終點，代表走不到


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(grid: List[List[int]]) -> int:
    """不用佇列的慢方法（類似 Bellman-Ford）：不斷檢查每一格，
    如果能從某個鄰居多走一步得到更短的距離就更新，直到整張表都不再變化。"""
    n = len(grid)
    if grid[0][0] != 0 or grid[n - 1][n - 1] != 0:
        return -1
    INF = float("inf")
    dist = [[INF] * n for _ in range(n)]
    dist[0][0] = 1
    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(n):
                if dist[r][c] == INF:
                    continue
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if (0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0
                                and dist[r][c] + 1 < dist[nr][nc]):
                            dist[nr][nc] = dist[r][c] + 1
                            changed = True
    return dist[n - 1][n - 1] if dist[n - 1][n - 1] != INF else -1


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.shortestPathBinaryMatrix([[0]]) == 1                 # 起點就是終點，經過 1 格
    assert sol.shortestPathBinaryMatrix([[1]]) == -1                # 起點就是牆
    assert sol.shortestPathBinaryMatrix([[0, 0], [0, 0]]) == 2      # 直接斜著走一步
    assert sol.shortestPathBinaryMatrix([[1, 0], [0, 0]]) == -1     # 起點是牆
    assert sol.shortestPathBinaryMatrix([[0, 0], [0, 1]]) == -1     # 終點是牆
    assert sol.shortestPathBinaryMatrix([[0, 0, 0], [0, 0, 0], [0, 0, 0]]) == 3   # 沿著對角線
    assert sol.shortestPathBinaryMatrix([[0, 1, 1], [1, 1, 1], [1, 1, 0]]) == -1  # 被牆擋住
    # 必須繞來繞去的蛇形路線：往下、斜上、往上、斜下、再往下
    snake = [
        [0, 1, 0, 0, 0],
        [0, 1, 0, 1, 0],
        [0, 1, 0, 1, 0],
        [0, 1, 0, 1, 0],
        [0, 0, 0, 1, 0],
    ]
    assert sol.shortestPathBinaryMatrix(snake) == 13

    # 2. 隨機測試：和不用佇列的慢方法比對
    rng = random.Random(1091)
    for _ in range(400):
        n = rng.randint(1, 7)
        grid = [[0 if rng.random() < 0.7 else 1 for _ in range(n)] for _ in range(n)]
        assert sol.shortestPathBinaryMatrix(grid) == _brute_force(grid), grid

    # 3. 比較大的空地圖：沿著對角線走，經過 n 格
    assert sol.shortestPathBinaryMatrix([[0] * 200 for _ in range(200)]) == 200

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
