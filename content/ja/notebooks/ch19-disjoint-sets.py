# %% [markdown]
# # 素集合データ構造（Union-Find）
#
# サイトの解説記事：[素集合データ構造](https://algorithm.sectools.tw/ja/advanced-ds/disjoint-sets/)
#
# 1. いちばん素朴なやり方：一人ひとりが自分のグループ番号を覚える
# 2. `DisjointSet` を書く：`find`（経路圧縮）と `union`（ランクによる併合）
# 3. `count_components` を書く：連結成分の数を数える（LeetCode 547、UVa 10583 のタイプ）
# 4. チャレンジ：`redundant_connection`、余分な 1 本の辺を見つける（LeetCode 684）
# 5. 小さな実験：2 つの工夫は、それぞれ何歩ずつ節約してくれるか

# %% [include] _check.py

# %% [markdown]
# ## 1. いちばん素朴なやり方：グループ番号
#
# いちばん直感的なのは、一人ひとりに「自分は何番のグループか」を覚えさせる方法です。2 人が同じグループかどうかは番号を比べるだけなので、とても速く分かります。
# でも 2 つのグループをまとめるときは、片方のグループの「全員」の番号を書き換えなければなりません。最悪の場合に何回書き換えるか、数えてみましょう。

# %%
def naive_demo(n):
    label = list(range(n))                  # 最初は一人ひとりが自分だけのグループ
    changes = 0
    for k in range(1, n):                   # 毎回「いまの大きなグループ」を k 番目の人のグループへまとめる
        old, new = label[0], label[k]
        for i in range(n):
            if label[i] == old:
                label[i] = new
                changes += 1
    return changes


for n in (10, 100, 1000):
    print(f"n = {n:>4}：{n - 1} 回まとめて、書き換えた番号は合計 {naive_demo(n):>7,} 個（n² / 2 ≈ {n * n // 2:,}）")

# %% [markdown]
# 毎回大きいほうのグループを書き換えていると、合計でおよそ n² / 2 回の書き換えが必要です。「小さいほうのグループを大きいほうへまとめる」に変えればずっと良くなります（記事の重み付き併合）。
# でも、もっとエレガントなのは次の節の森です。
#
# ## 2. `DisjointSet` を書く
#
# 各グループを 1 本の木にして、根をそのグループの代表にします。`parent[x]` は x の 1 段上を記録し、根の `parent` は自分自身を指します。
#
# - `find(x)`：`parent` をたどって根まで上がり、根を返します。**経路圧縮**：たどり終わったら、途中の点の `parent` をすべて根に書き換えます。
# - `union(a, b)`：2 つの根を見つけます。同じなら `False` を返し、違えばまとめて `True` を返します。
#   **ランクによる併合**：ランク（rank）の小さい根をランクの大きい根の下につなぎます。ランクが同じならどちらにつないでもよく、新しい根のランクに 1 を足します。
#
# ヒント：`find` はループで書きましょう。とても長い鎖があっても、Python の再帰が深くなりすぎずに済みます。1 回目で根を見つけ、2 回目で `parent` を書き換えるとよいでしょう。

# %% site
class DisjointSet:
    def __init__(self, n):
        self.parent = list(range(n))        # 最初は各点がそれぞれ 1 グループ
        self.rank = [0] * n

    def find(self, x):
        """x のグループの代表（根）を返し、ついでに経路圧縮をします。"""
        ### BEGIN SOLUTION
        root = x
        while self.parent[root] != root:    # 1 回目：根を見つける
            root = self.parent[root]
        while self.parent[x] != root:       # 2 回目：途中の点をすべて根に直接つなぐ
            self.parent[x], x = root, self.parent[x]
        return root
        ### END SOLUTION

    def union(self, a, b):
        """a と b のグループをまとめます。もともと同じグループなら False、本当にまとめたら True を返します。"""
        ### BEGIN SOLUTION
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:   # ra がいつもランクの大きい（または同じ）ほうになるように
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True
        ### END SOLUTION

    def same(self, a, b):
        return self.find(a) == self.find(b)

# %%
def run_ops(n, ops):
    """操作を順に実行し、union と same が返した値を集めます。"""
    ds = DisjointSet(n)
    return [ds.union(a, b) if op == "union" else ds.same(a, b) for op, a, b in ops]


def brute_ops(n, ops):
    """比較用：各点がグループ番号を直接覚えるやり方。"""
    label, out = list(range(n)), []
    for op, a, b in ops:
        if op == "union":
            out.append(label[a] != label[b])
            old = label[b]
            label = [label[a] if g == old else g for g in label]
        else:
            out.append(label[a] == label[b])
    return out


def rank_stays_small(n, ops):
    """ランクによる併合の保証：ランクは多くても log₂ n、つまり木は高くなりすぎない。"""
    ds = DisjointSet(n)
    for op, a, b in ops:
        ds.union(a, b) if op == "union" else ds.same(a, b)
    return max(ds.rank) <= n.bit_length() - 1


def make_ops(rng):
    n = rng.randint(1, 30)
    return (n, [(rng.choice(["union", "union", "same"]), rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 60))])


check(run_ops, [
    ((5, [("same", 0, 1), ("union", 0, 1), ("same", 0, 1), ("union", 1, 0)]), [False, True, True, False]),
    ((6, [("union", 0, 1), ("union", 2, 3), ("union", 1, 3), ("same", 0, 2), ("same", 4, 5)]), [True, True, True, True, False]),
    ((1, [("same", 0, 0), ("union", 0, 0)]), [True, False]),
], name="DisjointSet")
check(run_ops, random_cases(make_ops, brute_ops), name="DisjointSet")
check(rank_stays_small, random_cases(make_ops, lambda n, ops: True), name="ランクによる併合")

# %% [markdown]
# ## 3. `count_components` を書く
#
# n 個の点（番号は 0 から n − 1）といくつかの無向辺があります。連結成分がいくつあるかを求めてください。
# 最初は n 個のかたまりがあり、辺が本当に 2 つのかたまりをつないだら（`union` が `True` を返したら）、かたまりの数が 1 減ります。
#
# これは LeetCode [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/) や、
# UVa 10583（Ubiquitous Religions）の背後にある考え方です。UVa 10583 は、台湾の大学生向けプログラミング検定 CPE でもよく出題される問題です。

# %% site
def count_components(n, edges):
    """n 個の点とこれらの辺のもとで、連結成分の数を返します。"""
    ### BEGIN SOLUTION
    ds = DisjointSet(n)
    count = n
    for u, v in edges:
        if ds.union(u, v):          # 本当に 2 つのかたまりをつないだ
            count -= 1
    return count
    ### END SOLUTION

# %%
def brute_components(n, edges):
    """比較用：まだ訪れていない点から 1 回ずつ探索を始める。"""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen, count = [False] * n, 0
    for s in range(n):
        if not seen[s]:
            count += 1
            seen[s], stack = True, [s]
            while stack:
                for w in adj[stack.pop()]:
                    if not seen[w]:
                        seen[w] = True
                        stack.append(w)
    return count


def make_graph(rng):
    n = rng.randint(1, 25)
    return (n, [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 30))])


check(count_components, [
    ((1, []), 1),
    ((4, []), 4),
    ((5, [(0, 1), (1, 2), (3, 4)]), 2),
    ((5, [(0, 1), (1, 2), (2, 0), (3, 3)]), 3),
    ((3, [(0, 1), (0, 1), (1, 2)]), 1),
])
check(count_components, random_cases(make_graph, brute_components))

# %% [markdown]
# ## 4. チャレンジ：余分な 1 本の辺を見つける
#
# n 個の点（番号は 1 から n）をもつ無向グラフがあります。もともとは木でしたが、あとから辺が 1 本加わったので、グラフにはちょうど 1 つの閉路があります。
# 辺は与えられた順に並んでいます。「取り除くと残りのグラフが木になる」辺を見つけてください。そのような辺がいくつもあるなら、順番がいちばん後ろのものを返します。
#
# これは LeetCode [684. Redundant Connection](https://leetcode.com/problems/redundant-connection/) のタイプの問題です。
#
# ヒント：辺を順に `DisjointSet` に加えていきます。「両端がすでにつながっている」最初の辺が、その閉路の上で最後に現れる辺です。なぜでしょうか？

# %%
def redundant_connection(edges):
    """edges には n 本の辺があり、点の番号は 1 から n です。取り除くべき辺 [u, v] を返します。"""
    ### BEGIN SOLUTION
    ds = DisjointSet(len(edges) + 1)
    for u, v in edges:
        if not ds.union(u, v):          # 両端はもうつながっている：この辺が閉路を閉じた
            return [u, v]
    return []
    ### END SOLUTION

# %%
def brute_redundant(edges):
    """比較用：最後の辺から順に外してみて、残りのグラフがつながっていれば、それが答え。"""
    n = len(edges)
    for skip in range(n - 1, -1, -1):
        rest = [(u - 1, v - 1) for k, (u, v) in enumerate(edges) if k != skip]
        if brute_components(n, rest) == 1:
            return list(edges[skip])
    return []


def make_tree_plus_one(rng):
    n = rng.randint(3, 20)
    names = list(range(1, n + 1))
    rng.shuffle(names)
    edges = [[names[rng.randrange(k)], names[k]] for k in range(1, n)]   # ランダムな木
    have = {frozenset(e) for e in edges}
    while True:
        u, v = rng.sample(range(1, n + 1), 2)
        if frozenset((u, v)) not in have:
            break
    edges.append([u, v])
    rng.shuffle(edges)
    return ([e if rng.random() < 0.5 else e[::-1] for e in edges],)


check(redundant_connection, [
    (([[1, 2], [1, 3], [2, 3]],), [2, 3]),
    (([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]],), [1, 4]),
    (([[3, 4], [1, 2], [2, 4], [3, 1], [5, 3]],), [3, 1]),
])
check(redundant_connection, random_cases(make_tree_plus_one, brute_redundant))

# %% [markdown]
# ## 5. 小さな実験：2 つの工夫は、それぞれ何歩ずつ節約するか
#
# `find` が全部で何歩上に登ったかを数えてみます。操作の順番は、わざと「工夫がないと長い鎖になる」ものを選びました。
# まず union(1, 0)、union(2, 0)、……を行い、そのあと各点に何回か find をします。

# %%
def count_steps(n, by_rank, compress, finds_per_node=3):
    parent, rank, steps = list(range(n)), [0] * n, 0

    def find(x):
        nonlocal steps
        root = x
        while parent[root] != root:
            root = parent[root]
            steps += 1
        if compress:
            while parent[x] != root:
                parent[x], x = root, parent[x]
        return root

    for k in range(1, n):
        ra, rb = find(k), find(0)
        if ra == rb:
            continue
        if by_rank and rank[ra] < rank[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        if by_rank and rank[ra] == rank[rb]:
            rank[ra] += 1
    order = random.Random(19).sample(range(n), n) * finds_per_node
    for x in order:
        find(x)
    return steps


n = 2000
for by_rank in (False, True):
    for compress in (False, True):
        label = f"ランクによる併合 {'オン' if by_rank else 'オフ'}、経路圧縮 {'オン' if compress else 'オフ'}"
        print(f"{label}：find が上に登った歩数は合計 {count_steps(n, by_rank, compress):>9,} 歩")

# %% [markdown]
# 2 つの工夫を両方オフにすると、歩数は n² のオーダー（800 万歩近く）になります。どちらか 1 つをオンにするだけで一気に何百分の 1 にもなり、find 1 回あたりの平均は 1、2 歩です。
# 理論的には、両方オンなら m 回の操作の合計は O(m α(n)) で済み、α(n) は現実的などんなデータ量でも 4 を超えません。
#
# ## 次に学ぶこと
#
# - LeetCode の解答例：[547. Number of Provinces](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0547_number_of_provinces.py)、[684. Redundant Connection](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0684_redundant_connection.py)、[721. Accounts Merge](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0721_accounts_merge.py)
# - UVa の解答例（台湾のプログラミング検定 CPE の頻出問題）：[UVa 10583](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10583_ubiquitous_religions.py)、[UVa 10608](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10608_friends.py)
# - 次のノートブックは `ch20-elementary-graph-algorithms.ipynb` です。BFS、DFS、そして探索を使ってグラフの形を理解します。
