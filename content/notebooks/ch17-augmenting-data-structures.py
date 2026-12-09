# %% [markdown]
# # 擴充資料結構（Augmenting Data Structures）
#
# 搭配網站文章：[擴充資料結構（Augmenting Data Structures）](https://algorithm.sectools.tw/advanced-ds/augmenting/)
#
# 1. 準備：多記一個 `size` 的節點、多記一個 `max` 的區間節點
# 2. 自己寫 `select` 與 `rank`：第 k 小是誰？我排第幾？
# 3. 自己寫 `left_rotate`：旋轉之後，`size` 要怎麼跟著改
# 4. 自己寫 `interval_overlap`：找一個和查詢重疊的區間
# 5. 挑戰：會議室預約（LeetCode 729 My Calendar I）

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：替節點多記一點資訊
#
# 這本筆記本有兩種樹。
#
# - **順序統計樹**：一般的二元搜尋樹，每個節點多記 `size`，也就是「以它為根的子樹有幾個節點」。
#   小幫手 `size(x)` 在 `x` 是 `None` 時回傳 0，寫程式時就不必一直檢查是不是空的。
# - **區間樹**：每個節點存一個閉區間 `[lo, hi]`（兩端都包含），依照 `lo` 排成二元搜尋樹，
#   再多記 `max`，也就是「這棵子樹裡所有區間最晚的結束時間」。
#
# 為了讓程式短一點，這裡的插入都用一般的二元搜尋樹插入，不做紅黑樹的修補；
# 只要把資料打亂再插入，樹就不會太高。網站上說明了，換成紅黑樹時多出來的欄位一樣維護得起來。
# `show` 會把樹橫著印出來：右子樹在上、左子樹在下，把頭往左歪 90 度看，就是平常畫的樣子。

# %%
class Node:
    """順序統計樹的節點：多記 size，代表以它為根的子樹有幾個節點。"""

    def __init__(self, key, left=None, right=None):
        self.key = key
        self.left = left
        self.right = right
        self.size = 1 + size(left) + size(right)

    def __repr__(self):
        return f"Node({self.key}, size={self.size})"


def size(x):
    """空的子樹大小是 0。"""
    return x.size if x is not None else 0


def os_insert(root, key):
    """一般的二元搜尋樹插入，沿路每個節點的 size 加一。回傳根。一樣大的往右放。"""
    y, x = None, root
    while x is not None:
        x.size += 1                     # key 會住進 x 的子樹
        y, x = x, (x.left if key < x.key else x.right)
    if y is None:
        return Node(key)
    if key < y.key:
        y.left = Node(key)
    else:
        y.right = Node(key)
    return root


def build_os(keys):
    root = None
    for k in keys:
        root = os_insert(root, k)
    return root


def balanced_os(sorted_keys):
    """把排好的 key 做成一棵很平衡的順序統計樹（中間的當根）。"""
    if not sorted_keys:
        return None
    m = (len(sorted_keys) - 1) // 2
    return Node(sorted_keys[m], balanced_os(sorted_keys[:m]), balanced_os(sorted_keys[m + 1:]))


def inorder_keys(x):
    return inorder_keys(x.left) + [x.key] + inorder_keys(x.right) if x is not None else []


def show(x, indent=0, label="根"):
    """把樹橫著印出來，每個節點後面附上 size。"""
    if x is None:
        if indent == 0:
            print("（空的樹）")
        return
    show(x.right, indent + 1, "右")
    print("      " * indent + f"{label}─ {x.key} (s={x.size})")
    show(x.left, indent + 1, "左")


class INode:
    """區間樹的節點：閉區間 [lo, hi]，多記 max = 子樹裡最晚的結束時間。"""

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi
        self.left = self.right = None
        self.max = hi

    def __repr__(self):
        return f"[{self.lo}, {self.hi}]"


def it_insert(root, lo, hi):
    """依照左端點 lo 插入區間 [lo, hi]，沿路更新 max。回傳根。"""
    y, x = None, root
    while x is not None:
        x.max = max(x.max, hi)          # 新區間會住進 x 的子樹
        y, x = x, (x.left if lo < x.lo else x.right)
    if y is None:
        return INode(lo, hi)
    if lo < y.lo:
        y.left = INode(lo, hi)
    else:
        y.right = INode(lo, hi)
    return root


def build_it(intervals):
    root = None
    for lo, hi in intervals:
        root = it_insert(root, lo, hi)
    return root


def show_it(x, indent=0, label="根"):
    if x is None:
        if indent == 0:
            print("（空的樹）")
        return
    show_it(x.right, indent + 1, "右")
    print("      " * indent + f"{label}─ [{x.lo}, {x.hi}] (max {x.max})")
    show_it(x.left, indent + 1, "左")


example = balanced_os([8, 15, 21, 27, 33, 40, 46, 52, 59, 64, 71, 78])
show(example)
print()
SCHEDULE = [(1, 4), (3, 9), (6, 7), (9, 12), (11, 14), (13, 22), (16, 18), (20, 21), (24, 28), (26, 30)]
schedule = build_it([SCHEDULE[i] for i in (4, 1, 7, 0, 2, 5, 8, 3, 6, 9)])
show_it(schedule)

# %% [markdown]
# ## 2. `select` 與 `rank`
#
# - `select(x, k)`：回傳以 `x` 為根的子樹裡**第 k 小**的節點（k 從 1 開始，保證 1 ≤ k ≤ `size(x)`）。
#   每到一個節點，先算 `r = size(x.left) + 1`，也就是 x 在這棵子樹裡排第幾：
#   k 剛好等於 r 就是它；k 比較小就往左，k 不變；k 比較大就往右，而且要找的變成第 k − r 小。
# - `rank(root, key)`：回傳 `key` 在整棵樹裡排第幾小（從 1 開始）；`key` 不在樹裡就回傳 `None`。這一題的 key 都不重複。
#   從根往下找 `key`，一路數「有幾個數字比 key 小」：往右走時，x 和它的左子樹都比 key 小，要加進來；
#   往左走時什麼都不用加；找到 key 時，再加上它自己的左子樹和它自己。
#
# 兩個函式都只從根往下走一條路，時間是 O(h)。

# %% site
def select(x, k):
    """回傳以 x 為根的子樹裡第 k 小的節點（k 從 1 開始）。"""
    ### BEGIN SOLUTION
    while True:
        r = size(x.left) + 1            # x 在這棵子樹裡排第 r 小
        if k == r:
            return x
        if k < r:
            x = x.left                  # 答案在左邊，在那裡也是第 k 小
        else:
            k -= r                      # 跳過左子樹和 x 自己，一共 r 個
            x = x.right
    ### END SOLUTION


def rank(root, key):
    """回傳 key 在整棵樹裡排第幾小（從 1 開始）；不在樹裡就回傳 None。"""
    ### BEGIN SOLUTION
    r, x = 0, root
    while x is not None:
        if key < x.key:
            x = x.left                  # x 和右子樹都比 key 大，不用加
        elif key > x.key:
            r += size(x.left) + 1       # x 和左子樹都比 key 小
            x = x.right
        else:
            return r + size(x.left) + 1
    return None
    ### END SOLUTION

# %%
EXAMPLE_KEYS = [8, 15, 21, 27, 33, 40, 46, 52, 59, 64, 71, 78]
check(lambda keys, k: select(balanced_os(keys), k).key, [
    ((EXAMPLE_KEYS, 1), 8),
    ((EXAMPLE_KEYS, 5), 33),
    ((EXAMPLE_KEYS, 7), 46),
    ((EXAMPLE_KEYS, 12), 78),
    (([42], 1), 42),
    (([1, 2, 3, 4, 5, 6, 7], 6), 6),
], name="select（網站上的那棵樹）")
check(lambda keys, key: rank(balanced_os(keys), key), [
    ((EXAMPLE_KEYS, 8), 1),
    ((EXAMPLE_KEYS, 46), 7),
    ((EXAMPLE_KEYS, 78), 12),
    ((EXAMPLE_KEYS, 59), 9),
    ((EXAMPLE_KEYS, 50), None),
    (([], 3), None),
], name="rank（網站上的那棵樹）")


def make_os_case(rng):
    n = rng.randint(1, 60)
    keys = rng.sample(range(200), n)
    k = rng.randint(1, n)
    probe = rng.choice(keys) if rng.random() < 0.7 else rng.randrange(200)
    return (keys, k, probe)


def os_answers(keys, k, probe):
    ordered = sorted(keys)
    return (ordered[k - 1], ordered.index(probe) + 1 if probe in ordered else None)


check(lambda keys, k, probe: (select(build_os(keys), k).key, rank(build_os(keys), probe)),
      random_cases(make_os_case, os_answers), name="select + rank（隨機的樹）")

# %% [markdown]
# ## 3. 旋轉時把 `size` 修好
#
# 紅黑樹修補時會旋轉，旋轉之後 `size` 必須還是對的。寫一個 `left_rotate(x)`：x 的右孩子 y 升上來，
# x 成為 y 的左孩子，y 原本的左子樹 β 改掛到 x 的右邊；回傳這棵子樹新的根 y（父親那邊由呼叫的人接上）。
#
# 想一想哪些節點的 `size` 會變：子樹裡的節點總數沒有變，所以 **y 的新 size 就是 x 原本的 size**；
# x 現在只剩 α、β 和自己，用孩子的 size 重新算一次。其他節點的子樹內容都沒變，不用動。
# 小心順序：要先把 x 原本的 size 交給 y，再重算 x。

# %% site
def left_rotate(x):
    """對 x 左旋（x.right 保證不是 None），回傳新的子樹根，size 要維持正確。"""
    ### BEGIN SOLUTION
    y = x.right
    x.right = y.left                    # β 改掛到 x 的右邊
    y.left = x                          # x 成為 y 的左孩子
    y.size = x.size                     # 整棵子樹的節點數沒變
    x.size = size(x.left) + size(x.right) + 1
    return y
    ### END SOLUTION

# %%
def to_sized(x):
    """把樹變成 (key, size, 左, 右) 的巢狀 tuple，方便比對形狀和 size。"""
    return None if x is None else (x.key, x.size, to_sized(x.left), to_sized(x.right))


def rotate_at(root, key):
    """找到 key 所在的節點，呼叫 left_rotate，再把新的子樹根接回父親底下。"""
    parent, x = None, root
    while x.key != key:
        parent, x = x, (x.left if key < x.key else x.right)
    y = left_rotate(x)
    if parent is None:
        return y
    if parent.left is x:
        parent.left = y
    else:
        parent.right = y
    return root


def rotate_brute(keys, key):
    """標準答案：只看形狀，旋轉之後把每個 size 從頭重算一次。"""
    def shape(x):
        return None if x is None else [x.key, shape(x.left), shape(x.right)]

    def rot(t):
        if t[0] == key:
            k, a, (yk, b, c) = t
            return [yk, [k, a, b], c]
        if key < t[0]:
            return [t[0], rot(t[1]), t[2]]
        return [t[0], t[1], rot(t[2])]

    def sized(t):
        if t is None:
            return None
        left, right = sized(t[1]), sized(t[2])
        return (t[0], 1 + (left[1] if left else 0) + (right[1] if right else 0), left, right)

    return sized(rot(shape(build_os(keys))))


check(lambda keys, key: to_sized(rotate_at(build_os(keys), key)), [
    (([2, 1, 4, 3, 5], 2), (4, 5, (2, 3, (1, 1, None, None), (3, 1, None, None)), (5, 1, None, None))),
    (([1, 2], 1), (2, 2, (1, 1, None, None), None)),
    (([10, 5, 20, 15, 30, 12], 10), rotate_brute([10, 5, 20, 15, 30, 12], 10)),
    (([10, 5, 7, 20], 5), rotate_brute([10, 5, 7, 20], 5)),
], name="left_rotate（固定的例子）")


def make_rotate_case(rng):
    while True:
        keys = rng.sample(range(100), rng.randint(2, 30))
        stack, cands = [build_os(keys)], []
        while stack:
            x = stack.pop()
            if x.right is not None:
                cands.append(x.key)         # 有右孩子的節點才能左旋
            stack += [c for c in (x.left, x.right) if c is not None]
        if cands:
            return (keys, rng.choice(cands))


check(lambda keys, key: to_sized(rotate_at(build_os(keys), key)),
      random_cases(make_rotate_case, rotate_brute), name="left_rotate（隨機的樹）")

# %% [markdown]
# ## 4. `interval_overlap`：找一個重疊的區間
#
# `interval_overlap(root, lo, hi)` 回傳樹裡**任何一個**和查詢區間 `[lo, hi]` 重疊的節點；一個都沒有就回傳 `None`。
# 兩個閉區間 `[a, b]` 和 `[lo, hi]` 重疊，等於 `a <= hi and lo <= b`。
#
# 從根出發，只要目前的節點不重疊，就決定往哪邊走：
# 如果左孩子存在、而且左子樹的 `max` 不小於 `lo`，往左走；否則往右走。走到 `None` 就代表沒有。
#
# 網站上說明了為什麼「往左走了卻沒找到」時，右邊也一定沒有。這裡只走一條路，時間是 O(h)。

# %% site
def overlaps(x, lo, hi):
    """節點 x 的區間和 [lo, hi] 有沒有交集。"""
    return x.lo <= hi and lo <= x.hi


def interval_overlap(root, lo, hi):
    """回傳任何一個和 [lo, hi] 重疊的節點；沒有就回傳 None。"""
    ### BEGIN SOLUTION
    x = root
    while x is not None and not overlaps(x, lo, hi):
        if x.left is not None and x.left.max >= lo:
            x = x.left                  # 左邊有區間撐到 lo 之後
        else:
            x = x.right                 # 左邊全都在 lo 之前結束
    return x
    ### END SOLUTION

# %%
def search_report(intervals, lo, hi):
    """回傳 (有沒有找到, 找到的真的重疊而且在樹裡嗎)。"""
    root = build_it(intervals)
    x = interval_overlap(root, lo, hi)
    if x is None:
        return (False, True)
    return (True, (x.lo, x.hi) in intervals and overlaps(x, lo, hi))


def search_brute(intervals, lo, hi):
    return (any(a <= hi and lo <= b for a, b in intervals), True)


ORDER = [SCHEDULE[i] for i in (4, 1, 7, 0, 2, 5, 8, 3, 6, 9)]
check(lambda lo, hi: interval_overlap(build_it(ORDER), lo, hi), [
    ((23, 23), None),
    ((31, 40), None),
    ((0, 0), None),
], name="interval_overlap（找不到的查詢）")
check(lambda lo, hi: repr(interval_overlap(build_it(ORDER), lo, hi)), [
    ((15, 16), "[13, 22]"),
    ((22, 23), "[13, 22]"),
    ((5, 5), "[3, 9]"),
    ((29, 35), "[26, 30]"),
], name="interval_overlap（網站上的那組區間）")


def make_interval_case(rng):
    intervals = []
    for _ in range(rng.randint(0, 25)):
        a = rng.randint(0, 60)
        intervals.append((a, a + rng.randint(0, 8)))
    lo = rng.randint(-5, 70)
    return (intervals, lo, lo + rng.randint(0, 6))


check(search_report, random_cases(make_interval_case, search_brute, count=400), name="interval_overlap（隨機的區間）")

# %% [markdown]
# ## 5. 挑戰：會議室預約（LeetCode 729 My Calendar I 的題型）
#
# 寫一個 `MyCalendar` 類別。`book(start, end)` 想預約 `[start, end)` 這段時間（含 start、不含 end，start < end 都是整數）：
# 如果和已經成功預約的任何一段重疊，就拒絕並回傳 `False`；否則記下來並回傳 `True`。
#
# 提示：用上面的區間樹。整數的 `[start, end)` 和閉區間 `[start, end - 1]` 包含的時間點完全一樣，
# 所以先用 `interval_overlap` 查查看，沒有重疊再用 `it_insert` 放進去。每次預約都是 O(h)。

# %%
class MyCalendar:
    def __init__(self):
        ### BEGIN SOLUTION
        self.root = None
        ### END SOLUTION

    def book(self, start, end):
        ### BEGIN SOLUTION
        if interval_overlap(self.root, start, end - 1) is not None:
            return False                # 和某個已經預約的時段撞到了
        self.root = it_insert(self.root, start, end - 1)
        return True
        ### END SOLUTION

# %%
def run_calendar(requests):
    cal = MyCalendar()
    return [cal.book(s, e) for s, e in requests]


def calendar_brute(requests):
    booked, out = [], []
    for s, e in requests:
        ok = all(e <= a or b <= s for a, b in booked)
        out.append(ok)
        if ok:
            booked.append((s, e))
    return out


check(run_calendar, [
    (([(3, 8), (6, 9), (8, 12)],), [True, False, True]),          # 8 結束和 8 開始不算撞到
    (([(5, 6), (5, 6), (4, 5), (6, 7)],), [True, False, True, True]),
    (([(0, 100), (50, 51), (100, 101), (-5, 0)],), [True, False, True, True]),
    (([],), []),
], name="MyCalendar（手算的例子）")


def make_calendar_case(rng):
    reqs = []
    for _ in range(rng.randint(0, 40)):
        s = rng.randint(0, 100)
        reqs.append((s, s + rng.randint(1, 12)))
    return (reqs,)


check(run_calendar, random_cases(make_calendar_case, calendar_brute, count=300), name="MyCalendar（隨機的預約）")

# %% [markdown]
# ## 接下來
#
# - LeetCode：[729. My Calendar I](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0729_my_calendar_i.py)
# - 想再練習順序統計，可以回頭用 `select` 的想法重寫 LeetCode 230（第 k 小的元素）：只要每個節點多記子樹大小，就不必走訪整棵樹。
# - 下一本筆記本是 `ch18-b-trees.ipynb`：一個節點裡放很多個 key，讓樹變得又矮又胖，適合放在硬碟上。
