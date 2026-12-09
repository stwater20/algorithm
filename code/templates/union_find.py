"""
並查集模板（disjoint set union, DSU）與 Kruskal 最小生成樹
相關教學：https://algorithm.sectools.tw/advanced-ds/disjoint-sets/
          https://algorithm.sectools.tw/graph/minimum-spanning-trees/

什麼時候用：
    一直反覆做兩件事：「把 a 和 b 所在的兩群合併」和「a、b 是不是同一群」。
    例如一邊加邊一邊問連通性、判斷無向圖有沒有環、Kruskal 最小生成樹，
    或是把「同一個人的帳號」「同一個朋友圈」這種等價關係歸成一組。

複雜度（時間 / 空間）：
    DSU(n)                 O(n)          O(n)
    find / union / same    O(α(n))       O(1)        攤銷；α(n) 長得非常慢，實際上不會超過 4
    kruskal                O(E log E)    O(V + E)    主要的時間花在把邊排序

用法：dsu = DSU(5); dsu.union(0, 1); dsu.same(0, 1)   # True
"""
from typing import List, Tuple


# ------------------------------------------------------------
# 1. DSU：路徑壓縮（迴圈版 find）＋依大小合併
# ------------------------------------------------------------
class DSU:
    """每一群用一棵樹表示，樹根就是這一群的「代表」。"""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))    # 一開始每個點自己一群，自己就是代表
        self.size = [1] * n             # size[r]：以 r 為代表的群有幾個點（只有代表的值有意義）
        self.count = n                  # 目前總共有幾群

    def find(self, x: int) -> int:
        """找 x 所在群的代表。先往上走到根，再把沿路的點都直接接到根上（路徑壓縮）。"""
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while x != root:                # 第二趟：沿路改接，下次再問就只要一步
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: int, b: int) -> bool:
        """合併 a、b 所在的群。本來就是同一群時回傳 False（在 Kruskal 裡代表這條邊會形成環）。"""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra             # 讓 ra 是比較大的那一群
        self.parent[rb] = ra            # 小的接到大的下面，樹才不會長得太高
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True

    def same(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def group_size(self, x: int) -> int:
        return self.size[self.find(x)]


# ------------------------------------------------------------
# 2. 常見用法：無向圖有沒有環
# ------------------------------------------------------------
def has_cycle(n: int, edges: List[Tuple[int, int]]) -> bool:
    """一條一條加邊；如果某條邊的兩端早就連通了，加上它就會形成環。"""
    dsu = DSU(n)
    return any(not dsu.union(u, v) for u, v in edges)


# ------------------------------------------------------------
# 3. Kruskal 最小生成樹
# ------------------------------------------------------------
def kruskal(n: int, edges: List[Tuple[int, int, int]]) -> Tuple[int, List[Tuple[int, int, int]]]:
    """edges 是 (u, v, w) 的串列。回傳 (總權重, 選到的邊)。

    選到的邊少於 n - 1 條，代表圖不連通，得到的是每個連通元件各自的最小生成樹（生成森林）。
    """
    dsu = DSU(n)
    total = 0
    chosen = []
    for u, v, w in sorted(edges, key=lambda e: e[2]):   # 由輕到重考慮每一條邊
        if dsu.union(u, v):         # 兩端還沒連通才選它；已經連通的話，選了會形成環
            total += w
            chosen.append((u, v, w))
            if len(chosen) == n - 1:
                break               # 已經有 n - 1 條邊，樹完成了
    return total, chosen


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import itertools
import random


def _self_test() -> None:
    dsu = DSU(5)
    assert dsu.union(0, 1) and dsu.union(3, 4) and not dsu.union(1, 0)
    assert dsu.same(0, 1) and not dsu.same(1, 3) and dsu.count == 3 and dsu.group_size(4) == 2
    assert has_cycle(3, [(0, 1), (1, 2), (2, 0)]) and not has_cycle(3, [(0, 1), (1, 2)])
    assert kruskal(4, [(0, 1, 1), (1, 2, 2), (0, 2, 2), (2, 3, 5), (1, 3, 9)])[0] == 8

    rng = random.Random(1584)
    # 隨機合併：和「每個點直接記群組編號、合併時全部改寫」的慢方法比對
    for _ in range(100):
        n = rng.randint(1, 30)
        dsu, label = DSU(n), list(range(n))
        for _ in range(60):
            a, b = rng.randrange(n), rng.randrange(n)
            assert dsu.union(a, b) == (label[a] != label[b])
            old = label[b]
            label = [label[a] if g == old else g for g in label]
            c, d = rng.randrange(n), rng.randrange(n)
            assert dsu.same(c, d) == (label[c] == label[d])
            assert dsu.count == len(set(label)) and dsu.group_size(c) == label.count(label[c])

    # Kruskal：把所有 n - 1 條邊的組合都試一遍，找出真正的最小生成樹
    for _ in range(200):
        n = rng.randint(1, 6)
        pairs = list(itertools.combinations(range(n), 2))
        chosen_pairs = rng.sample(pairs, rng.randint(0, len(pairs)))
        edges = [(u, v, rng.randint(1, 9)) for u, v in chosen_pairs]
        total, chosen = kruskal(n, edges)
        trees = [sum(e[2] for e in combo) for combo in itertools.combinations(edges, n - 1)
                 if not has_cycle(n, [(u, v) for u, v, _ in combo])]
        if trees:                   # 圖是連通的：最小生成樹的權重要一樣
            assert len(chosen) == n - 1 and total == min(trees)
        else:                       # 圖不連通：選到的邊數 = n - 連通元件數
            dsu = DSU(n)
            for u, v, _ in edges:
                dsu.union(u, v)
            assert len(chosen) == n - dsu.count
            assert not has_cycle(n, [(u, v) for u, v, _ in chosen])


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
