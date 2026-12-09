# %% [markdown]
# # 雜湊表（Hash Tables）
#
# 搭配網站文章：[雜湊表](https://algorithm.sectools.tw/data-structures/hash-tables/)
#
# 1. 直接定址表：鍵的範圍很小時，最簡單的做法
# 2. 雜湊函數：除法、乘法，以及為什麼 m 要挑過
# 3. 練習：鏈結法的雜湊集合 `ChainedHashSet`（會自動擴大）
# 4. 練習：開放定址法的雜湊集合 `OpenAddressSet`（線性探查、雙重雜湊、墓碑）
# 5. 小實驗：負載因子越高，要探查幾格？
# 6. 挑戰：兩數之和（LeetCode 1 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 直接定址表
#
# 如果鍵都是 0 到 U − 1 之間的整數，而且 U 不大，最直接的做法是開一個長度 U 的陣列，鍵 k 就放在第 k 格。
# 插入、搜尋、刪除都只要一步。問題是：U 很大（例如所有可能的身分證字號）而實際的鍵很少時，這個陣列會大到放不下，而且幾乎全是空的。

# %%
class DirectAddressTable:
    def __init__(self, universe):
        self.slots = [None] * universe

    def insert(self, key, value):
        self.slots[key] = value

    def search(self, key):
        return self.slots[key]

    def delete(self, key):
        self.slots[key] = None


seats = DirectAddressTable(50)               # 座號 0～49
seats.insert(7, "小安")
seats.insert(23, "小芸")
print("7 號是", seats.search(7), "；23 號是", seats.search(23), "；8 號是", seats.search(8))
print("開了", len(seats.slots), "格，真正用到的只有 2 格")

# %% [markdown]
# ## 2. 雜湊函數
#
# 雜湊函數 h 把很大的鍵空間，壓縮成 0 到 m − 1 的槽號。兩種經典的做法：
#
# - **除法**：h(k) = k mod m。m 最好挑一個和資料的規律沒有關係的數（常見的建議是質數），不要挑 10 或 2 的次方。
# - **乘法**：h(k) = ⌊m · (k·A 的小數部分)⌋，A 是 0 和 1 之間的常數，常用 (√5 − 1)/2 ≈ 0.618。它對 m 比較不挑剔。
#
# 下面的鍵全都是 10 的倍數（例如價格、分數常常長這樣），看看它們落在哪些槽。

# %%
import math

A_GOLD = (math.sqrt(5) - 1) / 2


def h_div(k, m):
    return k % m


def h_mul(k, m, a=A_GOLD):
    return int(m * ((k * a) % 1))


def bucket_sizes(keys, m, h):
    sizes = [0] * m
    for k in keys:
        sizes[h(k, m)] += 1
    return sizes


keys = list(range(10, 401, 10))              # 40 個 10 的倍數
print("除法，m = 10：", bucket_sizes(keys, 10, h_div))
print("除法，m = 11：", bucket_sizes(keys, 11, h_div))
print("乘法，m = 10：", bucket_sizes(keys, 10, h_mul))

# %% [markdown]
# m = 10 時，所有的鍵都擠進第 0 槽：雜湊表退化成一條長長的串列。換成和 10 沒有公因數的 11，或是改用乘法，鍵就散開了。
#
# 字串也能雜湊：把字元當成數字，像寫多位數一樣組合起來，邊算邊取餘數，數字就不會變得太大。

# %%
def hash_string(s, m, base=131):
    h = 0
    for ch in s:
        h = (h * base + ord(ch)) % m
    return h


for word in ["apple", "banana", "cherry", "演算法"]:
    print(f"{word!r} → 槽 {hash_string(word, 101)}")

# %% [markdown]
# Python 內建的 `hash()` 也是一個雜湊函數。整數的雜湊值通常就是它自己；字串的雜湊值則會在每次啟動 Python 時隨機改變，
# 這是為了防止有人故意挑出一大堆會碰撞的字串，讓伺服器變慢。「隨機」是對付惡意輸入最好的盾牌，這和第 11 章談的全域雜湊是同一個精神。
#
# ## 3. 練習：鏈結法的雜湊集合
#
# 每個槽是一個 Python list（當作串列）。為了讓串列保持很短，當鍵的個數超過槽的個數（負載因子 α > 1）時，
# 就把槽的個數加倍，並把所有的鍵重新放一次（rehash）。
#
# - `add(key)`：已經有了就回傳 `False`；否則放進去、回傳 `True`，必要時擴大。
# - `contains(key)`：有沒有這個鍵。
# - `remove(key)`：有的話拿掉並回傳 `True`，沒有就回傳 `False`。
#
# 槽號用 `hash(key) % len(self.buckets)` 計算，這樣字串、tuple 也能放進來。

# %% site
class ChainedHashSet:
    """用鏈結法處理碰撞的雜湊集合；α 超過 1 時槽的數量加倍。"""

    def __init__(self, m=8):
        self.buckets = [[] for _ in range(m)]
        self.n = 0

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def contains(self, key):
        ### BEGIN SOLUTION
        return key in self._bucket(key)      # 只看這一個槽的串列
        ### END SOLUTION

    def add(self, key):
        ### BEGIN SOLUTION
        bucket = self._bucket(key)
        if key in bucket:
            return False
        bucket.append(key)
        self.n += 1
        if self.n > len(self.buckets):       # α > 1：槽的數量加倍，重新分配
            old = self.buckets
            self.buckets = [[] for _ in range(2 * len(old))]
            for b in old:
                for k in b:
                    self._bucket(k).append(k)
        return True
        ### END SOLUTION

    def remove(self, key):
        ### BEGIN SOLUTION
        bucket = self._bucket(key)
        if key not in bucket:
            return False
        bucket.remove(key)
        self.n -= 1
        return True
        ### END SOLUTION

    def __len__(self):
        return self.n

# %%
def run_set(make, ops):
    """依序執行 ops，回傳每個操作的結果，以及最後集合裡排好序的所有鍵。"""
    s, out = make(), []
    for op, key in ops:
        out.append(getattr(s, op)(key))
    alive = sorted(k for k in range(-60, 61) if s.contains(k))
    return out, alive, len(s)


def run_set_brute(ops):
    s, out = set(), []
    for op, key in ops:
        if op == "add":
            out.append(key not in s)
            s.add(key)
        elif op == "remove":
            out.append(key in s)
            s.discard(key)
        else:
            out.append(key in s)
    return out, sorted(s), len(s)


def make_set_ops(rng, length=60, lo=-60, hi=60):
    return [(rng.choice(["add", "add", "contains", "remove"]), rng.randint(lo, hi)) for _ in range(rng.randint(0, length))]


def run_chained(ops):
    return run_set(lambda: ChainedHashSet(4), ops)


check(run_chained, [
    (([],), ([], [], 0)),
    (([("add", 5), ("add", 5), ("contains", 5), ("remove", 5), ("contains", 5)],), ([True, False, True, True, False], [], 0)),
    (([("add", k) for k in range(10)],), ([True] * 10, list(range(10)), 10)),
    (([("add", -3), ("add", 13), ("remove", 7), ("contains", 13)],), ([True, True, False, True], [-3, 13], 2)),
], name="ChainedHashSet")
check(run_chained, random_cases(lambda rng: (make_set_ops(rng),), run_set_brute), name="ChainedHashSet")


def grows():
    s = ChainedHashSet(4)
    for k in range(100):
        s.add(k)
    return len(s.buckets) >= 100 and max(len(b) for b in s.buckets) <= 3


check(grows, [((), True)], name="ChainedHashSet 會自動擴大")

# %% [markdown]
# ## 4. 練習：開放定址法的雜湊集合
#
# 所有的鍵都直接放在一個長度 m 的陣列裡。第 i 次探查的位置由 `_probe(key, i)` 給你（已經寫好了）：
#
# - 線性探查：(h₁(k) + i) mod m
# - 雙重雜湊：(h₁(k) + i · h₂(k)) mod m，其中 h₂(k) = 1 + (k mod (m − 1))。m 是質數，所以 h₂(k) 和 m 互質，探查序列會走遍每一格。
#
# 刪除時不能把格子清空，要放一塊墓碑 `DELETED`：搜尋遇到墓碑要繼續找，插入時則可以重新使用墓碑的位置。
#
# - `contains(key)`：照著探查序列找，遇到 key 就回傳 `True`，遇到空格（`None`）就回傳 `False`；走完 m 格也回傳 `False`。
# - `add(key)`：已經有了就回傳 `False`。否則放進探查序列上**第一個**空格或墓碑，回傳 `True`；如果每一格都住著鍵，就 `raise OverflowError`。
# - `remove(key)`：找到就換成墓碑、回傳 `True`；沒有就回傳 `False`。

# %% site
DELETED = object()                           # 墓碑：一個獨一無二的記號


class OpenAddressSet:
    """開放定址的雜湊集合（只放整數），可以選線性探查或雙重雜湊。"""

    def __init__(self, m=11, strategy="linear"):
        self.slots = [None] * m
        self.strategy = strategy
        self.n = 0

    def _probe(self, key, i):
        m = len(self.slots)
        step = 1 if self.strategy == "linear" else 1 + key % (m - 1)
        return (key % m + i * step) % m

    def contains(self, key):
        ### BEGIN SOLUTION
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None:        # 遇到空格：一定不在表裡
                return False
            if self.slots[j] == key:         # 墓碑和其他鍵都不相等，會繼續往下找
                return True
        return False
        ### END SOLUTION

    def add(self, key):
        ### BEGIN SOLUTION
        if self.contains(key):
            return False
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None or self.slots[j] is DELETED:
                self.slots[j] = key
                self.n += 1
                return True
        raise OverflowError("表已經滿了")
        ### END SOLUTION

    def remove(self, key):
        ### BEGIN SOLUTION
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None:
                return False
            if self.slots[j] == key:
                self.slots[j] = DELETED      # 放墓碑，不要清成 None
                self.n -= 1
                return True
        return False
        ### END SOLUTION

    def __len__(self):
        return self.n

# %%
def run_open(ops, strategy, m=11):
    def safe_add(s):
        def add(key):
            try:
                return s.add(key)
            except OverflowError:
                return "full"
        return add

    s, out = OpenAddressSet(m, strategy), []
    for op, key in ops:
        out.append(safe_add(s)(key) if op == "add" else getattr(s, op)(key))
    alive = sorted(k for k in range(0, 100) if s.contains(k))
    return out, alive, len(s)


def run_open_brute(ops, strategy, m=11):
    s, out = set(), []
    for op, key in ops:
        if op == "add":
            if key in s:
                out.append(False)
            elif len(s) == m:
                out.append("full")
            else:
                s.add(key)
                out.append(True)
        elif op == "remove":
            out.append(key in s)
            s.discard(key)
        else:
            out.append(key in s)
    return out, sorted(s), len(s)


def make_open_case(rng):
    m = rng.choice([5, 7, 11])
    ops = make_set_ops(rng, length=50, lo=0, hi=40)
    return (ops, rng.choice(["linear", "double"]), m)


check(run_open, [
    (([("add", 12), ("add", 23), ("add", 34), ("contains", 34)], "linear"), ([True, True, True, True], [12, 23, 34], 3)),
    (([("add", 12), ("add", 23), ("add", 34), ("remove", 23), ("contains", 34)], "linear"), ([True, True, True, True, True], [12, 34], 2)),
    (([("add", 12), ("add", 23), ("remove", 12), ("add", 23), ("add", 45)], "double"), ([True, True, True, False, True], [23, 45], 2)),
    (([("add", k) for k in range(6)] + [("add", 99)], "linear", 5), ([True] * 5 + ["full", "full"], [0, 1, 2, 3, 4], 5)),
    (([("add", 1), ("remove", 1), ("remove", 1), ("contains", 1)], "double"), ([True, True, False, False], [], 0)),
], name="OpenAddressSet")
check(run_open, random_cases(make_open_case, run_open_brute), name="OpenAddressSet")

# %% [markdown]
# 第 2 筆測試就是墓碑存在的理由：23 被刪掉之後，34 當初是繞過 23 的位置才放進去的。
# 如果刪除時把格子清空，搜尋 34 時就會在那個空格停下來，誤以為 34 不在表裡。
#
# ## 5. 小實驗：負載因子越高，要探查幾格？
#
# 這一格自己準備了簡單的開放定址表（不需要你的程式碼），把表一點一點填滿，量「找一個不存在的鍵」平均要探查幾格。
# 理論上，在「每個鍵的探查序列都像隨機排列」的理想情況下，大約是 1/(1 − α)；線性探查因為群聚，大約是 ½(1 + 1/(1 − α)²)。

# %%
def failed_search_cost(m, alpha, strategy, rng, samples=2000):
    table = [False] * m

    def probe(k, i):
        step = 1 if strategy == "linear" else 1 + k % (m - 1)
        return (k % m + i * step) % m

    for _ in range(int(alpha * m)):
        k = rng.randrange(10 ** 9)
        i = 0
        while table[probe(k, i)]:
            i += 1
        table[probe(k, i)] = True
    total = 0
    for _ in range(samples):
        k = rng.randrange(10 ** 9)
        i = 0
        while table[probe(k, i)]:
            i += 1
        total += i + 1                       # 包含最後那一個空格
    return total / samples


rng = random.Random(11)
m = 4001
print("  α    線性探查（理論）   雙重雜湊（理論）")
for alpha in [0.25, 0.5, 0.75, 0.9]:
    lin = failed_search_cost(m, alpha, "linear", rng)
    dbl = failed_search_cost(m, alpha, "double", rng)
    print(f"{alpha:5.2f}  {lin:6.2f}（{0.5 * (1 + 1 / (1 - alpha) ** 2):6.2f}）   {dbl:6.2f}（{1 / (1 - alpha):5.2f}）")

# %% [markdown]
# α = 0.5 時兩種方法都還很輕鬆；α 到了 0.9，線性探查的成本已經是雙重雜湊的好幾倍。
# Python 的 `dict` 也是開放定址法，而且大約填到三分之二就會把表擴大，讓 α 一直保持在小小的範圍裡。
#
# ## 6. 挑戰：兩數之和（LeetCode 1 題型）
#
# [LeetCode 1. Two Sum](https://leetcode.com/problems/two-sum/) 用我們自己的話說：在一串整數裡，找兩個不同位置 i < j，讓 `nums[i] + nums[j] == target`。
#
# 為了讓答案唯一，這裡規定：回傳 **j 最小**的那一組；j 一樣時，回傳 **i 最小**的。找不到就回傳 `None`。
#
# 兩層迴圈是 O(n²)。用一個字典記住「看過的數字第一次出現在哪裡」，從左到右掃一遍：
# 看到 `nums[j]` 時，只要問字典裡有沒有 `target - nums[j]`，就能在平均 O(n) 的時間內完成。

# %%
def two_sum(nums, target):
    """回傳 (i, j)，i < j 且 nums[i] + nums[j] == target；規則見上面的說明。找不到回傳 None。"""
    ### BEGIN SOLUTION
    first_seen = {}                          # 數值 → 第一次出現的位置
    for j, x in enumerate(nums):
        need = target - x
        if need in first_seen:
            return (first_seen[need], j)
        if x not in first_seen:              # 只記第一次出現的位置，i 才會最小
            first_seen[x] = j
    return None
    ### END SOLUTION

# %%
def two_sum_brute(nums, target):
    for j in range(len(nums)):
        for i in range(j):
            if nums[i] + nums[j] == target:
                return (i, j)
    return None


check(two_sum, [
    (([2, 7, 11, 15], 9), (0, 1)),
    (([3, 3], 6), (0, 1)),
    (([1, 2, 3], 7), None),
    (([], 0), None),
    (([5], 10), None),
    (([4, 1, 4, 4], 8), (0, 2)),
    (([-3, 8, 5, 3], 0), (0, 3)),
])
check(two_sum, random_cases(lambda rng: ([rng.randint(-10, 10) for _ in range(rng.randint(0, 25))], rng.randint(-15, 15)), two_sum_brute))

# %% [markdown]
# 速度測試：十萬個數字、而且答案在最後面。O(n) 的寫法一眨眼就完成；O(n²) 的寫法要比較大約五十億次，可能要等上好幾分鐘。

# %%
import time

try:
    big = list(range(0, 200000, 2)) + [7]   # 十萬個偶數，最後才出現唯一的奇數
    start = time.perf_counter()
    answer = two_sum(big, 199998 + 7)
    print(f"答案是 {answer}，花了 {(time.perf_counter() - start) * 1000:.1f} 毫秒")
except NotImplementedError:
    print("✏️ 先完成上面的 two_sum，再回來執行這一格。")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[1. Two Sum](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0001_two_sum.py)、[705. Design HashSet](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0705_design_hashset.py)、[146. LRU Cache](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0146_lru_cache.py)（雜湊表加上第 10 章的雙向鏈結串列）
# - 下一本筆記本是 `ch12-binary-search-trees.ipynb`：雜湊表很快，但不能「依照大小順序」走訪；二元搜尋樹可以。
