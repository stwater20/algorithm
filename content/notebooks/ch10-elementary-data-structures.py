# %% [markdown]
# # 基本資料結構：陣列、堆疊、佇列與鏈結串列
#
# 搭配網站文章：[基本資料結構](https://algorithm.sectools.tw/data-structures/elementary/)
#
# 1. 矩陣在記憶體裡怎麼排：列優先的位置公式
# 2. 堆疊：先看一個完整的範例
# 3. 練習：用環狀陣列寫一個佇列 `CircularQueue`
# 4. 練習：有哨兵的雙向鏈結串列 `DoublyLinkedList`
# 5. 練習：左孩子右兄弟（把孩子數量不固定的樹，改成每個節點兩個指標）
# 6. 挑戰：火車調度（CPE 經典題 UVa 514 的題型）
# 7. 小實驗：為什麼不要用 `list.pop(0)` 當佇列

# %% [include] _check.py

# %% [markdown]
# ## 1. 矩陣在記憶體裡怎麼排
#
# 記憶體只是一長排連續的格子。一個 `rows × cols` 的矩陣要放進去，最常見的做法是**列優先（row-major）**：
# 先放第 0 列（從左到右），再放第 1 列……所以 `A[r][c]` 會放在第 `r * cols + c` 格。
# 反過來的**行優先（column-major）**則是一行一行放，位置是 `c * rows + r`。

# %%
def row_major_index(r, c, rows, cols):
    return r * cols + c


def col_major_index(r, c, rows, cols):
    return c * rows + r


A = [[11, 12, 13, 14],
     [21, 22, 23, 24],
     [31, 32, 33, 34]]
rows, cols = len(A), len(A[0])
flat_row = [A[r][c] for r in range(rows) for c in range(cols)]
flat_col = [A[r][c] for c in range(cols) for r in range(rows)]
print("列優先攤平：", flat_row)
print("行優先攤平：", flat_col)
for r, c in [(0, 0), (1, 2), (2, 1)]:
    k1, k2 = row_major_index(r, c, rows, cols), col_major_index(r, c, rows, cols)
    print(f"A[{r}][{c}] = {A[r][c]}：列優先在第 {k1} 格（{flat_row[k1]}），行優先在第 {k2} 格（{flat_col[k2]}）")

# %% [markdown]
# 不管矩陣有多大，算位置都只要一次乘法和一次加法，所以讀取任何一格都是 O(1)。
#
# ## 2. 堆疊：先看一個完整的範例
#
# 堆疊（stack）是「後進先出（LIFO）」：最後放進去的，最先拿出來。
# 下面用一個固定大小的陣列來實作，`top` 是最上面那個元素的位置，空的時候是 −1。
# 這一節的程式碼已經寫好了，先讀一讀、跑一跑，等一下的佇列會用一樣的風格。

# %%
class ArrayStack:
    """用固定大小的陣列實作的堆疊。"""

    def __init__(self, capacity):
        self.data = [None] * capacity
        self.top = -1                        # 最上面那個元素的位置；−1 代表空的

    def push(self, x):
        if self.top == len(self.data) - 1:
            raise OverflowError("堆疊滿了（上溢）")
        self.top += 1
        self.data[self.top] = x

    def pop(self):
        if self.top == -1:
            raise IndexError("堆疊是空的（下溢）")
        self.top -= 1
        return self.data[self.top + 1]

    def __len__(self):
        return self.top + 1


s = ArrayStack(3)
for x in [4, 9, 2]:
    s.push(x)
print("依序放進 4、9、2，拿出來的順序是：", [s.pop(), s.pop(), s.pop()])
try:
    s.pop()
except IndexError as error:
    print("再拿一次：", error)

# %% [markdown]
# 在 Python 裡，平常直接用 `list` 的 `append` 和 `pop()` 當堆疊就好，兩個都是（攤銷）O(1)。
#
# ## 3. 練習：用環狀陣列寫一個佇列
#
# 佇列（queue）是「先進先出（FIFO）」。用陣列實作時，`head` 指著最前面的元素、`tail` 指著下一個空位、`size` 記錄有幾個元素。
# 兩個指標走到陣列尾端時，用 `% capacity` 繞回第 0 格，所以不需要搬動任何元素。
#
# - `enqueue(x)`：滿了就 `raise OverflowError`；否則放進 `tail`，`tail` 往前一格，`size` 加一。
# - `dequeue()`：空的就 `raise IndexError`；否則拿出 `head` 的元素，`head` 往前一格，`size` 減一。

# %% site
class CircularQueue:
    """用固定大小的環狀陣列實作的佇列。"""

    def __init__(self, capacity):
        self.data = [None] * capacity
        self.head = 0                        # 最前面的元素在哪一格
        self.tail = 0                        # 下一個新元素要放在哪一格
        self.size = 0                        # 目前有幾個元素

    def enqueue(self, x):
        """把 x 排到最後面；滿了就丟出 OverflowError。"""
        ### BEGIN SOLUTION
        if self.size == len(self.data):
            raise OverflowError("佇列滿了（上溢）")
        self.data[self.tail] = x
        self.tail = (self.tail + 1) % len(self.data)   # 走到尾端就繞回 0
        self.size += 1
        ### END SOLUTION

    def dequeue(self):
        """拿出並回傳最前面的元素；空的就丟出 IndexError。"""
        ### BEGIN SOLUTION
        if self.size == 0:
            raise IndexError("佇列是空的（下溢）")
        x = self.data[self.head]
        self.data[self.head] = None          # 不是必要的，但可以讓舊值早點被回收
        self.head = (self.head + 1) % len(self.data)
        self.size -= 1
        return x
        ### END SOLUTION

    def __len__(self):
        return self.size

# %%
from collections import deque


def run_queue(capacity, ops):
    """依序執行 ops，記錄每個操作的結果；最後再附上佇列裡剩下幾個元素。"""
    q = CircularQueue(capacity)
    out = []
    for op in ops:
        if op[0] == "enq":
            try:
                q.enqueue(op[1])
                out.append("ok")
            except OverflowError:
                out.append("overflow")
        else:
            try:
                out.append(q.dequeue())
            except IndexError:
                out.append("underflow")
    out.append(len(q))
    return out


def run_queue_brute(capacity, ops):
    """對照組：用 Python 的 deque，自己檢查容量。"""
    q, out = deque(), []
    for op in ops:
        if op[0] == "enq":
            if len(q) == capacity:
                out.append("overflow")
            else:
                q.append(op[1])
                out.append("ok")
        else:
            out.append(q.popleft() if q else "underflow")
    out.append(len(q))
    return out


def make_queue_case(rng):
    ops = [("enq", rng.randint(0, 99)) if rng.random() < 0.55 else ("deq",) for _ in range(rng.randint(0, 40))]
    return (rng.randint(1, 6), ops)


check(run_queue, [
    ((3, [("enq", 1), ("enq", 2), ("deq",), ("enq", 3), ("enq", 4), ("deq",), ("deq",), ("deq",)]), ["ok", "ok", 1, "ok", "ok", 2, 3, 4, 0]),
    ((2, [("deq",)]), ["underflow", 0]),
    ((2, [("enq", 5), ("enq", 6), ("enq", 7)]), ["ok", "ok", "overflow", 2]),
    ((1, [("enq", 8), ("deq",), ("enq", 9), ("deq",), ("deq",)]), ["ok", 8, "ok", 9, "underflow", 0]),
], name="CircularQueue")
check(run_queue, random_cases(make_queue_case, run_queue_brute), name="CircularQueue")

# %% [markdown]
# ## 4. 練習：有哨兵的雙向鏈結串列
#
# 每個節點有 `key`、`prev`、`next` 三個欄位。串列裡永遠有一個不放資料的**哨兵（sentinel）** `self.nil`：
# 它的 `next` 是第一個節點、`prev` 是最後一個節點；串列是空的時候，兩個都指向自己。
# 有了哨兵，插入和刪除都不需要特別處理「串列是空的」或「刪的是第一個」這種邊界情況。
#
# 請完成三個方法：
#
# - `insert_after(p, key)`：在節點 `p` 後面接上一個新節點，回傳新節點。只要改 4 個指標。
# - `search(key)`：從 `nil.next` 開始往後找，回傳第一個 key 相同的節點；找不到就回傳 `self.nil`。
# - `delete(x)`：把節點 `x` 從串列裡拿掉。只要改 2 個指標。

# %% site
class Node:
    def __init__(self, key):
        self.key = key
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """有哨兵的雙向鏈結串列。"""

    def __init__(self):
        self.nil = Node(None)                # 哨兵：不放資料，永遠都在
        self.nil.next = self.nil
        self.nil.prev = self.nil

    def insert_after(self, p, key):
        """在節點 p 的後面接上一個新節點，回傳新節點。"""
        ### BEGIN SOLUTION
        x = Node(key)
        x.next = p.next                      # 先讓新節點認識前後鄰居
        x.prev = p
        p.next.prev = x                      # 再讓鄰居們改指向新節點
        p.next = x
        return x
        ### END SOLUTION

    def search(self, key):
        """回傳第一個 key 相同的節點；找不到就回傳哨兵 self.nil。"""
        ### BEGIN SOLUTION
        x = self.nil.next
        while x is not self.nil and x.key != key:
            x = x.next
        return x
        ### END SOLUTION

    def delete(self, x):
        """把節點 x（不是哨兵）從串列裡拿掉。"""
        ### BEGIN SOLUTION
        x.prev.next = x.next
        x.next.prev = x.prev
        ### END SOLUTION

    def push_front(self, key):
        return self.insert_after(self.nil, key)

    def push_back(self, key):
        return self.insert_after(self.nil.prev, key)

    def to_list(self):
        out, x = [], self.nil.next
        while x is not self.nil:
            out.append(x.key)
            x = x.next
        return out

    def to_list_backward(self):
        out, x = [], self.nil.prev
        while x is not self.nil:
            out.append(x.key)
            x = x.prev
        return out

# %%
def run_list(ops):
    """依序執行 ops。回傳 (每個操作的結果, 從前往後讀, 從後往前讀再反過來)。"""
    lst, results = DoublyLinkedList(), []
    for op, key in ops:
        if op == "front":
            lst.push_front(key)
        elif op == "back":
            lst.push_back(key)
        elif op == "find":
            results.append(lst.search(key) is not lst.nil)
        else:  # "del"：找到就刪掉，回傳有沒有刪到
            x = lst.search(key)
            if x is not lst.nil:
                lst.delete(x)
            results.append(x is not lst.nil)
    return results, lst.to_list(), lst.to_list_backward()[::-1]


def run_list_brute(ops):
    """對照組：用 Python 的 list。"""
    a, results = [], []
    for op, key in ops:
        if op == "front":
            a.insert(0, key)
        elif op == "back":
            a.append(key)
        elif op == "find":
            results.append(key in a)
        else:
            results.append(key in a)
            if key in a:
                a.remove(key)                # 刪掉第一個出現的
    return results, a, list(a)


def make_list_case(rng):
    return ([(rng.choice(["front", "back", "back", "find", "del"]), rng.randint(0, 6)) for _ in range(rng.randint(0, 30))],)


check(run_list, [
    (([],), ([], [], [])),
    (([("front", 1), ("front", 2), ("back", 3)],), ([], [2, 1, 3], [2, 1, 3])),
    (([("back", 5), ("del", 5), ("find", 5)],), ([True, False], [], [])),
    (([("back", 1), ("back", 2), ("back", 1), ("del", 1), ("find", 1)],), ([True, True], [2, 1], [2, 1])),
    (([("del", 9), ("front", 9)],), ([False], [9], [9])),
], name="DoublyLinkedList")
check(run_list, random_cases(make_list_case, run_list_brute), name="DoublyLinkedList")

# %% [markdown]
# ## 5. 練習：左孩子右兄弟
#
# 一般的有根樹，每個節點的孩子數量都不一樣。**左孩子右兄弟（left-child, right-sibling）**表示法讓每個節點只用兩個指標：
# `left[u]` 指向 u 的第一個孩子，`right[u]` 指向 u 的下一個兄弟（沒有就是 `None`）。
#
# 這裡的樹用 `children` 字典表示：`children[u]` 是 u 的孩子清單（由左到右）；葉子可能不在字典裡，也可能對應到空清單。
#
# - (a) `to_lcrs(children, root)`：回傳 `(left, right)` 兩個字典，樹裡**每一個**節點都要有一筆（沒有的就是 `None`）。
# - (b) `height_lcrs(root, left, right)`：只用 `left`、`right`，算出原本那棵樹的高度（只有樹根時高度是 0）。
#
# 提示：u 的孩子們，就是「先走一次 `left`，再沿著 `right` 一直走」會經過的節點。

# %%
def to_lcrs(children, root):
    """把孩子清單轉成左孩子右兄弟，回傳 (left, right)。"""
    ### BEGIN SOLUTION
    left, right = {}, {}
    stack = [root]
    right[root] = None                       # 樹根沒有兄弟
    while stack:
        u = stack.pop()
        kids = children.get(u, [])
        left[u] = kids[0] if kids else None
        for i, c in enumerate(kids):
            right[c] = kids[i + 1] if i + 1 < len(kids) else None
            stack.append(c)
    return left, right
    ### END SOLUTION


def height_lcrs(root, left, right):
    """只用 left、right，算出原本那棵有根樹的高度。"""
    ### BEGIN SOLUTION
    best = 0
    stack = [(root, 0)]
    while stack:
        u, d = stack.pop()
        best = max(best, d)
        c = left[u]
        while c is not None:                 # 走過 u 的每一個孩子
            stack.append((c, d + 1))
            c = right[c]
    return best
    ### END SOLUTION

# %%
def children_from_lcrs(root, left, right):
    """把 (left, right) 還原成孩子清單，用來檢查 to_lcrs。"""
    out = {}
    stack = [root]
    while stack:
        u = stack.pop()
        kids, c = [], left[u]
        while c is not None:
            kids.append(c)
            c = right[c]
        out[u] = kids
        stack.extend(kids)
    return out


def lcrs_round_trip(children, root):
    left, right = to_lcrs(children, root)
    nodes = {root} | {c for kids in children.values() for c in kids}
    return set(left) == nodes and set(right) == nodes and children_from_lcrs(root, left, right) == {u: children.get(u, []) for u in nodes}


def height_brute(children, root):
    kids = children.get(root, [])
    return 0 if not kids else 1 + max(height_brute(children, c) for c in kids)


def random_tree(rng):
    n = rng.randint(1, 15)
    children = {0: []}
    for v in range(1, n):
        p = rng.randrange(v)
        children.setdefault(p, []).append(v)
        children[v] = []
    return children, 0


sample = {"A": ["B", "C", "D"], "B": ["E", "F"], "D": ["G", "H", "I"]}
check(lcrs_round_trip, [((sample, "A"), True), (({}, "R"), True), (({"R": ["S"], "S": ["T"]}, "R"), True)], name="to_lcrs")
check(lcrs_round_trip, random_cases(random_tree, lambda c, r: True), name="to_lcrs")


def height_via_lcrs(children, root):
    return height_lcrs(root, *to_lcrs(children, root))


check(height_via_lcrs, [((sample, "A"), 2), (({}, "R"), 0), (({"R": ["S"], "S": ["T"]}, "R"), 2)], name="height_lcrs")
check(height_via_lcrs, random_cases(random_tree, height_brute), name="height_lcrs")

# %% [markdown]
# ## 6. 挑戰：火車調度（UVa 514 題型）
#
# CPE 很常見的經典題 [UVa 514 Rails](https://onlinejudge.org/external/5/514.pdf)，用我們自己的話說：
# 車廂依照 1, 2, …, n 的順序從東邊開進一個「只有一個出入口」的轉運站，再從同一個出入口往西邊開走。
# 站裡的車廂就像一疊盤子，只能先把最後進來的開出去。給你一個想要的出站順序 `order`，問辦不辦得到。
#
# 想一想：轉運站其實就是一個堆疊。依序考慮 `order` 裡的每一節車廂：還沒進站的車廂先一節一節推進去，
# 直到想要的那一節出現在最上面；如果它已經被壓在下面了，就做不到。

# %%
def can_arrange(order):
    """order 是 1..n 的一種排列。回傳能不能用一個堆疊排出這個出站順序。"""
    ### BEGIN SOLUTION
    station = []                             # 轉運站：一個堆疊
    nxt = 1                                  # 下一節還沒進站的車廂
    for want in order:
        while nxt <= want:                   # 想要的車廂還沒進站：把前面的車廂都推進去
            station.append(nxt)
            nxt += 1
        if station[-1] != want:              # 想要的車廂被壓在下面，拿不出來
            return False
        station.pop()
    return True
    ### END SOLUTION

# %%
def reachable_orders(n):
    """對照組：把所有「推進去／開出去」的做法都試一遍，收集所有做得到的出站順序。"""
    found = set()

    def go(nxt, station, out):
        if len(out) == n:
            found.add(tuple(out))
            return
        if nxt <= n:
            go(nxt + 1, station + [nxt], out)
        if station:
            go(nxt, station[:-1], out + [station[-1]])

    go(1, [], [])
    return found


_reachable = {n: reachable_orders(n) for n in range(1, 8)}


def make_rails_case(rng):
    n = rng.randint(1, 7)
    order = list(range(1, n + 1))
    rng.shuffle(order)
    return (order,)


check(can_arrange, [
    (([1, 2, 3, 4, 5],), True),
    (([5, 4, 3, 2, 1],), True),
    (([5, 4, 1, 2, 3],), False),
    (([3, 1, 2],), False),
    (([2, 1, 3],), True),
    (([1],), True),
])
check(can_arrange, random_cases(make_rails_case, lambda order: tuple(order) in _reachable[len(order)]))

# %% [markdown]
# 有趣的小知識：長度 n 的排列裡，能用一個堆疊排出來的有幾種？跑跑看下面這一格，看看這串數字你認不認得。

# %%
print([len(_reachable[n]) for n in range(1, 8)])

# %% [markdown]
# 1, 2, 5, 14, 42, 132, 429……這是卡特蘭數（Catalan numbers），它也數得出「n 對括號有幾種合法的配對方式」。
# 堆疊的「推進去」和「拿出來」，剛好就像左括號和右括號。
#
# ## 7. 小實驗：為什麼不要用 `list.pop(0)` 當佇列
#
# `list.pop(0)` 拿掉第一個元素之後，後面所有元素都要往前挪一格，是 O(n)；`deque.popleft()` 是 O(1)。
# 你自己寫的 `CircularQueue` 也是 O(1)。

# %%
import time


def drain(make, pop_front, n):
    q = make(range(n))
    start = time.perf_counter()
    for _ in range(n):
        pop_front(q)
    return (time.perf_counter() - start) * 1000


for n in [10000, 40000]:
    t_list = drain(list, lambda q: q.pop(0), n)
    t_deque = drain(deque, lambda q: q.popleft(), n)
    print(f"n = {n:>6,}：list.pop(0) 花了 {t_list:7.1f} 毫秒；deque.popleft() 花了 {t_deque:5.1f} 毫秒")

try:
    q = CircularQueue(40000)
    for x in range(40000):
        q.enqueue(x)
    start = time.perf_counter()
    while len(q):
        q.dequeue()
    print(f"你的 CircularQueue 拿出 40,000 個元素花了 {(time.perf_counter() - start) * 1000:.1f} 毫秒")
except NotImplementedError:
    print("✏️ 先完成上面的 CircularQueue，再回來執行這一格。")

# %% [markdown]
# n 變成 4 倍時，`list.pop(0)` 的時間會變成好幾個 4 倍（理論上是 16 倍，這就是 O(n²) 的味道），`deque` 只是變成 4 倍左右（O(n)）。
#
# ## 接下來
#
# - CPE 題目：[UVa 514 Rails 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva514_rails.py)
# - LeetCode：[20. Valid Parentheses](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0020_valid_parentheses.py)、[232. Implement Queue using Stacks](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0232_implement_queue_using_stacks.py)
# - 下一本筆記本是 `ch11-hash-tables.ipynb`：不用一個一個找，也能在平均 O(1) 的時間裡找到東西。
