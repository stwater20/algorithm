# %% [markdown]
# # 基本圖論演算法：DFS、拓撲排序與強連通分量
#
# 搭配網站文章：[基本圖論演算法](https://algorithm.sectools.tw/graph/elementary/)
#
# 1. 兩種表示法：鄰接串列與鄰接矩陣
# 2. 自己寫 `dfs_times`：記下每個點的發現時間與結束時間
# 3. 自己寫 `topological_sort`：依結束時間由大到小，順便發現環
# 4. 挑戰：字典序最小的拓撲順序（Kahn + 最小堆積，LeetCode 210 題型）
# 5. 自己寫 `strongly_connected_components`：Kosaraju 的兩次 DFS

# %% [include] _check.py

# %% [markdown]
# ## 1. 兩種表示法
#
# 這一本筆記本裡的圖，都用 `dict` 表示鄰接串列：**每一個點都是一個 key**（沒有鄰居的點，就對應到空的 list），
# `graph[u]` 是 `u` 指向的點，順序就是 DFS 檢查它們的順序。`dict` 的 key 也有順序（就是寫進去的順序），DFS 的主迴圈會照這個順序挑起點。
#
# 下面是網站文章裡那張 8 個點的有向圖，順便把它換成鄰接矩陣，比較一下兩種寫法。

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
print(f"鄰接串列只記了 {edges} 個鄰居；鄰接矩陣卻有 {len(names) ** 2} 格，其中 {len(names) ** 2 - edges} 格是 0。")

# %% [markdown]
# ## 2. 深度優先搜尋的兩個時間
#
# 請完成 `dfs_times(graph)`：對整張圖做 DFS，回傳兩個 `dict` `(d, f)`，分別是每個點的發現時間和結束時間。
#
# - 時鐘從 0 開始，每發現一個點或結束一個點，就先加 1 再記下來，所以時間會從 1 走到 2V。
# - 主迴圈依照 `graph` 的 key 順序挑還沒去過的點當起點；每個點的鄰居依照 list 的順序檢查。
# - 「還沒去過」可以直接用「`u` 不在 `d` 裡」來判斷。
#
# 用遞迴寫最自然：`visit(u)` 先記下 `d[u]`，對每一個還沒去過的鄰居呼叫 `visit`，最後記下 `f[u]`。

# %% site
def dfs_times(graph):
    """回傳 (d, f)：每個點的發現時間與結束時間（時間從 1 開始）。"""
    d, f = {}, {}
    time = 0
    ### BEGIN SOLUTION

    def visit(u):
        nonlocal time
        time += 1
        d[u] = time                     # 發現 u：從白色變成灰色
        for v in graph[u]:
            if v not in d:              # v 還是白色：沿著樹邊走下去
                visit(v)
        time += 1
        f[u] = time                     # u 的邊都看完了：變成黑色

    for u in graph:                     # 主迴圈：每一棵深度優先樹的根
        if u not in d:
            visit(u)
    return d, f
    ### END SOLUTION

# %% [markdown]
# ### 另一種寫法：自己管理堆疊
#
# Python 預設的遞迴深度上限大約是 1000 層，圖是一條長長的鏈時，遞迴版本會出錯。
# 下面是用自己的堆疊改寫的迴圈版本：堆疊裡放著「點」和「它的鄰居看到第幾個了」，效果和遞迴完全一樣。
# 我們也拿它當作對照組，檢查你的 `dfs_times`。

# %%
def dfs_times_iterative(graph):
    d, f = {}, {}
    time = 0
    for root in graph:
        if root in d:
            continue
        time += 1
        d[root] = time
        stack = [(root, 0)]                         # (點, 下一個要看的鄰居的位置)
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
    """隨機有向圖：點是 0..n-1（key 的順序也打亂），鄰居順序隨機。"""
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
    (({"B": [], "A": ["B"]},), ({"B": 1, "A": 3}, {"B": 2, "A": 4})),          # 主迴圈先看到 B
    ((example,), ({"A": 1, "B": 2, "C": 3, "E": 5, "D": 8, "F": 9, "G": 10, "H": 15},
                  {"C": 4, "E": 6, "B": 7, "G": 11, "F": 12, "D": 13, "A": 14, "H": 16})),
])
check(dfs_times, random_cases(lambda rng: (make_digraph(rng),), dfs_times_iterative))

# %% [markdown]
# 把時間排成一列，就會看到網站上說的**括號結構**：每個點的「(」和「)」成對出現，彼此只會包住或分開。

# %%
def parenthesis(d, f):
    events = [(t, f"({u}") for u, t in d.items()] + [(t, f"{u})") for u, t in f.items()]
    return " ".join(text for _, text in sorted(events))


try:
    print(parenthesis(*dfs_times(example)))
except NotImplementedError:
    print("✏️ 先完成上面的 dfs_times，再回來執行這一格。")

# %% [markdown]
# ### 順便替每一條邊分類
#
# 網站上 DFS 圖解旁邊的程式碼 `dfs_classify`，就是在 `dfs_times` 裡多做一件事：看到邊 `u → v` 時，依 `v` 的狀態替它分類。
# 不需要另外存顏色：不在 `d` 裡是白色、在 `d` 裡但還不在 `f` 裡是灰色、已經在 `f` 裡是黑色。

# %%
def dfs_classify(graph):
    d, f, kind = {}, {}, {}
    time = 0
    def visit(u):
        nonlocal time
        time += 1
        d[u] = time                 # 發現 u：變成灰色
        for v in graph[u]:
            if v not in d:          # v 是白色：樹邊
                kind[u, v] = '樹邊'
                visit(v)
            elif v not in f:        # v 是灰色：回邊
                kind[u, v] = '回邊'
            elif d[u] < d[v]:     # 黑色，比 u 晚發現
                kind[u, v] = '前向邊'
            else:                   # 黑色，比 u 早發現
                kind[u, v] = '交叉邊'
        time += 1
        f[u] = time                 # u 結束：變成黑色
    for u in graph:                 # 主迴圈，依序挑起點
        if u not in d:
            visit(u)
    return d, f, kind


_, _, kinds = dfs_classify(example)
for name in ("樹邊", "回邊", "前向邊", "交叉邊"):
    print(f"{name}：", "、".join(f"{u}→{v}" for (u, v), k in kinds.items() if k == name))

# %% [markdown]
# ## 3. 拓撲排序
#
# 請完成 `topological_sort(graph)`：如果圖是 DAG，回傳一個拓撲順序（list，每一條邊 `u → v` 的 `u` 都排在 `v` 前面）；
# 如果圖裡有環，回傳 `None`。
#
# 做法就是網站上的第一種方法：做 DFS，每個點結束時記下來，最後把「結束的順序」反過來。
# 要發現環，就得分清楚灰色和黑色：看到一條指向**灰色**點（還在目前路徑上）的邊，就是回邊，代表有環。
# 拓撲順序通常不只一種，回傳任何一個正確的都可以。

# %% site
def topological_sort(graph):
    """graph 是 DAG 就回傳一個拓撲順序（list）；有環就回傳 None。"""
    ### BEGIN SOLUTION
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {u: WHITE for u in graph}
    finished = []

    def visit(u):
        color[u] = GRAY
        for v in graph[u]:
            if color[v] == GRAY:            # 回邊：v 還在目前的路徑上，有環
                return False
            if color[v] == WHITE and not visit(v):
                return False
        color[u] = BLACK
        finished.append(u)                  # 結束的順序
        return True

    for u in graph:
        if color[u] == WHITE and not visit(u):
            return None
    finished.reverse()                      # 結束時間由大到小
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
    """呼叫 topological_sort，回傳 'cycle'（說有環）、'ok'（排出了正確的順序）或 'wrong'。"""
    order = topological_sort(graph)
    if order is None:
        return "cycle"
    return "ok" if is_valid_order(graph, order) else "wrong"


def topo_verdict_brute(graph):
    """暴力對照組：把所有排列都試一遍，只要有一個排列讓每條邊都往右指，就是 DAG。"""
    for order in permutations(graph):
        if is_valid_order(graph, order):
            return "ok"
    return "cycle"


def make_maybe_dag(rng):
    """一半的機會產生 DAG（只從小編號指向大編號，再把編號打亂），一半的機會完全隨機。"""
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


courses = {
    "計概": ["程設"], "程設": ["資結"], "資結": ["演算", "專題"], "離散": ["演算"],
    "演算": ["專題"], "專題": [], "微積": ["機率"], "機率": ["演算"],
}
check(topo_verdict, [
    (({"A": []},), "ok"),
    (({"A": ["A"]},), "cycle"),                                  # 自己指向自己也是環
    (({"A": ["B"], "B": ["A"]},), "cycle"),
    (({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []},), "ok"),
    ((courses,), "ok"),
    (({**courses, "演算": ["專題", "程設"]},), "cycle"),                 # 多了 演算 → 程設，繞出一個環
], name="topological_sort")
check(topo_verdict, random_cases(make_maybe_dag, topo_verdict_brute), name="topological_sort")

# %% [markdown]
# ### 另一種方法：Kahn
#
# 網站上的第二種方法不用 DFS：先數出每個點的入度，把入度為 0 的點放進佇列，每取出一個，就把它指出去的邊拿掉，
# 入度降到 0 的點再放進佇列。排出來的點少於總數，就代表有環。下面就是網站圖解旁邊的 `kahn_order`。

# %%
from collections import deque


def kahn_order(graph):
    indeg = {u: 0 for u in graph}
    for u in graph:
        for v in graph[u]:
            indeg[v] += 1           # 數一數入度
    queue = deque(u for u in graph if indeg[u] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)             # 排進順序
        for v in graph[u]:
            indeg[v] -= 1           # 拿掉 u → v
            if indeg[v] == 0:
                queue.append(v)     # v 可以排了
    if len(order) < len(graph):
        return None                 # 有環
    return order


print("選課的順序：", kahn_order(courses))
print("多了 演算 → 程設 之後：", kahn_order({**courses, "演算": ["專題", "程設"]}))

# %% [markdown]
# ## 4. 挑戰：字典序最小的拓撲順序
#
# 選課時，如果同時有好幾門課可以修，學校規定一律先修**編號最小**的那一門。請完成 `smallest_topological_order(graph)`：
# 回傳字典序最小的拓撲順序；有環的話回傳 `None`。這裡的點都是整數。
#
# 只要把上面 `kahn_order` 裡的佇列換成最小堆積（`heapq`），每次取出的就是「現在可以排的點裡最小的」。
#
# LeetCode [207. Course Schedule](https://leetcode.com/problems/course-schedule/)（判斷排不排得完）和
# [210. Course Schedule II](https://leetcode.com/problems/course-schedule-ii/)（排出一個順序）就是這個題型；
# CPE 的 [UVa 11060 Beverages](https://onlinejudge.org/external/110/11060.pdf) 也是「有好幾個可以選時，依規則挑一個」的拓撲排序。

# %%
import heapq


def smallest_topological_order(graph):
    """點是整數。回傳字典序最小的拓撲順序（list）；有環就回傳 None。"""
    ### BEGIN SOLUTION
    indeg = {u: 0 for u in graph}
    for u in graph:
        for v in graph[u]:
            indeg[v] += 1
    ready = [u for u in graph if indeg[u] == 0]
    heapq.heapify(ready)                    # 最小堆積：每次都取出最小的
    order = []
    while ready:
        u = heapq.heappop(ready)
        order.append(u)
        for v in graph[u]:                  # 把 u 指出去的邊拿掉
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(ready, v)
    return order if len(order) == len(graph) else None   # 排不完就是有環
    ### END SOLUTION

# %%
def smallest_order_brute(graph):
    """暴力對照組：依字典序列出所有排列，第一個合法的就是答案。"""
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
# ## 5. 強連通分量
#
# 請完成 `strongly_connected_components(graph)`：回傳所有的強連通分量。為了方便對答案，
# 每個分量是一個**排好的** list，整個結果也依照每個分量排好之後的樣子排序（`sorted(...)`）。
#
# 網站上的 Kosaraju 演算法只有三步：
#
# 1. 對 `graph` 做 DFS，記下每個點結束的順序。
# 2. 建出轉置圖：每一條 `u → v` 都變成 `v → u`。
# 3. 依「結束時間由大到小」挑起點，在轉置圖上做 DFS，每一次走到的點就是一個分量。
#
# CPE 的 [UVa 247 Calling Circles](https://onlinejudge.org/external/2/247.pdf)（找出互相打電話的小圈圈）和
# [UVa 11838 Come and Go](https://onlinejudge.org/external/118/11838.pdf)（整座城市是不是只有一個強連通分量）都是這個題型。

# %% site
def strongly_connected_components(graph):
    """Kosaraju：回傳強連通分量的 list，每個分量是排好的 list，整體也排好。"""
    ### BEGIN SOLUTION
    # 第一步：在原圖上做 DFS，記下結束的順序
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

    # 第二步：轉置圖
    reverse = {u: [] for u in graph}
    for u in graph:
        for v in graph[u]:
            reverse[v].append(u)

    # 第三步：依結束時間由大到小，在轉置圖上收集分量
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
    """暴力對照組：先算出每個點走得到哪些點，再把「互相走得到」的點分在一起。"""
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
# 有了強連通分量，就能把圖「縮點」：每個分量縮成一個點，得到的分量圖一定是 DAG，可以接著做拓撲排序。

# %%
try:
    comps = strongly_connected_components(scc_example)
    which = {u: i for i, comp in enumerate(comps) for u in comp}
    condensed = {i: sorted({which[v] for u in comp for v in scc_example[u] if which[v] != i}) for i, comp in enumerate(comps)}
    for i, comp in enumerate(comps):
        print(f"分量 {i}：{comp}，指向分量 {condensed[i]}")
    print("分量圖的拓撲順序：", topological_sort(condensed))
except NotImplementedError:
    print("✏️ 先完成上面的 strongly_connected_components 和 topological_sort，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[207. Course Schedule](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0207_course_schedule.py)、
#   [210. Course Schedule II](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0210_course_schedule_ii.py)、
#   [797. All Paths From Source to Target](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0797_all_paths_from_source_to_target.py)
# - CPE 題目：[UVa 572 Oil Deposits 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva572_oil_deposits.py)（用 DFS 數連通的油田）
# - 下一本筆記本是 `ch21-minimum-spanning-trees.ipynb`：替邊加上成本，用最少的總成本把所有的點連起來。
