# %% [markdown]
# # 平行演算法（Parallel Algorithms）
#
# 搭配網站文章：[平行演算法（Parallel Algorithms）](https://algorithm.sectools.tw/topics/parallel-algorithms/)
#
# 1. 把平行程式畫成計算 DAG，算出工作量（work）和 span
# 2. 自己寫貪婪排程器：只有 p 個處理器時，要幾步才做得完？
# 3. 競爭條件：列出兩位工作者所有的交錯順序，看看會得到哪些答案
# 4. 平行合併排序：用一般的 Python 模擬「同時做」，量量看 span 有多短
# 5. 挑戰：LeetCode 1114 Print in Order（用 `threading.Event` 安排先後）
# 6. 小實驗：真的開好幾個執行緒，看看競爭條件，再用 `Lock` 修好它
#
# 一個小提醒：CPython 同一時間只讓一個執行緒執行 Python 程式碼（這叫做 GIL），
# 所以這本筆記本關心的是平行程式的**結構**和**分析方法**，不是在 Python 裡跑出真正的加速。

# %% [include] _check.py

# %% [markdown]
# ## 0. 把 PFib 畫成計算 DAG
#
# 網站上的 `pfib` 長這樣（`spawn`、`sync` 寫在註解裡；把註解拿掉，就是普通的遞迴）：
#
# ```python
# def pfib(n):
#     if n <= 1:
#         return n
#     x = pfib(n - 1)   # spawn：這個呼叫可以交給別的處理器
#     y = pfib(n - 2)   # 同時，自己算這一個
#     # sync：等 spawn 出去的呼叫做完，才能用 x
#     return x + y
# ```
#
# 每次呼叫 `pfib(k)`（k ≥ 2）會切成三段連續的指令（strand）：
# `k`（檢查 k ≤ 1、spawn）、`k′`（自己呼叫 pfib(k − 2)）、`k+`（sync 之後相加）。
# 下面的 `fib_dag(n)` 把這張圖做出來，節點的編號和網站上的圖解一樣。
# 圖用 `(節點數, 邊)` 表示，`edges` 裡的 `(u, v)` 代表「v 要等 u 做完才能開始」。

# %%
def fib_dag(n):
    """回傳 PFib(n) 的計算 DAG：(節點數, 邊, 每個節點的標籤)。"""
    labels, edges = [], []

    def build(k):
        if k <= 1:
            labels.append(str(k))
            v = len(labels) - 1
            return v, v
        a = len(labels)
        labels.append(str(k))           # 第一段：檢查 k、spawn pfib(k − 1)
        left = build(k - 1)
        b = len(labels)
        labels.append(f"{k}′")          # 第二段：自己呼叫 pfib(k − 2)
        right = build(k - 2)
        d = len(labels)
        labels.append(f"{k}+")          # 第三段：sync 之後把兩個答案相加
        edges.extend([(a, b), (a, left[0]), (b, right[0]), (left[1], d), (right[1], d)])
        return a, d                     # 這個呼叫的第一段和最後一段

    build(n)
    return len(labels), edges, labels


n_nodes, edges, labels = fib_dag(3)
print("PFib(3) 有", n_nodes, "個節點：", labels)
print("邊：", [(labels[u], labels[v]) for u, v in edges])

# %% [markdown]
# ## 1. 工作量與 span
#
# - **工作量（work）** T₁：所有節點的數量，也就是只有一個處理器時要花的步數。
# - **span** T∞：最長的一條路上有幾個節點，也就是處理器再多也省不掉的步數。
#
# 請完成 `work_and_span(n_nodes, edges)`，回傳 `(工作量, span)`。
# 小提示：節點編號**不一定**照著先後順序排，可以先用「入度歸零就排進佇列」的方法（Kahn 拓撲排序）
# 決定處理順序，再用 `longest[v]`（以 v 結尾的最長路有幾個節點）一路往後更新。沒有任何節點時，span 是 0。

# %% site
def work_and_span(n_nodes, edges):
    """回傳 (工作量, span)：工作量是節點數，span 是最長的一條路上有幾個節點。"""
    ### BEGIN SOLUTION
    succs = [[] for _ in range(n_nodes)]
    indegree = [0] * n_nodes
    for u, v in edges:
        succs[u].append(v)
        indegree[v] += 1
    longest = [1] * n_nodes          # longest[v]：以 v 結尾的最長路有幾個節點
    queue = [v for v in range(n_nodes) if indegree[v] == 0]
    for u in queue:                  # 拓撲順序：u 的前置工作都已經處理過了
        for v in succs[u]:
            longest[v] = max(longest[v], longest[u] + 1)
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    return n_nodes, max(longest, default=0)
    ### END SOLUTION

# %%
def brute_span(n_nodes, edges):
    """慢方法：從每個點出發，把所有的路都走一遍，記下最長的那一條。"""
    succs = [[] for _ in range(n_nodes)]
    for u, v in edges:
        succs[u].append(v)

    def walk(v):
        return 1 + max((walk(w) for w in succs[v]), default=0)

    return n_nodes, max((walk(v) for v in range(n_nodes)), default=0)


def random_dag(rng):
    """隨機的 DAG：先決定一個隱藏的先後順序，只從前面連到後面；編號再打亂。"""
    n = rng.randint(0, 8)
    order = rng.sample(range(n), n)
    edges = [(order[i], order[j]) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.35]
    return (n, edges)


check(work_and_span, [
    ((*fib_dag(2)[:2],), (5, 4)),
    ((*fib_dag(5)[:2],), (29, 10)),
    ((0, []), (0, 0)),
    ((3, []), (3, 1)),                               # 三件互不相干的工作
    ((4, [(3, 2), (2, 1), (1, 0)]), (4, 4)),        # 一條鏈，編號倒過來
    ((5, [(0, 4), (1, 4), (2, 4), (3, 4)]), (5, 2)),
])
check(work_and_span, random_cases(random_dag, brute_span))

# %% [markdown]
# 做完之後，看看 PFib(n) 的平行度 T₁ / T∞ 怎麼隨著 n 變大：
# 工作量像費氏數一樣指數成長，span 卻只有 2n，所以平行度成長得非常快。

# %%
try:
    for n in range(2, 13, 2):
        n_nodes, edges, _ = fib_dag(n)
        work, span = work_and_span(n_nodes, edges)
        print(f"PFib({n:>2})：工作量 {work:>4}，span {span:>2}，平行度 ≈ {work / span:6.1f}")
except NotImplementedError:
    print("✏️ 先完成上面的 work_and_span，再回來執行這一格。")

# %% [markdown]
# ## 2. 貪婪排程器
#
# 只有 `p` 個處理器時，貪婪排程器每一步都做同一件事：
# 把「前置工作都做完了」的節點（準備好的節點）**由編號小到大**挑出最多 `p` 個執行。
#
# - 準備好的節點有 `p` 個以上：這是**完整步**，每個處理器都有事做。
# - 不到 `p` 個：這是**不完整步**，全部執行，有些處理器閒著。
#
# 請完成 `greedy_steps(n_nodes, edges, p)`，回傳全部做完需要幾步。
# 網站上的圖解就是照這個規則一步一步畫出來的，你可以拿 PFib(5) 對照看看。

# %% site
def greedy_steps(n_nodes, edges, p):
    """貪婪排程：每一步挑最多 p 個準備好的節點（編號小的先），回傳需要的步數。"""
    ### BEGIN SOLUTION
    waiting = [0] * n_nodes        # 還有幾個前置工作沒做完
    succs = [[] for _ in range(n_nodes)]
    for u, v in edges:
        waiting[v] += 1
        succs[u].append(v)
    ready = [v for v in range(n_nodes) if waiting[v] == 0]
    steps = 0
    while ready:
        steps += 1
        ready.sort()               # 編號小的先做
        if len(ready) >= p:        # 完整步：p 個處理器都有事做
            run, ready = ready[:p], ready[p:]
        else:                      # 不完整步：全部做，有人閒著
            run, ready = ready, []
        for u in run:
            for v in succs[u]:
                waiting[v] -= 1
                if waiting[v] == 0:
                    ready.append(v)
    return steps
    ### END SOLUTION

# %%
def brute_greedy(n_nodes, edges, p):
    """慢方法：每一步都重新掃過所有節點，找出準備好的那些。"""
    done = [False] * n_nodes
    steps = 0
    while not all(done):
        ready = [v for v in range(n_nodes) if not done[v] and all(done[u] for u, w in edges if w == v)]
        for v in ready[:p]:
            done[v] = True
        steps += 1
    return steps


def random_schedule(rng):
    n, edges = random_dag(rng)
    return (n, edges, rng.randint(1, 4))


PFIB5 = fib_dag(5)[:2]
check(greedy_steps, [
    ((*PFIB5, 1), 29),          # 一個處理器：一步做一個節點，等於工作量
    ((*PFIB5, 2), 16),
    ((*PFIB5, 3), 13),
    ((*PFIB5, 6), 10),          # 處理器夠多：等於 span
    ((0, [], 3), 0),
    ((5, [], 2), 3),            # 五件獨立的工作、兩個處理器：2 + 2 + 1
    ((4, [(0, 1), (1, 2), (2, 3)], 4), 4),
])
check(greedy_steps, random_cases(random_schedule, brute_greedy))

# %% [markdown]
# 接著驗證這一章最重要的定理：貪婪排程的步數 T_p 一定滿足
#
# max(⌈T₁ / p⌉, T∞) ≤ T_p ≤ T₁ / p + T∞
#
# 左邊是任何排程都逃不掉的下限（工作量定律、span 定律），右邊是貪婪排程的保證。

# %%
import math

try:
    rng = random.Random(26)
    count = 0
    for _ in range(2000):
        n, edges = random_dag(rng)
        p = rng.randint(1, 5)
        work, span = work_and_span(n, edges)
        t = greedy_steps(n, edges, p)
        assert max(math.ceil(work / p), span) <= t <= work / p + span, (n, edges, p)
        count += 1
    print(f"隨機的 {count} 個例子，全部符合 max(⌈T₁/p⌉, T∞) ≤ T_p ≤ T₁/p + T∞。")
    n_nodes, edges, _ = fib_dag(8)
    work, span = work_and_span(n_nodes, edges)
    print(f"PFib(8)：T₁ = {work}，T∞ = {span}，平行度 ≈ {work / span:.1f}")
    for p in (1, 2, 4, 8, 16, 32):
        t = greedy_steps(n_nodes, edges, p)
        print(f"  p = {p:>2}：T_p = {t:>3}，加速 {work / t:5.2f} 倍，上限 T₁/p + T∞ = {work / p + span:6.1f}")
except NotImplementedError:
    print("✏️ 先完成上面的 work_and_span 和 greedy_steps，再回來執行這一格。")

# %% [markdown]
# p 遠小於平行度的時候，加速幾乎就是 p 倍；p 接近或超過平行度之後，加速就被 span 卡住了。
#
# ## 3. 競爭條件：所有的交錯
#
# 兩位工作者 A、B 共用一個變數 `x`，各自有一個從 0 開始的暫存 `r`。每位工作者的程式是一串動作：
#
# | 動作 | 意思 |
# | --- | --- |
# | `"read"` | r = x（把 x 抄到自己的暫存） |
# | `"add1"` | r = r + 1 |
# | `"double"` | r = r * 2 |
# | `"write"` | x = r（把暫存寫回 x） |
#
# 同一位工作者的動作必須照順序做，但兩人之間可以任意穿插。
# 請完成 `all_outcomes(prog_a, prog_b, x0)`：試過**所有**交錯順序，回傳最後 `x` 可能出現的值（由小到大、不重複）。
# 小提示：用遞迴，狀態是「A 做到第幾個、B 做到第幾個、目前的 x、兩人的暫存」，每一步決定下一個動作交給誰。

# %%
def apply(op, x, r):
    """執行一個動作，回傳新的 (x, r)。x 是共用的變數，r 是這位工作者自己的暫存。"""
    if op == "read":
        return x, x
    if op == "add1":
        return x, r + 1
    if op == "double":
        return x, r * 2
    if op == "write":
        return r, r
    raise ValueError(f"不認得的動作：{op}")

# %% site
def all_outcomes(prog_a, prog_b, x0):
    """試過 A、B 兩串動作的所有交錯順序，回傳最後 x 可能的值（由小到大）。"""
    ### BEGIN SOLUTION
    results = set()

    def go(i, j, x, ra, rb):
        if i == len(prog_a) and j == len(prog_b):
            results.add(x)                     # 兩個人都做完了
            return
        if i < len(prog_a):                    # 下一個動作交給 A
            nx, nra = apply(prog_a[i], x, ra)
            go(i + 1, j, nx, nra, rb)
        if j < len(prog_b):                    # 或是交給 B
            nx, nrb = apply(prog_b[j], x, rb)
            go(i, j + 1, nx, ra, nrb)

    go(0, 0, x0, 0, 0)
    return sorted(results)
    ### END SOLUTION

# %%
import itertools


def brute_outcomes(prog_a, prog_b, x0):
    """慢方法：從所有位置裡挑出 A 的位置，照著順序一步一步執行。"""
    n = len(prog_a) + len(prog_b)
    results = set()
    for spots in itertools.combinations(range(n), len(prog_a)):
        x, regs, pos = x0, [0, 0], [0, 0]
        for k in range(n):
            w = 0 if k in spots else 1
            prog = prog_a if w == 0 else prog_b
            x, regs[w] = apply(prog[pos[w]], x, regs[w])
            pos[w] += 1
        results.add(x)
    return sorted(results)


OPS = ["read", "add1", "double", "write"]


def random_programs(rng):
    a = [rng.choice(OPS) for _ in range(rng.randint(0, 4))]
    b = [rng.choice(OPS) for _ in range(rng.randint(0, 4))]
    return (a, b, rng.randint(0, 5))


INC = ["read", "add1", "write"]
check(all_outcomes, [
    ((INC, INC, 10), [11, 12]),                              # 網站上的例子：少算一次，或是正確
    ((["read", "double", "write"], INC, 3), [4, 6, 7, 8]),   # 先加再乘、先乘再加、互相蓋掉
    ((INC, [], 5), [6]),                                     # 只有一個人，就沒有競爭
    (([], [], 7), [7]),
    ((INC + INC, INC, 0), [1, 2, 3]),
])
check(all_outcomes, random_cases(random_programs, brute_outcomes))

# %% [markdown]
# 兩個人各做一次 `x = x + 1`，結果卻可能是 11。只要兩段平行的工作會寫同一個位置，就有可能發生這種事。
# 下面數一數：20 種交錯裡，有幾種是正確的？

# %%
ok = 0
for spots in itertools.combinations(range(6), 3):
    order = "".join("A" if k in spots else "B" for k in range(6))
    x, regs, pos = 10, [0, 0], [0, 0]
    for ch in order:
        w = 0 if ch == "A" else 1
        x, regs[w] = apply(INC[pos[w]], x, regs[w])
        pos[w] += 1
    ok += x == 12
    print(order, "→", x, "正確" if x == 12 else "少了一次")
print(f"20 種交錯裡，只有 {ok} 種是正確的。")

# %% [markdown]
# ## 4. 平行合併排序
#
# 合併排序的兩個遞迴呼叫可以同時做，但如果「合併」還是一個一個比較，span 至少是 Θ(n)，
# 平行度只有 Θ(log n)。平行合併的想法是：
#
# 1. 讓 `a` 是比較長的那一個，取出它正中間的數字 `x`。
# 2. 用二分搜尋找出 `b` 裡有幾個數字比 `x` 小，把 `b` 切成兩段。
# 3. 「小於 x 的兩段」和「大於等於 x 的兩段」各自合併，這兩件事**可以同時做**；`x` 放在中間。
#
# 每一個遞迴呼叫最多只拿到 3/4 的資料，所以 span 是 Θ(log² n)，平行合併排序的 span 是 Θ(log³ n)。
# 下面用普通的 Python 模擬：每個函式除了回傳結果，也回傳「工作量」和「span」（單位是比較的次數）。
# 兩個可以同時做的呼叫，工作量相加、span 取比較大的那一個。

# %%
import bisect


def p_merge(a, b):
    """平行合併 a、b（都已經排好），回傳 (結果, 工作量, span)。"""
    if len(a) < len(b):
        a, b = b, a                              # 讓 a 是比較長的那一個
    if not a:
        return [], 0, 0
    mid = len(a) // 2
    x = a[mid]
    k = bisect.bisect_left(b, x)                 # b[:k] 都比 x 小
    cost = 1 + math.ceil(math.log2(len(b) + 1))  # 二分搜尋要比較的次數
    left, w1, s1 = p_merge(a[:mid], b[:k])       # spawn
    right, w2, s2 = p_merge(a[mid + 1:], b[k:])  # 和上一行同時做
    # sync
    return left + [x] + right, w1 + w2 + cost, max(s1, s2) + cost


def p_merge_sort(a, parallel_merge=True):
    """平行合併排序，回傳 (結果, 工作量, span)。parallel_merge=False 時改用一個一個比較的合併。"""
    if len(a) <= 1:
        return a[:], 1, 1
    half = len(a) // 2
    left, w1, s1 = p_merge_sort(a[:half], parallel_merge)   # spawn
    right, w2, s2 = p_merge_sort(a[half:], parallel_merge)  # 和上一行同時做
    # sync
    if parallel_merge:
        merged, w3, s3 = p_merge(left, right)
    else:
        merged, w3, s3 = sorted(left + right), len(a), len(a)  # 一般的合併：一步比一次
    return merged, w1 + w2 + w3, max(s1, s2) + s3


rng = random.Random(2026)
print("     n | 工作量（平行合併） | span（一般合併） | span（平行合併） | 平行度（平行合併）")
for e in range(4, 15, 2):
    n = 2 ** e
    data = [rng.randint(0, 10 ** 6) for _ in range(n)]
    result, work, span = p_merge_sort(data)
    assert result == sorted(data)
    _, _, span_serial = p_merge_sort(data, parallel_merge=False)
    print(f"{n:>6} | {work:>16} | {span_serial:>14} | {span:>14} | {work / span:>14.1f}")

# %% [markdown]
# 一般合併的 span 大約是 2n，n 每變大 4 倍它也變大 4 倍；平行合併的 span 長得慢很多，
# 所以平行度隨著 n 一路往上爬。n 很小的時候，二分搜尋的額外成本反而讓平行合併的 span 大一點，
# 但只要 n 稍微大一些，它就遠遠領先了。（這裡為了好讀，用了切片 `a[:mid]`，真正的實作會傳索引，不複製串列。）
#
# ## 5. 挑戰：LeetCode 1114 Print in Order
#
# 題目大意（用我們自己的話）：有一個類別，三個方法 `first`、`second`、`third` 會分別在三個執行緒裡被呼叫，
# 而且三個執行緒**誰先開始都有可能**。請保證印出的順序永遠是 first、second、third。
#
# 這正是「計算 DAG」裡的兩條邊：first → second → third。
# 用 `threading.Event` 就能把邊做出來：前一段做完時 `set()`，後一段開始前先 `wait()`。
# 請完成下面的 `Foo`。每個方法收到的參數是一個「印出東西」的函式，呼叫它就算印出了。

# %%
import threading


class Foo:
    def __init__(self):
        ### BEGIN SOLUTION
        self.first_done = threading.Event()
        self.second_done = threading.Event()
        ### END SOLUTION

    def first(self, print_first):
        ### BEGIN SOLUTION
        print_first()
        self.first_done.set()        # 邊 first → second
        ### END SOLUTION

    def second(self, print_second):
        ### BEGIN SOLUTION
        self.first_done.wait()       # 等 first 做完
        print_second()
        self.second_done.set()       # 邊 second → third
        ### END SOLUTION

    def third(self, print_third):
        ### BEGIN SOLUTION
        self.second_done.wait()      # 等 second 做完
        print_third()
        ### END SOLUTION

# %%
import time


def test_foo(rounds=20):
    """三個執行緒用 6 種不同的順序啟動，每種試好幾次，檢查印出的順序。"""
    rng = random.Random(1114)
    for start_order in itertools.permutations(["first", "second", "third"]):
        for _ in range(rounds):
            out, errors = [], []
            try:
                foo = Foo()
            except NotImplementedError:
                print("✏️ Foo 還沒有完成。寫好之後，再執行一次這一格就可以了。")
                return False

            def worker(name, delay):
                time.sleep(delay)
                try:
                    getattr(foo, name)(lambda: out.append(name))
                except NotImplementedError:
                    errors.append(name)

            threads = [threading.Thread(target=worker, args=(name, rng.random() / 500), daemon=True)
                       for name in start_order]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=2)
            if errors:
                print("✏️ Foo 還沒有完成。寫好之後，再執行一次這一格就可以了。")
                return False
            if any(t.is_alive() for t in threads):
                print(f"✗ 啟動順序 {start_order} 時，有執行緒一直在等，可能卡住了。檢查一下 set() 有沒有呼叫到。")
                return False
            if out != ["first", "second", "third"]:
                print(f"✗ 啟動順序 {start_order} 時，印出的順序是 {out}。")
                return False
    print(f"✓ 6 種啟動順序、每種 {rounds} 次，印出的順序都正確，做得很好！")
    return True


test_foo()

# %% [markdown]
# ## 6. 小實驗：真的開好幾個執行緒
#
# 下面讓 4 個執行緒各自把共用的計數器加 2000 次。為了讓「讀」和「寫」之間比較容易被打斷，
# 我們在中間放了 `time.sleep(0)`，意思是「我願意讓別人先跑一下」。
# 沒有保護的版本很可能少算；用 `Lock` 把「讀、加、寫」包成一個不能被打斷的整體之後，就一定正確。
# 每次執行的結果可能不一樣，這正是競爭條件麻煩的地方。

# %%
def count_with_threads(use_lock, workers=4, times=2000):
    counter = {"x": 0}
    lock = threading.Lock()

    def unsafe():
        for _ in range(times):
            r = counter["x"]          # 讀
            time.sleep(0)             # 讓別的執行緒有機會插進來
            counter["x"] = r + 1      # 加 1 再寫回

    def safe():
        for _ in range(times):
            with lock:                # 同一時間只有一個執行緒能進來
                r = counter["x"]
                time.sleep(0)
                counter["x"] = r + 1

    threads = [threading.Thread(target=safe if use_lock else unsafe) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter["x"]


expected = 4 * 2000
got = count_with_threads(use_lock=False)
if got == expected:
    print(f"沒有 Lock：這次剛好得到 {got}，運氣不錯。多執行幾次，通常會看到少算的情況。")
else:
    print(f"沒有 Lock：應該是 {expected}，實際只有 {got}，少算了 {expected - got} 次。")
print(f"有 Lock：得到 {count_with_threads(use_lock=True)}（應該是 {expected}）。")

# %% [markdown]
# Lock 修好了答案，但也讓這幾個執行緒在計數器前面排隊，平行的好處就少了。
# 更好的做法通常是改寫演算法：讓每個執行緒先在自己的變數裡累加，最後再把幾個小計加起來，
# 根本不去爭同一個位置。
#
# ## 接下來
#
# - LeetCode 題目：[1114. Print in Order 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1114_print_in_order.py)
# - 下一本筆記本是 `ch27-online-algorithms.ipynb`：資料一筆一筆來、每一筆都得馬上決定的時候，演算法怎麼做才不會輸太多。
