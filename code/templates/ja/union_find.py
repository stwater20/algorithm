"""
素集合データ構造（Union-Find、disjoint set union, DSU）とクラスカル法による最小全域木のテンプレート
サイトの解説記事：https://algorithm.sectools.tw/ja/advanced-ds/disjoint-sets/
                  https://algorithm.sectools.tw/ja/graph/minimum-spanning-trees/

どんなときに使うか：
    「a と b がそれぞれ属するグループを 1 つにまとめる」と「a と b は同じグループか」の 2 つを、
    何度もくり返すとき。たとえば、辺を加えながら連結かどうかを問い合わせる、無向グラフに閉路があるかを
    判定する、クラスカル法で最小全域木を作る、あるいは「同じ人のアカウント」「同じ友だちの輪」のような
    同値関係でひとまとめにする、といった場面です。

計算量（時間 / 空間）：
    DSU(n)                 O(n)          O(n)
    find / union / same    O(α(n))       O(1)        償却。α(n) はとてもゆっくり増え、実際には 4 を超えません
    kruskal                O(E log E)    O(V + E)    時間のほとんどは辺のソートにかかります

使い方：dsu = DSU(5); dsu.union(0, 1); dsu.same(0, 1)   # True
"""
from typing import List, Tuple


# ------------------------------------------------------------
# 1. DSU：経路圧縮（ループ版の find）＋サイズによる併合
# ------------------------------------------------------------
class DSU:
    """各グループを 1 本の木で表し、木の根がそのグループの「代表」です。"""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))    # はじめはどの頂点も自分だけのグループで、自分自身が代表です
        self.size = [1] * n             # size[r]：r が代表のグループの頂点数（意味があるのは代表の値だけ）
        self.count = n                  # いまグループが全部でいくつあるか

    def find(self, x: int) -> int:
        """x が属するグループの代表を探します。

        まず根までのぼり、それから途中の頂点をすべて根に直接つなぎ直します（経路圧縮）。
        """
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while x != root:                # 2 周目：途中をつなぎ直しておけば、次からは 1 歩で済みます
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: int, b: int) -> bool:
        """a と b が属するグループを併合します。

        もともと同じグループなら False を返します（クラスカル法では、その辺が閉路を作ることを意味します）。
        """
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra             # ra のほうが大きいグループになるようにします
        self.parent[rb] = ra            # 小さいほうを大きいほうの下につなげば、木が高くなりすぎません
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True

    def same(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def group_size(self, x: int) -> int:
        return self.size[self.find(x)]


# ------------------------------------------------------------
# 2. よくある使い方：無向グラフに閉路があるか
# ------------------------------------------------------------
def has_cycle(n: int, edges: List[Tuple[int, int]]) -> bool:
    """辺を 1 本ずつ加えていきます。ある辺の両端がすでに連結なら、それを加えると閉路ができます。"""
    dsu = DSU(n)
    return any(not dsu.union(u, v) for u, v in edges)


# ------------------------------------------------------------
# 3. クラスカル法による最小全域木
# ------------------------------------------------------------
def kruskal(n: int, edges: List[Tuple[int, int, int]]) -> Tuple[int, List[Tuple[int, int, int]]]:
    """edges は (u, v, w) のリストです。(重みの合計, 選んだ辺) を返します。

    選んだ辺が n - 1 本より少なければグラフは連結ではなく、得られるのは連結成分ごとの最小全域木（全域森）です。
    """
    dsu = DSU(n)
    total = 0
    chosen = []
    for u, v, w in sorted(edges, key=lambda e: e[2]):   # 軽い辺から重い辺へ、1 本ずつ検討します
        if dsu.union(u, v):         # 両端がまだ連結でないときだけ選びます（連結なら閉路ができてしまいます）
            total += w
            chosen.append((u, v, w))
            if len(chosen) == n - 1:
                break               # 辺が n - 1 本そろったので、木の完成です
    return total, chosen


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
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
    # ランダムな併合：「各頂点がグループ番号を直接覚え、併合のたびに全部書き換える」遅いやり方と照らし合わせます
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

    # クラスカル法：n - 1 本の辺の組み合わせをすべて試して、本当の最小全域木を求めます
    for _ in range(200):
        n = rng.randint(1, 6)
        pairs = list(itertools.combinations(range(n), 2))
        chosen_pairs = rng.sample(pairs, rng.randint(0, len(pairs)))
        edges = [(u, v, rng.randint(1, 9)) for u, v in chosen_pairs]
        total, chosen = kruskal(n, edges)
        trees = [sum(e[2] for e in combo) for combo in itertools.combinations(edges, n - 1)
                 if not has_cycle(n, [(u, v) for u, v, _ in combo])]
        if trees:                   # グラフが連結：最小全域木の重みが一致すること
            assert len(chosen) == n - 1 and total == min(trees)
        else:                       # グラフが連結でない：選んだ辺の数 = n - 連結成分の数
            dsu = DSU(n)
            for u, v, _ in edges:
                dsu.union(u, v)
            assert len(chosen) == n - dsu.count
            assert not has_cycle(n, [(u, v) for u, v, _ in chosen])


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
