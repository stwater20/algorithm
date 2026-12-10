"""
グラフ探索のテンプレート：グラフの構築、BFS（経路の復元つき）、マス目の BFS、DFS、連結成分、
トポロジカルソート、二部グラフ判定
サイトの解説記事：https://algorithm.sectools.tw/ja/graph/bfs/

どんなときに使うか：
    問題に「点」と「つながり」が出てきて、たどり着けるか、最少で何歩か、いくつのグループに分かれるか、
    閉路があるか、どんな順番で作業すればよいか……を聞かれたら、たいていここからどれかを選んで書き換えられます。
    辺に重みはありません。重みがあるときは shortest_paths.py を見てください。
    グラフはいつも隣接リストで持ちます：graph[u] は u とつながっているすべての頂点です。
    探索はすべてループで書いてあるので、再帰が深くなりすぎる心配はありません。

計算量（時間 / 空間。V は頂点数、E は辺数）：
    build_graph                                      O(V + E)    O(V + E)
    bfs / grid_bfs / dfs_order                       O(V + E)    O(V + E)
    connected_components / topo_sort / is_bipartite  O(V + E)    O(V)

使い方：graph = build_graph(n, edges); dist, parent = bfs(graph, 0)
"""
from collections import deque
from typing import List, Optional, Tuple


# ------------------------------------------------------------
# 1. グラフの構築：有向 / 無向、頂点番号が 0 始まりか 1 始まりか
# ------------------------------------------------------------
def build_graph(n: int, edges: List[Tuple[int, int]], directed: bool = False,
                one_indexed: bool = False) -> List[List[int]]:
    """one_indexed=True のときは 1 マス多く確保します。

    こうすると頂点番号 1..n をそのまま添字に使えます（0 番目のマスは使いません）。
    """
    # [[]] * n と書いてはいけません：そうすると、どのマスも「同じひとつの」リストを指してしまいます
    graph = [[] for _ in range(n + 1 if one_indexed else n)]
    for u, v in edges:
        graph[u].append(v)
        if not directed:
            graph[v].append(u)      # 無向グラフ：両方向に追加します
    return graph


# ------------------------------------------------------------
# 2. BFS：最少の歩数と、その経路の復元
# ------------------------------------------------------------
def bfs(graph: List[List[int]], src: int) -> Tuple[List[int], List[int]]:
    """(dist, parent) を返します。

    dist[v] == -1 はたどり着けないこと、parent[v] は最短経路で v のひとつ前の頂点を表します。
    """
    dist = [-1] * len(graph)
    parent = [-1] * len(graph)
    dist[src] = 0
    queue = deque([src])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if dist[v] == -1:       # v にはじめて出会ったときが、最少の歩数です
                dist[v] = dist[u] + 1
                parent[v] = u
                queue.append(v)
    return dist, parent


def get_path(parent: List[int], target: int) -> List[int]:
    """parent をたどって終点から戻り、最後に逆順にします。呼ぶ前に dist[target] != -1 を確かめてください。"""
    path = []
    while target != -1:
        path.append(target)
        target = parent[target]
    return path[::-1]


DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))   # 下、上、右、左。斜めにも進めるなら、あと 4 つ追加します


def grid_bfs(grid: List[str], start: Tuple[int, int], wall: str = "#") -> List[List[int]]:
    """マス目の上を上下左右に 1 マスずつ進み、各マスまでの最少歩数を返します（-1 はたどり着けないこと）。"""
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    dist[start[0]][start[1]] = 0
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            # まず範囲の外に出ていないことを確かめてから、壁かどうか、もう通ったかどうかを見ます
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != wall and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return dist


# ------------------------------------------------------------
# 3. DFS と連結成分（再帰の代わりに自前のスタックを使う）
# ------------------------------------------------------------
def dfs_order(graph: List[List[int]], src: int) -> List[int]:
    """DFS で訪れる順番を返します。再帰版で「各頂点に入る」順番と同じです。"""
    visited = [False] * len(graph)
    order = []
    stack = [src]
    while stack:
        u = stack.pop()
        if visited[u]:
            continue                # 同じ頂点が何度も積まれることがあるので、最初に取り出したときだけ数えます
        visited[u] = True
        order.append(u)
        for v in reversed(graph[u]):    # 逆順に積むことで、リストの前のほうにある隣の頂点から先に進みます
            if not visited[v]:
                stack.append(v)
    return order


def connected_components(graph: List[List[int]]) -> Tuple[int, List[int]]:
    """無向グラフ用です。(成分の数, comp) を返し、comp[v] は v が属する成分の番号です。

    頂点番号が 1 始まりのときは、使っていない頂点 0 もひとつの成分として数えられるので、
    成分の数から 1 を引いてください。
    """
    comp = [-1] * len(graph)
    count = 0
    for s in range(len(graph)):
        if comp[s] != -1:
            continue
        comp[s] = count             # まだ組のない頂点から出発し、たどり着ける頂点をすべて同じ組にします
        stack = [s]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if comp[v] == -1:
                    comp[v] = count
                    stack.append(v)
        count += 1
    return count, comp


# ------------------------------------------------------------
# 4. トポロジカルソート（Kahn のアルゴリズム）と二部グラフ判定
# ------------------------------------------------------------
def topo_sort(graph: List[List[int]]) -> Optional[List[int]]:
    """有向グラフのトポロジカル順序を 1 つ返します。閉路があるときは None を返します。

    辞書順で最小のものが欲しいときは、deque を heapq に置き換えてください。
    """
    indeg = [0] * len(graph)
    for u in range(len(graph)):
        for v in graph[u]:
            indeg[v] += 1
    queue = deque(u for u in range(len(graph)) if indeg[u] == 0)   # 前提条件のない頂点から先に処理します
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:       # v の前提条件がすべて片づきました
                queue.append(v)
    # 閉路上の頂点は入次数がいつまでも 0 にならないので、並べられずに残る頂点が出てきます
    return order if len(order) == len(graph) else None


def is_bipartite(graph: List[List[int]]) -> Tuple[bool, List[int]]:
    """どの辺も両端の色が違うように、頂点を 0 と 1 の 2 色で塗れるか。(塗れるかどうか, 色) を返します。"""
    color = [-1] * len(graph)
    for s in range(len(graph)):
        if color[s] != -1:
            continue
        color[s] = 0
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if color[v] == -1:
                    color[v] = 1 - color[u]
                    queue.append(v)
                elif color[v] == color[u]:
                    return False, color     # 両端が同じ色：グラフに長さが奇数の閉路があります
    return True, color


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import random


def _self_test() -> None:
    g = build_graph(3, [(1, 2), (2, 3)], one_indexed=True)
    assert g == [[], [2], [1, 3], [2]] and get_path(bfs(g, 1)[1], 3) == [1, 2, 3]
    # 頂点 2 は早い段階でスタックに積まれますが、再帰版では 1、3 を通ってから 2 に着きます。
    # ループ版も同じ順番でなければいけません
    g = build_graph(5, [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)])
    assert dfs_order(g, 0) == [0, 1, 3, 2, 4]
    maze = ["..#", ".##", "..."]
    assert grid_bfs(maze, (0, 0)) == [[0, 1, -1], [1, -1, -1], [2, 3, 4]]
    assert topo_sort(build_graph(3, [(0, 1), (1, 2), (2, 0)], directed=True)) is None

    rng = random.Random(200)
    for _ in range(300):
        n = rng.randint(1, 8)
        pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
        edges = rng.sample(pairs, rng.randint(0, min(len(pairs), 12)))
        directed = rng.random() < 0.5
        g = build_graph(n, edges, directed)
        # 総当たり：フロイド–ワーシャル法で任意の 2 頂点間の最少歩数を求めます。INF はたどり着けないこと
        INF = n + 1
        d = [[0 if i == j else (1 if j in g[i] else INF) for j in range(n)] for i in range(n)]
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j])
        src = rng.randrange(n)
        dist, parent = bfs(g, src)
        assert dist == [x if x < INF else -1 for x in d[src]]
        for path in [get_path(parent, t) for t in range(n) if dist[t] >= 0]:
            assert path[0] == src and len(path) == dist[path[-1]] + 1
            assert all(b in g[a] for a, b in zip(path, path[1:]))     # どの 1 歩にも本当に辺があること
        assert sorted(dfs_order(g, src)) == [t for t in range(n) if dist[t] >= 0]
        if directed:
            has_cycle = any(d[i][k] < INF and i in g[k] for i in range(n) for k in range(n))
            order = topo_sort(g)
            assert (order is None) == has_cycle
            if order is not None:
                pos = {u: i for i, u in enumerate(order)}
                assert all(pos[u] < pos[v] for u, v in edges)
        else:
            count, comp = connected_components(g)
            assert count == len(set(comp))
            assert all((comp[i] == comp[j]) == (d[i][j] < INF) for i in range(n) for j in range(n))
            ok, color = is_bipartite(g)
            colorable = [all((m >> u & 1) != (m >> v & 1) for u, v in edges) for m in range(1 << n)]
            assert ok == any(colorable)
            assert not ok or all(color[u] != color[v] for u, v in edges)


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
