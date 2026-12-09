# %% [markdown]
# # 紅黑樹（Red-Black Tree）
#
# 搭配網站文章：[紅黑樹（Red-Black Tree）](https://algorithm.sectools.tw/data-structures/red-black-trees/)
#
# 1. 準備：節點、顏色、畫樹的小幫手
# 2. 自己寫 `check_rb`：替紅黑樹做健康檢查
# 3. 自己寫 `left_rotate` 與 `right_rotate`
# 4. 自己寫 `rb_insert`：插入，再依照叔叔的顏色修補
# 5. 挑戰：把紅黑樹當成有序字典，統計並依字母順序輸出（CPE 題型）
# 6. 小實驗：排好的資料，一般的二元搜尋樹和紅黑樹各有多高

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備
#
# - 每個節點有 `key`、`color`（`RED` 或 `BLACK`）、`left`、`right`、`parent`。
# - 空的孩子用 `None` 表示，也就是網站上說的 `nil` 葉子，**`None` 一律當作黑色**，`is_red(None)` 是 `False`。
# - 旋轉可能會換根，所以整棵樹用一個 `RBTree` 物件包起來，`tree.root` 是根節點。
# - 為了方便寫測試，`T(key, color, left, right)` 用巢狀 tuple 描述一棵樹，`from_nested` 把它變成真的節點，`to_nested` 再變回來。
#
# `show` 會把樹橫著印出來（右子樹在上、左子樹在下），每個節點後面標著顏色。

# %%
import math

RED, BLACK = "紅", "黑"


class Node:
    def __init__(self, key, color=RED, left=None, right=None, parent=None):
        self.key = key
        self.color = color
        self.left = left
        self.right = right
        self.parent = parent

    def __repr__(self):
        return f"Node({self.key}, {self.color})"


class RBTree:
    def __init__(self):
        self.root = None


def is_red(node):
    """None（nil 葉子）一律算黑色。"""
    return node is not None and node.color == RED


def T(key, color, left=None, right=None):
    """用巢狀 tuple 描述一棵樹：(key, 顏色, 左子樹, 右子樹)。"""
    return (key, color, left, right)


def from_nested(spec):
    """把 T(...) 描述的樹做成真的節點（parent 也會接好），回傳 RBTree。"""
    def build(t, parent):
        if t is None:
            return None
        key, color, left, right = t
        node = Node(key, color, parent=parent)
        node.left = build(left, node)
        node.right = build(right, node)
        return node

    tree = RBTree()
    tree.root = build(spec, None)
    return tree


def to_nested(node):
    """from_nested 的反方向。"""
    if node is None:
        return None
    return (node.key, node.color, to_nested(node.left), to_nested(node.right))


def show(tree, node="根", indent=0, label="根"):
    """把樹橫著印出來：右子樹在上、左子樹在下。"""
    if node == "根":
        node = tree.root
        if node is None:
            print("（空的樹）")
            return
    if node is None:
        return
    show(tree, node.right, indent + 1, "右")
    print("      " * indent + f"{label}─ {node.key}({node.color})")
    show(tree, node.left, indent + 1, "左")


def rb_search(tree, key):
    """一般的二元搜尋樹搜尋：回傳 key 所在的節點，找不到回傳 None。"""
    x = tree.root
    while x is not None and x.key != key:
        x = x.left if key < x.key else x.right
    return x


def inorder_keys(node):
    out, stack = [], []
    while stack or node is not None:
        while node is not None:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.key)
        node = node.right
    return out


def height(node):
    """從根往下最長的路有幾條邊（空樹是 -1）。"""
    h, level = -1, [node] if node is not None else []
    while level:
        h += 1
        level = [c for x in level for c in (x.left, x.right) if c is not None]
    return h


example = from_nested(T(20, BLACK, T(10, RED, T(5, BLACK), T(15, BLACK)), T(30, BLACK)))
show(example)

# %% [markdown]
# 下面是測試會用到的小幫手，不依賴你等一下要寫的任何函式：
#
# - `rb_ok_brute`：用最直接的方法檢查五條規則，把每一條從根走到 nil 的路都列出來，一條一條數。
# - `parents_ok`：檢查每個節點的 `parent` 指標都指對了。
# - `random_valid_rb`：隨機長出一棵一定合法的紅黑樹。

# %%
def all_paths(node):
    """列出每一條從 node 走到 nil 的路（節點串列）。"""
    if node is None:
        return [[]]
    return [[node] + p for child in (node.left, node.right) for p in all_paths(child)]


def rb_ok_brute(tree):
    """合法就回傳「每條從根到 nil 的路上的黑色節點數」，不合法回傳 -1。"""
    keys = inorder_keys(tree.root)
    if any(a >= b for a, b in zip(keys, keys[1:])):
        return -1                                       # 左小右大
    if is_red(tree.root):
        return -1                                       # 根要是黑色
    counts = set()
    for path in all_paths(tree.root):
        if any(x.color not in (RED, BLACK) for x in path):
            return -1                                   # 只能是紅或黑
        if any(is_red(a) and is_red(b) for a, b in zip(path, path[1:])):
            return -1                                   # 紅紅相連
        counts.add(sum(1 for x in path if x.color == BLACK))
    return counts.pop() if len(counts) == 1 else -1     # 每條路的黑色數量要一樣


def parents_ok(tree):
    if tree.root is not None and tree.root.parent is not None:
        return False
    todo = [tree.root] if tree.root is not None else []
    while todo:
        x = todo.pop()
        for c in (x.left, x.right):
            if c is not None:
                if c.parent is not x:
                    return False
                todo.append(c)
    return True


def random_valid_rb(rng, max_bh=3):
    """隨機長出一棵合法的紅黑樹（形狀與顏色都隨機），key 依中序填入 0, 10, 20, ……"""
    def black(b):                                       # 黑色的根，每條路上（含自己）有 b 個黑色
        return [BLACK, any_color(b - 1), any_color(b - 1)]

    def any_color(b):                                   # 根可紅可黑，每條路上有 b 個黑色
        if b == 0:
            return [RED, None, None] if rng.random() < 0.4 else None
        if rng.random() < 0.35:
            return [RED, black(b), black(b)]            # 紅色節點的孩子一定是黑色
        return black(b)

    b = rng.randint(0, max_bh)
    shape = black(b) if b > 0 else None
    counter = iter(range(0, 10000, 10))

    def fill(s):
        if s is None:
            return None
        left = fill(s[1])
        key = next(counter)
        return (key, s[0], left, fill(s[2]))

    return from_nested(fill(shape))

# %% [markdown]
# ## 2. 自己寫 `check_rb`
#
# 寫一個函式替紅黑樹做健康檢查。如果 `tree` 是一棵合法的紅黑樹（左小右大、顏色只有紅黑、根是黑色、紅色不相連、
# 每條路的黑色一樣多），就回傳「每一條從根往下走到 nil 的路上，黑色節點的數量」（算根、不算 nil；根是黑色時，
# 這個數字剛好等於網站上定義的黑高度 bh(根)）；只要有任何一條規則被打破，就回傳 `-1`。空樹回傳 0。
#
# 提示：寫一個遞迴的小幫手 `walk(x, low, high)`，回傳以 `x` 為根的子樹「每條路上的黑色數量」，有問題就回傳 -1。
# 左右兩邊的數字一樣，才是健康的；`low`、`high` 用來檢查左小右大（和二元搜尋樹那本筆記本的挑戰題一樣）。

# %% site
def check_rb(tree):
    """合法的紅黑樹回傳每條從根到 nil 的路上的黑色節點數；不合法回傳 -1。"""
    ### BEGIN SOLUTION
    def walk(x, low, high):
        if x is None:
            return 0                                    # nil：黑色，但不算進去
        if x.color not in (RED, BLACK):
            return -1                                   # 規則 1
        if (low is not None and x.key <= low) or (high is not None and x.key >= high):
            return -1                                   # 左小右大被破壞
        if is_red(x) and (is_red(x.left) or is_red(x.right)):
            return -1                                   # 規則 4：紅紅相連
        a = walk(x.left, low, x.key)
        b = walk(x.right, x.key, high)
        if a < 0 or b < 0 or a != b:
            return -1                                   # 規則 5：兩邊的黑色不一樣多
        return a + (1 if x.color == BLACK else 0)

    if is_red(tree.root):
        return -1                                       # 規則 2：根是黑色
    return walk(tree.root, None, None)
    ### END SOLUTION

# %%
check(lambda spec: check_rb(from_nested(spec)), [
    ((None,), 0),
    ((T(7, BLACK),), 1),
    ((T(7, RED),), -1),                                                     # 根是紅色
    ((T(20, BLACK, T(10, RED, T(5, BLACK), T(15, BLACK)), T(30, BLACK)),), 2),
    ((T(10, BLACK, T(5, RED), T(20, RED, None, T(30, RED))),), -1),         # 網站小練習（A）：紅紅相連
    ((T(10, BLACK, T(5, BLACK), T(20, BLACK, None, T(30, BLACK))),), -1),   # 網站小練習（B）：黑色不一樣多
    ((T(10, BLACK, T(5, BLACK), T(20, BLACK, None, T(30, RED))),), 2),      # 把 30 改成紅色就合法了
    ((T(10, BLACK, T(20, RED), T(30, RED)),), -1),                          # 左小右大被破壞
    ((T(10, BLACK, T(5, "藍")),), -1),                                      # 奇怪的顏色
], name="check_rb")


def make_rb_case(rng):
    tree = random_valid_rb(rng)
    nodes = [x for x in [tree.root] if x is not None]
    stack = list(nodes)
    while stack:
        x = stack.pop()
        for c in (x.left, x.right):
            if c is not None:
                nodes.append(c)
                stack.append(c)
    if nodes and rng.random() < 0.6:                    # 六成的機會動一點手腳
        x = rng.choice(nodes)
        if rng.random() < 0.7:
            x.color = RED if x.color == BLACK else BLACK    # 換一個顏色
        else:
            y = rng.choice(nodes)
            x.key, y.key = y.key, x.key                     # 交換兩個 key
    return (tree,)


check(check_rb, random_cases(make_rb_case, rb_ok_brute, count=400))

# %% [markdown]
# ## 3. 自己寫旋轉
#
# - `left_rotate(tree, x)`：x 的右孩子 y 升上來，x 成為 y 的左孩子，y 原本的左子樹改掛到 x 的右邊。
# - `right_rotate(tree, x)`：左右對調的鏡像。
#
# 別忘了三件事：β 的 `parent` 要改成 x；y 要接手 x 在父親底下的位置（x 是根的話，`tree.root` 要換成 y）；
# 最後 x 的 `parent` 是 y。旋轉不需要改任何顏色。

# %% site
def left_rotate(tree, x):
    """對 x 左旋。x.right 保證不是 None。"""
    ### BEGIN SOLUTION
    y = x.right
    x.right = y.left                    # β 改掛到 x 的右邊
    if y.left is not None:
        y.left.parent = x
    y.parent = x.parent                 # y 接手 x 在父親底下的位置
    if x.parent is None:
        tree.root = y
    elif x is x.parent.left:
        x.parent.left = y
    else:
        x.parent.right = y
    y.left = x                          # x 成為 y 的左孩子
    x.parent = y
    ### END SOLUTION


def right_rotate(tree, x):
    """對 x 右旋。x.left 保證不是 None。"""
    ### BEGIN SOLUTION
    y = x.left
    x.left = y.right                    # β 改掛到 x 的左邊
    if y.right is not None:
        y.right.parent = x
    y.parent = x.parent
    if x.parent is None:
        tree.root = y
    elif x is x.parent.right:
        x.parent.right = y
    else:
        x.parent.left = y
    y.right = x                         # x 成為 y 的右孩子
    x.parent = y
    ### END SOLUTION

# %%
def rotate_result(spec, key, direction):
    tree = from_nested(spec)
    x = rb_search(tree, key)
    (left_rotate if direction == "L" else right_rotate)(tree, x)
    return to_nested(tree.root), parents_ok(tree)


def rotate_nested(t, key, direction):
    """直接在巢狀 tuple 上做旋轉（對照用）。"""
    k, c, left, right = t
    if key < k:
        return (k, c, rotate_nested(left, key, direction), right)
    if key > k:
        return (k, c, left, rotate_nested(right, key, direction))
    if direction == "L":
        yk, yc, beta, gamma = right
        return (yk, yc, (k, c, left, beta), gamma)
    yk, yc, alpha, beta = left
    return (yk, yc, alpha, (k, c, beta, right))


demo = T(30, BLACK, T(15, BLACK), T(60, RED, T(45, BLACK, T(40, RED), T(50, RED)), T(75, BLACK)))
check(rotate_result, [
    ((demo, 30, "L"), (T(60, RED, T(30, BLACK, T(15, BLACK), T(45, BLACK, T(40, RED), T(50, RED))), T(75, BLACK)), True)),
    ((demo, 60, "R"), (T(30, BLACK, T(15, BLACK), T(45, BLACK, T(40, RED), T(60, RED, T(50, RED), T(75, BLACK)))), True)),
    ((T(1, BLACK, None, T(2, RED)), 1, "L"), (T(2, RED, T(1, BLACK)), True)),
    ((T(2, BLACK, T(1, RED)), 2, "R"), (T(1, RED, None, T(2, BLACK)), True)),
], name="旋轉")


def make_rotate_case(rng):
    keys = rng.sample(range(100), rng.randint(2, 20))
    tree = RBTree()
    for k in keys:                                      # 一般的二元搜尋樹插入，顏色隨便塗
        node, y, x = Node(k, rng.choice([RED, BLACK])), None, tree.root
        while x is not None:
            y, x = x, (x.left if k < x.key else x.right)
        node.parent = y
        if y is None:
            tree.root = node
        elif k < y.key:
            y.left = node
        else:
            y.right = node
    stack, cands = [tree.root], []
    while stack:
        x = stack.pop()
        cands += [(x.key, "L")] if x.right is not None else []
        cands += [(x.key, "R")] if x.left is not None else []
        stack += [c for c in (x.left, x.right) if c is not None]
    key, direction = rng.choice(cands)
    return (to_nested(tree.root), key, direction)


check(rotate_result, random_cases(make_rotate_case, lambda spec, key, d: (rotate_nested(spec, key, d), True)), name="旋轉")

# %% [markdown]
# ## 4. 自己寫 `rb_insert`
#
# `rb_insert(tree, key)` 把 `key`（保證不在樹裡）插入紅黑樹，修補好之後回傳**新的那個節點**。
#
# 1. 第一階段已經寫好了：`bst_insert(tree, key)` 會像二元搜尋樹一樣掛上新節點 z、塗成紅色、設好 `parent`，再回傳 z。
# 2. 當 z 的父親 p 是紅色時（祖父 g 一定存在）：先看 p 是 g 的左孩子還是右孩子，叔叔 u 就是 g 的另一個孩子。
#    - **情況 1**：u 是紅色 → p、u 塗黑，g 塗紅，z = g，繼續檢查。
#    - **情況 2**：u 是黑色，而且 z 是內側的孫子（拐彎）→ z = p，對 z 旋轉，把彎拉直。
#    - **情況 3**：u 是黑色，排成一直線 → z 的父親塗黑、g 塗紅，對 g 往反方向旋轉。
# 3. 最後把根塗黑。
#
# 小幫手 `rotate(tree, x, to_left)` 可以省下「左右各寫一遍」的麻煩：p 是 g 的左孩子時，情況 2 是左旋、情況 3 是右旋；
# p 是右孩子時剛好反過來。所以先算出 `left = p is g.left`，情況 2 用 `rotate(tree, z, left)`，情況 3 用 `rotate(tree, g, not left)`。
#
# 測試會插入各種順序的資料，**每插入一個就用 `rb_ok_brute` 做一次完整的健康檢查**，也會檢查 parent 指標與高度上限 2 log₂(n + 1)。

# %%
def bst_insert(tree, key):
    """第一階段（已經寫好）：像二元搜尋樹一樣掛上新節點，塗成紅色，回傳它。"""
    z = Node(key, RED)
    y, x = None, tree.root
    while x is not None:
        y = x
        x = x.left if key < x.key else x.right
    z.parent = y
    if y is None:
        tree.root = z
    elif key < y.key:
        y.left = z
    else:
        y.right = z
    return z


def rotate(tree, x, to_left):
    """小幫手（已經寫好）：to_left 是 True 就對 x 左旋，否則右旋。"""
    if to_left:
        left_rotate(tree, x)
    else:
        right_rotate(tree, x)


def rb_insert(tree, key):
    """把 key（保證不在樹裡）插入紅黑樹 tree，修補好之後回傳新節點。"""
    ### BEGIN SOLUTION
    z = bst_insert(tree, key)           # 一般插入，z 塗成紅色
    new = z
    while is_red(z.parent):             # 紅紅相連就要修補
        p = z.parent
        g = p.parent                    # p 是紅的，不會是根，一定有祖父
        left = p is g.left              # p 在祖父的左邊嗎？
        u = g.right if left else g.left     # 叔叔
        if is_red(u):                   # 情況 1：叔叔是紅色 → 重新上色
            p.color = u.color = BLACK
            g.color = RED
            z = g                       # 問題往上搬兩層
        else:
            if z is (p.right if left else p.left):
                z = p                   # 情況 2：拐彎 → 對父親旋轉，把彎拉直
                rotate(tree, z, left)
                p = z.parent
            p.color = BLACK             # 情況 3：一直線 → 上色，再對祖父反方向旋轉
            g.color = RED
            rotate(tree, g, not left)
    tree.root.color = BLACK             # 根永遠塗黑
    return new
    ### END SOLUTION

# %%
def insert_all(keys):
    tree = RBTree()
    for k in keys:
        rb_insert(tree, k)
    return tree


check(lambda keys: to_nested(insert_all(keys).root), [
    (([],), None),
    (([7],), T(7, BLACK)),
    (([1, 2, 3],), T(2, BLACK, T(1, RED), T(3, RED))),
    (([3, 1, 2],), T(2, BLACK, T(1, RED), T(3, RED))),                      # 情況 2 之後接情況 3
    (([5, 10, 15, 20, 25, 30],),                                            # 網站上的小練習
     T(10, BLACK, T(5, BLACK), T(20, RED, T(15, BLACK), T(25, BLACK, None, T(30, RED))))),
    (([40, 20, 60, 10, 30, 50, 70, 25, 35, 27],),                           # 網站圖解的示範：情況 1、2、3 都出現
     T(30, BLACK, T(20, RED, T(10, BLACK), T(25, BLACK, None, T(27, RED))),
       T(40, RED, T(35, BLACK), T(60, BLACK, T(50, RED), T(70, RED))))),
], name="rb_insert（檢查形狀與顏色）")


def insert_and_audit(keys):
    """每插入一個就做一次完整檢查，回傳 (中序走訪, 全部健康嗎, 新節點回傳對了嗎)。"""
    tree, healthy, returned = RBTree(), True, True
    for i, k in enumerate(keys, start=1):
        node = rb_insert(tree, k)
        returned = returned and node is not None and node.key == k
        ok = rb_ok_brute(tree) >= 0 and parents_ok(tree)
        ok = ok and height(tree.root) + 1 <= 2 * math.log2(i + 1) + 1e-9
        healthy = healthy and ok
    return inorder_keys(tree.root), healthy, returned


def make_insert_case(rng):
    n = rng.randint(0, 60)
    keys = rng.sample(range(1000), n)
    style = rng.random()
    if style < 0.2:
        keys.sort()                                     # 排好的
    elif style < 0.4:
        keys.sort(reverse=True)                         # 反過來的
    elif style < 0.5:
        keys.sort()
        keys = keys[::2] + keys[1::2]                   # 跳著插入
    return (keys,)


check(insert_and_audit, random_cases(make_insert_case, lambda keys: (sorted(keys), True, True), count=300),
      name="rb_insert（隨機順序、每一步都檢查）")

# %% [markdown]
# ## 5. 挑戰：有序字典
#
# 紅黑樹最常見的用途，是當作「依照鍵值排好順序」的字典，例如 C++ 的 `std::map`、Java 的 `TreeMap`。
#
# 這一題的情境：有一份名單，每一行的**第一個單字**是一個國家名稱，後面是一個人的名字。請統計每個國家出現幾次，
# 並依照國家名稱的字母順序（Python 字串的比較順序）輸出 `(國家, 次數)` 的串列。
# 這正是 UVa [10420 List of Conquests](https://onlinejudge.org/external/104/10420.pdf) 的題型，也是 CPE 很常見的「統計之後依字母順序輸出」題。
#
# 請用你的紅黑樹完成：每讀到一個國家，先用 `rb_search` 找找看；找到了就把次數加一（可以直接在節點上記一個 `node.count`），
# 找不到就用 `rb_insert` 插入、次數設成 1。最後做一次中序走訪，就是排好的答案。不要用 `dict` 或 `sorted`，讓紅黑樹替你排序。

# %%
def country_counts(lines):
    """lines 是一串字串，每行開頭是國家名稱。回傳依國家名稱排好的 [(國家, 次數), ...]。"""
    ### BEGIN SOLUTION
    tree = RBTree()
    for line in lines:
        country = line.split()[0]
        node = rb_search(tree, country)
        if node is None:
            node = rb_insert(tree, country)
            node.count = 0
        node.count += 1
    result, stack, x = [], [], tree.root
    while stack or x is not None:      # 中序走訪：字母順序由小到大
        while x is not None:
            stack.append(x)
            x = x.left
        x = stack.pop()
        result.append((x.key, x.count))
        x = x.right
    return result
    ### END SOLUTION

# %%
check(country_counts, [
    (([],), []),
    ((["Taiwan Amy Lin"],), [("Taiwan", 1)]),
    ((["Spain Donna Elvira", "England Jane Doe", "Spain Donna Anna"],), [("England", 1), ("Spain", 2)]),
    ((["Japan A", "Italy B", "Japan C", "Brazil D", "Italy E", "Japan F"],), [("Brazil", 1), ("Italy", 2), ("Japan", 3)]),
    ((["Zambia X", "Austria Y", "Mexico Z"],), [("Austria", 1), ("Mexico", 1), ("Zambia", 1)]),
])

COUNTRIES = ["Taiwan", "Japan", "Korea", "Spain", "Italy", "France", "Brazil", "Chile", "Kenya", "Egypt",
             "Norway", "Peru", "India", "Nepal", "Oman", "Fiji", "Mali", "Laos", "Cuba", "Iran"]
NAMES = ["Amy", "Ben", "Chen", "Dora", "Eli", "Fang", "Gus", "Hana"]


def make_country_case(rng):
    k = rng.randint(1, len(COUNTRIES))
    pool = rng.sample(COUNTRIES, k)
    return ([f"{rng.choice(pool)} {rng.choice(NAMES)} {rng.choice(NAMES)}" for _ in range(rng.randint(0, 80))],)


def country_brute(lines):
    from collections import Counter
    return sorted(Counter(line.split()[0] for line in lines).items())


check(country_counts, random_cases(make_country_case, country_brute))

# %% [markdown]
# ## 6. 小實驗：排好的資料
#
# 把 1 到 n 依序插入一般的二元搜尋樹和你的紅黑樹，比較兩者的高度，也和紅黑樹的保證 2 log₂(n + 1) 對照。

# %%
def plain_bst_height(keys):
    """一般的二元搜尋樹（不做任何平衡）依序插入之後的高度。"""
    root = None
    for k in keys:
        node, y, x = Node(k), None, root
        while x is not None:
            y, x = x, (x.left if k < x.key else x.right)
        if y is None:
            root = node
        elif k < y.key:
            y.left = node
        else:
            y.right = node
    return height(root)


try:
    small = insert_all(range(1, 11))
    print("依序插入 1～10 之後的紅黑樹：")
    show(small)
    print()
    for n in [10, 100, 1000, 3000]:
        keys = list(range(1, n + 1))
        rb_h = height(insert_all(keys).root)
        print(f"n = {n:>4}：一般的二元搜尋樹高度 {plain_bst_height(keys):>4}；紅黑樹高度 {rb_h:>2}；保證的上限 2 log₂(n + 1) ≈ {2 * math.log2(n + 1):4.1f}")
except NotImplementedError:
    print("✏️ 先完成上面的 rb_insert（和旋轉），再回來執行這一格。")

# %% [markdown]
# 一般的二元搜尋樹在排好的資料下長成高度 n − 1 的長鏈；紅黑樹的高度則大約是 log₂ n 的一倍半，一直穩穩地待在保證的上限之下。
#
# ## 接下來
#
# - 想多練習有序容器，可以回頭做二元搜尋樹那一章的題目：[98. Validate Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0098_validate_binary_search_tree.py)、[450. Delete Node in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0450_delete_node_in_a_bst.py)。
# - 想讓紅黑樹回答「第 k 小是誰」，請看第 17 章的筆記本 `ch17-augmenting-data-structures.ipynb`。
# - 下一本筆記本是 `ch14-dynamic-programming.ipynb`：把大問題拆成重疊的小問題，記住算過的答案。
