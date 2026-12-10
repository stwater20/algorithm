# %% [markdown]
# # B 木（B-Trees）
#
# サイトの解説記事：[B 木](https://algorithm.sectools.tw/ja/advanced-ds/b-trees/)
#
# 1. 準備：B 木のノード、木全体の表示、規則を確かめる小道具
# 2. `search` を自分で書く：キーを探しながら、読んだノードの数も数える
# 3. `split_child` を自分で書く：満杯の子を 2 つに分ける
# 4. `insert` を自分で書く：下りていきながら、満杯のノードを見たら先に分割する
# 5. チャレンジ：範囲検索 `range_keys`（LeetCode 938 のタイプ）
# 6. 小さな実験：t を大きくすると、木はどれくらい低くなる？

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：ノード、木全体の表示、規則の確認
#
# B 木は「最小次数」t（t ≥ 2）で表します。
#
# - 各ノードの `keys` は小さい順に並び、多くても 2t − 1 個です。根以外は少なくとも t − 1 個あります。
# - 葉でないノードは、`children` が `keys` よりちょうど 1 個多くあります。i 番目の子の下のキーは、どれも `keys[i − 1]` と `keys[i]` の間にあります。
# - すべての葉は同じ段にあります。
#
# 下のセルにはノードのクラスといくつかの小道具が用意してあります。変更する必要はないので、そのまま実行してください。

# %%
class Node:
    """B 木のノード：keys は小さい順に並び、葉でなければ children は keys より 1 個多くあります。"""

    def __init__(self, leaf=True):
        self.leaf = leaf
        self.keys = []
        self.children = []


class BTree:
    """最小次数 t の B 木。最初は空の根（葉も兼ねる）が 1 つだけです。"""

    def __init__(self, t):
        if t < 2:
            raise ValueError("t は 2 以上でなければなりません")
        self.t = t
        self.root = Node(leaf=True)


def show(tree):
    """木全体を 1 段ずつ表示します。"""
    level, depth = [tree.root], 0
    while level:
        print(f"{depth} 段目：" + "   ".join("[" + " ".join(map(str, x.keys)) + "]" for x in level))
        level = [c for x in level for c in x.children]
        depth += 1


def make_tree(t, layout):
    """入れ子の (keys, [子たち]) から直接木を組み立てます。テストに便利です。"""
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
    """ノードを (keys, [子たち]) の形に戻して、2 つの木が同じ形かどうかを比べやすくします。"""
    return (list(x.keys), [to_layout(c) for c in x.children])


def inorder(tree):
    """木にあるすべてのキーを小さい順に並べます。"""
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
    """B 木の規則を 1 つずつ確かめ、すべて満たしていれば True を返します。"""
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
    """正しい B 木をランダムに作ります。先に形を決め、通りがけ順にソート済みのキーを入れます。"""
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
print("規則を満たしている？", is_valid(SAMPLE), "  小さい順：", inorder(SAMPLE))

# %% [markdown]
# ## 2. `search` を自分で書く
#
# 根から始めます。ノードの中を左から右へ見て、「k より小さくない」最初のキーを見つけます。それがちょうど k なら見つかりました。
# そうでなく、ここがすでに葉なら、見つからないということです。葉でなければ、対応する子へ下りていきます。
#
# ノードに 1 つ着くたびに、実際のデータベースでは「ディスクからブロックを 1 つ読む」ことになります。`(見つかったか, 読んだノードの数)` を返してください。

# %% site
def search(tree, k):
    """B 木の中で k を探し、(True か False, 読んだノードの数) を返します。"""
    ### BEGIN SOLUTION
    x, reads = tree.root, 0
    while True:
        reads += 1                      # ノードを 1 つ読み込む（ディスクの読み込み 1 回）
        i = 0
        while i < len(x.keys) and k > x.keys[i]:
            i += 1
        if i < len(x.keys) and x.keys[i] == k:
            return True, reads
        if x.leaf:
            return False, reads
        x = x.children[i]               # k がありうるのはこの子だけ
    ### END SOLUTION

# %%
def depth_and_height(tree, k):
    """答え合わせ用：k のあるノードの深さ（木の中になければ None）と、木全体の高さ。"""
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
# ## 3. `split_child` を自分で書く
#
# `x.children[i]` はすでに満杯（キーがちょうど 2t − 1 個）で、`x` 自身はまだ満杯ではありません。この子を 2 つに分けてください。
#
# - 真ん中のキー（0 から数えて t − 1 番目）を `x` に移し、`x.keys[i]` の位置に置きます。
# - その左の t − 1 個のキーは元のノードに残し、右の t − 1 個のキーは新しいノードに入れて、新しいノードを `x.children[i + 1]` につなぎます。
# - 子が葉でなければ、その 2t 個の子も半分ずつに分けます。

# %% site
def split_child(tree, x, i):
    """x.children[i] は満杯です。それを 2 つに分け、中央値を x に移します。"""
    ### BEGIN SOLUTION
    t = tree.t
    y = x.children[i]
    z = Node(leaf=y.leaf)
    median = y.keys[t - 1]
    z.keys = y.keys[t:]                 # 右半分の t − 1 個のキー
    y.keys = y.keys[:t - 1]             # 左半分の t − 1 個のキー
    if not y.leaf:
        z.children = y.children[t:]     # 子も半分ずつに分ける
        y.children = y.children[:t]
    x.keys.insert(i, median)            # 中央値を上へ移す
    x.children.insert(i + 1, z)
    ### END SOLUTION

# %%
def split_result(t, layout, i):
    tree = make_tree(t, layout)
    split_child(tree, tree.root, i)
    return to_layout(tree.root)


def split_keeps_rules(t, layout, i):
    """分割のあと：規則がすべて成り立ち、キーが 1 つも減らず、親のキーが 1 つ増え、2 つの半分のキーがそれぞれ t − 1 個。"""
    tree = make_tree(t, layout)
    before = inorder(tree)
    n = len(tree.root.keys)
    split_child(tree, tree.root, i)
    root = tree.root
    return (is_valid(tree) and inorder(tree) == before and len(root.keys) == n + 1
            and len(root.children[i].keys) == t - 1 and len(root.children[i + 1].keys) == t - 1)


def make_split_case(rng):
    """親はまだ満杯でなく、i 番目の子がちょうど満杯。子たちは葉のことも、下にもう 1 段葉があることもあります。"""
    t = rng.randint(2, 4)
    leafy = rng.random() < 0.5
    n_kids = rng.randint(1, 2 * t - 1)          # 親のキーは多くても 2t − 2 個なので、まだ空きがある
    i = rng.randrange(n_kids)

    def node(full, leaf):
        count = 2 * t - 1 if full else rng.randint(t - 1, 2 * t - 1)
        kids = [] if leaf else [node(False, True) for _ in range(count + 1)]
        return ([None] * count, kids)

    layout = ([None] * (n_kids - 1), [node(j == i, leafy) for j in range(n_kids)])
    counter = [10]

    def fill(spec):                             # 通りがけ順に 10, 20, 30, …… を入れる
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
# ## 4. `insert` を自分で書く
#
# これが B 木でいちばん大切な操作です。やり方は「下りていきながら、先に分割してから進む」です。
#
# 1. 根がすでに満杯なら、まず新しい空の根を作り、古い根をその唯一の子にして、それに対して `split_child` を呼びます。木が高くなるのはここだけです。
# 2. 根から下りていきます。各ノードで k が行くべき子を見つけ、その子がすでに満杯なら、先に `split_child` してから、
#    k が分割後の左半分と右半分のどちらへ行くべきかを確かめます。
# 3. 葉に着いたら、k を大きさの順に差し込みます。途中の満杯のノードはすべて先に分割してあるので、ここには必ず空きがあります。
#
# テストデータのキーに重複はありません。

# %% site
def insert(tree, k):
    """k を B 木に挿入します（k はまだ木の中にありません）。"""
    ### BEGIN SOLUTION
    t = tree.t
    if len(tree.root.keys) == 2 * t - 1:     # 根が満杯：木が 1 段高くなる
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
            split_child(tree, x, i)          # 先に分割してから下りる
            if k > x.keys[i]:
                i += 1
        x = x.children[i]
    i = 0
    while i < len(x.keys) and k > x.keys[i]:
        i += 1
    x.keys.insert(i, k)                      # 葉には必ず空きがある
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
# ## 5. チャレンジ：範囲検索 `range_keys`
#
# データベースでいちばんよくある質問の 1 つが「lo から hi までのデータを全部探す」です。たとえば、ある週の注文すべて、のような質問です。
# 木の中で lo ≤ k ≤ hi を満たすキーをすべて（小さい順に）返してください。
#
# 条件：木全体を走査しないこと。ある子の下のキーがすべて lo より小さい、またはすべて hi より大きいなら、その子は丸ごと飛ばします。
# こうすれば、見るノードは O(h + 答えの個数) 個で済みます。二分探索木で同じタイプの問題が
# LeetCode [938. Range Sum of BST](https://leetcode.com/problems/range-sum-of-bst/) です。「集める」を「合計する」に変えれば、それになります。
#
# ヒント：ノード x の中で、i 番目の子の下のキーはどれも `keys[i − 1]` と `keys[i]` の間にあります。

# %%
def range_keys(tree, lo, hi):
    """B 木の中で lo ≤ k ≤ hi を満たすキーをすべて（小さい順に）返します。必要なノードだけを見ます。"""
    ### BEGIN SOLUTION
    out = []

    def walk(x):
        for i, k in enumerate(x.keys):
            if not x.leaf and k > lo:       # i 番目の子のキーはどれも k より小さいので、k > lo のときだけ答えがありうる
                walk(x.children[i])
            if lo <= k <= hi:
                out.append(k)
            if k > hi:                      # うしろのキーや子はもっと大きいので、もう見なくてよい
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
# ## 6. 小さな実験：t を大きくすると、木はどれくらい低くなる？
#
# 同じ 20000 個のランダムなキーを、t の違う B 木にそれぞれ挿入して、高さとノードの数を見てみます。
# 理論上、高さは多くても log_t((n + 1) / 2) です。実際には、ノードはたいてい「最低限のキーの数」より詰まっているので、もう少し低くなります。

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
        print(f"t = {t:>3}：高さ {height}（理論上の上限 {bound}）、ノードは全部で {nodes:>5} 個、1 ノードあたり平均 {n / nodes:6.1f} 個のキー")
except NotImplementedError:
    print("✏️ 先に上の insert を完成させてから、このセルを実行してください。")

# %% [markdown]
# t を 2 から 256 にすると、高さは 10 段前後からたった 1 段まで下がります。実際のデータベースでは、1 つのノードがちょうど 1 つのディスクブロック（たとえば 16 KB）で、
# t はふつう数百なので、データが 10 億件あっても、読むブロックは 3、4 個で済みます。これこそが B 木の存在理由です。
#
# ## 次に学ぶこと
#
# - この章に直接対応する解答例はありません。範囲検索のタイプの問題は、LeetCode 938（二分探索木版）に挑戦してみましょう。
# - 次のノートブックは `ch19-disjoint-sets.ipynb` です。森を 1 つ使って、「この 2 つは同じグループ？」にすばやく答えます。
