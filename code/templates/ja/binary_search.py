"""
二分探索のテンプレート：lower_bound / upper_bound、答えを二分探索、浮動小数点数の二分探索、回転配列
サイトの解説記事：https://algorithm.sectools.tw/ja/searching/binary-search/

どんなときに使うか：
    1. 配列がソート済みで、「x 以上になる最初の位置」や「x より大きくなる最初の位置」を知りたいとき。
    2. 答えに単調性があるとき：判定 ok(x) が、x を大きくしていくと一度 False から True に変わり、
       そのあとはずっと True のまま（たとえば「各区間の和を x 以内にして分けられるか？」）。
       このときは答えそのものを二分探索して、最初に True になる x を見つけられます。
    このファイルではすべて「左閉右開」の範囲 [lo, hi) を使います。lo は含み、hi は含みません。
    ループの条件は lo < hi で、ループを抜けたときの lo が答えです。

計算量（時間 / 空間）：
    lower_bound / upper_bound    O(log n)           O(1)
    first_true                   O(log(hi - lo))    O(1)    ok を呼ぶ回数のことです
    float_search                 O(iterations)      O(1)    1 回ごとに範囲が半分になります
    search_rotated               O(log n)           O(1)

使い方：i = lower_bound([1, 3, 3, 5], 3)   # 1
"""
import bisect
from typing import Callable, List, Optional


# ------------------------------------------------------------
# 1. lower_bound / upper_bound（左閉右開）
# ------------------------------------------------------------
def lower_bound(a: List, x, lo: int = 0, hi: Optional[int] = None) -> int:
    """ソート済みの a[lo:hi] の中で、x 以上になる最初の位置を返します。すべて x 未満なら hi を返します。"""
    if hi is None:
        hi = len(a)
    while lo < hi:
        mid = (lo + hi) // 2        # Python の整数はオーバーフローしません（C/C++ なら lo + (hi - lo) / 2）
        if a[mid] < x:
            lo = mid + 1            # mid は小さすぎるので、答えは必ずそれより右にあります
        else:
            hi = mid                # mid 自身が答えかもしれないので、範囲に残しておきます
    return lo


def upper_bound(a: List, x, lo: int = 0, hi: Optional[int] = None) -> int:
    """x より大きくなる最初の位置を返します。lower_bound との違いは、比較に等号がつくところだけです。"""
    if hi is None:
        hi = len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    return lo


# ------------------------------------------------------------
# 2. 標準ライブラリの bisect：上の関数と一対一に対応し、C で書かれているので速いです
# ------------------------------------------------------------
#   bisect.bisect_left(a, x)    は lower_bound(a, x) と同じ
#   bisect.bisect_right(a, x)   は upper_bound(a, x) と同じ
#   bisect.insort(a, x)         x を a に挿入し、ソート順を保つ（位置を探すのは O(log n)、挿入そのものは O(n)）
#   注意：bisect の key= 引数は Python 3.10 以上が必要です。
#         古い版では、先に「キー」だけのリストを別に作って、それを探してください。
def count_between(a: List, left, right) -> int:
    """ソート済みの a の中に、[left, right] の範囲に入る数がいくつあるかを返します。"""
    return bisect.bisect_right(a, right) - bisect.bisect_left(a, left)


def index_of(a: List, x) -> int:
    """x が最初に現れる位置を返します。見つからなければ -1 を返します。"""
    i = bisect.bisect_left(a, x)
    return i if i < len(a) and a[i] == x else -1


# ------------------------------------------------------------
# 3. 答えを二分探索する：ok(x) が成り立つ最初の x を探す
# ------------------------------------------------------------
def first_true(lo: int, hi: int, ok: Callable[[int], bool]) -> int:
    """[lo, hi) の中で ok(x) が True になる最初の x を返します。どれも成り立たなければ hi を返します。

    ok は F F F T T T の形でなければいけません。
    """
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_largest_part(nums: List[int], k: int) -> int:
    """例：非負整数の配列を、k 個以下の連続した区間に分けます。

    「いちばん大きい区間の和」をできるだけ小さくしたときの、その最小値を返します。
    """
    def ok(limit: int) -> bool:
        # どの区間の和も limit を超えないようにするとして、左から詰められるだけ詰め、
        # 最低いくつの区間が必要かを数えます
        parts, total = 1, 0
        for x in nums:
            if x > limit:
                return False
            if total + x > limit:
                parts, total = parts + 1, 0
            total += x
        return parts <= k

    # limit が大きいほど分けやすいので、ok は単調です。limit = sum(nums) なら必ず分けられます
    return first_true(0, sum(nums) + 1, ok)


# ------------------------------------------------------------
# 4. 浮動小数点数の二分探索：決まった回数だけ回し、while hi - lo > eps は使わない
# ------------------------------------------------------------
def float_search(lo: float, hi: float, ok: Callable[[float], bool], iterations: int = 100) -> float:
    """ok が False から True に変わる境目（の近似値）を返します。

    浮動小数点数の精度には限りがあるので、eps を小さくしすぎると hi - lo がいつまでも縮まらず、
    ループが止まらなくなることがあります。100 回と決めて回せば、範囲はもとの 2 の -100 乗まで縮み、
    double で表せる精度をとっくに超えています。
    """
    for _ in range(iterations):
        mid = (lo + hi) / 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


# ------------------------------------------------------------
# 5. 回転させた増加配列、たとえば [4, 5, 6, 1, 2, 3]（要素はすべて異なる）
# ------------------------------------------------------------
def rotation_point(a: List[int]) -> int:
    """最小値の位置を返します。

    最小値とその右側の数はすべて a[-1] 以下、左側の数はすべて a[-1] より大きいので、
    ちょうど F F F T T T の形になります。
    """
    return first_true(0, len(a), lambda i: a[i] <= a[-1])


def search_rotated(a: List[int], target: int) -> int:
    """回転させた増加配列の中から target の位置を探します。見つからなければ -1 を返します。"""
    if not a:
        return -1
    k = rotation_point(a)
    # a[k:] と a[:k] はそれぞれ増加列です。target <= a[-1] なら、target があるとすれば右側の部分だけです
    lo, hi = (k, len(a)) if target <= a[-1] else (0, k)
    i = lower_bound(a, target, lo, hi)
    return i if i < hi and a[i] == target else -1


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import itertools
import random


def _self_test() -> None:
    assert lower_bound([], 5) == 0 and upper_bound([1, 3, 3, 5], 3) == 3
    assert count_between([1, 3, 3, 5, 8], 2, 5) == 3 and index_of([1, 3], 2) == -1
    assert first_true(0, 10, lambda m: m * m > 50) == 8     # 2 乗が 50 を超える最初の整数
    assert abs(float_search(0, 2, lambda x: x * x >= 2) - 2 ** 0.5) < 1e-12
    assert search_rotated([4, 5, 6, 1, 2, 3], 6) == 2 and search_rotated([2, 1], 3) == -1

    rng = random.Random(704)
    for _ in range(500):
        a = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 15)))
        x = rng.randint(-2, 22)
        assert lower_bound(a, x) == bisect.bisect_left(a, x)
        assert upper_bound(a, x) == bisect.bisect_right(a, x)
        assert index_of(a, x) == (a.index(x) if x in a else -1)
        # 回転配列：list.index の結果と照らし合わせます
        b = sorted(set(a))
        r = rng.randint(0, len(b))
        rotated = b[r:] + b[:r]
        assert search_rotated(rotated, x) == (rotated.index(x) if x in rotated else -1)
        # 区間に分ける問題：すべての分け方を試します
        nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 7))]
        k = rng.randint(1, len(nums))
        brute = min(
            max(sum(nums[i:j]) for i, j in zip((0,) + cuts, cuts + (len(nums),)))
            for c in range(k) for cuts in itertools.combinations(range(1, len(nums)), c)
        )
        assert min_largest_part(nums, k) == brute
        # 浮動小数点数：立方根
        c = rng.uniform(0, 1000)
        assert abs(float_search(0, max(1.0, c), lambda t: t ** 3 >= c) - c ** (1 / 3)) < 1e-9


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
