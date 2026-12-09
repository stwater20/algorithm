"""
LeetCode 797. All Paths From Source to Target
題目連結：https://leetcode.com/problems/all-paths-from-source-to-target/
用到的演算法：深度優先搜尋（DFS）＋回溯、有向無環圖
網站教學：https://algorithm.sectools.tw/graph/elementary/

題目在問什麼（用我們自己的話）：
    給你一張有向無環圖（DAG），點的編號是 0 到 n − 1，graph[i] 列出 i 的箭頭指向哪些點。
    請列出所有從 0 走到 n − 1 的路徑，順序不限。

解題想法：
    從 0 開始做 DFS，一邊走一邊把經過的點記在 path 裡；走到 n − 1 就把目前的 path 複製一份存起來。
    從某個點回頭時，把它從 path 拿掉（回溯），才能換另一條岔路繼續試。
    和一般的 DFS 不一樣的地方是：這裡「不」標記走過的點。因為我們要的是所有的路徑，
    同一個點可以出現在很多條不同的路徑裡。之所以不會無窮迴圈，是因為圖裡沒有環——
    網站上說過，DFS 遇不到回邊就代表沒有環，每一條路一定會走到盡頭。

時間複雜度：O(2^n × n)。路徑的數量最多大約是 2^(n−2) 條（每個中間的點都可以選擇經過或不經過），
    每條路徑複製一次要 O(n)；題目的 n 很小（最多 15），所以沒問題。空間複雜度：遞迴深度 O(n)，加上輸出本身。
"""
import random
from functools import lru_cache
from typing import List


class Solution:
    def allPathsSourceTarget(self, graph: List[List[int]]) -> List[List[int]]:
        target = len(graph) - 1
        paths, path = [], [0]

        def visit(u):
            if u == target:
                paths.append(path[:])           # 存一份副本
                return
            for v in graph[u]:
                path.append(v)
                visit(v)
                path.pop()                      # 回溯：換下一條岔路

        visit(0)
        return paths


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(graph: List[List[int]]) -> List[List[int]]:
    """另一種寫法：paths_from(u) = 從 u 到終點的所有路徑，由後往前組合出來。"""
    target = len(graph) - 1

    @lru_cache(maxsize=None)
    def paths_from(u):
        if u == target:
            return ((u,),)
        return tuple((u,) + rest for v in graph[u] for rest in paths_from(v))

    return [list(p) for p in paths_from(0)]


def _random_dag(rng, n):
    """只畫「小編號 → 大編號」的箭頭，一定沒有環。"""
    return [sorted(rng.sample(range(i + 1, n), rng.randint(0, n - 1 - i))) for i in range(n)]


def _tests():
    sol = Solution()

    def same(a, b):
        return sorted(map(tuple, a)) == sorted(map(tuple, b))

    # 1. 手挑的情況
    assert same(sol.allPathsSourceTarget([[1, 2], [3], [3], []]), [[0, 1, 3], [0, 2, 3]])
    assert same(sol.allPathsSourceTarget([[1], []]), [[0, 1]])
    assert same(sol.allPathsSourceTarget([[], []]), [])                     # 到不了終點
    assert same(sol.allPathsSourceTarget([[1, 2, 3], [2, 3], [3], []]),
                [[0, 1, 2, 3], [0, 1, 3], [0, 2, 3], [0, 3]])
    assert same(sol.allPathsSourceTarget([[2], [3], [], []]), [])           # 走進死路

    # 2. 隨機測試：和由後往前組合的寫法比對
    rng = random.Random(797)
    for _ in range(1000):
        graph = _random_dag(rng, rng.randint(2, 9))
        assert same(sol.allPathsSourceTarget(graph), _brute_force(graph)), graph

    # 3. 最多的情況：15 個點，每個點都指向所有編號比它大的點，一共 2^13 條路徑
    full = [list(range(i + 1, 15)) for i in range(15)]
    assert len(sol.allPathsSourceTarget(full)) == 2 ** 13

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
