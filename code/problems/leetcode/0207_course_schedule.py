"""
LeetCode 207. Course Schedule
題目連結：https://leetcode.com/problems/course-schedule/
用到的演算法：拓撲排序（Kahn 演算法，入度 + 佇列）、有向圖找環
網站教學：https://algorithm.sectools.tw/graph/elementary/

題目在問什麼（用我們自己的話）：
    有 n 門課，編號 0 到 n − 1。另外給你一些「先修條件」[a, b]，意思是要修 a 之前必須先修完 b。
    問有沒有辦法把所有的課都修完。

解題想法：
    把每一門課當成一個點，「b 必須在 a 之前」畫成一條箭頭 b → a，就得到一張有向圖。
    能修完所有的課，等於能把所有的點排成一列、讓每條箭頭都從前面指向後面，也就是這張圖有拓撲順序；
    網站上證明過：有拓撲順序 ⇔ 圖裡沒有環。
    用 Kahn 的方法最直接：先數出每門課的入度（還有幾門先修課沒修），把入度為 0 的課放進佇列，
    每修完一門，就把它指出去的箭頭拿掉，入度降到 0 的課再放進佇列。
    最後修過的課數如果等於 n，就代表沒有環；如果有課永遠排不進去，它們一定卡在某個環上。

時間複雜度：O(V + E)，每門課進出佇列一次、每條先修條件看一次；空間複雜度：O(V + E)。
"""
import random
from collections import deque
from typing import List


class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        graph = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            graph[b].append(a)                  # 先修 b，才能修 a
            indeg[a] += 1
        queue = deque(c for c in range(numCourses) if indeg[c] == 0)
        taken = 0
        while queue:
            c = queue.popleft()
            taken += 1                          # 修完 c
            for nxt in graph[c]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:             # nxt 的先修課都修完了
                    queue.append(nxt)
        return taken == numCourses              # 有課排不進去 ⇔ 有環


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(n: int, prerequisites: List[List[int]]) -> bool:
    """用 DFS 的三種顏色找回邊：有回邊就有環。"""
    graph = [[] for _ in range(n)]
    for a, b in prerequisites:
        graph[b].append(a)
    color = [0] * n                             # 0 白、1 灰、2 黑

    def has_cycle(u):
        color[u] = 1
        for v in graph[u]:
            if color[v] == 1 or (color[v] == 0 and has_cycle(v)):
                return True
        color[u] = 2
        return False

    return not any(color[u] == 0 and has_cycle(u) for u in range(n))


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.canFinish(1, []) is True
    assert sol.canFinish(3, [[1, 0], [2, 1]]) is True               # 一條鏈
    assert sol.canFinish(2, [[0, 1], [1, 0]]) is False              # 互為先修
    assert sol.canFinish(1, [[0, 0]]) is False                      # 自己是自己的先修
    assert sol.canFinish(4, [[1, 0], [2, 0], [3, 1], [3, 2]]) is True   # 菱形
    assert sol.canFinish(5, [[1, 0], [2, 1], [3, 2], [1, 3], [4, 0]]) is False  # 環藏在中間
    assert sol.canFinish(3, [[1, 0], [1, 0]]) is True               # 重複的條件

    # 2. 隨機測試：和 DFS 找環比對
    rng = random.Random(207)
    for _ in range(2000):
        n = rng.randint(1, 8)
        pre = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 12))]
        assert sol.canFinish(n, pre) == _brute_force(n, pre), (n, pre)

    # 3. 大資料：十萬門課排成一長串，最後一條讓它首尾相接
    n = 100000
    chain = [[i + 1, i] for i in range(n - 1)]
    assert sol.canFinish(n, chain) is True
    assert sol.canFinish(n, chain + [[0, n - 1]]) is False

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
