# %% [markdown]
# # 攤銷分析（Amortized Analysis）
#
# 搭配網站文章：[攤銷分析（Amortized Analysis）](https://algorithm.sectools.tw/techniques/amortized-analysis/)
#
# 1. 先數一數：可以一次彈出很多個的堆疊（multipop）
# 2. 自己寫 `increment`：二進位計數器加一，回傳翻了幾個位元
# 3. 自己寫 `DynamicArray`：滿了就加倍、剩四分之一就縮小的動態表格
# 4. 挑戰：用兩個堆疊做出佇列（LeetCode 232 題型）
# 5. 挑戰：還要等幾天才會變暖（LeetCode 739 題型，單調堆疊）

# %% [include] _check.py

# %% [markdown]
# ## 1. 先數一數：multipop 堆疊
#
# 這個堆疊除了 `push` 和 `pop`，還多了一個 `multipop(k)`：一次彈出 k 個（不夠就全部彈出）。
# 單看一次 `multipop`，成本可能高達 n；可是每個元素「被放進去一次，最多只會被拿出來一次」，
# 所以不管操作怎麼排，n 次操作的總成本都不會超過 2n。這就是**聚集分析**（aggregate analysis）。

# %%
def run_stack_ops(ops):
    """執行一串操作，回傳實際成本的總和。push 成本 1；pop 和 multipop 每彈出一個成本 1。"""
    stack, cost = [], 0
    for op in ops:
        if op[0] == "push":
            stack.append(op[1])
            cost += 1
        else:
            k = 1 if op[0] == "pop" else op[1]
            popped = min(k, len(stack))
            del stack[len(stack) - popped:]
            cost += popped
    return cost


rng = random.Random(16)
for trial in range(5):
    ops = []
    for _ in range(1000):
        r = rng.random()
        ops.append(("push", 0) if r < 0.6 else ("pop",) if r < 0.8 else ("multipop", rng.randint(1, 50)))
    print(f"第 {trial + 1} 組：1000 次操作的總成本是 {run_stack_ops(ops)}，不超過 2 × 1000 = 2000")

# %% [markdown]
# ## 2. 二進位計數器
#
# `bits` 是一個只含 0 和 1 的 list，`bits[0]` 是最低位。請寫 `increment(bits)`：直接修改 `bits`，讓它代表的數字加一
# （全部都是 1 的時候就繞回 0），並回傳這次總共翻轉了幾個位元。
#
# 提示：從最低位開始，遇到 1 就翻成 0（進位），直到遇到第一個 0，把它翻成 1 就結束。

# %% site
def increment(bits):
    """把 bits（bits[0] 是最低位）代表的數字加一，回傳翻轉了幾個位元。"""
    ### BEGIN SOLUTION
    i = 0
    while i < len(bits) and bits[i] == 1:
        bits[i] = 0                     # 1 翻成 0，進位到下一位
        i += 1
    if i < len(bits):
        bits[i] = 1                     # 第一個 0 翻成 1，結束
        return i + 1
    return i                            # 全部都是 1：溢位，繞回 0
    ### END SOLUTION

# %%
def increment_report(bits):
    flips = increment(bits)
    return bits, flips


def increment_brute(bits):
    k = len(bits)
    value = sum(b << i for i, b in enumerate(bits))
    after = [((value + 1) % (1 << k)) >> i & 1 for i in range(k)]
    return after, sum(x != y for x, y in zip(bits, after))


check(increment_report, [
    (([0, 0, 0],), ([1, 0, 0], 1)),
    (([1, 1, 0],), ([0, 0, 1], 3)),
    (([1, 1, 1],), ([0, 0, 0], 3)),
    (([0, 1, 1, 0],), ([1, 1, 1, 0], 1)),
    (([1],), ([0], 1)),
], name="increment")
check(increment_report, random_cases(lambda rng: ([rng.randint(0, 1) for _ in range(rng.randint(1, 10))],), increment_brute), name="increment")

# %%
try:
    for n in [10, 100, 1000, 10000]:
        bits = [0] * 20
        total = sum(increment(bits) for _ in range(n))
        print(f"從 0 開始加 {n:>5} 次：一共翻了 {total:>5} 個位元，平均每次 {total / n:.4f} 個（永遠小於 2）")
except NotImplementedError:
    print("✏️ 先完成上面的 increment，再回來執行這一格。")

# %% [markdown]
# ## 3. 動態表格
#
# 請完成 `DynamicArray` 的 `push` 和 `pop`。我們用一個長度等於容量的 list `slots` 模擬「一塊固定大小的記憶體」，
# 並用 `cost` 累計實際成本：放進或拿出一個元素算 1，搬家時每搬一個元素也算 1。
#
# - `push(x)`：如果表格滿了（`num == capacity`），先換一個容量加倍的新表格（容量 0 時換成 1），把舊元素搬過去，再放入 x。
# - `pop()`：拿出最後一個元素並回傳。拿完之後，如果 `capacity > 1` 而且 `num` 只剩容量的四分之一以下（`4 * num <= capacity`），
#   就換一個容量減半的新表格，把剩下的元素搬過去。

# %% site
class DynamicArray:
    def __init__(self):
        self.capacity = 0
        self.slots = []          # 長度永遠等於 capacity，沒用到的位置放 None
        self.num = 0             # 目前裝了幾個元素
        self.cost = 0            # 累計的實際成本

    def _move_to(self, new_capacity):
        """換到一個新容量的表格，把目前的元素搬過去（每搬一個成本 1）。"""
        new_slots = [None] * new_capacity
        for i in range(self.num):
            new_slots[i] = self.slots[i]
        self.cost += self.num
        self.slots, self.capacity = new_slots, new_capacity

    def push(self, x):
        ### BEGIN SOLUTION
        if self.num == self.capacity:                 # 滿了：搬到兩倍大的表格
            self._move_to(max(1, 2 * self.capacity))
        self.slots[self.num] = x
        self.num += 1
        self.cost += 1
        ### END SOLUTION

    def pop(self):
        ### BEGIN SOLUTION
        self.num -= 1
        x = self.slots[self.num]
        self.slots[self.num] = None
        self.cost += 1
        if self.capacity > 1 and 4 * self.num <= self.capacity:   # 只剩四分之一：縮成一半
            self._move_to(self.capacity // 2)
        return x
        ### END SOLUTION

# %%
def table_report(ops):
    """執行一串操作，回傳 (pop 出來的值, 最後的內容, 最後的容量, 總成本)。"""
    t = DynamicArray()
    popped = [t.pop() if op[0] == "pop" else t.push(op[1]) for op in ops]
    return [x for op, x in zip(ops, popped) if op[0] == "pop"], t.slots[:t.num], t.capacity, t.cost


def table_reference(ops):
    """另一種寫法：只記數字，不真的搬東西。"""
    cap, data, cost, out = 0, [], 0, []
    for op in ops:
        if op[0] == "push":
            if len(data) == cap:
                cost += len(data)
                cap = max(1, 2 * cap)
            data.append(op[1])
            cost += 1
        else:
            out.append(data.pop())
            cost += 1
            if cap > 1 and 4 * len(data) <= cap:
                cost += len(data)
                cap //= 2
    return out, data, cap, cost


def make_ops(rng):
    ops, size = [], 0
    for _ in range(rng.randint(0, 60)):
        if size and rng.random() < 0.45:
            ops.append(("pop",))
            size -= 1
        else:
            ops.append(("push", rng.randint(0, 99)))
            size += 1
    return (ops,)


check(table_report, [
    (([],), ([], [], 0, 0)),
    (([("push", 7)],), ([], [7], 1, 1)),
    (([("push", 1), ("push", 2), ("push", 3)],), ([], [1, 2, 3], 4, 6)),
    (([("push", 1), ("push", 2), ("push", 3), ("pop",), ("pop",)],), ([3, 2], [1], 2, 9)),
    (([("push", 5), ("pop",)],), ([5], [], 1, 2)),
], name="DynamicArray")
check(table_report, random_cases(make_ops, table_reference), name="DynamicArray")

# %%
def within_three(ops):
    """不管操作怎麼排，總成本都不會超過 3 × 操作次數。"""
    return table_report(ops)[3] <= 3 * len(ops)


check(within_three, random_cases(make_ops, lambda ops: True), name="總成本 ≤ 3 × 操作次數")

# %% [markdown]
# ## 4. 挑戰：用兩個堆疊做出佇列
#
# 佇列是「先進先出」，堆疊是「後進先出」。只用兩個堆疊（Python 的 list，只能用 `append` 和 `pop()`），
# 做出一個佇列：`push(x)` 放到隊伍最後面，`pop()` 拿出並回傳最前面的元素，`peek()` 只看不拿，`empty()` 回傳是否為空。
# 這是 LeetCode [232. Implement Queue using Stacks](https://leetcode.com/problems/implement-queue-using-stacks/) 的題型。
#
# 提示：新元素都放進 `inbox`；要拿東西時，如果 `outbox` 是空的，就把 `inbox` 整個倒進 `outbox`（順序剛好反過來）。
# 一次倒很多個看起來很貴，但每個元素一輩子最多只會被倒一次，所以每個操作的攤銷成本是 O(1)。
# 請在倒的時候把 `self.moves` 加上倒過去的個數，測試會檢查它不超過 push 的次數。

# %%
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []
        self.moves = 0                     # 一共從 inbox 倒了幾個元素到 outbox

    def push(self, x):
        ### BEGIN SOLUTION
        self.inbox.append(x)
        ### END SOLUTION

    def _refill(self):
        ### BEGIN SOLUTION
        if not self.outbox:                # 只有 outbox 空了才倒，順序才不會亂
            while self.inbox:
                self.outbox.append(self.inbox.pop())
                self.moves += 1
        ### END SOLUTION

    def pop(self):
        self._refill()
        return self.outbox.pop()

    def peek(self):
        self._refill()
        return self.outbox[-1]

    def empty(self):
        return not self.inbox and not self.outbox

# %%
from collections import deque


def queue_report(ops):
    """回傳 (每個 pop/peek/empty 的結果, moves 有沒有超過 push 的次數)。"""
    q, out = TwoStackQueue(), []
    for op in ops:
        if op[0] == "push":
            q.push(op[1])
        else:
            out.append(getattr(q, op[0])())
    pushes = sum(op[0] == "push" for op in ops)
    return out, q.moves <= pushes


def queue_reference(ops):
    d, out = deque(), []
    for op in ops:
        if op[0] == "push":
            d.append(op[1])
        elif op[0] == "pop":
            out.append(d.popleft())
        elif op[0] == "peek":
            out.append(d[0])
        else:
            out.append(not d)
    return out, True


def make_queue_ops(rng):
    ops, size = [], 0
    for _ in range(rng.randint(0, 40)):
        r = rng.random()
        if size and r < 0.35:
            ops.append(("pop",))
            size -= 1
        elif size and r < 0.5:
            ops.append(("peek",))
        elif r < 0.55:
            ops.append(("empty",))
        else:
            ops.append(("push", rng.randint(0, 99)))
            size += 1
    return (ops,)


check(queue_report, [
    (([("empty",)],), ([True], True)),
    (([("push", 1), ("pop",), ("push", 2), ("push", 3), ("pop",), ("peek",), ("empty",)],), ([1, 2, 3, False], True)),
    (([("push", 4), ("push", 8), ("peek",), ("pop",), ("push", 15), ("pop",), ("pop",), ("empty",)],), ([4, 4, 8, 15, True], True)),
], name="TwoStackQueue")
check(queue_report, random_cases(make_queue_ops, queue_reference), name="TwoStackQueue")

# %% [markdown]
# ## 5. 挑戰：還要等幾天才會變暖
#
# 給你每天的氣溫 `temps`，請回傳一個 list：第 i 個數字是「從第 i 天起，還要再等幾天才會遇到更高的氣溫」，等不到就是 0。
# 這是 LeetCode [739. Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) 的題型。
#
# 提示：用一個堆疊記住「還沒等到更暖那天」的日子（由下往上氣溫越來越低）。看到新的一天時，把堆疊頂端比它冷的日子一一彈出，
# 它們的答案就是兩天的距離。一個 while 迴圈看起來可能跑很多次，但每一天最多被放進去一次、拿出來一次，所以總共是 O(n)，這正是聚集分析。

# %%
def days_until_warmer(temps):
    """回傳每一天還要等幾天才會遇到更高的氣溫（等不到就是 0）。"""
    ### BEGIN SOLUTION
    answer = [0] * len(temps)
    waiting = []                                   # 還在等的日子（索引），氣溫由下往上遞減
    for day, t in enumerate(temps):
        while waiting and temps[waiting[-1]] < t:  # 今天比它們暖：它們等到了
            prev = waiting.pop()
            answer[prev] = day - prev
        waiting.append(day)
    return answer
    ### END SOLUTION

# %%
def warmer_brute(temps):
    n = len(temps)
    return [next((j - i for j in range(i + 1, n) if temps[j] > temps[i]), 0) for i in range(n)]


check(days_until_warmer, [
    (([],), []),
    (([25],), [0]),
    (([20, 21, 22],), [1, 1, 0]),
    (([22, 21, 20],), [0, 0, 0]),
    (([18, 16, 17, 16, 19, 18],), [4, 1, 2, 1, 0, 0]),
    (([24, 24, 25],), [2, 1, 0]),
])
check(days_until_warmer, random_cases(lambda rng: ([rng.randint(10, 20) for _ in range(rng.randint(0, 30))],), warmer_brute))

# %%
import time

try:
    temps = [random.randint(0, 40) for _ in range(200000)]
    start = time.perf_counter()
    days_until_warmer(temps)
    print(f"二十萬天的氣溫，只花了 {(time.perf_counter() - start) * 1000:.0f} 毫秒：每一天最多進出堆疊各一次。")
except NotImplementedError:
    print("✏️ 先完成上面的 days_until_warmer，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - 這一章沒有專屬的題解，不過「單調堆疊」與「兩個堆疊做佇列」都是 LeetCode 很常見的題型，很適合用攤銷的眼光重新看一次。
# - 下一本筆記本是 `ch17-augmenting-data-structures.ipynb`：在熟悉的資料結構上多記一點資訊，就能回答更多種問題。
