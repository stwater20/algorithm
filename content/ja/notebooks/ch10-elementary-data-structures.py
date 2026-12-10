# %% [markdown]
# # 基本的なデータ構造：配列・スタック・キュー・連結リスト
#
# 対応する記事：[基本的なデータ構造](https://algorithm.sectools.tw/ja/data-structures/elementary/)
#
# 1. 行列はメモリにどう並ぶか：行優先の位置の公式
# 2. スタック：まずは完成した例を見る
# 3. 練習：環状配列でキュー `CircularQueue` を書く
# 4. 練習：番兵つき双方向連結リスト `DoublyLinkedList`
# 5. 練習：左の子・右の兄弟（子の数が決まっていない木を、ノードごとにポインタ 2 つの形にする）
# 6. チャレンジ：列車の入れ替え（CPE の定番問題 UVa 514 のタイプ）
# 7. 小さな実験：なぜ `list.pop(0)` をキューに使ってはいけないのか

# %% [include] _check.py

# %% [markdown]
# ## 1. 行列はメモリにどう並ぶか
#
# メモリは、連続したマスが長く 1 列に並んだものにすぎません。`rows × cols` の行列をそこに入れるとき、いちばんよく使われるのは**行優先（row-major）**です。
# まず第 0 行を（左から右へ）置き、次に第 1 行を置き……と続けるので、`A[r][c]` は `r * cols + c` 番目のマスに入ります。
# 逆の**列優先（column-major）**は 1 列ずつ置いていく方法で、位置は `c * rows + r` です。

# %%
def row_major_index(r, c, rows, cols):
    return r * cols + c


def col_major_index(r, c, rows, cols):
    return c * rows + r


A = [[11, 12, 13, 14],
     [21, 22, 23, 24],
     [31, 32, 33, 34]]
rows, cols = len(A), len(A[0])
flat_row = [A[r][c] for r in range(rows) for c in range(cols)]
flat_col = [A[r][c] for c in range(cols) for r in range(rows)]
print("行優先で平らにすると：", flat_row)
print("列優先で平らにすると：", flat_col)
for r, c in [(0, 0), (1, 2), (2, 1)]:
    k1, k2 = row_major_index(r, c, rows, cols), col_major_index(r, c, rows, cols)
    print(f"A[{r}][{c}] = {A[r][c]}：行優先では {k1} 番目のマス（{flat_row[k1]}）、列優先では {k2} 番目のマス（{flat_col[k2]}）")

# %% [markdown]
# 行列がどれだけ大きくても、位置の計算は掛け算 1 回と足し算 1 回だけなので、どのマスを読むのも O(1) です。
#
# ## 2. スタック：まずは完成した例を見る
#
# スタック（stack）は「後入れ先出し（LIFO）」です。最後に入れたものが、最初に取り出されます。
# 下では大きさの決まった配列で実装していて、`top` はいちばん上の要素の位置、空のときは −1 です。
# この節のコードはもう書き上がっています。まず読んで、動かしてみてください。このあとのキューも同じスタイルで書きます。

# %%
class ArrayStack:
    """大きさの決まった配列で実装したスタックです。"""

    def __init__(self, capacity):
        self.data = [None] * capacity
        self.top = -1                        # いちばん上の要素の位置。−1 は空という意味

    def push(self, x):
        if self.top == len(self.data) - 1:
            raise OverflowError("スタックがいっぱいです（オーバーフロー）")
        self.top += 1
        self.data[self.top] = x

    def pop(self):
        if self.top == -1:
            raise IndexError("スタックは空です（アンダーフロー）")
        self.top -= 1
        return self.data[self.top + 1]

    def __len__(self):
        return self.top + 1


s = ArrayStack(3)
for x in [4, 9, 2]:
    s.push(x)
print("4、9、2 の順に入れると、取り出される順番は：", [s.pop(), s.pop(), s.pop()])
try:
    s.pop()
except IndexError as error:
    print("もう 1 回取り出すと：", error)

# %% [markdown]
# Python では、ふだんは `list` の `append` と `pop()` をそのままスタックとして使えば十分です。どちらも（ならし）O(1) です。
#
# ## 3. 練習：環状配列でキューを書く
#
# キュー（queue）は「先入れ先出し（FIFO）」です。配列で実装するときは、`head` が先頭の要素を、`tail` が次の空きマスを指し、`size` が要素の数を記録します。
# 2 つのポインタが配列の末尾まで来たら、`% capacity` で 0 番目のマスへ戻るので、要素を動かす必要はまったくありません。
#
# - `enqueue(x)`：いっぱいなら `raise OverflowError`。そうでなければ `tail` に置き、`tail` を 1 つ進め、`size` を 1 増やします。
# - `dequeue()`：空なら `raise IndexError`。そうでなければ `head` の要素を取り出し、`head` を 1 つ進め、`size` を 1 減らします。

# %% site
class CircularQueue:
    """大きさの決まった環状配列で実装したキューです。"""

    def __init__(self, capacity):
        self.data = [None] * capacity
        self.head = 0                        # 先頭の要素がどのマスにあるか
        self.tail = 0                        # 次の新しい要素をどのマスに置くか
        self.size = 0                        # 今いくつ要素があるか

    def enqueue(self, x):
        """x をいちばん後ろに並べます。いっぱいなら OverflowError を投げます。"""
        ### BEGIN SOLUTION
        if self.size == len(self.data):
            raise OverflowError("キューがいっぱいです（オーバーフロー）")
        self.data[self.tail] = x
        self.tail = (self.tail + 1) % len(self.data)   # 末尾まで来たら 0 へ戻る
        self.size += 1
        ### END SOLUTION

    def dequeue(self):
        """先頭の要素を取り出して返します。空なら IndexError を投げます。"""
        ### BEGIN SOLUTION
        if self.size == 0:
            raise IndexError("キューは空です（アンダーフロー）")
        x = self.data[self.head]
        self.data[self.head] = None          # 必須ではないが、古い値を早めに回収させられる
        self.head = (self.head + 1) % len(self.data)
        self.size -= 1
        return x
        ### END SOLUTION

    def __len__(self):
        return self.size

# %%
from collections import deque


def run_queue(capacity, ops):
    """ops を順に実行して各操作の結果を記録し、最後にキューに残っている要素の数を付け加えます。"""
    q = CircularQueue(capacity)
    out = []
    for op in ops:
        if op[0] == "enq":
            try:
                q.enqueue(op[1])
                out.append("ok")
            except OverflowError:
                out.append("overflow")
        else:
            try:
                out.append(q.dequeue())
            except IndexError:
                out.append("underflow")
    out.append(len(q))
    return out


def run_queue_brute(capacity, ops):
    """比べる相手：Python の deque を使い、容量は自分で確かめます。"""
    q, out = deque(), []
    for op in ops:
        if op[0] == "enq":
            if len(q) == capacity:
                out.append("overflow")
            else:
                q.append(op[1])
                out.append("ok")
        else:
            out.append(q.popleft() if q else "underflow")
    out.append(len(q))
    return out


def make_queue_case(rng):
    ops = [("enq", rng.randint(0, 99)) if rng.random() < 0.55 else ("deq",) for _ in range(rng.randint(0, 40))]
    return (rng.randint(1, 6), ops)


check(run_queue, [
    ((3, [("enq", 1), ("enq", 2), ("deq",), ("enq", 3), ("enq", 4), ("deq",), ("deq",), ("deq",)]), ["ok", "ok", 1, "ok", "ok", 2, 3, 4, 0]),
    ((2, [("deq",)]), ["underflow", 0]),
    ((2, [("enq", 5), ("enq", 6), ("enq", 7)]), ["ok", "ok", "overflow", 2]),
    ((1, [("enq", 8), ("deq",), ("enq", 9), ("deq",), ("deq",)]), ["ok", 8, "ok", 9, "underflow", 0]),
], name="CircularQueue")
check(run_queue, random_cases(make_queue_case, run_queue_brute), name="CircularQueue")

# %% [markdown]
# ## 4. 練習：番兵つき双方向連結リスト
#
# 各ノードは `key`、`prev`、`next` の 3 つの項目を持ちます。リストには、データを持たない**番兵（sentinel）** `self.nil` がいつも 1 つあります。
# 番兵の `next` は最初のノード、`prev` は最後のノードで、リストが空のときはどちらも自分自身を指します。
# 番兵があれば、挿入でも削除でも「リストが空」や「削除するのが最初のノード」といった境目の場合を特別扱いする必要がありません。
#
# 3 つのメソッドを完成させてください。
#
# - `insert_after(p, key)`：ノード `p` の後ろに新しいノードをつなぎ、新しいノードを返します。変えるポインタは 4 本だけです。
# - `search(key)`：`nil.next` から後ろへ探し、key が同じ最初のノードを返します。見つからなければ `self.nil` を返します。
# - `delete(x)`：ノード `x` をリストから取り除きます。変えるポインタは 2 本だけです。

# %% site
class Node:
    def __init__(self, key):
        self.key = key
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """番兵つきの双方向連結リストです。"""

    def __init__(self):
        self.nil = Node(None)                # 番兵：データを持たず、いつもそこにいる
        self.nil.next = self.nil
        self.nil.prev = self.nil

    def insert_after(self, p, key):
        """ノード p の後ろに新しいノードをつなぎ、新しいノードを返します。"""
        ### BEGIN SOLUTION
        x = Node(key)
        x.next = p.next                      # まず新しいノードに前後のお隣さんを教える
        x.prev = p
        p.next.prev = x                      # それからお隣さんたちが新しいノードを指すようにする
        p.next = x
        return x
        ### END SOLUTION

    def search(self, key):
        """key が同じ最初のノードを返します。見つからなければ番兵 self.nil を返します。"""
        ### BEGIN SOLUTION
        x = self.nil.next
        while x is not self.nil and x.key != key:
            x = x.next
        return x
        ### END SOLUTION

    def delete(self, x):
        """ノード x（番兵ではない）をリストから取り除きます。"""
        ### BEGIN SOLUTION
        x.prev.next = x.next
        x.next.prev = x.prev
        ### END SOLUTION

    def push_front(self, key):
        return self.insert_after(self.nil, key)

    def push_back(self, key):
        return self.insert_after(self.nil.prev, key)

    def to_list(self):
        out, x = [], self.nil.next
        while x is not self.nil:
            out.append(x.key)
            x = x.next
        return out

    def to_list_backward(self):
        out, x = [], self.nil.prev
        while x is not self.nil:
            out.append(x.key)
            x = x.prev
        return out

# %%
def run_list(ops):
    """ops を順に実行します。(各操作の結果, 前から読んだもの, 後ろから読んでから逆にしたもの) を返します。"""
    lst, results = DoublyLinkedList(), []
    for op, key in ops:
        if op == "front":
            lst.push_front(key)
        elif op == "back":
            lst.push_back(key)
        elif op == "find":
            results.append(lst.search(key) is not lst.nil)
        else:  # "del"：見つかれば削除し、削除できたかどうかを返す
            x = lst.search(key)
            if x is not lst.nil:
                lst.delete(x)
            results.append(x is not lst.nil)
    return results, lst.to_list(), lst.to_list_backward()[::-1]


def run_list_brute(ops):
    """比べる相手：Python の list を使います。"""
    a, results = [], []
    for op, key in ops:
        if op == "front":
            a.insert(0, key)
        elif op == "back":
            a.append(key)
        elif op == "find":
            results.append(key in a)
        else:
            results.append(key in a)
            if key in a:
                a.remove(key)                # 最初に出てきたものを削除する
    return results, a, list(a)


def make_list_case(rng):
    return ([(rng.choice(["front", "back", "back", "find", "del"]), rng.randint(0, 6)) for _ in range(rng.randint(0, 30))],)


check(run_list, [
    (([],), ([], [], [])),
    (([("front", 1), ("front", 2), ("back", 3)],), ([], [2, 1, 3], [2, 1, 3])),
    (([("back", 5), ("del", 5), ("find", 5)],), ([True, False], [], [])),
    (([("back", 1), ("back", 2), ("back", 1), ("del", 1), ("find", 1)],), ([True, True], [2, 1], [2, 1])),
    (([("del", 9), ("front", 9)],), ([False], [9], [9])),
], name="DoublyLinkedList")
check(run_list, random_cases(make_list_case, run_list_brute), name="DoublyLinkedList")

# %% [markdown]
# ## 5. 練習：左の子・右の兄弟
#
# ふつうの根付き木では、ノードごとに子の数がばらばらです。**左の子・右の兄弟（left-child, right-sibling）**による表現なら、どのノードもポインタ 2 つだけで済みます。
# `left[u]` は u の最初の子を、`right[u]` は u の次の兄弟を指します（いなければ `None`）。
#
# ここでは木を `children` 辞書で表します。`children[u]` は u の子のリスト（左から右へ）です。葉は辞書に入っていないこともあれば、空のリストに対応していることもあります。
#
# - (a) `to_lcrs(children, root)`：`(left, right)` の 2 つの辞書を返します。木の**すべての**ノードについて 1 項目ずつ必要です（いなければ `None`）。
# - (b) `height_lcrs(root, left, right)`：`left` と `right` だけを使って、もとの木の高さを計算します（根だけなら高さは 0）。
#
# ヒント：u の子たちは、「まず `left` を 1 回たどり、あとは `right` をずっとたどる」ときに通るノードです。

# %%
def to_lcrs(children, root):
    """子のリストを左の子・右の兄弟に変換し、(left, right) を返します。"""
    ### BEGIN SOLUTION
    left, right = {}, {}
    stack = [root]
    right[root] = None                       # 根には兄弟がいない
    while stack:
        u = stack.pop()
        kids = children.get(u, [])
        left[u] = kids[0] if kids else None
        for i, c in enumerate(kids):
            right[c] = kids[i + 1] if i + 1 < len(kids) else None
            stack.append(c)
    return left, right
    ### END SOLUTION


def height_lcrs(root, left, right):
    """left と right だけを使って、もとの根付き木の高さを計算します。"""
    ### BEGIN SOLUTION
    best = 0
    stack = [(root, 0)]
    while stack:
        u, d = stack.pop()
        best = max(best, d)
        c = left[u]
        while c is not None:                 # u の子を 1 つずつたどる
            stack.append((c, d + 1))
            c = right[c]
    return best
    ### END SOLUTION

# %%
def children_from_lcrs(root, left, right):
    """(left, right) を子のリストに戻します。to_lcrs を確かめるのに使います。"""
    out = {}
    stack = [root]
    while stack:
        u = stack.pop()
        kids, c = [], left[u]
        while c is not None:
            kids.append(c)
            c = right[c]
        out[u] = kids
        stack.extend(kids)
    return out


def lcrs_round_trip(children, root):
    left, right = to_lcrs(children, root)
    nodes = {root} | {c for kids in children.values() for c in kids}
    return set(left) == nodes and set(right) == nodes and children_from_lcrs(root, left, right) == {u: children.get(u, []) for u in nodes}


def height_brute(children, root):
    kids = children.get(root, [])
    return 0 if not kids else 1 + max(height_brute(children, c) for c in kids)


def random_tree(rng):
    n = rng.randint(1, 15)
    children = {0: []}
    for v in range(1, n):
        p = rng.randrange(v)
        children.setdefault(p, []).append(v)
        children[v] = []
    return children, 0


sample = {"A": ["B", "C", "D"], "B": ["E", "F"], "D": ["G", "H", "I"]}
check(lcrs_round_trip, [((sample, "A"), True), (({}, "R"), True), (({"R": ["S"], "S": ["T"]}, "R"), True)], name="to_lcrs")
check(lcrs_round_trip, random_cases(random_tree, lambda c, r: True), name="to_lcrs")


def height_via_lcrs(children, root):
    return height_lcrs(root, *to_lcrs(children, root))


check(height_via_lcrs, [((sample, "A"), 2), (({}, "R"), 0), (({"R": ["S"], "S": ["T"]}, "R"), 2)], name="height_lcrs")
check(height_via_lcrs, random_cases(random_tree, height_brute), name="height_lcrs")

# %% [markdown]
# ## 6. チャレンジ：列車の入れ替え（UVa 514 のタイプ）
#
# CPE（台湾で行われている、UVa の問題を使うプログラミング能力検定）でよく見かける定番問題 [UVa 514 Rails](https://onlinejudge.org/external/5/514.pdf) を、自分たちの言葉で言い直すとこうなります。
# 車両は 1, 2, …, n の順に、東側から「出入口が 1 つしかない」引き込み線の駅に入り、同じ出入口から西側へ出ていきます。
# 駅の中の車両は重ねたお皿と同じで、最後に入ってきたものから先にしか出せません。希望する出発の順番 `order` が与えられたとき、それが実現できるかを答えてください。
#
# 考えてみよう：この駅は実はスタックです。`order` の車両を 1 両ずつ順に考えます。まだ駅に入っていない車両を 1 両ずつ押し込んでいき、
# 希望の車両がいちばん上に来るまで続けます。もしその車両がすでに下のほうに埋もれていたら、実現できません。

# %%
def can_arrange(order):
    """order は 1..n の並べ替えです。スタック 1 つでこの出発順を作れるかどうかを返します。"""
    ### BEGIN SOLUTION
    station = []                             # 駅：スタック 1 つ
    nxt = 1                                  # まだ駅に入っていない次の車両
    for want in order:
        while nxt <= want:                   # 希望の車両がまだ駅に入っていない：その前の車両も全部押し込む
            station.append(nxt)
            nxt += 1
        if station[-1] != want:              # 希望の車両が下に埋もれていて、取り出せない
            return False
        station.pop()
    return True
    ### END SOLUTION

# %%
def reachable_orders(n):
    """比べる相手：「押し込む／出す」のやり方を全部試し、実現できる出発順をすべて集めます。"""
    found = set()

    def go(nxt, station, out):
        if len(out) == n:
            found.add(tuple(out))
            return
        if nxt <= n:
            go(nxt + 1, station + [nxt], out)
        if station:
            go(nxt, station[:-1], out + [station[-1]])

    go(1, [], [])
    return found


_reachable = {n: reachable_orders(n) for n in range(1, 8)}


def make_rails_case(rng):
    n = rng.randint(1, 7)
    order = list(range(1, n + 1))
    rng.shuffle(order)
    return (order,)


check(can_arrange, [
    (([1, 2, 3, 4, 5],), True),
    (([5, 4, 3, 2, 1],), True),
    (([5, 4, 1, 2, 3],), False),
    (([3, 1, 2],), False),
    (([2, 1, 3],), True),
    (([1],), True),
])
check(can_arrange, random_cases(make_rails_case, lambda order: tuple(order) in _reachable[len(order)]))

# %% [markdown]
# おもしろい豆知識：長さ n の並べ替えのうち、スタック 1 つで作れるものは何通りあるでしょう？下のセルを実行して、この数の並びに見覚えがあるか確かめてみてください。

# %%
print([len(_reachable[n]) for n in range(1, 8)])

# %% [markdown]
# 1, 2, 5, 14, 42, 132, 429……これはカタラン数（Catalan numbers）で、「n 組のかっこの正しい対応のさせ方が何通りあるか」も数えられます。
# スタックの「押し込む」と「取り出す」は、ちょうど開きかっこと閉じかっこのようなものなのです。
#
# ## 7. 小さな実験：なぜ `list.pop(0)` をキューに使ってはいけないのか
#
# `list.pop(0)` は最初の要素を取り除いたあと、後ろの要素を全部 1 マスずつ前へずらすので O(n) です。`deque.popleft()` は O(1) です。
# あなたが書いた `CircularQueue` も O(1) です。

# %%
import time


def drain(make, pop_front, n):
    q = make(range(n))
    start = time.perf_counter()
    for _ in range(n):
        pop_front(q)
    return (time.perf_counter() - start) * 1000


for n in [10000, 40000]:
    t_list = drain(list, lambda q: q.pop(0), n)
    t_deque = drain(deque, lambda q: q.popleft(), n)
    print(f"n = {n:>6,}：list.pop(0) は {t_list:7.1f} ミリ秒、deque.popleft() は {t_deque:5.1f} ミリ秒")

try:
    q = CircularQueue(40000)
    for x in range(40000):
        q.enqueue(x)
    start = time.perf_counter()
    while len(q):
        q.dequeue()
    print(f"あなたの CircularQueue で 40,000 個の要素を取り出すのにかかった時間は {(time.perf_counter() - start) * 1000:.1f} ミリ秒")
except NotImplementedError:
    print("✏️ 先に上の CircularQueue を書き上げてから、このセルを実行してください。")

# %% [markdown]
# n が 4 倍になると、`list.pop(0)` の時間は 4 倍どころではなく大きく増えます（理論上は 16 倍で、これが O(n²) の手ざわりです）。`deque` はだいたい 4 倍になるだけです（O(n)）。
#
# ## 次に進むには
#
# - CPE の問題：[UVa 514 Rails の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva514_rails.py)
# - LeetCode：[20. Valid Parentheses](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0020_valid_parentheses.py)、[232. Implement Queue using Stacks](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0232_implement_queue_using_stacks.py)（解答のコメントは中国語です）
# - 次のノートブックは `ch11-hash-tables.ipynb` です。1 つずつ探さなくても、平均 O(1) の時間でものを見つけられます。
