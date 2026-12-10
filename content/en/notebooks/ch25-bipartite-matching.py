# %% [markdown]
# # Matchings in Bipartite Graphs
#
# Companion article on the website: [Bipartite Matching](https://algorithm.sectools.tw/en/graph/bipartite-matching/)
#
# 1. Finding a maximum matching with augmenting paths (one at a time)
# 2. Hopcroft–Karp: several shortest augmenting paths in each phase
# 3. Stable matching: the Gale–Shapley algorithm
# 4. Challenge: the assignment problem and the Hungarian algorithm (a LeetCode-style problem)
# 5. A small experiment: how many phases does Hopcroft–Karp really need?

# %% [include] _check.py

# %% [markdown]
# ## 0. How to represent a bipartite graph
#
# There are `n_left` vertices on the left (numbered from 0) and `n_right` vertices on the right (numbered from 0).
# `adj[u]` lists the right vertices that left vertex `u` connects to. Below is the website's "school fair schedule": students A to E are left vertices 0 to 4, and booths 1 to 5 are right vertices 0 to 4.

# %%
FAIR = [[0, 1], [0, 2], [1], [2, 3, 4], [3]]      # A can run booths 1 and 2; B can run 1 and 3; ...
SHORT = [[0], [0, 1], [0], [1, 2], [2, 3]]        # the "someone is left out" example: the maximum matching is only 4
CHAIN = [[1, 0], [2, 1], [3, 2], [4, 3], [4]]     # "one long augmenting path"


def brute_matching(n_left, n_right, adj):
    """Brute force: each left vertex either stays unmatched or tries every neighbor that is still unused."""
    used = [False] * n_right

    def best(u):
        if u == n_left:
            return 0
        answer = best(u + 1)                      # u stays unmatched
        for v in adj[u]:
            if not used[v]:
                used[v] = True
                answer = max(answer, 1 + best(u + 1))
                used[v] = False
        return answer

    return best(0)


def random_bipartite(rng):
    n_left, n_right = rng.randint(0, 7), rng.randint(1, 7)
    adj = [sorted(rng.sample(range(n_right), rng.randint(0, min(3, n_right)))) for _ in range(n_left)]
    return (n_left, n_right, adj)


print("Maximum matching for the school fair schedule:", brute_matching(5, 5, FAIR))
print("Maximum matching when someone is left out:", brute_matching(5, 5, SHORT))

# %% [markdown]
# ## 1. One augmenting path at a time
#
# `match_right[v]` records which left vertex the right vertex `v` is currently matched with (-1 if none).
# For each left vertex `u`, call `try_augment(u)`:
#
# - Look at each neighbor `v` of `u` (one that hasn't been asked about this round yet):
#   - If `v` is unmatched, or `v`'s current partner `match_right[v]` can "move somewhere else" (a recursive call to `try_augment`),
#     then match `v` with `u` instead and return `True`.
# - If nothing works, return `False`.
#
# As the recursion returns successfully, step by step, it is flipping the edges along the augmenting path.
# Please return `(number of pairs, match_left)`, where `match_left[u]` is the right vertex matched with left vertex `u` (-1 if none).

# %% site
def max_matching(n_left, n_right, adj):
    """Find a maximum matching in a bipartite graph with augmenting paths; return (number of pairs, match_left)."""
    ### BEGIN SOLUTION
    match_right = [-1] * n_right   # who is running booth v right now
    def try_augment(u, seen):
        for v in adj[u]:
            if seen[v]:
                continue
            seen[v] = True         # v has been asked about this round
            w = match_right[v]
            if w == -1 or try_augment(w, seen):
                match_right[v] = u # flip along the way: u takes over v
                return True
        return False               # no booth could be freed up
    size = 0
    for u in range(n_left):
        if try_augment(u, [False] * n_right):
            size += 1
    match_left = [-1] * n_left
    for v, u in enumerate(match_right):
        if u != -1:
            match_left[u] = v
    return size, match_left
    ### END SOLUTION

# %%
def matching_is_right(n_left, n_right, adj):
    """Check: every pair is a real edge, no right vertex is used twice, and the number of pairs matches brute force."""
    size, match_left = max_matching(n_left, n_right, adj)
    pairs = [(u, v) for u, v in enumerate(match_left) if v != -1]
    return (len(match_left) == n_left and len(pairs) == size
            and all(v in adj[u] for u, v in pairs)
            and len({v for _, v in pairs}) == len(pairs)
            and size == brute_matching(n_left, n_right, adj))


check(matching_is_right, [
    ((5, 5, FAIR), True),
    ((5, 5, SHORT), True),
    ((5, 5, CHAIN), True),
    ((0, 3, []), True),
    ((2, 1, [[0], [0]]), True),
], name="max_matching")
check(matching_is_right, random_cases(random_bipartite, lambda *args: True), name="max_matching")

# %% [markdown]
# CPE (a Taiwanese programming proficiency exam) has a classic matching problem: [UVa 10080 - Gopher II](https://onlinejudge.org/external/100/10080.pdf).
# A group of gophers needs to hide in holes before a hawk arrives. Each hole fits only one gopher, and a hole only counts if the gopher can reach it in time. How few gophers can be left exposed?
# "Which gopher can reach which hole" is a bipartite graph, and the answer is "number of gophers − maximum matching."
# The solution is [here](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10080_gopher_ii.py) (its comments are in Chinese).

# %% [markdown]
# ## 2. Hopcroft–Karp
#
# Each phase does two things:
#
# 1. **BFS into layers** (`bfs_layers`, already written for you): start from all unmatched left vertices at once (layer 0) and move outward "along unmatched edges to the right, along matched edges back to the left,"
#    recording each left vertex's layer in the dictionary `dist`. `match_right[v] == -1` means v is free, so -1 is treated as an imaginary finish line:
#    `dist[-1]` is the layer at which the shortest augmenting path reaches a free booth. If no free booth can be reached at all, it returns `None`.
# 2. **DFS for paths**: from each unmatched left vertex, only step to vertices whose `dist` is exactly 1 larger (including the finish line -1), find a shortest augmenting path, and flip it as you go.
#    Any vertex you've visited (whether it worked or not) gets its `dist` set to `None`, so this phase won't visit it again, and the paths you find share no vertices.
#
# Repeat until `bfs_layers` returns `None`. There are only O(√V) phases, so the total time is O(E√V).
# Please complete `hopcroft_karp`; it only needs to return the number of pairs.

# %% site
def bfs_layers(n_left, adj, match_left, match_right):
    """BFS into layers: dist[u] is the layer of left vertex u, dist[-1] is the layer where a free right vertex is reached; return None if none is reachable."""
    queue = [u for u in range(n_left) if match_left[u] == -1]
    dist = {u: 0 for u in queue}     # every unmatched left vertex is on layer 0
    for u in queue:                  # newly found vertices join the end
        for v in adj[u]:
            w = match_right[v]       # who is running v; -1 means v is free
            if w not in dist:
                dist[w] = dist[u] + 1
                if w != -1:
                    queue.append(w)
    return dist if -1 in dist else None


def hopcroft_karp(n_left, n_right, adj):
    """Hopcroft–Karp: return the size of a maximum matching in a bipartite graph."""
    ### BEGIN SOLUTION
    match_left = [-1] * n_left
    match_right = [-1] * n_right
    def dfs(u, dist):              # walk down the layers to find a path
        for v in adj[u]:
            w = match_right[v]     # -1 means the booth is free
            if dist.get(w) != dist[u] + 1:
                continue           # not an edge to the next layer
            if w == -1 or dfs(w, dist):
                match_left[u], match_right[v] = v, u
                dist[u] = None     # used; not lent out again this phase
                return True
        dist[u] = None             # dead end; not tried again this phase
        return False
    size = 0
    while True:
        dist = bfs_layers(n_left, adj, match_left, match_right)
        if dist is None:
            return size            # no free booth reachable: done
        for u in range(n_left):
            if match_left[u] == -1 and dfs(u, dist):
                size += 1
    ### END SOLUTION

# %%
check(hopcroft_karp, [((5, 5, FAIR), 5), ((5, 5, SHORT), 4), ((5, 5, CHAIN), 5), ((0, 0, []), 0), ((3, 2, [[0, 1], [0], [1]]), 2)])
check(hopcroft_karp, random_cases(random_bipartite, brute_matching))

# %% [markdown]
# ## 3. Stable matching: Gale–Shapley
#
# There are n students and n labs. `proposer_prefs[p]` is the ranked list of the proposing side (say, student `p`), from most wanted to least wanted;
# `receiver_prefs[r]` is how the receiving side (lab `r`) ranks the proposers.
#
# The rules of Gale–Shapley:
#
# - As long as some `p` has no partner and still has choices left to try, `p` proposes to "the highest-ranked `r` that `p` hasn't proposed to yet."
# - If `r` has no partner yet, it tentatively accepts. If it already has one, it compares the two, keeps the one it likes better, and turns the other down.
#
# Please return `match`, where `match[p]` is the partner that proposer `p` ends up with.
#
# Hint: first turn `receiver_prefs` into a "rank table" `rank[r][p]`, so comparing two people takes only O(1).

# %% site
def gale_shapley(proposer_prefs, receiver_prefs):
    """Return match: match[p] is the partner that proposer p ends up with."""
    ### BEGIN SOLUTION
    n = len(proposer_prefs)
    rank = [[0] * n for _ in range(n)]
    for r, prefs in enumerate(receiver_prefs):
        for k, p in enumerate(prefs):
            rank[r][p] = k         # smaller rank means more preferred
    next_choice = [0] * n          # which choice p will try next
    holder = [-1] * n              # whom r has tentatively accepted
    free = list(range(n))          # proposers with no match yet
    while free:
        p = min(free)              # the smallest number goes first
        free.remove(p)
        r = proposer_prefs[p][next_choice[p]]
        next_choice[p] += 1
        q = holder[r]
        if q == -1:
            holder[r] = p          # no one yet: tentatively accept
        elif rank[r][p] < rank[r][q]:
            holder[r] = p          # prefers p: switch to p
            free.append(q)         # q is turned down and free again
        else:
            free.append(p)         # prefers q: turn p down
    return [holder.index(p) for p in range(n)]
    ### END SOLUTION

# %% [markdown]
# The "answer key" for the tests is brute force: list every possible pairing and keep the stable ones.
# The proposing side's "best stable matching" is the one where each proposer gets their favorite partner among all stable matchings.

# %%
import itertools


def is_stable(match, proposer_prefs, receiver_prefs):
    """There is no pair (p, r) where p likes r better than p's own partner and r also likes p better than r's own partner."""
    n = len(match)
    owner = {r: p for p, r in enumerate(match)}
    for p in range(n):
        for r in proposer_prefs[p]:
            if r == match[p]:
                break                                 # the rest are worse than the current partner; no need to look
            q = owner[r]
            if receiver_prefs[r].index(p) < receiver_prefs[r].index(q):
                return False
    return True


def proposer_optimal(proposer_prefs, receiver_prefs):
    n = len(proposer_prefs)
    stable = [list(m) for m in itertools.permutations(range(n)) if is_stable(list(m), proposer_prefs, receiver_prefs)]
    return [min((m[p] for m in stable), key=proposer_prefs[p].index) for p in range(n)]


def random_prefs(rng):
    n = rng.randint(1, 5)
    return ([rng.sample(range(n), n) for _ in range(n)], [rng.sample(range(n), n) for _ in range(n)])


STUDENTS = [[1, 3, 2, 0], [2, 1, 0, 3], [3, 2, 0, 1], [1, 2, 3, 0]]   # the website's default preferences
LABS = [[1, 2, 3, 0], [2, 1, 0, 3], [0, 3, 1, 2], [3, 0, 2, 1]]
check(gale_shapley, [
    ((STUDENTS, LABS), [3, 1, 0, 2]),        # students propose: Ann–Z, Ben–X, Cleo–W, Dev–Y
    ((LABS, STUDENTS), [1, 2, 0, 3]),        # labs propose: W–Ben, X–Cleo, Y–Ann, Z–Dev
    (([[0]], [[0]]), [0]),
])
check(gale_shapley, random_cases(random_prefs, proposer_optimal))

# %% [markdown]
# The second test swaps the two roles so that the labs make the offers. In that case `match[r]` is the student that lab `r` ends up with.
# The cell below turns both results into names and lists which choice each student got.

# %%
NAMES_S, NAMES_L = ["Ann", "Ben", "Cleo", "Dev"], ["W", "X", "Y", "Z"]
try:
    by_students = gale_shapley(STUDENTS, LABS)
    by_labs = gale_shapley(LABS, STUDENTS)
    print("Students propose:", ", ".join(f"{NAMES_S[s]}–{NAMES_L[l]}" for s, l in enumerate(by_students)))
    print("Labs propose:", ", ".join(f"{NAMES_S[s]}–{NAMES_L[l]}" for l, s in enumerate(by_labs)))
    for s in range(4):
        a, b = STUDENTS[s].index(by_students[s]) + 1, STUDENTS[s].index(by_labs.index(s)) + 1
        print(f"  {NAMES_S[s]}: choice no. {a} when students propose, choice no. {b} when labs propose")
except NotImplementedError:
    print("✏️ Finish gale_shapley above first, then come back and run this cell.")

# %% [markdown]
# Every student does better (or just as well) when the students propose. That's what "the proposing side comes out ahead" means.
#
# ## 4. Challenge: the assignment problem and the Hungarian algorithm
#
# There are n couriers and n orders, and `cost[i][j]` is how many minutes courier i needs to deliver order j. Each courier delivers one order and every order gets delivered. What is the smallest possible total time?
#
# The method from the website (the table version of the Hungarian algorithm):
#
# 1. Subtract each row's minimum from that row, then subtract each column's minimum from that column.
# 2. Cover all the 0s with as few lines (whole rows or whole columns) as possible. If you need n lines, you can pick n cells on 0s in different rows and columns, and you're done.
# 3. Otherwise, find the smallest number m among the uncovered cells: subtract m from every uncovered cell, add m to every cell covered by two lines, and go back to step 2.
#
# Step 2, "cover all the 0s with as few lines as possible," is already written for you (`cover_zeros`); it is really a maximum matching on the 0 cells.
# Please complete `min_cost_assignment` and return the smallest total cost.
#
# A LeetCode problem of this type: [1947. Maximum Compatibility Score Sum](https://leetcode.com/problems/maximum-compatibility-score-sum/)
# You pair students with mentors one to one so that the total "compatibility score" is as large as possible. Make the scores negative (or use "highest score − score" as the cost), and it becomes an assignment problem.

# %%
def cover_zeros(a):
    """Return (match_row, rows, cols): match_row[r] is a maximum matching on the 0s; rows[r] and cols[c] say which rows and columns are covered when all 0s are covered with the fewest lines."""
    n = len(a)
    match_col = [-1] * n

    def try_row(r, seen):
        for c in range(n):
            if a[r][c] == 0 and not seen[c]:
                seen[c] = True
                if match_col[c] == -1 or try_row(match_col[c], seen):
                    match_col[c] = r
                    return True
        return False

    for r in range(n):
        try_row(r, [False] * n)
    match_row = [-1] * n
    for c, r in enumerate(match_col):
        if r != -1:
            match_row[r] = c
    # König's theorem: start from the unmatched rows and mark "along 0s to columns, along the matching back to rows"; unmarked rows + marked columns are the fewest lines
    mark_r, mark_c = [m == -1 for m in match_row], [False] * n
    stack = [r for r in range(n) if mark_r[r]]
    while stack:
        r = stack.pop()
        for c in range(n):
            if a[r][c] == 0 and not mark_c[c]:
                mark_c[c] = True
                r2 = match_col[c]
                if r2 != -1 and not mark_r[r2]:
                    mark_r[r2] = True
                    stack.append(r2)
    return match_row, [not m for m in mark_r], mark_c


def min_cost_assignment(cost):
    """Return the smallest total cost of the assignment problem (cost is an n × n table of integers)."""
    ### BEGIN SOLUTION
    n = len(cost)
    if n == 0:
        return 0
    a = [row[:] for row in cost]
    for row in a:
        m = min(row)               # this row's minimum
        row[:] = [x - m for x in row]
    for c in range(n):
        m = min(a[r][c] for r in range(n))  # this column's minimum
        for r in range(n):
            a[r][c] -= m
    while True:
        match_row, rows, cols = cover_zeros(a)  # the fewest lines
        if sum(rows) + sum(cols) == n:
            return sum(cost[r][match_row[r]] for r in range(n))
        open_r = [r for r in range(n) if not rows[r]]
        open_c = [c for c in range(n) if not cols[c]]
        m = min(a[r][c] for r in open_r for c in open_c)
        for r in range(n):         # adjust
            for c in range(n):
                if not rows[r] and not cols[c]:
                    a[r][c] -= m   # not covered: subtract m
                elif rows[r] and cols[c]:
                    a[r][c] += m   # covered twice: add m

    ### END SOLUTION

# %%
def brute_assignment(cost):
    n = len(cost)
    return min((sum(cost[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n))), default=0)


def random_cost(rng):
    n = rng.randint(1, 6)
    return ([[rng.randint(0, 20) for _ in range(n)] for _ in range(n)],)


DELIVERY = [[10, 18, 17, 6], [15, 17, 6, 15], [7, 12, 18, 20], [13, 12, 6, 8]]   # the delivery table from the website
check(min_cost_assignment, [
    ((DELIVERY,), 31),
    (([[5]],), 5),
    (([[1, 2], [2, 1]],), 2),
    (([[4, 4], [4, 4]],), 8),
    (([[0, 0, 0], [0, 0, 0], [0, 0, 0]],), 0),
    (([[9, 2, 7], [6, 4, 3], [5, 8, 1]],), 9),
])
check(min_cost_assignment, random_cases(random_cost, brute_assignment))

# %% [markdown]
# ## 5. A small experiment: how many phases does Hopcroft–Karp really need?
#
# In theory there are at most O(√V) phases. On random graphs, the actual number is usually much smaller.
# Below, on a somewhat larger random bipartite graph, we count how many phases Hopcroft–Karp takes, and compare its time with the one-at-a-time method.

# %%
import sys
import time

sys.setrecursionlimit(10000)


def hk_phases(n_left, n_right, adj):
    """Same as hopcroft_karp, but also returns the number of phases (the full code is included here so the experiment is easy to run)."""
    match_left, match_right = [-1] * n_left, [-1] * n_right

    def dfs(u, dist):
        for v in adj[u]:
            w = match_right[v]
            if dist.get(w) != dist[u] + 1:
                continue
            if w == -1 or dfs(w, dist):
                match_left[u], match_right[v] = v, u
                dist[u] = None
                return True
        dist[u] = None
        return False

    size = phases = 0
    while True:
        dist = bfs_layers(n_left, adj, match_left, match_right)
        if dist is None:
            return size, phases
        phases += 1
        size += sum(1 for u in range(n_left) if match_left[u] == -1 and dfs(u, dist))


rng = random.Random(25)
n = 1500
big = [rng.sample(range(n), 3) for _ in range(n)]
start = time.perf_counter()
size, phases = hk_phases(n, n, big)
print(f"n = {n}, maximum matching {size}, Hopcroft–Karp used {phases} phases (√(2n) ≈ {int((2 * n) ** 0.5)}), {(time.perf_counter() - start) * 1000:.0f} ms")
try:
    start = time.perf_counter()
    size2, _ = max_matching(n, n, big)
    print(f"One augmenting path at a time: maximum matching {size2}, {(time.perf_counter() - start) * 1000:.0f} ms")
except NotImplementedError:
    print("✏️ Finish max_matching above first, then come back and run this cell.")

# %% [markdown]
# The number of phases is far smaller than √V, which is why Hopcroft–Karp is so fast in practice.
# The one-at-a-time method is usually not slow on random graphs like this either, but on graphs built to be tricky it can hit its worst case of O(VE).
#
# ## What's next
#
# - CPE problem: [a solution to UVa 10080](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10080_gopher_ii.py) (comments in Chinese)
# - The next notebook is `ch26-parallel-algorithms.ipynb`: a completely different topic, where we look at how to design and analyze algorithms when several processors work together.
