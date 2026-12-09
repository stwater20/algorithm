# %% [markdown]
# # 不相交集合（Disjoint Sets）
#
# 搭配網站文章：[不相交集合](https://algorithm.sectools.tw/advanced-ds/disjoint-sets/)
#
# 1. 最樸素的做法：每個人記住自己的組別編號
# 2. 自己寫 `DisjointSet`：`find`（路徑壓縮）與 `union`（按秩合併）
# 3. 自己寫 `count_components`：數一數有幾個連通塊（LeetCode 547、UVa 10583 的題型）
# 4. 挑戰：`redundant_connection`，找出多出來的那一條邊（LeetCode 684）
# 5. 小實驗：兩個小技巧，各自省下多少步

# %% [include] _check.py

# %% [markdown]
# ## 1. 最樸素的做法：組別編號
#
# 最直覺的想法，是讓每個人記住「我屬於第幾組」。問兩個人是不是同一組，只要比較編號，非常快；
# 可是合併兩組時，必須把其中一組「每一個人」的編號都改掉。下面數一數，最壞情況要改幾次。

# %%
def naive_demo(n):
    label = list(range(n))                  # 一開始每個人自己一組
    changes = 0
    for k in range(1, n):                   # 每次把「目前的大組」併進第 k 個人的那組
        old, new = label[0], label[k]
        for i in range(n):
            if label[i] == old:
                label[i] = new
                changes += 1
    return changes


for n in (10, 100, 1000):
    print(f"n = {n:>4}：合併 {n - 1} 次，總共改了 {naive_demo(n):>7,} 個編號（n² / 2 ≈ {n * n // 2:,}）")

# %% [markdown]
# 每次都把大的那一組改掉，總共要改大約 n² / 2 次。改成「把小的那一組併進大的」會好很多（文章裡的加權合併），
# 但更漂亮的做法，是下一節的森林。
#
# ## 2. 自己寫 `DisjointSet`
#
# 每一組是一棵樹，樹根就是這一組的代表。`parent[x]` 記錄 x 的上一層；樹根的 `parent` 指向自己。
#
# - `find(x)`：沿著 `parent` 往上走到樹根並回傳。**路徑壓縮**：走完之後，把路上每個點的 `parent` 都直接改成樹根。
# - `union(a, b)`：找出兩個樹根；如果一樣，回傳 `False`。不一樣就合併並回傳 `True`。
#   **按秩合併**：秩（rank）小的樹根接到秩大的樹根底下；秩一樣時隨便接一邊，然後讓新樹根的秩加 1。
#
# 提示：`find` 用迴圈寫，避免很長的鏈讓 Python 遞迴太深。可以先走一趟找到樹根，再走第二趟改 `parent`。

# %% site
class DisjointSet:
    def __init__(self, n):
        self.parent = list(range(n))        # 一開始每個點自己一組
        self.rank = [0] * n

    def find(self, x):
        """回傳 x 所在組的代表（樹根），順便做路徑壓縮。"""
        ### BEGIN SOLUTION
        root = x
        while self.parent[root] != root:    # 第一趟：找到樹根
            root = self.parent[root]
        while self.parent[x] != root:       # 第二趟：路上每個點都直接指向樹根
            self.parent[x], x = root, self.parent[x]
        return root
        ### END SOLUTION

    def union(self, a, b):
        """合併 a 和 b 所在的兩組；原本就同一組時回傳 False，真的合併了回傳 True。"""
        ### BEGIN SOLUTION
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:   # 讓 ra 永遠是秩比較大（或一樣）的那一個
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True
        ### END SOLUTION

    def same(self, a, b):
        return self.find(a) == self.find(b)

# %%
def run_ops(n, ops):
    """依序執行操作，收集每一次 union 和 same 的回傳值。"""
    ds = DisjointSet(n)
    return [ds.union(a, b) if op == "union" else ds.same(a, b) for op, a, b in ops]


def brute_ops(n, ops):
    """對照用：每個點直接記組別編號。"""
    label, out = list(range(n)), []
    for op, a, b in ops:
        if op == "union":
            out.append(label[a] != label[b])
            old = label[b]
            label = [label[a] if g == old else g for g in label]
        else:
            out.append(label[a] == label[b])
    return out


def rank_stays_small(n, ops):
    """按秩合併保證：秩最多是 log₂ n，也就是說樹不會太高。"""
    ds = DisjointSet(n)
    for op, a, b in ops:
        ds.union(a, b) if op == "union" else ds.same(a, b)
    return max(ds.rank) <= n.bit_length() - 1


def make_ops(rng):
    n = rng.randint(1, 30)
    return (n, [(rng.choice(["union", "union", "same"]), rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 60))])


check(run_ops, [
    ((5, [("same", 0, 1), ("union", 0, 1), ("same", 0, 1), ("union", 1, 0)]), [False, True, True, False]),
    ((6, [("union", 0, 1), ("union", 2, 3), ("union", 1, 3), ("same", 0, 2), ("same", 4, 5)]), [True, True, True, True, False]),
    ((1, [("same", 0, 0), ("union", 0, 0)]), [True, False]),
], name="DisjointSet")
check(run_ops, random_cases(make_ops, brute_ops), name="DisjointSet")
check(rank_stays_small, random_cases(make_ops, lambda n, ops: True), name="按秩合併")

# %% [markdown]
# ## 3. 自己寫 `count_components`
#
# 有 n 個點（編號 0 到 n − 1）和一些無向邊，請算出有幾個連通塊。
# 一開始有 n 塊；每一條邊如果真的把兩塊連起來（`union` 回傳 `True`），塊數就少 1。
#
# 這就是 LeetCode [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/)
# 和 CPE 常考的 UVa 10583（Ubiquitous Religions）背後的題型。

# %% site
def count_components(n, edges):
    """回傳 n 個點、這些邊之下的連通塊數量。"""
    ### BEGIN SOLUTION
    ds = DisjointSet(n)
    count = n
    for u, v in edges:
        if ds.union(u, v):          # 真的連起了兩塊
            count -= 1
    return count
    ### END SOLUTION

# %%
def brute_components(n, edges):
    """對照用：從每個還沒拜訪過的點出發做一次走訪。"""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen, count = [False] * n, 0
    for s in range(n):
        if not seen[s]:
            count += 1
            seen[s], stack = True, [s]
            while stack:
                for w in adj[stack.pop()]:
                    if not seen[w]:
                        seen[w] = True
                        stack.append(w)
    return count


def make_graph(rng):
    n = rng.randint(1, 25)
    return (n, [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 30))])


check(count_components, [
    ((1, []), 1),
    ((4, []), 4),
    ((5, [(0, 1), (1, 2), (3, 4)]), 2),
    ((5, [(0, 1), (1, 2), (2, 0), (3, 3)]), 3),
    ((3, [(0, 1), (0, 1), (1, 2)]), 1),
])
check(count_components, random_cases(make_graph, brute_components))

# %% [markdown]
# ## 4. 挑戰：找出多出來的那一條邊
#
# 有一張 n 個點（編號 1 到 n）的無向圖：它原本是一棵樹，後來又多加了一條邊，於是圖裡剛好出現一個環。
# 邊依照給定的順序排列，請找出「拿掉之後，剩下的圖還是一棵樹」的那條邊；如果有好幾條都可以，回傳順序上最後面的那一條。
#
# 這是 LeetCode [684. Redundant Connection](https://leetcode.com/problems/redundant-connection/) 的題型。
#
# 提示：依序把邊加進 `DisjointSet`。第一條「兩端早就連通」的邊，就是那個環上最後出現的邊，為什麼？

# %%
def redundant_connection(edges):
    """edges 裡有 n 條邊、點的編號是 1 到 n；回傳應該拿掉的那條邊 [u, v]。"""
    ### BEGIN SOLUTION
    ds = DisjointSet(len(edges) + 1)
    for u, v in edges:
        if not ds.union(u, v):          # 兩端早就連通：這條邊把環封起來了
            return [u, v]
    return []
    ### END SOLUTION

# %%
def brute_redundant(edges):
    """對照用：從最後一條邊往前試，拿掉之後剩下的圖如果連通，就是答案。"""
    n = len(edges)
    for skip in range(n - 1, -1, -1):
        rest = [(u - 1, v - 1) for k, (u, v) in enumerate(edges) if k != skip]
        if brute_components(n, rest) == 1:
            return list(edges[skip])
    return []


def make_tree_plus_one(rng):
    n = rng.randint(3, 20)
    names = list(range(1, n + 1))
    rng.shuffle(names)
    edges = [[names[rng.randrange(k)], names[k]] for k in range(1, n)]   # 一棵隨機的樹
    have = {frozenset(e) for e in edges}
    while True:
        u, v = rng.sample(range(1, n + 1), 2)
        if frozenset((u, v)) not in have:
            break
    edges.append([u, v])
    rng.shuffle(edges)
    return ([e if rng.random() < 0.5 else e[::-1] for e in edges],)


check(redundant_connection, [
    (([[1, 2], [1, 3], [2, 3]],), [2, 3]),
    (([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]],), [1, 4]),
    (([[3, 4], [1, 2], [2, 4], [3, 1], [5, 3]],), [3, 1]),
])
check(redundant_connection, random_cases(make_tree_plus_one, brute_redundant))

# %% [markdown]
# ## 5. 小實驗：兩個小技巧，各自省下多少步
#
# 我們數一數 `find` 總共往上走了幾步。操作順序故意挑一個「不加技巧就會疊成長鏈」的情況：
# 先做 union(1, 0)、union(2, 0)、……，再對每個點各做幾次 find。

# %%
def count_steps(n, by_rank, compress, finds_per_node=3):
    parent, rank, steps = list(range(n)), [0] * n, 0

    def find(x):
        nonlocal steps
        root = x
        while parent[root] != root:
            root = parent[root]
            steps += 1
        if compress:
            while parent[x] != root:
                parent[x], x = root, parent[x]
        return root

    for k in range(1, n):
        ra, rb = find(k), find(0)
        if ra == rb:
            continue
        if by_rank and rank[ra] < rank[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        if by_rank and rank[ra] == rank[rb]:
            rank[ra] += 1
    order = random.Random(19).sample(range(n), n) * finds_per_node
    for x in order:
        find(x)
    return steps


n = 2000
for by_rank in (False, True):
    for compress in (False, True):
        label = f"按秩合併 {'開' if by_rank else '關'}、路徑壓縮 {'開' if compress else '關'}"
        print(f"{label}：find 一共往上走了 {count_steps(n, by_rank, compress):>9,} 步")

# %% [markdown]
# 兩個技巧都關掉時，步數接近 n² 的等級（將近八百萬步）；只要開其中一個，就一口氣少了好幾百倍，平均每次 find 只走一兩步。
# 理論上，兩個都開時，m 次操作總共只要 O(m α(n))，而 α(n) 在任何實際的資料量下都不超過 4。
#
# ## 接下來
#
# - LeetCode 題解：[547. Number of Provinces](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0547_number_of_provinces.py)、[684. Redundant Connection](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0684_redundant_connection.py)、[721. Accounts Merge](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0721_accounts_merge.py)
# - CPE 題解：[UVa 10583](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10583_ubiquitous_religions.py)、[UVa 10608](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10608_friends.py)
# - 下一本筆記本是 `ch20-elementary-graph-algorithms.ipynb`：BFS、DFS，以及用走訪來理解一張圖的形狀。
