# %% [markdown]
# # 集合・関係・関数・グラフ・木
#
# 対応する記事：[集合・関係・関数・グラフ・木](https://algorithm.sectools.tw/ja/math/sets/)
#
# 1. 集合：Python の `set` とド・モルガンの法則
# 2. 練習：部分集合をすべて列挙する（べき集合）
# 3. 練習：関係がどんな性質をもつかを調べる
# 4. 関数：単射・全射・全単射
# 5. グラフ：次数の合計は辺の数の 2 倍
# 6. チャレンジ：連結成分を数える（LeetCode 547 のタイプ）
# 7. 練習：グラフが木かどうかを判定する

# %% [include] _check.py

# %% [markdown]
# ## 1. 集合
#
# Python の `set` は、数学の有限集合そのものです。要素は重複せず、順番もありません。`|` は和集合、`&` は共通部分、`-` は差集合、`^` は対称差です。

# %%
A = {1, 2, 3, 4}
B = {3, 4, 5}
U = set(range(1, 8))                         # この節の「全体集合」
print("A ∪ B =", A | B)
print("A ∩ B =", A & B)
print("A − B =", A - B)
print("A △ B =", A ^ B, "（どちらか一方だけにある要素）")
print("A ⊆ U？", A <= U, "／{3, 4} ⊆ A？", {3, 4} <= A)

# ド・モルガンの法則：(A ∪ B) の補集合 = A の補集合 ∩ B の補集合
left = U - (A | B)
right = (U - A) & (U - B)
print("U − (A ∪ B) =", left, "／(U − A) ∩ (U − B) =", right, "／等しい？", left == right)

# %% [markdown]
# ## 2. 練習：部分集合をすべて列挙する
#
# n 個の要素をもつ集合には、2ⁿ 個の部分集合があります（空集合と自分自身を含む）。それらを全部集めたものをべき集合（power set）といいます。
# どの要素も「仲間に入るかどうか」を自分で決めると考えてください。n 個の要素にそれぞれ 2 通りの選び方があるので、2ⁿ です。
#
# `power_set(items)` を書いてください。`items` はリスト（要素はすべて異なる）で、すべての部分集合のリストを返します。各部分集合は `frozenset` で表し、順番は問いません。

# %%
def power_set(items):
    """items の部分集合をすべて返します（frozenset のリスト）。"""
    ### BEGIN SOLUTION
    subsets = [frozenset()]
    for x in items:                          # 要素が 1 つ増えるたびに部分集合は 2 倍に：元のものと、元のものに x を加えたもの
        subsets += [s | {x} for s in subsets]
    return subsets
    ### END SOLUTION

# %%
from itertools import combinations


def canonical(subsets):
    """部分集合を決まった順に並べて、比べやすくします。"""
    return sorted(tuple(sorted(s)) for s in subsets)


def power_set_checked(items):
    result = power_set(items)
    return canonical(result) if len(result) == len(set(result)) else "重複した部分集合があります"


def power_set_brute(items):
    return canonical(frozenset(c) for r in range(len(items) + 1) for c in combinations(items, r))


check(power_set_checked, [
    (([],), [()]),
    (([7],), [(), (7,)]),
    (([1, 2],), [(), (1,), (1, 2), (2,)]),
    (([3, 1, 2],), [(), (1,), (1, 2), (1, 2, 3), (1, 3), (2,), (2, 3), (3,)]),
], name="power_set")
check(power_set_checked, random_cases(lambda rng: (rng.sample(range(20), rng.randint(0, 8)),), power_set_brute), name="power_set")

# %% [markdown]
# ## 3. 練習：関係がどんな性質をもつかを調べる
#
# 集合 S 上の二項関係 R とは、順序対 (a, b) の集まりのことです。よく出てくる 4 つの性質は次のとおりです。
#
# - 反射律（reflexive）：どの a ∈ S にも (a, a) ∈ R。
# - 対称律（symmetric）：(a, b) ∈ R なら、(b, a) ∈ R。
# - 反対称律（antisymmetric）：(a, b) と (b, a) がどちらも R に入っているなら、必ず a = b。
# - 推移律（transitive）：(a, b) と (b, c) がどちらも R に入っているなら、(a, c) ∈ R。
#
# `relation_properties(elements, pairs)` を書いてください。4 つの真偽値のタプル `(反射律, 対称律, 反対称律, 推移律)` を返します。
# ヒント：先に `pairs` を `set` に変えておけば、「(a, b) は R に入っているか」を O(1) で調べられます。

# %% site
def relation_properties(elements, pairs):
    """(reflexive, symmetric, antisymmetric, transitive) を返します。"""
    ### BEGIN SOLUTION
    R = set(pairs)
    refl = all((a, a) in R for a in elements)
    sym = all((b, a) in R for (a, b) in R)
    antisym = all(a == b or (b, a) not in R for (a, b) in R)
    after = {x: set() for x in elements}     # after[x]：x から直接行ける要素
    for (b, c) in R:
        after[b].add(c)
    trans = all(after[b] <= after[a] for (a, b) in R)   # b が行けるところには、a も行けなければならない
    return (refl, sym, antisym, trans)
    ### END SOLUTION

# %%
def relation_brute(elements, pairs):
    """比較用：定義どおりに、要素のすべての組み合わせを試します。"""
    R = list(pairs)
    S = list(elements)
    reflexive = all((a, a) in R for a in S)
    symmetric = all(((a, b) not in R) or ((b, a) in R) for a in S for b in S)
    antisymmetric = all(not ((a, b) in R and (b, a) in R) or a == b for a in S for b in S)
    transitive = all(not ((a, b) in R and (b, c) in R) or (a, c) in R for a in S for b in S for c in S)
    return (reflexive, symmetric, antisymmetric, transitive)


S6 = range(1, 7)


def rel(rule):
    return (list(S6), [(a, b) for a in S6 for b in S6 if rule(a, b)])


def make_relation_case(rng):
    n = rng.randint(1, 5)
    S = list(range(n))
    density = rng.random()
    pairs = [(a, b) for a in S for b in S if rng.random() < density]
    if rng.random() < 0.3:                   # ときどき対角線を補って、反射的な場合もよく出てくるようにする
        pairs = sorted(set(pairs) | {(a, a) for a in S})
    return (S, pairs)


check(relation_properties, [
    (rel(lambda a, b: a % 3 == b % 3), (True, True, False, True)),    # 同値関係
    (rel(lambda a, b: b % a == 0), (True, False, True, True)),        # 割り切る：半順序
    (rel(lambda a, b: a < b), (False, False, True, True)),            # 狭義半順序
    (rel(lambda a, b: abs(a - b) <= 1), (True, True, False, False)),  # 推移的でない
    (([1, 2, 3], []), (False, True, True, True)),                     # 空関係：反射律以外はすべて空虚に成り立つ
    (([1, 2], [(1, 1), (2, 2)]), (True, True, True, True)),           # 等しいという関係：4 つすべて
])
check(relation_properties, random_cases(make_relation_case, relation_brute))

# %% [markdown]
# 最後の 2 つに注目してください。空関係には組が 1 つもないので、「〜なら〜」という規則の反例がどこにも見つかりません。これを**空虚に成り立つ**といいます。
# 「等しい」という関係は対称でもあり反対称でもあるので、この 2 つの名前は反対の意味ではないことがわかります。
#
# ## 4. 関数：単射・全射・全単射
#
# A から B への関数 f は、A の**すべての**要素を、B のちょうど 1 つの要素に対応させます。Python では辞書で表せます。
#
# - 単射（injective）：異なる入力は、必ず異なる出力になる。
# - 全射（surjective）：B のどの要素にも、対応してくるものがある。
# - 全単射（bijective）：単射でもあり全射でもある、つまり 1 対 1 のペアづけ。

# %%
from itertools import product


def describe(f, A, B):
    values = [f[a] for a in A]
    injective = len(set(values)) == len(values)
    surjective = set(values) == set(B)
    return injective, surjective


A3, B3 = ["a", "b", "c"], [0, 1, 2]
counts = {"単射": 0, "全射": 0, "全単射": 0}
total = 0
for outputs in product(B3, repeat=len(A3)):  # A3 から B3 への関数をすべて列挙する
    f = dict(zip(A3, outputs))
    inj, sur = describe(f, A3, B3)
    total += 1
    counts["単射"] += inj
    counts["全射"] += sur
    counts["全単射"] += inj and sur
print(f"要素 3 個から要素 3 個への関数は全部で 3³ = {total} 個、そのうち", counts)

# %% [markdown]
# 要素 3 個から要素 3 個への関数では、単射・全射・全単射がどれもちょうど 3! = 6 個です。これは偶然ではありません。同じ大きさの有限集合の間では、単射は必ず全射にもなります。
#
# ## 5. グラフ：次数の合計は辺の数の 2 倍
#
# 無向グラフで、頂点の次数（degree）とは、その頂点につながっている辺の本数です。どの辺にも端点が 2 つあるので、次数の合計は必ず辺の数の 2 倍になります（握手補題）。
# ランダムにグラフをいくつか作って確かめてみましょう。

# %%
rng = random.Random(7)
for trial in range(3):
    n = rng.randint(4, 9)
    edges = {(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.4}
    degree = [0] * n
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    odd = sum(d % 2 for d in degree)
    print(f"頂点 {n} 個、辺 {len(edges)} 本：次数 {degree}、合計 {sum(degree)} = 2 × {len(edges)}、次数が奇数の頂点は {odd} 個")

# %% [markdown]
# ## 6. チャレンジ：連結成分を数える
#
# 無向グラフで、互いに道でたどり着ける頂点どうしは、1 つの**連結成分（connected component）**になります。
# LeetCode [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/) と [UVa 459 Graph Connectivity](https://onlinejudge.org/external/4/459.pdf)（台湾の大学生向けプログラミング検定 CPE でも出題される問題）は、どちらもこのタイプです。
# 頂点と辺が与えられたとき、グラフがいくつのかたまりに分かれるかを答えます。
#
# `count_components(n, edges)` を書いてください。頂点は 0 から n − 1 で、`edges` は (u, v) のリストです。
# 方法：まだ訪れていない頂点から出発し、スタック（またはキュー）を使ってたどり着ける頂点にすべて印をつけます。出発した回数が、連結成分の個数です。

# %%
def count_components(n, edges):
    """無向グラフの連結成分の個数を返します。"""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * n
    count = 0
    for s in range(n):
        if seen[s]:
            continue
        count += 1                           # 新しいかたまりを見つけた
        seen[s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
    return count
    ### END SOLUTION

# %%
def components_brute(n, edges):
    """比較用：最初はどの頂点も自分だけのグループにいて、辺ごとに 2 つのグループを合わせます（遅いけれど、わかりやすい方法）。"""
    groups = [{v} for v in range(n)]
    for u, v in edges:
        gu = next(g for g in groups if u in g)
        gv = next(g for g in groups if v in g)
        if gu is not gv:
            groups.remove(gv)
            gu |= gv
    return len(groups)


def make_graph(rng, max_n=12):
    n = rng.randint(1, max_n)
    edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, n + 2))]
    return (n, edges)


check(count_components, [
    ((1, []), 1),
    ((4, []), 4),
    ((5, [(0, 1), (1, 2), (3, 4)]), 2),
    ((3, [(0, 0), (1, 2), (2, 1)]), 2),
    ((6, [(0, 1), (2, 3), (4, 5), (1, 2), (3, 4)]), 1),
])
check(count_components, random_cases(make_graph, components_brute))

# %% [markdown]
# ## 7. 練習：グラフが木かどうかを判定する
#
# 無向グラフが（自由）木であることには、同値な言い方がいくつもあります。その中でいちばん使いやすいのが、**連結で、辺の数がちょうど頂点の数より 1 少ない**というものです。
# これは LeetCode 261（Graph Valid Tree）のタイプの問題でもあります。
#
# `is_tree(n, edges)` を書いてください。2 つのわなに気をつけましょう。自分自身につながる辺（自己ループ）と、同じ 2 頂点の間の重複した辺です。どちらがあっても木にはなりません。
# ヒント：さきほど書いた `count_components` をそのまま使えます。

# %% site
def is_tree(n, edges):
    """頂点は 0..n−1。この無向グラフが木かどうかを返します。"""
    ### BEGIN SOLUTION
    return len(edges) == n - 1 and count_components(n, edges) == 1
    ### END SOLUTION

# %%
def is_tree_brute(n, edges):
    """比較用：別の言い方「連結で閉路がない」を使います。2 つのグループを合わせるとき、両端がすでに同じグループなら閉路があるとわかります。"""
    groups = [{v} for v in range(n)]
    for u, v in edges:
        gu = next(g for g in groups if u in g)
        gv = next(g for g in groups if v in g)
        if gu is gv:
            return False                     # u と v はとっくにつながっているので、この辺で閉路ができる
        groups.remove(gv)
        gu |= gv
    return len(groups) == 1


def make_tree_case(rng):
    n = rng.randint(1, 9)
    if rng.random() < 0.5:                   # 半分の確率で本物の木を作り、ランダムに少しだけ壊す
        edges = [(rng.randrange(v), v) for v in range(1, n)]
        if rng.random() < 0.4:
            edges.append((rng.randrange(n), rng.randrange(n)))
        if edges and rng.random() < 0.3:
            edges.pop(rng.randrange(len(edges)))
    else:
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, n))]
    return (n, edges)


check(is_tree, [
    ((1, []), True),
    ((2, [(0, 1)]), True),
    ((2, []), False),
    ((3, [(0, 1), (1, 0)]), False),
    ((4, [(0, 1), (1, 2), (2, 0)]), False),
    ((4, [(0, 1), (0, 2), (0, 3)]), True),
    ((3, [(0, 0), (1, 2)]), False),
])
check(is_tree, random_cases(make_tree_case, is_tree_brute))

# %% [markdown]
# ## 次に進むには
#
# - グラフの探索は第 20 章でくわしく紹介します：[グラフの基本アルゴリズム](https://algorithm.sectools.tw/ja/graph/elementary/)
# - 次のノートブックは `appC-counting-and-probability.ipynb` です：何通りの可能性があるかを数えてから、確率を計算します。
