# %% [markdown]
# # Maximum Flow
#
# Companion article on the website: [Maximum Flow](https://algorithm.sectools.tw/en/graph/maximum-flow/)
#
# 1. Describe a flow network in code, and check whether a "flow" follows the rules
# 2. Write Edmonds–Karp yourself: use BFS to find augmenting paths in the residual network
# 3. Find a minimum cut from a maximum flow
# 4. Challenge: maximum bandwidth in an undirected network (a CPE-style problem, UVa 820)
# 5. A small experiment: deliberately picking the worst paths vs. picking the shortest paths with BFS

# %% [include] _check.py

# %% [markdown]
# ## 0. How we represent a network
#
# We describe a flow network with `n` vertices (numbered 0 to n − 1) and a list of edges `edges = [(u, v, capacity), ...]`.
# A "flow" is a list as long as `edges`: `flow[k]` is how much flows along edge k.
#
# Below is the website's "city water network": 0 is the reservoir s, 5 is the city t, and 1 to 4 are the four pumping stations A, B, C, D.
# `CITY_FLOW` is the flow that Edmonds–Karp ends up with; its total is 17.

# %%
CITY_N = 6
#        s→A        s→B         A→D        A→C         B→D        C→t        D→t         D→C
CITY = [(0, 1, 8), (0, 2, 10), (1, 4, 7), (1, 3, 10), (2, 4, 9), (3, 5, 7), (4, 5, 11), (4, 3, 3)]
CITY_FLOW = [8, 9, 5, 3, 9, 6, 11, 3]
NAMES = "sABCDt"

for (u, v, c), f in zip(CITY, CITY_FLOW):
    print(f"{NAMES[u]}→{NAMES[v]}: {f:>2} / {c:>2}")

# %% [markdown]
# ## 1. Is this a valid flow?
#
# A flow has to follow two rules at the same time:
#
# - **Capacity limit**: the flow on every edge satisfies `0 ≤ flow[k] ≤ capacity`.
# - **Flow conservation**: for every vertex other than s and t, the total flowing in equals the total flowing out.
#
# Please write `flow_value`: if both rules hold, return the value of the flow (the total leaving s, minus whatever flows back into s);
# if either rule is broken anywhere, return `None`.

# %%
def flow_value(n, edges, flow, s, t):
    """Return the value of flow if it is valid, or None if it is not."""
    ### BEGIN SOLUTION
    net = [0] * n                       # net[v]: total flowing out − total flowing in
    for (u, v, c), f in zip(edges, flow):
        if not 0 <= f <= c:
            return None                 # breaks the capacity limit
        net[u] += f
        net[v] -= f
    for v in range(n):
        if v not in (s, t) and net[v] != 0:
            return None                 # breaks flow conservation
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
    """A random network, with water sent along a few random paths (so it is usually a valid flow); now and then one edge is broken on purpose."""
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
    ((CITY_N, CITY, [8, 9, 5, 3, 9, 6, 11, 4], 0, 5), None),     # D→C only has capacity 3
    ((CITY_N, CITY, [8, 9, 5, 3, 9, 5, 11, 3], 0, 5), None),     # 6 flows into C but 5 flows out
    ((3, [(0, 1, 4), (1, 2, 4)], [-1, -1], 0, 2), None),         # flow can't be negative
    ((2, [(0, 1, 5), (1, 0, 5)], [5, 2], 0, 1), 3),               # water flowing back into s is subtracted
])
check(flow_value, random_cases(_random_flow_case, _flow_value_ref))

# %% [markdown]
# ## 2. Edmonds–Karp
#
# First we rewrite the network as a **residual network**: every edge `k` splits into two "residual edges".
# Number `2k` points forward (how much capacity is left to send more), and number `2k + 1` points backward (how much has been sent, which is how much can be taken back).
# The two residual edges are each other's "partner": `e ^ 1` is the partner of `e` (`^` is bitwise XOR, which swaps 2k and 2k + 1 exactly).
#
# `build_residual` below is already written for you.

# %% site
from collections import deque


def build_residual(n, edges):
    """Return (graph, to, cap): graph[u] lists the residual edges leaving u, to[e] is where residual edge e ends, cap[e] is how much it can still carry."""
    graph = [[] for _ in range(n)]
    to, cap = [], []
    for u, v, c in edges:
        graph[u].append(len(to)); to.append(v); cap.append(c)    # 2k: forward, can carry c at the start
        graph[v].append(len(to)); to.append(u); cap.append(0)    # 2k + 1: backward, nothing to take back yet
    return graph, to, cap

# %% [markdown]
# Next, please write `augment_once`: starting from `s` in the residual network, use **BFS** to find a path to `t` (you may only use residual edges with `cap[e] > 0`).
#
# - If there is no such path, return 0.
# - If there is one, find the smallest `cap[e]` along it (the bottleneck `b`). Then for every residual edge on the path do `cap[e] -= b` and, for its partner, `cap[e ^ 1] += b`. Finally return `b`.
#
# Hint: during the BFS, use `parent[v] = e` to remember which residual edge you used to reach v. Afterward, walk back from t to s by following `to[e ^ 1]`.
#
# Once you have it, `max_flow` simply keeps calling `augment_once` until it returns 0.

# %% site
def augment_once(graph, to, cap, s, t):
    """Use BFS to find a shortest augmenting path and send water along it. Return how much was sent (0 if no path exists). Modifies cap in place."""
    ### BEGIN SOLUTION
    parent = [-1] * len(graph)       # parent[v]: the residual edge used to reach v; -1 means not reached yet
    parent[s] = -2
    queue = deque([s])               # BFS starting from s
    while queue and parent[t] == -1:
        u = queue.popleft()
        for e in graph[u]:
            v = to[e]
            if cap[e] > 0 and parent[v] == -1:
                parent[v] = e
                queue.append(v)
    if parent[t] == -1:
        return 0                     # t can't be reached in the residual network: no augmenting path left
    path, v = [], t
    while v != s:                    # follow parent back to s
        path.append(parent[v])
        v = to[parent[v] ^ 1]
    b = min(cap[e] for e in path)    # the bottleneck
    for e in path:
        cap[e] -= b                  # b less room in this direction
        cap[e ^ 1] += b              # b more that can be taken back the other way
    return b
    ### END SOLUTION


def max_flow(n, edges, s, t):
    """Edmonds–Karp: keep finding shortest augmenting paths until there are none."""
    graph, to, cap = build_residual(n, edges)
    total = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            return total
        total += b

# %% [markdown]
# The "expected answers" in the tests come from the max-flow min-cut theorem: the maximum flow equals the smallest capacity among all cuts.
# When the network is tiny, we can try every way of choosing "which vertices sit on the same side as s". That is our brute-force answer.

# %%
def brute_min_cut(n, edges, s, t):
    """Try every split with s in S and t in T, and return the smallest cut capacity."""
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
    edges += [(u, v, rng.randint(1, 5)) for u, v, _ in edges if rng.random() < 0.15]   # parallel edges now and then
    return (n, edges, 0, n - 1)


UNDO = [(0, 1, 5), (0, 2, 4), (1, 4, 5), (1, 3, 6), (2, 4, 6), (3, 5, 6), (4, 5, 5)]
TRAP = [(0, 1, 100), (0, 2, 100), (1, 2, 1), (1, 3, 100), (2, 3, 100)]
check(max_flow, [
    ((CITY_N, CITY, 0, 5), 17),
    ((6, UNDO, 0, 5), 9),                              # reaching 9 requires taking back water on A→D
    ((4, TRAP, 0, 3), 200),
    ((3, [(0, 1, 5)], 0, 2), 0),                       # t can't be reached at all
    ((2, [(0, 1, 3), (0, 1, 4)], 0, 1), 7),            # two parallel edges
    ((3, [(0, 1, 4), (1, 0, 4), (1, 2, 3)], 0, 2), 3), # two edges pointing opposite ways
])
check(max_flow, random_cases(_random_network, brute_min_cut))

# %% [markdown]
# ### A small application: several sources, several sinks
#
# Two warehouses (0 and 1) ship goods to two stores (4 and 5), passing through transfer stations 2 and 3.
# Add a "super source" 8 that connects to every warehouse, and a "super sink" 9 that every store connects to, using a very large capacity. Now the problem has a single s and a single t again.

# %%
roads = [(0, 2, 6), (0, 3, 2), (1, 3, 5), (2, 4, 4), (2, 5, 3), (3, 5, 6), (3, 4, 1)]
BIG = 10 ** 9
super_edges = roads + [(8, 0, BIG), (8, 1, BIG), (4, 9, BIG), (5, 9, BIG)]
try:
    print("With both warehouses shipping, the most the stores can receive per day:", max_flow(10, super_edges, 8, 9))
except NotImplementedError:
    print("✏️ Finish augment_once above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Finding a minimum cut from a maximum flow
#
# Once the maximum flow is done, t can no longer be reached from s in the residual network. Collect the vertices that s can still reach as S, and put every other vertex in T.
# Every edge going from S to T must be completely full, and their capacities add up to exactly the maximum flow: that is a minimum cut.
#
# Please write `min_cut`, which returns `(max flow value, S)`, where `S` is a `set`. You can use `build_residual` and `augment_once` from above directly.

# %% site
def min_cut(n, edges, s, t):
    """Return (max flow value, S): S is the set of vertices reachable from s in the residual network after the maximum flow."""
    ### BEGIN SOLUTION
    graph, to, cap = build_residual(n, edges)
    total = 0
    while True:
        b = augment_once(graph, to, cap, s, t)
        if b == 0:
            break
        total += b
    side, stack = {s}, [s]              # in the final residual network, see how far we can get from s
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
    """Check min_cut's answer: the value equals the brute-force minimum cut, S contains s but not t, and the capacity of the cut S equals the value."""
    value, side = min_cut(n, edges, s, t)
    capacity = sum(c for u, v, c in edges if u in side and v not in side)
    return value == brute_min_cut(n, edges, s, t) and s in side and t not in side and capacity == value


check(min_cut, [((CITY_N, CITY, 0, 5), (17, {0, 2})), ((6, UNDO, 0, 5), (9, {0}))])
check(min_cut_is_right, random_cases(_random_network, lambda n, edges, s, t: True), name="min_cut")

# %% [markdown]
# ## 4. Challenge: maximum bandwidth in an undirected network
#
# This is a common problem type in CPE, Taiwan's collegiate programming proficiency exam ([UVa 820 - Internet Bandwidth](https://onlinejudge.org/external/8/820.pdf)).
# A network has `n` computers (numbered 1 to n) and some **two-way** links `(u, v, bandwidth)`. Data can travel along a link in either direction,
# but the two directions together can't exceed its bandwidth; the same pair of computers may also be joined by several links. Work out how much data can travel from `s` to `t` at the same time.
#
# Hint: a two-way link can be treated as two directed edges pointing in opposite directions, each with the link's bandwidth as its capacity.
# If data ends up running in both directions, the two simply cancel out, so this rewrite never makes the answer larger than it should be.

# %%
def bandwidth(n, s, t, links):
    """n computers (numbered 1..n); links is a list of two-way links (u, v, bandwidth). Return the maximum bandwidth from s to t."""
    ### BEGIN SOLUTION
    edges = []
    for u, v, c in links:
        edges.append((u - 1, v - 1, c))     # two-way: one directed edge in each direction
        edges.append((v - 1, u - 1, c))
    return max_flow(n, edges, s - 1, t - 1)
    ### END SOLUTION

# %%
def _brute_bandwidth(n, s, t, links):
    """Minimum cut of an undirected network: every link crossing between the two sides counts, whichever way it points."""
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
    ((2, 1, 2, [(1, 2, 3), (2, 1, 4)]), 7),          # two links between the same pair of computers
    ((3, 3, 1, [(1, 2, 9)]), 0),                     # computer 3 isn't connected to anything
    ((3, 1, 3, [(1, 2, 6), (2, 3, 4), (1, 3, 1)]), 5),
])
check(bandwidth, random_cases(_random_links, _brute_bandwidth))

# %% [markdown]
# ## 5. A small experiment: how much slower are badly chosen paths?
#
# The Ford–Fulkerson method only says "whenever you find an augmenting path, send water along it"; it doesn't say which one to pick.
# `worst_path_flow` below lists every augmenting path in each round and **deliberately picks the one with the smallest bottleneck**.
# For comparison we use Edmonds–Karp's BFS. The network is the website's "Example where careless path choices are slow", with the capacities scaled up to 1000.

# %%
def simple_paths(graph, to, cap, s, t):
    """List every path from s to t in the residual network that never visits a vertex twice (each path is a list of residual edge numbers)."""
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
        p = min(paths, key=lambda p: min(cap[e] for e in p))   # pick the worst one on purpose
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
print(f"Picking the worst path on purpose: max flow {value}, after {rounds} rounds of augmenting")
try:
    value, rounds = bfs_flow(4, big_trap, 0, 3)
    print(f"Edmonds–Karp (BFS): max flow {value}, after {rounds} rounds of augmenting")
except NotImplementedError:
    print("✏️ Finish augment_once above first, then come back and run this cell.")

# %% [markdown]
# Same answer, but one takes 2000 rounds and the other only 2. The number of rounds in Ford–Fulkerson can be as large as the maximum flow value itself,
# so it can get slow when capacities are large. Edmonds–Karp always picks the path with the fewest edges, so it needs at most O(VE) rounds, no matter how large the capacities are.
#
# ## What's next
#
# - CPE problem: [a solution to UVa 820](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva820_internet_bandwidth.py) (comments in Chinese)
# - The next notebook is `ch25-bipartite-matching.ipynb`: we use maximum flow for "matching" problems, then meet a few algorithms designed especially for matching.
