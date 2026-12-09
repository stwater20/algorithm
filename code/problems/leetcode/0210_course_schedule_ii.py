"""
LeetCode 210. Course Schedule II
題目連結：https://leetcode.com/problems/course-schedule-ii/
用到的演算法：拓撲排序（DFS 依結束時間由大到小排）
網站教學：https://algorithm.sectools.tw/graph/elementary/

題目在問什麼（用我們自己的話）：
    和 207 題一樣有 n 門課和一些先修條件 [a, b]（修 a 之前要先修 b），
    這次要你真的排出一個修課順序；如果不可能修完，就回傳空的 list。答案不只一種時，回傳任何一種都可以。

解題想法：
    畫成箭頭 b → a 之後，要的就是一個拓撲順序。這裡用網站上的第一種方法：DFS。
    每一門課在 DFS 裡「結束」的時候（所有要排在它後面的課都已經處理完），把它記下來；
    全部做完之後把記錄反過來，結束時間越晚的越前面，就是拓撲順序。
    DFS 時用三種顏色：碰到灰色的點代表遇到回邊，也就是有環，直接回傳空的 list。
    課程最多兩千門，鏈狀的先修條件會讓遞迴很深，所以這裡用自己的堆疊改寫成迴圈版本，
    堆疊裡放 (課程, 下一個要看的鄰居位置)，模擬遞迴「做到一半、等等回來繼續」的樣子。

時間複雜度：O(V + E)；空間複雜度：O(V + E)。
"""
import random
from itertools import permutations
from typing import List

WHITE, GRAY, BLACK = 0, 1, 2


class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        graph = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            graph[b].append(a)                  # 先修 b，才能修 a
        color = [WHITE] * numCourses
        finished = []                           # 結束的順序
        for s in range(numCourses):
            if color[s] != WHITE:
                continue
            color[s] = GRAY
            stack = [(s, 0)]                    # (課程, 下一個要看的鄰居位置)
            while stack:
                u, i = stack.pop()
                if i < len(graph[u]):
                    stack.append((u, i + 1))    # 回來時從下一個鄰居繼續
                    v = graph[u][i]
                    if color[v] == GRAY:        # 回邊：有環
                        return []
                    if color[v] == WHITE:
                        color[v] = GRAY
                        stack.append((v, 0))
                else:
                    color[u] = BLACK            # u 的鄰居都看完了
                    finished.append(u)
        return finished[::-1]                   # 結束時間由大到小


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _is_valid(n: int, prerequisites: List[List[int]], order: List[int]) -> bool:
    if sorted(order) != list(range(n)):
        return False
    pos = {c: i for i, c in enumerate(order)}
    return all(pos[b] < pos[a] for a, b in prerequisites)


def _brute_force_possible(n: int, prerequisites: List[List[int]]) -> bool:
    """把所有排列都試一遍，看有沒有一種能滿足全部的條件。"""
    return any(_is_valid(n, prerequisites, list(p)) for p in permutations(range(n)))


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.findOrder(1, []) == [0]
    assert sol.findOrder(3, [[1, 0], [2, 1]]) == [0, 1, 2]
    assert sol.findOrder(2, [[0, 1], [1, 0]]) == []
    assert sol.findOrder(1, [[0, 0]]) == []
    order = sol.findOrder(4, [[1, 0], [2, 0], [3, 1], [3, 2]])
    assert _is_valid(4, [[1, 0], [2, 0], [3, 1], [3, 2]], order)
    assert sol.findOrder(5, [[1, 0], [2, 1], [3, 2], [1, 3], [4, 0]]) == []

    # 2. 隨機測試：答案要合法；回傳空的時候，暴力法也必須找不到任何順序
    rng = random.Random(210)
    for _ in range(1500):
        n = rng.randint(1, 6)
        pre = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 8))]
        order = sol.findOrder(n, pre)
        if order:
            assert _is_valid(n, pre, order), (n, pre, order)
        else:
            assert not _brute_force_possible(n, pre), (n, pre)

    # 3. 大資料：兩千門課排成一長串（遞迴版本在這裡會太深），再加上很多額外的條件
    n = 2000
    pre = [[i + 1, i] for i in range(n - 1)] + [[rng.randrange(i + 1, n), i] for i in range(n - 1)]
    assert _is_valid(n, pre, sol.findOrder(n, pre))
    assert sol.findOrder(n, pre + [[0, n - 1]]) == []

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
