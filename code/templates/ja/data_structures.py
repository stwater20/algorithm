"""
よく使うデータ構造のテンプレート：heapq、単調スタック、単調キュー、累積和、Fenwick 木、collections の早見表
サイトの解説記事：https://algorithm.sectools.tw/ja/sorting/heapsort/
                  https://algorithm.sectools.tw/ja/data-structures/elementary/

どんなときに使うか：
    「最小 / 最大のものを何度も取り出す」ならヒープ、「右側で自分より大きい最初の数」なら単調スタック、
    「各ウィンドウの最大値」なら単調キュー、「区間の和を何度も求める」なら累積和、
    区間の和を求める途中で値の書き換えもあるなら Fenwick 木を使います。

計算量（時間 / 空間）：
    heappush / heappop           O(log n)      O(1)
    top_k_largest                O(n log k)    O(k)
    merge_k_sorted               O(N log k)    O(N)    N はすべてのリストの長さの合計
    next_greater                 O(n)          O(n)    各位置がスタックに出入りするのは高々 1 回ずつ
    sliding_window_max           O(n)          O(k)
    build_prefix / rect_sum      O(n)          O(n)    表を作ったあとは、1 回の問い合わせが O(1)
    Fenwick add / prefix_sum     O(log n)      O(n)

使い方：fw = Fenwick(10); fw.add(3, 5); fw.range_sum(0, 4)   # 5
"""
import heapq
from collections import deque
from typing import List


# ------------------------------------------------------------
# 1. heapq：Python には最小ヒープしかなく、heap[0] がいつも最小値です
# ------------------------------------------------------------
#   heapq.heappush(heap, x)              入れる、O(log n)
#   heapq.heappop(heap)                  最小のものを取り出す、O(log n)
#   heapq.heapify(nums)                  既存のリストをその場でヒープにする、O(n)
#   heappush(heap, -x) / -heappop(heap)  最大ヒープ：入れるときに符号を反転し、取り出したらもう一度反転する
#   heappush(heap, (pri, idx, item))     タプルは先頭の要素から比べる。間に番号をはさめば item は比べられない
def top_k_largest(nums: List[int], k: int) -> List[int]:
    """大きいほうから k 個の数を、大きい順に返します。

    サイズ k の最小ヒープを保ち、その先頭が「いまの k 番目に大きい数」というしきい値になります。
    """
    if k <= 0:
        return []
    heap = []
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)      # 先頭を取り出してから x を入れます。別々に行うより速いです
    return sorted(heap, reverse=True)       # 同じことは heapq.nlargest(k, nums) とも書けます


def merge_k_sorted(lists: List[List[int]]) -> List[int]:
    """ソート済みの k 個のリストをマージします。

    ヒープには (値, 何番目のリストか, そのリストでの位置) を入れます。
    """
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        val, i, j = heapq.heappop(heap)
        out.append(val)
        if j + 1 < len(lists[i]):           # 同じリストの次の数を補充します
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out                              # 結果だけが欲しいなら list(heapq.merge(*lists)) でもかまいません


# ------------------------------------------------------------
# 2. 単調スタックと単調キュー
# ------------------------------------------------------------
def next_greater(nums: List[int]) -> List[int]:
    """ans[i]：nums[i] の右側で、nums[i] より大きい最初の数の位置。なければ -1 です。"""
    ans = [-1] * len(nums)
    stack = []                  # まだ答えを待っている位置。底から上に向かって、対応する値は大きくなりません
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = i            # x こそが、それらが待っていた「右側で最初の、より大きい数」です
        stack.append(i)
    return ans


def sliding_window_max(nums: List[int], k: int) -> List[int]:
    """長さ k の連続したウィンドウそれぞれの最大値を返します。"""
    dq = deque()                # 位置を入れます。値は後ろほど小さいので、先頭がウィンドウの最大値です
    out = []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()            # x 以下で、しかも x より先にウィンドウを出るので、もう最大値にはなれません
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()        # 先頭の位置はもうウィンドウの外に出ています
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


# ------------------------------------------------------------
# 3. 累積和（1 次元・2 次元）：どちらも左閉右開
# ------------------------------------------------------------
def build_prefix(nums: List[int]) -> List[int]:
    """prefix[i] は先頭から i 個の数の和です。nums[l:r] の合計 = prefix[r] - prefix[l]。"""
    prefix = [0] * (len(nums) + 1)
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x
    return prefix


def build_prefix_2d(grid: List[List[int]]) -> List[List[int]]:
    """P[r][c] は、左上の r 行 × c 列の部分の合計です。"""
    rows, cols = len(grid), (len(grid[0]) if grid else 0)
    P = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            # 上の部分 + 左の部分 - 2 回数えた左上の部分 + 自分自身
            P[r + 1][c + 1] = P[r][c + 1] + P[r + 1][c] - P[r][c] + grid[r][c]
    return P


def rect_sum(P: List[List[int]], r1: int, c1: int, r2: int, c2: int) -> int:
    """r1 行目から r2-1 行目、c1 列目から c2-1 列目までの長方形の合計を返します。"""
    return P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]


# ------------------------------------------------------------
# 4. Fenwick 木（binary indexed tree, BIT）：1 点への加算と累積和
# ------------------------------------------------------------
class Fenwick:
    """外からは 0 始まりの添字で使います。

    内部は 1 始まりなので、i & (-i)（いちばん下の 1 のビット）を使った移動がうまくいきます。
    """

    def __init__(self, n: int) -> None:
        self.n = n
        self.tree = [0] * (n + 1)

    def add(self, i: int, delta: int) -> None:
        """nums[i] += delta。"""
        i += 1
        while i <= self.n:
            self.tree[i] += delta
            i += i & (-i)       # いちばん下の 1 のビットを足す：次の「i を受け持つ」マスへ移ります

    def prefix_sum(self, i: int) -> int:
        """nums[0] + ... + nums[i-1]。"""
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & (-i)       # いちばん下の 1 のビットを取り除く：ひとつ前の区間へ移ります
        return total

    def range_sum(self, left: int, right: int) -> int:
        """nums[left:right] の合計です。"""
        return self.prefix_sum(right) - self.prefix_sum(left)


# ------------------------------------------------------------
# 5. collections の早見表
# ------------------------------------------------------------
#   Counter：個数を数える
#     cnt = Counter("banana")       → a が 3 回、n が 2 回、b が 1 回
#     cnt.most_common(2)            → [('a', 3), ('n', 2)]
#     cnt["z"]                      → 0（一度も出てこないキーは 0 を返し、エラーにはなりません）
#     Counter(s) == Counter(t)      → s と t がまったく同じ文字の組み合わせでできている（アナグラム）
#   defaultdict：はじめて出てきたキーに、初期値を自動で用意してくれる
#     graph = defaultdict(list); graph[u].append(v)
#     freq = defaultdict(int); freq[x] += 1
#   deque：両端どちらでも O(1) で出し入れできる（list.pop(0) は O(n) なので、キューに使うと遅い）
#     dq.append(x) / dq.appendleft(x) / dq.pop() / dq.popleft()
#     deque(maxlen=k)               → 最後に入れた k 個だけを残す


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import random


def _self_test() -> None:
    assert top_k_largest([5, 1, 9, 3, 7], 3) == [9, 7, 5] and top_k_largest([1], 0) == []
    assert merge_k_sorted([[1, 4], [], [2, 3, 9]]) == [1, 2, 3, 4, 9]
    assert next_greater([2, 1, 2, 4, 3]) == [3, 2, 3, -1, -1]
    assert sliding_window_max([1, 3, -1, -3, 5, 3], 3) == [3, 3, 5, 5]
    heap = [-x for x in [3, 8, 1]]          # 最大ヒープ：すべて符号を反転します
    heapq.heapify(heap)
    assert [-heapq.heappop(heap) for _ in range(3)] == [8, 3, 1]

    rng = random.Random(239)
    for _ in range(300):
        n = rng.randint(0, 20)
        nums = [rng.randint(-5, 5) for _ in range(n)]
        k = rng.randint(0, n + 1)
        assert top_k_largest(nums, k) == sorted(nums, reverse=True)[:k]
        lists = [sorted(rng.sample(range(20), rng.randint(0, 4))) for _ in range(rng.randint(0, 4))]
        assert merge_k_sorted(lists) == sorted(x for lst in lists for x in lst)
        assert next_greater(nums) == [next((j for j in range(i + 1, n) if nums[j] > nums[i]), -1)
                                      for i in range(n)]
        if 1 <= k <= n:
            assert sliding_window_max(nums, k) == [max(nums[i:i + k]) for i in range(n - k + 1)]
        # 累積和と Fenwick 木：一度照らし合わせたあと、値をランダムに変えても区間和が正しく追従すること
        prefix, fw = build_prefix(nums), Fenwick(n)
        for i, x in enumerate(nums):
            fw.add(i, x)
        left, right = sorted(rng.choices(range(n + 1), k=2))
        assert prefix[right] - prefix[left] == fw.range_sum(left, right) == sum(nums[left:right])
        for _ in range(10 if n else 0):
            i, d = rng.randrange(n), rng.randint(-3, 3)
            nums[i] += d
            fw.add(i, d)
            left, right = sorted(rng.choices(range(n + 1), k=2))
            assert fw.range_sum(left, right) == sum(nums[left:right])
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        grid = [[rng.randint(-5, 5) for _ in range(cols)] for _ in range(rows)]
        P = build_prefix_2d(grid)
        r1, c1 = rng.randint(0, rows), rng.randint(0, cols)
        r2, c2 = rng.randint(r1, rows), rng.randint(c1, cols)
        assert rect_sum(P, r1, c1, r2, c2) == sum(sum(row[c1:c2]) for row in grid[r1:r2])


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
