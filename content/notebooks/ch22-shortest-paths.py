# %% [markdown]
# # 單源最短路徑（Single-Source Shortest Paths）
#
# 搭配網站文章：[單源最短路徑](https://algorithm.sectools.tw/graph/shortest-paths/)
#
# 1. 用文字看「鬆弛」：估計值怎麼一步一步變小
# 2. 自己寫 `bellman_ford`：可以有負的邊，還要抓出負環
# 3. 自己寫 `dag_shortest_paths`：有向無環圖，照拓撲順序走一遍就好
# 4. 自己寫 `solve_difference_constraints`：把排程變成最短路徑
# 5. 挑戰：最多轉機 k 次的最便宜機票（LeetCode 787 題型）
# 6. 小實驗：邊的順序會影響 Bellman–Ford 要跑幾輪

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看「鬆弛」怎麼動
#
# 這本筆記本裡，圖都用「邊的清單」表示：點的編號是 `0` 到 `n - 1`，`edges` 裡的每一筆 `(u, v, w)`
# 代表一條從 `u` 指向 `v`、長度為 `w` 的邊（`w` 可以是負的）。
#
# 鬆弛 `(u, v, w)` 的意思是：如果「先走到 `u`，再走這條邊」比目前知道到 `v` 的走法更短，就換成它。
# 下面用網站上那張四個點的小圖（S=0、A=1、B=2、T=3），照我們指定的順序一條一條鬆弛，看看 `d` 怎麼變。

# %%
INF = float("inf")   # 用 float 的無限大：INF 加上任何有限的數還是 INF，不會不小心被「更新」


def relax_trace(n, edges, s, order, names):
    d = [INF] * n
    d[s] = 0
    text = lambda x: "∞" if x == INF else str(x)
    show = lambda: "  ".join(f"{names[k]}={text(d[k])}" for k in range(n))
    print("一開始：", show())
    for k in order:
        u, v, w = edges[k]
        cand = d[u] + w
        if cand < d[v]:
            old, d[v] = d[v], cand
            print(f"鬆弛 {names[u]}→{names[v]}：{text(d[u])} + {w} = {text(cand)} 比 {text(old)} 小，更新 → {show()}")
        else:
            print(f"鬆弛 {names[u]}→{names[v]}：{text(d[u])} + {w} = {text(cand)} 沒有比 {text(d[v])} 小，不改")
    print("最後：", show())


small_edges = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5)]
relax_trace(4, small_edges, 0, [0, 1, 3, 4, 2, 0, 3], "SABT")

# %% [markdown]
# 注意兩件事：每一次更新，`d` 都只會變小；而且不管順序怎麼排，`d` 都不會比真正的最短距離（S=0、A=3、B=1、T=4）還小。
# 最短路徑 S → B → A → T 上的三條邊依照順序被鬆弛過之後，T 的答案就對了。
#
# ## 2. Bellman–Ford
#
# 不知道該用什麼順序鬆弛，那就每一輪把所有邊都鬆弛一次，做 `n - 1` 輪。
# 做完之後再檢查一次：如果還有邊能讓距離變小，就代表起點走得到一個負環。
#
# 請完成 `bellman_ford(n, edges, s)`：
#
# - 回傳一個長度為 `n` 的 list，第 `v` 格是從 `s` 到 `v` 的最短距離，走不到的寫 `INF`。
# - 如果起點走得到負環，回傳 `None`。
# - 加分：某一輪什麼都沒變時，提早結束。

# %% site
def bellman_ford(n, edges, s):
    """點的編號是 0..n-1，edges 是 (u, v, w) 的清單。
    回傳從 s 出發到每個點的最短距離（走不到的是 INF）；起點走得到負環時回傳 None。"""
    ### BEGIN SOLUTION
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]:          # d[u] 是 INF 時，INF + w 還是 INF，不會誤更新
                d[v] = d[u] + w
                changed = True
        if not changed:                  # 這一輪什麼都沒變，之後也不會再變
            break
    for u, v, w in edges:                # 最後再檢查一次
        if d[u] + w < d[v]:
            return None                  # 還能鬆弛：起點走得到負環
    return d
    ### END SOLUTION

# %% [markdown]
# 測試用的「暴力解」完全不用鬆弛：它把從起點出發的每一條「不重複經過點」的路徑都走一遍，取最小值；
# 負環則是從每個走得到的點出發，看看有沒有一條繞回自己、總長度是負的環。只適合很小的圖，但很好懂、也不容易寫錯。

# %%
def brute_shortest(n, edges, s):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    reach, stack = {s}, [s]                    # 先找出起點走得到的點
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
    ((1, [], 0), [0]),                                                    # 只有起點自己
    ((3, [], 1), [INF, 0, INF]),                                          # 沒有任何邊
    ((4, small_edges, 0), [0, 3, 1, 4]),                                  # 網站上的小圖
    ((3, [(0, 1, 5), (1, 2, -3), (0, 2, 4)], 0), [0, 5, 2]),              # 負的邊讓繞路比較划算
    ((3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)], 0), None),                   # 1 → 2 → 1 是負環
    ((4, [(0, 1, 2), (2, 3, -1), (3, 2, -1)], 0), [0, 2, INF, INF]),      # 有負環，但起點走不到它
    ((2, [(0, 1, 3), (0, 1, 1)], 0), [0, 1]),                             # 兩點之間有兩條邊
])
check(bellman_ford, random_cases(make_graph, brute_shortest))

# %% [markdown]
# ## 3. 有向無環圖：照拓撲順序走一遍
#
# 如果圖裡沒有環，就先做拓撲排序，讓每一條邊都從左邊指向右邊；再由左到右，鬆弛每個點往外的邊。
# 每條邊只碰一次，總共 O(V + E)，邊長是負的也沒關係。
#
# 拓撲排序用第 20 章介紹過的 Kahn 方法，這裡先幫你寫好 `topological_order`：
# 先把「沒有任何邊指進來」的點放進清單，每處理一個點，就把它往外的邊拿掉；某個點的入度變成 0 時，就把它接到清單後面。

# %%
def topological_order(n, adj):
    """adj[u] 是 (v, w) 的清單。回傳一個拓撲順序（每條邊都從前面的點指向後面的點）。"""
    indeg = [0] * n
    for u in range(n):
        for v, _ in adj[u]:
            indeg[v] += 1
    order = [u for u in range(n) if indeg[u] == 0]   # 先放入度為 0 的點
    i = 0
    while i < len(order):                            # order 會一邊走、一邊變長
        u = order[i]
        i += 1
        for v, _ in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                order.append(v)
    return order


print(topological_order(4, [[(1, 0), (2, 0)], [(3, 0)], [(1, 0)], []]))   # 0 → 2 → 1 → 3

# %% [markdown]
# 請完成 `dag_shortest_paths(n, edges, s)`：先把邊整理成鄰接串列，用 `topological_order` 排好，
# 再由左到右鬆弛每個點往外的邊。回傳從 `s` 出發的最短距離（走不到的是 `INF`）。

# %% site
def dag_shortest_paths(n, edges, s):
    """edges 構成一張有向無環圖。照拓撲順序鬆弛，回傳從 s 出發的最短距離（走不到的是 INF）。"""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    order = topological_order(n, adj)
    d = [INF] * n
    d[s] = 0
    for u in order:                      # 由左到右，每個點只處理一次
        if d[u] == INF:
            continue                     # 起點走不到 u，它往外的邊不用看
        for v, w in adj[u]:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
    return d
    ### END SOLUTION

# %%
def make_dag(rng):
    n = rng.randint(1, 7)
    perm = list(range(n))
    rng.shuffle(perm)                                # 隨機的拓撲順序，讓編號不要剛好排好
    edges = []
    for _ in range(rng.randint(0, 12)):
        i, j = sorted(rng.sample(range(n), 2)) if n > 1 else (0, 0)
        if i < j:
            edges.append((perm[i], perm[j], rng.randint(-5, 9)))
    return (n, edges, rng.randrange(n))


check(dag_shortest_paths, [
    ((1, [], 0), [0]),
    ((6, [(0, 1, 3), (0, 2, 6), (1, 2, 2), (1, 3, 4), (2, 3, -2), (1, 4, 9),
          (3, 4, 1), (3, 5, 5), (2, 5, 8), (4, 5, -3)], 0), [0, 3, 5, 3, 4, 1]),   # 網站圖解的 DAG
    ((6, [(0, 1, 3), (0, 2, 6), (1, 2, 2), (1, 3, 4), (2, 3, -2), (1, 4, 9),
          (3, 4, 1), (3, 5, 5), (2, 5, 8), (4, 5, -3)], 3), [INF, INF, INF, 0, 1, -2]),  # 換一個起點
    ((3, [(2, 1, -4), (1, 0, -4)], 2), [-8, -4, 0]),                                 # 編號倒過來的 DAG
])
check(dag_shortest_paths, random_cases(make_dag, brute_shortest))

# %% [markdown]
# ## 4. 差分約束：把排程變成最短路徑
#
# 每一條約束都長成「`x[j] - x[i] <= b`」。把它看成一條從 `i` 指向 `j`、長度為 `b` 的邊，
# 再加上一個虛擬起點，用長度 0 的邊連到每個變數。從虛擬起點跑 Bellman–Ford：
#
# - 沒有負環：`x[i]` 取最短距離，就是一組解（三角不等式 `d[j] <= d[i] + b` 剛好就是約束）。
# - 有負環：沿著環把約束加起來會得到「0 <= 負數」，所以無解。
#
# 請完成 `solve_difference_constraints(n, constraints)`：有解時回傳一組解（長度 `n` 的 list），無解時回傳 `None`。
# 可以直接呼叫你在第 2 節寫好的 `bellman_ford`。

# %%
def solve_difference_constraints(n, constraints):
    """變數是 x[0..n-1]；constraints 裡每一筆 (i, j, b) 代表 x[j] - x[i] <= b。
    有解時回傳一組解，無解時回傳 None。"""
    ### BEGIN SOLUTION
    edges = list(constraints)
    edges += [(n, i, 0) for i in range(n)]       # 虛擬起點的編號是 n，連到每一個變數
    d = bellman_ford(n + 1, edges, n)
    if d is None:
        return None                              # 有負環：約束互相矛盾
    return d[:n]
    ### END SOLUTION

# %% [markdown]
# 一組約束可能有很多解（全部加上同一個數也還是解），所以測試不比對數字，而是檢查「你回傳的解有沒有滿足每一條約束」。
# 暴力解則是在一個夠大的範圍裡，把所有整數組合都試一遍。

# %%
import itertools


def constraints_result(n, constraints):
    x = solve_difference_constraints(n, constraints)
    if x is None:
        return "無解"
    if len(x) == n and all(x[j] - x[i] <= b for i, j, b in constraints):
        return "有解"
    return f"這組解不符合約束：{x}"


def brute_constraints(n, constraints):
    # 有解的話，一定有一組解落在 [-2(n-1), 0] 之間（b 最小是 -2）
    box = range(-2 * (n - 1), 1)
    for x in itertools.product(box, repeat=n):
        if all(x[j] - x[i] <= b for i, j, b in constraints):
            return "有解"
    return "無解"


def make_constraints(rng):
    n = rng.randint(1, 4)
    cons = []
    for _ in range(rng.randint(0, 6)):
        if n > 1:
            i, j = rng.sample(range(n), 2)
            cons.append((i, j, rng.randint(-2, 3)))
    return (n, cons)


festival = [(2, 1, -1), (2, 4, 3), (4, 2, -1), (4, 3, -4), (3, 1, 2), (1, 4, 5)]   # 網站上的成果展（0 號沒用到）
check(constraints_result, [
    ((5, festival), "有解"),
    ((5, festival + [(3, 4, 3)]), "無解"),                 # 再加上「演出 - 海報 <= 3」就矛盾了
    ((3, [(0, 1, 3), (1, 2, -2), (2, 0, 1)]), "有解"),
    ((3, [(0, 1, 3), (1, 2, -2), (2, 0, -2)]), "無解"),
    ((2, []), "有解"),
], name="solve_difference_constraints")
check(constraints_result, random_cases(make_constraints, brute_constraints), name="solve_difference_constraints")

# %% [markdown]
# ## 5. 挑戰：最多轉機 k 次的最便宜機票
#
# 有 `n` 個城市和一些單程機票 `(u, v, price)`。從 `src` 飛到 `dst`，最多只能轉機 `k` 次（也就是最多搭 `k + 1` 段），
# 最便宜要多少錢？做不到就回傳 `-1`。這是 LeetCode [787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/) 的題型。
#
# 提示：Bellman–Ford 做完第 `t` 輪後，「最多用 `t` 條邊」的最短路都找到了。只要做 `k + 1` 輪就好。
# 但要小心：如果在同一輪裡直接修改 `d`，剛更新的值可能馬上又被拿去鬆弛下一條邊，一輪裡就多搭了好幾段。
# 每一輪都要用「上一輪的複本」來鬆弛。

# %%
def cheapest_within_k_stops(n, flights, src, dst, k):
    """flights 裡每一筆 (u, v, price) 是一張單程機票。最多轉機 k 次，回傳最便宜的價格；做不到就回傳 -1。"""
    ### BEGIN SOLUTION
    cost = [INF] * n
    cost[src] = 0
    for _ in range(k + 1):                 # 第 t 輪之後：最多搭 t 段的最便宜價格
        prev = cost[:]                     # 一定要用上一輪的值，同一輪裡才不會連搭好幾段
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
    ((3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 1), 200),     # 轉一次比直飛便宜
    ((3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0), 500),     # 不准轉機，只能直飛
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 9)], 0, 3, 1), 9),  # 便宜的路要轉兩次，太多了
    ((4, [(0, 1, 1), (1, 2, 1), (2, 3, 1)], 0, 3, 1), -1),            # 根本到不了
    ((2, [(1, 0, 5)], 0, 1, 3), -1),                                  # 方向不對
])
check(cheapest_within_k_stops, random_cases(make_flights, brute_flights))

# %% [markdown]
# ## 6. 小實驗：邊的順序會影響要跑幾輪
#
# 一條長長的鏈 0 → 1 → 2 → … → n−1。如果邊的清單剛好照著鏈的方向排，第 1 輪就全部算好，第 2 輪確認沒有變化就結束；
# 如果倒過來排，每一輪只能往前推進一條邊，要跑滿 n − 1 輪。答案一樣，花的力氣卻差很多。

# %%
def rounds_needed(n, edges, s):
    """回傳 Bellman–Ford（有提早結束）實際跑了幾輪。"""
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
for label, order in (("照著鏈的方向", chain), ("隨機打亂", shuffled), ("完全倒過來", chain[::-1])):
    print(f"{label:<8}：跑了 {rounds_needed(n, order, 0):>2} 輪（最多 {n - 1} 輪）")

# %% [markdown]
# 這也是為什麼「提早結束」在實務上很有用：很多圖根本不需要跑滿 V − 1 輪。不過最壞的情況還是 O(VE)。
#
# ## 接下來
#
# - LeetCode：[787. Cheapest Flights Within K Stops](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0787_cheapest_flights_within_k_stops.py)（Bellman–Ford 限制輪數）
# - CPE 題目：[UVa 558 Wormholes 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva558_wormholes.py)（用 Bellman–Ford 找負環）
# - Dijkstra 的筆記本是 `ch22a-dijkstra.ipynb`；沒有負的邊時，它比 Bellman–Ford 快得多。
# - 下一本筆記本是 `ch23-all-pairs-shortest-paths.ipynb`：一次算出每一對點之間的最短距離。
