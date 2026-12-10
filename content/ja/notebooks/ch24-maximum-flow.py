# %% [markdown]
# # 最大フロー（Maximum Flow）
#
# サイトの解説記事：[最大フロー（Maximum Flow）](https://algorithm.sectools.tw/ja/graph/maximum-flow/)
#
# 1. フローネットワークをプログラムで表し、「フロー」がルールを守っているか確かめる
# 2. Edmonds–Karp 法を自分で書く：残余ネットワークで BFS を使って増加パスを探す
# 3. 最大フローから最小カットを見つける
# 4. チャレンジ：無向ネットワークの最大帯域（CPE でよく出るタイプ、UVa 820）
# 5. 小さな実験：わざと最悪の道を選ぶ vs. BFS で最短の道を選ぶ

# %% [include] _check.py

# %% [markdown]
# ## 0. ネットワークの表し方
#
# `n` 個の点（番号は 0 から n − 1）と、辺のリスト `edges = [(u, v, 容量), ...]` でフローネットワークを表します。
# 「フロー」は `edges` と同じ長さのリストで、`flow[k]` は k 番目の辺にどれだけ流れているかを表します。
#
# 下はサイトの「都市の水道網」です。0 がダム s、5 が街 t、1〜4 が A、B、C、D の四つのポンプ場です。
# `CITY_FLOW` は Edmonds–Karp 法が最後に見つけるフローで、総流量は 17 です。

# %%
CITY_N = 6
#        s→A        s→B         A→D        A→C         B→D        C→t        D→t         D→C
CITY = [(0, 1, 8), (0, 2, 10), (1, 4, 7), (1, 3, 10), (2, 4, 9), (3, 5, 7), (4, 5, 11), (4, 3, 3)]
CITY_FLOW = [8, 9, 5, 3, 9, 6, 11, 3]
NAMES = "sABCDt"

for (u, v, c), f in zip(CITY, CITY_FLOW):
    print(f"{NAMES[u]}→{NAMES[v]}：{f:>2} / {c:>2}")

# %% [markdown]
# ## 1. これは正しいフロー？
#
# フローは次の二つのルールを同時に守らなければなりません。
#
# - **容量制約**：どの辺の流量も `0 ≤ flow[k] ≤ 容量`。
# - **流量保存則**：s と t 以外のどの点でも、「流れ込む量の合計」と「流れ出る量の合計」が等しい。
#
# `flow_value` を書いてください。二つのルールを両方守っていれば、このフローの値（s から流れ出る量の合計から、s に流れ戻る量の合計を引いたもの）を返します。
# どちらかのルールが一か所でも破られていれば、`None` を返します。

# %%
def flow_value(n, edges, flow, s, t):
    """flow が正しければその値を、正しくなければ None を返す。"""
    ### BEGIN SOLUTION
    net = [0] * n                       # net[v]：流れ出る量の合計 − 流れ込む量の合計
    for (u, v, c), f in zip(edges, flow):
        if not 0 <= f <= c:
            return None                 # 容量制約に反している
        net[u] += f
        net[v] -= f
    for v in range(n):
        if v not in (s, t) and net[v] != 0:
            return None                 # 流量保存則に反している
    return net[s]
    ### END SOLUTION

# %%
def _flow_value_ref(n, edges, flow, s, t):
    if any(f < 0 or f > c for (_, _, c), f in zip(edges, flow)):
        return None
    for v in range(n):
        if v in (s, t):
            continue
        inflow = sum(f for (a, b, _), f in zip(edges, flow) if b == v)
        outflow = sum(f for (a, b, _), f in zip(edges, flow) if a == v)
        if inflow != outflow:
            return None
    return sum(f for (a, _, _), f in zip(edges, flow) if a == s) - sum(f for (_, b, _), f in zip(edges, flow) if b == s)


def _random_flow_case(rng):
    """ランダムなネットワークに、ランダムな道を何本か選んで水を流す（だから多くの場合は正しいフロー）。ときどき、わざと一本の辺を壊す。"""
    n = rng.randint(3, 7)
    edges = [(u, v, rng.randint(1, 9)) for u in range(n) for v in range(n) if u != v and rng.random() < 0.4]
    flow = [0] * len(edges)
    for _ in range(rng.randint(0, 4)):
        v, used = 0, set()
        path = []
        while v != n - 1:
            options = [k for k, (a, b, c) in enumerate(edges) if a == v and b not in used and flow[k] < c]
            if not options:
                path = []
                break
            k = rng.choice(options)
            used.add(v)
            path.append(k)
            v = edges[k][1]
        if path:
            amount = min(edges[k][2] - flow[k] for k in path)
            for k in path:
                flow[k] += amount
    if edges and rng.random() < 0.3:
        flow[rng.randrange(len(edges))] += rng.choice([-1, 1])
    return (n, edges, flow, 0, n - 1)


check(flow_value, [
    ((CITY_N, CITY, CITY_FLOW, 0, 5), 17),
    ((CITY_N, CITY, [0] * 8, 0, 5), 0),
    ((CITY_N, CITY, [8, 9, 5, 3, 9, 6, 11, 4], 0, 5), None),     # D→C の容量は 3 しかない
    ((CITY_N, CITY, [8, 9, 5, 3, 9, 5, 11, 3], 0, 5), None),     # C に 6 入って 5 出る：保存されていない
    ((3, [(0, 1, 4), (1, 2, 4)], [-1, -1], 0, 2), None),         # 流量は負にできない
    ((2, [(0, 1, 5), (1, 0, 5)], [5, 2], 0, 1), 3),               # s に流れ戻る水は差し引く
])
check(flow_value, random_cases(_random_flow_case, _flow_value_ref))

# %% [markdown]
# ## 2. Edmonds–Karp 法
#
# まず、ネットワークを**残余ネットワーク**に書き直します。各辺 `k` を二本の「残余辺」に分けます。
# 番号 `2k` は順方向（あとどれだけ流せるか）、番号 `2k + 1` は逆方向（すでにどれだけ流したか、つまりどれだけ戻せるか）です。
# 二本の残余辺は互いに「相棒」で、`e ^ 1` が `e` の相棒です（`^` はビットごとの XOR で、ちょうど 2k と 2k + 1 を入れ替えます）。
#
# 下の `build_residual` は、もう書いてあります。

# %% site
from collections import deque


def build_residual(n, edges):
    """(graph, to, cap) を返す：graph[u] は u から出る残余辺の番号、to[e] は残余辺 e の行き先、cap[e] はあとどれだけ流せるか。"""
    graph = [[] for _ in range(n)]
    to, cap = [], []
    for u, v, c in edges:
        graph[u].append(len(to)); to.append(v); cap.append(c)    # 2k：順方向。最初は c 流せる
        graph[v].append(len(to)); to.append(u); cap.append(0)    # 2k + 1：逆方向。最初は戻せる水がない
    return graph, to, cap

# %% [markdown]
# 次に `augment_once` を書いてください。残余ネットワークで `s` から **BFS** を使い、`t` までの道を探します（通れるのは `cap[e] > 0` の残余辺だけです）。
#
# - 見つからなければ 0 を返します。
# - 見つかったら、道の上でいちばん小さい `cap[e]`（ボトルネック `b`）を求め、道に沿って各残余辺を `cap[e] -= b`、その相棒を `cap[e ^ 1] += b` として、最後に `b` を返します。
#
# ヒント：BFS の途中で `parent[v] = e` として「v にはどの残余辺で着いたか」を覚えておき、あとで t から `to[e ^ 1]` をたどって s まで戻ります。
#
# これができれば、`max_flow` は `augment_once` が 0 を返すまで呼び続けるだけです。

# %% site
def augment_once(graph, to, cap, s, t):
    """BFS で最短の増加パスを探して水を流し、流した量を返す（見つからなければ 0）。cap を直接書き換える。"""
    ### BEGIN SOLUTION
    parent = [-1] * len(graph)       # parent[v]：v に着くのに使った残余辺。-1 はまだ着いていない
    parent[s] = -2
    queue = deque([s])               # s から BFS を始める
    while queue and parent[t] == -1:
        u = queue.popleft()
        for e in graph[u]:
            v = to[e]
            if cap[e] > 0 and parent[v] == -1:
                parent[v] = e
                queue.append(v)
    if parent[t] == -1:
        return 0                     # 残余ネットワークで t に着けない：増加パスはもうない
    path, v = [], t
    while v != s:                    # parent をたどって s まで戻る
        path.append(parent[v])
        v = to[parent[v] ^ 1]
    b = min(cap[e] for e in path)    # ボトルネック
    for e in path:
        cap[e] -= b                  # この向きの空きが b 減る
        cap[e ^ 1] += b              # 逆向きに b 戻せるようになる
    return b
    ### END SOLUTION


def max_flow(n, edges, s, t):
    """Edmonds–Karp 法：最短の増加パスを、見つからなくなるまで探し続ける。"""
    graph, to, cap = build_residual(n, edges)
    total = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            return total
        total += b

# %% [markdown]
# テストの「正解」は、最大フロー最小カット定理から作ります。最大フローは、すべてのカットの中でいちばん小さい容量と等しいからです。
# ネットワークが小さければ、「どの点を s と同じ側に入れるか」の分け方をすべて試せます。これが総当たりの解です。

# %%
def brute_min_cut(n, edges, s, t):
    """s が S に、t が T に入る分け方をすべて試し、いちばん小さいカットの容量を返す。"""
    others = [v for v in range(n) if v not in (s, t)]
    best = None
    for mask in range(1 << len(others)):
        side = {s} | {v for i, v in enumerate(others) if mask >> i & 1}
        capacity = sum(c for u, v, c in edges if u in side and v not in side)
        best = capacity if best is None else min(best, capacity)
    return best


def _random_network(rng):
    n = rng.randint(2, 7)
    edges = [(u, v, rng.randint(0, 9)) for u in range(n) for v in range(n) if u != v and rng.random() < 0.45]
    edges += [(u, v, rng.randint(1, 5)) for u, v, _ in edges if rng.random() < 0.15]   # ときどき平行な辺もある
    return (n, edges, 0, n - 1)


UNDO = [(0, 1, 5), (0, 2, 4), (1, 4, 5), (1, 3, 6), (2, 4, 6), (3, 5, 6), (4, 5, 5)]
TRAP = [(0, 1, 100), (0, 2, 100), (1, 2, 1), (1, 3, 100), (2, 3, 100)]
check(max_flow, [
    ((CITY_N, CITY, 0, 5), 17),
    ((6, UNDO, 0, 5), 9),                              # A→D の水を戻さないと 9 にならない
    ((4, TRAP, 0, 3), 200),
    ((3, [(0, 1, 5)], 0, 2), 0),                       # そもそも t に着けない
    ((2, [(0, 1, 3), (0, 1, 4)], 0, 1), 7),            # 平行な二本の辺
    ((3, [(0, 1, 4), (1, 0, 4), (1, 2, 3)], 0, 2), 3), # 向きが逆の二本の辺
])
check(max_flow, random_cases(_random_network, brute_min_cut))

# %% [markdown]
# ### ちょっとした応用：水源が複数、行き先も複数
#
# 二つの倉庫（0、1）から二つの店舗（4、5）へ、中継所 2、3 を通って商品を送ります。
# 各倉庫へつながる「スーパーソース」8 と、各店舗からつながる「スーパーシンク」9 を加え、容量をとても大きな数にすれば、s も t も一つずつの問題に戻ります。

# %%
roads = [(0, 2, 6), (0, 3, 2), (1, 3, 5), (2, 4, 4), (2, 5, 3), (3, 5, 6), (3, 4, 1)]
BIG = 10 ** 9
super_edges = roads + [(8, 0, BIG), (8, 1, BIG), (4, 9, BIG), (5, 9, BIG)]
try:
    print("二つの倉庫から一緒に出荷すると、店舗に一日で届けられる最大量：", max_flow(10, super_edges, 8, 9))
except NotImplementedError:
    print("✏️ 先に上の augment_once を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# ## 3. 最大フローから最小カットを見つける
#
# 最大フローを求め終えると、残余ネットワークでは s から t へもう行けません。「s からまだたどり着ける点」を集めて S とし、それ以外の点を T とします。
# S から T へまたがる辺はすべていっぱいで、その容量の合計はちょうど最大フローと等しくなります。これが最小カットです。
#
# `min_cut` を書いて、`(最大フローの値, S)` を返してください。`S` は `set` です。上の `build_residual` と `augment_once` をそのまま使ってかまいません。

# %% site
def min_cut(n, edges, s, t):
    """(最大フローの値, S) を返す：S は最大フローを求めたあとの残余ネットワークで、s からたどり着ける点。"""
    ### BEGIN SOLUTION
    graph, to, cap = build_residual(n, edges)
    total = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            break
        total += b
    side, stack = {s}, [s]              # 最後の残余ネットワークで、s からどこまで行けるか調べる
    while stack:
        u = stack.pop()
        for e in graph[u]:
            if cap[e] > 0 and to[e] not in side:
                side.add(to[e])
                stack.append(to[e])
    return total, side
    ### END SOLUTION

# %%
def min_cut_is_right(n, edges, s, t):
    """min_cut の答えを確かめる：値が総当たりの最小カットと等しく、S は s を含み t を含まず、S というカットの容量がその値と等しい。"""
    value, side = min_cut(n, edges, s, t)
    capacity = sum(c for u, v, c in edges if u in side and v not in side)
    return value == brute_min_cut(n, edges, s, t) and s in side and t not in side and capacity == value


check(min_cut, [((CITY_N, CITY, 0, 5), (17, {0, 2})), ((6, UNDO, 0, 5), (9, {0}))])
check(min_cut_is_right, random_cases(_random_network, lambda n, edges, s, t: True), name="min_cut")

# %% [markdown]
# ## 4. チャレンジ：無向ネットワークの最大帯域
#
# これは CPE（台湾の大学生向けプログラミング能力検定）でよく出るタイプの問題です（[UVa 820 - Internet Bandwidth](https://onlinejudge.org/external/8/820.pdf)）。
# ネットワークに `n` 台のコンピュータ（番号 1〜n）と、いくつかの**双方向**の回線 `(u, v, 帯域)` があります。データは回線をどちらの向きにも流れますが、
# 両方向を合わせて帯域を超えることはできません。同じ二台のあいだに回線が何本もあることもあります。`s` から `t` へ同時に最大どれだけのデータを送れるかを求めてください。
#
# ヒント：双方向の回線一本は、容量がどちらも帯域に等しい、向きが逆の有向辺二本と考えられます。
# 両方向にデータが流れたとしても打ち消し合えばよいだけなので、こう書き直しても答えが大きくなりすぎることはありません。

# %%
def bandwidth(n, s, t, links):
    """n 台のコンピュータ（番号 1..n）、links は双方向の回線 (u, v, 帯域) のリスト。s から t への最大帯域を返す。"""
    ### BEGIN SOLUTION
    edges = []
    for u, v, c in links:
        edges.append((u - 1, v - 1, c))     # 双方向：それぞれの向きに有向辺を一本ずつ
        edges.append((v - 1, u - 1, c))
    return max_flow(n, edges, s - 1, t - 1)
    ### END SOLUTION

# %%
def _brute_bandwidth(n, s, t, links):
    """無向ネットワークの最小カット：両側をまたぐ回線は、向きに関係なくすべて容量に数える。"""
    others = [v for v in range(1, n + 1) if v not in (s, t)]
    best = None
    for mask in range(1 << len(others)):
        side = {s} | {v for i, v in enumerate(others) if mask >> i & 1}
        capacity = sum(c for u, v, c in links if (u in side) != (v in side))
        best = capacity if best is None else min(best, capacity)
    return best


def _random_links(rng):
    n = rng.randint(2, 7)
    links = [(rng.randint(1, n), rng.randint(1, n), rng.randint(1, 20)) for _ in range(rng.randint(0, 12))]
    links = [(u, v, c) for u, v, c in links if u != v]
    s, t = rng.sample(range(1, n + 1), 2)
    return (n, s, t, links)


check(bandwidth, [
    ((4, 1, 4, [(1, 2, 12), (1, 3, 7), (2, 3, 4), (2, 4, 6), (3, 4, 15)]), 17),
    ((2, 1, 2, [(1, 2, 3), (2, 1, 4)]), 7),          # 同じ二台のあいだに回線が二本
    ((3, 3, 1, [(1, 2, 9)]), 0),                     # 3 番のコンピュータはどの回線にもつながっていない
    ((3, 1, 3, [(1, 2, 6), (2, 3, 4), (1, 3, 1)]), 5),
])
check(bandwidth, random_cases(_random_links, _brute_bandwidth))

# %% [markdown]
# ## 5. 小さな実験：道の選び方が悪いと、どれだけ遅くなる？
#
# Ford–Fulkerson 法は「増加パスが見つかったら流す」と言うだけで、どれを選ぶかは決めていません。
# 下の `worst_path_flow` は、毎ラウンドすべての増加パスを列挙して、**わざとボトルネックがいちばん小さいもの**を選びます。
# 比べる相手は Edmonds–Karp 法の BFS です。ネットワークはサイトの「経路を適当に選ぶと遅くなる例」で、容量だけ 1000 に大きくしてあります。

# %%
def simple_paths(graph, to, cap, s, t):
    """残余ネットワークで、s から t まで同じ点を二度通らない道をすべて列挙する（各道は残余辺の番号のリスト）。"""
    out, path, seen = [], [], {s}

    def dfs(u):
        if u == t:
            out.append(list(path))
            return
        for e in graph[u]:
            if cap[e] > 0 and to[e] not in seen:
                seen.add(to[e]); path.append(e)
                dfs(to[e])
                seen.discard(to[e]); path.pop()

    dfs(s)
    return out


def worst_path_flow(n, edges, s, t):
    graph, to, cap = build_residual(n, edges)
    total = rounds = 0
    while True:
        paths = simple_paths(graph, to, cap, s, t)
        if not paths:
            return total, rounds
        p = min(paths, key=lambda p: min(cap[e] for e in p))   # わざと最悪のものを選ぶ
        b = min(cap[e] for e in p)
        for e in p:
            cap[e] -= b
            cap[e ^ 1] += b
        total += b
        rounds += 1


def bfs_flow(n, edges, s, t):
    graph, to, cap = build_residual(n, edges)
    total = rounds = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            return total, rounds
        total += b
        rounds += 1


big_trap = [(0, 1, 1000), (0, 2, 1000), (1, 2, 1), (1, 3, 1000), (2, 3, 1000)]
value, rounds = worst_path_flow(4, big_trap, 0, 3)
print(f"わざと最悪の道を選ぶ：最大フロー {value}、{rounds} ラウンドかかった")
try:
    value, rounds = bfs_flow(4, big_trap, 0, 3)
    print(f"Edmonds–Karp 法（BFS）：最大フロー {value}、{rounds} ラウンドかかった")
except NotImplementedError:
    print("✏️ 先に上の augment_once を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# 答えは同じなのに、片方は 2000 ラウンド、もう片方はたった 2 ラウンドです。Ford–Fulkerson 法のラウンド数は「最大フローの値」と同じくらいまで増えることがあり、
# 容量が大きいととても遅くなりえます。Edmonds–Karp 法は毎回通る辺がいちばん少ない道を選ぶので、ラウンド数は多くても O(VE) で、容量の大きさには関係しません。
#
# ## 次のステップ
#
# - CPE の問題：[UVa 820 の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva820_internet_bandwidth.py)（コメントは中国語）
# - 次のノートブックは `ch25-bipartite-matching.ipynb` です。最大フローを「ペア作り」に使い、さらにマッチングのために作られたアルゴリズムをいくつか紹介します。
