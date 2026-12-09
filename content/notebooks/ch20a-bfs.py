# %% [markdown]
# # 廣度優先搜尋（BFS）
#
# 搭配網站文章：[廣度優先搜尋（BFS）](https://algorithm.sectools.tw/graph/bfs/)
#
# 1. 用鄰接串列表示一張圖，看 BFS 一圈一圈往外擴散
# 2. 自己寫 `bfs_distances`：從起點到每個點最少要幾步
# 3. 自己寫 `shortest_path`：沿著 parent 把最短路徑找回來
# 4. 在格子迷宮上做 BFS
# 5. 挑戰：好幾個起點同時出發的 BFS（LeetCode 994 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看 BFS 怎麼擴散
#
# 我們用 Python 的 `dict` 當作鄰接串列：每個人對應到他的朋友清單。朋友關係是雙向的，所以如果小安的清單裡有小柏，小柏的清單裡也會有小安。
#
# 佇列用 `collections.deque`：`append` 放到最後面、`popleft` 從最前面取出，兩個動作都是 O(1)。
# （用一般的 list 搭配 `pop(0)` 也能跑，但每次都要把後面的元素往前搬，會慢很多。）

# %%
from collections import deque

friends = {
    "小安": ["小柏", "小晴"],
    "小柏": ["小安", "小丁", "小恩"],
    "小晴": ["小安", "小恩"],
    "小丁": ["小柏", "小芳"],
    "小恩": ["小柏", "小晴", "小芳"],
    "小芳": ["小丁", "小恩"],
    "小葳": [],                      # 小葳還沒有加任何人好友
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
                seen.add(v)              # 放進佇列的當下就標記，保證每個人只進佇列一次
                layer[v] = layer[u] + 1
                queue.append(v)
                news.append(v)
        print(f"取出 {u}（第 {layer[u]} 圈），新發現：{news if news else '沒有'}；佇列現在是 {list(queue)}")
    return layer


bfs_trace(friends, "小安")

# %% [markdown]
# 注意小葳從頭到尾都沒有出現：從小安出發走不到她。BFS 只會走遍「從起點出發走得到」的點。

# %% [markdown]
# ## 2. 從起點到每個點最少要幾步
#
# 請完成 `bfs_distances(graph, source)`：回傳一個 `dict`，記錄「從 `source` 走得到的每個點 → 最少要走幾步」。走不到的點不要放進去。
#
# 小提醒：
# - `graph` 可能是有向圖：`graph[u]` 裡有 `v`，只代表可以從 `u` 走到 `v`。
# - 在「放進佇列」的時候就記下距離，`dist` 本身就可以拿來當作「已經發現」的標記。

# %% site
from collections import deque


def bfs_distances(graph, source):
    """graph：鄰接串列（dict，點 → 鄰居 list）。回傳 dict：從 source 走得到的每個點 → 最少步數。"""
    ### BEGIN SOLUTION
    dist = {source: 0}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in graph.get(u, []):
            if v not in dist:               # 第一次發現 v
                dist[v] = dist[u] + 1       # 它比 u 多走一步
                queue.append(v)
    return dist
    ### END SOLUTION

# %%
def distances_brute(graph, source):
    """很慢但很好懂的對照組：不斷地「如果經過 u 走到 v 比較近，就更新 v」，直到沒有任何改變為止。"""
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
    """隨機產生一張有向圖：點是 0..n-1，每一對 (u, v) 有一定的機會連一條 u → v。"""
    n = rng.randint(1, n_max)
    p = rng.choice([0.15, 0.3, 0.5])
    return {u: [v for v in range(n) if v != u and rng.random() < p] for u in range(n)}


check(bfs_distances, [
    (({"A": []}, "A"), {"A": 0}),
    (({"A": ["B"], "B": ["C"], "C": []}, "A"), {"A": 0, "B": 1, "C": 2}),
    (({"A": ["B"], "B": ["C"], "C": []}, "C"), {"C": 0}),                      # 有向：C 走不回去
    (({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["A"]}, "A"), {"A": 0, "B": 1, "C": 1, "D": 2}),
    ((friends, "小安"), {"小安": 0, "小柏": 1, "小晴": 1, "小丁": 2, "小恩": 2, "小芳": 3}),
])
check(bfs_distances, random_cases(lambda rng: (lambda g: (g, rng.randrange(len(g))))(make_graph(rng)), distances_brute))

# %% [markdown]
# ## 3. 把最短路徑找回來
#
# 光知道「最少 3 步」還不夠，我們常常想知道「是哪 3 步」。做法是在發現 `v` 的時候，順便記下 `parent[v] = u`：「我是從 `u` 走到 `v` 的」。
# 走到終點之後，沿著 `parent` 一路往回走到起點，再把順序反過來，就是一條最短路徑。
#
# 請完成 `shortest_path(graph, source, target)`：回傳從 `source` 到 `target` 的一條最短路徑（點的 list，頭是 `source`、尾是 `target`）；走不到就回傳 `None`。
# 最短路徑可能不只一條，回傳哪一條都可以。

# %% site
def shortest_path(graph, source, target):
    """回傳 source 到 target 的一條最短路徑（list）；走不到就回傳 None。"""
    ### BEGIN SOLUTION
    parent = {source: None}            # parent 同時也是「已經發現」的標記
    queue = deque([source])
    while queue:
        u = queue.popleft()
        if u == target:                # 終點被取出時，它的距離已經確定是最短的
            break
        for v in graph.get(u, []):
            if v not in parent:
                parent[v] = u
                queue.append(v)
    if target not in parent:
        return None
    path = []
    node = target
    while node is not None:            # 沿著 parent 一路走回起點
        path.append(node)
        node = parent[node]
    path.reverse()
    return path
    ### END SOLUTION

# %%
def path_length(graph, source, target):
    """呼叫 shortest_path，檢查回傳的是不是一條真的路徑；是的話回傳它的步數。"""
    path = shortest_path(graph, source, target)
    if path is None:
        return None
    if not path or path[0] != source or path[-1] != target:
        return f"路徑的頭尾不對：{path}"
    for u, v in zip(path, path[1:]):
        if v not in graph.get(u, []):
            return f"{u} 沒有邊可以走到 {v}"
    return len(path) - 1


check(path_length, [
    (({"A": []}, "A", "A"), 0),
    (({"A": ["B"], "B": []}, "B", "A"), None),
    ((friends, "小安", "小芳"), 3),
    ((friends, "小安", "小葳"), None),
    (({"S": ["A", "B"], "A": ["C"], "B": ["C"], "C": ["T"], "T": []}, "S", "T"), 3),
], name="shortest_path")
check(path_length, random_cases(
    lambda rng: (lambda g: (g, rng.randrange(len(g)), rng.randrange(len(g))))(make_graph(rng)),
    lambda g, s, t: distances_brute(g, s).get(t),
), name="shortest_path")

# %% [markdown]
# ## 4. 在格子迷宮上做 BFS
#
# 很多題目不會直接給你一張圖，而是給你一張地圖：`'#'` 是牆壁，`'.'` 是可以走的空地，`'S'` 是起點，`'E'` 是終點，每一步可以往上下左右走一格。
# 這時候每個格子 `(r, c)` 就是一個點，相鄰而且都不是牆的兩格之間有一條邊，不需要真的把圖建出來，在 BFS 裡直接算鄰居就好。
#
# 請完成 `maze_steps(maze)`：回傳從 S 走到 E 最少要幾步；走不到就回傳 `-1`。`maze` 是一個字串的 list，每個字串是一列。

# %%
def maze_steps(maze):
    """回傳從 'S' 走到 'E' 的最少步數，走不到回傳 -1。"""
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
    """對照組：反覆讓每一格的步數「等於鄰居的步數 + 1」，直到不再變小。"""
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
# ## 5. 挑戰：好幾個起點同時出發
#
# 城市地圖上有好幾間便利商店 `'C'`，`'#'` 是不能走的地方，`'.'` 是空地。請完成 `nearest_store(grid)`：回傳一張和地圖一樣大的二維 list，
# 每一格寫著「從這一格走到最近的便利商店要幾步」；牆壁和走不到任何便利商店的格子寫 `-1`。
#
# 最直接的想法是從每一格各做一次 BFS，但那樣太慢了。換個角度想：**把所有的便利商店一開始就全部放進佇列**，距離都是 0，然後照常做 BFS。
# 水波從每一間店同時往外擴散，每一格第一次被碰到時，碰到它的一定是最近的那一間店。整張地圖只要掃一次，時間是 O(列數 × 行數)。
#
# 這就是「多源 BFS」，LeetCode [994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)（腐爛的橘子同時往外傳染）、
# [542. 01 Matrix](https://leetcode.com/problems/01-matrix/) 都是這個題型。

# %%
def nearest_store(grid):
    """回傳二維 list：每一格到最近的 'C' 要幾步；牆壁或走不到的格子是 -1。"""
    ### BEGIN SOLUTION
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "C":          # 所有的起點一起出發，距離都是 0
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
    """對照組：從每一間便利商店各做一次單一起點的 BFS，每一格取最小值。"""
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
# 有了 `nearest_store`，「腐爛的橘子」這類問題就只差一步：所有格子裡最大的距離，就是「最後一個被傳染到的格子」花了多少時間。

# %%
city = ["C...#",
        "..#..",
        "....C"]
try:
    table = nearest_store(city)
    for row in table:
        print(" ".join(f"{d:>2}" for d in row))
    print("離便利商店最遠的空地，要走", max(max(row) for row in table), "步")
except NotImplementedError:
    print("✏️ 先完成上面的 nearest_store，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - CPE 題目：[UVa 439 Knight Moves 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva439_knight_moves.py)（棋盤上的 BFS）、
#   [UVa 532 Dungeon Master 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva532_dungeon_master.py)（三維迷宮的 BFS）
# - LeetCode：[200. Number of Islands](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0200_number_of_islands.py)、
#   [994. Rotting Oranges](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0994_rotting_oranges.py)、
#   [1091. Shortest Path in Binary Matrix](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1091_shortest_path_in_binary_matrix.py)、
#   [127. Word Ladder](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0127_word_ladder.py)、
#   [102. Binary Tree Level Order Traversal](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0102_binary_tree_level_order_traversal.py)
# - 下一本筆記本是 `ch20-elementary-graph-algorithms.ipynb`：深度優先搜尋、拓撲排序與強連通分量。
