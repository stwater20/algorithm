"""
最短経路のテンプレート：ダイクストラ法、0-1 BFS、ベルマン–フォード法、フロイド–ワーシャル法
サイトの解説記事：https://algorithm.sectools.tw/ja/graph/dijkstra/

どれを使えばよいか（時間 / 空間。V は頂点数、E は辺数）：
    BFS               O(V + E)            O(V)      どの辺も同じ長さ（graph_traversal.py を参照）
    zero_one_bfs      O(V + E)            O(V)      辺の重みが 0 と 1 だけ
    dijkstra          O((V + E) log V)    O(V + E)  辺の重みがどれも負でない：いちばんよく使います
    bellman_ford      O(V * E)            O(V)      負の辺がある、または負閉路を検出したい
    floyd_warshall    O(V^3)              O(V^2)    「任意の 2 頂点間」の距離が欲しい。V はおよそ 400 以内

グラフの形式：
    dijkstra と zero_one_bfs は隣接リスト graph[u] = [(v, w), ...] を使います。
    これは u から v へ長さ w の辺があることを表します。
    bellman_ford と floyd_warshall は辺のリスト edges = [(u, v, w), ...] をそのまま受け取ります。

使い方：dist, parent = dijkstra(graph, 0); path = restore_path(parent, 3)
"""
import heapq
from collections import deque
from typing import List, Tuple

INF = float("inf")


# ------------------------------------------------------------
# 1. ダイクストラ法：優先度付きキュー＋遅延削除
# ------------------------------------------------------------
def dijkstra(graph: List[List[Tuple[int, int]]], src: int) -> Tuple[List[float], List[int]]:
    """辺の重みは負であってはいけません。(dist, parent) を返し、たどり着けない頂点の dist は INF です。"""
    dist = [INF] * len(graph)
    parent = [-1] * len(graph)
    dist[src] = 0
    heap = [(0, src)]               # (いまわかっている距離, 頂点)。毎回、距離が最小のものを取り出します
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                # 遅延削除：これは u の古くて長いほうの記録なので、そのまま飛ばします
        for v, w in graph[u]:
            if d + w < dist[v]:     # 緩和：u を経由して v へ行くほうが近ければ更新します
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))  # ヒープ内の古い記録は直さず、新しい記録を追加します
    return dist, parent


def restore_path(parent: List[int], target: int) -> List[int]:
    """終点から parent をたどって戻り、最後に逆順にします。

    呼ぶ前に dist[target] が INF でないことを確かめてください。
    """
    path = []
    while target != -1:
        path.append(target)
        target = parent[target]
    return path[::-1]


# ------------------------------------------------------------
# 2. 0-1 BFS：辺の重みが 0 と 1 だけなら、優先度付きキューの代わりに両端キューを使う
# ------------------------------------------------------------
def zero_one_bfs(graph: List[List[Tuple[int, int]]], src: int) -> List[float]:
    """重み 0 の辺の先はキューの前に、重み 1 の辺の先は後ろに入れます。

    こうすると、キューの中の距離はいつも小さい順に並びます。
    """
    dist = [INF] * len(graph)
    dist[src] = 0
    dq = deque([src])
    while dq:
        u = dq.popleft()
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                if w == 0:
                    dq.appendleft(v)    # 距離が u と同じなので、いちばん前に並ぶべきです
                else:
                    dq.append(v)
    return dist


# ------------------------------------------------------------
# 3. ベルマン–フォード法：負の辺があってもよく、ついでに負閉路も検出する
# ------------------------------------------------------------
def bellman_ford(n: int, edges: List[Tuple[int, int, int]], src: int) -> Tuple[List[float], bool]:
    """(dist, src からたどり着ける負閉路があるかどうか) を返します。

    負閉路があるときは、dist の値には意味がありません。
    """
    dist = [INF] * n
    dist[src] = 0
    for _ in range(n - 1):          # 最短経路の辺は高々 n - 1 本なので、緩和は n - 1 巡で十分です
        changed = False
        for u, v, w in edges:
            # dist[u] がまだ INF のときは緩和しません
            # （INF の代わりにとても大きな整数を使うときは、このチェックが特に大切です）
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break                   # この巡で何も変わらなければ以後も変わらないので、早めに終えてかまいません
    # n - 1 巡緩和したあとでもまだ短くできるなら、たどり着ける負閉路があり、回れば回るほど短くなるということです
    has_negative_cycle = any(dist[u] != INF and dist[u] + w < dist[v] for u, v, w in edges)
    return dist, has_negative_cycle


# ------------------------------------------------------------
# 4. フロイド–ワーシャル法：任意の 2 頂点間の最短距離
# ------------------------------------------------------------
def floyd_warshall(n: int, edges: List[Tuple[int, int, int]]) -> List[List[float]]:
    """dist[i][j] は i から j への最短距離です。dist[i][i] < 0 なら、i はどこかの負閉路の上にあります。"""
    dist = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        dist[u][v] = min(dist[u][v], w)         # 辺が何本もある 2 頂点間では、いちばん短い辺だけを残します
    # k は必ずいちばん外側のループに置きます。k 巡目が終わると、0..k の頂点を中継点に使ってよくなります
    for k in range(n):
        dk = dist[k]
        for i in range(n):
            dik = dist[i][k]
            if dik == INF:
                continue            # i から k へ行けないなら、k を経由しても良くなることはありません
            di = dist[i]
            for j in range(n):
                if dik + dk[j] < di[j]:
                    di[j] = dik + dk[j]
    return dist


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import random


def _random_edges(rng: random.Random, n: int, low: int, high: int) -> List[Tuple[int, int, int]]:
    """有向辺をランダムにいくつか選びます（重複なし、自己ループなし）。重みは [low, high] の範囲です。"""
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    chosen = rng.sample(pairs, rng.randint(0, len(pairs)))
    return [(u, v, rng.randint(low, high)) for u, v in chosen]


def _self_test() -> None:
    graph = [[(1, 4), (2, 1)], [(3, 1)], [(1, 2), (3, 5)], []]
    dist, parent = dijkstra(graph, 0)
    assert dist == [0, 3, 1, 4] and restore_path(parent, 3) == [0, 2, 1, 3]
    assert bellman_ford(3, [(0, 1, 1), (1, 2, -3), (2, 1, 1)], 0)[1]           # 1 → 2 → 1 が負閉路
    assert not bellman_ford(3, [(1, 2, -3), (2, 1, 1)], 0)[1]                  # 負閉路はあるが、たどり着けない

    rng = random.Random(1514)
    for _ in range(300):
        n = rng.randint(1, 7)
        src = rng.randrange(n)
        # 辺の重みがどれも負でない：4 つの方法の答えが一致すること
        edges = _random_edges(rng, n, 0, 9)
        graph = [[] for _ in range(n)]
        for u, v, w in edges:
            graph[u].append((v, w))
        dist, parent = dijkstra(graph, src)
        assert dist == bellman_ford(n, edges, src)[0] == floyd_warshall(n, edges)[src]
        weight = {(u, v): w for u, v, w in edges}
        for t in range(n):
            if dist[t] != INF:      # 復元した経路の辺の重みを合計すると、ちょうど最短距離になること
                path = restore_path(parent, t)
                assert path[0] == src and sum(weight[e] for e in zip(path, path[1:])) == dist[t]
        # 辺の重みが 0 と 1 だけ
        graph01 = [[(v, w % 2) for v, w in adj] for adj in graph]
        assert zero_one_bfs(graph01, src) == dijkstra(graph01, src)[0]
        # 負の辺がある：ベルマン–フォード法が報告する負閉路が、フロイド–ワーシャル法で見えるものと一致すること
        edges = _random_edges(rng, n, -3, 9)
        fw = floyd_warshall(n, edges)
        dist, has_cycle = bellman_ford(n, edges, src)
        assert has_cycle == any(fw[src][i] != INF and fw[i][i] < 0 for i in range(n))
        if not has_cycle:
            assert dist == fw[src]


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
