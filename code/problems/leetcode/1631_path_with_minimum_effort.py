"""
LeetCode 1631. Path With Minimum Effort
題目連結：https://leetcode.com/problems/path-with-minimum-effort/
用到的演算法：Dijkstra 最短路徑（把路徑的成本換成「沿路最大的高度差」）
網站教學：https://algorithm.sectools.tw/graph/dijkstra/

題目在問什麼（用我們自己的話）：
    heights 是一張高度地圖，要從左上角走到右下角，每一步可以往上下左右移動。
    一條路的「費力程度」是沿路相鄰兩格高度差的最大值，請找出最省力的那條路，回傳它的費力程度。

解題想法：
    把每一格看成圖上的點，相鄰兩格之間有一條邊，邊的長度就是兩格的高度差。
    和一般的最短路徑相比，唯一的不同是一條路的成本不是「加總」，而是「取最大值」。
    Dijkstra 會正確，靠的是「路越走越長，成本只會變大或不變、不會變小」；取最大值同樣有這個性質，
    所以照樣每次取出目前成本最小的格子，再用 max(目前的成本, 這一步的高度差) 去鬆弛鄰居就好。
    第一次從優先佇列取出右下角時，它的成本就確定了，也就是答案。

時間複雜度：O(R × C × log(R × C))，R、C 是地圖的列數和欄數；空間複雜度：O(R × C)
"""
import heapq
from typing import List


class Solution:
    def minimumEffortPath(self, heights: List[List[int]]) -> int:
        rows, cols = len(heights), len(heights[0])
        INF = float("inf")
        effort = [[INF] * cols for _ in range(rows)]    # effort[r][c]：目前知道走到 (r, c) 最少要多費力
        done = [[False] * cols for _ in range(rows)]    # done[r][c]：這一格的答案是不是已經確定了
        effort[0][0] = 0
        heap = [(0, 0, 0)]                              # (費力程度, 列, 欄)

        while heap:
            e, r, c = heapq.heappop(heap)
            if done[r][c]:
                continue                                # 過期的紀錄，跳過
            done[r][c] = True
            if r == rows - 1 and c == cols - 1:
                return e                                # 終點確定了，這就是答案
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and not done[nr][nc]:
                    # 走到鄰居的費力程度：「到目前為止的最大值」和「這一步的高度差」取比較大的
                    cand = max(e, abs(heights[nr][nc] - heights[r][c]))
                    if cand < effort[nr][nc]:
                        effort[nr][nc] = cand
                        heapq.heappush(heap, (cand, nr, nc))
        return effort[rows - 1][cols - 1]               # 地圖一定連通，正常情況下不會走到這一行


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _reachable(heights: List[List[int]], limit: int) -> bool:
    """只走高度差不超過 limit 的步，能不能從左上角走到右下角？（用堆疊做簡單的走訪）"""
    rows, cols = len(heights), len(heights[0])
    seen = {(0, 0)}
    stack = [(0, 0)]
    while stack:
        r, c = stack.pop()
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen
                    and abs(heights[nr][nc] - heights[r][c]) <= limit):
                seen.add((nr, nc))
                stack.append((nr, nc))
    return (rows - 1, cols - 1) in seen


def _brute_force(heights: List[List[int]]) -> int:
    """最直接的想法：答案一定是 0 或某一對相鄰格子的高度差。
    把這些候選值由小到大一個一個試，第一個「只走不超過它的步也能到終點」的值就是答案。"""
    rows, cols = len(heights), len(heights[0])
    candidates = {0}
    for r in range(rows):
        for c in range(cols):
            if r + 1 < rows:
                candidates.add(abs(heights[r][c] - heights[r + 1][c]))
            if c + 1 < cols:
                candidates.add(abs(heights[r][c] - heights[r][c + 1]))
    for limit in sorted(candidates):
        if _reachable(heights, limit):
            return limit
    raise AssertionError("不會走到這裡：最大的候選值一定走得到終點")


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.minimumEffortPath([[5]]) == 0                        # 只有一格，不用走
    assert sol.minimumEffortPath([[1, 4, 2]]) == 3                  # 只有一列，只有一條路
    assert sol.minimumEffortPath([[1], [10], [3]]) == 9             # 只有一欄
    assert sol.minimumEffortPath([[7, 7], [7, 7]]) == 0             # 全部一樣高
    assert sol.minimumEffortPath([[1, 9, 1],
                                  [1, 9, 1],
                                  [1, 1, 1]]) == 0                  # 沿著左邊和下面繞過高牆
    assert sol.minimumEffortPath([[1, 3, 5],
                                  [9, 9, 7],
                                  [9, 9, 9]]) == 2                  # 沿著上面和右邊慢慢爬
    assert sol.minimumEffortPath([[0, 100], [100, 0]]) == 100       # 怎麼走都要爬一次 100

    # 2. 隨機測試：和「一個一個試費力上限」的方法比對
    rng = random.Random(1631)
    for _ in range(300):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        heights = [[rng.randint(0, 20) for _ in range(cols)] for _ in range(rows)]
        assert sol.minimumEffortPath(heights) == _brute_force(heights), heights

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
