"""
LeetCode 994. Rotting Oranges
題目連結：https://leetcode.com/problems/rotting-oranges/
用到的演算法：多起點的廣度優先搜尋（multi-source BFS）
網站教學：https://algorithm.sectools.tw/graph/bfs/

題目在問什麼（用我們自己的話）：
    格子裡 0 是空格、1 是新鮮的橘子、2 是爛掉的橘子。每過一分鐘，爛橘子會讓上下左右相鄰的新鮮橘子也爛掉。
    最少要幾分鐘才會沒有新鮮的橘子？如果有橘子永遠不會爛，就回傳 -1。

解題想法：
    一開始就爛掉的橘子可能不只一顆，我們把它們「全部」當成起點，一起放進佇列。
    接著像水波一樣一圈一圈往外擴散：佇列裡同一圈的橘子都處理完，就代表過了一分鐘。
    因為 BFS 一定先處理距離近的，每顆新鮮橘子爛掉的時間，就是它和「最近的那顆爛橘子」之間的距離。
    擴散結束後，如果還有新鮮橘子沒被碰到，代表它被空格隔開了，答案就是 -1。

時間複雜度：O(R × C)，R、C 是格子的列數和欄數；空間複雜度：O(R × C)
"""
from collections import deque
from typing import List


class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        rows = len(grid)
        cols = len(grid[0]) if rows else 0
        state = [row[:] for row in grid]        # 複製一份來模擬，不改動傳進來的格子
        queue = deque()
        fresh = 0
        for r in range(rows):
            for c in range(cols):
                if state[r][c] == 2:
                    queue.append((r, c))        # 所有爛橘子一起當作起點
                elif state[r][c] == 1:
                    fresh += 1

        minutes = 0
        while queue and fresh > 0:
            # 佇列裡現在的橘子，就是這一分鐘會往外傳染的那一圈
            for _ in range(len(queue)):
                r, c = queue.popleft()
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and state[nr][nc] == 1:
                        state[nr][nc] = 2       # 放進佇列的當下就標記成爛的，避免重複放進去
                        fresh -= 1
                        queue.append((nr, nc))
            minutes += 1

        return minutes if fresh == 0 else -1


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(grid: List[List[int]]) -> int:
    """最直接的做法：真的一分鐘一分鐘模擬，直到沒有新鮮橘子，或是再也沒有橘子會爛掉為止。"""
    state = [row[:] for row in grid]
    rows, cols = len(state), len(state[0])
    minutes = 0
    while True:
        if not any(1 in row for row in state):
            return minutes
        to_rot = []
        for r in range(rows):
            for c in range(cols):
                if state[r][c] != 1:
                    continue
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and state[nr][nc] == 2:
                        to_rot.append((r, c))
                        break
        if not to_rot:
            return -1                   # 還有新鮮橘子，但這一分鐘沒有任何橘子爛掉
        for r, c in to_rot:
            state[r][c] = 2
        minutes += 1


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.orangesRotting([[0]]) == 0                       # 完全沒有橘子
    assert sol.orangesRotting([[2]]) == 0                       # 只有爛橘子，不用等
    assert sol.orangesRotting([[1]]) == -1                      # 只有新鮮橘子，沒有東西會讓它爛
    assert sol.orangesRotting([[2, 1, 1, 1, 1]]) == 4           # 一路傳到最右邊
    assert sol.orangesRotting([[2, 1, 1, 1, 2]]) == 2           # 兩個起點，從兩邊同時擴散
    assert sol.orangesRotting([[1, 0, 2]]) == -1                # 被空格隔開
    assert sol.orangesRotting([[2, 0], [0, 1]]) == -1           # 只有斜角相鄰，不會傳染
    assert sol.orangesRotting([[1, 1, 1], [1, 2, 1], [1, 1, 1]]) == 2   # 從正中間往外擴散

    # 2. 不會改動傳進來的格子
    grid = [[2, 1], [1, 1]]
    assert sol.orangesRotting(grid) == 2
    assert grid == [[2, 1], [1, 1]]

    # 3. 隨機測試：和一分鐘一分鐘模擬的方法比對
    rng = random.Random(994)
    for _ in range(400):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        grid = [[rng.choice((0, 1, 1, 1, 2)) for _ in range(cols)] for _ in range(rows)]
        assert sol.orangesRotting(grid) == _brute_force(grid), grid

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
