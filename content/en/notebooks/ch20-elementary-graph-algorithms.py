# %% [markdown]
# # Elementary Graph Algorithms: DFS, Topological Sort and Strongly Connected Components
#
# Companion article: [Elementary Graph Algorithms](https://algorithm.sectools.tw/en/graph/elementary/)
#
# 1. Two representations: adjacency lists and adjacency matrices
# 2. Write `dfs_times` yourself: record each vertex's discovery time and finish time
# 3. Write `topological_sort` yourself: order by finish time, largest first, and catch cycles along the way
# 4. Challenge: the lexicographically smallest topological order (Kahn + a min-heap, a LeetCode 210-style problem)
# 5. Write `strongly_connected_components` yourself: Kosaraju's two passes of DFS

# %% [include] _check.py

# %% [markdown]
# ## 1. Two representations
#
# Every graph in this notebook is an adjacency list stored in a `dict`: **every vertex is a key** (a vertex with no neighbors maps to an empty list),
# and `graph[u]` lists the vertices `u` points to, in the order DFS will check them. The keys of a `dict` have an order too (the order they were inserted), and the main loop of DFS picks its starting vertices in that order.
#
# Below is the 8-vertex directed graph from the article. Let's also turn it into an adjacency matrix and compare the two.

# %%
example = {
    "A": ["B", "C", "D"],
    "B": ["C", "E"],
    "C": ["A"],
    "D": ["C", "F"],
    "E": ["C"],
    "F": ["D", "G"],
    "G": [],
    "H": ["E", "G"],
}

names = list(example)
index = {name: i for i, name in enumerate(names)}
matrix = [[0] * len(names) for _ in names]
for u, targets in example.items():
    for v in targets:
        matrix[index[u]][index[v]] = 1

print("   " + " ".join(names))
for u in names:
    print(u, " " + " ".join(str(x) for x in matrix[index[u]]))
edges = sum(len(t) for t in example.values())
print(f"The adjacency list stores only {edges} neighbors, but the adjacency matrix has {len(names) ** 2} cells, and {len(names) ** 2 - edges} of them are 0.")

# %% [markdown]
# ## 2. The two times of depth-first search
#
# Please complete `dfs_times(graph)`: run DFS over the whole graph and return two `dict`s `(d, f)`, holding each vertex's discovery time and finish time.
#
# - The clock starts at 0. Each time you discover or finish a vertex, add 1 to the clock first and then record it, so the times run from 1 to 2V.
# - The main loop picks unvisited vertices as starting points in the key order of `graph`; each vertex's neighbors are checked in list order.
# - "Not visited yet" can be tested simply as "`u` is not in `d`."
#
# Recursion is the most natural way to write it: `visit(u)` records `d[u]` first, calls `visit` on every neighbor that hasn't been visited, and finally records `f[u]`.

# %% site
def dfs_times(graph):
    """Return (d, f): each vertex's discovery time and finish time (times start at 1)."""
    d, f = {}, {}
    time = 0
    ### BEGIN SOLUTION

    def visit(u):
        nonlocal time
        time += 1
        d[u] = time                     # discover u: it turns from white to gray
        for v in graph[u]:
            if v not in d:              # v is still white: go down along a tree edge
                visit(v)
        time += 1
        f[u] = time                     # all of u's edges are done: it turns black

    for u in graph:                     # main loop: the root of each depth-first tree
        if u not in d:
            visit(u)
    return d, f
    ### END SOLUTION

# %% [markdown]
# ### Another way: manage the stack yourself
#
# Python's default recursion limit is about 1000 levels, so the recursive version fails when the graph is one long chain.
# Below is a loop version that uses its own stack: the stack holds "a vertex" and "how far through its neighbors we've gotten," and it behaves exactly like the recursion.
# We also use it as the reference to check your `dfs_times`.

# %%
def dfs_times_iterative(graph):
    d, f = {}, {}
    time = 0
    for root in graph:
        if root in d:
            continue
        time += 1
        d[root] = time
        stack = [(root, 0)]                         # (vertex, position of the next neighbor to look at)
        while stack:
            u, i = stack[-1]
            if i < len(graph[u]):
                stack[-1] = (u, i + 1)
                v = graph[u][i]
                if v not in d:
                    time += 1
                    d[v] = time
                    stack.append((v, 0))
            else:
                stack.pop()
                time += 1
                f[u] = time
    return d, f


def make_digraph(rng, n_max=8):
    """A random directed graph: the vertices are 0..n-1 (the key order is shuffled too), and neighbor order is random."""
    n = rng.randint(1, n_max)
    p = rng.choice([0.15, 0.3, 0.5])
    keys = list(range(n))
    rng.shuffle(keys)
    graph = {}
    for u in keys:
        targets = [v for v in range(n) if v != u and rng.random() < p]
        rng.shuffle(targets)
        graph[u] = targets
    return graph


check(dfs_times, [
    (({"A": []},), ({"A": 1}, {"A": 2})),
    (({"A": ["B"], "B": []},), ({"A": 1, "B": 2}, {"A": 4, "B": 3})),
    (({"B": [], "A": ["B"]},), ({"B": 1, "A": 3}, {"B": 2, "A": 4})),          # the main loop sees B first
    ((example,), ({"A": 1, "B": 2, "C": 3, "E": 5, "D": 8, "F": 9, "G": 10, "H": 15},
                  {"C": 4, "E": 6, "B": 7, "G": 11, "F": 12, "D": 13, "A": 14, "H": 16})),
])
check(dfs_times, random_cases(lambda rng: (make_digraph(rng),), dfs_times_iterative))

# %% [markdown]
# Line the times up in a row and you'll see the **parenthesis structure** described in the article: each vertex's "(" and ")" come in a pair, and two pairs either nest one inside the other or sit side by side.

# %%
def parenthesis(d, f):
    events = [(t, f"({u}") for u, t in d.items()] + [(t, f"{u})") for u, t in f.items()]
    return " ".join(text for _, text in sorted(events))


try:
    print(parenthesis(*dfs_times(example)))
except NotImplementedError:
    print("✏️ Finish dfs_times above first, then come back and run this cell.")

# %% [markdown]
# ### Classifying every edge along the way
#
# The code `dfs_classify` next to the DFS animation in the article is just `dfs_times` doing one extra job: when it sees an edge `u → v`, it classifies the edge by the state of `v`.
# You don't need to store colors separately: a vertex not in `d` is white, one in `d` but not yet in `f` is gray, and one already in `f` is black.

# %%
def dfs_classify(graph):
    d, f, kind = {}, {}, {}
    time = 0
    def visit(u):
        nonlocal time
        time += 1
        d[u] = time                 # discover u: it turns gray
        for v in graph[u]:
            if v not in d:          # v is white: tree edge
                kind[u, v] = 'tree'
                visit(v)
            elif v not in f:        # v is gray: back edge
                kind[u, v] = 'back'
            elif d[u] < d[v]:     # black, discovered later than u
                kind[u, v] = 'forward'
            else:                   # black, discovered earlier than u
                kind[u, v] = 'cross'
        time += 1
        f[u] = time                 # u is finished: it turns black
    for u in graph:                 # main loop: pick starting vertices in order
        if u not in d:
            visit(u)
    return d, f, kind


_, _, kinds = dfs_classify(example)
for name in ("tree", "back", "forward", "cross"):
    print(f"{name + ' edges:':15}", ", ".join(f"{u}→{v}" for (u, v), k in kinds.items() if k == name))

# %% [markdown]
# ## 3. Topological sort
#
# Please complete `topological_sort(graph)`: if the graph is a DAG, return a topological order (a list in which, for every edge `u → v`, `u` comes before `v`);
# if the graph has a cycle, return `None`.
#
# Use the first method from the article: run DFS, write down each vertex as it finishes, and at the end reverse that "finishing order."
# To catch a cycle, you need to tell gray from black: an edge that points to a **gray** vertex (one still on the current path) is a back edge, which means there is a cycle.
# There is usually more than one topological order; returning any correct one is fine.

# %% site
def topological_sort(graph):
    """Return a topological order (a list) if graph is a DAG, or None if it has a cycle."""
    ### BEGIN SOLUTION
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {u: WHITE for u in graph}
    finished = []

    def visit(u):
        color[u] = GRAY
        for v in graph[u]:
            if color[v] == GRAY:            # back edge: v is still on the current path, so there is a cycle
                return False
            if color[v] == WHITE and not visit(v):
                return False
        color[u] = BLACK
        finished.append(u)                  # the finishing order
        return True

    for u in graph:
        if color[u] == WHITE and not visit(u):
            return None
    finished.reverse()                      # largest finish time first
    return finished
    ### END SOLUTION

# %%
from itertools import permutations


def is_valid_order(graph, order):
    if sorted(order, key=repr) != sorted(graph, key=repr):
        return False
    pos = {u: i for i, u in enumerate(order)}
    return all(pos[u] < pos[v] for u in graph for v in graph[u])


def topo_verdict(graph):
    """Call topological_sort and return 'cycle' (it says there's a cycle), 'ok' (it produced a correct order) or 'wrong'."""
    order = topological_sort(graph)
    if order is None:
        return "cycle"
    return "ok" if is_valid_order(graph, order) else "wrong"


def topo_verdict_brute(graph):
    """Brute-force reference: try every permutation; if any one makes every edge point to the right, the graph is a DAG."""
    for order in permutations(graph):
        if is_valid_order(graph, order):
            return "ok"
    return "cycle"


def make_maybe_dag(rng):
    """Half the time make a DAG (edges only go from smaller to larger numbers, then the numbers are shuffled); half the time make it fully random."""
    n = rng.randint(1, 6)
    label = list(range(n))
    rng.shuffle(label)
    graph = {label[u]: [] for u in range(n)}
    acyclic = rng.random() < 0.5
    for u in range(n):
        for v in range(n):
            if u != v and (u < v or not acyclic) and rng.random() < 0.35:
                graph[label[u]].append(label[v])
    return (graph,)


# Course prerequisites: Intro = Intro to Computing, Prog = Programming, DS = Data Structures, Disc = Discrete Math,
# Algo = Algorithms, Proj = Capstone Project, Calc = Calculus, Prob = Probability
courses = {
    "Intro": ["Prog"], "Prog": ["DS"], "DS": ["Algo", "Proj"], "Disc": ["Algo"],
    "Algo": ["Proj"], "Proj": [], "Calc": ["Prob"], "Prob": ["Algo"],
}
check(topo_verdict, [
    (({"A": []},), "ok"),
    (({"A": ["A"]},), "cycle"),                                  # a vertex pointing to itself is a cycle too
    (({"A": ["B"], "B": ["A"]},), "cycle"),
    (({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []},), "ok"),
    ((courses,), "ok"),
    (({**courses, "Algo": ["Proj", "Prog"]},), "cycle"),                 # adding Algo → Prog closes a cycle
], name="topological_sort")
check(topo_verdict, random_cases(make_maybe_dag, topo_verdict_brute), name="topological_sort")

# %% [markdown]
# ### Another method: Kahn's algorithm
#
# The second method in the article doesn't use DFS at all. First count each vertex's in-degree and put the vertices with in-degree 0 into a queue. Each time you take one out, remove the edges it points along,
# and put any vertex whose in-degree drops to 0 into the queue. If fewer vertices come out than there are in the graph, there is a cycle. Below is `kahn_order`, the code next to the animation in the article.

# %%
from collections import deque


def kahn_order(graph):
    indeg = {u: 0 for u in graph}
    for u in graph:
        for v in graph[u]:
            indeg[v] += 1           # count the in-degrees
    queue = deque(u for u in graph if indeg[u] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)             # add it to the order
        for v in graph[u]:
            indeg[v] -= 1           # remove u → v
            if indeg[v] == 0:
                queue.append(v)     # v is ready to be placed
    if len(order) < len(graph):
        return None                 # there is a cycle
    return order


print("Course order:", kahn_order(courses))
print("After adding Algo → Prog:", kahn_order({**courses, "Algo": ["Proj", "Prog"]}))

# %% [markdown]
# ## 4. Challenge: the lexicographically smallest topological order
#
# Suppose that whenever several courses are available at the same time, the school says you must always take the one with the **smallest number** first. Please complete `smallest_topological_order(graph)`:
# return the lexicographically smallest topological order, or `None` if there is a cycle. Here every vertex is an integer.
#
# All you have to do is replace the queue in `kahn_order` above with a min-heap (`heapq`). Then each vertex you take out is "the smallest of the vertices that can be placed right now."
#
# LeetCode [207. Course Schedule](https://leetcode.com/problems/course-schedule/) (can every course be finished?) and
# [210. Course Schedule II](https://leetcode.com/problems/course-schedule-ii/) (produce one valid order) are problems of this kind;
# [UVa 11060 Beverages](https://onlinejudge.org/external/110/11060.pdf), from Taiwan's CPE programming exam, is also a topological sort where "when several are available, pick one by a rule."

# %%
import heapq


def smallest_topological_order(graph):
    """Vertices are integers. Return the lexicographically smallest topological order (a list), or None if there is a cycle."""
    ### BEGIN SOLUTION
    indeg = {u: 0 for u in graph}
    for u in graph:
        for v in graph[u]:
            indeg[v] += 1
    ready = [u for u in graph if indeg[u] == 0]
    heapq.heapify(ready)                    # min-heap: always take out the smallest
    order = []
    while ready:
        u = heapq.heappop(ready)
        order.append(u)
        for v in graph[u]:                  # remove the edges leaving u
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(ready, v)
    return order if len(order) == len(graph) else None   # if not everything gets placed, there is a cycle
    ### END SOLUTION

# %%
def smallest_order_brute(graph):
    """Brute-force reference: list all permutations in lexicographic order; the first valid one is the answer."""
    for order in permutations(sorted(graph)):
        if is_valid_order(graph, order):
            return list(order)
    return None


check(smallest_topological_order, [
    (({0: []},), [0]),
    (({0: [1], 1: [0]},), None),
    (({2: [0, 1], 0: [3], 1: [3], 3: [], 4: [1]},), [2, 0, 4, 1, 3]),
    (({3: [], 2: [], 1: [], 0: []},), [0, 1, 2, 3]),
    (({0: [1], 1: [2], 2: [], 3: [0]},), [3, 0, 1, 2]),
])
check(smallest_topological_order, random_cases(make_maybe_dag, smallest_order_brute))

# %% [markdown]
# ## 5. Strongly connected components
#
# Please complete `strongly_connected_components(graph)`: return all the strongly connected components. To make answers easy to compare,
# each component is a **sorted** list, and the whole result is sorted too (`sorted(...)`), after each component has been sorted.
#
# Kosaraju's algorithm from the article has just three steps:
#
# 1. Run DFS on `graph` and record the order in which vertices finish.
# 2. Build the transpose graph: every edge `u → v` becomes `v → u`.
# 3. Pick starting vertices in order of finish time, largest first, and run DFS on the transpose graph; the vertices reached in each run form one component.
#
# [UVa 247 Calling Circles](https://onlinejudge.org/external/2/247.pdf) (find the little circles of people who all call one another) and
# [UVa 11838 Come and Go](https://onlinejudge.org/external/118/11838.pdf) (is the whole city a single strongly connected component?), both from Taiwan's CPE exam, are problems of this kind.

# %% site
def strongly_connected_components(graph):
    """Kosaraju: return a list of strongly connected components; each component is a sorted list, and the whole list is sorted."""
    ### BEGIN SOLUTION
    # Step 1: run DFS on the original graph and record the finishing order
    seen, finished = set(), []

    def visit(u):
        seen.add(u)
        for v in graph[u]:
            if v not in seen:
                visit(v)
        finished.append(u)

    for u in graph:
        if u not in seen:
            visit(u)

    # Step 2: the transpose graph
    reverse = {u: [] for u in graph}
    for u in graph:
        for v in graph[u]:
            reverse[v].append(u)

    # Step 3: largest finish time first, collect components on the transpose graph
    owner = {}

    def collect(u, members):
        owner[u] = True
        members.append(u)
        for v in reverse[u]:
            if v not in owner:
                collect(v, members)

    components = []
    for u in reversed(finished):
        if u not in owner:
            members = []
            collect(u, members)
            components.append(sorted(members))
    return sorted(components)
    ### END SOLUTION

# %%
def scc_brute(graph):
    """Brute-force reference: first find every vertex each vertex can reach, then group together vertices that can reach each other."""
    reach = {}
    for s in graph:
        seen, stack = {s}, [s]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        reach[s] = seen
    groups = []
    placed = set()
    for u in sorted(graph):
        if u in placed:
            continue
        group = sorted(v for v in graph if v in reach[u] and u in reach[v])
        placed.update(group)
        groups.append(group)
    return sorted(groups)


scc_example = {
    "A": ["B"], "B": ["C", "D"], "C": ["A", "E"], "D": ["E", "G"],
    "E": ["D", "F"], "F": ["G"], "G": ["H"], "H": ["F"],
}
check(strongly_connected_components, [
    (({"A": []},), [["A"]]),
    (({"A": ["B"], "B": []},), [["A"], ["B"]]),
    (({"A": ["B"], "B": ["A"]},), [["A", "B"]]),
    ((scc_example,), [["A", "B", "C"], ["D", "E"], ["F", "G", "H"]]),
    ((example,), [["A", "B", "C", "D", "E", "F"], ["G"], ["H"]]),
])
check(strongly_connected_components, random_cases(lambda rng: (make_digraph(rng, 9),), scc_brute))

# %% [markdown]
# Once you have the strongly connected components, you can "condense" the graph: shrink each component into a single vertex. The resulting component graph is always a DAG, so you can go on and sort it topologically.

# %%
try:
    comps = strongly_connected_components(scc_example)
    which = {u: i for i, comp in enumerate(comps) for u in comp}
    condensed = {i: sorted({which[v] for u in comp for v in scc_example[u] if which[v] != i}) for i, comp in enumerate(comps)}
    for i, comp in enumerate(comps):
        print(f"Component {i}: {comp}, points to components {condensed[i]}")
    print("Topological order of the component graph:", topological_sort(condensed))
except NotImplementedError:
    print("✏️ Finish strongly_connected_components and topological_sort above first, then come back and run this cell.")

# %% [markdown]
# ## What's next
#
# - LeetCode: [207. Course Schedule](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0207_course_schedule.py),
#   [210. Course Schedule II](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0210_course_schedule_ii.py),
#   [797. All Paths From Source to Target](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0797_all_paths_from_source_to_target.py)
#   (our solutions; comments in Chinese)
# - CPE problem (Taiwan's CPE programming exam): [our solution to UVa 572 Oil Deposits](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva572_oil_deposits.py) (count connected oil fields with DFS)
# - The next notebook is `ch21-minimum-spanning-trees.ipynb`: give every edge a cost, and connect all the vertices for the smallest total cost.
