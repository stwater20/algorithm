# %% [markdown]
# # B 樹（B-Trees）
#
# 搭配網站文章：[B 樹](https://algorithm.sectools.tw/advanced-ds/b-trees/)
#
# 1. 準備：B 樹的節點、把整棵樹印出來、檢查規則的小幫手
# 2. 自己寫 `search`：找一個鍵，順便數數看讀了幾個節點
# 3. 自己寫 `split_child`：把滿了的孩子分成兩半
# 4. 自己寫 `insert`：一路往下走，看到滿的節點就先分裂
# 5. 挑戰：範圍查詢 `range_keys`（LeetCode 938 的題型）
# 6. 小實驗：t 變大，樹會變得多矮？

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：節點、印出整棵樹、檢查規則
#
# 我們用「最小分支度」t 來描述一棵 B 樹（t ≥ 2）：
#
# - 每個節點的 `keys` 由小到大排好，最多 2t − 1 個；除了根以外，至少 t − 1 個。
# - 不是葉子的節點，`children` 剛好比 `keys` 多一個；第 i 個孩子底下的鍵，都介於 `keys[i − 1]` 和 `keys[i]` 之間。
# - 所有葉子都在同一層。
#
# 下面這一格準備了節點類別和幾個小幫手，不需要修改，直接執行就好。

# %%
class Node:
    """B 樹的節點：keys 由小到大排好；不是葉子時，children 比 keys 多一個。"""

    def __init__(self, leaf=True):
        self.leaf = leaf
        self.keys = []
        self.children = []


class BTree:
    """最小分支度為 t 的 B 樹。一開始只有一個空的根（它同時也是葉子）。"""

    def __init__(self, t):
        if t < 2:
            raise ValueError("t 至少要是 2")
        self.t = t
        self.root = Node(leaf=True)


def show(tree):
    """一層一層印出整棵樹。"""
    level, depth = [tree.root], 0
    while level:
        print(f"第 {depth} 層：" + "   ".join("[" + " ".join(map(str, x.keys)) + "]" for x in level))
        level = [c for x in level for c in x.children]
        depth += 1


def make_tree(t, layout):
    """用巢狀的 (keys, [孩子們]) 直接拼出一棵樹，方便做測試。"""
    def build(spec):
        keys, kids = spec
        x = Node(leaf=not kids)
        x.keys = list(keys)
        x.children = [build(k) for k in kids]
        return x
    tree = BTree(t)
    tree.root = build(layout)
    return tree


def to_layout(x):
    """把節點轉回 (keys, [孩子們]) 的形式，方便比較兩棵樹長得一不一樣。"""
    return (list(x.keys), [to_layout(c) for c in x.children])


def inorder(tree):
    """由小到大列出樹裡所有的鍵。"""
    out = []

    def walk(x):
        for i, k in enumerate(x.keys):
            if not x.leaf:
                walk(x.children[i])
            out.append(k)
        if not x.leaf:
            walk(x.children[-1])
    walk(tree.root)
    return out


def is_valid(tree):
    """檢查 B 樹的每一條規則，全部符合就回傳 True。"""
    t, leaf_depths = tree.t, set()

    def ok(x, depth, lo, hi, is_root):
        n = len(x.keys)
        if n > 2 * t - 1 or (not is_root and n < t - 1) or (is_root and n == 0 and not x.leaf):
            return False
        if any(x.keys[i] >= x.keys[i + 1] for i in range(n - 1)):
            return False
        if any((lo is not None and k <= lo) or (hi is not None and k >= hi) for k in x.keys):
            return False
        if x.leaf:
            leaf_depths.add(depth)
            return not x.children
        if len(x.children) != n + 1:
            return False
        bounds = [lo] + x.keys + [hi]
        return all(ok(c, depth + 1, bounds[i], bounds[i + 1], False) for i, c in enumerate(x.children))

    return ok(tree.root, 0, None, None, True) and len(leaf_depths) <= 1


def random_btree(rng, t, height=None):
    """隨機產生一棵合法的 B 樹：先決定形狀，再依中序把排好的鍵填進去。"""
    height = rng.randint(0, 2) if height is None else height

    def shape(depth, is_root):
        x = Node(leaf=(depth == height))
        if x.leaf:
            x.keys = [None] * rng.randint(1 if is_root else t - 1, 2 * t - 1)
        else:
            x.children = [shape(depth + 1, False) for _ in range(rng.randint(2 if is_root else t, 2 * t))]
            x.keys = [None] * (len(x.children) - 1)
        return x

    root = shape(0, True)
    slots = []

    def collect(x):
        for i in range(len(x.keys)):
            if not x.leaf:
                collect(x.children[i])
            slots.append((x, i))
        if not x.leaf:
            collect(x.children[-1])
    collect(root)
    values = sorted(rng.sample(range(1, 10 * len(slots) + 10), len(slots)))
    for (x, i), v in zip(slots, values):
        x.keys[i] = v
    tree = BTree(t)
    tree.root = root
    return tree


SAMPLE = make_tree(2, ([30, 60], [([10, 20], []), ([40, 50], []), ([70, 80, 90], [])]))
show(SAMPLE)
print("符合規則嗎？", is_valid(SAMPLE), "  由小到大：", inorder(SAMPLE))

# %% [markdown]
# ## 2. 自己寫 `search`
#
# 從根開始：在節點裡由左往右找到第一個「不比 k 小」的鍵。剛好等於 k 就找到了；
# 不然，如果這裡已經是葉子，就代表找不到；否則往對應的孩子走下去。
#
# 每走到一個節點，在真實的資料庫裡就代表「從磁碟讀一個區塊」。請回傳 `(找到了沒, 讀了幾個節點)`。

# %% site
def search(tree, k):
    """在 B 樹裡找 k，回傳 (True 或 False, 讀了幾個節點)。"""
    ### BEGIN SOLUTION
    x, reads = tree.root, 0
    while True:
        reads += 1                      # 讀進一個節點（一次磁碟讀取）
        i = 0
        while i < len(x.keys) and k > x.keys[i]:
            i += 1
        if i < len(x.keys) and x.keys[i] == k:
            return True, reads
        if x.leaf:
            return False, reads
        x = x.children[i]               # 只有這一個孩子可能有 k
    ### END SOLUTION

# %%
def depth_and_height(tree, k):
    """對照用：k 所在節點的深度（不在樹裡就是 None），以及整棵樹的高度。"""
    level, depth, where = [tree.root], 0, None
    while True:
        if where is None and any(k in x.keys for x in level):
            where = depth
        if level[0].leaf:
            return where, depth
        level = [c for x in level for c in x.children]
        depth += 1


def expected_search(tree, k):
    where, height = depth_and_height(tree, k)
    return (True, where + 1) if where is not None else (False, height + 1)


def make_search_case(rng):
    tree = random_btree(rng, rng.randint(2, 4))
    keys = inorder(tree)
    k = rng.choice(keys) if rng.random() < 0.6 else rng.randint(0, max(keys) + 5)
    return (tree, k)


check(search, [
    ((SAMPLE, 30), (True, 1)),
    ((SAMPLE, 50), (True, 2)),
    ((SAMPLE, 55), (False, 2)),
    ((SAMPLE, 95), (False, 2)),
    ((BTree(3), 7), (False, 1)),
])
check(search, random_cases(make_search_case, expected_search))

# %% [markdown]
# ## 3. 自己寫 `split_child`
#
# `x.children[i]` 已經滿了（剛好 2t − 1 個鍵），而 `x` 自己還沒滿。請把這個孩子分成兩半：
#
# - 中間那個鍵（第 t − 1 個，從 0 開始數）搬進 `x`，放在 `x.keys[i]` 的位置；
# - 它左邊的 t − 1 個鍵留在原本的節點，右邊的 t − 1 個鍵放進一個新的節點，新節點接在 `x.children[i + 1]`；
# - 如果孩子不是葉子，它的 2t 個孩子也要一人一半。

# %% site
def split_child(tree, x, i):
    """x.children[i] 已經滿了：把它分成兩半，中位數搬進 x。"""
    ### BEGIN SOLUTION
    t = tree.t
    y = x.children[i]
    z = Node(leaf=y.leaf)
    median = y.keys[t - 1]
    z.keys = y.keys[t:]                 # 右半邊 t − 1 個鍵
    y.keys = y.keys[:t - 1]             # 左半邊 t − 1 個鍵
    if not y.leaf:
        z.children = y.children[t:]     # 孩子也一人一半
        y.children = y.children[:t]
    x.keys.insert(i, median)            # 中位數往上搬
    x.children.insert(i + 1, z)
    ### END SOLUTION

# %%
def split_result(t, layout, i):
    tree = make_tree(t, layout)
    split_child(tree, tree.root, i)
    return to_layout(tree.root)


def split_keeps_rules(t, layout, i):
    """分裂之後：規則都還成立、鍵一個沒少、父節點多一個鍵、兩半各有 t − 1 個鍵。"""
    tree = make_tree(t, layout)
    before = inorder(tree)
    n = len(tree.root.keys)
    split_child(tree, tree.root, i)
    root = tree.root
    return (is_valid(tree) and inorder(tree) == before and len(root.keys) == n + 1
            and len(root.children[i].keys) == t - 1 and len(root.children[i + 1].keys) == t - 1)


def make_split_case(rng):
    """父節點還沒滿、第 i 個孩子剛好滿了；孩子們可能是葉子，也可能底下還有一層葉子。"""
    t = rng.randint(2, 4)
    leafy = rng.random() < 0.5
    n_kids = rng.randint(1, 2 * t - 1)          # 父節點最多 2t − 2 個鍵，還有空位
    i = rng.randrange(n_kids)

    def node(full, leaf):
        count = 2 * t - 1 if full else rng.randint(t - 1, 2 * t - 1)
        kids = [] if leaf else [node(False, True) for _ in range(count + 1)]
        return ([None] * count, kids)

    layout = ([None] * (n_kids - 1), [node(j == i, leafy) for j in range(n_kids)])
    counter = [10]

    def fill(spec):                             # 依中序填入 10, 20, 30, ……
        keys, kids = spec
        for j in range(len(keys)):
            if kids:
                fill(kids[j])
            keys[j] = counter[0]
            counter[0] += 10
        if kids:
            fill(kids[-1])
    fill(layout)
    return (t, layout, i)


check(split_result, [
    ((2, ([20], [([10], []), ([30, 40, 50], [])]), 1), ([20, 40], [([10], []), ([30], []), ([50], [])])),
    ((2, ([50], [([10, 20, 30], []), ([60], [])]), 0), ([20, 50], [([10], []), ([30], []), ([60], [])])),
    ((3, ([], [([1, 2, 3, 4, 5], [])]), 0), ([3], [([1, 2], []), ([4, 5], [])])),
], name="split_child")
check(split_keeps_rules, random_cases(make_split_case, lambda t, layout, i: True), name="split_child")

# %% [markdown]
# ## 4. 自己寫 `insert`
#
# 這是 B 樹最重要的操作。做法是「一路往下走、先分裂再走」：
#
# 1. 如果根已經滿了，先做一個新的空根，讓舊根成為它唯一的孩子，再對它呼叫 `split_child`。樹只會從這裡長高。
# 2. 從根往下走。在每個節點找出 k 應該去的孩子；如果那個孩子已經滿了，先 `split_child`，
#    再看看 k 該往分裂後的左半邊還是右半邊走。
# 3. 走到葉子時，把 k 依照大小插進去。因為一路上滿的節點都先分裂過了，這裡一定有位置。
#
# 測試資料裡的鍵都不重複。

# %% site
def insert(tree, k):
    """把 k 插入 B 樹（k 還不在樹裡）。"""
    ### BEGIN SOLUTION
    t = tree.t
    if len(tree.root.keys) == 2 * t - 1:     # 根滿了：樹長高一層
        old = tree.root
        tree.root = Node(leaf=False)
        tree.root.children.append(old)
        split_child(tree, tree.root, 0)
    x = tree.root
    while not x.leaf:
        i = 0
        while i < len(x.keys) and k > x.keys[i]:
            i += 1
        if len(x.children[i].keys) == 2 * t - 1:
            split_child(tree, x, i)          # 先分裂，再往下走
            if k > x.keys[i]:
                i += 1
        x = x.children[i]
    i = 0
    while i < len(x.keys) and k > x.keys[i]:
        i += 1
    x.keys.insert(i, k)                      # 葉子一定還有空位
    ### END SOLUTION

# %%
def build(t, keys):
    tree = BTree(t)
    for k in keys:
        insert(tree, k)
    return tree


def insert_layout(t, keys):
    return to_layout(build(t, keys).root)


def insert_summary(t, keys):
    tree = build(t, keys)
    return is_valid(tree), inorder(tree)


check(insert_layout, [
    ((2, [5, 15, 25, 35, 45, 55]), ([15, 35], [([5], []), ([25], []), ([45, 55], [])])),
    ((2, [7]), ([7], [])),
    ((3, [4, 2, 5, 1, 3]), ([1, 2, 3, 4, 5], [])),
    ((3, [4, 2, 5, 1, 3, 6]), ([3], [([1, 2], []), ([4, 5, 6], [])])),
], name="insert")
check(insert_summary, random_cases(
    lambda rng: (rng.randint(2, 5), rng.sample(range(1000), rng.randint(0, 150))),
    lambda t, keys: (True, sorted(keys)),
), name="insert")

# %% [markdown]
# ## 5. 挑戰：範圍查詢 `range_keys`
#
# 資料庫最常見的問題之一是「找出所有介於 lo 和 hi 之間的資料」，例如某一週的訂單。
# 請回傳樹裡所有滿足 lo ≤ k ≤ hi 的鍵（由小到大）。
#
# 要求：不要把整棵樹都走一遍。如果某個孩子底下的鍵全部小於 lo、或全部大於 hi，就整棵跳過。
# 這樣只要 O(h + 答案的個數) 個節點。在二元搜尋樹上的同一個題型是
# LeetCode [938. Range Sum of BST](https://leetcode.com/problems/range-sum-of-bst/)：把「收集」改成「加總」就是了。
#
# 提示：在節點 x 裡，第 i 個孩子底下的鍵都介於 `keys[i − 1]` 和 `keys[i]` 之間。

# %%
def range_keys(tree, lo, hi):
    """回傳 B 樹裡所有 lo ≤ k ≤ hi 的鍵（由小到大），只走必要的節點。"""
    ### BEGIN SOLUTION
    out = []

    def walk(x):
        for i, k in enumerate(x.keys):
            if not x.leaf and k > lo:       # 第 i 個孩子的鍵都比 k 小，k > lo 才可能有答案
                walk(x.children[i])
            if lo <= k <= hi:
                out.append(k)
            if k > hi:                      # 後面的鍵和孩子都更大，不用再看了
                return
        if not x.leaf:
            walk(x.children[-1])
    walk(tree.root)
    return out
    ### END SOLUTION

# %%
def make_range_case(rng):
    tree = random_btree(rng, rng.randint(2, 4))
    keys = inorder(tree)
    a, b = rng.randint(0, max(keys) + 5), rng.randint(0, max(keys) + 5)
    return (tree, min(a, b), max(a, b))


check(range_keys, [
    ((SAMPLE, 25, 75), [30, 40, 50, 60, 70]),
    ((SAMPLE, 0, 5), []),
    ((SAMPLE, 90, 90), [90]),
    ((SAMPLE, 1, 100), [10, 20, 30, 40, 50, 60, 70, 80, 90]),
])
check(range_keys, random_cases(make_range_case, lambda tree, lo, hi: [k for k in inorder(tree) if lo <= k <= hi]))

# %% [markdown]
# ## 6. 小實驗：t 變大，樹會變得多矮？
#
# 把同樣 20000 個隨機的鍵，分別插入不同 t 的 B 樹，看看高度和節點數。
# 理論上，高度最多是 log_t((n + 1) / 2)；實際上，節點通常比「最少鍵數」更滿，所以會更矮一點。

# %%
import math

n = 20000
data = random.Random(18).sample(range(10 * n), n)
try:
    for t in (2, 4, 16, 64, 256):
        tree = build(t, data)
        level, height, nodes = [tree.root], 0, 0
        while True:
            nodes += len(level)
            if level[0].leaf:
                break
            level = [c for x in level for c in x.children]
            height += 1
        bound = math.floor(math.log((n + 1) / 2, t))
        print(f"t = {t:>3}：高度 {height}（理論上限 {bound}），共 {nodes:>5} 個節點，平均每個節點 {n / nodes:6.1f} 個鍵")
except NotImplementedError:
    print("✏️ 先完成上面的 insert，再回來執行這一格。")

# %% [markdown]
# t 從 2 變成 256，高度從十層左右一路掉到只剩一層。在真實的資料庫裡，一個節點剛好是一個磁碟區塊（例如 16 KB），
# t 通常是幾百，所以就算有十億筆資料，也只要讀三、四個區塊。這就是 B 樹存在的理由。
#
# ## 接下來
#
# - 這一章沒有直接對應的題解；範圍查詢的題型可以試試 LeetCode 938（二元搜尋樹版本）。
# - 下一本筆記本是 `ch19-disjoint-sets.ipynb`：用一片森林，快速回答「這兩個東西是不是同一組」。
