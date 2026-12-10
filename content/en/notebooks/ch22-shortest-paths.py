# %% [markdown]
# # Single-Source Shortest Paths
#
# Companion article: [Single-Source Shortest Paths](https://algorithm.sectools.tw/en/graph/shortest-paths/)
#
# 1. Watch "relaxation" in text: how the estimates shrink step by step
# 2. Write `bellman_ford` yourself: negative edges are allowed, and negative cycles must be caught
# 3. Write `dag_shortest_paths` yourself: for a directed acyclic graph, one pass in topological order is enough
# 4. Write `solve_difference_constraints` yourself: turn a schedule into shortest paths
# 5. Challenge: the cheapest flight with at most k stops (a LeetCode 787-style problem)
# 6. A small experiment: the order of the edges changes how many rounds Bellman–Ford needs

# %% [include] _check.py

# %% [markdown]
# ## 1. First, watch "relaxation" at work
#
# In this notebook, a graph is always given as a "list of edges": the vertices are numbered `0` to `n - 1`, and each entry `(u, v, w)` in `edges`
# is an edge pointing from `u` to `v` with length `w` (`w` may be negative).
#
# Relaxing `(u, v, w)` means: if "first get to `u`, then take this edge" is shorter than the best way we currently know to reach `v`, switch to it.
# Below we use the small four-vertex graph from the website (S=0, A=1, B=2, T=3), relax the edges one by one in an order we choose, and watch how `d` changes.

# %%
INF = float("inf")   # use float infinity: INF plus any finite number is still INF, so it never gets "updated" by accident


def relax_trace(n, edges, s, order, names):
    d = [INF] * n
    d[s] = 0
    text = lambda x: "∞" if x == INF else str(x)
    show = lambda: "  ".join(f"{names[k]}={text(d[k])}" for k in range(n))
    print("At first:", show())
    for k in order:
        u, v, w = edges[k]
        cand = d[u] + w
        if cand < d[v]:
            old, d[v] = d[v], cand
            print(f"Relax {names[u]}→{names[v]}: {text(d[u])} + {w} = {text(cand)} is less than {text(old)}, update → {show()}")
        else:
            print(f"Relax {names[u]}→{names[v]}: {text(d[u])} + {w} = {text(cand)} is not less than {text(d[v])}, no change")
    print("At the end:", show())


small_edges = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5)]
relax_trace(4, small_edges, 0, [0, 1, 3, 4, 2, 0, 3], "SABT")

# %% [markdown]
# Notice two things: every update only makes `d` smaller, and no matter what the order is, `d` never drops below the true shortest distance (S=0, A=3, B=1, T=4).
# Once the three edges of the shortest path S → B → A → T have been relaxed in order, T's answer is correct.
#
# ## 2. Bellman–Ford
#
# If you don't know which order to relax in, relax every edge once in each round, and do `n - 1` rounds.
# Then check one more time: if some edge can still make a distance smaller, the source can reach a negative cycle.
#
# Please complete `bellman_ford(n, edges, s)`:
#
# - Return a list of length `n` whose entry `v` is the shortest distance from `s` to `v`; write `INF` for vertices you can't reach.
# - If the source can reach a negative cycle, return `None`.
# - Bonus: stop early when a round changes nothing.

# %% site
def bellman_ford(n, edges, s):
    """Vertices are numbered 0..n-1, and edges is a list of (u, v, w).
    Return the shortest distance from s to every vertex (INF if unreachable); return None if s can reach a negative cycle."""
    ### BEGIN SOLUTION
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]:          # when d[u] is INF, INF + w is still INF, so nothing is updated by mistake
                d[v] = d[u] + w
                changed = True
        if not changed:                  # nothing changed this round, and nothing will change later either
            break
    for u, v, w in edges:                # one final check
        if d[u] + w < d[v]:
            return None                  # still relaxable: the source can reach a negative cycle
    return d
    ### END SOLUTION

# %% [markdown]
# The "brute-force" answer used for testing doesn't relax anything: it walks every path from the source that never repeats a vertex and keeps the smallest total.
# For negative cycles, it starts from every reachable vertex and looks for a loop back to itself with a negative total. It only suits very small graphs, but it is easy to understand and hard to get wrong.

# %%
def brute_shortest(n, edges, s):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    reach, stack = {s}, [s]                    # first, find the vertices the source can reach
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
    ((1, [], 0), [0]),                                                    # just the source by itself
    ((3, [], 1), [INF, 0, INF]),                                          # no edges at all
    ((4, small_edges, 0), [0, 3, 1, 4]),                                  # the small graph from the website
    ((3, [(0, 1, 5), (1, 2, -3), (0, 2, 4)], 0), [0, 5, 2]),              # a negative edge makes the detour worth it
    ((3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)], 0), None),                   # 1 → 2 → 1 is a negative cycle
    ((4, [(0, 1, 2), (2, 3, -1), (3, 2, -1)], 0), [0, 2, INF, INF]),      # a negative cycle the source can't reach
    ((2, [(0, 1, 3), (0, 1, 1)], 0), [0, 1]),                             # two edges between the same two vertices
])
check(bellman_ford, random_cases(make_graph, brute_shortest))

# %% [markdown]
# ## 3. Directed acyclic graphs: one pass in topological order
#
# If the graph has no cycles, first do a topological sort so that every edge points from left to right; then go from left to right and relax the edges leaving each vertex.
# Each edge is touched only once, for O(V + E) in total, and negative edge lengths are no problem.
#
# For the topological sort we use Kahn's method from Chapter 20, and `topological_order` is already written for you:
# first put the vertices that "no edge points into" in the list; each time you process a vertex, remove its outgoing edges, and when a vertex's in-degree drops to 0, append it to the list.

# %%
def topological_order(n, adj):
    """adj[u] is a list of (v, w). Return a topological order (every edge points from an earlier vertex to a later one)."""
    indeg = [0] * n
    for u in range(n):
        for v, _ in adj[u]:
            indeg[v] += 1
    order = [u for u in range(n) if indeg[u] == 0]   # start with the vertices of in-degree 0
    i = 0
    while i < len(order):                            # order keeps growing while we walk through it
        u = order[i]
        i += 1
        for v, _ in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                order.append(v)
    return order


print(topological_order(4, [[(1, 0), (2, 0)], [(3, 0)], [(1, 0)], []]))   # 0 → 2 → 1 → 3

# %% [markdown]
# Please complete `dag_shortest_paths(n, edges, s)`: first turn the edges into an adjacency list, order the vertices with `topological_order`,
# then go from left to right and relax the edges leaving each vertex. Return the shortest distances from `s` (`INF` for vertices you can't reach).

# %% site
def dag_shortest_paths(n, edges, s):
    """edges form a directed acyclic graph. Relax in topological order and return the shortest distances from s (INF if unreachable)."""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    order = topological_order(n, adj)
    d = [INF] * n
    d[s] = 0
    for u in order:                      # left to right; each vertex is handled only once
        if d[u] == INF:
            continue                     # the source can't reach u, so skip its outgoing edges
        for v, w in adj[u]:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
    return d
    ### END SOLUTION

# %%
def make_dag(rng):
    n = rng.randint(1, 7)
    perm = list(range(n))
    rng.shuffle(perm)                                # a random topological order, so the numbers aren't already in order
    edges = []
    for _ in range(rng.randint(0, 12)):
        i, j = sorted(rng.sample(range(n), 2)) if n > 1 else (0, 0)
        if i < j:
            edges.append((perm[i], perm[j], rng.randint(-5, 9)))
    return (n, edges, rng.randrange(n))


check(dag_shortest_paths, [
    ((1, [], 0), [0]),
    ((6, [(0, 1, 3), (0, 2, 6), (1, 2, 2), (1, 3, 4), (2, 3, -2), (1, 4, 9),
          (3, 4, 1), (3, 5, 5), (2, 5, 8), (4, 5, -3)], 0), [0, 3, 5, 3, 4, 1]),   # the DAG from the website animation
    ((6, [(0, 1, 3), (0, 2, 6), (1, 2, 2), (1, 3, 4), (2, 3, -2), (1, 4, 9),
          (3, 4, 1), (3, 5, 5), (2, 5, 8), (4, 5, -3)], 3), [INF, INF, INF, 0, 1, -2]),  # a different source
    ((3, [(2, 1, -4), (1, 0, -4)], 2), [-8, -4, 0]),                                 # a DAG numbered backward
])
check(dag_shortest_paths, random_cases(make_dag, brute_shortest))

# %% [markdown]
# ## 4. Difference constraints: turn a schedule into shortest paths
#
# Every constraint has the form "`x[j] - x[i] <= b`". Treat it as an edge from `i` to `j` with length `b`,
# then add a dummy source with a length-0 edge to every variable. Run Bellman–Ford from the dummy source:
#
# - No negative cycle: let `x[i]` be the shortest distance, and you have a solution (the triangle inequality `d[j] <= d[i] + b` is exactly the constraint).
# - A negative cycle: adding up the constraints around the cycle gives "0 <= a negative number", so there is no solution.
#
# Please complete `solve_difference_constraints(n, constraints)`: return one solution (a list of length `n`) if there is one, or `None` if there isn't.
# You can call the `bellman_ford` you wrote in section 2 directly.

# %%
def solve_difference_constraints(n, constraints):
    """The variables are x[0..n-1]; each entry (i, j, b) in constraints means x[j] - x[i] <= b.
    Return one solution if there is one, otherwise None."""
    ### BEGIN SOLUTION
    edges = list(constraints)
    edges += [(n, i, 0) for i in range(n)]       # the dummy source is number n, with an edge to every variable
    d = bellman_ford(n + 1, edges, n)
    if d is None:
        return None                              # negative cycle: the constraints contradict each other
    return d[:n]
    ### END SOLUTION

# %% [markdown]
# One set of constraints can have many solutions (adding the same number to all of them still gives a solution), so the tests don't compare numbers; instead they check "does the solution you returned satisfy every constraint?"
# The brute-force answer simply tries every combination of integers in a large enough range.

# %%
import itertools


def constraints_result(n, constraints):
    x = solve_difference_constraints(n, constraints)
    if x is None:
        return "no solution"
    if len(x) == n and all(x[j] - x[i] <= b for i, j, b in constraints):
        return "solvable"
    return f"this solution breaks a constraint: {x}"


def brute_constraints(n, constraints):
    # if there is a solution, there is one inside [-2(n-1), 0] (the smallest b is -2)
    box = range(-2 * (n - 1), 1)
    for x in itertools.product(box, repeat=n):
        if all(x[j] - x[i] <= b for i, j, b in constraints):
            return "solvable"
    return "no solution"


def make_constraints(rng):
    n = rng.randint(1, 4)
    cons = []
    for _ in range(rng.randint(0, 6)):
        if n > 1:
            i, j = rng.sample(range(n), 2)
            cons.append((i, j, rng.randint(-2, 3)))
    return (n, cons)


festival = [(2, 1, -1), (2, 4, 3), (4, 2, -1), (4, 3, -4), (3, 1, 2), (1, 4, 5)]   # the showcase from the website (variable 0 is unused)
check(constraints_result, [
    ((5, festival), "solvable"),
    ((5, festival + [(3, 4, 3)]), "no solution"),          # adding "show - posters <= 3" creates a contradiction
    ((3, [(0, 1, 3), (1, 2, -2), (2, 0, 1)]), "solvable"),
    ((3, [(0, 1, 3), (1, 2, -2), (2, 0, -2)]), "no solution"),
    ((2, []), "solvable"),
], name="solve_difference_constraints")
check(constraints_result, random_cases(make_constraints, brute_constraints), name="solve_difference_constraints")

# %% [markdown]
# ## 5. Challenge: the cheapest flight with at most k stops
#
# There are `n` cities and some one-way tickets `(u, v, price)`. To fly from `src` to `dst` with at most `k` stops (that is, at most `k + 1` flights),
# what is the lowest total price? If it can't be done, return `-1`. This is the same kind of problem as LeetCode [787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/).
#
# Hint: after round `t` of Bellman–Ford, every shortest route that uses "at most `t` edges" has been found, so `k + 1` rounds are all you need.
# But be careful: if you change `d` directly during a round, a value you just updated may immediately be used to relax the next edge, and you end up taking several flights within one round.
# In every round, relax using "a copy from the previous round".

# %%
def cheapest_within_k_stops(n, flights, src, dst, k):
    """Each entry (u, v, price) in flights is a one-way ticket. With at most k stops, return the lowest price; return -1 if it can't be done."""
    ### BEGIN SOLUTION
    cost = [INF] * n
    cost[src] = 0
    for _ in range(k + 1):                 # after round t: the lowest price using at most t flights
        prev = cost[:]                     # always use last round's values, so one round can't chain several flights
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
    ((3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 1), 200),     # one stop is cheaper than flying direct
    ((3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0), 500),     # no stops allowed, so fly direct
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 9)], 0, 3, 1), 9),  # the cheap route needs two stops, which is too many
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 1)], 0, 3, 1), -1),            # can't get there at all
    ((2, [(1, 0, 5)], 0, 1, 3), -1),                                  # the ticket goes the wrong way
])
check(cheapest_within_k_stops, random_cases(make_flights, brute_flights))

# %% [markdown]
# ## 6. A small experiment: the edge order changes how many rounds it takes
#
# Take a long chain 0 → 1 → 2 → … → n−1. If the edge list happens to follow the direction of the chain, round 1 gets everything right, and round 2 confirms nothing changed and stops;
# if the list is reversed, each round can move forward by only one edge, and all n − 1 rounds are needed. The answer is the same, but the effort is very different.

# %%
def rounds_needed(n, edges, s):
    """Return how many rounds Bellman–Ford (with early stopping) actually ran."""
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
for label, order in (("Along the chain", chain), ("Randomly shuffled", shuffled), ("Completely reversed", chain[::-1])):
    print(f"{label:<19}: ran {rounds_needed(n, order, 0):>2} rounds (at most {n - 1})")

# %% [markdown]
# This is also why "stopping early" is so useful in practice: many graphs don't need anywhere near V − 1 rounds. The worst case, though, is still O(VE).
#
# ## What's next
#
# - LeetCode: [our solution to 787. Cheapest Flights Within K Stops](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0787_cheapest_flights_within_k_stops.py) (Bellman–Ford with a limited number of rounds; comments in Chinese)
# - CPE problem: [our solution to UVa 558 Wormholes](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva558_wormholes.py) (finding a negative cycle with Bellman–Ford; CPE is Taiwan's programming proficiency exam; comments in Chinese)
# - The Dijkstra notebook is `ch22a-dijkstra.ipynb`; when there are no negative edges, it is much faster than Bellman–Ford.
# - The next notebook is `ch23-all-pairs-shortest-paths.ipynb`: the shortest distance between every pair of vertices, all at once.
