# %% [markdown]
# # 幅優先探索（BFS）
#
# サイトの解説記事：[幅優先探索（BFS）](https://algorithm.sectools.tw/ja/graph/bfs/)
#
# 1. 隣接リストでグラフを表し、BFS が一周ずつ外へ広がっていく様子を見る
# 2. `bfs_distances` を書く：始点から各頂点まで、最少で何歩かかるか
# 3. `shortest_path` を書く：parent をたどって最短経路を復元する
# 4. マス目の迷路で BFS をする
# 5. チャレンジ：複数の始点から同時に出発する BFS（LeetCode 994 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは BFS の広がり方を見てみよう
#
# Python の `dict` を隣接リストとして使います。一人ひとりに、その人の友だちのリストを対応させます。友だち関係はお互いさまなので、アオイのリストにハルトがいれば、ハルトのリストにもアオイがいます。
#
# キューには `collections.deque` を使います。`append` で末尾に入れ、`popleft` で先頭から取り出します。どちらも O(1) です。
# （ふつうの list と `pop(0)` でも動きますが、取り出すたびに後ろの要素を全部前へずらすので、ずっと遅くなります。）

# %%
from collections import deque

friends = {
    "アオイ": ["ハルト", "ミオ"],
    "ハルト": ["アオイ", "ソウタ", "ユイ"],
    "ミオ": ["アオイ", "ユイ"],
    "ソウタ": ["ハルト", "レン"],
    "ユイ": ["ハルト", "ミオ", "レン"],
    "レン": ["ソウタ", "ユイ"],
    "カナ": [],                      # カナはまだ誰とも友だちになっていない
}


def bfs_trace(graph, source):
    seen = {source}
    queue = deque([source])
    layer = {source: 0}
    while queue:
        u = queue.popleft()
        news = []
        for v in graph[u]:
            if v not in seen:
                seen.add(v)              # キューに入れた瞬間に印をつけるので、一人がキューに入るのは一度だけ
                layer[v] = layer[u] + 1
                queue.append(v)
                news.append(v)
        print(f"{u} を取り出す（{layer[u]} 周目）、新しく発見：{news if news else 'なし'}、キューはいま {list(queue)}")
    return layer


bfs_trace(friends, "アオイ")

# %% [markdown]
# カナが最後まで一度も出てこないことに注目してください。アオイから出発しても、カナにはたどり着けません。BFS が回るのは「始点からたどり着ける頂点」だけです。

# %% [markdown]
# ## 2. 始点から各頂点まで、最少で何歩？
#
# `bfs_distances(graph, source)` を完成させてください。「`source` からたどり着ける各頂点 → 最少の歩数」を記録した `dict` を返します。たどり着けない頂点は入れないでください。
#
# ヒント：
# - `graph` は有向グラフかもしれません。`graph[u]` に `v` があるのは、「`u` から `v` へ行ける」という意味だけです。
# - 「キューに入れる」ときに距離を記録すれば、`dict` の `dist` そのものを「発見済み」の印として使えます。

# %% site
from collections import deque


def bfs_distances(graph, source):
    """graph：隣接リスト（dict、頂点 → 隣の頂点の list）。source からたどり着ける各頂点 → 最少歩数 の dict を返す。"""
    ### BEGIN SOLUTION
    dist = {source: 0}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in graph.get(u, []):
            if v not in dist:               # v をはじめて発見した
                dist[v] = dist[u] + 1       # u より一歩だけ遠い
                queue.append(v)
    return dist
    ### END SOLUTION

# %%
def distances_brute(graph, source):
    """遅いけれど分かりやすい比較用：「u を通って v へ行くほうが近ければ v を更新する」を、何も変わらなくなるまで繰り返す。"""
    dist = {source: 0}
    changed = True
    while changed:
        changed = False
        for u in list(dist):
            for v in graph.get(u, []):
                if v not in dist or dist[u] + 1 < dist[v]:
                    dist[v] = dist[u] + 1
                    changed = True
    return dist


def make_graph(rng, n_max=9):
    """ランダムな有向グラフを作る：頂点は 0..n-1、各ペア (u, v) にある確率で辺 u → v を張る。"""
    n = rng.randint(1, n_max)
    p = rng.choice([0.15, 0.3, 0.5])
    return {u: [v for v in range(n) if v != u and rng.random() < p] for u in range(n)}


check(bfs_distances, [
    (({"A": []}, "A"), {"A": 0}),
    (({"A": ["B"], "B": ["C"], "C": []}, "A"), {"A": 0, "B": 1, "C": 2}),
    (({"A": ["B"], "B": ["C"], "C": []}, "C"), {"C": 0}),                      # 有向：C からは戻れない
    (({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["A"]}, "A"), {"A": 0, "B": 1, "C": 1, "D": 2}),
    ((friends, "アオイ"), {"アオイ": 0, "ハルト": 1, "ミオ": 1, "ソウタ": 2, "ユイ": 2, "レン": 3}),
])
check(bfs_distances, random_cases(lambda rng: (lambda g: (g, rng.randrange(len(g))))(make_graph(rng)), distances_brute))

# %% [markdown]
# ## 3. 最短経路を復元する
#
# 「最少で 3 歩」と分かるだけでは足りず、「どの 3 歩なのか」を知りたいこともよくあります。そのためには、`v` を発見したときに `parent[v] = u`（「`u` から `v` に来た」）も記録しておきます。
# 終点まで来たら、`parent` をたどって始点まで戻り、その順番を逆にすれば、最短経路が一本手に入ります。
#
# `shortest_path(graph, source, target)` を完成させてください。`source` から `target` への最短経路を一本（頂点の list。先頭が `source`、末尾が `target`）返します。たどり着けなければ `None` を返します。
# 最短経路が何本もあるときは、どれを返してもかまいません。

# %% site
def shortest_path(graph, source, target):
    """source から target への最短経路を一本（list）返す。たどり着けなければ None を返す。"""
    ### BEGIN SOLUTION
    parent = {source: None}            # parent は「発見済み」の印も兼ねる
    queue = deque([source])
    while queue:
        u = queue.popleft()
        if u == target:                # 終点を取り出した時点で、その距離は最短に確定している
            break
        for v in graph.get(u, []):
            if v not in parent:
                parent[v] = u
                queue.append(v)
    if target not in parent:
        return None
    path = []
    node = target
    while node is not None:            # parent をたどって始点まで戻る
        path.append(node)
        node = parent[node]
    path.reverse()
    return path
    ### END SOLUTION

# %%
def path_length(graph, source, target):
    """shortest_path を呼び、返ってきたものが本当に経路になっているかを確かめる。経路なら、その歩数を返す。"""
    path = shortest_path(graph, source, target)
    if path is None:
        return None
    if not path or path[0] != source or path[-1] != target:
        return f"経路の始まりか終わりが違います：{path}"
    for u, v in zip(path, path[1:]):
        if v not in graph.get(u, []):
            return f"{u} から {v} へ行く辺がありません"
    return len(path) - 1


check(path_length, [
    (({"A": []}, "A", "A"), 0),
    (({"A": ["B"], "B": []}, "B", "A"), None),
    ((friends, "アオイ", "レン"), 3),
    ((friends, "アオイ", "カナ"), None),
    (({"S": ["A", "B"], "A": ["C"], "B": ["C"], "C": ["T"], "T": []}, "S", "T"), 3),
], name="shortest_path")
check(path_length, random_cases(
    lambda rng: (lambda g: (g, rng.randrange(len(g)), rng.randrange(len(g))))(make_graph(rng)),
    lambda g, s, t: distances_brute(g, s).get(t),
), name="shortest_path")

# %% [markdown]
# ## 4. マス目の迷路で BFS
#
# 問題によっては、グラフそのものではなく地図が渡されます。`'#'` は壁、`'.'` は通れる空きマス、`'S'` は出発点、`'E'` は目的地で、一歩ごとに上下左右へ一マス動けます。
# このとき、マス `(r, c)` の一つひとつが頂点で、隣り合っていてどちらも壁でない二マスの間に辺があります。グラフを実際に作る必要はなく、BFS の中で隣のマスをその場で計算すれば十分です。
#
# `maze_steps(maze)` を完成させてください。S から E まで最少で何歩かかるかを返します。たどり着けなければ `-1` を返します。`maze` は文字列の list で、文字列一つが一行です。

# %%
def maze_steps(maze):
    """'S' から 'E' までの最少歩数を返す。たどり着けなければ -1 を返す。"""
    ### BEGIN SOLUTION
    rows, cols = len(maze), len(maze[0])
    for r in range(rows):
        for c in range(cols):
            if maze[r][c] == "S":
                start = (r, c)
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if maze[r][c] == "E":
            return dist[(r, c)]
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] != "#" and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return -1
    ### END SOLUTION

# %%
def maze_brute(maze):
    """比較用：各マスの歩数を「隣のマスの歩数 + 1」にそろえる作業を、もう小さくならなくなるまで繰り返す。"""
    rows, cols = len(maze), len(maze[0])
    INF = float("inf")
    best = [[INF] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if maze[r][c] == "S":
                best[r][c] = 0
    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if maze[r][c] == "#":
                    continue
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and best[nr][nc] + 1 < best[r][c]:
                        best[r][c] = best[nr][nc] + 1
                        changed = True
    for r in range(rows):
        for c in range(cols):
            if maze[r][c] == "E":
                return best[r][c] if best[r][c] < INF else -1


def make_maze(rng):
    rows, cols = rng.randint(1, 7), rng.randint(2, 7)
    cells = [["#" if rng.random() < 0.3 else "." for _ in range(cols)] for _ in range(rows)]
    spots = rng.sample([(r, c) for r in range(rows) for c in range(cols)], 2)
    (sr, sc), (er, ec) = spots
    cells[sr][sc], cells[er][ec] = "S", "E"
    return (["".join(row) for row in cells],)


check(maze_steps, [
    ((["SE"],), 1),
    ((["S#E"],), -1),
    ((["S.#",
       "#..",
       "#.E"],), 4),
    ((["S....",
       "####.",
       "E...."],), 10),
    ((["S..",
       ".#.",
       "..E"],), 4),
])
check(maze_steps, random_cases(make_maze, maze_brute))

# %% [markdown]
# ## 5. チャレンジ：複数の始点から同時に出発する
#
# 街の地図にコンビニ `'C'` がいくつかあり、`'#'` は通れない場所、`'.'` は空き地です。`nearest_store(grid)` を完成させてください。地図と同じ大きさの二次元 list を返し、
# 各マスには「そのマスからいちばん近いコンビニまで何歩か」を書きます。壁と、どのコンビニにもたどり着けないマスには `-1` を書きます。
#
# いちばん素直なのは、マスごとに BFS を一回ずつ行う方法ですが、それでは遅すぎます。見方を変えてみましょう。**最初からすべてのコンビニをキューに入れておき**（距離はどれも 0）、あとはいつも通り BFS をします。
# 波紋がすべての店から同時に広がるので、あるマスにはじめて届いた波は、必ずいちばん近い店からのものです。地図全体を一度なめるだけで済み、時間は O(行数 × 列数) です。
#
# これが「多始点 BFS」です。LeetCode の [994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)（腐ったオレンジが同時にまわりへ広がる）や
# [542. 01 Matrix](https://leetcode.com/problems/01-matrix/) が、このタイプの問題です。

# %%
def nearest_store(grid):
    """二次元 list を返す：各マスからいちばん近い 'C' まで何歩か。壁やたどり着けないマスは -1。"""
    ### BEGIN SOLUTION
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "C":          # すべての始点がいっせいに出発する（距離はどれも 0）
                dist[r][c] = 0
                queue.append((r, c))
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return dist
    ### END SOLUTION

# %%
def nearest_store_brute(grid):
    """比較用：コンビニごとに始点一つの BFS を一回ずつ行い、各マスで最小値をとる。"""
    rows, cols = len(grid), len(grid[0])
    best = [[-1] * cols for _ in range(rows)]
    for sr in range(rows):
        for sc in range(cols):
            if grid[sr][sc] != "C":
                continue
            dist = {(sr, sc): 0}
            queue = deque([(sr, sc)])
            while queue:
                r, c = queue.popleft()
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in dist:
                        dist[(nr, nc)] = dist[(r, c)] + 1
                        queue.append((nr, nc))
            for (r, c), d in dist.items():
                if best[r][c] == -1 or d < best[r][c]:
                    best[r][c] = d
    return best


def make_city(rng):
    rows, cols = rng.randint(1, 6), rng.randint(1, 6)
    return (["".join(rng.choice("..##CC....") for _ in range(cols)) for _ in range(rows)],)


check(nearest_store, [
    ((["C"],), [[0]]),
    ((["#"],), [[-1]]),
    ((["C..C"],), [[0, 1, 1, 0]]),
    ((["C.#.",
       "..#."],), [[0, 1, -1, -1], [1, 2, -1, -1]]),
    ((["...",
       ".C.",
       "..."],), [[2, 1, 2], [1, 0, 1], [2, 1, 2]]),
])
check(nearest_store, random_cases(make_city, nearest_store_brute))

# %% [markdown]
# `nearest_store` ができれば、「腐ったオレンジ」のような問題まではあと一歩です。全マスの中でいちばん大きな距離が、「最後に感染したマス」までにかかった時間になります。

# %%
city = ["C...#",
        "..#..",
        "....C"]
try:
    table = nearest_store(city)
    for row in table:
        print(" ".join(f"{d:>2}" for d in row))
    print("コンビニからいちばん遠い空き地までは", max(max(row) for row in table), "歩です")
except NotImplementedError:
    print("✏️ 先に上の nearest_store を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 次に学ぶこと
#
# - CPE の問題（CPE は台湾の大学生向けプログラミング能力検定で、UVa の問題から出題されます）：[UVa 439 Knight Moves の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva439_knight_moves.py)（チェス盤の上の BFS）、
#   [UVa 532 Dungeon Master の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva532_dungeon_master.py)（三次元の迷路の BFS）
# - LeetCode：[200. Number of Islands](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0200_number_of_islands.py)、
#   [994. Rotting Oranges](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0994_rotting_oranges.py)、
#   [1091. Shortest Path in Binary Matrix](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1091_shortest_path_in_binary_matrix.py)、
#   [127. Word Ladder](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0127_word_ladder.py)、
#   [102. Binary Tree Level Order Traversal](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0102_binary_tree_level_order_traversal.py)
#   （どれも私たちの解法です。コメントは繁体字中国語）
# - 次のノートブックは `ch20-elementary-graph-algorithms.ipynb` です：深さ優先探索、トポロジカルソート、強連結成分。
