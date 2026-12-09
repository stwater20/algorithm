"""
LeetCode 200. Number of Islands
題目連結：https://leetcode.com/problems/number-of-islands/
用到的演算法：廣度優先搜尋（BFS）
網站教學：https://algorithm.sectools.tw/graph/bfs/

題目在問什麼（用我們自己的話）：
    地圖上的每一格是 "1"（陸地）或 "0"（水），上下左右相連的陸地算同一座島。請數一數一共有幾座島。

解題想法：
    從左上到右下掃過每一格；每遇到一塊「還沒被發現」的陸地，就代表找到了一座新的島。
    接著從這塊陸地開始做 BFS，像水波一樣往上下左右擴散，把同一座島的陸地全部標記成「已發現」，
    之後再掃到這座島的其他格子時，因為已經標記過了，就不會重複計算。
    和網站教學一樣，我們在「放進佇列」的當下就標記，所以每一格最多只會進佇列一次。
    用佇列和迴圈代替遞迴，就算整張地圖都是陸地，也不會碰到 Python 的遞迴上限。

時間複雜度：O(R × C)，R、C 是地圖的列數和欄數；空間複雜度：O(R × C)
"""
from collections import deque
from typing import List


class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        if not grid or not grid[0]:
            return 0
        rows, cols = len(grid), len(grid[0])
        seen = [[False] * cols for _ in range(rows)]    # 另外記錄「已發現」，不改動傳進來的地圖
        islands = 0

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1" or seen[r][c]:
                    continue
                # 找到一座新島的第一塊陸地，從這裡開始 BFS，把整座島標記起來
                islands += 1
                seen[r][c] = True
                queue = deque([(r, c)])
                while queue:
                    cr, cc = queue.popleft()
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # 上下左右四個鄰居
                        nr, nc = cr + dr, cc + dc
                        if (0 <= nr < rows and 0 <= nc < cols
                                and grid[nr][nc] == "1" and not seen[nr][nc]):
                            seen[nr][nc] = True             # 放進佇列的當下就標記
                            queue.append((nr, nc))
        return islands


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _grid(lines: List[str]) -> List[List[str]]:
    """把 ["110", "011"] 這樣的字串串列，變成題目用的二維字元串列。"""
    return [list(line) for line in lines]


def _brute_force(grid: List[List[str]]) -> int:
    """很慢但很直接的做法：每塊陸地先拿一個不同的編號，
    接著不斷讓相鄰的陸地改用兩者中比較小的編號，直到沒有任何變化，最後數一數剩下幾種編號。"""
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    label = {}
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                label[(r, c)] = r * cols + c
    changed = True
    while changed:
        changed = False
        for (r, c) in label:
            for nb in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if nb in label and label[nb] < label[(r, c)]:
                    label[(r, c)] = label[nb]
                    changed = True
    return len(set(label.values()))


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.numIslands([]) == 0                              # 空地圖
    assert sol.numIslands([[]]) == 0                            # 有一列，但沒有任何格子
    assert sol.numIslands(_grid(["0"])) == 0                    # 只有水
    assert sol.numIslands(_grid(["1"])) == 1                    # 只有一塊陸地
    assert sol.numIslands(_grid(["10", "01"])) == 2             # 只有斜角相連，不算同一座島
    assert sol.numIslands(_grid(["111", "101", "111"])) == 1    # 環狀的島，中間有一個湖
    assert sol.numIslands(_grid(["1010", "0000", "1010"])) == 4
    assert sol.numIslands(_grid(["1111", "1111"])) == 1         # 全部都是陸地
    assert sol.numIslands(_grid([
        "11100",
        "00100",
        "00111",
        "10000",
    ])) == 2                                                    # 彎來彎去的一座島，加上角落一座

    # 2. 不會改動傳進來的地圖
    grid = _grid(["110", "011"])
    sol.numIslands(grid)
    assert grid == _grid(["110", "011"])

    # 3. 隨機測試：和很慢但很直接的方法比對
    rng = random.Random(200)
    for _ in range(300):
        rows, cols = rng.randint(1, 8), rng.randint(1, 8)
        p = rng.uniform(0.2, 0.8)       # 每一格是陸地的機率
        grid = [["1" if rng.random() < p else "0" for _ in range(cols)] for _ in range(rows)]
        assert sol.numIslands(grid) == _brute_force(grid), grid

    # 4. 很大的地圖：整張都是陸地（遞迴寫法在這裡很容易超過遞迴上限），以及西洋棋盤的花紋
    assert sol.numIslands([["1"] * 300 for _ in range(300)]) == 1
    board = [["1" if (r + c) % 2 == 0 else "0" for c in range(60)] for r in range(60)]
    assert sol.numIslands(board) == 60 * 60 // 2

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
