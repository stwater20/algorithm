# %% [markdown]
# # 赤黒木（Red-Black Tree）
#
# サイトの解説記事：[赤黒木（Red-Black Tree）](https://algorithm.sectools.tw/ja/data-structures/red-black-trees/)
#
# 1. 準備：ノード、色、木を描く小道具
# 2. `check_rb` を自分で書く：赤黒木の健康診断
# 3. `left_rotate` と `right_rotate` を自分で書く
# 4. `rb_insert` を自分で書く：挿入してから、おじの色に応じて修正する
# 5. チャレンジ：赤黒木を順序付き辞書として使い、数を集計してアルファベット順に出力する（CPE のタイプの問題）
# 6. 小さな実験：ソート済みのデータで、ふつうの二分探索木と赤黒木の高さはどれくらい違う？

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備
#
# - 各ノードは `key`、`color`（`RED` か `BLACK`）、`left`、`right`、`parent` を持ちます。
# - 空の子は `None` で表します。これがサイトでいう `nil` の葉で、**`None` はいつも黒として扱います**。`is_red(None)` は `False` です。
# - 回転で根が変わることがあるので、木全体を `RBTree` オブジェクトで包み、`tree.root` を根のノードとします。
# - テストを書きやすくするため、`T(key, color, left, right)` で入れ子のタプルとして木を表し、`from_nested` で本物のノードに変え、`to_nested` で元に戻します。
#
# `show` は木を横向きに表示します（右部分木が上、左部分木が下）。各ノードのうしろには色が書かれます。

# %%
import math

RED, BLACK = "赤", "黒"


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
    """None（nil の葉）はいつも黒として扱います。"""
    return node is not None and node.color == RED


def T(key, color, left=None, right=None):
    """入れ子のタプルで木を表します：(key, 色, 左部分木, 右部分木)。"""
    return (key, color, left, right)


def from_nested(spec):
    """T(...) で表した木を本物のノードにして（parent もつなぎます）、RBTree を返します。"""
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
    """from_nested の逆向きです。"""
    if node is None:
        return None
    return (node.key, node.color, to_nested(node.left), to_nested(node.right))


def show(tree, node="根", indent=0, label="根"):
    """木を横向きに表示します。右部分木が上、左部分木が下です。"""
    if node == "根":
        node = tree.root
        if node is None:
            print("（空の木）")
            return
    if node is None:
        return
    show(tree, node.right, indent + 1, "右")
    print("      " * indent + f"{label}─ {node.key}({node.color})")
    show(tree, node.left, indent + 1, "左")


def rb_search(tree, key):
    """ふつうの二分探索木の探索：key のあるノードを返し、見つからなければ None を返します。"""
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
    """根から下へ伸びるいちばん長い道の辺の数（空の木は -1）。"""
    h, level = -1, [node] if node is not None else []
    while level:
        h += 1
        level = [c for x in level for c in (x.left, x.right) if c is not None]
    return h


example = from_nested(T(20, BLACK, T(10, RED, T(5, BLACK), T(15, BLACK)), T(30, BLACK)))
show(example)

# %% [markdown]
# 下はテストで使う小道具で、このあと書く関数にはどれも頼りません。
#
# - `rb_ok_brute`：いちばん素直な方法で 5 つの規則を確かめます。根から nil までのすべての道を書き出して、1 本ずつ数えます。
# - `parents_ok`：どのノードの `parent` ポインタも正しく指しているかを確かめます。
# - `random_valid_rb`：必ず正しい赤黒木をランダムに作ります。

# %%
def all_paths(node):
    """node から nil までのすべての道（ノードのリスト）を書き出します。"""
    if node is None:
        return [[]]
    return [[node] + p for child in (node.left, node.right) for p in all_paths(child)]


def rb_ok_brute(tree):
    """正しければ「根から nil までの各道にある黒いノードの数」を、正しくなければ -1 を返します。"""
    keys = inorder_keys(tree.root)
    if any(a >= b for a, b in zip(keys, keys[1:])):
        return -1                                       # 左が小さく右が大きい
    if is_red(tree.root):
        return -1                                       # 根は黒
    counts = set()
    for path in all_paths(tree.root):
        if any(x.color not in (RED, BLACK) for x in path):
            return -1                                   # 赤か黒のどちらかだけ
        if any(is_red(a) and is_red(b) for a, b in zip(path, path[1:])):
            return -1                                   # 赤どうしがつながっている
        counts.add(sum(1 for x in path if x.color == BLACK))
    return counts.pop() if len(counts) == 1 else -1     # どの道も黒の数が同じでなければならない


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
    """正しい赤黒木をランダムに作ります（形も色もランダム）。key は通りがけ順に 0, 10, 20, …… と入れます。"""
    def black(b):                                       # 根が黒で、どの道にも（自分を含めて）黒が b 個
        return [BLACK, any_color(b - 1), any_color(b - 1)]

    def any_color(b):                                   # 根は赤でも黒でもよく、どの道にも黒が b 個
        if b == 0:
            return [RED, None, None] if rng.random() < 0.4 else None
        if rng.random() < 0.35:
            return [RED, black(b), black(b)]            # 赤いノードの子は必ず黒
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
# ## 2. `check_rb` を自分で書く
#
# 赤黒木の健康診断をする関数を書きます。`tree` が正しい赤黒木（左が小さく右が大きい、色は赤と黒だけ、根は黒、赤はつながらない、
# どの道も黒の数が同じ）なら、「根から nil まで下りるどの道にもある黒いノードの数」を返します（根は数え、nil は数えません。根が黒なら、
# この数はサイトで定義した黒高さ bh(根) とちょうど同じになります）。どれか 1 つでも規則が破られていれば `-1` を返します。空の木なら 0 を返します。
#
# ヒント：再帰の小道具 `walk(x, low, high)` を書いて、`x` を根とする部分木の「各道にある黒の数」を返し、問題があれば -1 を返すようにしましょう。
# 左右の数が同じなら健康です。`low` と `high` は左が小さく右が大きいことの確認に使います（二分探索木のノートブックのチャレンジ問題と同じです）。

# %% site
def check_rb(tree):
    """正しい赤黒木なら根から nil までの各道にある黒いノードの数を、正しくなければ -1 を返します。"""
    ### BEGIN SOLUTION
    def walk(x, low, high):
        if x is None:
            return 0                                    # nil：黒だが数に入れない
        if x.color not in (RED, BLACK):
            return -1                                   # 規則 1
        if (low is not None and x.key <= low) or (high is not None and x.key >= high):
            return -1                                   # 左が小さく右が大きい並びが崩れている
        if is_red(x) and (is_red(x.left) or is_red(x.right)):
            return -1                                   # 規則 4：赤どうしがつながっている
        a = walk(x.left, low, x.key)
        b = walk(x.right, x.key, high)
        if a < 0 or b < 0 or a != b:
            return -1                                   # 規則 5：左右で黒の数が違う
        return a + (1 if x.color == BLACK else 0)

    if is_red(tree.root):
        return -1                                       # 規則 2：根は黒
    return walk(tree.root, None, None)
    ### END SOLUTION

# %%
check(lambda spec: check_rb(from_nested(spec)), [
    ((None,), 0),
    ((T(7, BLACK),), 1),
    ((T(7, RED),), -1),                                                     # 根が赤
    ((T(20, BLACK, T(10, RED, T(5, BLACK), T(15, BLACK)), T(30, BLACK)),), 2),
    ((T(10, BLACK, T(5, RED), T(20, RED, None, T(30, RED))),), -1),         # サイトの練習問題（A）：赤どうしがつながっている
    ((T(10, BLACK, T(5, BLACK), T(20, BLACK, None, T(30, BLACK))),), -1),   # サイトの練習問題（B）：黒の数がそろっていない
    ((T(10, BLACK, T(5, BLACK), T(20, BLACK, None, T(30, RED))),), 2),      # 30 を赤にすれば正しくなる
    ((T(10, BLACK, T(20, RED), T(30, RED)),), -1),                          # 左が小さく右が大きい並びが崩れている
    ((T(10, BLACK, T(5, "青")),), -1),                                      # おかしな色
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
    if nodes and rng.random() < 0.6:                    # 6 割の確率で少しいたずらする
        x = rng.choice(nodes)
        if rng.random() < 0.7:
            x.color = RED if x.color == BLACK else BLACK    # 色を変える
        else:
            y = rng.choice(nodes)
            x.key, y.key = y.key, x.key                     # 2 つの key を入れ替える
    return (tree,)


check(check_rb, random_cases(make_rb_case, rb_ok_brute, count=400))

# %% [markdown]
# ## 3. 回転を自分で書く
#
# - `left_rotate(tree, x)`：x の右の子 y が上がり、x は y の左の子になり、y の元の左部分木は x の右につなぎ直されます。
# - `right_rotate(tree, x)`：左右を入れ替えた鏡写しです。
#
# 3 つのことを忘れないでください。β の `parent` を x に変えること、y が親の下の x の場所を引き継ぐこと（x が根なら `tree.root` を y に替えます）、
# そして最後に x の `parent` を y にすることです。回転では色を変える必要はありません。

# %% site
def left_rotate(tree, x):
    """x を左回転します。x.right は None でないことが保証されています。"""
    ### BEGIN SOLUTION
    y = x.right
    x.right = y.left                    # β を x の右につなぎ直す
    if y.left is not None:
        y.left.parent = x
    y.parent = x.parent                 # y が親の下の x の場所を引き継ぐ
    if x.parent is None:
        tree.root = y
    elif x is x.parent.left:
        x.parent.left = y
    else:
        x.parent.right = y
    y.left = x                          # x が y の左の子になる
    x.parent = y
    ### END SOLUTION


def right_rotate(tree, x):
    """x を右回転します。x.left は None でないことが保証されています。"""
    ### BEGIN SOLUTION
    y = x.left
    x.left = y.right                    # β を x の左につなぎ直す
    if y.right is not None:
        y.right.parent = x
    y.parent = x.parent
    if x.parent is None:
        tree.root = y
    elif x is x.parent.right:
        x.parent.right = y
    else:
        x.parent.left = y
    y.right = x                         # x が y の右の子になる
    x.parent = y
    ### END SOLUTION

# %%
def rotate_result(spec, key, direction):
    tree = from_nested(spec)
    x = rb_search(tree, key)
    (left_rotate if direction == "L" else right_rotate)(tree, x)
    return to_nested(tree.root), parents_ok(tree)


def rotate_nested(t, key, direction):
    """入れ子のタプルの上で直接回転します（答え合わせ用）。"""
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
], name="回転")


def make_rotate_case(rng):
    keys = rng.sample(range(100), rng.randint(2, 20))
    tree = RBTree()
    for k in keys:                                      # ふつうの二分探索木の挿入。色は適当に塗る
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


check(rotate_result, random_cases(make_rotate_case, lambda spec, key, d: (rotate_nested(spec, key, d), True)), name="回転")

# %% [markdown]
# ## 4. `rb_insert` を自分で書く
#
# `rb_insert(tree, key)` は `key`（木の中にないことが保証されています）を赤黒木に挿入し、修正を終えたら**新しいノード**を返します。
#
# 1. 第 1 段階はもう書いてあります。`bst_insert(tree, key)` が二分探索木と同じように新しいノード z をぶら下げ、赤く塗り、`parent` を設定して z を返します。
# 2. z の親 p が赤である間（祖父 g は必ずいます）：まず p が g の左の子か右の子かを調べます。おじ u は g のもう一方の子です。
#    - **ケース 1**：u が赤 → p と u を黒に、g を赤に塗り、z = g としてチェックを続けます。
#    - **ケース 2**：u が黒で、z が内側の孫（曲がっている）→ z = p として z を回転し、曲がりをまっすぐにします。
#    - **ケース 3**：u が黒で、一直線に並んでいる → z の親を黒に、g を赤に塗り、g を逆向きに回転します。
# 3. 最後に根を黒く塗ります。
#
# 小道具 `rotate(tree, x, to_left)` を使えば、「左右を 1 回ずつ書く」手間が省けます。p が g の左の子なら、ケース 2 は左回転、ケース 3 は右回転です。
# p が右の子ならちょうど逆になります。ですから先に `left = p is g.left` を求めておき、ケース 2 は `rotate(tree, z, left)`、ケース 3 は `rotate(tree, g, not left)` とします。
#
# テストでは、いろいろな順番のデータを挿入し、**1 つ挿入するたびに `rb_ok_brute` で完全な健康診断をします**。parent ポインタと高さの上限 2 log₂(n + 1) も確かめます。

# %%
def bst_insert(tree, key):
    """第 1 段階（書いてあります）：二分探索木と同じように新しいノードをぶら下げ、赤く塗って返します。"""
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
    """小道具（書いてあります）：to_left が True なら x を左回転、そうでなければ右回転します。"""
    if to_left:
        left_rotate(tree, x)
    else:
        right_rotate(tree, x)


def rb_insert(tree, key):
    """key（木の中にないことが保証されています）を赤黒木 tree に挿入し、修正を終えたら新しいノードを返します。"""
    ### BEGIN SOLUTION
    z = bst_insert(tree, key)           # ふつうに挿入し、z を赤く塗る
    new = z
    while is_red(z.parent):             # 赤どうしがつながっていたら修正する
        p = z.parent
        g = p.parent                    # p は赤なので根ではなく、必ず祖父がいる
        left = p is g.left              # p は祖父の左の子？
        u = g.right if left else g.left     # おじ
        if is_red(u):                   # ケース 1：おじが赤 → 塗り直す
            p.color = u.color = BLACK
            g.color = RED
            z = g                       # 問題を 2 段上へ移す
        else:
            if z is (p.right if left else p.left):
                z = p                   # ケース 2：曲がっている → 親を回転してまっすぐにする
                rotate(tree, z, left)
                p = z.parent
            p.color = BLACK             # ケース 3：一直線 → 塗ってから、祖父を逆向きに回転する
            g.color = RED
            rotate(tree, g, not left)
    tree.root.color = BLACK             # 根はいつも黒く塗る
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
    (([3, 1, 2],), T(2, BLACK, T(1, RED), T(3, RED))),                      # ケース 2 のあとにケース 3
    (([5, 10, 15, 20, 25, 30],),                                            # サイトの練習問題
     T(10, BLACK, T(5, BLACK), T(20, RED, T(15, BLACK), T(25, BLACK, None, T(30, RED))))),
    (([40, 20, 60, 10, 30, 50, 70, 25, 35, 27],),                           # サイトの図解の例：ケース 1、2、3 がすべて出てくる
     T(30, BLACK, T(20, RED, T(10, BLACK), T(25, BLACK, None, T(27, RED))),
       T(40, RED, T(35, BLACK), T(60, BLACK, T(50, RED), T(70, RED))))),
], name="rb_insert（形と色を確認）")


def insert_and_audit(keys):
    """1 つ挿入するたびに完全なチェックをして、(通りがけ順, 全部健康か, 新しいノードを正しく返したか) を返します。"""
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
        keys.sort()                                     # ソート済み
    elif style < 0.4:
        keys.sort(reverse=True)                         # 逆順
    elif style < 0.5:
        keys.sort()
        keys = keys[::2] + keys[1::2]                   # 1 つおきに挿入
    return (keys,)


check(insert_and_audit, random_cases(make_insert_case, lambda keys: (sorted(keys), True, True), count=300),
      name="rb_insert（ランダムな順番で、毎ステップ確認）")

# %% [markdown]
# ## 5. チャレンジ：順序付き辞書
#
# 赤黒木のいちばんよくある使い道は、C++ の `std::map` や Java の `TreeMap` のような「キーの順番に並んだ」辞書です。
#
# この問題の状況はこうです。名簿があり、各行の**最初の単語**が国名で、そのあとに人の名前が続きます。国ごとに何回出てきたかを数え、
# 国名のアルファベット順（Python の文字列の比較順）に `(国名, 回数)` のリストを出力してください。
# これはまさに UVa [10420 List of Conquests](https://onlinejudge.org/external/104/10420.pdf) のタイプの問題です。CPE（台湾の大学生向けプログラミング能力検定）でもよく出る、「集計してアルファベット順に出力する」問題です。
#
# 自分の赤黒木を使って解いてください。国名を 1 つ読むたびに、まず `rb_search` で探します。見つかったら回数を 1 増やし（ノードに直接 `node.count` を記録してかまいません）、
# 見つからなければ `rb_insert` で挿入して回数を 1 にします。最後に通りがけ順で走査すれば、それが並んだ答えです。`dict` や `sorted` は使わず、赤黒木に並べ替えを任せましょう。

# %%
def country_counts(lines):
    """lines は文字列のリストで、各行の先頭は国名です。国名の順に並べた [(国名, 回数), ...] を返します。"""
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
    while stack or x is not None:      # 通りがけ順：アルファベットの小さい順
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
# ## 6. 小さな実験：ソート済みのデータ
#
# 1 から n までを順に、ふつうの二分探索木と自分の赤黒木に挿入して高さを比べ、赤黒木の保証 2 log₂(n + 1) とも見比べます。

# %%
def plain_bst_height(keys):
    """ふつうの二分探索木（バランスを一切とらない）に順に挿入したあとの高さ。"""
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
    print("1〜10 を順に挿入したあとの赤黒木：")
    show(small)
    print()
    for n in [10, 100, 1000, 3000]:
        keys = list(range(1, n + 1))
        rb_h = height(insert_all(keys).root)
        print(f"n = {n:>4}：ふつうの二分探索木の高さ {plain_bst_height(keys):>4}、赤黒木の高さ {rb_h:>2}、保証される上限 2 log₂(n + 1) ≈ {2 * math.log2(n + 1):4.1f}")
except NotImplementedError:
    print("✏️ 先に上の rb_insert（と回転）を完成させてから、このセルを実行してください。")

# %% [markdown]
# ふつうの二分探索木はソート済みのデータで高さ n − 1 の長い鎖になりますが、赤黒木の高さは log₂ n の 1.5 倍ほどで、保証される上限の下にずっとしっかり収まっています。
#
# ## 次に学ぶこと
#
# - 順序付きコンテナをもっと練習したい人は、二分探索木の章の問題に戻ってみましょう（解答のコメントは繁体字中国語です）：[98. Validate Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0098_validate_binary_search_tree.py)、[450. Delete Node in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0450_delete_node_in_a_bst.py)。
# - 赤黒木に「k 番目に小さいのは誰？」と答えさせたい人は、第 17 章のノートブック `ch17-augmenting-data-structures.ipynb` を見てください。
# - 次のノートブックは `ch14-dynamic-programming.ipynb` です。大きな問題を重なり合う小さな問題に分け、計算済みの答えを覚えておきます。
