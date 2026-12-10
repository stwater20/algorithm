# %% [markdown]
# # 全点対最短路（All-Pairs Shortest Paths）
#
# サイトの解説記事：[全点対最短路](https://algorithm.sectools.tw/ja/graph/all-pairs-shortest-paths/)
#
# 1. min-plus 積で「辺を 1 本増やす」様子を見る
# 2. `floyd_warshall` を書く：3 重ループで、k をいちばん外側に
# 3. `get_path` を書く：`nxt` 表から経路を復元する
# 4. `transitive_closure` を書く：たどり着けるかどうかだけを調べる
# 5. `johnson` を書く：重みを付け替えて、ダイクストラ法でも負の辺を扱えるようにする
# 6. 挑戦：しきい値の距離以内にある都市がいちばん少ない都市（LeetCode 1334 のタイプ）
# 7. 小さな実験：k をいちばん内側に置くと、どれくらいの頻度で間違えるか？

# %% [include] _check.py

# %% [markdown]
# ## 1. 辺を 1 本増やす：min-plus 積
#
# このノートブックでは、グラフはたいてい **隣接行列** で表します。`w[i][j]` は辺 `i → j` の長さで、その辺がなければ `INF`、`w[i][i]` は 0 です。
# 辺の長さは負でもかまいませんが、第 5 節以外では、グラフに負閉路はないものとします。
#
# サイトの例には A–E の 5 つの頂点（番号 0–4）があります。行列と `w` の min-plus 積を 1 回とることが、「辺をもう 1 本使ってよくする」ことにあたります。
# 下では E から出発する行を表示して、辺の数の上限とともにどう変わるかを見てみます。

# %%
INF = float("inf")


def min_plus(a, b):
    """「総和」を「最小値」に、「掛け算」を「足し算」に置き換えた行列の積。"""
    n = len(a)
    return [[min(a[i][k] + b[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)]


def to_matrix(n, edges):
    """辺のリスト (u, v, w) を隣接行列にする。同じ 2 頂点の間に辺が何本かあるときは、いちばん短いものを残す。"""
    w = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, x in edges:
        if u != v:
            w[u][v] = min(w[u][v], x)
    return w


site_edges = [(0, 1, 7), (1, 0, 3), (0, 3, 2), (0, 4, 1), (4, 3, 3), (3, 2, 2), (2, 1, -1), (3, 1, 6)]
site_w = to_matrix(5, site_edges)
text = lambda x: "∞" if x == INF else str(x)

L = site_w
for m in range(1, 5):
    print(f"辺は最大 {m} 本：E から A..E =", " ".join(text(x) for x in L[4]))
    L = min_plus(L, site_w)

# %% [markdown]
# E から A への最短路 E → D → C → B → A は辺が 4 本なので、`m = 4` になってはじめて 7 が現れます。
# くり返し 2 乗（`L = min_plus(L, L)`）を使うと、辺の数の上限が毎回 2 倍になります：1、2、4、8……と、すぐに `n − 1` を超えます。

# %%
def apsp_by_squaring(w):
    n, m, L = len(w), 1, w
    while m < n - 1:
        L = min_plus(L, L)     # 辺が最大 2m 本 = 前後 2 つに分けて、それぞれ最大 m 本
        m *= 2
    return L


for row in apsp_by_squaring(site_w):
    print(" ".join(f"{text(x):>3}" for x in row))

# %% [markdown]
# ## 2. フロイド–ワーシャル法
#
# 中継点 `k` を 1 つずつ解禁していきます。各マス `(i, j)` について、「先に `k` へ行き、`k` から向かったほうが近くならないか？」と問いかけます。
#
# `floyd_warshall(w)` を完成させて、`(d, nxt)` を返してください。
#
# - `d[i][j]` は `i` から `j` への最短距離です（たどり着けなければ `INF`）。
# - `nxt[i][j]` は `i` から `j` へ向かうとき、最初の一歩で進む頂点です。たどり着けなければ `None`、`nxt[i][i]` は `i` です。
# - 渡された `w` は書き換えないでください（先にコピーしましょう）。
# - 忘れずに：`k` は必ずいちばん外側のループです。

# %% site
def floyd_warshall(w):
    """w は隣接行列（辺がなければ INF、対角線は 0）。(最短距離表 d, 最初の一歩の表 nxt) を返す。"""
    ### BEGIN SOLUTION
    n = len(w)
    d = [row[:] for row in w]          # 最初は辺を 1 本直接たどるしかない
    nxt = [[j if d[i][j] < INF else None for j in range(n)]
           for i in range(n)]
    for k in range(n):                 # k は必ずいちばん外側
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
                    nxt[i][j] = nxt[i][k]   # 新しい経路は、まず i から k までの部分をたどる
    return d, nxt
    ### END SOLUTION

# %% [markdown]
# テスト用の「力まかせの解」は、各 2 頂点の間の「同じ頂点を 2 度通らない」経路をすべてたどります。負閉路がなければ、最短路が同じ頂点を 2 度通ることはないので、これで十分です。
#
# ランダムに作るグラフに負閉路がないことは、どうやって保証するのでしょう？ まず各頂点に適当な数 `p` を選び、各辺の長さを「非負の数 + p[u] − p[v]」にします。
# 一周して戻ってくると `p` は足されて引かれて打ち消し合うので、閉路の長さはそれらの非負の数の和になり、負にはなりません。でも 1 本 1 本の辺は負になることがあります。
# （これはまさに、第 5 節のジョンソン法の「重みの付け替え」を逆向きに使っているのです！）

# %%
def brute_all_pairs(w):
    n = len(w)
    best = [[INF] * n for _ in range(n)]

    def walk(start, u, total, used):
        best[start][u] = min(best[start][u], total)
        for v in range(n):
            if v not in used and w[u][v] < INF:
                used.add(v)
                walk(start, v, total + w[u][v], used)
                used.remove(v)

    for s in range(n):
        walk(s, s, 0, {s})
    return best


def make_matrix(rng):
    n = rng.randint(1, 6)
    p = [rng.randint(-5, 5) for _ in range(n)]
    w = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.4:
                w[i][j] = rng.randint(0, 8) + p[i] - p[j]
    return (w,)


def fw_distances(w):
    return floyd_warshall(w)[0]


check(fw_distances, [
    (([[0]],), [[0]]),                                                       # 頂点が 1 つだけ
    (([[0, 5], [INF, 0]],), [[0, 5], [INF, 0]]),                             # 逆向きにはたどり着けない
    (([[0, 4, 5], [INF, 0, -2], [1, INF, 0]],), [[0, 4, 2], [-1, 0, -2], [1, 5, 0]]),   # サイトの練習問題
    ((site_w,), [[0, 3, 4, 2, 1], [3, 0, 7, 5, 4], [2, -1, 0, 4, 3], [4, 1, 2, 0, 5], [7, 4, 5, 3, 0]]),
], name="floyd_warshall")
check(fw_distances, random_cases(make_matrix, brute_all_pairs), name="floyd_warshall")

# %% [markdown]
# ## 3. 経路を復元する
#
# `get_path(nxt, i, j)` を完成させてください。`i` から `j` への経路（頂点の番号の並びで、先頭が `i`、最後が `j`）を返し、たどり着けなければ `[]` を返します。
# `i == j` のときの経路は `[i]` です。
#
# テストでは、あなたの `floyd_warshall` と `get_path` で経路を求め、経路に沿って辺の長さを足し合わせて、最短距離と一致するかを確かめます。

# %% site
def get_path(nxt, i, j):
    """floyd_warshall が返した nxt 表から、i から j への経路を復元する。たどり着けなければ [] を返す。"""
    ### BEGIN SOLUTION
    if nxt[i][j] is None:
        return []
    path = [i]
    while i != j:
        i = nxt[i][j]                  # 一歩ずつ j へ近づく
        path.append(i)
    return path
    ### END SOLUTION

# %%
def route_length(w, i, j):
    _, nxt = floyd_warshall(w)
    path = get_path(nxt, i, j)
    if not path:
        return INF
    if path[0] != i or path[-1] != j:
        return f"経路の始点か終点が違います：{path}"
    total = 0
    for a, b in zip(path, path[1:]):
        if w[a][b] == INF:
            return f"経路の中の {a} → {b} という辺はありません：{path}"
        total += w[a][b]
    return total


def make_route_case(rng):
    (w,) = make_matrix(rng)
    n = len(w)
    return (w, rng.randrange(n), rng.randrange(n))


check(route_length, [
    ((site_w, 0, 1), 3),          # A → D → C → B
    ((site_w, 4, 0), 7),          # E → D → C → B → A
    ((site_w, 2, 2), 0),          # 自分から自分へ
    (([[0, 5], [INF, 0]], 1, 0), INF),
], name="get_path")
check(route_length, random_cases(make_route_case, lambda w, i, j: brute_all_pairs(w)[i][j]), name="get_path")
try:
    path = get_path(floyd_warshall(site_w)[1], 0, 1)
    print("サイトの例での A から B への経路：", " → ".join("ABCDE"[x] for x in path))
except NotImplementedError:
    print("floyd_warshall と get_path を書き終えると、ここにサイトの例での A から B への経路が表示されます。")

# %% [markdown]
# ## 4. 推移閉包：だれがだれに行けるか
#
# `transitive_closure(adj)` を完成させてください。`adj[i][j]` が `True` なら、辺 `i → j` があります。
# `n × n` の真偽値の表を返し、`t[i][j]` で「`i` から `j` へたどり着けるか」を表します。自分自身へは必ずたどり着けます。
#
# やり方はフロイド–ワーシャル法と同じで、「最小値と足し算」を「または（or）とかつ（and）」に置き換えるだけです。

# %% site
def transitive_closure(adj):
    """adj[i][j] が True なら辺 i → j がある。だれがだれへ行けるかを返す（自分自身へは必ず行ける）。"""
    ### BEGIN SOLUTION
    n = len(adj)
    t = [[adj[i][j] or i == j for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            if t[i][k]:                # i から k へ行けるときだけ、k を経由する意味がある
                for j in range(n):
                    if t[k][j]:
                        t[i][j] = True
    return t
    ### END SOLUTION

# %%
def brute_closure(adj):
    n = len(adj)
    t = [[False] * n for _ in range(n)]
    for s in range(n):                 # 各頂点から 1 回ずつ DFS をする
        t[s][s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in range(n):
                if adj[u][v] and not t[s][v]:
                    t[s][v] = True
                    stack.append(v)
    return t


def make_adj(rng):
    n = rng.randint(1, 7)
    return ([[rng.random() < 0.25 for _ in range(n)] for _ in range(n)],)


T, F = True, False
check(transitive_closure, [
    (([[F]],), [[T]]),
    (([[F, T, F], [F, F, T], [F, F, F]],), [[T, T, T], [F, T, T], [F, F, T]]),    # 一本の鎖
    (([[F, T, F], [F, F, T], [T, F, F]],), [[T, T, T], [T, T, T], [T, T, T]]),    # 閉路：全員が行き来できる
    (([[F, F], [F, F]],), [[T, F], [F, T]]),                                     # 辺がない
])
check(transitive_closure, random_cases(make_adj, brute_closure))

# %% [markdown]
# おまけ：各行を 1 つの整数のビットとして持つと（`j` 番目のビットが `j` へ行けるかどうかを表します）、
# 「`i` から `k` へ行けるなら、`k` 行を `i` 行に合わせる」は `row[i] |= row[k]` の 1 行ですみます。書き換えてみて、頂点が 300 個のグラフで速さを比べてみましょう。

# %% [markdown]
# ## 5. ジョンソン法
#
# この節では、グラフを「辺のリスト」`(u, v, w)` で表します。頂点の番号は `0` から `n − 1` で、辺の長さは負でもよく、負閉路があることもあります。
# 先に道具を 2 つ用意しておきました。前の章の `bellman_ford`（負閉路があれば `None` を返す）と、`heapq` で書いた `dijkstra`（辺の長さは負であってはいけない）です。
#
# `johnson(n, edges)` を完成させてください。
#
# 1. 新しい頂点 `q = n` を加え、`q` から各頂点へ長さ 0 の辺を張って、`q` から `bellman_ford` を走らせて `h` を得ます。負閉路があれば `None` を返します。
# 2. 各辺の重みを付け替えます：`w + h[u] − h[v]`。これで、どの辺も ≥ 0 になります。
# 3. 各頂点 `a` から新しい辺の長さで `dijkstra` を走らせ、元の距離に戻します：`d̂(a, b) − h[a] + h[b]`。
#
# `n × n` の距離表を返してください（たどり着けなければ `INF`）。

# %%
import heapq


def bellman_ford(n, edges, s):
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
                changed = True
        if not changed:
            break
    for u, v, w in edges:
        if d[u] + w < d[v]:
            return None                # 始点から負閉路にたどり着ける
    return d


def dijkstra(n, edges, s):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [INF] * n
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        du, u = heapq.heappop(heap)
        if du > dist[u]:
            continue                   # 古くなった記録なので飛ばす
        for v, w in adj[u]:
            if du + w < dist[v]:
                dist[v] = du + w
                heapq.heappush(heap, (dist[v], v))
    return dist

# %% site
def johnson(n, edges):
    """edges は (u, v, w) のリストで、w は負でもよい。全頂点対の最短距離表を返す。負閉路があれば None を返す。"""
    ### BEGIN SOLUTION
    q = n                              # 新しく加える頂点 q
    extra = [(q, v, 0) for v in range(n)]
    h = bellman_ford(n + 1, edges + extra, q)
    if h is None:
        return None                    # 負閉路がある
    new_edges = [(u, v, w + h[u] - h[v])
                 for u, v, w in edges]           # どの辺も ≥ 0
    dist = []
    for a in range(n):
        dh = dijkstra(n, new_edges, a)
        dist.append([dh[b] - h[a] + h[b] for b in range(n)])
    return dist
    ### END SOLUTION

# %% [markdown]
# 力まかせの解：まず負閉路があるかどうかを調べ（各頂点から出発して、自分に戻ってくる合計が負の経路を探します）、なければ第 2 節の `brute_all_pairs` を使います。
# 今回のランダムなグラフは負閉路がないとは限らず、およそ 1 割に負閉路があります。

# %%
def brute_johnson(n, edges):
    w = to_matrix(n, edges)

    def negative_cycle_through(x):
        def dfs(u, total, used):
            for v in range(n):
                if w[u][v] == INF or v == u:
                    continue
                if v == x and total + w[u][v] < 0:
                    return True
                if v not in used:
                    used.add(v)
                    if dfs(v, total + w[u][v], used):
                        return True
                    used.remove(v)
            return False
        return dfs(x, 0, {x})

    if any(negative_cycle_through(x) for x in range(n)):
        return None
    return brute_all_pairs(w)


def make_edge_graph(rng):
    n = rng.randint(1, 6)
    edges = []
    for _ in range(rng.randint(0, 12)):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            edges.append((u, v, rng.randint(-3, 9)))
    return (n, edges)


check(johnson, [
    ((1, []), [[0]]),
    ((5, site_edges), [[0, 3, 4, 2, 1], [3, 0, 7, 5, 4], [2, -1, 0, 4, 3], [4, 1, 2, 0, 5], [7, 4, 5, 3, 0]]),
    ((3, [(0, 1, 2), (1, 2, -3)]), [[0, 2, -1], [INF, 0, -3], [INF, INF, 0]]),
    ((3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)]), None),            # 1 → 2 → 1 が負閉路
    ((4, [(0, 1, 2), (2, 3, -1), (3, 2, -1)]), None),           # 0 からたどり着けなくても、負閉路があることに変わりはない
])
check(johnson, random_cases(make_edge_graph, brute_johnson))

# %% [markdown]
# ## 6. 挑戦：しきい値の距離以内にある都市がいちばん少ない都市
#
# `n` 個の都市と、いくつかの**双方向**の道 `(u, v, w)` があります。`w` は正の整数です。各都市について、「最短距離が `threshold` 以下」のほかの都市がいくつあるかを数えます。
# その数がいちばん少ない都市を返してください。同じくらい少ない都市がいくつもあるときは、番号がいちばん大きいものを返します。
# これは LeetCode [1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/) のタイプの問題です。
#
# ヒント：双方向の道は、向きが逆の 2 本の辺です。頂点が多くない（数百個まで）なら、フロイド–ワーシャル法を 1 回走らせるだけで、必要な距離がすべて手に入ります。

# %%
def find_the_city(n, edges, threshold):
    """edges は双方向の道 (u, v, w)。しきい値以内の都市がいちばん少ない都市を返す。同数なら番号の大きいほう。"""
    ### BEGIN SOLUTION
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
        d[v][u] = min(d[v][u], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    best_city, best_count = -1, n + 1
    for i in range(n):
        count = sum(1 for j in range(n) if j != i and d[i][j] <= threshold)
        if count <= best_count:        # <= にしておくと、同数のときは後ろ（番号が大きいほう）が上書きする
            best_city, best_count = i, count
    return best_city
    ### END SOLUTION

# %%
def brute_city(n, edges, threshold):
    near = [set() for _ in range(n)]

    def walk(start, u, total, used):
        if total > threshold:
            return
        if u != start:
            near[start].add(u)
        for a, b, w in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in used:
                    used.add(y)
                    walk(start, y, total + w, used)
                    used.remove(y)

    for s in range(n):
        walk(s, s, 0, {s})
    fewest = min(len(near[i]) for i in range(n))
    return max(i for i in range(n) if len(near[i]) == fewest)


def make_city(rng):
    n = rng.randint(2, 6)
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    chosen = rng.sample(pairs, rng.randint(0, len(pairs)))
    return (n, [(u, v, rng.randint(1, 9)) for u, v in chosen], rng.randint(1, 15))


check(find_the_city, [
    ((3, [(0, 1, 2), (1, 2, 2)], 3), 2),                        # 真ん中の 1 は両側に届く。0 と 2 が同数なので 2
    ((3, [(0, 1, 2), (1, 2, 2)], 4), 2),                        # しきい値を広げると全員が行き来でき、同数なので最大の番号
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 5)], 2), 3),             # 3 はどの都市からも遠い
    ((2, [], 5), 1),                                             # 道がなく、どちらも近くの都市は 0 個
])
check(find_the_city, random_cases(make_city, brute_city))

# %% [markdown]
# ## 7. 小さな実験：k をいちばん内側に置く
#
# 3 重ループを `i`、`j`、`k` の順に書いても、プログラムは最後まで動きます。では、どれくらいの頻度で間違えるのでしょう？
# ランダムな 2000 個のグラフで試してみます。ついでに、「間違った版を何回かくり返す」とどうなるかも見てみましょう。

# %%
def wrong_order(w, repeat=1):
    n = len(w)
    d = [row[:] for row in w]
    for _ in range(repeat):
        for i in range(n):
            for j in range(n):
                for k in range(n):             # k がいちばん内側に来てしまった
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
    return d


rng = random.Random(23)
graphs = []
for _ in range(2000):
    n = rng.randint(4, 8)
    w = [[0 if i == j else (rng.randint(1, 9) if rng.random() < 0.3 else INF) for j in range(n)] for i in range(n)]
    graphs.append((w, apsp_by_squaring(w)))   # 辺の長さはすべて正なので、くり返し 2 乗は必ず正しい

for repeat in (1, 2, 3):
    bad = sum(wrong_order(w, repeat) != answer for w, answer in graphs)
    print(f"間違った順序で {repeat} 回実行：2000 個のグラフのうち {bad} 個で答えが間違っていました")

# %% [markdown]
# 1 回だけだと、かなりの割合のグラフで答えが間違います。間違えるのはどれも「途中でいくつもの頂点を経由する」経路です。くり返すたびに結果はよくなっていきます。
# 1 回くり返すごとに、すでに計算済みの道のりを少しずつ多くつなげられるからです。2019 年には、間違った順序でも 3 回くり返せば必ず正しい答えになる、と証明した論文まで出ています。
# とはいえ、そんなことをするより、最初から `k` をいちばん外側に置くほうがずっと簡単です。
#
# ## 次に学ぶこと
#
# - LeetCode：[1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1334_find_the_city_with_the_smallest_number_of_neighbors_at_a_threshold_distance.py)（フロイド–ワーシャル法。私たちの解法です。コメントは繁体字中国語）
# - CPE の問題：[UVa 10171 Meeting Prof. Miguel の私たちの解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10171_meeting_prof_miguel.py)（2 つのグラフでフロイド–ワーシャル法を 1 回ずつ走らせます。コメントは繁体字中国語）。CPE（台湾の大学生向けプログラミング能力検定）では UVa の問題が出題されます。
# - 前のノートブックは `ch22-shortest-paths.ipynb` です。ジョンソン法の最初のステップであるベルマン–フォード法は、そちらにあります。
# - 次のノートブックは `ch24-maximum-flow.ipynb` です。辺はもう長さではなく、どれだけ流せるかが決まった水道管になります。
