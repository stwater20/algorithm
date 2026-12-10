# %% [markdown]
# # グラフの基本アルゴリズム：DFS、トポロジカルソート、強連結成分
#
# サイトの解説記事：[グラフの基本アルゴリズム](https://algorithm.sectools.tw/ja/graph/elementary/)
#
# 1. 二つの表し方：隣接リストと隣接行列
# 2. `dfs_times` を書く：各頂点の発見時刻と終了時刻を記録する
# 3. `topological_sort` を書く：終了時刻の大きい順に並べ、ついでに閉路も見つける
# 4. チャレンジ：辞書順で最小のトポロジカル順序（Kahn + 最小ヒープ、LeetCode 210 のタイプ）
# 5. `strongly_connected_components` を書く：Kosaraju の二回の DFS

# %% [include] _check.py

# %% [markdown]
# ## 1. 二つの表し方
#
# このノートブックのグラフは、どれも `dict` で隣接リストとして表します。**すべての頂点が key になっていて**（隣がない頂点は空の list に対応させます）、
# `graph[u]` は `u` が指している頂点です。その並び順が、DFS が隣を調べる順番になります。`dict` の key にも順番があり（書き込んだ順です）、DFS のメインループはこの順番で始点を選びます。
#
# 下は、サイトの記事に出てくる 8 頂点の有向グラフです。隣接行列にも書き直して、二つの書き方を比べてみましょう。

# %%
example = {
    "A": ["B", "C", "D"],
    "B": ["C", "E"],
    "C": ["A"],
    "D": ["C", "F"],
    "E": ["C"],
    "F": ["D", "G"],
    "G": [],
    "H": ["E", "G"],
}

names = list(example)
index = {name: i for i, name in enumerate(names)}
matrix = [[0] * len(names) for _ in names]
for u, targets in example.items():
    for v in targets:
        matrix[index[u]][index[v]] = 1

print("   " + " ".join(names))
for u in names:
    print(u, " " + " ".join(str(x) for x in matrix[index[u]]))
edges = sum(len(t) for t in example.values())
print(f"隣接リストに書いた隣の頂点は {edges} 個だけですが、隣接行列は {len(names) ** 2} マスあり、そのうち {len(names) ** 2 - edges} マスが 0 です。")

# %% [markdown]
# ## 2. 深さ優先探索の二つの時刻
#
# `dfs_times(graph)` を完成させてください。グラフ全体に DFS を行い、二つの `dict` `(d, f)` を返します。それぞれ各頂点の発見時刻と終了時刻です。
#
# - 時計は 0 から始めます。頂点を発見するたび、また頂点を終了するたびに、まず 1 を足してから記録します。なので時刻は 1 から 2V まで進みます。
# - メインループは `graph` の key の順番で、まだ訪れていない頂点を始点に選びます。各頂点の隣は list の順番で調べます。
# - 「まだ訪れていない」は、そのまま「`u` が `d` に入っていない」で判定できます。
#
# 再帰で書くのがいちばん自然です。`visit(u)` はまず `d[u]` を記録し、まだ訪れていない隣それぞれに `visit` を呼び、最後に `f[u]` を記録します。

# %% site
def dfs_times(graph):
    """(d, f) を返す：各頂点の発見時刻と終了時刻（時刻は 1 から）。"""
    d, f = {}, {}
    time = 0
    ### BEGIN SOLUTION

    def visit(u):
        nonlocal time
        time += 1
        d[u] = time                     # u を発見：白から灰色へ
        for v in graph[u]:
            if v not in d:              # v はまだ白：木辺をたどって進む
                visit(v)
        time += 1
        f[u] = time                     # u の辺をすべて見終わった：黒へ

    for u in graph:                     # メインループ：深さ優先木それぞれの根
        if u not in d:
            visit(u)
    return d, f
    ### END SOLUTION

# %% [markdown]
# ### もう一つの書き方：スタックを自分で管理する
#
# Python の再帰の深さの上限は、標準ではおよそ 1000 段です。グラフが長い一本の鎖になっていると、再帰版はエラーになってしまいます。
# 下は、自分のスタックを使ってループで書き直した版です。スタックには「頂点」と「その隣を何番目まで見たか」を積んでいて、動きは再帰版とまったく同じです。
# これを比較用にも使って、あなたの `dfs_times` を確かめます。

# %%
def dfs_times_iterative(graph):
    d, f = {}, {}
    time = 0
    for root in graph:
        if root in d:
            continue
        time += 1
        d[root] = time
        stack = [(root, 0)]                         # (頂点, 次に見る隣の位置)
        while stack:
            u, i = stack[-1]
            if i < len(graph[u]):
                stack[-1] = (u, i + 1)
                v = graph[u][i]
                if v not in d:
                    time += 1
                    d[v] = time
                    stack.append((v, 0))
            else:
                stack.pop()
                time += 1
                f[u] = time
    return d, f


def make_digraph(rng, n_max=8):
    """ランダムな有向グラフ：頂点は 0..n-1（key の順番もシャッフル）、隣の順番もランダム。"""
    n = rng.randint(1, n_max)
    p = rng.choice([0.15, 0.3, 0.5])
    keys = list(range(n))
    rng.shuffle(keys)
    graph = {}
    for u in keys:
        targets = [v for v in range(n) if v != u and rng.random() < p]
        rng.shuffle(targets)
        graph[u] = targets
    return graph


check(dfs_times, [
    (({"A": []},), ({"A": 1}, {"A": 2})),
    (({"A": ["B"], "B": []},), ({"A": 1, "B": 2}, {"A": 4, "B": 3})),
    (({"B": [], "A": ["B"]},), ({"B": 1, "A": 3}, {"B": 2, "A": 4})),          # メインループが先に B を見る
    ((example,), ({"A": 1, "B": 2, "C": 3, "E": 5, "D": 8, "F": 9, "G": 10, "H": 15},
                  {"C": 4, "E": 6, "B": 7, "G": 11, "F": 12, "D": 13, "A": 14, "H": 16})),
])
check(dfs_times, random_cases(lambda rng: (make_digraph(rng),), dfs_times_iterative))

# %% [markdown]
# 時刻順に一列に並べると、サイトで説明した**括弧構造**が見えてきます。各頂点の「(」と「)」は必ず対になって現れ、互いに包むか離れているかのどちらかです。

# %%
def parenthesis(d, f):
    events = [(t, f"({u}") for u, t in d.items()] + [(t, f"{u})") for u, t in f.items()]
    return " ".join(text for _, text in sorted(events))


try:
    print(parenthesis(*dfs_times(example)))
except NotImplementedError:
    print("✏️ 先に上の dfs_times を完成させてから、このセルを実行してください。")

# %% [markdown]
# ### ついでに辺を分類する
#
# サイトの DFS の図解の横にあるコード `dfs_classify` は、`dfs_times` にもう一つ仕事を足しただけのものです。辺 `u → v` を見たときに、`v` の状態によってその辺を分類します。
# 色を別に記録する必要はありません。`d` に入っていなければ白、`d` には入っているけれど `f` にはまだ入っていなければ灰色、`f` に入っていれば黒です。

# %%
def dfs_classify(graph):
    d, f, kind = {}, {}, {}
    time = 0
    def visit(u):
        nonlocal time
        time += 1
        d[u] = time                 # u を発見：灰色になる
        for v in graph[u]:
            if v not in d:          # v は白：木辺
                kind[u, v] = '木辺'
                visit(v)
            elif v not in f:        # v は灰色：後退辺
                kind[u, v] = '後退辺'
            elif d[u] < d[v]:     # 黒で、u より後に発見された
                kind[u, v] = '前進辺'
            else:                   # 黒で、u より前に発見された
                kind[u, v] = '横断辺'
        time += 1
        f[u] = time                 # u が終了：黒になる
    for u in graph:                 # メインループ。順番に始点を選ぶ
        if u not in d:
            visit(u)
    return d, f, kind


_, _, kinds = dfs_classify(example)
for name in ("木辺", "後退辺", "前進辺", "横断辺"):
    print(f"{name}：", "、".join(f"{u}→{v}" for (u, v), k in kinds.items() if k == name))

# %% [markdown]
# ## 3. トポロジカルソート
#
# `topological_sort(graph)` を完成させてください。グラフが DAG なら、トポロジカル順序を一つ返します（list。どの辺 `u → v` についても `u` が `v` より前に並びます）。
# グラフに閉路があれば `None` を返します。
#
# やり方は、サイトで紹介した一つ目の方法です。DFS をして、各頂点が終了したときに記録し、最後に「終了した順番」を逆にします。
# 閉路を見つけるには、灰色と黒を区別する必要があります。**灰色**の頂点（いまの経路の上にある頂点）を指す辺を見つけたら、それは後退辺で、閉路があるということです。
# トポロジカル順序はふつう一つではないので、正しいものならどれを返してもかまいません。

# %% site
def topological_sort(graph):
    """graph が DAG ならトポロジカル順序を一つ（list）返す。閉路があれば None を返す。"""
    ### BEGIN SOLUTION
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {u: WHITE for u in graph}
    finished = []

    def visit(u):
        color[u] = GRAY
        for v in graph[u]:
            if color[v] == GRAY:            # 後退辺：v はまだいまの経路の上にある。閉路あり
                return False
            if color[v] == WHITE and not visit(v):
                return False
        color[u] = BLACK
        finished.append(u)                  # 終了した順番
        return True

    for u in graph:
        if color[u] == WHITE and not visit(u):
            return None
    finished.reverse()                      # 終了時刻の大きい順
    return finished
    ### END SOLUTION

# %%
from itertools import permutations


def is_valid_order(graph, order):
    if sorted(order, key=repr) != sorted(graph, key=repr):
        return False
    pos = {u: i for i, u in enumerate(order)}
    return all(pos[u] < pos[v] for u in graph for v in graph[u])


def topo_verdict(graph):
    """topological_sort を呼び、'cycle'（閉路ありと判定）、'ok'（正しい順序を出した）、'wrong' のどれかを返す。"""
    order = topological_sort(graph)
    if order is None:
        return "cycle"
    return "ok" if is_valid_order(graph, order) else "wrong"


def topo_verdict_brute(graph):
    """総当たりの比較用：すべての並べ方を試し、どの辺も右を向く並べ方が一つでもあれば DAG。"""
    for order in permutations(graph):
        if is_valid_order(graph, order):
            return "ok"
    return "cycle"


def make_maybe_dag(rng):
    """半分の確率で DAG（小さい番号から大きい番号へだけ辺を張り、そのあと番号をシャッフル）、残り半分は完全にランダム。"""
    n = rng.randint(1, 6)
    label = list(range(n))
    rng.shuffle(label)
    graph = {label[u]: [] for u in range(n)}
    acyclic = rng.random() < 0.5
    for u in range(n):
        for v in range(n):
            if u != v and (u < v or not acyclic) and rng.random() < 0.35:
                graph[label[u]].append(label[v])
    return (graph,)


# 科目名は略称です：入門＝情報科学入門、実習＝プログラミング実習、構造＝データ構造、離散＝離散数学、
# 算法＝アルゴリズム、卒研＝卒業研究、微積＝微分積分、確率＝確率論
courses = {
    "入門": ["実習"], "実習": ["構造"], "構造": ["算法", "卒研"], "離散": ["算法"],
    "算法": ["卒研"], "卒研": [], "微積": ["確率"], "確率": ["算法"],
}
check(topo_verdict, [
    (({"A": []},), "ok"),
    (({"A": ["A"]},), "cycle"),                                  # 自分自身を指すのも閉路
    (({"A": ["B"], "B": ["A"]},), "cycle"),
    (({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []},), "ok"),
    ((courses,), "ok"),
    (({**courses, "算法": ["卒研", "実習"]},), "cycle"),                 # 算法 → 実習 が増えて、閉路ができる
], name="topological_sort")
check(topo_verdict, random_cases(make_maybe_dag, topo_verdict_brute), name="topological_sort")

# %% [markdown]
# ### もう一つの方法：Kahn のアルゴリズム
#
# サイトで紹介した二つ目の方法は DFS を使いません。まず各頂点の入次数を数え、入次数が 0 の頂点をキューに入れます。一つ取り出すたびに、そこから出ている辺を取り除き、
# 入次数が 0 になった頂点をまたキューに入れます。並べられた頂点が全体より少なければ、閉路があるということです。下がサイトの図解の横にある `kahn_order` です。

# %%
from collections import deque


def kahn_order(graph):
    indeg = {u: 0 for u in graph}
    for u in graph:
        for v in graph[u]:
            indeg[v] += 1           # 入次数を数える
    queue = deque(u for u in graph if indeg[u] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)             # 順番に加える
        for v in graph[u]:
            indeg[v] -= 1           # u → v を取り除く
            if indeg[v] == 0:
                queue.append(v)     # v を並べられるようになった
    if len(order) < len(graph):
        return None                 # 閉路あり
    return order


print("履修の順番：", kahn_order(courses))
print("算法 → 実習 を足したあと：", kahn_order({**courses, "算法": ["卒研", "実習"]}))

# %% [markdown]
# ## 4. チャレンジ：辞書順で最小のトポロジカル順序
#
# 履修するとき、同時に取れる科目がいくつもあったら、**番号がいちばん小さい**科目から取る、という決まりがあるとします。`smallest_topological_order(graph)` を完成させてください。
# 辞書順で最小のトポロジカル順序を返し、閉路があれば `None` を返します。ここでは頂点はすべて整数です。
#
# 上の `kahn_order` のキューを最小ヒープ（`heapq`）に取り替えるだけで、毎回「いま並べられる頂点のうち最小のもの」が取り出せます。
#
# LeetCode の [207. Course Schedule](https://leetcode.com/problems/course-schedule/)（全部取り終えられるかの判定）と
# [210. Course Schedule II](https://leetcode.com/problems/course-schedule-ii/)（順番を一つ出す）がこのタイプです。
# CPE（台湾の大学生向けプログラミング能力検定）の [UVa 11060 Beverages](https://onlinejudge.org/external/110/11060.pdf) も、「選べるものが複数あるときは決まりに従って一つ選ぶ」トポロジカルソートです。

# %%
import heapq


def smallest_topological_order(graph):
    """頂点は整数。辞書順で最小のトポロジカル順序（list）を返す。閉路があれば None を返す。"""
    ### BEGIN SOLUTION
    indeg = {u: 0 for u in graph}
    for u in graph:
        for v in graph[u]:
            indeg[v] += 1
    ready = [u for u in graph if indeg[u] == 0]
    heapq.heapify(ready)                    # 最小ヒープ：毎回いちばん小さいものを取り出す
    order = []
    while ready:
        u = heapq.heappop(ready)
        order.append(u)
        for v in graph[u]:                  # u から出ている辺を取り除く
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(ready, v)
    return order if len(order) == len(graph) else None   # 並べきれなければ閉路あり
    ### END SOLUTION

# %%
def smallest_order_brute(graph):
    """総当たりの比較用：すべての並べ方を辞書順に列挙し、最初に条件を満たしたものが答え。"""
    for order in permutations(sorted(graph)):
        if is_valid_order(graph, order):
            return list(order)
    return None


check(smallest_topological_order, [
    (({0: []},), [0]),
    (({0: [1], 1: [0]},), None),
    (({2: [0, 1], 0: [3], 1: [3], 3: [], 4: [1]},), [2, 0, 4, 1, 3]),
    (({3: [], 2: [], 1: [], 0: []},), [0, 1, 2, 3]),
    (({0: [1], 1: [2], 2: [], 3: [0]},), [3, 0, 1, 2]),
])
check(smallest_topological_order, random_cases(make_maybe_dag, smallest_order_brute))

# %% [markdown]
# ## 5. 強連結成分
#
# `strongly_connected_components(graph)` を完成させてください。強連結成分をすべて返します。答え合わせしやすいように、
# 各成分は**並べ替えた** list にし、結果全体も、各成分を並べ替えたあとの形で並べ替えておきます（`sorted(...)`）。
#
# サイトで紹介した Kosaraju のアルゴリズムは、たった三つのステップです。
#
# 1. `graph` に DFS を行い、各頂点が終了した順番を記録する。
# 2. 転置グラフを作る：すべての `u → v` を `v → u` にする。
# 3. 「終了時刻の大きい順」に始点を選んで転置グラフで DFS を行う。一回の DFS でたどり着いた頂点が、一つの成分になる。
#
# CPE の [UVa 247 Calling Circles](https://onlinejudge.org/external/2/247.pdf)（お互いに電話をかけ合うグループを見つける）や
# [UVa 11838 Come and Go](https://onlinejudge.org/external/118/11838.pdf)（街全体が一つの強連結成分になっているか）が、このタイプの問題です。

# %% site
def strongly_connected_components(graph):
    """Kosaraju：強連結成分の list を返す。各成分は並べ替えた list で、全体も並べ替える。"""
    ### BEGIN SOLUTION
    # ステップ 1：元のグラフで DFS を行い、終了した順番を記録する
    seen, finished = set(), []

    def visit(u):
        seen.add(u)
        for v in graph[u]:
            if v not in seen:
                visit(v)
        finished.append(u)

    for u in graph:
        if u not in seen:
            visit(u)

    # ステップ 2：転置グラフ
    reverse = {u: [] for u in graph}
    for u in graph:
        for v in graph[u]:
            reverse[v].append(u)

    # ステップ 3：終了時刻の大きい順に、転置グラフで成分を集める
    owner = {}

    def collect(u, members):
        owner[u] = True
        members.append(u)
        for v in reverse[u]:
            if v not in owner:
                collect(v, members)

    components = []
    for u in reversed(finished):
        if u not in owner:
            members = []
            collect(u, members)
            components.append(sorted(members))
    return sorted(components)
    ### END SOLUTION

# %%
def scc_brute(graph):
    """総当たりの比較用：各頂点からたどり着ける頂点を先に求め、「お互いにたどり着ける」頂点どうしをまとめる。"""
    reach = {}
    for s in graph:
        seen, stack = {s}, [s]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        reach[s] = seen
    groups = []
    placed = set()
    for u in sorted(graph):
        if u in placed:
            continue
        group = sorted(v for v in graph if v in reach[u] and u in reach[v])
        placed.update(group)
        groups.append(group)
    return sorted(groups)


scc_example = {
    "A": ["B"], "B": ["C", "D"], "C": ["A", "E"], "D": ["E", "G"],
    "E": ["D", "F"], "F": ["G"], "G": ["H"], "H": ["F"],
}
check(strongly_connected_components, [
    (({"A": []},), [["A"]]),
    (({"A": ["B"], "B": []},), [["A"], ["B"]]),
    (({"A": ["B"], "B": ["A"]},), [["A", "B"]]),
    ((scc_example,), [["A", "B", "C"], ["D", "E"], ["F", "G", "H"]]),
    ((example,), [["A", "B", "C", "D", "E", "F"], ["G"], ["H"]]),
])
check(strongly_connected_components, random_cases(lambda rng: (make_digraph(rng, 9),), scc_brute))

# %% [markdown]
# 強連結成分が分かれば、グラフを「縮約」できます。各成分を一つの頂点にまとめると、できあがる成分グラフは必ず DAG になるので、続けてトポロジカルソートができます。

# %%
try:
    comps = strongly_connected_components(scc_example)
    which = {u: i for i, comp in enumerate(comps) for u in comp}
    condensed = {i: sorted({which[v] for u in comp for v in scc_example[u] if which[v] != i}) for i, comp in enumerate(comps)}
    for i, comp in enumerate(comps):
        print(f"成分 {i}：{comp}、指している成分 {condensed[i]}")
    print("成分グラフのトポロジカル順序：", topological_sort(condensed))
except NotImplementedError:
    print("✏️ 先に上の strongly_connected_components と topological_sort を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 次に学ぶこと
#
# - LeetCode：[207. Course Schedule](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0207_course_schedule.py)、
#   [210. Course Schedule II](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0210_course_schedule_ii.py)、
#   [797. All Paths From Source to Target](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0797_all_paths_from_source_to_target.py)
#   （どれも私たちの解法です。コメントは繁体字中国語）
# - CPE の問題：[UVa 572 Oil Deposits の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva572_oil_deposits.py)（DFS でつながった油田を数える。私たちの解法、コメントは繁体字中国語）
# - 次のノートブックは `ch21-minimum-spanning-trees.ipynb` です：辺にコストをつけて、総コストができるだけ小さくなるようにすべての頂点をつなぎます。
