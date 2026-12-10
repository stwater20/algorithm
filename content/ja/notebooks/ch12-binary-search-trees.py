# %% [markdown]
# # 二分探索木（Binary Search Tree）
#
# サイトの解説記事：[二分探索木（Binary Search Tree）](https://algorithm.sectools.tw/ja/data-structures/binary-search-trees/)
#
# 1. 準備：ノードと木を描く小道具、探索の道筋を見てみる
# 2. `insert` と `inorder` を自分で書く
# 3. `minimum` と `successor` を自分で書く：次に大きいのは誰？
# 4. `delete` を自分で書く：3 つのパターン
# 5. チャレンジ：木が二分探索木かどうかを判定する（LeetCode 98）
# 6. 小さな実験：ソート済みの順番とシャッフルした順番で、木の高さはどれくらい違う？

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：ノードと木を描く小道具
#
# 各ノードは自分の `key` と左右の子を覚えています。プログラムを短くするため、このノートブックの関数はすべて
# 「部分木の根を受け取り、処理したあとの根を返す」という書き方にしていて、ノードは親を覚えていません。
#
# `show` は木を横向きに表示します。**右部分木が上、左部分木が下**で、右へ 1 段字下げするごとに 1 段下の階層を表します。
# 頭を左に 90 度かたむけて見ると、ふだん描く木の形になります。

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
    """木を横向きに表示します。右部分木が上、左部分木が下です。"""
    if root is None:
        if indent == 0:
            print("（空の木）")
        return
    show(root.right, indent + 1, "右")
    print("      " * indent + f"{label}─ {root.key}")
    show(root.left, indent + 1, "左")


def from_nested(t):
    """(key, 左, 右) という入れ子のタプルから木を作ります。数 1 つだけなら葉、None は空を表します。"""
    if t is None:
        return None
    if not isinstance(t, tuple):
        return Node(t)
    key, left, right = t
    return Node(key, from_nested(left), from_nested(right))


def to_nested(root):
    """from_nested の逆向き：木を入れ子のタプルに戻して、形を比べやすくします。"""
    if root is None:
        return None
    if root.left is None and root.right is None:
        return root.key
    return (root.key, to_nested(root.left), to_nested(root.right))


def height(root):
    """木の高さ：根から下へ伸びるいちばん長い道の辺の数（空の木は -1）。1 段ずつ数えるので、長い鎖でも再帰が深くなりすぎません。"""
    h, level = -1, [root] if root is not None else []
    while level:
        h += 1
        level = [c for x in level for c in (x.left, x.right) if c is not None]
    return h


def search_trace(root, key):
    """探索しながら、たどった道を表示します。"""
    x, steps = root, 0
    while x is not None:
        steps += 1
        if key == x.key:
            print(f"  {key} == {x.key}、見つかりました！ 比較は全部で {steps} 回です。")
            return x
        go_left = key < x.key
        print(f"  {key} {'<' if go_left else '>'} {x.key}、{'左' if go_left else '右'}へ進みます")
        x = x.left if go_left else x.right
    print(f"  空の場所に着きました。{key} は木の中にありません（比較は {steps} 回）。")
    return None


# ---- 下の 3 つはテスト用の小道具で、このあと書く関数には頼りません ----
def build_reference(keys):
    """keys を順に空の木へ挿入します（同じ大きさのものは右へ）。"""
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
    """自前のスタックで通りがけ順の走査をします。"""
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
    """木にあるすべてのノード（順番は関係ありません）。"""
    out, todo = [], [root] if root is not None else []
    while todo:
        x = todo.pop()
        out.append(x)
        todo += [c for c in (x.left, x.right) if c is not None]
    return out


example = from_nested((50, (30, (18, None, 25), (41, 36, 47)), (72, (61, None, 66), 85)))
show(example)
print("高さ：", height(example))
print("47 を探す：")
search_trace(example, 47)
print("44 を探す：")
search_trace(example, 44)

# %% [markdown]
# ## 2. `insert` と `inorder` を自分で書く
#
# **挿入**は「見つからなくなるまで探索すること」です。根から下りていき、小さければ左、それ以外は右へ進み、空の場所に着いたら新しいノードをぶら下げます。
# 木が空のときは、新しいノードがそのまま根になります。ここでは**同じ大きさのものは右へ置く**と決めておきます。
#
# **通りがけ順の走査**は、まず左部分木を回り、次に自分を記録し、最後に右部分木を回ります。二分探索木なら、結果は必ず小さい順に並びます。
#
# ヒント：`insert` をループで書けば、データがソート済みで木が長い鎖になっても、再帰の深さの制限に引っかかりません。
# ループの中では `y` がいつも `x` の 1 歩後ろをついていくようにします。`x` が木の外に出たとき、`y` が新しいノードの親です。

# %% site
def insert(root, key):
    """root を根とする二分探索木に key を挿入し、挿入後の根を返します。同じ大きさの数は右へ置きます。"""
    ### BEGIN SOLUTION
    y, x = None, root
    while x is not None:                # 探索と同じ道を下りていく
        y, x = x, (x.left if key < x.key else x.right)
    if y is None:
        return Node(key)                # 空の木：新しいノードが根になる
    if key < y.key:
        y.left = Node(key)              # y の左にぶら下げる
    else:
        y.right = Node(key)             # 同じ大きさのものも右へ
    return root
    ### END SOLUTION


def inorder(root):
    """通りがけ順で得られる key のリストを返します：左部分木、自分、右部分木の順。"""
    ### BEGIN SOLUTION
    result = []

    def walk(x):
        if x is None:
            return
        walk(x.left)
        result.append(x.key)            # 左を全部記録してから、自分を記録する
        walk(x.right)

    walk(root)
    return result
    ### END SOLUTION

# %%
def build(keys):
    """keys を順に空の木へ挿入します。"""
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
], name="insert（木の形を確認）")
check(lambda keys: inorder(build(keys)), [
    (([],), []),
    (([50, 30, 72, 18, 41, 61, 85],), [18, 30, 41, 50, 61, 72, 85]),
    (([3, 1, 3, 2, 1],), [1, 1, 2, 3, 3]),
], name="insert + inorder")
check(lambda keys: inorder(build(keys)),
      random_cases(lambda rng: ([rng.randint(0, 50) for _ in range(rng.randint(0, 40))],), sorted),
      name="insert + inorder")

# %% [markdown]
# ## 3. `minimum` と `successor`
#
# - `minimum(root)`：左へひたすら進み、いちばん小さい key を返します。木が空なら `None` を返します。
# - `successor(root, key)`：木の中で「`key` より大きい数のうち、いちばん小さいもの」を返します。なければ `None` です。`key` は木の中になくてもかまいません。
#
# サイトでは「右部分木があればその最小値、なければ上へ登る」というやり方を紹介しましたが、それには親が必要です。
# 親がなくても方法はあります。根から下りていき、**左へ曲がる**たびに、そのときのノードは `key` より大きいので候補になります。
# 最後まで進んだとき、最後の候補が答えです。右へ曲がったノードが答えになりえないのはなぜか、考えてみてください。

# %% site
def minimum(root):
    """木の中でいちばん小さい key を返します。空の木なら None を返します。"""
    ### BEGIN SOLUTION
    if root is None:
        return None
    x = root
    while x.left is not None:           # 左へひたすら進む
        x = x.left
    return x.key
    ### END SOLUTION


def successor(root, key):
    """木の中で key より大きい数のうち、いちばん小さいものを返します。なければ None を返します。"""
    ### BEGIN SOLUTION
    best = None
    x = root
    while x is not None:
        if key < x.key:
            best = x.key                # x は key より大きいので候補。もっとよい候補は左にしかない
            x = x.left
        else:
            x = x.right                 # x は key より大きくないので、答えは必ず右にある
    return best
    ### END SOLUTION

# %%
check(minimum, [((None,), None), ((example,), 18), ((from_nested((5, None, 9)),), 5)])
check(successor, [
    ((example, 30), 36),                # 右部分木がある：右部分木の最小値
    ((example, 47), 50),                # 右部分木がない：最後に左へ曲がった祖先
    ((example, 25), 30),
    ((example, 85), None),              # いちばん大きい数には後続がない
    ((example, 44), 47),                # key が木の中になくても聞ける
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
# ## 4. `delete` を自分で書く
#
# key が `key` に等しいノード z を 1 つ削除し、削除後の根を返します。木の中に `key` がなければ、木はそのままです。
#
# 1. **z に左の子がない**：右部分木に z の場所を引き継がせます（`z.right` を返す）。
# 2. **z に右の子がない**：左部分木に z の場所を引き継がせます（`z.left` を返す）。
# 3. **左右どちらにも子がある**：右部分木の最小のノード y（z の後続）を見つけます。
#    - y が z の右の子でなければ：まず y の右部分木に y の元の場所を引き継がせ、次に y に z の右部分木を引き取ってもらいます。
#    - そのあと y に z の左部分木を引き取ってもらい、y を z の場所へ移します（y を返す）。
#
# 「ノード y を丸ごと移す」やり方で書いてください。y の key を z に**コピーしてはいけません**。下のテストでは、残ったノードが
# どれも元の key を持ち続けているかどうかを確かめます。

# %% site
def delete(root, key):
    """key が key に等しいノードを 1 つ削除し（あれば）、削除後の根を返します。"""
    ### BEGIN SOLUTION
    if root is None:
        return None                     # key は木の中にない
    if key < root.key:                  # 左部分木の中で削除する
        root.left = delete(root.left, key)
    elif key > root.key:                # 右部分木の中で削除する
        root.right = delete(root.right, key)
    elif root.left is None:             # パターン 1：左の子がない
        return root.right
    elif root.right is None:            # パターン 2：右の子がない
        return root.left
    else:                               # パターン 3：後続 y に引き継いでもらう
        parent, y = root, root.right
        while y.left is not None:       # 右部分木の中で左へひたすら進む
            parent, y = y, y.left
        if parent is not root:          # y は z の右の子ではない
            parent.left = y.right       # y の右部分木が y の元の場所を引き継ぐ
            y.right = root.right        # y が z の右部分木を引き取る
        y.left = root.left              # y が z の左部分木を引き取る
        return y                        # y が z の場所へ移る
    return root
    ### END SOLUTION

# %%
def delete_shape(t, key):
    return to_nested(delete(from_nested(t), key))


check(delete_shape, [
    ((50, 50), None),                                                   # 根しかない
    (((50, (30, 18, 41), 72), 18), (50, (30, None, 41), 72)),           # 葉
    (((50, (30, None, 41), 72), 30), (50, 41, 72)),                     # 左の子がない
    (((50, (30, 18, None), 72), 30), (50, 18, 72)),                     # 右の子がない
    (((50, (30, 18, 41), (72, None, 85)), 50), (72, (30, 18, 41), 85)),  # 後続がちょうど右の子
    (((50, 30, (80, (60, None, 70), 90)), 50), (60, 30, (80, 70, 90))),  # 後続がもっと深いところにいる
    (((50, 30, 72), 99), (50, 30, 72)),                                 # 木の中にない
], name="delete（形を確認）")


def delete_works(keys, removes):
    """removes を順に削除して、通りがけ順が正しいことと、ノードの key が「コピー」されていないことを確かめます。"""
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
      name="delete（ランダムな挿入と削除）")

# %% [markdown]
# ## 5. チャレンジ：これは二分探索木？
#
# 二分木が 1 つ与えられたとき、それが**厳密な**二分探索木かどうかを判定します。どのノードについても、左部分木の key はすべてそれより小さく、右部分木の key はすべてそれより大きいこと（同じ大きさは認めません）。
# これはまさに LeetCode [98. Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) のタイプの問題です。
#
# サイトで紹介した落とし穴に気をつけてください。「左の子が自分より小さく、右の子が自分より大きい」ことを確かめるだけでは足りません。
# ヒント：下りていくときに、「この部分木の key はどの範囲に入っていなければならないか」も一緒に持っていきましょう。左へ進むときは上限がいまの key に、右へ進むときは下限がいまの key になります。

# %%
def is_valid_bst(root):
    """root が厳密な二分探索木なら True、そうでなければ False を返します。空の木も二分探索木とみなします。"""
    ### BEGIN SOLUTION
    def ok(x, low, high):               # x の部分木の key はすべて (low, high) の間になければならない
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
    (((50, (30, 20, 60), 70),), False),     # 60 が 50 の左部分木に入り込んでいる
    (((5, 5, None),), False),               # 同じ大きさは認めない
    (((5, None, 5),), False),
    (((10, 5, (15, 6, 20)),), False),       # 6 が 10 の右部分木に入り込んでいる
], name="is_valid_bst")


def random_shape(rng, n):
    """n 個のノードを持つ二分木をランダムに作ります。key はあとで入れます。"""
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
    if rng.random() < 0.5:                   # 半分の確率で、通りがけ順にソート済みの key を入れる（必ず正しい木）
        stack, x, i = [], root, 0
        while stack or x is not None:
            while x is not None:
                stack.append(x)
                x = x.left
            x = stack.pop()
            x.key, i = keys[i], i + 1
            x = x.right
    else:                                    # 残りの半分は適当に入れる（正しいこともそうでないこともある）
        for x in nodes_of(root):
            x.key = rng.randint(0, 12)
    return (root,)


def valid_brute(root):
    keys = inorder_reference(root)
    return all(a < b for a, b in zip(keys, keys[1:]))


check(is_valid_bst, random_cases(make_valid_case, valid_brute))

# %% [markdown]
# ## 6. 小さな実験：木はどれくらい高くなる？
#
# 1 から n までを「ソート済みの順番」と「シャッフルした順番」でそれぞれ挿入し、木の高さを比べます。シャッフルした順番は 20 回試して平均をとります。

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
        print(f"n = {n:>4}：ソート済みの順番の高さ {sorted_h:>4}、シャッフルした順番の平均の高さ {avg:5.1f}（最大 {max(heights)}）、log₂ n ≈ {math.log2(n):4.1f}")
except NotImplementedError:
    print("✏️ 先に上の insert を完成させてから、このセルを実行してください。")

# %% [markdown]
# ソート済みの順番だと木は一本の鎖になり、高さはいつも n − 1 です。シャッフルした順番なら、高さは log₂ n の 2、3 倍ほどしかなく、しかも増え方がとてもゆるやかです。
# 現実のデータはソート済みかほぼソート済みのことが多いので、次の章では木が「自分でバランスを保つ」方法を学びます。
#
# ## 次に学ぶこと
#
# - LeetCode の解答例（解答のコメントは繁体字中国語です）：[98. Validate Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0098_validate_binary_search_tree.py)、[230. Kth Smallest Element in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0230_kth_smallest_element_in_a_bst.py)、[450. Delete Node in a BST](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0450_delete_node_in_a_bst.py)、[701. Insert into a Binary Search Tree](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0701_insert_into_a_binary_search_tree.py)
# - 次のノートブックは `ch13-red-black-trees.ipynb` です。ノードに色を塗って、木が決して偏らないようにします。
