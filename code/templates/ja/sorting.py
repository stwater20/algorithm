"""
ソートのテンプレート：マージソート、3 分割クイックソート、計数ソート、複数キーのソート、転倒数
サイトの解説記事：https://algorithm.sectools.tw/ja/sorting/merge-sort/
                  https://algorithm.sectools.tw/ja/sorting/quick-sort/

どんなときに使うか：
    ふだんは sorted() や list.sort() をそのまま使えば十分です。安定な O(n log n) で、
    しかも C で書かれていてとても速いからです。
    このファイルは「ソートする過程そのものが答えになる」問題のためのものです。たとえば、
    マージしながら転倒数を数える、値の範囲が小さいので O(n + k) にしたい、
    「どちらを前にするか」の規則を自分で決めたい、といった場面です。

計算量（時間 / 空間）：
    merge_sort_count    O(n log n)    O(n)        安定、再帰なし、ついでに転倒数も数える
    quick_sort          O(n log n)    O(log n)    期待値。ピボットはランダムで、重複する値が多くても遅くならない
    counting_sort       O(n + k)      O(n + k)    k は値の範囲の大きさ

使い方：merge_sort([("b", 2), ("a", 2)], key=lambda p: p[1])  # 等しいときはもとの順番を保ちます
"""
import random
from functools import cmp_to_key
from typing import Callable, List, Optional, Tuple


# ------------------------------------------------------------
# 1. マージソート（ボトムアップ、安定）、ついでに転倒数を数える
# ------------------------------------------------------------
def merge_sort_count(a: List, key: Optional[Callable] = None) -> Tuple[List, int]:
    """ボトムアップのマージソート（安定）です。(ソート済みの新しいリスト, 転倒数) を返します。

    転倒数とは、i < j なのに a[i] のキー > a[j] のキーとなっている組の数です。これは「隣り合う 2 つの数の
    交換しかできないとき、並べ終えるのに最低何回の交換が必要か」とも等しくなります。やり方は、まず長さ 1 の
    小さな区間を 2 つずつマージし、続いて長さ 2、4、8……の区間をマージしていきます。
    """
    src = [(key(x) if key else x, x) for x in a]    # 各要素のキーを先に計算し、マージではキーだけを比べます
    n = len(src)
    dst = src[:]
    inversions = 0
    width = 1
    while width < n:
        for lo in range(0, n, 2 * width):
            mid, hi = min(lo + width, n), min(lo + 2 * width, n)
            i, j = lo, mid
            for t in range(lo, hi):
                # 「等しいときは左から取る」ことが安定性のかなめです。
                # もともと前にあったものは、マージしたあとも前にあります
                if i < mid and (j >= hi or src[i][0] <= src[j][0]):
                    dst[t] = src[i]
                    i += 1
                else:
                    # 右側の src[j] は、左側にまだ残っている mid - i 個の要素のどれよりも小さく、
                    # しかもそれらはみな src[j] より前にあります
                    inversions += mid - i
                    dst[t] = src[j]
                    j += 1
        src, dst = dst, src         # この巡の結果が、次の巡でマージする材料になります
        width *= 2
    return [x for _, x in src], inversions


def merge_sort(a: List, key: Optional[Callable] = None) -> List:
    """ソートした結果だけが欲しいとき用です。使い方は sorted(a, key=...) と同じです。"""
    return merge_sort_count(a, key)[0]


def count_inversions(a: List) -> int:
    """転倒数だけが欲しいとき用です。"""
    return merge_sort_count(a)[1]


# ------------------------------------------------------------
# 2. ランダム化 3 分割クイックソート（自前のスタックを使うので、再帰の深さの上限に引っかからない）
# ------------------------------------------------------------
def quick_sort(a: List) -> None:
    """a を直接書き換えます。

    3 分割では「ピボットと等しい」要素を真ん中に集めるので、そのあとはそれらを扱わずに済みます。
    """
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = a[random.randint(lo, hi)]   # ランダムに選んで、「すでに並んでいる」ときの最悪の場合を避けます
        lt, i, gt = lo, lo, hi
        # 途中ではずっと次の状態を保ちます：a[lo:lt] < pivot、a[lt:i] == pivot、a[gt+1:hi+1] > pivot
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1             # 交換して持ってきた数はまだ見ていないので、i は動かしません
            else:
                i += 1
        # 長いほうを先に、短いほうを後に積みます。短いほうが先に取り出されて処理されるので、
        # スタックに積まれるのは高々 O(log n) 件です
        if lt - lo > hi - gt:
            stack += [(lo, lt - 1), (gt + 1, hi)]
        else:
            stack += [(gt + 1, hi), (lo, lt - 1)]


# ------------------------------------------------------------
# 3. 計数ソート：値がどれも範囲の狭い整数のとき
# ------------------------------------------------------------
def counting_sort(a: List[int], lo: int, hi: int) -> List[int]:
    """a の値はすべて [lo, hi] の範囲にあるとします。

    まず各値が何回現れるかを数え、それから小さい順に書き戻します。
    """
    count = [0] * (hi - lo + 1)
    for x in a:
        count[x - lo] += 1
    out = []
    for offset, c in enumerate(count):
        out.extend([lo + offset] * c)
    return out


# ------------------------------------------------------------
# 4. 複数のキーでのソート：key= と functools.cmp_to_key
# ------------------------------------------------------------
def by_score_desc_then_name(records: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
    """(名前, 点数)：点数の高い順、点数が同じなら名前の辞書順に並べます。"""
    # 数値を大きい順にしたいなら、key の中で符号を反転するだけです。タプルは先頭の要素から順に比べられます
    return sorted(records, key=lambda r: (-r[1], r[0]))


def by_name_desc_then_score(records: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
    """名前は大きい順、名前が同じなら点数の小さい順に並べます。

    文字列には負の符号をつけられないので、代わりに安定ソートを 2 回行います。
    """
    out = sorted(records, key=lambda r: r[1])         # まず「副」のキーで並べます
    out.sort(key=lambda r: r[0], reverse=True)       # 次に主のキーで並べます。reverse=True でも安定です
    return out


def largest_concatenation(nums: List[int]) -> str:
    """非負整数をつなげて、いちばん大きな数字の文字列を作ります。たとえば [3, 30, 34] は "34330" になります。"""
    def compare(x: str, y: str) -> int:
        # 負の数を返すと x が前に来ます：「x のあとに y」と「y のあとに x」のどちらが大きいかを比べます
        if x + y == y + x:
            return 0
        return -1 if x + y > y + x else 1

    result = "".join(sorted(map(str, nums), key=cmp_to_key(compare)))
    return "0" if result.startswith("0") else result   # すべて 0 のときは、0 を 1 つだけ残します


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
def _self_test() -> None:
    assert merge_sort([]) == [] and counting_sort([], 0, 5) == [] and count_inversions([]) == 0
    scores = [("bo", 90), ("al", 85), ("cy", 90)]
    assert by_score_desc_then_name(scores) == [("bo", 90), ("cy", 90), ("al", 85)]
    assert by_name_desc_then_score([("a", 2), ("b", 9), ("a", 1)]) == [("b", 9), ("a", 1), ("a", 2)]
    assert largest_concatenation([3, 30, 34, 5, 9]) == "9534330"
    assert largest_concatenation([0, 0]) == "0"
    assert count_inversions([2, 4, 1, 3, 5]) == 3 and count_inversions([5, 4, 3, 2, 1]) == 10

    rng = random.Random(912)
    for _ in range(400):
        n = rng.randint(0, 60)
        a = [rng.randint(-5, 5) for _ in range(n)]          # 範囲を狭くして、わざと重複する値をたくさん作ります
        assert merge_sort(a) == sorted(a)
        b = a[:]
        quick_sort(b)
        assert b == sorted(a)
        assert counting_sort(a, -5, 5) == sorted(a)
        brute = sum(1 for i in range(n) for j in range(i + 1, n) if a[i] > a[j])
        assert count_inversions(a) == brute
        # 安定性：1 つ目の要素だけで並べたとき、同じキーどうしの間では
        # 2 つ目の要素（もとの位置）が増加したままであること
        pairs = [(x, i) for i, x in enumerate(a)]
        assert merge_sort(pairs, key=lambda p: p[0]) == sorted(pairs, key=lambda p: p[0])
        records = [(rng.choice("abc"), rng.randint(0, 3)) for _ in range(rng.randint(0, 8))]
        want = sorted(records, key=lambda r: (r[0], -r[1]), reverse=True)
        assert by_name_desc_then_score(records) == want

    big = list(range(20000, 0, -1)) + [7] * 20000           # すでに並んでいる（逆順）＋大量の重複
    quick_sort(big)
    assert big == sorted(big)


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
