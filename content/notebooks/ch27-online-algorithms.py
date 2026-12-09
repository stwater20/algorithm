# %% [markdown]
# # 線上演算法（Online Algorithms）
#
# 搭配網站文章：[線上演算法](https://algorithm.sectools.tw/topics/online-algorithms/)
#
# 線上演算法每次只看得到「現在」：資料一筆一筆來，每一筆都要馬上做決定，不能等看完全部再說。
# 我們用「事後才知道答案的最佳做法」（離線最佳，OPT）當作尺，量量看線上策略最多會輸多少。
#
# 1. 租 YouBike 還是買腳踏車：自己寫 `rent_or_buy_cost`，再找出最壞的比值
# 2. 搜尋串列：自己寫 `mtf_cost`（Move-to-Front 的花費）
# 3. 快取：自己寫 `lru_misses` 和 `opt_misses`，OPT 用暴力搜尋對照
# 4. 挑戰：O(1) 的 LRU 快取（LeetCode 146 題型）
# 5. 小實驗：對手可以把 LRU 逼到多慘

# %% [include] _check.py

# %% [markdown]
# ## 1. 租 YouBike 還是買腳踏車
#
# 租一天 YouBike 要 `rent` 元，買一台腳踏車要 `buy` 元。你不知道自己總共會騎幾天：每天早上才知道今天還要不要騎。
#
# 一個策略可以用「打算在第幾天買車」來描述：`buy_day = x` 代表前面 x − 1 天都租車，到了第 x 天（如果那天還要騎）就買車，之後免費。
# `buy_day = None` 代表永遠只租不買。
#
# 請寫出 `rent_or_buy_cost(days, buy_day, rent, buy)`：如果實際上騎了 `days` 天，這個策略總共要花多少錢？
#
# 提示：分成「還沒到買車日就不騎了」和「有騎到買車那一天」兩種情況。

# %% site
def rent_or_buy_cost(days, buy_day, rent, buy):
    """實際騎了 days 天、打算在第 buy_day 天買車（None 代表一直租）時的總花費。"""
    ### BEGIN SOLUTION
    if buy_day is None or days < buy_day:
        return rent * days                  # 還沒到買車日就不騎了：全部都是租金
    return rent * (buy_day - 1) + buy       # 前面 buy_day − 1 天租車，第 buy_day 天買車
    ### END SOLUTION


def offline_best(days, rent, buy):
    """事後諸葛：已經知道會騎 days 天時，最省的花費。"""
    return min(rent * days, buy)

# %%
def _simulate(days, buy_day, rent, buy):
    """最直接的對照：一天一天模擬。"""
    spent, owned = 0, False
    for t in range(1, days + 1):
        if owned:
            continue
        if buy_day is not None and t == buy_day:
            spent += buy
            owned = True
        else:
            spent += rent
    return spent


check(rent_or_buy_cost, [
    ((3, 10, 50, 500), 150),        # 只騎 3 天，還沒到買車日
    ((10, 10, 50, 500), 950),       # 剛好在買車那天之後就不騎了
    ((30, 10, 50, 500), 950),       # 買了之後再騎多久都不用錢
    ((5, 1, 50, 500), 500),         # 第一天就買
    ((7, None, 50, 500), 350),      # 一直租
    ((1, 2, 40, 120), 40),
])
check(rent_or_buy_cost, random_cases(
    lambda rng: (rng.randint(1, 40), rng.choice([None] + list(range(1, 41))), rng.randint(1, 60), rng.randint(1, 900)),
    _simulate,
))

# %% [markdown]
# ### 哪一天買最好？
#
# 一個策略的**競爭比**，是在所有可能的未來裡，「線上花費 ÷ 離線最佳花費」的最大值。
# 下面這格把每一種買車日都試一遍（未來最長看到 60 天），用分數算出精確的最壞比值。
# 你會看到：在第 `buy / rent` 天買車（打平策略）的最壞比值最小，而且小於 2。

# %%
from fractions import Fraction


def worst_ratio(buy_day, rent, buy, max_days=60):
    """在 1 到 max_days 天的所有未來裡，找出最壞的比值，以及是哪一個未來。"""
    worst, when = Fraction(0), 0
    for days in range(1, max_days + 1):
        r = Fraction(rent_or_buy_cost(days, buy_day, rent, buy), offline_best(days, rent, buy))
        if r > worst:
            worst, when = r, days
    return worst, when


try:
    rent, buy = 50, 500
    for x in [1, 3, 5, 8, 9, 10, 11, 12, 15, 20, None]:
        r, when = worst_ratio(x, rent, buy)
        name = "一直租" if x is None else f"第 {x:>2} 天買"
        print(f"{name}：最壞比值 {float(r):.3f}（發生在只騎 {when} 天的時候）")
except NotImplementedError:
    print("✏️ 先完成上面的 rent_or_buy_cost，再回來執行這一格。")

# %% [markdown]
# 「一直租」的最壞比值會隨著 `max_days` 一起變大（試試看把 60 改成 600），所以它根本沒有固定的競爭比。
# 第 10 天買的最壞比值是 (450 + 500) / 500 = 1.9 = 2 − 1/10：這就是網站上說的「打平策略是 2-競爭的」。
#
# ## 2. 搜尋串列：Move-to-Front
#
# 一條串列放著幾個東西，每次有人要找一個東西 `x`，就從最前面開始一格一格往後找：
# 在第 i 個位置（從 1 開始數）找到，就要花 i 的力氣。
#
# **Move-to-Front（MTF）** 的規則是：找到之後，把 `x` 搬到串列的最前面（這裡假設搬移不用錢）。
# 請寫出 `mtf_cost(items, requests)`：從串列 `items` 開始，依序處理 `requests`，回傳總共的搜尋花費。不要修改傳進來的 `items`。

# %% site
def mtf_cost(items, requests):
    """依序處理 requests，找到第 i 個位置花 i，找到後搬到最前面。回傳總花費。"""
    ### BEGIN SOLUTION
    lst = list(items)                    # 複製一份，不改動傳進來的串列
    total = 0
    for x in requests:
        i = lst.index(x)                 # 從頭找，位置 i（從 0 開始）要花 i + 1
        total += i + 1
        lst.insert(0, lst.pop(i))        # 搬到最前面
    return total
    ### END SOLUTION

# %%
def _mtf_by_recency(items, requests):
    """另一種算法：MTF 串列其實就是「依照最近一次被找的時間」排好的順序。
    x 的位置 = 1 + 比 x 更近被找過的東西個數（x 從沒被找過時，再加上原本排在它前面、也還沒被找過的東西）。"""
    last = {}
    total = 0
    for t, x in enumerate(requests):
        if x in last:
            pos = 1 + sum(1 for y, s in last.items() if s > last[x])
        else:
            pos = 1 + len(last) + sum(1 for y in items[:items.index(x)] if y not in last)
        total += pos
        last[x] = t
    return total


check(mtf_cost, [
    ((["A", "B", "C"], []), 0),
    ((["A", "B", "C"], ["A"]), 1),
    ((["A", "B", "C"], ["C", "C", "C"]), 3 + 1 + 1),
    ((["A", "B", "C", "D"], ["D", "C", "D", "C"]), 4 + 4 + 2 + 2),
    ((["A", "B", "C", "D", "E", "F"], ["C", "E", "C", "F", "C", "E"]), 3 + 5 + 2 + 6 + 2 + 3),
])
check(mtf_cost, random_cases(
    lambda rng: (lambda items: (items, [rng.choice(items) for _ in range(rng.randint(0, 25))]))(
        [chr(65 + i) for i in range(rng.randint(1, 8))]),
    _mtf_by_recency,
))

# %% [markdown]
# ### 和其他做法比一比
#
# - **不動（static）**：永遠不調整順序。
# - **Transpose**：找到之後，只和前一個交換。
#
# 對 Transpose 最不利的請求，是輪流找最後兩個東西：它們會一直互相交換，永遠擠在最後面。
# MTF 卻只要第一次付比較多，之後每次都只花 2。

# %%
def access(lst, x, rule):
    """存取一次 x（直接修改 lst），回傳這次的花費。和網站圖解旁的程式碼一樣。"""
    i = 0
    while lst[i] != x:  # 從頭找，找到時花費是 i + 1
        i += 1
    if i == 0:
        return 1  # 已經在最前面，不用移動
    if rule == "mtf":
        lst.insert(0, lst.pop(i))  # MTF：搬到最前面
    else:  # Transpose：和前一個交換
        lst[i - 1], lst[i] = lst[i], lst[i - 1]
    return i + 1


def transpose_cost(items, requests):
    lst = list(items)
    return sum(access(lst, x, "transpose") for x in requests)


def static_cost(items, requests):
    return sum(items.index(x) + 1 for x in requests)


items = [chr(65 + i) for i in range(10)]          # A 到 J
tests = {
    "輪流找最後兩個": ["J", "I"] * 50,
    "隨機": [random.Random(27).choice(items) for _ in range(100)],
    "常常找同一個": (["G"] * 4 + ["B"]) * 20,
}
try:
    for label, reqs in tests.items():
        print(f"{label:<8} MTF {mtf_cost(items, reqs):>4}　Transpose {transpose_cost(items, reqs):>4}　不動 {static_cost(items, reqs):>4}")
except NotImplementedError:
    print("✏️ 先完成上面的 mtf_cost，再回來執行這一格。")

# %% [markdown]
# ## 3. 快取：LRU 和 OPT
#
# 快取一次最多放 `k` 頁。每個請求要用一頁：如果它已經在快取裡，叫做**命中**；不在的話叫做**沒命中**（miss），
# 要把它搬進來，快取滿了就得先踢掉一頁。我們只數沒命中的次數。
#
# - **LRU**（Least Recently Used）：踢掉「最久沒被用過」的那一頁。
# - **OPT**（furthest in future）：偷看未來，踢掉「下一次被用到的時間最晚」的那一頁；之後不會再用到的頁，最適合踢掉。
#
# 下面先送你 FIFO 當作參考。請寫出 `lru_misses(requests, k)` 和 `opt_misses(requests, k)`。

# %%
def fifo_misses(requests, k):
    """FIFO：踢掉最早搬進來的那一頁。"""
    cache, order, misses = set(), [], 0
    for p in requests:
        if p in cache:
            continue
        misses += 1
        if len(cache) == k:
            cache.remove(order.pop(0))
        cache.add(p)
        order.append(p)
    return misses

# %% [markdown]
# 網站圖解旁邊的程式碼，把三種策略寫成同一個骨架 `count_misses`：差別只在 `pick_victim` 怎麼挑要踢掉的那一頁。
# 這裡的 `cache` 依照搬進來的先後排好，所以 FIFO 只要挑最前面那一頁；OPT 的 `opt_victim` 則偷看了未來的請求。

# %%
def count_misses(requests, k, pick_victim):
    cache, misses = [], 0
    for t, p in enumerate(requests):
        if p in cache:
            continue  # 命中：什麼都不用做
        misses += 1  # 沒命中：要把 p 搬進來
        if len(cache) == k:  # 快取滿了，先踢掉一頁
            cache.remove(pick_victim(cache, requests, t))
        cache.append(p)  # 放進快取
    return misses


def lru_victim(cache, requests, t):
    last = {q: max(s for s in range(t) if requests[s] == q) for q in cache}
    return min(cache, key=last.get)


def fifo_victim(cache, requests, t):
    return cache[0]


def opt_victim(cache, requests, t):
    def next_use(q):
        for s in range(t + 1, len(requests)):
            if requests[s] == q:
                return s
        return len(requests)  # 之後再也不會用到：當成最晚
    return max(cache, key=next_use)


reqs = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
for pick in (lru_victim, fifo_victim, opt_victim):
    print(f"{pick.__name__:<12} 沒命中 {count_misses(reqs, 3, pick)} 次")
print("FIFO 的另一種寫法也得到", fifo_misses(reqs, 3), "次")

# %% [markdown]
# 現在輪到你：不用骨架，直接寫出 LRU 和 OPT 的沒命中次數。

# %% site
def lru_misses(requests, k):
    """LRU：沒命中又滿了的時候，踢掉最久沒被用過的那一頁。回傳沒命中的次數。"""
    ### BEGIN SOLUTION
    last_used = {}                       # 快取裡的每一頁 → 最近一次被用到的時間
    misses = 0
    for t, p in enumerate(requests):
        if p not in last_used:
            misses += 1
            if len(last_used) == k:
                victim = min(last_used, key=last_used.get)
                del last_used[victim]
        last_used[p] = t                 # 命中或剛搬進來，都更新成「剛剛用過」
    return misses
    ### END SOLUTION


def opt_misses(requests, k):
    """OPT：沒命中又滿了的時候，踢掉下一次被用到的時間最晚的那一頁。回傳沒命中的次數。"""
    ### BEGIN SOLUTION
    cache, misses = set(), 0
    for t, p in enumerate(requests):
        if p in cache:
            continue
        misses += 1
        if len(cache) == k:
            def next_use(q):
                for s in range(t + 1, len(requests)):
                    if requests[s] == q:
                        return s
                return float("inf")      # 之後再也不會用到
            cache.remove(max(cache, key=next_use))
        cache.add(p)
    return misses
    ### END SOLUTION

# %%
def _lru_reference(requests, k):
    """對照用：用一個「由舊到新」排好的 list 模擬 LRU。"""
    order, misses = [], 0
    for p in requests:
        if p in order:
            order.remove(p)
        else:
            misses += 1
            if len(order) == k:
                order.pop(0)
        order.append(p)
    return misses


def _opt_brute(requests, k):
    """對照用：把「每次沒命中時踢掉哪一頁」的所有選擇都試過一遍，取最少的沒命中次數。"""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def best(i, cache):
        if i == len(requests):
            return 0
        p = requests[i]
        if p in cache:
            return best(i + 1, cache)
        if len(cache) < k:
            return 1 + best(i + 1, cache | {p})
        return 1 + min(best(i + 1, (cache - {q}) | {p}) for q in cache)

    return best(0, frozenset())


def _make_paging_case(rng):
    pages = rng.randint(2, 6)
    return ([rng.randint(1, pages) for _ in range(rng.randint(0, 12))], rng.randint(1, 4))


check(lru_misses, [
    (([], 3), 0),
    (([1, 1, 1], 1), 1),
    (([1, 2, 3, 1, 2, 3], 3), 3),
    (([1, 2, 3, 4, 1, 2, 3, 4], 3), 8),            # 輪流用 k + 1 頁：每一次都沒命中
    (([1, 2, 1, 3, 1, 4], 2), 4),
    (([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3), 10),
])
check(lru_misses, random_cases(_make_paging_case, _lru_reference))
check(opt_misses, [
    (([], 2), 0),
    (([1, 2, 3, 1, 2, 3], 3), 3),
    (([1, 2, 3, 4, 1, 2, 3, 4], 3), 5),
    (([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3), 7),
    (([1, 2, 1, 3, 1, 4], 2), 4),
])
check(opt_misses, random_cases(_make_paging_case, _opt_brute))
check(lru_misses, random_cases(_make_paging_case, lambda r, k: count_misses(r, k, lru_victim), seed=146), name="lru_misses（和骨架版對照）")
check(opt_misses, random_cases(_make_paging_case, lambda r, k: count_misses(r, k, opt_victim), seed=146), name="opt_misses（和骨架版對照）")

# %% [markdown]
# OPT 和暴力搜尋的答案每一次都一樣：「踢掉最晚才會再用到的那一頁」真的就是最好的選擇。
# 網站上用「交換論證」說明了為什麼。
#
# ## 4. 挑戰：O(1) 的 LRU 快取
#
# 實務上的 LRU 快取，要能在 O(1) 時間裡完成兩件事：
#
# - `get(key)`：如果 key 在快取裡，回傳它的值，並把它標記成「剛剛用過」；不在就回傳 −1。
# - `put(key, value)`：放入或更新一筆資料，也標記成「剛剛用過」；如果因此超過容量，就踢掉最久沒用過的那一筆。
#
# 這正是 LeetCode [146. LRU Cache](https://leetcode.com/problems/lru-cache/) 的題型。
# 做法是「雜湊表＋雙向鏈結串列」：雜湊表用 key 直接找到鏈結串列裡的節點；
# 鏈結串列從舊排到新，最舊的在最前面，搬動一個節點只要改幾個指標。
#
# 提示：在串列頭尾各放一個不存資料的「哨兵」節點，插入和移除時就不用特別處理邊界。
# （Python 的 `collections.OrderedDict` 也能做到，但請先試著自己把指標接起來。）

# %%
class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        ### BEGIN SOLUTION
        self.capacity = capacity
        self.table = {}                              # key → 節點
        self.head, self.tail = _Node(), _Node()      # 哨兵：head 後面是最舊的，tail 前面是最新的
        self.head.next, self.tail.prev = self.tail, self.head
        ### END SOLUTION

    def _unlink(self, node):
        ### BEGIN SOLUTION
        node.prev.next, node.next.prev = node.next, node.prev
        ### END SOLUTION

    def _append(self, node):
        """把節點接到最新的位置（tail 的前面）。"""
        ### BEGIN SOLUTION
        last = self.tail.prev
        last.next, node.prev = node, last
        node.next, self.tail.prev = self.tail, node
        ### END SOLUTION

    def get(self, key):
        ### BEGIN SOLUTION
        node = self.table.get(key)
        if node is None:
            return -1
        self._unlink(node)                           # 剛剛用過：搬到最新的位置
        self._append(node)
        return node.value
        ### END SOLUTION

    def put(self, key, value):
        ### BEGIN SOLUTION
        node = self.table.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
        else:
            node = _Node(key, value)
            self.table[key] = node
        self._append(node)
        if len(self.table) > self.capacity:
            oldest = self.head.next                  # 最久沒用過的那一筆
            self._unlink(oldest)
            del self.table[oldest.key]
        ### END SOLUTION

# %%
def run_cache(capacity, ops):
    """依序執行 ops（("put", key, value) 或 ("get", key)），回傳每一次 get 的結果。"""
    cache, out = LRUCache(capacity), []
    for op in ops:
        if op[0] == "put":
            cache.put(op[1], op[2])
        else:
            out.append(cache.get(op[1]))
    return out


def _cache_reference(capacity, ops):
    """對照用：用一個「由舊到新」的 list 存 (key, value)，每次都從頭找，慢但直接。"""
    items, out = [], []
    for op in ops:
        found = [kv for kv in items if kv[0] == op[1]]
        if found:
            items.remove(found[0])
        if op[0] == "put":
            items.append((op[1], op[2]))
            if len(items) > capacity:
                items.pop(0)
        else:
            if found:
                items.append(found[0])
            out.append(found[0][1] if found else -1)
    return out


def _make_cache_case(rng):
    ops = []
    for _ in range(rng.randint(1, 30)):
        key = rng.randint(1, 6)
        ops.append(("put", key, rng.randint(0, 99)) if rng.random() < 0.5 else ("get", key))
    return (rng.randint(1, 4), ops)


check(run_cache, [
    ((1, [("get", 1)]), [-1]),
    ((1, [("put", 1, 10), ("get", 1), ("put", 2, 20), ("get", 1), ("get", 2)]), [10, -1, 20]),
    ((2, [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2), ("get", 1), ("get", 3)]), [1, -1, 1, 3]),
    ((2, [("put", 1, 1), ("put", 1, 5), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2)]), [5, -1]),
], name="LRUCache")
check(run_cache, random_cases(_make_cache_case, _cache_reference), name="LRUCache")

# %% [markdown]
# ## 5. 小實驗：對手可以把 LRU 逼到多慘
#
# 確定性的線上策略有一個弱點：它的下一步是可以預測的。如果請求只在 k + 1 頁之間輪流，
# 每次都要「剛剛被踢掉的那一頁」，LRU 就會一次也沒命中；OPT 卻大約每 k 個請求才沒命中一次。
# 這就是「確定性的策略，競爭比不可能比 k 更好」的直覺。
#
# 另外也試試「有區域性」的請求（最近用過的頁很可能馬上又要用）：這時 LRU 通常表現得很好，這也是它在實務上這麼受歡迎的原因。

# %%
def local_requests(n, pages, rng):
    reqs = []
    for _ in range(n):
        if reqs and rng.random() < 0.6:
            reqs.append(reqs[-rng.randint(1, min(3, len(reqs)))])     # 重複最近用過的頁
        else:
            reqs.append(rng.randint(1, pages))
    return reqs


rng = random.Random(2027)
try:
    for k in [2, 4, 8]:
        cyclic = [t % (k + 1) for t in range(240)]
        local = local_requests(240, 3 * k, rng)
        uniform = [rng.randint(1, 2 * k) for _ in range(240)]
        rows = []
        for label, reqs in [("輪流 k+1 頁", cyclic), ("有區域性", local), ("完全隨機", uniform)]:
            lru, fifo, opt = lru_misses(reqs, k), fifo_misses(reqs, k), opt_misses(reqs, k)
            rows.append(f"  {label:<8} LRU {lru:>3}　FIFO {fifo:>3}　OPT {opt:>3}　LRU / OPT ≈ {lru / max(opt, 1):.2f}")
        print(f"k = {k}")
        print("\n".join(rows))
except NotImplementedError:
    print("✏️ 先完成上面的 lru_misses 和 opt_misses，再回來執行這一格。")

# %% [markdown]
# 「輪流 k + 1 頁」這一列裡，LRU 每一次都沒命中，LRU / OPT 的比值隨著 k 一起變大；請求越長，這個比值就越接近 k。對手確實可以把確定性的策略逼到最壞的保證附近。
# 但在有區域性的請求裡，LRU 和 OPT 的差距小很多。競爭比是「最壞情況」的保證，真實世界通常溫和得多。
#
# ## 接下來
#
# - LeetCode：[146. LRU Cache](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0146_lru_cache.py)
# - 下一本筆記本是 `ch28-matrix-operations.ipynb`：解線性方程組、LU 分解與矩陣的反矩陣。
