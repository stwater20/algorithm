# %% [markdown]
# # 費氏堆積（Fibonacci Heaps）
#
# 搭配網站文章：[費氏堆積](https://algorithm.sectools.tw/advanced-ds/fibonacci-heaps/)
#
# 1. 準備：節點、根串列，以及已經寫好的 insert、union、extract_min
# 2. 自己寫 `consolidate`：讓每一種度數最多只剩一棵樹（extract-min 的核心）
# 3. 自己寫 `decrease_key`：剪下來、做標記、連鎖切斷
# 4. 挑戰：用費氏堆積寫 Dijkstra（LeetCode 743 的題型）
# 5. 小實驗：最大度數真的不超過 log_φ n 嗎？和 heapq 比一比快慢

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：節點與根串列
#
# 費氏堆積是一群「最小堆積順序」的樹（每個節點都不比它的孩子大），所有的樹根排成一條根串列，
# 再用 `heap.min` 指著最小的那個根。每個節點還有一個標記 `mark`：記錄「它成為別人的孩子之後，有沒有失去過孩子」。
#
# 為了讓程式好讀，這裡用 Python 的 list 存根串列和孩子們。真正的實作會用環狀的雙向鏈結串列，
# 那樣把一個節點剪下來、或是把兩條串列接起來，才是真正的 O(1)。
#
# 下面這一格已經寫好了，直接執行就好。`extract_min` 會呼叫你在下一節要寫的 `consolidate`。

# %%
import math


class FibNode:
    def __init__(self, key, value=None):
        self.key = key
        self.value = value          # 可以掛一個附帶的資料，例如圖上的點
        self.parent = None
        self.children = []
        self.mark = False

    @property
    def degree(self):
        return len(self.children)


class FibHeap:
    def __init__(self):
        self.roots = []             # 根串列
        self.min = None             # 指向最小的根
        self.n = 0                  # 節點總數


def insert(heap, key, value=None):
    """做一棵只有一個點的樹，直接放進根串列：O(1)。回傳這個節點，之後 decrease_key 會用到。"""
    x = FibNode(key, value)
    heap.roots.append(x)
    heap.n += 1
    if heap.min is None or key < heap.min.key:
        heap.min = x
    return x


def union(h1, h2):
    """把兩個堆積合成一個：只要把兩條根串列接起來，O(1)。"""
    h = FibHeap()
    h.roots = h1.roots + h2.roots
    h.n = h1.n + h2.n
    h.min = min((m for m in (h1.min, h2.min) if m is not None), key=lambda x: x.key, default=None)
    return h


def link(y, x):
    """把根 y 接到根 x 底下（呼叫前已經確定 x.key ≤ y.key）。"""
    y.parent = x
    y.mark = False
    x.children.append(y)


def extract_min(heap):
    """取出並回傳最小的節點；孩子們搬上根串列之後，交給 consolidate 整理。"""
    z = heap.min
    if z is None:
        return None
    for c in z.children:            # 孩子們搬到根串列，標記清掉
        c.parent = None
        c.mark = False
        heap.roots.append(c)
    z.children = []
    heap.roots.remove(z)
    heap.n -= 1
    if heap.roots:
        consolidate(heap)
    else:
        heap.min = None
    return z


def show(heap):
    """把每一棵樹印成 key(孩子, 孩子……)，被標記的節點後面加 *。"""
    def text(x):
        star = "*" if x.mark else ""
        return f"{x.key}{star}" + (f"({', '.join(text(c) for c in x.children)})" if x.children else "")
    print("根串列：" + "   ".join(text(r) for r in heap.roots) + f"    （min = {heap.min.key if heap.min else None}）")


def verify(heap):
    """檢查：堆積順序、parent 指標、根沒有標記、min 指向最小的根、節點數正確。"""
    count = 0
    stack = list(heap.roots)
    for r in heap.roots:
        if r.parent is not None or r.mark:
            return False
    while stack:
        x = stack.pop()
        count += 1
        for c in x.children:
            if c.parent is not x or c.key < x.key:
                return False
            stack.append(c)
    if count != heap.n:
        return False
    return heap.min is None if not heap.roots else heap.min.key == min(r.key for r in heap.roots)


demo = FibHeap()
for k in [14, 6, 21, 9, 3]:
    insert(demo, k)
show(demo)

# %% [markdown]
# ## 2. 自己寫 `consolidate`
#
# extract-min 拿掉最小的根之後，根串列可能很長。`consolidate` 要把它整理成「每一種度數最多一棵樹」：
#
# 1. 準備一張表 `A`（用 dict 就可以）：`A[d]` 記錄目前看過、度數為 d 的那一棵樹。
# 2. 依序看根串列上的每一棵樹 x。只要 `A[x 的度數]` 已經有樹 y，就把兩棵合併：根比較大的那一棵用 `link` 接到另一棵底下，
#    合併之後度數加 1，再看看新的度數有沒有撞到別人。
# 3. 全部看完之後，`A` 裡剩下的樹就是新的根串列，順便找出新的 `heap.min`。
#
# 小提醒：迴圈要走的是「一開始的根串列」的複本，因為 `heap.roots` 等一下會被換掉。

# %% site
def consolidate(heap):
    """整理根串列：度數相同的樹兩兩合併，直到每一種度數最多一棵；最後更新 heap.min。"""
    ### BEGIN SOLUTION
    A = {}                                  # 度數 → 那一棵樹的根
    for w in list(heap.roots):
        x = w
        while x.degree in A:
            y = A.pop(x.degree)             # 度數一樣的另一棵
            if y.key < x.key:
                x, y = y, x                 # 讓 x 是根比較小的那一棵
            link(y, x)                      # x 的度數加 1，再檢查一次
        A[x.degree] = x
    heap.roots = list(A.values())
    heap.min = min(heap.roots, key=lambda r: r.key)
    ### END SOLUTION

# %%
def fib_sort(keys):
    """全部 insert 再一個一個 extract_min：應該會由小到大排好。"""
    heap = FibHeap()
    for k in keys:
        insert(heap, k)
    return [extract_min(heap).key for _ in keys]


def degrees_distinct(keys):
    """每次 extract_min 之後：結構正確，而且根的度數兩兩不同。"""
    heap = FibHeap()
    for k in keys:
        insert(heap, k)
    while heap.n:
        extract_min(heap)
        degs = [r.degree for r in heap.roots]
        if not verify(heap) or len(degs) != len(set(degs)):
            return False
    return True


check(fib_sort, [
    (([],), []),
    (([5],), [5]),
    (([14, 6, 21, 9, 3],), [3, 6, 9, 14, 21]),
    (([2, 2, 1, 2],), [1, 2, 2, 2]),
], name="consolidate")
check(fib_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 60))],), sorted), name="consolidate")
check(degrees_distinct, random_cases(lambda rng: ([rng.randint(0, 99) for _ in range(rng.randint(1, 60))],), lambda keys: True), name="consolidate")

# %% [markdown]
# 試著把上面的 `demo` 取出最小值，看看整理之後剩幾棵樹：

# %%
try:
    print("取出", extract_min(demo).key)
    show(demo)
except NotImplementedError:
    print("✏️ 先完成上面的 consolidate，再回來執行這一格。")

# %% [markdown]
# ## 3. 自己寫 `decrease_key`
#
# 把節點 x 的鍵改成比較小的 k：
#
# 1. 如果 x 是根，或是 k 仍然不比父節點小，改完數字就結束了。
# 2. 否則，`cut(heap, x)`：把 x 從父節點 y 的孩子裡拿掉，放進根串列，清除 x 的標記。
#    接著 `cascading_cut(heap, y)`：
#    - y 是根：什麼都不做。
#    - y 還沒有標記：替它做標記，結束。
#    - y 已經有標記：把 y 也 `cut` 下來，然後對 y 原本的父節點繼續 `cascading_cut`。
# 3. 最後，如果 k 比 `heap.min` 還小，更新 `heap.min`。
#
# `cascading_cut` 可以用迴圈寫，也可以用遞迴寫。

# %% site
def cut(heap, x):
    """把 x 從它的父節點底下剪下來，放進根串列。"""
    ### BEGIN SOLUTION
    y = x.parent
    y.children.remove(x)
    x.parent = None
    x.mark = False
    heap.roots.append(x)
    ### END SOLUTION


def cascading_cut(heap, y):
    """y 剛剛失去一個孩子：第一次就做標記，第二次就把 y 也剪下來，一路往上。"""
    ### BEGIN SOLUTION
    while y.parent is not None:
        if not y.mark:
            y.mark = True
            return
        z = y.parent
        cut(heap, y)
        y = z
    ### END SOLUTION


def decrease_key(heap, x, k):
    """把節點 x 的鍵改成比較小的 k。"""
    if k > x.key:
        raise ValueError("decrease_key 只能把鍵變小")
    ### BEGIN SOLUTION
    x.key = k
    y = x.parent
    if y is not None and x.key < y.key:     # 違反堆積順序：剪下來
        cut(heap, x)
        cascading_cut(heap, y)
    if x.key < heap.min.key:
        heap.min = x
    ### END SOLUTION

# %%
def preset():
    """和網站圖解一樣的範例堆積：12 和 18 已經被標記。回傳 (heap, {鍵: 節點})。"""
    heap, nodes = FibHeap(), {}

    def mk(key, mark, kids):
        x = FibNode(key)
        x.mark = mark
        nodes[key] = x
        for c in kids:
            c.parent = x
            x.children.append(c)
        heap.n += 1
        return x
    a = mk(5, False, [mk(12, True, [mk(18, True, [mk(30, False, [])]), mk(15, False, [])]), mk(9, False, [mk(14, False, [])]), mk(7, False, [])])
    b = mk(2, False, [mk(8, False, [])])
    heap.roots = [a, b, mk(26, False, [])]
    heap.min = b
    return heap, nodes


def after_decrease(old, new):
    """在範例堆積上做一次 decrease_key，回傳 (所有根的鍵, 被標記的鍵, 最小值)。"""
    heap, nodes = preset()
    decrease_key(heap, nodes[old], new)
    marked, stack = [], list(heap.roots)
    while stack:
        x = stack.pop()
        if x.mark:
            marked.append(x.key)
        stack += x.children
    return sorted(r.key for r in heap.roots), sorted(marked), heap.min.key


def simulate(ops):
    """執行一串操作，回傳每次 extract 取出的鍵；結構一壞掉就回傳 None。"""
    heap, handles, out = FibHeap(), [], []
    for op in ops:
        if op[0] == "insert":
            handles.append(insert(heap, op[1]))
        elif op[0] == "extract":
            z = extract_min(heap)
            out.append(None if z is None else z.key)
            if z is not None:
                z.parent = "已取出"         # 做個記號，之後的 decrease 會跳過它
        else:
            _, i, delta = op
            if i < len(handles) and handles[i].parent != "已取出":
                decrease_key(heap, handles[i], handles[i].key - delta)
        if not verify(heap):
            return None
    return out


def brute_simulate(ops):
    alive, out, keys = {}, [], []
    for op in ops:
        if op[0] == "insert":
            alive[len(keys)] = op[1]
            keys.append(op[1])
        elif op[0] == "extract":
            if alive:
                i = min(alive, key=lambda j: (alive[j], j))
                out.append(alive.pop(i))
            else:
                out.append(None)
        else:
            _, i, delta = op
            if i in alive:
                alive[i] -= delta
    return out


def make_ops(rng):
    """鍵的末三位是插入的順序，減少的量是 1000 的倍數：這樣任何時候都不會有兩個一樣的鍵，取出的順序才確定。"""
    ops, inserted = [], 0
    for _ in range(rng.randint(1, 80)):
        r = rng.random()
        if r < 0.45 or not inserted:
            ops.append(("insert", rng.randint(0, 500) * 1000 + inserted))
            inserted += 1
        elif r < 0.7:
            ops.append(("extract",))
        else:
            ops.append(("decrease", rng.randrange(inserted), rng.randint(0, 200) * 1000))
    return (ops,)


check(after_decrease, [
    ((30, 1), ([1, 2, 5, 12, 18, 26], [], 1)),
    ((15, 10), ([2, 5, 10, 12, 26], [18], 2)),
    ((14, 11), ([2, 5, 26], [12, 18], 2)),
    ((7, 4), ([2, 4, 5, 26], [12, 18], 2)),
    ((9, 3), ([2, 3, 5, 26], [12, 18], 2)),
    ((5, 1), ([1, 2, 26], [12, 18], 1)),
], name="decrease_key")
check(simulate, random_cases(make_ops, brute_simulate), name="decrease_key")

# %% [markdown]
# ## 4. 挑戰：用費氏堆積寫 Dijkstra
#
# 費氏堆積最有名的用途，就是讓 Dijkstra 演算法的理論時間變成 O(E + V log V)：
# 每一條邊最多造成一次 `decrease_key`（攤銷 O(1)），每個點最多被 `extract_min` 一次（攤銷 O(log V)）。
#
# 請寫 `dijkstra(n, edges, source)`：點的編號是 0 到 n − 1，`edges` 是 `(u, v, w)` 的有向邊，w ≥ 0。
# 回傳一個長度 n 的 list，第 i 格是從 source 到 i 的最短距離，到不了就寫 `None`。
#
# 做法：一開始只把 source 放進堆積；第一次碰到某個點時 `insert`，之後找到更短的路就 `decrease_key`。
# 這是 LeetCode [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/) 的核心（它要的是所有距離裡最大的那一個）。

# %%
def dijkstra(n, edges, source):
    """回傳從 source 到每個點的最短距離；到不了的點是 None。"""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [None] * n
    handle = [None] * n                     # 每個點在堆積裡的節點
    done = [False] * n
    heap = FibHeap()
    dist[source] = 0
    handle[source] = insert(heap, 0, source)
    while heap.n:
        z = extract_min(heap)
        u = z.value
        done[u] = True
        for v, w in adj[u]:
            if done[v]:
                continue
            nd = dist[u] + w
            if dist[v] is None:             # 第一次碰到 v
                dist[v] = nd
                handle[v] = insert(heap, nd, v)
            elif nd < dist[v]:              # 找到更短的路
                dist[v] = nd
                decrease_key(heap, handle[v], nd)
    return dist
    ### END SOLUTION

# %%
def bellman_ford(n, edges, source):
    """對照用：最慢但最好懂的最短路徑做法。"""
    dist = [None] * n
    dist[source] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] is not None and (dist[v] is None or dist[u] + w < dist[v]):
                dist[v] = dist[u] + w
    return dist


def make_graph(rng):
    n = rng.randint(1, 15)
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20)) for _ in range(rng.randint(0, 40))]
    return (n, edges, rng.randrange(n))


check(dijkstra, [
    ((1, [], 0), [0]),
    ((3, [(0, 1, 5)], 0), [0, 5, None]),
    ((4, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 7)], 0), [0, 3, 1, 4]),
    ((3, [(0, 1, 0), (1, 2, 0)], 2), [None, None, 0]),
])
check(dijkstra, random_cases(make_graph, bellman_ford))

# %% [markdown]
# ## 5. 小實驗：最大度數，以及和 heapq 比快慢
#
# 費氏堆積保證：n 個節點時，任何節點的度數都不超過 log_φ n（φ ≈ 1.618 是黃金比例）。
# 我們做一長串隨機操作，記錄出現過的最大度數。接著用同樣的資料，比較它和 Python 內建的 `heapq`（二元堆積）排序要花多久。

# %%
import heapq
import time

try:
    rng = random.Random(1910)
    heap, handles, worst = FibHeap(), [], []
    for step in range(30000):
        r = rng.random()
        if r < 0.5 or heap.n == 0:
            handles.append(insert(heap, rng.randint(0, 10 ** 6)))
        elif r < 0.75:
            extract_min(heap).parent = "gone"   # 做個記號：這個節點已經離開堆積了
        else:
            x = rng.choice(handles)
            if x.parent != "gone":
                decrease_key(heap, x, x.key - rng.randint(0, 1000))
        if step % 5000 == 4999 and heap.n:
            biggest = max(r.degree for r in heap.roots)
            worst.append((heap.n, biggest, math.log(heap.n) / math.log((1 + 5 ** 0.5) / 2)))
    for n_now, d, bound in worst:
        print(f"n = {n_now:>5}：根的最大度數 {d:>2}，理論上限 log_φ n ≈ {bound:5.1f}")

    data = [rng.random() for _ in range(20000)]
    t0 = time.perf_counter()
    fib_sort(data)
    t1 = time.perf_counter()
    h = list(data)
    heapq.heapify(h)
    [heapq.heappop(h) for _ in range(len(data))]
    t2 = time.perf_counter()
    print(f"排序 20000 個數字：費氏堆積 {t1 - t0:.3f} 秒，heapq {t2 - t1:.3f} 秒")
except NotImplementedError:
    print("✏️ 先完成上面的 consolidate 和 decrease_key，再回來執行這一格。")

# %% [markdown]
# 最大度數離理論上限還有一段距離，這正是費氏數列那個證明給我們的保證。
# 而 `heapq` 快了好幾十倍：一部分是因為它是用 C 寫的，但就算都用同一種語言，二元堆積放在一個連續的陣列裡、
# 不需要一堆指標，常數也小得多。費氏堆積的價值在於「理論上的界限」，特別是 decrease-key 非常多的時候；
# 一般寫程式、解題時，用 `heapq` 加上「過期的資料取出時跳過」的技巧就很好了。
#
# ## 接下來
#
# - Dijkstra 的題解：[LeetCode 743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py)
# - 下一本筆記本是 `ext-van-emde-boas.ipynb`：當鍵都是不大的整數時，連 O(log n) 都能再往下壓。
