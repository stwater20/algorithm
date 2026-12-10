# %% [markdown]
# # 最小全域木（Minimum Spanning Tree）
#
# サイトの解説記事：[最小全域木](https://algorithm.sectools.tw/ja/graph/minimum-spanning-trees/)
#
# 1. 遅いけれど必ず正しい方法：全域木を全部試してみる
# 2. `kruskal` を書く：ソート＋素集合データ構造
# 3. `prim` を書く：`heapq` を使って 1 本の木を少しずつ育てる
# 4. チャレンジ：平面上の点をすべて結べるときは O(V²) のプリム法（LeetCode 1584 のタイプ）
# 5. 小さな実験：重みがすべて異なると、最小全域木は 1 つだけ

# %% [include] _check.py

# %% [markdown]
# ## 1. まずはいちばん素朴な方法で
#
# このノートブックでは、グラフの頂点は `0` から `n - 1`、辺は `(u, v, w)` のリストで表します。`u` と `v` の間に重み `w` の無向辺がある、という意味です。
#
# いちばん素直な方法は、すべての辺から `n - 1` 本を選び、それで全部の頂点がつながるか（つながれば全域木です）を調べて、その中から総重みが最小のものを選ぶことです。
# この方法は必ず正しいのですが、組み合わせの数が爆発します。30 本の辺から 9 本選ぶだけで、1400 万通り以上あります。ここでは答え合わせ専用に使います。

# %%
from itertools import combinations

INF = float("inf")


def connects_all(n, chosen):
    """chosen の辺で 0..n-1 を全部つなげるか？（簡単な素集合データ構造）"""
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    groups = n
    for u, v, _ in chosen:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            groups -= 1
    return groups == 1


def mst_weight_brute(n, edges):
    """n - 1 本の辺の組み合わせをすべて試し、最小全域木の総重みを返します。グラフが連結でなければ None を返します。"""
    best = None
    for chosen in combinations(edges, n - 1):
        if connects_all(n, chosen):
            total = sum(w for _, _, w in chosen)
            if best is None or total < best:
                best = total
    return best


# サイトの町の地図：A..H を順に 0..7 と番号づけ
towns = "ABCDEFGH"
town_edges = [(towns.index(a), towns.index(b), w) for a, b, w in [
    ("A", "B", 4), ("A", "E", 7), ("A", "F", 9), ("B", "F", 3), ("B", "C", 8), ("C", "F", 6), ("C", "D", 5),
    ("C", "G", 10), ("D", "G", 2), ("D", "H", 12), ("E", "F", 11), ("F", "G", 1), ("G", "H", 13),
]]
print("町の地図の最小全域木の総コストは", mst_weight_brute(8, town_edges))
print("総当たりで試した組み合わせは全部で", sum(1 for _ in combinations(town_edges, 7)), "通り")

# %% [markdown]
# ## 2. クラスカル法：ソート＋素集合データ構造
#
# クラスカル法では、「2 つの頂点はもう同じ組か」をすばやく答えることと、「2 つの組を 1 つにまとめる」ことが必要です。これはまさに素集合データ構造の仕事です。
# 下の `DisjointSet` は書いてあります（詳しくは第 19 章で扱います）。`find` は経路圧縮を、`union` はサイズによる併合を使っていて、どちらの操作もほぼ O(1) です。

# %% site
class DisjointSet:
    """素集合データ構造：find で代表を見つけ、union で 2 つの組をまとめる。"""

    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:          # 経路圧縮：通り道の頂点を代表に直接つなぎ直す
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:      # 小さい組を大きい組の下にぶら下げる
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True

# %% [markdown]
# `kruskal(n, edges)` を完成させてください。辺を重みの小さい順に並べて 1 本ずつ見ていき、両端が別々の組ならその辺を選んで 2 つの組をまとめ、同じ組なら（閉路ができるので）飛ばします。
# `n - 1` 本選べたら、そこで早めに切り上げてかまいません。`(総重み, 選んだ辺)` を返してください。グラフが連結でない（どう選んでも `n - 1` 本にならない）ときは `None` を返します。
#
# サイトのクラスカル法の図解の横にあるコードは、この関数です。

# %% site
def kruskal(n, edges):
    """(総重み, 選んだ辺のリスト) を返します。グラフが連結でなければ None を返します。"""
    ### BEGIN SOLUTION
    sets = DisjointSet(n)                   # 最初はどの頂点もひとりで 1 組
    chosen, total = [], 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if sets.find(u) != sets.find(v):    # 両端が別々の組
            chosen.append((u, v, w))
            total += w
            sets.union(u, v)                # 2 つの組を 1 つにまとめる
            if len(chosen) == n - 1:
                break                       # 全部つながったので、早めに切り上げる
        else:
            continue                        # 閉路ができるので飛ばす
    if len(chosen) < n - 1:
        return None                         # グラフが連結でない
    return total, chosen
    ### END SOLUTION

# %%
def kruskal_summary(n, edges):
    """kruskal を呼び出し、選んだ辺が本当に全域木になっているか、総重みも合っているかを確かめます。すべて正しければ総重みを返します。"""
    result = kruskal(n, edges)
    if result is None:
        return None
    total, chosen = result
    pool = list(edges)
    for e in chosen:
        if tuple(e) not in pool:
            return f"グラフにない辺を選んでいます：{e}"
        pool.remove(tuple(e))
    if len(chosen) != n - 1 or not connects_all(n, chosen):
        return "選んだ辺が全域木になっていません"
    if sum(w for _, _, w in chosen) != total:
        return "総重みが選んだ辺と合っていません"
    return total


def make_weighted(rng, n_max=6):
    """ランダムな重みつき無向グラフ。辺は最大 10 本（総当たりが間に合うように）、重みは 1..9 で重複することもあります。"""
    n = rng.randint(1, n_max)
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.6]
    rng.shuffle(pairs)
    return (n, [(u, v, rng.randint(1, 9)) for u, v in pairs[:10]])


check(kruskal_summary, [
    ((1, []), 0),
    ((2, []), None),                                          # 頂点 2 個で辺なし：連結でない
    ((2, [(0, 1, 5)]), 5),
    ((3, [(0, 1, 2), (1, 2, 2), (0, 2, 3)]), 4),
    ((8, town_edges), 34),
], name="kruskal")
check(kruskal_summary, random_cases(make_weighted, mst_weight_brute), name="kruskal")

# %% [markdown]
# ## 3. プリム法：1 本の木を少しずつ育てる
#
# プリム法は始点 `root` から出発し、毎回「木の中の頂点」と「木の外の頂点」の間からいちばん安い辺を選んで、新しい頂点を 1 つ木に加えます。
#
# まずはサイトの図解の横にある版を見てみましょう。各頂点に `key`（いま木につなぐとしたら最低いくらかかるか）を覚えておき、毎回木の外の頂点を全部見渡して、`key` が最小のものを取り出します。
# 1 回に O(V) 個の頂点を見渡し、それを V 回くり返すので、O(V²) です。隣接リスト `adj[u]` には `(v, w)` が入っています。

# %%
def build_adj(n, edges):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def prim_array(n, adj, root=0):
    key = [INF] * n                         # 木につなぐのに最低いくらかかるか
    parent = [None] * n
    in_tree = [False] * n
    key[root], total = 0, 0
    for _ in range(n):
        rest = [x for x in range(n) if not in_tree[x]]
        u = min(rest, key=lambda x: key[x])  # key が最小の頂点
        if key[u] == INF:
            return None                     # グラフが連結でない
        in_tree[u] = True                   # u を木につなぐ
        total += key[u]
        for v, w in adj[u]:
            if not in_tree[v] and w < key[v]:
                key[v] = w                  # もっと安いつなぎ方
                parent[v] = u
    return total, parent


total, parent = prim_array(8, build_adj(8, town_edges))
print("総コスト", total)
print("各町はどこからつながったか：", {towns[v]: towns[p] for v, p in enumerate(parent) if p is not None})

# %% [markdown]
# グラフが疎なときは、毎回すべての頂点を見渡すのはもったいないです。`heapq` を使って `prim(n, adj, root)` を完成させ、最小全域木の総重みを返してください（グラフが連結でなければ `None` を返します）。
#
# Python の `heapq` には「ある頂点の key を引き下げる」操作がありません。よく使われるのは次のやり方です。
# - もっと安いつなぎ方が見つかったら、新しい `(w, v)` をそのままヒープに入れる（古い記録は放っておく）。
# - `(w, u)` を取り出したとき、`u` がすでに木に入っていれば、それは古くなった記録なので読み飛ばす。
#
# ヒープに入る記録は最大 O(E) 件なので、計算時間は O(E log V) です。

# %% site
import heapq


def prim(n, adj, root=0):
    """adj[u] は (v, w) のリスト。最小全域木の総重みを返します。グラフが連結でなければ None を返します。"""
    ### BEGIN SOLUTION
    in_tree = [False] * n
    heap = [(0, root)]                      # (つなぐコスト, 頂点)
    total = count = 0
    while heap and count < n:
        w, u = heapq.heappop(heap)
        if in_tree[u]:
            continue                        # 古くなった記録：u はとっくに木に入っている
        in_tree[u] = True
        total += w
        count += 1
        for v, w2 in adj[u]:
            if not in_tree[v]:
                heapq.heappush(heap, (w2, v))
    return total if count == n else None
    ### END SOLUTION

# %%
check(prim, [
    ((1, [[]]), 0),
    ((2, [[], []]), None),
    ((3, build_adj(3, [(0, 1, 2), (1, 2, 2), (0, 2, 3)])), 4),
    ((8, build_adj(8, town_edges)), 34),
    ((8, build_adj(8, town_edges), 7), 34),                   # 始点を変えても総コストは同じ
])
check(prim, random_cases(lambda rng: (lambda n, e: (n, build_adj(n, e), rng.randrange(n)))(*make_weighted(rng)),
                         lambda n, adj, root: mst_weight_brute(n, [(u, v, w) for u in range(n) for v, w in adj[u] if u < v])))

# %% [markdown]
# ## 4. チャレンジ：平面上の点をすべて 2 つずつ結べるとき
#
# 平面上にいくつかの点があり、どの 2 点の間にも線を引けます。そのコストは 2 点のマンハッタン距離 |x₁ − x₂| + |y₁ − y₂| です。`min_cost_connect_points(points)` を完成させて、
# すべての点をつなぐ最小の総コストを返してください。これは LeetCode [1584. Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/) の問題です。
#
# このグラフには辺が V(V − 1) / 2 本もあり、とても密です。辺を全部作ってからソートする（クラスカル法だと O(V² log V)）よりも、
# 上の `prim_array` の考え方を使うほうがお得です。辺は作らずに、頂点を 1 つ木につなぐたびに、そこから木の外の各頂点までの距離をその場で計算して `key` を更新します。全体で O(V²) です。
#
# CPE（台湾の大学生向けプログラミング能力検定）で出題される [UVa 10034 Freckles](https://onlinejudge.org/external/100/10034.pdf) も同じタイプの問題で、距離が直線距離になっているだけです。

# %%
def min_cost_connect_points(points):
    """points は [x, y] のリスト。マンハッタン距離ですべての点をつなぐ最小の総コストを返します。"""
    ### BEGIN SOLUTION
    n = len(points)
    key = [INF] * n
    in_tree = [False] * n
    key[0] = 0
    total = 0
    for _ in range(n):
        u = -1
        for x in range(n):                  # 全体を見渡して、key が最小の木の外の頂点を探す
            if not in_tree[x] and (u == -1 or key[x] < key[u]):
                u = x
        in_tree[u] = True
        total += key[u]
        ux, uy = points[u]
        for v in range(n):                  # u を使って、木の外の各頂点の key を更新する
            if not in_tree[v]:
                d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                if d < key[v]:
                    key[v] = d
    return total
    ### END SOLUTION

# %%
def connect_brute(points):
    n = len(points)
    edges = [(i, j, abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]))
             for i in range(n) for j in range(i + 1, n)]
    return mst_weight_brute(n, edges)


check(min_cost_connect_points, [
    (([[0, 0]],), 0),
    (([[0, 0], [3, 4]],), 7),
    (([[0, 0], [2, 0], [2, 2], [0, 2]],), 6),
    (([[1, 1], [1, 1], [5, 1]],), 4),                         # 重なった点どうしの距離は 0
    (([[-3, 0], [0, 0], [3, 0], [0, 5]],), 11),
])
check(min_cost_connect_points, random_cases(
    lambda rng: ([[rng.randint(-10, 10), rng.randint(-10, 10)] for _ in range(rng.randint(1, 5))],),
    connect_brute,
))

# %% [markdown]
# 速さのテストです。O(V²) の書き方なら、800 個の点でも小さな計算がおよそ 64 万回なので、1、2 秒以内に終わるはずです。

# %%
import time

rng = random.Random(1584)
many = [[rng.randint(-10 ** 6, 10 ** 6), rng.randint(-10 ** 6, 10 ** 6)] for _ in range(800)]
try:
    start = time.perf_counter()
    answer = min_cost_connect_points(many)
    print(f"800 個の点をつなぐ最小の総コストは {answer:,}、かかった時間は {time.perf_counter() - start:.2f} 秒")
except NotImplementedError:
    print("✏️ 先に上の min_cost_connect_points を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 5. 小さな実験：最小全域木はいくつある？
#
# サイトでは「重みがすべて異なるとき、最小全域木は 1 つだけ。重みに重複があると何個もありうるが、総重みはどれも同じ」と説明しました。総当たりで数えてみましょう。

# %%
def count_msts(n, edges):
    best = mst_weight_brute(n, edges)
    return sum(1 for chosen in combinations(edges, n - 1)
               if connects_all(n, chosen) and sum(w for _, _, w in chosen) == best)


rng = random.Random(21)
for label, weights in (("重みがすべて異なる", lambda m: rng.sample(range(1, 50), m)),
                       ("重みは 1 と 2 だけ", lambda m: [rng.randint(1, 2) for _ in range(m)])):
    counts = []
    for _ in range(6):
        pairs = [(u, v) for u in range(5) for v in range(u + 1, 5)]   # 頂点 5 個の完全グラフ、辺は 10 本
        edges = [(u, v, w) for (u, v), w in zip(pairs, weights(len(pairs)))]
        counts.append(count_msts(5, edges))
    print(f"{label}：6 つのグラフの最小全域木の個数は {counts}")

# %% [markdown]
# ## 次に学ぶこと
#
# - LeetCode：[1584. Min Cost to Connect All Points の私たちの解法（コメントは繁体字中国語）](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1584_min_cost_to_connect_all_points.py)
# - CPE の問題：[UVa 10034 Freckles の私たちの解法（コメントは繁体字中国語）](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10034_freckles.py)
# - 次のノートブックは `ch22-shortest-paths.ipynb` です。1 つの始点から出発して、それぞれの場所まで最短でどれだけかかるかを求めます。
