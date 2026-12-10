# %% [markdown]
# # ダイクストラ法（最短経路アルゴリズム）
#
# サイトの解説記事：[ダイクストラ法](https://algorithm.sectools.tw/ja/graph/dijkstra/)
#
# 1. 文字でダイクストラ法を見る：優先度付きキューの中で何が起きているか
# 2. `dijkstra` を書く：`heapq` と「遅延削除」を使う
# 3. `shortest_path` を書く：`prev` を使って経路を復元する
# 4. `grid_min_cost` を書く：マスごとにコストがある地図
# 5. チャレンジ：いちばん楽な登山ルート（LeetCode 1631 のタイプ）
# 6. 小さな実験：優先度付きキュー版と「毎回全部を調べる」版はどれくらい違うか

# %% [include] _check.py

# %% [markdown]
# ## 1. まずはダイクストラ法の動きを見てみよう
#
# このノートブックでは、グラフを「隣接リスト」で表します。`adj[u]` は list で、その中の `(v, w)` は「`u` から `v` への長さ `w` の辺」を表します。
# 下は、サイトの図解に出てくる 6 地点の地図です（A=0、B=1、…、F=5）。道は双方向なので、どの道も両側のリストに入れます。
#
# Python の `heapq` は「最小ヒープ」で、`heappop` は毎回いちばん小さいものを取り出します。入れるのは `(距離, 頂点)` なので、
# 取り出されるのはいつも、いま距離がいちばん小さい頂点です。
#
# `heapq` には「入っているデータの距離を小さく書き換える」操作がありません。そこでよく使うのが次の書き方です。距離が小さくなったら、新しいデータをもう一つそのまま入れてしまいます。
# あとで古いほうを取り出したとき、その距離が記録より大きければ、古くなったデータだと分かるので、読み飛ばせばよいのです。これを**遅延削除（lazy deletion）**といいます。

# %%
import heapq

INF = float("inf")


def undirected(n, roads):
    adj = [[] for _ in range(n)]
    for u, v, w in roads:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


town = undirected(6, [(0, 1, 4), (0, 3, 1), (3, 1, 2), (3, 4, 7), (1, 4, 3), (1, 2, 6), (4, 2, 1), (2, 5, 2), (4, 5, 5)])
NAMES = "ABCDEF"


def dijkstra_trace(adj, s):
    dist = [INF] * len(adj)
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            print(f"({d}, {NAMES[u]}) を取り出す：{NAMES[u]} はもう {dist[u]} で処理済み。古いデータなので読み飛ばす")
            continue
        print(f"({d}, {NAMES[u]}) を取り出す：{NAMES[u]} の最短距離は {d} に確定")
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
                print(f"    {NAMES[u]} を通って {NAMES[v]} へ：{d} + {w} = {d + w}。更新してヒープに入れる")
    print("答え：", "  ".join(f"{NAMES[k]}={dist[k]}" for k in range(len(adj))))


dijkstra_trace(town, 0)

# %% [markdown]
# ## 2. `dijkstra` を書いてみよう
#
# `dijkstra(n, adj, s)` を完成させてください。長さ `n` の list を返し、その `v` 番目には `s` から `v` までの最短距離を入れます。たどり着けない頂点は `INF` にします。
# 辺の長さはすべて 0 以上です。上と同じやり方で、ヒープには `(距離, 頂点)` を入れ、取り出したらまず古いデータかどうかを確かめます。

# %% site
def dijkstra(n, adj, s):
    """adj[u] は (v, w) のリストで、w >= 0。s から各頂点までの最短距離を返す（たどり着けない頂点は INF）。"""
    ### BEGIN SOLUTION
    dist = [INF] * n
    dist[s] = 0
    heap = [(0, s)]                          # (いまの距離, 頂点)
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                         # 古いデータ：u はもっと短い距離で処理済み
        for v, w in adj[u]:
            if d + w < dist[v]:              # 緩和：u を通って v へ行くほうが近い
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))   # 古いものは消さずに、新しいものを入れる
    return dist
    ### END SOLUTION

# %% [markdown]
# テストの比較用には、いちばん素朴なベルマン–フォード法（Bellman–Ford）を使います。すべての辺の緩和を n − 1 回くり返すだけです。遅いですが、優先度付きキューがいらないので、まず間違えません。

# %%
def slow_shortest(n, adj, s):
    dist = [INF] * n
    dist[s] = 0
    for _ in range(n - 1):
        for u in range(n):
            for v, w in adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
    return dist


def make_graph(rng):
    n = rng.randint(1, 8)
    adj = [[] for _ in range(n)]
    for _ in range(rng.randint(0, 16)):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            adj[u].append((v, rng.randint(0, 9)))   # 長さ 0 もありうるし、平行な辺が何本もあることもある
    return (n, adj, rng.randrange(n))


check(dijkstra, [
    ((1, [[]], 0), [0]),
    ((6, town, 0), [0, 3, 7, 1, 6, 9]),                          # サイトの図解の地図、A から出発
    ((6, town, 5), [9, 6, 2, 8, 3, 0]),                          # F から出発
    ((3, [[(1, 5)], [], []], 0), [0, 5, INF]),                   # たどり着けない頂点がある
    ((3, [[(1, 0)], [(2, 0)], []], 0), [0, 0, 0]),               # 長さ 0 の辺
    ((2, [[(1, 7), (1, 2)], []], 0), [0, 2]),                    # 平行な二本の辺。短いほうを使う
])
check(dijkstra, random_cases(make_graph, slow_shortest))

# %% [markdown]
# ## 3. 経路を復元する
#
# 距離が分かるだけでなく、どう進めばいいかも知りたいですよね。そのために `prev[v]` も記録します。緩和に成功して `dist[v]` を更新するたびに、
# 「最短経路の上で、`v` の一つ前の頂点は `u`」と書いておくのです。最後に、終点から `prev` をたどって始点まで戻り、順番を逆にします。
#
# それから、終点を取り出した時点でその距離は確定するので、そこで早めに終わってかまいません。
#
# `shortest_path(n, adj, s, t)` を完成させてください。`(距離, 経路)` を返します。経路は `s` から `t` までに通る頂点の並びです。たどり着けないときは `(INF, [])` を返します。

# %% site
def shortest_path(n, adj, s, t):
    """(最短距離, s から t への経路) を返す。たどり着けないときは (INF, []) を返す。"""
    ### BEGIN SOLUTION
    dist = [INF] * n
    prev = [-1] * n                          # prev[v]：最短経路の上で v の一つ前の頂点
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        if u == t:
            break                            # 終点を取り出した時点で距離は確定。早めに終われる
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    if dist[t] == INF:
        return INF, []
    path = [t]
    while path[-1] != s:                     # prev をたどって終点から始点へ戻る
        path.append(prev[path[-1]])
    return dist[t], path[::-1]
    ### END SOLUTION

# %% [markdown]
# 最短経路は一本とは限らないので、テストでは私たちと同じ経路であることは求めません。代わりに次のことを確かめます。
# 経路が本当に `s` から `t` まで続いていること、どの一歩にも辺があること、長さの合計が返した距離と等しいこと、そしてその距離が最短であること。

# %%
def path_check(n, adj, s, t):
    dist, path = shortest_path(n, adj, s, t)
    if dist == INF:
        return "到達不能" if path == [] else f"たどり着けないときは経路が空のはずですが、{path} が返ってきました"
    if not path or path[0] != s or path[-1] != t:
        return f"経路は {s} から始まって {t} で終わるはずですが、{path} が返ってきました"
    total = 0
    for a, b in zip(path, path[1:]):
        lengths = [w for v, w in adj[a] if v == b]
        if not lengths:
            return f"{a} と {b} の間に辺がないので、経路 {path} は通れません"
        total += min(lengths)
    if total != dist:
        return f"経路 {path} の長さは {total} で、返した距離 {dist} と違います"
    return dist


def expected_path(n, adj, s, t):
    d = slow_shortest(n, adj, s)[t]
    return "到達不能" if d == INF else d


def make_path_case(rng):
    n, adj, s = make_graph(rng)
    return (n, adj, s, rng.randrange(n))


check(path_check, [
    ((6, town, 0, 5), 9),                    # A → D → B → E → C → F
    ((6, town, 2, 2), 0),                    # 始点がそのまま終点
    ((3, [[(1, 5)], [], []], 0, 2), "到達不能"),
], name="shortest_path")
check(path_check, random_cases(make_path_case, expected_path), name="shortest_path")
try:
    print("A から F へのルート：", " → ".join(NAMES[k] for k in shortest_path(6, town, 0, 5)[1]))
except NotImplementedError:
    print("✏️ 先に上の shortest_path を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 4. マスごとにコストがある地図
#
# `grid` は地図で、各マスの数字は「そのマスに踏み込むときに払うコスト」です（どれも 0 以上）。たとえば、ぬかるみはアスファルトより歩きにくい、というイメージです。
# 左上から出発し（出発点のマスの分も払います）、一回に上下左右へ一マスずつ進めます。右下まで行くのに、最小でいくら払えばよいでしょうか。
#
# 四方向に動けるので、「右か下にだけ進む」動的計画法は使えません。各マスを頂点とし、
# 隣のマスに踏み込むコストを辺の長さと考えれば、ダイクストラ法の問題になります。ヒープには `(いまのコスト, 行, 列)` を入れるだけでよく、グラフを実際に作る必要はありません。

# %%
def grid_min_cost(grid):
    """左上から右下まで行くときの最小の合計コストを返す（出発点と終点のマスも数える）。"""
    ### BEGIN SOLUTION
    rows, cols = len(grid), len(grid[0])
    cost = [[INF] * cols for _ in range(rows)]
    cost[0][0] = grid[0][0]
    heap = [(grid[0][0], 0, 0)]
    while heap:
        c, r, k = heapq.heappop(heap)
        if c > cost[r][k]:
            continue                                     # 古いデータ
        if (r, k) == (rows - 1, cols - 1):
            return c                                     # 終点を取り出した時点で確定
        for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nk = r + dr, k + dk
            if 0 <= nr < rows and 0 <= nk < cols and c + grid[nr][nk] < cost[nr][nk]:
                cost[nr][nk] = c + grid[nr][nk]
                heapq.heappush(heap, (cost[nr][nk], nr, nk))
    return cost[rows - 1][cols - 1]
    ### END SOLUTION

# %%
def slow_grid(grid):
    """比較用：表全体がもう変わらなくなるまで、各マスの緩和をくり返す。"""
    rows, cols = len(grid), len(grid[0])
    cost = [[INF] * cols for _ in range(rows)]
    cost[0][0] = grid[0][0]
    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for k in range(cols):
                for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nk = r + dr, k + dk
                    if 0 <= nr < rows and 0 <= nk < cols and cost[r][k] + grid[nr][nk] < cost[nr][nk]:
                        cost[nr][nk] = cost[r][k] + grid[nr][nk]
                        changed = True
    return cost[rows - 1][cols - 1]


check(grid_min_cost, [
    (([[7]],), 7),
    (([[1, 2, 3]],), 6),
    (([[1, 9], [1, 1]],), 3),
    (([[1, 1, 1], [9, 9, 1], [1, 1, 1], [1, 9, 9], [1, 1, 1]],), 11),   # 左へ折り返す、へびのようなルート
])
def make_grid(rng):
    rows, cols = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.choice([0, 1, 1, 2, 5, 9]) for _ in range(cols)] for _ in range(rows)],)


check(grid_min_cost, random_cases(make_grid, slow_grid))

# %% [markdown]
# ## 5. チャレンジ：いちばん楽な登山ルート
#
# `heights` は高さの地図です。ルートの「きつさ」は、一歩ずつのコストを足したものではなく、**ルート上で隣り合う二マスの高さの差の最大値**です。
# 途中に一か所でも急な坂があれば、そのルート全体がきつい、という考え方です。左上から右下へ行くとき、いちばん楽なルートのきつさはいくつでしょうか。
# これは LeetCode [1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/) のタイプの問題です。
#
# ヒント：ダイクストラ法が正しく動くのは、「経路を延ばしても、コストは大きくなるか変わらないかのどちらか」だからです。「足し算」を「最大値をとる」に置き換えても、この性質はそのまま成り立ちます。
# なので、いつも通り毎回コストがいちばん小さいマスを取り出し、`max(いまのコスト, この一歩の高さの差)` で隣のマスを緩和すればよいのです。

# %%
def minimum_effort(heights):
    """左上から右下へ行くとき、いちばん楽なルートのきつさ（ルート上で隣り合う二マスの高さの差の最大値）を返す。"""
    ### BEGIN SOLUTION
    rows, cols = len(heights), len(heights[0])
    effort = [[INF] * cols for _ in range(rows)]
    effort[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        e, r, k = heapq.heappop(heap)
        if e > effort[r][k]:
            continue
        if (r, k) == (rows - 1, cols - 1):
            return e
        for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nk = r + dr, k + dk
            if 0 <= nr < rows and 0 <= nk < cols:
                cand = max(e, abs(heights[nr][nk] - heights[r][k]))   # コストは「いちばん急な一歩」
                if cand < effort[nr][nk]:
                    effort[nr][nk] = cand
                    heapq.heappush(heap, (cand, nr, nk))
    return effort[rows - 1][cols - 1]
    ### END SOLUTION

# %%
def slow_effort(heights):
    """比較用：しきい値を小さい順に試し、「高さの差がしきい値以下」の一歩だけで終点まで行けるかを調べる。"""
    rows, cols = len(heights), len(heights[0])
    steps = {0}
    for r in range(rows):
        for k in range(cols):
            if r + 1 < rows:
                steps.add(abs(heights[r + 1][k] - heights[r][k]))
            if k + 1 < cols:
                steps.add(abs(heights[r][k + 1] - heights[r][k]))
    for limit in sorted(steps):
        seen, stack = {(0, 0)}, [(0, 0)]
        while stack:
            r, k = stack.pop()
            for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nk = r + dr, k + dk
                if (0 <= nr < rows and 0 <= nk < cols and (nr, nk) not in seen
                        and abs(heights[nr][nk] - heights[r][k]) <= limit):
                    seen.add((nr, nk))
                    stack.append((nr, nk))
        if (rows - 1, cols - 1) in seen:
            return limit


check(minimum_effort, [
    (([[5]],), 0),
    (([[1, 3, 5]],), 2),
    (([[1, 8], [2, 3]],), 1),                          # 下へ進んでから右へ。どの一歩も差は 1
    (([[1, 2, 9], [9, 3, 9], [9, 4, 5]],), 1),         # 1 → 2 → 3 → 4 → 5 の小道をたどる
])
def make_heights(rng):
    rows, cols = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.randint(0, 12) for _ in range(cols)] for _ in range(rows)],)


check(minimum_effort, random_cases(make_heights, slow_effort))

# %% [markdown]
# 同じ考え方で、「成功する確率がいちばん高い」ルートを探すこともできます（LeetCode 1514）。確率は掛けるほど小さくなり、大きくなることはありません。
# なので「最小の距離」を「最大の確率」に置き換え、取り出すときは確率がいちばん大きいものを選べばよいのです（`heapq` は最小ヒープなので、入れるときにマイナスをつけます）。
#
# ## 6. 小さな実験：最小値を見つける二つの方法
#
# サイトでも触れたように、「いちばん近い頂点」を見つける方法は二つあります。優先度付きキューを使う方法と、毎回すべての頂点を調べる方法です。
# 辺が少ないグラフでは優先度付きキューのほうがずっと速く、ほとんどすべての二頂点の間に辺があるグラフでは、両者はあまり変わりません。

# %%
import time


def dijkstra_scan(n, adj, s):
    """毎回すべての頂点を調べて最小値を探す版。O(V²)。"""
    dist = [INF] * n
    dist[s] = 0
    done = [False] * n
    for _ in range(n):
        u = min((k for k in range(n) if not done[k]), key=lambda k: dist[k])
        if dist[u] == INF:
            break
        done[u] = True
        for v, w in adj[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


rng = random.Random(22)
n = 1500
sparse = [[(rng.randrange(n), rng.randint(1, 50)) for _ in range(4)] for _ in range(n)]
try:
    t0 = time.perf_counter()
    a = dijkstra(n, sparse, 0)
    t1 = time.perf_counter()
    b = dijkstra_scan(n, sparse, 0)
    t2 = time.perf_counter()
    print(f"頂点 {n} 個、辺 {4 * n} 本：優先度付きキュー {1000 * (t1 - t0):.1f} ミリ秒、毎回全部を調べる版 {1000 * (t2 - t1):.1f} ミリ秒。答えは同じ？ {a == b}")
except NotImplementedError:
    print("✏️ 先に上の dijkstra を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 次に学ぶこと
#
# - LeetCode：[743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py)、[1631. Path With Minimum Effort](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1631_path_with_minimum_effort.py)、[1514. Path with Maximum Probability](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1514_path_with_maximum_probability.py)
#   （どれも私たちの解法です。コメントは繁体字中国語）
# - CPE（台湾の大学生向けプログラミング能力検定）の問題：[UVa 10986 Sending email の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10986_sending_email.py)（私たちの解法、コメントは繁体字中国語）
# - 次のノートブックは `ch22-shortest-paths.ipynb` です：辺の長さがマイナスになりうるときはどうするか。ベルマン–フォード法、DAG、差分制約を扱います。
