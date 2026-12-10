# %% [markdown]
# # Breadth-First Search (BFS)
#
# Companion article: [Breadth-First Search (BFS)](https://algorithm.sectools.tw/en/graph/bfs/)
#
# 1. Store a graph as an adjacency list and watch BFS spread outward ring by ring
# 2. Write `bfs_distances` yourself: the fewest steps from the start to every vertex
# 3. Write `shortest_path` yourself: follow `parent` back to recover a shortest path
# 4. BFS on a grid maze
# 5. Challenge: BFS from several starting points at once (a LeetCode 994-style problem)

# %% [include] _check.py

# %% [markdown]
# ## 1. First, see how BFS spreads out
#
# We use a Python `dict` as the adjacency list: each person maps to their list of friends. Friendship goes both ways, so if Ben is on Ann's list, Ann is on Ben's list too.
#
# For the queue we use `collections.deque`: `append` adds to the back and `popleft` takes from the front, and both are O(1).
# (A plain list with `pop(0)` would also work, but every call has to shift all the remaining elements forward, which is much slower.)

# %%
from collections import deque

friends = {
    "Ann": ["Ben", "Cleo"],
    "Ben": ["Ann", "Dan", "Eli"],
    "Cleo": ["Ann", "Eli"],
    "Dan": ["Ben", "Fay"],
    "Eli": ["Ben", "Cleo", "Fay"],
    "Fay": ["Dan", "Eli"],
    "Wes": [],                       # Wes hasn't added any friends yet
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
                seen.add(v)              # mark it the moment it joins the queue, so everyone joins only once
                layer[v] = layer[u] + 1
                queue.append(v)
                news.append(v)
        print(f"Take out {u} (ring {layer[u]}), newly discovered: {news if news else 'nobody'}; the queue is now {list(queue)}")
    return layer


bfs_trace(friends, "Ann")

# %% [markdown]
# Notice that Wes never shows up: starting from Ann, there is no way to reach him. BFS only visits the vertices you can reach from the start.

# %% [markdown]
# ## 2. The fewest steps from the start to every vertex
#
# Please complete `bfs_distances(graph, source)`: return a `dict` that maps "every vertex reachable from `source`" to "the fewest steps it takes to get there." Leave out the vertices you can't reach.
#
# A few hints:
# - `graph` may be a directed graph: `v` appearing in `graph[u]` only means you can go from `u` to `v`.
# - Record the distance at the moment a vertex joins the queue. Then `dist` itself can serve as the "already discovered" mark.

# %% site
from collections import deque


def bfs_distances(graph, source):
    """graph: an adjacency list (dict, vertex -> list of neighbors). Returns a dict: each vertex reachable from source -> fewest steps."""
    ### BEGIN SOLUTION
    dist = {source: 0}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in graph.get(u, []):
            if v not in dist:               # first time we discover v
                dist[v] = dist[u] + 1       # it is one step farther than u
                queue.append(v)
    return dist
    ### END SOLUTION

# %%
def distances_brute(graph, source):
    """A slow but easy-to-follow reference: keep doing "if going through u makes v closer, update v" until nothing changes."""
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
    """Make a random directed graph: the vertices are 0..n-1, and each pair (u, v) gets an edge u -> v with some probability."""
    n = rng.randint(1, n_max)
    p = rng.choice([0.15, 0.3, 0.5])
    return {u: [v for v in range(n) if v != u and rng.random() < p] for u in range(n)}


check(bfs_distances, [
    (({"A": []}, "A"), {"A": 0}),
    (({"A": ["B"], "B": ["C"], "C": []}, "A"), {"A": 0, "B": 1, "C": 2}),
    (({"A": ["B"], "B": ["C"], "C": []}, "C"), {"C": 0}),                      # directed: C can't go back
    (({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["A"]}, "A"), {"A": 0, "B": 1, "C": 1, "D": 2}),
    ((friends, "Ann"), {"Ann": 0, "Ben": 1, "Cleo": 1, "Dan": 2, "Eli": 2, "Fay": 3}),
])
check(bfs_distances, random_cases(lambda rng: (lambda g: (g, rng.randrange(len(g))))(make_graph(rng)), distances_brute))

# %% [markdown]
# ## 3. Recover the shortest path
#
# Knowing "3 steps at least" is often not enough; we usually want to know "which 3 steps." The trick is to record `parent[v] = u` at the moment we discover `v`: "I reached `v` from `u`."
# Once we reach the goal, we walk back along `parent` all the way to the start, then reverse the order, and that is a shortest path.
#
# Please complete `shortest_path(graph, source, target)`: return one shortest path from `source` to `target` (a list of vertices that starts with `source` and ends with `target`). If `target` can't be reached, return `None`.
# There may be more than one shortest path; returning any of them is fine.

# %% site
def shortest_path(graph, source, target):
    """Return one shortest path (a list) from source to target, or None if it can't be reached."""
    ### BEGIN SOLUTION
    parent = {source: None}            # parent also serves as the "already discovered" mark
    queue = deque([source])
    while queue:
        u = queue.popleft()
        if u == target:                # when the target comes out, its distance is already the shortest
            break
        for v in graph.get(u, []):
            if v not in parent:
                parent[v] = u
                queue.append(v)
    if target not in parent:
        return None
    path = []
    node = target
    while node is not None:            # follow parent all the way back to the start
        path.append(node)
        node = parent[node]
    path.reverse()
    return path
    ### END SOLUTION

# %%
def path_length(graph, source, target):
    """Call shortest_path and check that it returned a real path; if so, return its number of steps."""
    path = shortest_path(graph, source, target)
    if path is None:
        return None
    if not path or path[0] != source or path[-1] != target:
        return f"the path starts or ends in the wrong place: {path}"
    for u, v in zip(path, path[1:]):
        if v not in graph.get(u, []):
            return f"there is no edge from {u} to {v}"
    return len(path) - 1


check(path_length, [
    (({"A": []}, "A", "A"), 0),
    (({"A": ["B"], "B": []}, "B", "A"), None),
    ((friends, "Ann", "Fay"), 3),
    ((friends, "Ann", "Wes"), None),
    (({"S": ["A", "B"], "A": ["C"], "B": ["C"], "C": ["T"], "T": []}, "S", "T"), 3),
], name="shortest_path")
check(path_length, random_cases(
    lambda rng: (lambda g: (g, rng.randrange(len(g)), rng.randrange(len(g))))(make_graph(rng)),
    lambda g, s, t: distances_brute(g, s).get(t),
), name="shortest_path")

# %% [markdown]
# ## 4. BFS on a grid maze
#
# Many problems don't hand you a graph directly. Instead they give you a map: `'#'` is a wall, `'.'` is open ground, `'S'` is the start, `'E'` is the exit, and each step moves one square up, down, left, or right.
# Here every square `(r, c)` is a vertex, and two neighboring squares that are both open have an edge between them. You don't need to build the graph at all: just work out the neighbors inside your BFS.
#
# Please complete `maze_steps(maze)`: return the fewest steps from S to E, or `-1` if E can't be reached. `maze` is a list of strings, one string per row.

# %%
def maze_steps(maze):
    """Return the fewest steps from 'S' to 'E', or -1 if it can't be reached."""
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
    """Reference: keep setting each square's step count to "a neighbor's step count + 1" until nothing gets smaller."""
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
# ## 5. Challenge: several starting points at once
#
# A city map has several convenience stores `'C'`; `'#'` marks places you can't walk through, and `'.'` is open ground. Please complete `nearest_store(grid)`: return a 2D list the same size as the map,
# where each square holds "the number of steps from here to the nearest convenience store." Walls, and squares that can't reach any store, hold `-1`.
#
# The most direct idea is to run a separate BFS from every square, but that is far too slow. Look at it from the other side instead: **put every convenience store into the queue right at the start**, all at distance 0, and then run BFS as usual.
# The ripples spread out from every store at the same time, and the first time a square is touched, the store that reached it must be the nearest one. You scan the whole map only once, in O(rows × columns) time.
#
# This is called "multi-source BFS." LeetCode [994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) (rotten oranges spread to their neighbors all at once) and
# [542. 01 Matrix](https://leetcode.com/problems/01-matrix/) are both problems of this kind.

# %%
def nearest_store(grid):
    """Return a 2D list: the steps from each square to the nearest 'C'; walls and unreachable squares are -1."""
    ### BEGIN SOLUTION
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "C":          # all the starting points set off together, at distance 0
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
    """Reference: run a single-source BFS from every store, and keep the smallest value for each square."""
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
# With `nearest_store` in hand, problems like "rotting oranges" are just one step away: the largest distance on the whole map is how long it takes for "the last square to be reached."

# %%
city = ["C...#",
        "..#..",
        "....C"]
try:
    table = nearest_store(city)
    for row in table:
        print(" ".join(f"{d:>2}" for d in row))
    print("The open square farthest from any store needs", max(max(row) for row in table), "steps")
except NotImplementedError:
    print("✏️ Finish nearest_store above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - CPE problems (CPE is Taiwan's collegiate programming exam, built on UVa problems): [our solution to UVa 439 Knight Moves](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva439_knight_moves.py) (BFS on a chessboard),
#   [our solution to UVa 532 Dungeon Master](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva532_dungeon_master.py) (BFS in a 3D maze)
# - LeetCode: [200. Number of Islands](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0200_number_of_islands.py),
#   [994. Rotting Oranges](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0994_rotting_oranges.py),
#   [1091. Shortest Path in Binary Matrix](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1091_shortest_path_in_binary_matrix.py),
#   [127. Word Ladder](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0127_word_ladder.py),
#   [102. Binary Tree Level Order Traversal](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0102_binary_tree_level_order_traversal.py)
#   (our solutions; comments in Chinese)
# - The next notebook is `ch20-elementary-graph-algorithms.ipynb`: depth-first search, topological sort, and strongly connected components.
