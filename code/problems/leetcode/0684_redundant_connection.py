"""
LeetCode 684. Redundant Connection
題目連結：https://leetcode.com/problems/redundant-connection/
用到的演算法：不相交集合（Union-Find），用來偵測「加上這條邊會不會形成環」
網站教學：https://algorithm.sectools.tw/advanced-ds/disjoint-sets/

題目在問什麼（用我們自己的話）：
    有一張 n 個點（編號 1 到 n）、n 條邊的無向圖。它原本是一棵樹，後來多加了一條邊，所以圖裡剛好有一個環。
    請找出一條邊，拿掉之後剩下的圖會變回一棵樹；如果有好幾條都可以，回傳在輸入裡最後出現的那一條。

解題想法：
    依照輸入的順序，一條一條把邊加進不相交集合。加入 (u, v) 之前，先看 u 和 v 是不是已經在同一組：
    如果是，代表它們之間早就有一條路了，這條邊會把那條路封成一個環。
    能拿掉的邊，就是環上的那幾條；而第一條「兩端早就連通」的邊，正是環上所有邊之中最晚出現的那一條，
    因為在它之前，環上的其他邊都還沒讓環封起來。所以第一次遇到這種邊就可以直接回傳。

時間複雜度：O(n α(n))，幾乎就是 O(n)；空間複雜度：O(n)
"""
import random
from typing import List


class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        n = len(edges)
        parent = list(range(n + 1))     # 點的編號從 1 開始，0 號位置空著不用
        rank = [0] * (n + 1)

        def find(x: int) -> int:
            root = x
            while parent[root] != root:
                root = parent[root]
            while parent[x] != root:                # 路徑壓縮
                parent[x], x = root, parent[x]
            return root

        for u, v in edges:
            ru, rv = find(u), find(v)
            if ru == rv:
                return [u, v]                       # 兩端早就連通：這條邊把環封起來了
            if rank[ru] < rank[rv]:                 # 按秩合併
                ru, rv = rv, ru
            parent[rv] = ru
            if rank[ru] == rank[rv]:
                rank[ru] += 1
        return []                                   # 依照題目保證，不會走到這裡


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _is_tree(n: int, edges: List[List[int]]) -> bool:
    """n 個點、n - 1 條邊，而且全部連通，就是一棵樹。"""
    if len(edges) != n - 1:
        return False
    adj = [[] for _ in range(n + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = {1}
    stack = [1]
    while stack:
        for w in adj[stack.pop()]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == n


def _brute_force(edges: List[List[int]]) -> List[int]:
    """從最後一條邊往前試：拿掉之後剩下的是一棵樹，就是答案。"""
    n = len(edges)
    for k in range(n - 1, -1, -1):
        if _is_tree(n, edges[:k] + edges[k + 1:]):
            return edges[k]
    return []


def _random_case(rng: random.Random, n: int) -> List[List[int]]:
    names = list(range(1, n + 1))
    rng.shuffle(names)
    edges = [[names[rng.randrange(k)], names[k]] for k in range(1, n)]     # 先做一棵隨機的樹
    have = {frozenset(e) for e in edges}
    while True:
        u, v = rng.sample(range(1, n + 1), 2)
        if frozenset((u, v)) not in have:
            break
    edges.append([u, v])                                                    # 再多加一條邊
    rng.shuffle(edges)
    return [e if rng.random() < 0.5 else e[::-1] for e in edges]


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.findRedundantConnection([[1, 2], [1, 3], [2, 3]]) == [2, 3]                 # 最小的環：三角形
    assert sol.findRedundantConnection([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]) == [1, 4]
    assert sol.findRedundantConnection([[3, 4], [1, 2], [2, 4], [3, 1], [5, 3]]) == [3, 1]
    assert sol.findRedundantConnection([[2, 1], [3, 1], [4, 2], [1, 4]]) == [1, 4]         # 環在中間，後面沒有別的邊
    assert sol.findRedundantConnection([[1, 3], [3, 4], [1, 5], [3, 5], [2, 3]]) == [3, 5]

    # 2. 隨機測試：和「從後面一條一條拿掉試試看」比對
    rng = random.Random(684)
    for _ in range(500):
        edges = _random_case(rng, rng.randint(3, 30))
        assert sol.findRedundantConnection(edges) == _brute_force(edges), edges

    # 3. 最大的資料量：1000 個點排成一條鏈，最後一條邊把頭尾接起來
    n = 1000
    chain = [[k, k + 1] for k in range(1, n)] + [[n, 1]]
    assert sol.findRedundantConnection(chain) == [n, 1]

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
