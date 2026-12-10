# %% [markdown]
# # Dijkstra's Shortest Path Algorithm
#
# Companion article: [Dijkstra's Shortest Path Algorithm](https://algorithm.sectools.tw/en/graph/dijkstra/)
#
# 1. Watch Dijkstra in text: what happens inside the priority queue
# 2. Write `dijkstra` yourself: `heapq` plus "lazy deletion"
# 3. Write `shortest_path` yourself: rebuild the path with `prev`
# 4. Write `grid_min_cost` yourself: a map where every square has a cost
# 5. Challenge: the least tiring hiking route (a LeetCode 1631-style problem)
# 6. A small experiment: how much faster is the priority-queue version than "scan everything each time"?

# %% [include] _check.py

# %% [markdown]
# ## 1. First, watch Dijkstra in action
#
# This notebook stores graphs as adjacency lists: `adj[u]` is a list, and each `(v, w)` in it is an edge from `u` to `v` with length `w`.
# Below is the six-place map from the article's animation (A=0, B=1, ..., F=5). The roads go both ways, so each road goes into both endpoints' lists.
#
# Python's `heapq` is a "min-heap": `heappop` always takes out the smallest entry. We put in `(distance, vertex)` pairs,
# so each entry we take out belongs to the vertex with the smallest current distance.
#
# `heapq` has no way to "lower the distance of an entry that's already inside," so the usual approach is this: when a distance gets smaller, just push a brand-new entry.
# Later, when the old entry comes out and its distance is larger than the one on record, we know it's out of date and simply skip it. This is called **lazy deletion**.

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
            print(f"Take out ({d}, {NAMES[u]}): {NAMES[u]} was already handled with distance {dist[u]}, so this entry is out of date. Skip it.")
            continue
        print(f"Take out ({d}, {NAMES[u]}): the shortest distance to {NAMES[u]} is settled at {d}")
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
                print(f"    {NAMES[v]} via {NAMES[u]}: {d} + {w} = {d + w}, update it and push it onto the heap")
    print("Answer:", "  ".join(f"{NAMES[k]}={dist[k]}" for k in range(len(adj))))


dijkstra_trace(town, 0)

# %% [markdown]
# ## 2. Write `dijkstra` yourself
#
# Please complete `dijkstra(n, adj, s)`: return a list of length `n` whose entry `v` is the shortest distance from `s` to `v`, with `INF` for vertices that can't be reached.
# Every edge length is ≥ 0. Follow the approach above: put `(distance, vertex)` on the heap, and when you take one out, first check whether it's an out-of-date entry.

# %% site
def dijkstra(n, adj, s):
    """adj[u] is a list of (v, w) with w >= 0. Return the shortest distance from s to every vertex (INF if unreachable)."""
    ### BEGIN SOLUTION
    dist = [INF] * n
    dist[s] = 0
    heap = [(0, s)]                          # (current distance, vertex)
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                         # out-of-date entry: u was already handled with a shorter distance
        for v, w in adj[u]:
            if d + w < dist[v]:              # relax: going through u gets to v faster
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))   # don't delete the old entry, just push a new one
    return dist
    ### END SOLUTION

# %% [markdown]
# The reference for the tests is the most straightforward Bellman–Ford: relax every edge for n − 1 rounds. It's slower, but it needs no priority queue, so it's very hard to get wrong.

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
            adj[u].append((v, rng.randint(0, 9)))   # lengths can be 0, and there may be several parallel edges
    return (n, adj, rng.randrange(n))


check(dijkstra, [
    ((1, [[]], 0), [0]),
    ((6, town, 0), [0, 3, 7, 1, 6, 9]),                          # the map from the article's animation, starting at A
    ((6, town, 5), [9, 6, 2, 8, 3, 0]),                          # starting at F
    ((3, [[(1, 5)], [], []], 0), [0, 5, INF]),                   # some vertex can't be reached
    ((3, [[(1, 0)], [(2, 0)], []], 0), [0, 0, 0]),               # edges of length 0
    ((2, [[(1, 7), (1, 2)], []], 0), [0, 2]),                    # two parallel edges: use the shorter one
])
check(dijkstra, random_cases(make_graph, slow_shortest))

# %% [markdown]
# ## 3. Rebuild the path
#
# Knowing the distance isn't enough; we also want to know the route. The trick is to keep one more record, `prev[v]`: every time a relaxation succeeds and updates `dist[v]`,
# write down "on the shortest path, the vertex just before `v` is `u`." At the end, walk back from the target along `prev` all the way to the start, then reverse the order.
#
# Also, as soon as the target comes out of the heap, its distance is settled, so you can stop early.
#
# Please complete `shortest_path(n, adj, s, t)`: return `(distance, path)`, where the path is the list of vertices from `s` to `t`; if `t` can't be reached, return `(INF, [])`.

# %% site
def shortest_path(n, adj, s, t):
    """Return (shortest distance, path from s to t); if t can't be reached, return (INF, [])."""
    ### BEGIN SOLUTION
    dist = [INF] * n
    prev = [-1] * n                          # prev[v]: the vertex just before v on the shortest path
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        if u == t:
            break                            # once the target comes out, its distance is settled, so stop early
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    if dist[t] == INF:
        return INF, []
    path = [t]
    while path[-1] != s:                     # follow prev from the target back to the start
        path.append(prev[path[-1]])
    return dist[t], path[::-1]
    ### END SOLUTION

# %% [markdown]
# There can be more than one shortest path, so the tests don't require your path to match ours exactly. Instead they check that
# the path really goes from `s` to `t`, that every step uses an edge, that the lengths add up to the distance you returned, and that this distance is the shortest one.

# %%
def path_check(n, adj, s, t):
    dist, path = shortest_path(n, adj, s, t)
    if dist == INF:
        return "unreachable" if path == [] else f"when the target is unreachable the path should be empty, but got {path}"
    if not path or path[0] != s or path[-1] != t:
        return f"the path should start at {s} and end at {t}, but got {path}"
    total = 0
    for a, b in zip(path, path[1:]):
        lengths = [w for v, w in adj[a] if v == b]
        if not lengths:
            return f"there is no edge from {a} to {b}, so the path {path} doesn't work"
        total += min(lengths)
    if total != dist:
        return f"the path {path} has length {total}, which differs from the returned distance {dist}"
    return dist


def expected_path(n, adj, s, t):
    d = slow_shortest(n, adj, s)[t]
    return "unreachable" if d == INF else d


def make_path_case(rng):
    n, adj, s = make_graph(rng)
    return (n, adj, s, rng.randrange(n))


check(path_check, [
    ((6, town, 0, 5), 9),                    # A → D → B → E → C → F
    ((6, town, 2, 2), 0),                    # the start is the target
    ((3, [[(1, 5)], [], []], 0, 2), "unreachable"),
], name="shortest_path")
check(path_check, random_cases(make_path_case, expected_path), name="shortest_path")
try:
    print("Route from A to F:", " → ".join(NAMES[k] for k in shortest_path(6, town, 0, 5)[1]))
except NotImplementedError:
    print("✏️ Finish shortest_path above first, then come back and run this cell.")

# %% [markdown]
# ## 4. A map where every square has a cost
#
# `grid` is a map, and the number in each square is "the cost of stepping into that square" (always ≥ 0); for example, mud is harder to cross than pavement.
# You start in the top-left corner (and you pay for that square too), and each move goes one square up, down, left, or right. What is the least you have to pay to reach the bottom-right corner?
#
# Because you can move in all four directions, a "right or down only" dynamic program won't work. Treat each square as a vertex
# and the cost of stepping into a neighbor as the edge length, and it becomes a Dijkstra problem. Just put `(cost so far, row, column)` on the heap; there's no need to actually build the graph.

# %%
def grid_min_cost(grid):
    """Return the smallest total cost from the top-left corner to the bottom-right corner (both the start and end squares count)."""
    ### BEGIN SOLUTION
    rows, cols = len(grid), len(grid[0])
    cost = [[INF] * cols for _ in range(rows)]
    cost[0][0] = grid[0][0]
    heap = [(grid[0][0], 0, 0)]
    while heap:
        c, r, k = heapq.heappop(heap)
        if c > cost[r][k]:
            continue                                     # out-of-date entry
        if (r, k) == (rows - 1, cols - 1):
            return c                                     # the target is settled as soon as it comes out
        for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nk = r + dr, k + dk
            if 0 <= nr < rows and 0 <= nk < cols and c + grid[nr][nk] < cost[nr][nk]:
                cost[nr][nk] = c + grid[nr][nk]
                heapq.heappush(heap, (cost[nr][nk], nr, nk))
    return cost[rows - 1][cols - 1]
    ### END SOLUTION

# %%
def slow_grid(grid):
    """Reference: keep relaxing every square until nothing in the table changes."""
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
    (([[1, 1, 1], [9, 9, 1], [1, 1, 1], [1, 9, 9], [1, 1, 1]],), 11),   # a snake-shaped route that has to turn back left
])
def make_grid(rng):
    rows, cols = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.choice([0, 1, 1, 2, 5, 9]) for _ in range(cols)] for _ in range(rows)],)


check(grid_min_cost, random_cases(make_grid, slow_grid))

# %% [markdown]
# ## 5. Challenge: the least tiring hiking route
#
# `heights` is a map of elevations. The "effort" of a route isn't the sum of its steps; it is **the largest height difference between two neighboring squares along the way**:
# one especially steep stretch is enough to make the whole route exhausting. Going from the top-left corner to the bottom-right corner, what is the effort of the least tiring route?
# This is the kind of problem in LeetCode [1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/).
#
# Hint: Dijkstra is correct because "as a path gets longer, its cost can only grow or stay the same." Replace "add up" with "take the maximum," and that property still holds.
# So, just as before, take out the square with the smallest cost so far each time, and relax its neighbors with `max(current cost, height difference of this step)`.

# %%
def minimum_effort(heights):
    """Return the effort of the least tiring route from the top-left to the bottom-right (the largest height difference between neighboring squares along it)."""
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
                cand = max(e, abs(heights[nr][nk] - heights[r][k]))   # the cost is "the steepest step so far"
                if cand < effort[nr][nk]:
                    effort[nr][nk] = cand
                    heapq.heappush(heap, (cand, nr, nk))
    return effort[rows - 1][cols - 1]
    ### END SOLUTION

# %%
def slow_effort(heights):
    """Reference: try every threshold from small to large, and see whether you can reach the end using only steps whose height difference is within the threshold."""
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
    (([[1, 8], [2, 3]],), 1),                          # go down, then right: each step differs by only 1
    (([[1, 2, 9], [9, 3, 9], [9, 4, 5]],), 1),         # follow the little trail 1 → 2 → 3 → 4 → 5
])
def make_heights(rng):
    rows, cols = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.randint(0, 12) for _ in range(cols)] for _ in range(rows)],)


check(minimum_effort, random_cases(make_heights, slow_effort))

# %% [markdown]
# The same idea also finds the route with the "highest chance of success" (LeetCode 1514): multiplying probabilities can only make them smaller, never larger,
# so swap "smallest distance" for "largest probability" and always take out the route with the highest probability (`heapq` is a min-heap, so push negated values).
#
# ## 6. A small experiment: two ways to find the minimum
#
# The article mentions two ways to find "the closest vertex right now": use a priority queue, or scan every vertex each time.
# On a graph with few edges, the priority queue is much faster; on a graph where almost every pair of vertices is connected, the two end up about the same.

# %%
import time


def dijkstra_scan(n, adj, s):
    """The version that scans every vertex to find the minimum each time, O(V²)."""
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
    print(f"{n} vertices, {4 * n} edges: priority queue {1000 * (t1 - t0):.1f} ms, scanning each time {1000 * (t2 - t1):.1f} ms. Same answer? {a == b}")
except NotImplementedError:
    print("✏️ Finish dijkstra above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - LeetCode: [743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py), [1631. Path With Minimum Effort](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1631_path_with_minimum_effort.py), [1514. Path with Maximum Probability](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1514_path_with_maximum_probability.py) (our solutions; comments in Chinese)
# - CPE problem (Taiwan's CPE programming exam): [our solution to UVa 10986 Sending email](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10986_sending_email.py)
# - The next notebook is `ch22-shortest-paths.ipynb`: what do you do when edge lengths can be negative? Bellman–Ford, DAGs, and difference constraints.
