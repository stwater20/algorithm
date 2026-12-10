# %% [markdown]
# # フィボナッチヒープ（Fibonacci Heap）
#
# サイトの解説記事：[フィボナッチヒープ](https://algorithm.sectools.tw/ja/advanced-ds/fibonacci-heaps/)
#
# 1. 準備：節点、根リスト、そして書き上がっている insert・union・extract_min
# 2. `consolidate` を書く：どの次数の木も多くて 1 本になるようにする（extract-min の核心）
# 3. `decrease_key` を書く：切り取る、印をつける、連鎖的に切り取る
# 4. チャレンジ：フィボナッチヒープでダイクストラ法を書く（LeetCode 743 のタイプ）
# 5. 小さな実験：最大の次数は本当に log_φ n を超えない？ heapq と速さを比べる

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：節点と根リスト
#
# フィボナッチヒープは、「最小ヒープの順序」を守る木（どの節点もその子より大きくない）の集まりです。すべての木の根が 1 本の根リストに並び、
# `heap.min` が最小の根を指しています。各節点には印 `mark` もあり、「誰かの子になってから、子を失ったことがあるか」を記録します。
#
# プログラムを読みやすくするため、ここでは根リストと子たちを Python の list で持ちます。本物の実装では循環双方向連結リストを使います。
# そうして初めて、節点を 1 つ切り取ったり、2 本のリストをつないだりするのが本当に O(1) になります。
#
# 下のセルはもう書いてあるので、そのまま実行してください。`extract_min` は、次の節であなたが書く `consolidate` を呼び出します。

# %%
import math


class FibNode:
    def __init__(self, key, value=None):
        self.key = key
        self.value = value          # おまけのデータを持たせられる（たとえばグラフの頂点）
        self.parent = None
        self.children = []
        self.mark = False

    @property
    def degree(self):
        return len(self.children)


class FibHeap:
    def __init__(self):
        self.roots = []             # 根リスト
        self.min = None             # 最小の根を指す
        self.n = 0                  # 節点の総数


def insert(heap, key, value=None):
    """点が 1 つだけの木を作り、根リストにそのまま入れます：O(1)。この節点を返すので、あとで decrease_key に使えます。"""
    x = FibNode(key, value)
    heap.roots.append(x)
    heap.n += 1
    if heap.min is None or key < heap.min.key:
        heap.min = x
    return x


def union(h1, h2):
    """2 つのヒープを 1 つにまとめます。2 本の根リストをつなぐだけなので O(1) です。"""
    h = FibHeap()
    h.roots = h1.roots + h2.roots
    h.n = h1.n + h2.n
    h.min = min((m for m in (h1.min, h2.min) if m is not None), key=lambda x: x.key, default=None)
    return h


def link(y, x):
    """根 y を根 x の下につなぎます（呼ぶ前に x.key ≤ y.key を確かめてあります）。"""
    y.parent = x
    y.mark = False
    x.children.append(y)


def extract_min(heap):
    """最小の節点を取り出して返します。子たちを根リストに移したら、整理は consolidate に任せます。"""
    z = heap.min
    if z is None:
        return None
    for c in z.children:            # 子たちを根リストへ移し、印を消す
        c.parent = None
        c.mark = False
        heap.roots.append(c)
    z.children = []
    heap.roots.remove(z)
    heap.n -= 1
    if heap.roots:
        consolidate(heap)
    else:
        heap.min = None
    return z


def show(heap):
    """各木を key(子, 子, ...) の形で表示し、印のある節点には * をつけます。"""
    def text(x):
        star = "*" if x.mark else ""
        return f"{x.key}{star}" + (f"({', '.join(text(c) for c in x.children)})" if x.children else "")
    print("根リスト：" + "   ".join(text(r) for r in heap.roots) + f"    （min = {heap.min.key if heap.min else None}）")


def verify(heap):
    """チェック：ヒープの順序、parent ポインタ、根に印がないこと、min が最小の根を指すこと、節点の数が正しいこと。"""
    count = 0
    stack = list(heap.roots)
    for r in heap.roots:
        if r.parent is not None or r.mark:
            return False
    while stack:
        x = stack.pop()
        count += 1
        for c in x.children:
            if c.parent is not x or c.key < x.key:
                return False
            stack.append(c)
    if count != heap.n:
        return False
    return heap.min is None if not heap.roots else heap.min.key == min(r.key for r in heap.roots)


demo = FibHeap()
for k in [14, 6, 21, 9, 3]:
    insert(demo, k)
show(demo)

# %% [markdown]
# ## 2. `consolidate` を書く
#
# extract-min が最小の根を取り除いたあと、根リストはとても長くなっているかもしれません。`consolidate` はそれを「どの次数の木も多くて 1 本」に整理します。
#
# 1. 表 `A` を用意します（dict で十分です）。`A[d]` には、これまでに見た次数 d の木を記録します。
# 2. 根リストの木 x を順に見ていきます。`A[x の次数]` にすでに木 y があるあいだは、2 本をまとめます。根の大きいほうの木を `link` でもう片方の下につなぎ、
#    まとめたら次数が 1 増えるので、新しい次数でまたほかの木とぶつからないかを見ます。
# 3. 全部見終わったら、`A` に残った木が新しい根リストです。ついでに新しい `heap.min` も見つけましょう。
#
# ちょっとした注意：ループで回すのは「最初の根リスト」のコピーにしてください。`heap.roots` はこのあと置き換えられるからです。

# %% site
def consolidate(heap):
    """根リストを整理します。次数が同じ木を 2 本ずつまとめ、どの次数も多くて 1 本にしてから、heap.min を更新します。"""
    ### BEGIN SOLUTION
    A = {}                                  # 次数 → その木の根
    for w in list(heap.roots):
        x = w
        while x.degree in A:
            y = A.pop(x.degree)             # 次数が同じもう 1 本
            if y.key < x.key:
                x, y = y, x                 # x を根の小さいほうの木にする
            link(y, x)                      # x の次数が 1 増えたので、もう一度調べる
        A[x.degree] = x
    heap.roots = list(A.values())
    heap.min = min(heap.roots, key=lambda r: r.key)
    ### END SOLUTION

# %%
def fib_sort(keys):
    """全部 insert してから 1 つずつ extract_min すると、小さい順に並ぶはずです。"""
    heap = FibHeap()
    for k in keys:
        insert(heap, k)
    return [extract_min(heap).key for _ in keys]


def degrees_distinct(keys):
    """extract_min のたびに、構造が正しく、根の次数がどの 2 つも違うこと。"""
    heap = FibHeap()
    for k in keys:
        insert(heap, k)
    while heap.n:
        extract_min(heap)
        degs = [r.degree for r in heap.roots]
        if not verify(heap) or len(degs) != len(set(degs)):
            return False
    return True


check(fib_sort, [
    (([],), []),
    (([5],), [5]),
    (([14, 6, 21, 9, 3],), [3, 6, 9, 14, 21]),
    (([2, 2, 1, 2],), [1, 2, 2, 2]),
], name="consolidate")
check(fib_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 60))],), sorted), name="consolidate")
check(degrees_distinct, random_cases(lambda rng: ([rng.randint(0, 99) for _ in range(rng.randint(1, 60))],), lambda keys: True), name="consolidate")

# %% [markdown]
# 上の `demo` から最小値を取り出して、整理したあとに木が何本残るか見てみましょう。

# %%
try:
    print("取り出した値：", extract_min(demo).key)
    show(demo)
except NotImplementedError:
    print("✏️ 先に上の consolidate を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 3. `decrease_key` を書く
#
# 節点 x のキーを、より小さい k に変えます。
#
# 1. x が根のとき、または k が親より小さくならないときは、数を変えたらおしまいです。
# 2. そうでなければ `cut(heap, x)`：x を親 y の子から外して根リストに入れ、x の印を消します。
#    続いて `cascading_cut(heap, y)`：
#    - y が根：何もしません。
#    - y にまだ印がない：印をつけて終わりです。
#    - y にすでに印がある：y も `cut` で切り取り、y のもとの親に対して `cascading_cut` を続けます。
# 3. 最後に、k が `heap.min` より小さければ `heap.min` を更新します。
#
# `cascading_cut` はループで書いても、再帰で書いてもかまいません。

# %% site
def cut(heap, x):
    """x を親の下から切り取って、根リストに入れます。"""
    ### BEGIN SOLUTION
    y = x.parent
    y.children.remove(x)
    x.parent = None
    x.mark = False
    heap.roots.append(x)
    ### END SOLUTION


def cascading_cut(heap, y):
    """y は子を 1 つ失ったところ：1 回目なら印をつけ、2 回目なら y も切り取って、上へ続けます。"""
    ### BEGIN SOLUTION
    while y.parent is not None:
        if not y.mark:
            y.mark = True
            return
        z = y.parent
        cut(heap, y)
        y = z
    ### END SOLUTION


def decrease_key(heap, x, k):
    """節点 x のキーを、より小さい k に変えます。"""
    if k > x.key:
        raise ValueError("decrease_key はキーを小さくすることしかできません")
    ### BEGIN SOLUTION
    x.key = k
    y = x.parent
    if y is not None and x.key < y.key:     # ヒープの順序を破った：切り取る
        cut(heap, x)
        cascading_cut(heap, y)
    if x.key < heap.min.key:
        heap.min = x
    ### END SOLUTION

# %%
def preset():
    """サイトの図解と同じ例のヒープです。12 と 18 にはすでに印がついています。(heap, {キー: 節点}) を返します。"""
    heap, nodes = FibHeap(), {}

    def mk(key, mark, kids):
        x = FibNode(key)
        x.mark = mark
        nodes[key] = x
        for c in kids:
            c.parent = x
            x.children.append(c)
        heap.n += 1
        return x
    a = mk(5, False, [mk(12, True, [mk(18, True, [mk(30, False, [])]), mk(15, False, [])]), mk(9, False, [mk(14, False, [])]), mk(7, False, [])])
    b = mk(2, False, [mk(8, False, [])])
    heap.roots = [a, b, mk(26, False, [])]
    heap.min = b
    return heap, nodes


def after_decrease(old, new):
    """例のヒープで decrease_key を 1 回行い、(すべての根のキー, 印のあるキー, 最小値) を返します。"""
    heap, nodes = preset()
    decrease_key(heap, nodes[old], new)
    marked, stack = [], list(heap.roots)
    while stack:
        x = stack.pop()
        if x.mark:
            marked.append(x.key)
        stack += x.children
    return sorted(r.key for r in heap.roots), sorted(marked), heap.min.key


def simulate(ops):
    """一連の操作を実行し、extract のたびに取り出したキーを返します。構造が壊れたらすぐに None を返します。"""
    heap, handles, out = FibHeap(), [], []
    for op in ops:
        if op[0] == "insert":
            handles.append(insert(heap, op[1]))
        elif op[0] == "extract":
            z = extract_min(heap)
            out.append(None if z is None else z.key)
            if z is not None:
                z.parent = "取り出し済み"     # 目印をつけておき、あとの decrease では飛ばす
        else:
            _, i, delta = op
            if i < len(handles) and handles[i].parent != "取り出し済み":
                decrease_key(heap, handles[i], handles[i].key - delta)
        if not verify(heap):
            return None
    return out


def brute_simulate(ops):
    alive, out, keys = {}, [], []
    for op in ops:
        if op[0] == "insert":
            alive[len(keys)] = op[1]
            keys.append(op[1])
        elif op[0] == "extract":
            if alive:
                i = min(alive, key=lambda j: (alive[j], j))
                out.append(alive.pop(i))
            else:
                out.append(None)
        else:
            _, i, delta = op
            if i in alive:
                alive[i] -= delta
    return out


def make_ops(rng):
    """キーの下 3 桁は挿入した順番、減らす量は 1000 の倍数にします。こうすればどの時点でも同じキーが 2 つになることはなく、取り出す順番が 1 つに決まります。"""
    ops, inserted = [], 0
    for _ in range(rng.randint(1, 80)):
        r = rng.random()
        if r < 0.45 or not inserted:
            ops.append(("insert", rng.randint(0, 500) * 1000 + inserted))
            inserted += 1
        elif r < 0.7:
            ops.append(("extract",))
        else:
            ops.append(("decrease", rng.randrange(inserted), rng.randint(0, 200) * 1000))
    return (ops,)


check(after_decrease, [
    ((30, 1), ([1, 2, 5, 12, 18, 26], [], 1)),
    ((15, 10), ([2, 5, 10, 12, 26], [18], 2)),
    ((14, 11), ([2, 5, 26], [12, 18], 2)),
    ((7, 4), ([2, 4, 5, 26], [12, 18], 2)),
    ((9, 3), ([2, 3, 5, 26], [12, 18], 2)),
    ((5, 1), ([1, 2, 26], [12, 18], 1)),
], name="decrease_key")
check(simulate, random_cases(make_ops, brute_simulate), name="decrease_key")

# %% [markdown]
# ## 4. チャレンジ：フィボナッチヒープでダイクストラ法を書く
#
# フィボナッチヒープのいちばん有名な使い道は、ダイクストラ法の理論的な時間を O(E + V log V) にすることです。
# 辺 1 本が引き起こす `decrease_key` は多くても 1 回（償却 O(1)）、各頂点が `extract_min` されるのは多くても 1 回（償却 O(log V)）だからです。
#
# `dijkstra(n, edges, source)` を書いてください。頂点の番号は 0 から n − 1、`edges` は `(u, v, w)` の有向辺で、w ≥ 0 です。
# 長さ n の list を返し、i 番目には source から i までの最短距離を入れます。たどり着けなければ `None` です。
#
# やり方：最初は source だけをヒープに入れます。ある頂点に初めて出会ったら `insert` し、そのあとより短い道が見つかったら `decrease_key` します。
# これは LeetCode [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/) の核心です（あちらはすべての距離のうち最大のものを求めます）。

# %%
def dijkstra(n, edges, source):
    """source から各頂点までの最短距離を返します。たどり着けない頂点は None です。"""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [None] * n
    handle = [None] * n                     # 各頂点がヒープの中で対応する節点
    done = [False] * n
    heap = FibHeap()
    dist[source] = 0
    handle[source] = insert(heap, 0, source)
    while heap.n:
        z = extract_min(heap)
        u = z.value
        done[u] = True
        for v, w in adj[u]:
            if done[v]:
                continue
            nd = dist[u] + w
            if dist[v] is None:             # v に初めて出会った
                dist[v] = nd
                handle[v] = insert(heap, nd, v)
            elif nd < dist[v]:              # もっと短い道が見つかった
                dist[v] = nd
                decrease_key(heap, handle[v], nd)
    return dist
    ### END SOLUTION

# %%
def bellman_ford(n, edges, source):
    """比較用：いちばん遅いけれど、いちばん分かりやすい最短経路の求め方。"""
    dist = [None] * n
    dist[source] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] is not None and (dist[v] is None or dist[u] + w < dist[v]):
                dist[v] = dist[u] + w
    return dist


def make_graph(rng):
    n = rng.randint(1, 15)
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20)) for _ in range(rng.randint(0, 40))]
    return (n, edges, rng.randrange(n))


check(dijkstra, [
    ((1, [], 0), [0]),
    ((3, [(0, 1, 5)], 0), [0, 5, None]),
    ((4, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 7)], 0), [0, 3, 1, 4]),
    ((3, [(0, 1, 0), (1, 2, 0)], 2), [None, None, 0]),
])
check(dijkstra, random_cases(make_graph, bellman_ford))

# %% [markdown]
# ## 5. 小さな実験：最大の次数と、heapq との速さ比べ
#
# フィボナッチヒープは、節点が n 個のとき、どの節点の次数も log_φ n を超えないことを保証します（φ ≈ 1.618 は黄金比）。
# ランダムな操作を長く続けて、現れた最大の次数を記録してみます。続いて同じデータで、Python に組み込まれている `heapq`（二分ヒープ）と、並べ替えにかかる時間を比べます。

# %%
import heapq
import time

try:
    rng = random.Random(1910)
    heap, handles, worst = FibHeap(), [], []
    for step in range(30000):
        r = rng.random()
        if r < 0.5 or heap.n == 0:
            handles.append(insert(heap, rng.randint(0, 10 ** 6)))
        elif r < 0.75:
            extract_min(heap).parent = "gone"   # 目印：この節点はもうヒープを出た
        else:
            x = rng.choice(handles)
            if x.parent != "gone":
                decrease_key(heap, x, x.key - rng.randint(0, 1000))
        if step % 5000 == 4999 and heap.n:
            biggest = max(r.degree for r in heap.roots)
            worst.append((heap.n, biggest, math.log(heap.n) / math.log((1 + 5 ** 0.5) / 2)))
    for n_now, d, bound in worst:
        print(f"n = {n_now:>5}：根の最大次数 {d:>2}、理論上の上限 log_φ n ≈ {bound:5.1f}")

    data = [rng.random() for _ in range(20000)]
    t0 = time.perf_counter()
    fib_sort(data)
    t1 = time.perf_counter()
    h = list(data)
    heapq.heapify(h)
    [heapq.heappop(h) for _ in range(len(data))]
    t2 = time.perf_counter()
    print(f"20000 個の数を並べ替え：フィボナッチヒープ {t1 - t0:.3f} 秒、heapq {t2 - t1:.3f} 秒")
except NotImplementedError:
    print("✏️ 先に上の consolidate と decrease_key を完成させてから、このセルを実行してください。")

# %% [markdown]
# 最大の次数は理論上の上限までまだかなり余裕があります。これこそ、フィボナッチ数列を使ったあの証明が保証してくれていることです。
# そして `heapq` は何十倍も速く動きます。一つには C で書かれているからですが、同じ言語で書いたとしても、二分ヒープは 1 つの連続した配列に収まり、
# ポインタをたくさん持つ必要がないので、定数倍がずっと小さいのです。フィボナッチヒープの価値は「理論上の上界」にあり、とくに decrease-key がとても多いときに効いてきます。
# ふだんのプログラミングや問題を解くときには、`heapq` に「古くなったデータは取り出したときに飛ばす」工夫を組み合わせれば十分です。
#
# ## 次に学ぶこと
#
# - ダイクストラ法の解答例：[LeetCode 743. Network Delay Time](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0743_network_delay_time.py)
# - 次のノートブックは `ext-van-emde-boas.ipynb` です。キーがどれも小さな整数なら、O(log n) よりさらに速くできます。
