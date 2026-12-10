# %% [markdown]
# # データ構造の拡張（Augmenting Data Structures）
#
# サイトの解説記事：[データ構造の拡張（Augmenting Data Structures）](https://algorithm.sectools.tw/ja/advanced-ds/augmenting/)
#
# 1. 準備：`size` を書き足したノードと、`max` を書き足した区間のノード
# 2. `select` と `rank` を自分で書く：k 番目に小さいのは誰？ 自分は何番目？
# 3. `left_rotate` を自分で書く：回転のあと、`size` をどう直すか
# 4. `interval_overlap` を自分で書く：クエリと重なる区間を 1 つ見つける
# 5. チャレンジ：会議室の予約（LeetCode 729 My Calendar I）

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：ノードに情報を少し書き足す
#
# このノートブックには 2 種類の木が出てきます。
#
# - **順序統計木**：ふつうの二分探索木で、各ノードに `size`、つまり「そのノードを根とする部分木のノード数」を書き足します。
#   小道具 `size(x)` は `x` が `None` のとき 0 を返すので、プログラムを書くときにいちいち空かどうかを確かめる必要がありません。
# - **区間木**：各ノードに閉区間 `[lo, hi]`（両端を含む）を 1 つ入れ、`lo` の順に二分探索木として並べたうえで、
#   `max`、つまり「この部分木にあるすべての区間の中でいちばん遅い終了時刻」を書き足します。
#
# プログラムを短くするため、ここでの挿入はどれもふつうの二分探索木の挿入で、赤黒木の修正はしません。
# データをシャッフルしてから挿入すれば、木はそれほど高くなりません。赤黒木に替えても、書き足したフィールドが同じように維持できることはサイトで説明しています。
# `show` は木を横向きに表示します。右部分木が上、左部分木が下で、頭を左に 90 度かたむけて見ると、ふだん描く木の形になります。

# %%
class Node:
    """順序統計木のノード：size を書き足して、自分を根とする部分木のノード数を表します。"""

    def __init__(self, key, left=None, right=None):
        self.key = key
        self.left = left
        self.right = right
        self.size = 1 + size(left) + size(right)

    def __repr__(self):
        return f"Node({self.key}, size={self.size})"


def size(x):
    """空の部分木の大きさは 0 です。"""
    return x.size if x is not None else 0


def os_insert(root, key):
    """ふつうの二分探索木の挿入で、道筋の各ノードの size に 1 を足します。根を返します。同じ大きさのものは右へ置きます。"""
    y, x = None, root
    while x is not None:
        x.size += 1                     # key は x の部分木に入る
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
    """ソート済みの key から、よくバランスのとれた順序統計木を作ります（真ん中を根にします）。"""
    if not sorted_keys:
        return None
    m = (len(sorted_keys) - 1) // 2
    return Node(sorted_keys[m], balanced_os(sorted_keys[:m]), balanced_os(sorted_keys[m + 1:]))


def inorder_keys(x):
    return inorder_keys(x.left) + [x.key] + inorder_keys(x.right) if x is not None else []


def show(x, indent=0, label="根"):
    """木を横向きに表示し、各ノードのうしろに size を添えます。"""
    if x is None:
        if indent == 0:
            print("（空の木）")
        return
    show(x.right, indent + 1, "右")
    print("      " * indent + f"{label}─ {x.key} (s={x.size})")
    show(x.left, indent + 1, "左")


class INode:
    """区間木のノード：閉区間 [lo, hi] に、max = 部分木の中でいちばん遅い終了時刻を書き足します。"""

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi
        self.left = self.right = None
        self.max = hi

    def __repr__(self):
        return f"[{self.lo}, {self.hi}]"


def it_insert(root, lo, hi):
    """左端 lo の順に区間 [lo, hi] を挿入し、道筋の max を更新します。根を返します。"""
    y, x = None, root
    while x is not None:
        x.max = max(x.max, hi)          # 新しい区間は x の部分木に入る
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
            print("（空の木）")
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
# ## 2. `select` と `rank`
#
# - `select(x, k)`：`x` を根とする部分木の中で **k 番目に小さい**ノードを返します（k は 1 から数え、1 ≤ k ≤ `size(x)` が保証されています）。
#   ノードに着くたびに、まず `r = size(x.left) + 1`、つまり x がこの部分木で何番目かを計算します。
#   k がちょうど r ならそれが答え、k のほうが小さければ k はそのままで左へ、k のほうが大きければ右へ進み、探すのは k − r 番目に小さいものになります。
# - `rank(root, key)`：`key` が木全体で何番目に小さいか（1 から数えます）を返します。`key` が木の中になければ `None` を返します。この問題の key に重複はありません。
#   根から下りて `key` を探しながら、「key より小さい数がいくつあるか」を数えます。右へ進むときは、x とその左部分木がすべて key より小さいので足し込みます。
#   左へ進むときは何も足しません。key が見つかったら、その左部分木と自分自身を足します。
#
# どちらの関数も根から下りる 1 本の道をたどるだけなので、時間は O(h) です。

# %% site
def select(x, k):
    """x を根とする部分木の中で k 番目に小さいノードを返します（k は 1 から数えます）。"""
    ### BEGIN SOLUTION
    while True:
        r = size(x.left) + 1            # x はこの部分木で r 番目に小さい
        if k == r:
            return x
        if k < r:
            x = x.left                  # 答えは左にあり、そこでも k 番目に小さい
        else:
            k -= r                      # 左部分木と x 自身、計 r 個を飛ばす
            x = x.right
    ### END SOLUTION


def rank(root, key):
    """key が木全体で何番目に小さいか（1 から数えます）を返します。木の中になければ None を返します。"""
    ### BEGIN SOLUTION
    r, x = 0, root
    while x is not None:
        if key < x.key:
            x = x.left                  # x と右部分木は key より大きいので、足さない
        elif key > x.key:
            r += size(x.left) + 1       # x と左部分木はどれも key より小さい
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
], name="select（サイトの木）")
check(lambda keys, key: rank(balanced_os(keys), key), [
    ((EXAMPLE_KEYS, 8), 1),
    ((EXAMPLE_KEYS, 46), 7),
    ((EXAMPLE_KEYS, 78), 12),
    ((EXAMPLE_KEYS, 59), 9),
    ((EXAMPLE_KEYS, 50), None),
    (([], 3), None),
], name="rank（サイトの木）")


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
      random_cases(make_os_case, os_answers), name="select + rank（ランダムな木）")

# %% [markdown]
# ## 3. 回転のときに `size` を直す
#
# 赤黒木は修正のときに回転するので、回転のあとも `size` が正しくなければなりません。`left_rotate(x)` を書きましょう。x の右の子 y が上がり、
# x は y の左の子になり、y の元の左部分木 β は x の右につなぎ直されます。この部分木の新しい根 y を返します（親の側は呼び出した人がつなぎます）。
#
# どのノードの `size` が変わるかを考えてみましょう。部分木のノードの総数は変わらないので、**y の新しい size は x の元の size** です。
# x にはいま α、β と自分しか残っていないので、子の size から計算し直します。ほかのノードは部分木の中身が変わらないので、触る必要はありません。
# 順番に気をつけてください。先に x の元の size を y に渡してから、x を計算し直します。

# %% site
def left_rotate(x):
    """x を左回転し（x.right は None でないことが保証されています）、新しい部分木の根を返します。size は正しく保ってください。"""
    ### BEGIN SOLUTION
    y = x.right
    x.right = y.left                    # β を x の右につなぎ直す
    y.left = x                          # x が y の左の子になる
    y.size = x.size                     # 部分木全体のノード数は変わらない
    x.size = size(x.left) + size(x.right) + 1
    return y
    ### END SOLUTION

# %%
def to_sized(x):
    """木を (key, size, 左, 右) の入れ子のタプルにして、形と size を比べやすくします。"""
    return None if x is None else (x.key, x.size, to_sized(x.left), to_sized(x.right))


def rotate_at(root, key):
    """key のあるノードを見つけて left_rotate を呼び、新しい部分木の根を親の下につなぎ直します。"""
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
    """模範解答：形だけを見て回転し、そのあと size をすべて一から計算し直します。"""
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
], name="left_rotate（決まった例）")


def make_rotate_case(rng):
    while True:
        keys = rng.sample(range(100), rng.randint(2, 30))
        stack, cands = [build_os(keys)], []
        while stack:
            x = stack.pop()
            if x.right is not None:
                cands.append(x.key)         # 左回転できるのは右の子があるノードだけ
            stack += [c for c in (x.left, x.right) if c is not None]
        if cands:
            return (keys, rng.choice(cands))


check(lambda keys, key: to_sized(rotate_at(build_os(keys), key)),
      random_cases(make_rotate_case, rotate_brute), name="left_rotate（ランダムな木）")

# %% [markdown]
# ## 4. `interval_overlap`：重なる区間を 1 つ見つける
#
# `interval_overlap(root, lo, hi)` は、クエリ区間 `[lo, hi]` と重なるノードを木の中から**どれか 1 つ**返します。1 つもなければ `None` を返します。
# 2 つの閉区間 `[a, b]` と `[lo, hi]` が重なるのは、`a <= hi and lo <= b` のときです。
#
# 根から出発し、いまのノードが重ならない限り、どちらへ進むかを決めます。
# 左の子があり、しかも左部分木の `max` が `lo` 以上なら左へ、そうでなければ右へ進みます。`None` に着いたら、重なる区間はありません。
#
# 「左へ進んだのに見つからない」とき右にも必ずない理由は、サイトで説明しています。ここでは 1 本の道をたどるだけなので、時間は O(h) です。

# %% site
def overlaps(x, lo, hi):
    """ノード x の区間と [lo, hi] に共通部分があるかどうか。"""
    return x.lo <= hi and lo <= x.hi


def interval_overlap(root, lo, hi):
    """[lo, hi] と重なるノードをどれか 1 つ返します。なければ None を返します。"""
    ### BEGIN SOLUTION
    x = root
    while x is not None and not overlaps(x, lo, hi):
        if x.left is not None and x.left.max >= lo:
            x = x.left                  # 左に lo 以降まで続く区間がある
        else:
            x = x.right                 # 左はすべて lo より前に終わっている
    return x
    ### END SOLUTION

# %%
def search_report(intervals, lo, hi):
    """(見つかったか, 見つけたものが本当に重なっていて木の中にあるか) を返します。"""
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
], name="interval_overlap（見つからないクエリ）")
check(lambda lo, hi: repr(interval_overlap(build_it(ORDER), lo, hi)), [
    ((15, 16), "[13, 22]"),
    ((22, 23), "[13, 22]"),
    ((5, 5), "[3, 9]"),
    ((29, 35), "[26, 30]"),
], name="interval_overlap（サイトの区間）")


def make_interval_case(rng):
    intervals = []
    for _ in range(rng.randint(0, 25)):
        a = rng.randint(0, 60)
        intervals.append((a, a + rng.randint(0, 8)))
    lo = rng.randint(-5, 70)
    return (intervals, lo, lo + rng.randint(0, 6))


check(search_report, random_cases(make_interval_case, search_brute, count=400), name="interval_overlap（ランダムな区間）")

# %% [markdown]
# ## 5. チャレンジ：会議室の予約（LeetCode 729 My Calendar I のタイプ）
#
# `MyCalendar` クラスを書きます。`book(start, end)` は `[start, end)` の時間帯（start を含み end を含まない。start < end で、どちらも整数）を予約しようとします。
# すでに予約に成功したどれかと重なっていれば断って `False` を返し、そうでなければ記録して `True` を返します。
#
# ヒント：上の区間木を使いましょう。整数の `[start, end)` と閉区間 `[start, end - 1]` は含む時刻がまったく同じなので、
# まず `interval_overlap` で調べて、重なりがなければ `it_insert` で入れます。どの予約も O(h) です。

# %%
class MyCalendar:
    def __init__(self):
        ### BEGIN SOLUTION
        self.root = None
        ### END SOLUTION

    def book(self, start, end):
        ### BEGIN SOLUTION
        if interval_overlap(self.root, start, end - 1) is not None:
            return False                # すでに予約された時間帯とぶつかった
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
    (([(3, 8), (6, 9), (8, 12)],), [True, False, True]),          # 8 に終わるのと 8 に始まるのはぶつからない
    (([(5, 6), (5, 6), (4, 5), (6, 7)],), [True, False, True, True]),
    (([(0, 100), (50, 51), (100, 101), (-5, 0)],), [True, False, True, True]),
    (([],), []),
], name="MyCalendar（手で計算した例）")


def make_calendar_case(rng):
    reqs = []
    for _ in range(rng.randint(0, 40)):
        s = rng.randint(0, 100)
        reqs.append((s, s + rng.randint(1, 12)))
    return (reqs,)


check(run_calendar, random_cases(make_calendar_case, calendar_brute, count=300), name="MyCalendar（ランダムな予約）")

# %% [markdown]
# ## 次に学ぶこと
#
# - LeetCode の解答例（解答のコメントは繁体字中国語です）：[729. My Calendar I](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0729_my_calendar_i.py)
# - 順序統計をもっと練習したい人は、`select` の考え方で LeetCode 230（k 番目に小さい要素）を書き直してみましょう。各ノードに部分木の大きさを書き足しておけば、木全体を走査する必要はありません。
# - 次のノートブックは `ch18-b-trees.ipynb` です。1 つのノードにたくさんの key を入れて木を低く太くし、ディスクに置くのに向いた形にします。
