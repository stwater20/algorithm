# %% [markdown]
# # 単一始点最短路（Single-Source Shortest Paths）
#
# サイトの解説記事：[単一始点最短路](https://algorithm.sectools.tw/ja/graph/shortest-paths/)
#
# 1. 「緩和」を文字で見る：推定値が一歩ずつ小さくなっていく様子
# 2. `bellman_ford` を自分で書く：負の辺があってもよく、負閉路も見つけ出す
# 3. `dag_shortest_paths` を自分で書く：有向非巡回グラフなら、トポロジカル順序で 1 回たどるだけ
# 4. `solve_difference_constraints` を自分で書く：スケジュールを最短路問題に変える
# 5. チャレンジ：乗り継ぎ k 回以内でいちばん安い航空券（LeetCode 787 タイプの問題）
# 6. 小さな実験：辺の並び順で Bellman–Ford の巡回数が変わる

# %% [include] _check.py

# %% [markdown]
# ## 1. まず「緩和」の動きを見る
#
# このノートブックでは、グラフをすべて「辺のリスト」で表します。頂点の番号は `0` から `n - 1` で、`edges` の各要素 `(u, v, w)`
# は `u` から `v` へ向かう長さ `w` の辺です（`w` は負でもかまいません）。
#
# 辺 `(u, v, w)` を緩和するとは、「まず `u` まで行って、それからこの辺を通る」ほうが、いま分かっている `v` への行き方より短ければ、そちらに乗り換えることです。
# 下では、サイトにある 4 頂点の小さなグラフ（S=0、A=1、B=2、T=3）を使い、こちらで決めた順番で辺を 1 本ずつ緩和して、`d` がどう変わるかを見てみます。

# %%
INF = float("inf")   # float の無限大を使う：INF に有限の数を足しても INF のままなので、うっかり「更新」されることがない


def relax_trace(n, edges, s, order, names):
    d = [INF] * n
    d[s] = 0
    text = lambda x: "∞" if x == INF else str(x)
    show = lambda: "  ".join(f"{names[k]}={text(d[k])}" for k in range(n))
    print("はじめ：", show())
    for k in order:
        u, v, w = edges[k]
        cand = d[u] + w
        if cand < d[v]:
            old, d[v] = d[v], cand
            print(f"{names[u]}→{names[v]} を緩和：{text(d[u])} + {w} = {text(cand)} は {text(old)} より小さいので更新 → {show()}")
        else:
            print(f"{names[u]}→{names[v]} を緩和：{text(d[u])} + {w} = {text(cand)} は {text(d[v])} より小さくないので、そのまま")
    print("最後：", show())


small_edges = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5)]
relax_trace(4, small_edges, 0, [0, 1, 3, 4, 2, 0, 3], "SABT")

# %% [markdown]
# 2 つのことに注目してください。更新のたびに `d` は小さくなるだけです。そして、どんな順番で緩和しても、`d` が本当の最短距離（S=0、A=3、B=1、T=4）より小さくなることはありません。
# 最短経路 S → B → A → T の 3 本の辺が、この順番どおりに緩和されたところで、T の答えが正しくなります。
#
# ## 2. ベルマン–フォード法（Bellman–Ford）
#
# どの順番で緩和すればよいか分からないなら、1 巡ごとにすべての辺を 1 回ずつ緩和し、それを `n - 1` 巡くり返します。
# 終わったら最後にもう一度だけ確認します。まだ距離を小さくできる辺があれば、始点から行ける負閉路があるということです。
#
# `bellman_ford(n, edges, s)` を完成させてください：
#
# - 長さ `n` の list を返します。`v` 番目は `s` から `v` への最短距離で、行けない頂点は `INF` にします。
# - 始点から行ける負閉路があるときは `None` を返します。
# - さらに余裕があれば：ある巡で何も変わらなかったら、そこで早めに終わりにしましょう。

# %% site
def bellman_ford(n, edges, s):
    """頂点の番号は 0..n-1、edges は (u, v, w) のリストです。
    s から各頂点への最短距離（行けない頂点は INF）を返します。始点から負閉路に行けるときは None を返します。"""
    ### BEGIN SOLUTION
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]:          # d[u] が INF なら INF + w も INF なので、まちがって更新されない
                d[v] = d[u] + w
                changed = True
        if not changed:                  # この巡で何も変わらなければ、この先も変わらない
            break
    for u, v, w in edges:                # 最後にもう一度確認
        if d[u] + w < d[v]:
            return None                  # まだ緩和できる：始点から負閉路に行ける
    return d
    ### END SOLUTION

# %% [markdown]
# テストに使う「総当たり」の解法は、緩和をまったく使いません。始点から出る「同じ頂点を 2 回通らない」経路をすべてたどって、いちばん小さい値を取ります。
# 負閉路については、行けるすべての頂点から出発して、自分に戻ってくる合計が負の閉路がないかを調べます。小さなグラフにしか使えませんが、分かりやすく、書きまちがえにくい方法です。

# %%
def brute_shortest(n, edges, s):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    reach, stack = {s}, [s]                    # まず始点から行ける頂点を求める
    while stack:
        u = stack.pop()
        for v, _ in adj[u]:
            if v not in reach:
                reach.add(v)
                stack.append(v)

    def negative_cycle_through(x):
        def dfs(u, total, used):
            for v, w in adj[u]:
                if v == x and total + w < 0:
                    return True
                if v not in used:
                    used.add(v)
                    if dfs(v, total + w, used):
                        return True
                    used.remove(v)
            return False
        return dfs(x, 0, {x})

    if any(negative_cycle_through(x) for x in reach):
        return None
    best = [INF] * n

    def walk(u, total, used):
        best[u] = min(best[u], total)
        for v, w in adj[u]:
            if v not in used:
                used.add(v)
                walk(v, total + w, used)
                used.remove(v)

    walk(s, 0, {s})
    return best


def make_graph(rng, low=-4, high=9):
    n = rng.randint(1, 6)
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(low, high)) for _ in range(rng.randint(0, 11))]
    edges = [(u, v, w) for u, v, w in edges if u != v]
    return (n, edges, rng.randrange(n))


check(bellman_ford, [
    ((1, [], 0), [0]),                                                    # 始点だけ
    ((3, [], 1), [INF, 0, INF]),                                          # 辺が 1 本もない
    ((4, small_edges, 0), [0, 3, 1, 4]),                                  # サイトの小さなグラフ
    ((3, [(0, 1, 5), (1, 2, -3), (0, 2, 4)], 0), [0, 5, 2]),              # 負の辺のおかげで回り道のほうが得
    ((3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)], 0), None),                   # 1 → 2 → 1 が負閉路
    ((4, [(0, 1, 2), (2, 3, -1), (3, 2, -1)], 0), [0, 2, INF, INF]),      # 負閉路はあるが、始点からは行けない
    ((2, [(0, 1, 3), (0, 1, 1)], 0), [0, 1]),                             # 2 頂点の間に辺が 2 本
])
check(bellman_ford, random_cases(make_graph, brute_shortest))

# %% [markdown]
# ## 3. 有向非巡回グラフ：トポロジカル順序で 1 回たどる
#
# グラフに閉路がなければ、まずトポロジカルソートをして、どの辺も左から右を向くように頂点を並べます。あとは左から順に、各頂点から出る辺を緩和するだけです。
# どの辺も 1 回しか触らないので全体で O(V + E)、辺の長さが負でもかまいません。
#
# トポロジカルソートには第 20 章で紹介した Kahn のアルゴリズムを使います。`topological_order` はここで用意しておきました。
# 「入ってくる辺が 1 本もない」頂点をまずリストに入れ、頂点を 1 つ処理するたびに、そこから出る辺を取り除きます。入次数が 0 になった頂点は、リストの後ろにつなげます。

# %%
def topological_order(n, adj):
    """adj[u] は (v, w) のリストです。トポロジカル順序を 1 つ返します（どの辺も前の頂点から後ろの頂点へ向かいます）。"""
    indeg = [0] * n
    for u in range(n):
        for v, _ in adj[u]:
            indeg[v] += 1
    order = [u for u in range(n) if indeg[u] == 0]   # 入次数 0 の頂点から入れる
    i = 0
    while i < len(order):                            # order はたどりながら伸びていく
        u = order[i]
        i += 1
        for v, _ in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                order.append(v)
    return order


print(topological_order(4, [[(1, 0), (2, 0)], [(3, 0)], [(1, 0)], []]))   # 0 → 2 → 1 → 3

# %% [markdown]
# `dag_shortest_paths(n, edges, s)` を完成させてください。まず辺を隣接リストにまとめ、`topological_order` で並べてから、
# 左から順に各頂点から出る辺を緩和します。`s` からの最短距離を返してください（行けない頂点は `INF`）。

# %% site
def dag_shortest_paths(n, edges, s):
    """edges は有向非巡回グラフをなします。トポロジカル順序で緩和して、s からの最短距離（行けない頂点は INF）を返します。"""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    order = topological_order(n, adj)
    d = [INF] * n
    d[s] = 0
    for u in order:                      # 左から右へ、各頂点を 1 回だけ処理
        if d[u] == INF:
            continue                     # 始点から u に行けないので、u から出る辺は見なくてよい
        for v, w in adj[u]:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
    return d
    ### END SOLUTION

# %%
def make_dag(rng):
    n = rng.randint(1, 7)
    perm = list(range(n))
    rng.shuffle(perm)                                # トポロジカル順序をランダムにして、番号順にならないようにする
    edges = []
    for _ in range(rng.randint(0, 12)):
        i, j = sorted(rng.sample(range(n), 2)) if n > 1 else (0, 0)
        if i < j:
            edges.append((perm[i], perm[j], rng.randint(-5, 9)))
    return (n, edges, rng.randrange(n))


check(dag_shortest_paths, [
    ((1, [], 0), [0]),
    ((6, [(0, 1, 3), (0, 2, 6), (1, 2, 2), (1, 3, 4), (2, 3, -2), (1, 4, 9),
          (3, 4, 1), (3, 5, 5), (2, 5, 8), (4, 5, -3)], 0), [0, 3, 5, 3, 4, 1]),   # サイトの図解の DAG
    ((6, [(0, 1, 3), (0, 2, 6), (1, 2, 2), (1, 3, 4), (2, 3, -2), (1, 4, 9),
          (3, 4, 1), (3, 5, 5), (2, 5, 8), (4, 5, -3)], 3), [INF, INF, INF, 0, 1, -2]),  # 始点を変えてみる
    ((3, [(2, 1, -4), (1, 0, -4)], 2), [-8, -4, 0]),                                 # 番号が逆向きに並んだ DAG
])
check(dag_shortest_paths, random_cases(make_dag, brute_shortest))

# %% [markdown]
# ## 4. 差分制約：スケジュールを最短路に変える
#
# どの制約も「`x[j] - x[i] <= b`」の形をしています。これを `i` から `j` へ向かう長さ `b` の辺だと見て、
# さらに仮の始点を 1 つ加え、長さ 0 の辺で各変数につなぎます。そして仮の始点から Bellman–Ford を実行します：
#
# - 負閉路がない：`x[i]` に最短距離を入れれば、それが解の 1 つです（三角不等式 `d[j] <= d[i] + b` がちょうど制約そのものだからです）。
# - 負閉路がある：閉路に沿って制約を足し合わせると「0 <= 負の数」になるので、解はありません。
#
# `solve_difference_constraints(n, constraints)` を完成させてください。解があるときは解を 1 つ（長さ `n` の list）返し、ないときは `None` を返します。
# 第 2 節で書いた `bellman_ford` をそのまま呼んでかまいません。

# %%
def solve_difference_constraints(n, constraints):
    """変数は x[0..n-1] です。constraints の各要素 (i, j, b) は x[j] - x[i] <= b を表します。
    解があれば解を 1 つ返し、なければ None を返します。"""
    ### BEGIN SOLUTION
    edges = list(constraints)
    edges += [(n, i, 0) for i in range(n)]       # 仮の始点の番号は n。すべての変数につなぐ
    d = bellman_ford(n + 1, edges, n)
    if d is None:
        return None                              # 負閉路がある：制約どうしが矛盾している
    return d[:n]
    ### END SOLUTION

# %% [markdown]
# 制約を満たす解はたくさんありえます（全部に同じ数を足しても解のままです）。そこでテストでは数字そのものは比べず、「返した解がすべての制約を満たしているか」を確かめます。
# 総当たりのほうは、十分に広い範囲の整数の組み合わせを全部試します。

# %%
import itertools


def constraints_result(n, constraints):
    x = solve_difference_constraints(n, constraints)
    if x is None:
        return "解なし"
    if len(x) == n and all(x[j] - x[i] <= b for i, j, b in constraints):
        return "解あり"
    return f"この解は制約を満たしていません：{x}"


def brute_constraints(n, constraints):
    # 解があるなら、[-2(n-1), 0] の範囲に必ず解が 1 つある（b の最小値は -2）
    box = range(-2 * (n - 1), 1)
    for x in itertools.product(box, repeat=n):
        if all(x[j] - x[i] <= b for i, j, b in constraints):
            return "解あり"
    return "解なし"


def make_constraints(rng):
    n = rng.randint(1, 4)
    cons = []
    for _ in range(rng.randint(0, 6)):
        if n > 1:
            i, j = rng.sample(range(n), 2)
            cons.append((i, j, rng.randint(-2, 3)))
    return (n, cons)


festival = [(2, 1, -1), (2, 4, 3), (4, 2, -1), (4, 3, -4), (3, 1, 2), (1, 4, 5)]   # サイトの発表会の例（0 番は使っていない）
check(constraints_result, [
    ((5, festival), "解あり"),
    ((5, festival + [(3, 4, 3)]), "解なし"),               # 「本番 - 掲示 <= 3」を加えると矛盾する
    ((3, [(0, 1, 3), (1, 2, -2), (2, 0, 1)]), "解あり"),
    ((3, [(0, 1, 3), (1, 2, -2), (2, 0, -2)]), "解なし"),
    ((2, []), "解あり"),
], name="solve_difference_constraints")
check(constraints_result, random_cases(make_constraints, brute_constraints), name="solve_difference_constraints")

# %% [markdown]
# ## 5. チャレンジ：乗り継ぎ k 回以内でいちばん安い航空券
#
# 都市が `n` 個あり、片道の航空券 `(u, v, price)` がいくつかあります。`src` から `dst` まで、乗り継ぎは `k` 回まで（つまり乗る便は `k + 1` 本まで）としたとき、
# いちばん安くていくらでしょうか。たどり着けなければ `-1` を返します。LeetCode の [787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/) と同じタイプの問題です。
#
# ヒント：Bellman–Ford の第 `t` 巡が終わった時点で、「辺を `t` 本以下しか使わない」最短路はすべて見つかっています。だから `k + 1` 巡だけ回せば十分です。
# ただし注意が必要です。同じ巡の中で `d` を直接書き換えると、いま更新したばかりの値がすぐ次の辺の緩和に使われ、1 巡のうちに何本も続けて乗ったことになってしまいます。
# 各巡では「前の巡のコピー」を使って緩和しましょう。

# %%
def cheapest_within_k_stops(n, flights, src, dst, k):
    """flights の各要素 (u, v, price) は片道の航空券 1 枚です。乗り継ぎ k 回以内でのいちばん安い値段を返し、無理なら -1 を返します。"""
    ### BEGIN SOLUTION
    cost = [INF] * n
    cost[src] = 0
    for _ in range(k + 1):                 # 第 t 巡のあと：t 本以下の便でのいちばん安い値段
        prev = cost[:]                     # 必ず前の巡の値を使う。そうしないと同じ巡で何本も続けて乗れてしまう
        for u, v, p in flights:
            if prev[u] + p < cost[v]:
                cost[v] = prev[u] + p
    return -1 if cost[dst] == INF else cost[dst]
    ### END SOLUTION

# %%
def brute_flights(n, flights, src, dst, k):
    best = INF

    def fly(city, spent, legs):
        nonlocal best
        if city == dst:
            best = min(best, spent)
        if legs == k + 1:
            return
        for u, v, p in flights:
            if u == city:
                fly(v, spent + p, legs + 1)

    fly(src, 0, 0)
    return -1 if best == INF else best


def make_flights(rng):
    n = rng.randint(2, 6)
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    chosen = rng.sample(pairs, rng.randint(0, min(10, len(pairs))))
    src, dst = rng.sample(range(n), 2)
    return (n, [(u, v, rng.randint(1, 20)) for u, v in chosen], src, dst, rng.randint(0, 3))


check(cheapest_within_k_stops, [
    ((3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 1), 200),     # 1 回乗り継ぐほうが直行便より安い
    ((3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0), 500),     # 乗り継ぎ禁止なので直行便しかない
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 9)], 0, 3, 1), 9),  # 安いルートは 2 回乗り継ぐので多すぎる
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 1)], 0, 3, 1), -1),            # そもそもたどり着けない
    ((2, [(1, 0, 5)], 0, 1, 3), -1),                                  # 向きが逆
])
check(cheapest_within_k_stops, random_cases(make_flights, brute_flights))

# %% [markdown]
# ## 6. 小さな実験：辺の並び順で巡回数が変わる
#
# 長い一本道 0 → 1 → 2 → … → n−1 を考えます。辺のリストがちょうど道の向きに並んでいれば、第 1 巡で全部が求まり、第 2 巡で何も変わらないことを確かめて終わります。
# 逆向きに並んでいると、1 巡につき 1 本ずつしか先へ進めず、n − 1 巡ぜんぶ回ることになります。答えは同じでも、かかる手間は大違いです。

# %%
def rounds_needed(n, edges, s):
    """Bellman–Ford（早めの終了あり）が実際に何巡したかを返します。"""
    d = [INF] * n
    d[s] = 0
    for r in range(1, n):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
                changed = True
        if not changed:
            return r
    return n - 1


n = 50
chain = [(i, i + 1, 1) for i in range(n - 1)]
shuffled = chain[:]
random.Random(22).shuffle(shuffled)
for label, order in (("道の向きどおり", chain), ("ランダムに並べ替え", shuffled), ("完全に逆向き", chain[::-1])):
    print(f"{label:<10}：{rounds_needed(n, order, 0):>2} 巡しました（最大 {n - 1} 巡）")

# %% [markdown]
# 「早めの終了」が実際によく効くのはこのためです。多くのグラフでは V − 1 巡もかかりません。ただし、最悪の場合はやはり O(VE) です。
#
# ## 次に学ぶこと
#
# - LeetCode：[787. Cheapest Flights Within K Stops の私たちの解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0787_cheapest_flights_within_k_stops.py)（巡回数を制限した Bellman–Ford。コメントは繁体字中国語）
# - CPE の問題：[UVa 558 Wormholes の私たちの解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva558_wormholes.py)（Bellman–Ford で負閉路を見つける。CPE は台湾の大学生向けプログラミング能力検定です。コメントは繁体字中国語）
# - ダイクストラ法のノートブックは `ch22a-dijkstra.ipynb` です。負の辺がなければ、Bellman–Ford よりずっと速く解けます。
# - 次のノートブックは `ch23-all-pairs-shortest-paths.ipynb` です。すべての頂点の組の最短距離を、まとめて求めます。
