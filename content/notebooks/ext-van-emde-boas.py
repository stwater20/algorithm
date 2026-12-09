# %% [markdown]
# # van Emde Boas 樹
#
# 搭配網站文章：[van Emde Boas 樹](https://algorithm.sectools.tw/advanced-ds/van-emde-boas/)
#
# 1. 準備：`high`、`low`、`index`，以及最樸素的位元向量
# 2. 自己寫 `TwoLevel.successor`：√u 個叢集加上一個 summary
# 3. 自己寫 `veb_insert`：最小值放在外面，每一層只遞迴一次
# 4. 自己寫 `veb_successor`
# 5. 挑戰：用 vEB 樹做座位預約系統（LeetCode 1845 的題型）
# 6. 小實驗：遞迴的層數真的是 log log u 嗎？

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：把一個數字拆成兩半
#
# 所有的鍵都是 0 到 u − 1 的整數，u 是 2 的次方。把 u 想成 √u 個「叢集」，每個叢集管 √u 個連續的數字：
#
# - `high(x)`：x 在第幾個叢集，等於 x 除以叢集大小的商；
# - `low(x)`：x 是叢集裡的第幾個，等於餘數；
# - `index(h, l)`：反過來，把叢集編號和叢集裡的位置合回原本的數字。
#
# 如果 u 不是完全平方數（例如 2⁵ = 32），就讓叢集的大小是 2^⌊k/2⌋、叢集的個數是 2^⌈k/2⌉。

# %%
def split_sizes(u):
    """回傳 (叢集的個數, 每個叢集的大小)。u 必須是 2 的次方、至少是 4。"""
    k = u.bit_length() - 1
    return 1 << ((k + 1) // 2), 1 << (k // 2)


def bitvector_successor(bits, x):
    """最樸素的做法：從 x + 1 開始一格一格往後找，最壞要看 u 格。"""
    for y in range(x + 1, len(bits)):
        if bits[y]:
            return y
    return None


upper, lower = split_sizes(16)
x = 13
print(f"u = 16：{upper} 個叢集，每個叢集 {lower} 個數字")
print(f"high({x}) = {x // lower}，low({x}) = {x % lower}，合回去：{x // lower} × {lower} + {x % lower} = {x}")
bits = [False] * 16
for v in (1, 4, 6, 9, 11, 14):
    bits[v] = True
print("位元向量：", "".join("1" if b else "0" for b in bits), "  successor(6) =", bitvector_successor(bits, 6))

# %% [markdown]
# ## 2. 自己寫 `TwoLevel.successor`
#
# 在位元向量上面「疊一層」：`summary[h]` 記錄叢集 h 裡是不是至少有一個 1。找 x 的後繼時：
#
# 1. 先在 x 自己的叢集裡，從 `low(x) + 1` 往後找；找到就回答。
# 2. 找不到，就在 `summary` 裡找 `high(x)` 後面第一個不是空的叢集 h'。
# 3. 答案是叢集 h' 裡的第一個 1。
#
# 每一步最多看 √u 格，所以是 O(√u)。比 O(u) 好很多，但還不夠好；下一節的 vEB 樹會把它變成 O(log log u)。

# %% site
class TwoLevel:
    def __init__(self, u):
        self.u = u
        self.upper, self.lower = split_sizes(u)
        self.bits = [False] * u
        self.summary = [False] * self.upper

    def insert(self, x):
        self.bits[x] = True
        self.summary[x // self.lower] = True

    def delete(self, x):
        self.bits[x] = False
        h = x // self.lower
        start = h * self.lower
        self.summary[h] = any(self.bits[start:start + self.lower])

    def successor(self, x):
        """回傳比 x 大的最小元素；沒有就回傳 None。"""
        ### BEGIN SOLUTION
        h, l = divmod(x, self.lower)
        for j in range(l + 1, self.lower):              # 1. 自己的叢集裡往後找
            if self.bits[h * self.lower + j]:
                return h * self.lower + j
        for g in range(h + 1, self.upper):              # 2. 下一個不是空的叢集
            if self.summary[g]:
                for j in range(self.lower):             # 3. 那個叢集的第一個 1
                    if self.bits[g * self.lower + j]:
                        return g * self.lower + j
        return None
        ### END SOLUTION

# %%
def two_level_answers(u, members):
    s = TwoLevel(u)
    for v in members:
        s.insert(v)
    return [s.successor(x) for x in range(u)]


def brute_answers(u, members):
    return [min((v for v in members if v > x), default=None) for x in range(u)]


def make_set(rng):
    u = 1 << rng.randint(2, 7)
    return (u, rng.sample(range(u), rng.randint(0, u)))


check(two_level_answers, [
    ((16, [1, 4, 6, 9, 11, 14]), [1, 4, 4, 4, 6, 6, 9, 9, 9, 11, 11, 14, 14, 14, None, None]),
    ((4, []), [None, None, None, None]),
    ((32, [31]), [31] * 31 + [None]),
], name="TwoLevel.successor")
check(two_level_answers, random_cases(make_set, brute_answers), name="TwoLevel.successor")

# %% [markdown]
# ## 3. van Emde Boas 樹的結構
#
# 把上一節的想法「遞迴」下去：每個叢集和 summary 自己也都是一棵（比較小的）vEB 樹。
# 再加上一個關鍵的小改變：**每一棵樹都直接記住自己的 `min` 和 `max`，而且 `min` 不放進叢集裡。**
#
# 這一格是結構本身、`member`，以及刪除 `veb_delete`（文章裡有說明它的想法），直接執行就好。

# %%
class VEB:
    def __init__(self, u):
        self.u = u
        self.min = None
        self.max = None
        if u > 2:
            self.upper, self.lower = split_sizes(u)
            self.summary = VEB(self.upper)
            self.cluster = [VEB(self.lower) for _ in range(self.upper)]

    def high(self, x):
        return x // self.lower

    def low(self, x):
        return x % self.lower

    def index(self, h, l):
        return h * self.lower + l


def veb_member(V, x):
    if x == V.min or x == V.max:
        return True
    if V.u == 2:
        return False
    return veb_member(V.cluster[V.high(x)], V.low(x))


def veb_delete(V, x):
    """刪除 x（呼叫前 x 一定在集合裡）。"""
    if V.min == V.max:                      # 只剩一個元素
        V.min = V.max = None
        return
    if V.u == 2:                            # 大小 2、剛好有 0 和 1 兩個元素
        V.min = V.max = 1 - x
        return
    if x == V.min:                          # 刪掉最小值：從第一個非空叢集借一個上來
        first = V.summary.min
        x = V.index(first, V.cluster[first].min)
        V.min = x
    h = V.high(x)
    veb_delete(V.cluster[h], V.low(x))
    if V.cluster[h].min is None:            # 叢集空了，summary 也要跟著刪
        veb_delete(V.summary, h)
        if x == V.max:
            last = V.summary.max
            V.max = V.min if last is None else V.index(last, V.cluster[last].max)
    elif x == V.max:
        V.max = V.index(h, V.cluster[h].max)


def contents(V):
    return [x for x in range(V.u) if veb_member(V, x)]

# %% [markdown]
# ### 自己寫 `veb_insert`
#
# 1. 如果樹是空的，`min` 和 `max` 都設成 x，結束。（叢集一個都不用碰！）
# 2. 如果 x 比 `min` 小，兩個交換：x 成為新的 `min`，改成把舊的 `min` 放下去。
# 3. 如果 u > 2：設 h = `high(x)`、l = `low(x)`。
#    - 叢集 h 是空的：先 `veb_insert(summary, h)`，再把叢集 h 的 `min`、`max` 直接設成 l（一步完成，不用遞迴）。
#    - 叢集 h 不是空的：`veb_insert(cluster[h], l)`。
# 4. 如果 x 比 `max` 大，更新 `max`。
#
# 不管哪一種情況，每一層都只有一次真正的遞迴呼叫，所以是 O(log log u)。測試資料保證 x 原本不在樹裡。

# %% site
def veb_insert(V, x):
    """把 x 插入 vEB 樹 V（x 原本不在 V 裡）。"""
    ### BEGIN SOLUTION
    if V.min is None:                       # 空的：一步完成
        V.min = V.max = x
        return
    if x < V.min:                           # 新的最小值留在外面，舊的往下放
        V.min, x = x, V.min
    if V.u > 2:
        h, l = V.high(x), V.low(x)
        if V.cluster[h].min is None:
            veb_insert(V.summary, h)        # 唯一的遞迴：登記叢集 h 有東西了
            V.cluster[h].min = V.cluster[h].max = l
        else:
            veb_insert(V.cluster[h], l)     # 唯一的遞迴：放進叢集 h
    if x > V.max:
        V.max = x
    ### END SOLUTION

# %%
def build_veb(u, members):
    V = VEB(u)
    for v in members:
        veb_insert(V, v)
    return V


def insert_result(u, members):
    V = build_veb(u, members)
    return contents(V), V.min, V.max


check(insert_result, [
    ((16, [9, 3, 10]), ([3, 9, 10], 3, 10)),
    ((16, [7]), ([7], 7, 7)),
    ((2, [1, 0]), ([0, 1], 0, 1)),
    ((16, []), ([], None, None)),
], name="veb_insert")
check(insert_result, random_cases(
    lambda rng: (lambda u: (u, rng.sample(range(u), rng.randint(0, u))))(1 << rng.randint(1, 8)),
    lambda u, members: (sorted(members), min(members, default=None), max(members, default=None)),
), name="veb_insert")

# %% [markdown]
# ## 4. 自己寫 `veb_successor`
#
# 1. 大小 2 的樹：只有「x 是 0 而且 max 是 1」時，答案是 1；否則沒有後繼。
# 2. 如果 x 比 `min` 小，答案就是 `min`。
# 3. 設 h = `high(x)`、l = `low(x)`。如果叢集 h 的 `max` 存在而且比 l 大，答案在叢集 h 裡：
#    `index(h, veb_successor(cluster[h], l))`。
# 4. 否則，在 summary 裡找 h 的後繼 h'；找不到就沒有答案，找到了答案就是 `index(h', cluster[h'].min)`。
#
# 第 3 步和第 4 步只會發生其中一個，所以每一層也只有一次遞迴。

# %% site
def veb_successor(V, x):
    """回傳 V 裡比 x 大的最小元素；沒有就回傳 None。"""
    ### BEGIN SOLUTION
    if V.u == 2:
        return 1 if x == 0 and V.max == 1 else None
    if V.min is not None and x < V.min:
        return V.min
    h, l = V.high(x), V.low(x)
    max_low = V.cluster[h].max
    if max_low is not None and l < max_low:         # 答案就在自己的叢集
        return V.index(h, veb_successor(V.cluster[h], l))
    nxt = veb_successor(V.summary, h)               # 下一個非空的叢集
    if nxt is None:
        return None
    return V.index(nxt, V.cluster[nxt].min)
    ### END SOLUTION

# %%
def veb_answers(u, members):
    V = build_veb(u, members)
    return [veb_successor(V, x) for x in range(u)]


def mixed_ops(u, ops):
    """插入、刪除、查詢混在一起：回傳每一次查詢的答案。"""
    V, out = VEB(u), []
    for op, x in ops:
        if op == "add" and not veb_member(V, x):
            veb_insert(V, x)
        elif op == "remove" and veb_member(V, x):
            veb_delete(V, x)
        elif op == "next":
            out.append(veb_successor(V, x))
    return out


def brute_mixed(u, ops):
    have, out = set(), []
    for op, x in ops:
        if op == "add":
            have.add(x)
        elif op == "remove":
            have.discard(x)
        elif op == "next":
            out.append(min((v for v in have if v > x), default=None))
    return out


check(veb_answers, [
    ((16, [1, 4, 6, 9, 11, 14]), [1, 4, 4, 4, 6, 6, 9, 9, 9, 11, 11, 14, 14, 14, None, None]),
    ((16, []), [None] * 16),
    ((2, [1]), [1, None]),
], name="veb_successor")
check(veb_answers, random_cases(make_set, brute_answers), name="veb_successor")
check(mixed_ops, random_cases(
    lambda rng: (lambda u: (u, [(rng.choice(["add", "add", "remove", "next"]), rng.randrange(u)) for _ in range(rng.randint(0, 80))]))(1 << rng.randint(1, 8)),
    brute_mixed,
), name="veb_successor")

# %% [markdown]
# ## 5. 挑戰：座位預約系統
#
# 一間教室有 n 個座位（編號 1 到 n），一開始都是空的。請寫一個類別：
#
# - `reserve()`：預約「編號最小的空位」，回傳它的編號。
# - `unreserve(seat)`：取消某個座位的預約，它又變回空位。
# - `reserve_from(k)`：預約「編號至少是 k 的空位裡最小的那一個」，回傳編號；如果沒有這樣的空位，回傳 -1。
#
# 前兩個操作就是 LeetCode [1845. Seat Reservation Manager](https://leetcode.com/problems/seat-reservation-manager/) 的題型；
# 第三個操作需要「後繼」查詢，二元堆積就幫不上忙了，正好讓 vEB 樹發揮。
# 測試保證 `reserve()` 被呼叫時一定還有空位，`unreserve` 的座位一定是已經被預約的。
#
# 提示：把「空位」存在 vEB 樹裡。宇宙大小取「大於 n 的最小 2 的次方」。「至少是 k」就是「比 k − 1 大」。

# %%
class SeatManager:
    def __init__(self, n):
        ### BEGIN SOLUTION
        u = 2
        while u <= n:
            u *= 2
        self.n = n
        self.free = VEB(u)
        for seat in range(1, n + 1):        # 一開始全部都是空位
            veb_insert(self.free, seat)
        ### END SOLUTION

    def reserve(self):
        ### BEGIN SOLUTION
        seat = self.free.min
        veb_delete(self.free, seat)
        return seat
        ### END SOLUTION

    def unreserve(self, seat):
        ### BEGIN SOLUTION
        veb_insert(self.free, seat)
        ### END SOLUTION

    def reserve_from(self, k):
        ### BEGIN SOLUTION
        if k > self.n:                      # 座位編號最大只到 n
            return -1
        seat = veb_successor(self.free, k - 1)
        if seat is None:
            return -1
        veb_delete(self.free, seat)
        return seat
        ### END SOLUTION

# %%
def run_seats(n, ops):
    m, out = SeatManager(n), []
    for op in ops:
        if op[0] == "reserve":
            out.append(m.reserve())
        elif op[0] == "from":
            out.append(m.reserve_from(op[1]))
        else:
            m.unreserve(op[1])
            out.append(None)
    return out


def brute_seats(n, ops):
    free, out = set(range(1, n + 1)), []
    for op in ops:
        if op[0] == "reserve":
            seat = min(free)
            free.remove(seat)
            out.append(seat)
        elif op[0] == "from":
            seat = min((s for s in free if s >= op[1]), default=-1)
            free.discard(seat)
            out.append(seat)
        else:
            free.add(op[1])
            out.append(None)
    return out


def make_seat_ops(rng):
    n = rng.randint(1, 40)
    free, taken, ops = set(range(1, n + 1)), set(), []
    for _ in range(rng.randint(0, 60)):
        r = rng.random()
        if r < 0.4 and free:
            seat = min(free)
            ops.append(("reserve",))
        elif r < 0.7:
            k = rng.randint(1, n + 2)
            seat = min((s for s in free if s >= k), default=None)
            ops.append(("from", k))
        elif taken:
            seat = rng.choice(sorted(taken))
            ops.append(("unreserve", seat))
            taken.remove(seat)
            free.add(seat)
            continue
        else:
            continue
        if seat is not None:
            free.remove(seat)
            taken.add(seat)
    return (n, ops)


check(run_seats, [
    ((5, [("reserve",), ("reserve",), ("unreserve", 1), ("reserve",), ("from", 4), ("from", 4), ("from", 5)]), [1, 2, None, 1, 4, 5, -1]),
    ((1, [("from", 2), ("reserve",)]), [-1, 1]),
], name="SeatManager")
check(run_seats, random_cases(make_seat_ops, brute_seats), name="SeatManager")

# %% [markdown]
# ## 6. 小實驗：遞迴的層數
#
# 我們偷偷把 `veb_successor` 換成一個會數層數的版本（它裡面再呼叫原本的函式），看看宇宙變大時，最深會走幾層。
# u 從 2⁴ 變成 2¹⁶，大了四千倍，層數卻只是從 3 變成 5：每多一層，宇宙的「位數」就多一倍。

# %%
def deepest_call(u, count=300, seed=20):
    rng = random.Random(seed)
    V = VEB(u)
    for v in rng.sample(range(u), min(count, u // 2)):
        veb_insert(V, v)
    original = globals()["veb_successor"]
    depth = best = 0

    def counting(T, x):
        nonlocal depth, best
        depth += 1
        best = max(best, depth)
        try:
            return original(T, x)
        finally:
            depth -= 1

    globals()["veb_successor"] = counting
    try:
        for x in rng.sample(range(u), min(u, 2000)):
            counting(V, x)
    finally:
        globals()["veb_successor"] = original
    return best


try:
    for k in (4, 8, 16):
        print(f"u = 2^{k:<2}（{1 << k:>6,}）：最深 {deepest_call(1 << k)} 層，log₂ log₂ u = {k.bit_length() - 1}")
except NotImplementedError:
    print("✏️ 先完成上面的 veb_insert 和 veb_successor，再回來執行這一格。")

# %% [markdown]
# 層數大約是 log₂ log₂ u（再加一層，因為最後會碰到大小為 2 的小樹）。就算宇宙是 2³² 這麼大，也只要五、六層。
# 代價是空間：上面那棵 u = 2¹⁶ 的樹，光是建立就要準備好幾萬個小物件，不管裡面放了幾個數字。
# 文章最後提到的雜湊表版本與 y-fast trie，就是為了解決這個問題。
#
# ## 接下來
#
# - 這一章的想法很適合搭配 LeetCode 1845（座位預約）這類「整數範圍不大、要找下一個空位」的題目練習。
# - 下一本筆記本是 `ch20-elementary-graph-algorithms.ipynb`：進入第六部，開始在圖上找答案。
