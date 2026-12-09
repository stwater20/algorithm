# %% [markdown]
# # 二元搜尋樹（Binary Search Tree）
#
# 搭配網站文章：[二元搜尋樹（Binary Search Tree）](https://algorithm.sectools.tw/data-structures/binary-search-trees/)
#
# 1. 準備：節點、畫樹的小幫手，看看搜尋怎麼走
# 2. 自己寫 `insert` 與 `inorder`
# 3. 自己寫 `minimum` 與 `successor`：下一個比較大的是誰
# 4. 自己寫 `delete`：三種情況
# 5. 挑戰：檢查一棵樹是不是二元搜尋樹（LeetCode 98）
# 6. 小實驗：排好的順序和打亂的順序，樹各有多高

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：節點與畫樹的小幫手
#
# 每個節點記得自己的 `key` 和左右孩子。為了讓程式短一點，這本筆記本的函式都採用
# 「傳入一棵子樹的根、回傳處理完之後的根」的寫法，節點不另外記父節點。
#
# `show` 會把樹橫著印出來：**右子樹在上、左子樹在下**，每往右縮排一層，就代表往下一層。
# 把頭往左歪 90 度看，就是平常畫的樣子。

# %%
from collections import deque


class Node:
    def __init__(self, key, left=None, right=None):
        self.key = key
        self.left = left
        self.right = right

    def __repr__(self):
        return f"Node({self.key})"


def show(root, indent=0, label="根"):
    """把樹橫著印出來：右子樹在上、左子樹在下。"""
    if root is None:
        if indent == 0:
            print("（空的樹）")
        return
    show(root.right, indent + 1, "右")
    print("      " * indent + f"{label}─ {root.key}")
    show(root.left, indent + 1, "左")


def from_nested(t):
    """用 (key, 左, 右) 這種巢狀 tuple 做出一棵樹；單獨一個數字代表葉子，None 代表空的。"""
    if t is None:
        return None
    if not isinstance(t, tuple):
        return Node(t)
    key, left, right = t
    return Node(key, from_nested(left), from_nested(right))


def to_nested(root):
    """from_nested 的反方向：把樹變回巢狀 tuple，方便比對形狀。"""
    if root is None:
        return None
    if root.left is None and root.right is None:
        return root.key
    return (root.key, to_nested(root.left), to_nested(root.right))


def height(root):
    """樹高：從根往下最長的路徑有幾條邊（空樹是 -1）。一層一層往下數，長鏈也不怕遞迴太深。"""
    h, level = -1, [root] if root is not None else []
    while level:
        h += 1
        level = [c for x in level for c in (x.left, x.right) if c is not None]
    return h


def search_trace(root, key):
    """一邊搜尋一邊把走過的路印出來。"""
    x, steps = root, 0
    while x is not None:
        steps += 1
        if key == x.key:
            print(f"  {key} == {x.key}，找到了！一共比較 {steps} 次。")
            return x
        go_left = key < x.key
        print(f"  {key} {'<' if go_left else '>'} {x.key}，往{'左' if go_left else '右'}走")
        x = x.left if go_left else x.right
    print(f"  走到空的地方了，{key} 不在樹裡（比較了 {steps} 次）。")
    return None


# ---- 下面三個是測試用的小幫手，不依賴你等一下要寫的函式 ----
def build_reference(keys):
    """把 keys 依序插入一棵空樹（一樣大的往右放）。"""
    root = None
    for k in keys:
        if root is None:
            root = Node(k)
            continue
        x = root
        while True:
            side = "left" if k < x.key else "right"
            if getattr(x, side) is None:
                setattr(x, side, Node(k))
                break
            x = getattr(x, side)
    return root


def inorder_reference(root):
    """用自己的堆疊做中序走訪。"""
    out, stack, x = [], [], root
    while stack or x is not None:
        while x is not None:
            stack.append(x)
            x = x.left
        x = stack.pop()
        out.append(x.key)
        x = x.right
    return out


def nodes_of(root):
    """樹上所有的節點（順序不重要）。"""
    out, todo = [], [root] if root is not None else []
    while todo:
        x = todo.pop()
        out.append(x)
        todo += [c for c in (x.left, x.right) if c is not None]
    return out


example = from_nested((50, (30, (18, None, 25), (41, 36, 47)), (72, (61, None, 66), 85)))
show(example)
print("高度：", height(example))
print("找 47：")
search_trace(example, 47)
print("找 44：")
search_trace(example, 44)

# %% [markdown]
# ## 2. 自己寫 `insert` 與 `inorder`
#
# **插入**就是「搜尋到找不到為止」：從根往下走，比較小往左、其他往右，走到空的地方，就把新節點掛上去。
# 樹是空的時候，新節點直接成為根。這裡約定**一樣大的往右放**。
#
# **中序走訪**是：先走完左子樹，再記下自己，最後走右子樹。對二元搜尋樹來說，結果一定是由小到大排好的。
#
# 提示：`insert` 用迴圈寫，就算資料排好、樹長成長鏈也不會遇到遞迴深度的限制。
# 迴圈裡讓 `y` 一直跟在 `x` 後面一步；`x` 掉出樹外時，`y` 就是新節點的父親。

# %% site
def insert(root, key):
    """把 key 插入以 root 為根的二元搜尋樹，回傳插入後的根。一樣大的數字往右放。"""
    ### BEGIN SOLUTION
    y, x = None, root
    while x is not None:                # 沿著搜尋的路往下走
        y, x = x, (x.left if key < x.key else x.right)
    if y is None:
        return Node(key)                # 空樹：新節點就是根
    if key < y.key:
        y.left = Node(key)              # 掛在 y 的左邊
    else:
        y.right = Node(key)             # 一樣大的也往右放
    return root
    ### END SOLUTION


def inorder(root):
    """回傳中序走訪得到的 key 串列：左子樹、自己、右子樹。"""
    ### BEGIN SOLUTION
    result = []

    def walk(x):
        if x is None:
            return
        walk(x.left)
        result.append(x.key)            # 左邊都記完了，才記自己
        walk(x.right)

    walk(root)
    return result
    ### END SOLUTION

# %%
def build(keys):
    """把 keys 依序插入一棵空樹。"""
    root = None
    for k in keys:
        root = insert(root, k)
    return root


check(lambda keys: to_nested(build(keys)), [
    (([],), None),
    (([7],), 7),
    (([50, 30, 72, 18, 41],), (50, (30, 18, 41), 72)),
    (([1, 2, 3],), (1, None, (2, None, 3))),
    (([5, 5],), (5, None, 5)),
], name="insert（檢查樹的形狀）")
check(lambda keys: inorder(build(keys)), [
    (([],), []),
    (([50, 30, 72, 18, 41, 61, 85],), [18, 30, 41, 50, 61, 72, 85]),
    (([3, 1, 3, 2, 1],), [1, 1, 2, 3, 3]),
], name="insert + inorder")
check(lambda keys: inorder(build(keys)),
      random_cases(lambda rng: ([rng.randint(0, 50) for _ in range(rng.randint(0, 40))],), sorted),
      name="insert + inorder")

# %% [markdown]
# ## 3. `minimum` 與 `successor`
#
# - `minimum(root)`：一路往左走到底，回傳最小的 key；樹是空的就回傳 `None`。
# - `successor(root, key)`：回傳樹裡「比 `key` 大的數字中最小的那一個」；沒有的話回傳 `None`。`key` 不一定在樹裡。
#
# 網站上介紹了「有右子樹就找右子樹的最小值，沒有就往上爬」的做法，那需要父節點。
# 沒有父節點也有辦法：從根往下走，每次**往左轉**的時候，當下的節點都比 `key` 大，是一個候選人；
# 一路走到底，最後一個候選人就是答案。想一想，為什麼往右轉的節點一定不是答案？

# %% site
def minimum(root):
    """回傳樹裡最小的 key；空樹回傳 None。"""
    ### BEGIN SOLUTION
    if root is None:
        return None
    x = root
    while x.left is not None:           # 一路往左走到底
        x = x.left
    return x.key
    ### END SOLUTION


def successor(root, key):
    """回傳樹裡比 key 大的數字中最小的那一個；沒有的話回傳 None。"""
    ### BEGIN SOLUTION
    best = None
    x = root
    while x is not None:
        if key < x.key:
            best = x.key                # x 比 key 大，是候選人；更好的候選人只可能在左邊
            x = x.left
        else:
            x = x.right                 # x 不比 key 大，答案一定在右邊
    return best
    ### END SOLUTION

# %%
check(minimum, [((None,), None), ((example,), 18), ((from_nested((5, None, 9)),), 5)])
check(successor, [
    ((example, 30), 36),                # 有右子樹：右子樹裡最小的
    ((example, 47), 50),                # 沒有右子樹：最後一次往左轉的祖先
    ((example, 25), 30),
    ((example, 85), None),              # 最大的沒有後繼
    ((example, 44), 47),                # key 不在樹裡也可以問
    ((example, 0), 18),
    ((None, 3), None),
])


def make_successor_case(rng):
    keys = rng.sample(range(100), rng.randint(0, 25))
    return (build_reference(keys), rng.randint(-5, 105))


def successor_brute(root, key):
    bigger = [k for k in inorder_reference(root) if k > key]
    return min(bigger) if bigger else None


check(successor, random_cases(make_successor_case, successor_brute))

# %% [markdown]
# ## 4. 自己寫 `delete`
#
# 刪除一個 key 等於 `key` 的節點 z，回傳刪除後的根；如果樹裡沒有 `key`，樹保持原樣。
#
# 1. **z 沒有左孩子**：讓右子樹接手 z 的位置（回傳 `z.right`）。
# 2. **z 沒有右孩子**：讓左子樹接手 z 的位置（回傳 `z.left`）。
# 3. **左右都有孩子**：找出右子樹裡最小的節點 y（z 的後繼）。
#    - 如果 y 不是 z 的右孩子：先讓 y 的右子樹接手 y 原本的位置，再讓 y 接下 z 的右子樹。
#    - 然後 y 接下 z 的左子樹，y 搬到 z 的位置（回傳 y）。
#
# 請用「把節點 y 整個搬過去」的方式，**不要**把 y 的 key 複製到 z 裡。下面的測試會檢查每個留下來的節點，
# 是不是還住著原本的 key。

# %% site
def delete(root, key):
    """刪除一個 key 等於 key 的節點（如果有的話），回傳刪除後的根。"""
    ### BEGIN SOLUTION
    if root is None:
        return None                     # key 不在樹裡
    if key < root.key:                  # 往左子樹裡刪
        root.left = delete(root.left, key)
    elif key > root.key:                # 往右子樹裡刪
        root.right = delete(root.right, key)
    elif root.left is None:             # 情況一：沒有左孩子
        return root.right
    elif root.right is None:            # 情況二：沒有右孩子
        return root.left
    else:                               # 情況三：請後繼 y 來接手
        parent, y = root, root.right
        while y.left is not None:       # 右子樹裡一路往左走到底
            parent, y = y, y.left
        if parent is not root:          # y 不是 z 的右孩子
            parent.left = y.right       # y 的右子樹接手 y 原本的位置
            y.right = root.right        # y 接下 z 的右子樹
        y.left = root.left              # y 接下 z 的左子樹
        return y                        # y 搬到 z 的位置
    return root
    ### END SOLUTION

# %%
def delete_shape(t, key):
    return to_nested(delete(from_nested(t), key))


check(delete_shape, [
    ((50, 50), None),                                                   # 只有根
    (((50, (30, 18, 41), 72), 18), (50, (30, None, 41), 72)),           # 葉子
    (((50, (30, None, 41), 72), 30), (50, 41, 72)),                     # 沒有左孩子
    (((50, (30, 18, None), 72), 30), (50, 18, 72)),                     # 沒有右孩子
    (((50, (30, 18, 41), (72, None, 85)), 50), (72, (30, 18, 41), 85)),  # 後繼剛好是右孩子
    (((50, 30, (80, (60, None, 70), 90)), 50), (60, 30, (80, 70, 90))),  # 後繼在更深的地方
    (((50, 30, 72), 99), (50, 30, 72)),                                 # 不在樹裡
], name="delete（檢查形狀）")


def delete_works(keys, removes):
    """依序刪除 removes，檢查：中序走訪正確、節點沒有被「複製 key」。"""
    root = build_reference(keys)
    owner = {id(x): x.key for x in nodes_of(root)}
    for k in removes:
        root = delete(root, k)
    left = nodes_of(root)
    same_keys = all(owner.get(id(x)) == x.key for x in left)
    return inorder_reference(root), same_keys


def make_delete_case(rng):
    keys = rng.sample(range(60), rng.randint(0, 30))
    removes = [rng.choice(keys) if keys and rng.random() < 0.8 else rng.randint(0, 59) for _ in range(rng.randint(0, 15))]
    return (keys, removes)


check(delete_works, random_cases(make_delete_case, lambda keys, removes: (sorted(set(keys) - set(removes)), True)),
      name="delete（隨機插入與刪除）")

# %% [markdown]
# ## 5. 挑戰：這是一棵二元搜尋樹嗎？
#
# 給你一棵二元樹，判斷它是不是一棵**嚴格**的二元搜尋樹：每個節點左子樹裡的 key 都比它小，右子樹裡的都比它大（不允許一樣大）。
# 這正是 LeetCode [98. Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) 的題型。
#
# 小心網站上提過的陷阱：只檢查「左孩子比我小、右孩子比我大」是不夠的。
# 提示：往下走的時候，帶著「這棵子樹裡的 key 必須落在哪個範圍」一起走。往左走時，上限變成目前的 key；往右走時，下限變成目前的 key。

# %%
def is_valid_bst(root):
    """root 是一棵嚴格的二元搜尋樹就回傳 True，否則回傳 False。空樹算是。"""
    ### BEGIN SOLUTION
    def ok(x, low, high):               # x 子樹裡的每個 key 都必須落在 (low, high) 之間
        if x is None:
            return True
        if (low is not None and x.key <= low) or (high is not None and x.key >= high):
            return False
        return ok(x.left, low, x.key) and ok(x.right, x.key, high)

    return ok(root, None, None)
    ### END SOLUTION

# %%
check(lambda t: is_valid_bst(from_nested(t)), [
    ((None,), True),
    ((7,), True),
    (((50, (30, 18, 41), 72),), True),
    (((50, (30, 20, 60), 70),), False),     # 60 跑進了 50 的左子樹
    (((5, 5, None),), False),               # 不允許一樣大
    (((5, None, 5),), False),
    (((10, 5, (15, 6, 20)),), False),       # 6 跑進了 10 的右子樹
], name="is_valid_bst")


def random_shape(rng, n):
    """隨機長出 n 個節點的二元樹，key 之後再填。"""
    if n == 0:
        return None
    root = Node(None)
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = Node(None)
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def make_valid_case(rng):
    n = rng.randint(0, 15)
    root = random_shape(rng, n)
    keys = sorted(rng.sample(range(40), n))
    if rng.random() < 0.5:                   # 一半的機會：照中序填入排好的 key，一定合法
        stack, x, i = [], root, 0
        while stack or x is not None:
            while x is not None:
                stack.append(x)
                x = x.left
            x = stack.pop()
            x.key, i = keys[i], i + 1
            x = x.right
    else:                                    # 另一半：隨便亂填，可能合法也可能不合法
        for x in nodes_of(root):
            x.key = rng.randint(0, 12)
    return (root,)


def valid_brute(root):
    keys = inorder_reference(root)
    return all(a < b for a, b in zip(keys, keys[1:]))


check(is_valid_bst, random_cases(make_valid_case, valid_brute))

# %% [markdown]
# ## 6. 小實驗：樹會長多高？
#
# 把 1 到 n 分別用「排好的順序」和「打亂的順序」插入，比較樹的高度。打亂的順序做 20 次取平均。

# %%
import math

try:
    for n in [10, 100, 500, 1000]:
        sorted_h = height(build(range(1, n + 1)))
        heights = []
        for _ in range(20):
            keys = list(range(1, n + 1))
            random.shuffle(keys)
            heights.append(height(build(keys)))
        avg = sum(heights) / len(heights)
        print(f"n = {n:>4}：排好的順序高度 {sorted_h:>4}；打亂的順序平均高度 {avg:5.1f}（最高 {max(heights)}）；log₂ n ≈ {math.log2(n):4.1f}")
except NotImplementedError:
    print("✏️ 先完成上面的 insert，再回來執行這一格。")

# %% [markdown]
# 排好的順序讓樹長成一條鏈，高度永遠是 n − 1；打亂的順序，高度只有 log₂ n 的兩三倍左右，而且增加得非常緩慢。
# 真實世界的資料常常是排好或幾乎排好的，所以下一章要學會讓樹「自己保持平衡」。
#
# ## 接下來
#
# - LeetCode：[98. Validate Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0098_validate_binary_search_tree.py)、[230. Kth Smallest Element in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0230_kth_smallest_element_in_a_bst.py)、[450. Delete Node in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0450_delete_node_in_a_bst.py)、[701. Insert into a Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0701_insert_into_a_binary_search_tree.py)
# - 下一本筆記本是 `ch13-red-black-trees.ipynb`：替節點塗上顏色，讓樹永遠不會長歪。
