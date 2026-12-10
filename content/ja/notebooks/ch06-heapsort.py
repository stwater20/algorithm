# %% [markdown]
# # ヒープソート（Heapsort）
#
# 対応する記事：[ヒープソート（Heapsort）](https://algorithm.sectools.tw/ja/sorting/heapsort/)
#
# 1. 配列を木として見る：親と子の位置
# 2. `sift_down` を自分で書く：下への調整
# 3. `build_max_heap` と `heap_sort` を自分で書く
# 4. 最大ヒープの優先度付きキューを自分で書く：`heap_push`、`heap_pop_max`
# 5. チャレンジ：データが 1 つずつ届くたびに、k 番目に大きい数を答える（LeetCode 703 のタイプ）
# 6. 小さな実験：下からのヒープ構築は、本当に O(n) で済むのか？

# %% [include] _check.py

# %% [markdown]
# ## 1. 配列を木として見る
#
# 位置は 0 から数えます。位置 `k` の子は `2k + 1` と `2k + 2`、親は `(k - 1) // 2` です。
# 下では、最大ヒープを 1 段ずつ表示してから、各位置の子を並べます。

# %%
import heapq


def parent(k):
    return (k - 1) // 2


def children(k, n):
    """長さ n のヒープで、位置 k の子（の位置）を返します。"""
    return [c for c in (2 * k + 1, 2 * k + 2) if c < n]


def show_tree(a):
    """配列を 1 段ずつ表示して、どんな木に対応しているかを見ます。"""
    level, start = 0, 0
    while start < len(a):
        row = a[start:start + 2 ** level]
        print(f"{level} 段目（位置 {start}〜{start + len(row) - 1}）：{row}")
        start += 2 ** level
        level += 1


def is_max_heap(a, n=None):
    """a の先頭 n 個が最大ヒープかどうか：どの親も子より小さくないか。"""
    n = len(a) if n is None else n
    return all(a[parent(k)] >= a[k] for k in range(1, n))


demo = [9, 4, 7, 3, 1, 2]
show_tree(demo)
for k in range(len(demo)):
    kids = [demo[c] for c in children(k, len(demo))]
    print(f"位置 {k} の {demo[k]}：子は {kids if kids else '（なし。葉です）'}")
print("最大ヒープですか？", is_max_heap(demo))

# %% [markdown]
# ## 2. `sift_down` を自分で書く
#
# 前提：位置 `i` の 2 つの部分木はもう最大ヒープで、`a[i]` 自身だけが小さすぎるかもしれません。
# やり方：大きいほうの子を見つけ、`a[i]` がそれより小さければ交換し、新しい位置で続けます。交換が要らなくなるか、子がなくなったら終わりです。
#
# `a[0..n-1]` だけを見て（`n` から先はないものとして扱います）、交換した回数の合計を返してください。第 6 節の実験で使います。

# %% site
def sift_down(a, i, n):
    """a[i] を a[0..n-1] の中で正しい位置まで下へ調整し（a を直接書き換え）、交換の回数を返します。"""
    ### BEGIN SOLUTION
    swaps = 0
    while 2 * i + 1 < n:                    # i にまだ子がある
        c = 2 * i + 1                       # まず左の子が大きいと仮定
        if c + 1 < n and a[c + 1] > a[c]:
            c += 1                          # 右の子のほうが大きい
        if a[c] <= a[i]:
            break                           # もう最大ヒープのルールを満たしている
        a[i], a[c] = a[c], a[i]
        i = c
        swaps += 1
    return swaps
    ### END SOLUTION

# %%
def subtree(i, n):
    """位置 i の下にある（i を含む）すべての位置。"""
    out, todo = [], [i]
    while todo:
        k = todo.pop()
        if k < n:
            out.append(k)
            todo += [2 * k + 1, 2 * k + 2]
    return set(out)


def sift_down_works(a, i, n):
    """あなたの sift_down を呼び、i の下が最大ヒープになったか、ほかの位置が動いていないかを確かめます。"""
    before = list(a)
    sift_down(a, i, n)
    inside = subtree(i, n)
    return (sorted(a) == sorted(before)
            and all(a[k] == before[k] for k in range(len(a)) if k not in inside)
            and all(a[parent(k)] >= a[k] for k in inside if k != i))


def make_sift_case(rng):
    """まず正しい最大ヒープを作り、ある位置をランダムな数（たいてい小さすぎる）に置き換えます。"""
    a = [-x for x in (rng.randint(0, 50) for _ in range(rng.randint(1, 20)))]
    heapq.heapify(a)                        # 符号を反転した最小ヒープは、もとの数の最大ヒープ
    a = [-x for x in a]
    i = rng.randint(0, len(a) - 1)
    a[i] = rng.randint(0, 50)
    return (a, i, len(a))


# まず交換回数を確かめる：1 は 9 と、次に 7 と交換して、合計 2 回
check(sift_down, [
    (([1, 9, 8, 7, 6, 5, 4], 0, 7), 2),
    (([9, 8, 7], 0, 3), 0),
    (([5], 0, 1), 0),
    (([2, 1, 30, 40], 0, 2), 0),            # 先頭 2 個だけを見る：2 の子は 1 だけ
])
check(sift_down_works, random_cases(make_sift_case, lambda a, i, n: True), name="sift_down")

# %% [markdown]
# ## 3. `build_max_heap` と `heap_sort` を自分で書く
#
# - ヒープ構築：子を持つ最後の位置 `n // 2 - 1` から始めて、後ろから前へ、各位置で 1 回ずつ `sift_down` をします。
# - ソート：根（最大値）とヒープの最後のマスを交換し、ヒープを 1 つ縮めて、根で `sift_down` をします。残りが 1 個になるまでくり返します。

# %% site
def build_max_heap(a):
    """a をその場で最大ヒープに整え、a を返します。"""
    ### BEGIN SOLUTION
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):     # 下から上へ
        sift_down(a, i, n)
    return a
    ### END SOLUTION


def heap_sort(a):
    """ヒープソートで a を小さい順に並べ（その場で書き換え）、a を返します。"""
    ### BEGIN SOLUTION
    build_max_heap(a)
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]         # 最大の数をヒープの最後のマスへ
        sift_down(a, 0, end)                # ヒープを 1 つ縮めて根を直す
    return a
    ### END SOLUTION

# %%
def build_works(a):
    b = build_max_heap(list(a))
    return b is not None and is_max_heap(b) and sorted(b) == sorted(a)


check(build_works, [(([],), True), (([2, 9, 4, 7, 1, 8],), True), (([1, 2, 3, 4, 5, 6, 7],), True)], name="build_max_heap")
check(build_works, random_cases(lambda rng: ([rng.randint(0, 30) for _ in range(rng.randint(0, 30))],), lambda a: True),
      name="build_max_heap")
check(heap_sort, [
    (([],), []),
    (([7],), [7]),
    (([4, 1, 7, 3, 9, 2],), [1, 2, 3, 4, 7, 9]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([5, 4, 3, 2, 1],), [1, 2, 3, 4, 5]),
])
check(heap_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],), sorted))

# %% [markdown]
# ## 4. 最大ヒープの優先度付きキュー
#
# - `heap_push(h, x)`：`x` を最後につなぎ、親より大きいあいだは上と交換します（上へ浮かせる）。
# - `heap_pop_max(h)`：根を覚えておき、最後の数を根へ移して 1 つ短くしてから `sift_down` をします。ヒープが空なら `None` を返します。
#
# テストでは一連の操作をシミュレーションし、1 ステップごとに `h` がまだ最大ヒープかどうかを確かめます。

# %%
def heap_push(h, x):
    """最大ヒープ h に x を入れます（h を直接書き換え）。"""
    ### BEGIN SOLUTION
    h.append(x)
    k = len(h) - 1
    while k > 0 and h[(k - 1) // 2] < h[k]:
        p = (k - 1) // 2
        h[k], h[p] = h[p], h[k]             # 親より大きいので上と交換
        k = p
    ### END SOLUTION


def heap_pop_max(h):
    """最大ヒープ h から最大値を取り出して返します（h を直接書き換え）。h が空なら None を返します。"""
    ### BEGIN SOLUTION
    if not h:
        return None
    top = h[0]
    last = h.pop()
    if h:
        h[0] = last                         # 最後の数を根へ移す
        sift_down(h, 0, len(h))
    return top
    ### END SOLUTION

# %%
def run_ops(ops):
    """操作を順に実行します：('push', x) または ('pop',)。pop の結果を返します。途中でヒープでなくなったら 'もうヒープではありません' を返します。"""
    h, out = [], []
    for op in ops:
        if op[0] == "push":
            heap_push(h, op[1])
        else:
            out.append(heap_pop_max(h))
        if not is_max_heap(h):
            return "もうヒープではありません"
    return out


def run_ops_brute(ops):
    """比べる相手：ふつうの list を使い、pop のたびに最大値を探します。"""
    items, out = [], []
    for op in ops:
        if op[0] == "push":
            items.append(op[1])
        else:
            out.append(items.pop(items.index(max(items))) if items else None)
    return out


def make_ops(rng):
    return ([("push", rng.randint(0, 40)) if rng.random() < 0.6 else ("pop",) for _ in range(rng.randint(1, 40))],)


check(run_ops, [
    (([("pop",)],), [None]),
    (([("push", 3), ("push", 8), ("push", 5), ("pop",), ("pop",), ("pop",), ("pop",)],), [8, 5, 3, None]),
    (([("push", 4), ("push", 4), ("pop",), ("push", 9), ("pop",), ("pop",)],), [4, 9, 4]),
], name="heap_push / heap_pop_max")
check(run_ops, random_cases(make_ops, run_ops_brute), name="heap_push / heap_pop_max")

# %% [markdown]
# ## 5. チャレンジ：いつでも k 番目に大きい数を答える
#
# 数が 1 つずつ届きます。届くたびに「ここまでで k 番目に大きい数はいくつか」を答えてください（まだ k 個そろっていなければ `None`）。
# これはまさに LeetCode [703. Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/) のタイプの問題です。
# [347. Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) でも同じ考え方が使えます。
#
# ヒント：Python の `heapq`（最小ヒープ）で「今の上位 k 件」を持ち続けると、根の `h[0]` が k 番目に大きい数、つまり合格ラインになります。
# 新しい数が合格ラインより大きければ、`heapq.heapreplace` で合格ラインと入れ替えます。1 つの数につき O(log k) で済みます。

# %%
def kth_largest_stream(k, stream):
    """list を返します：i 番目の要素は、stream の先頭 i + 1 個の中で k 番目に大きい数です（k 個に満たなければ None）。"""
    ### BEGIN SOLUTION
    h = []                                  # 最小ヒープ。最大 k 個：今の上位 k 件
    out = []
    for x in stream:
        if len(h) < k:
            heapq.heappush(h, x)
        elif x > h[0]:
            heapq.heapreplace(h, x)         # 合格ラインを追い出して新しい数を入れる
        out.append(h[0] if len(h) == k else None)
    return out
    ### END SOLUTION

# %%
def kth_largest_brute(k, stream):
    out = []
    for i in range(len(stream)):
        seen = sorted(stream[:i + 1], reverse=True)
        out.append(seen[k - 1] if len(seen) >= k else None)
    return out


check(kth_largest_stream, [
    ((1, []), []),
    ((1, [3, 1, 4]), [3, 3, 4]),
    ((3, [5, 2, 8, 1, 9, 6]), [None, None, 2, 2, 5, 6]),
    ((2, [7, 7, 7]), [None, 7, 7]),
])
check(kth_largest_stream, random_cases(
    lambda rng: (rng.randint(1, 5), [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]),
    kth_largest_brute,
))

# %% [markdown]
# ## 6. 小さな実験：下からのヒープ構築は、本当に O(n) で済むのか？
#
# 「小さい順に並んだ」データ（最大ヒープにとってはいちばん大変）を使って、2 つの作り方の交換回数を比べます。
#
# - 下から上へ：あなたが書いた `sift_down` を使います。
# - 1 つずつ入れる：新しい数はどれも上へ浮かせる必要があります（ここでは回数を数える版を別に書いています）。

# %%
def swaps_bottom_up(data):
    a, total = list(data), 0
    for i in range(len(a) // 2 - 1, -1, -1):
        total += sift_down(a, i, len(a))
    return total


def swaps_one_by_one(data):
    h, total = [], 0
    for x in data:
        h.append(x)
        k = len(h) - 1
        while k > 0 and h[(k - 1) // 2] < h[k]:
            h[k], h[(k - 1) // 2] = h[(k - 1) // 2], h[k]
            k = (k - 1) // 2
            total += 1
    return total


try:
    for n in [1000, 10000, 100000]:
        data = list(range(n))
        up, one = swaps_bottom_up(data), swaps_one_by_one(data)
        print(f"n = {n:>6}：下から上へ {up:>8,} 回（約 {up / n:.2f} n）、1 つずつ入れる {one:>9,} 回（約 {one / n:.2f} n）")
except (NotImplementedError, TypeError):
    print("✏️ 先に上の sift_down を書き上げてから（交換回数を返すのを忘れずに）、このセルを実行してください。")

# %% [markdown]
# 下から上への交換回数はずっと n 未満で、n が 10 倍になると回数もほぼ 10 倍になります。これが O(n) です。
# 1 つずつ入れる方法では、数はそれぞれ平均で log n 段ほど浮き上がるので、回数と n の比がだんだん大きくなります。こちらは O(n log n) です。
#
# ## 次に進むには
#
# - LeetCode：[347. Top K Frequent Elements](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0347_top_k_frequent_elements.py)、[703. Kth Largest Element in a Stream](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0703_kth_largest_element_in_a_stream.py)、[215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py)（解答のコメントは中国語です）
# - 次のノートブックは `ch07-quick-sort.ipynb` です。まったく別の考え方で、まず 2 つのグループに分けてから、それぞれを並べます。
