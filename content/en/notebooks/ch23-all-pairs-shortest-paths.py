# %% [markdown]
# # All-Pairs Shortest Paths
#
# Companion article: [All-Pairs Shortest Paths](https://algorithm.sectools.tw/en/graph/all-pairs-shortest-paths/)
#
# 1. See "one more edge" through min-plus multiplication
# 2. Write `floyd_warshall` yourself: three loops, with k on the outside
# 3. Write `get_path` yourself: rebuild a path from the `nxt` table
# 4. Write `transitive_closure` yourself: only ask whether you can get there
# 5. Write `johnson` yourself: reweight the edges so Dijkstra can handle negative ones too
# 6. Challenge: the city with the fewest neighbors within a threshold distance (a LeetCode 1334-style problem)
# 7. A small experiment: if k goes in the innermost loop, how often does it go wrong?

# %% [include] _check.py

# %% [markdown]
# ## 1. One more edge: min-plus multiplication
#
# In this notebook, graphs are mostly stored as an **adjacency matrix**: `w[i][j]` is the length of the edge `i → j`, `INF` if there is no such edge, and `w[i][i]` is 0.
# Edge lengths may be negative, but except in section 5 we assume the graph has no negative cycle.
#
# The example on the website has five vertices A–E (numbered 0–4). Doing one min-plus multiplication of a matrix with `w` means "allow one more edge."
# Below we print the row for paths leaving E and watch how it changes as the edge limit grows.

# %%
INF = float("inf")


def min_plus(a, b):
    """Matrix multiplication with "sum" replaced by "min" and "times" replaced by "plus"."""
    n = len(a)
    return [[min(a[i][k] + b[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)]


def to_matrix(n, edges):
    """Turn a list of edges (u, v, w) into an adjacency matrix; if a pair has several edges, keep the shortest."""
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
    print(f"At most {m} edge(s): E to A..E =", " ".join(text(x) for x in L[4]))
    L = min_plus(L, site_w)

# %% [markdown]
# The shortest path from E to A, E → D → C → B → A, has 4 edges, so the 7 only shows up once `m = 4`.
# Repeated squaring (`L = min_plus(L, L)`) doubles the edge limit each time: 1, 2, 4, 8, ... and quickly passes `n − 1`.

# %%
def apsp_by_squaring(w):
    n, m, L = len(w), 1, w
    while m < n - 1:
        L = min_plus(L, L)     # at most 2m edges = two pieces of at most m edges each
        m *= 2
    return L


for row in apsp_by_squaring(site_w):
    print(" ".join(f"{text(x):>3}" for x in row))

# %% [markdown]
# ## 2. Floyd–Warshall
#
# Allow one intermediate vertex `k` at a time, and ask every cell `(i, j)`: "Is it shorter to go to `k` first and then leave from `k`?"
#
# Please complete `floyd_warshall(w)`, which returns `(d, nxt)`:
#
# - `d[i][j]` is the shortest distance from `i` to `j` (`INF` if `j` can't be reached).
# - `nxt[i][j]` is the first vertex to step to when heading from `i` toward `j`; it's `None` if `j` can't be reached, and `nxt[i][i]` is `i`.
# - Don't modify the `w` you are given (make a copy first).
# - Remember: `k` must be the outermost loop.

# %% site
def floyd_warshall(w):
    """w is an adjacency matrix (INF for no edge, 0 on the diagonal). Returns (shortest-distance table d, first-step table nxt)."""
    ### BEGIN SOLUTION
    n = len(w)
    d = [row[:] for row in w]          # at first, only single direct edges
    nxt = [[j if d[i][j] < INF else None for j in range(n)]
           for i in range(n)]
    for k in range(n):                 # k must be the outermost loop
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
                    nxt[i][j] = nxt[i][k]   # the new route starts with the piece from i to k
    return d, nxt
    ### END SOLUTION

# %% [markdown]
# The "brute-force" answer used by the tests walks every path between each pair that never visits a vertex twice. Without negative cycles, a shortest path never needs to repeat a vertex, so that is enough.
#
# How do we make sure a random graph has no negative cycle? First pick an arbitrary number `p` for every vertex, and set each edge's length to "a non-negative number + p[u] − p[v]".
# Going around a cycle, all the `p` values are added once and subtracted once, so they cancel, and the cycle's length is just the sum of those non-negative numbers, which can't be negative. A single edge, however, can still be negative.
# (This is exactly the "reweighting" from Johnson's algorithm in section 5, used in reverse!)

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
    (([[0]],), [[0]]),                                                       # just one vertex
    (([[0, 5], [INF, 0]],), [[0, 5], [INF, 0]]),                             # the reverse direction can't be reached
    (([[0, 4, 5], [INF, 0, -2], [1, INF, 0]],), [[0, 4, 2], [-1, 0, -2], [1, 5, 0]]),   # the practice question on the website
    ((site_w,), [[0, 3, 4, 2, 1], [3, 0, 7, 5, 4], [2, -1, 0, 4, 3], [4, 1, 2, 0, 5], [7, 4, 5, 3, 0]]),
], name="floyd_warshall")
check(fw_distances, random_cases(make_matrix, brute_all_pairs), name="floyd_warshall")

# %% [markdown]
# ## 3. Rebuilding the paths
#
# Please complete `get_path(nxt, i, j)`: return the path from `i` to `j` (a list of vertex numbers that starts with `i` and ends with `j`), or `[]` if `j` can't be reached.
# When `i == j`, the path is just `[i]`.
#
# The tests use your `floyd_warshall` and `get_path` to find a path, then add up the edge lengths along it and check that the total equals the shortest distance.

# %% site
def get_path(nxt, i, j):
    """Rebuild the path from i to j using the nxt table from floyd_warshall; return [] if j can't be reached."""
    ### BEGIN SOLUTION
    if nxt[i][j] is None:
        return []
    path = [i]
    while i != j:
        i = nxt[i][j]                  # move one step closer to j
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
        return f"the path starts or ends at the wrong vertex: {path}"
    total = 0
    for a, b in zip(path, path[1:]):
        if w[a][b] == INF:
            return f"the path uses {a} → {b}, but there is no such edge: {path}"
        total += w[a][b]
    return total


def make_route_case(rng):
    (w,) = make_matrix(rng)
    n = len(w)
    return (w, rng.randrange(n), rng.randrange(n))


check(route_length, [
    ((site_w, 0, 1), 3),          # A → D → C → B
    ((site_w, 4, 0), 7),          # E → D → C → B → A
    ((site_w, 2, 2), 0),          # from a vertex to itself
    (([[0, 5], [INF, 0]], 1, 0), INF),
], name="get_path")
check(route_length, random_cases(make_route_case, lambda w, i, j: brute_all_pairs(w)[i][j]), name="get_path")
try:
    path = get_path(floyd_warshall(site_w)[1], 0, 1)
    print("Path from A to B in the website's example:", " → ".join("ABCDE"[x] for x in path))
except NotImplementedError:
    print("Once floyd_warshall and get_path are done, this cell will print the path from A to B in the website's example.")

# %% [markdown]
# ## 4. Transitive closure: who can reach whom
#
# Please complete `transitive_closure(adj)`: `adj[i][j]` is `True` when there is an edge `i → j`.
# Return an `n × n` table of true/false values where `t[i][j]` means "`j` can be reached from `i`." Every vertex can always reach itself.
#
# The method is the same as Floyd–Warshall, except that "take the minimum, add" becomes "or, and."

# %% site
def transitive_closure(adj):
    """adj[i][j] is True when there is an edge i → j. Returns who can reach whom (every vertex reaches itself)."""
    ### BEGIN SOLUTION
    n = len(adj)
    t = [[adj[i][j] or i == j for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            if t[i][k]:                # only if i can reach k can a path pass through k
                for j in range(n):
                    if t[k][j]:
                        t[i][j] = True
    return t
    ### END SOLUTION

# %%
def brute_closure(adj):
    n = len(adj)
    t = [[False] * n for _ in range(n)]
    for s in range(n):                 # run one DFS from every vertex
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
    (([[F, T, F], [F, F, T], [F, F, F]],), [[T, T, T], [F, T, T], [F, F, T]]),    # a chain
    (([[F, T, F], [F, F, T], [T, F, F]],), [[T, T, T], [T, T, T], [T, T, T]]),    # a cycle: everyone reaches everyone
    (([[F, F], [F, F]],), [[T, F], [F, T]]),                                     # no edges
])
check(transitive_closure, random_cases(make_adj, brute_closure))

# %% [markdown]
# Bonus: store each row as the bits of one integer (bit `j` says whether `j` can be reached).
# Then "if `i` can reach `k`, merge row `k` into row `i`" is just one line: `row[i] |= row[k]`. Try rewriting it that way and compare the speed on a graph with 300 vertices.

# %% [markdown]
# ## 5. Johnson's algorithm
#
# In this section, graphs are given as a list of edges `(u, v, w)` instead. Vertices are numbered `0` to `n − 1`, edge lengths may be negative, and there may even be a negative cycle.
# Here are two tools to start with: `bellman_ford` from the previous chapter (it returns `None` when there is a negative cycle) and a `dijkstra` written with `heapq` (edge lengths must not be negative).
#
# Please complete `johnson(n, edges)`:
#
# 1. Add a new vertex `q = n`, connect `q` to every vertex with an edge of length 0, and run `bellman_ford` from `q` to get `h`. If there is a negative cycle, return `None`.
# 2. Reweight every edge to `w + h[u] − h[v]`. Now every edge is ≥ 0.
# 3. From every vertex `a`, run `dijkstra` with the new lengths, then convert back to the original distances: `d̂(a, b) − h[a] + h[b]`.
#
# Return the `n × n` distance table (`INF` where there is no way to get there).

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
            return None                # a negative cycle can be reached from the start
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
            continue                   # an outdated entry, skip it
        for v, w in adj[u]:
            if du + w < dist[v]:
                dist[v] = du + w
                heapq.heappush(heap, (dist[v], v))
    return dist

# %% site
def johnson(n, edges):
    """edges is a list of (u, v, w); w may be negative. Returns the shortest-distance table for every pair, or None if there is a negative cycle."""
    ### BEGIN SOLUTION
    q = n                              # the new vertex q
    extra = [(q, v, 0) for v in range(n)]
    h = bellman_ford(n + 1, edges + extra, q)
    if h is None:
        return None                    # there is a negative cycle
    new_edges = [(u, v, w + h[u] - h[v])
                 for u, v, w in edges]           # every one is ≥ 0
    dist = []
    for a in range(n):
        dh = dijkstra(n, new_edges, a)
        dist.append([dh[b] - h[a] + h[b] for b in range(n)])
    return dist
    ### END SOLUTION

# %% [markdown]
# The brute-force answer first checks for a negative cycle (from each vertex, look for a path that loops back to it with a negative total). If there is none, it uses `brute_all_pairs` from section 2.
# This time the random graphs are not guaranteed to be free of negative cycles; roughly one in ten has one.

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
    ((3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)]), None),            # 1 → 2 → 1 is a negative cycle
    ((4, [(0, 1, 2), (2, 3, -1), (3, 2, -1)]), None),           # a negative cycle counts even if 0 can't reach it
])
check(johnson, random_cases(make_edge_graph, brute_johnson))

# %% [markdown]
# ## 6. Challenge: the city with the fewest neighbors within a threshold distance
#
# There are `n` cities and some **two-way** roads `(u, v, w)`, where `w` is a positive integer. For each city, count how many other cities are within a shortest distance of at most `threshold`.
# Return the city with the smallest count; if several cities tie, return the one with the largest number.
# This is the same kind of problem as LeetCode [1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/).
#
# Hint: a two-way road is just two edges pointing in opposite directions. When there aren't many vertices (a few hundred at most), one run of Floyd–Warshall gives you every distance you need.

# %%
def find_the_city(n, edges, threshold):
    """edges are two-way roads (u, v, w). Returns the city with the fewest neighbors within the threshold; ties go to the largest number."""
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
        if count <= best_count:        # with <=, a later (larger-numbered) city wins a tie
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
    ((3, [(0, 1, 2), (1, 2, 2)], 3), 2),                        # 1 in the middle reaches both sides; 0 and 2 tie, so take 2
    ((3, [(0, 1, 2), (1, 2, 2)], 4), 2),                        # with a looser threshold everyone reaches everyone; the tie goes to the largest
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 5)], 2), 3),             # 3 is far from everyone
    ((2, [], 5), 1),                                             # no roads, so both have 0 neighbors
])
check(find_the_city, random_cases(make_city, brute_city))

# %% [markdown]
# ## 7. A small experiment: k in the innermost loop
#
# If you write the three loops in the order `i`, `j`, `k`, the program still finishes. So how often does it actually get things wrong?
# Let's try it on 2000 random graphs, and also see what happens if we run the wrong version a few times over.

# %%
def wrong_order(w, repeat=1):
    n = len(w)
    d = [row[:] for row in w]
    for _ in range(repeat):
        for i in range(n):
            for j in range(n):
                for k in range(n):             # k has moved to the innermost loop
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
    return d


rng = random.Random(23)
graphs = []
for _ in range(2000):
    n = rng.randint(4, 8)
    w = [[0 if i == j else (rng.randint(1, 9) if rng.random() < 0.3 else INF) for j in range(n)] for i in range(n)]
    graphs.append((w, apsp_by_squaring(w)))   # all edge lengths are positive, so repeated squaring is always right

for repeat in (1, 2, 3):
    bad = sum(wrong_order(w, repeat) != answer for w, answer in graphs)
    print(f"Wrong loop order, {repeat} pass(es): {bad} of the 2000 graphs come out wrong")

# %% [markdown]
# With a single pass, a sizable share of the graphs come out wrong, and the mistakes are always on routes that need to pass through several vertices in the middle. Running more passes keeps improving things,
# because each pass can connect a few more pieces that have already been computed. A 2019 paper even proved that repeating the wrong order three times always gives the right answer.
# Still, rather than doing that, it's much simpler to put `k` in the outermost loop from the start.
#
# ## What's next
#
# - LeetCode: [1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1334_find_the_city_with_the_smallest_number_of_neighbors_at_a_threshold_distance.py) (Floyd–Warshall)
# - CPE problem: [a solution to UVa 10171 Meeting Prof. Miguel](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10171_meeting_prof_miguel.py) (run Floyd–Warshall once on each of two graphs). CPE is a programming proficiency exam in Taiwan that uses UVa problems.
# - The previous notebook is `ch22-shortest-paths.ipynb`; Bellman–Ford, the first step of Johnson's algorithm, is in there.
# - The next notebook is `ch24-maximum-flow.ipynb`: edges are no longer lengths, but pipes with a limit on how much can flow through them.
