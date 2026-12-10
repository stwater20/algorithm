"""
動的計画法のテンプレート：メモ化、ボトムアップの表、LIS、LCS、0/1 ナップサック、硬貨の両替、編集距離
サイトの解説記事：https://algorithm.sectools.tw/ja/techniques/dynamic-programming/

どんなときに使うか：
    大きな問題を「同じ形をした小さな問題」に分けられて、しかも同じ小さな問題を何度も聞かれるとき。
    まず状態（dp[i] が何を表すか）と遷移（dp[i] をどのマスから計算するか）をはっきりさせれば、
    プログラムは順番どおりに表を埋めていくだけです。
    いちばん考えやすいのは再帰＋メモ化です。再帰が深くなりすぎるときや、メモリを節約したいときに、
    ボトムアップのループに書き換えましょう。

計算量（時間 / 空間）：
    frog_memo / frog_table    O(n)          O(n)
    lis                       O(n log n)    O(n)
    lcs / edit_distance       O(n * m)      O(n * m)
    knapsack_01               O(n * W)      O(W)        W はナップサックの容量
    min_coins / count_ways    O(k * A)      O(A)        k は硬貨の種類数、A は目標の金額

使い方：lis([3, 1, 4, 1, 5, 9, 2, 6])   # [1, 4, 5, 6]（答えは 1 通りとは限らず、これはそのうちの 1 つです）
"""
from bisect import bisect_left
from functools import lru_cache
from typing import List


# ------------------------------------------------------------
# 1. メモ化（lru_cache）と 1 次元の表：同じ問題の 2 通りの書き方
# ------------------------------------------------------------
# 例：一列に並んだ石の高さが h です。0 番目の石から出発し、1 回に 1 個か 2 個先の石へ跳びます。
#     1 回のコストは 2 つの石の高さの差です。最後の石まで跳ぶときの、コストの合計の最小値は？
def frog_memo(h: List[int]) -> int:
    """トップダウン：定義どおりに再帰を書き、計算済みの答えは lru_cache が覚えておいてくれます。"""
    # maxsize=None：すべて覚えます。引数はハッシュ可能でなければいけません（リストは先にタプルに変換します）
    @lru_cache(maxsize=None)
    def best(i: int) -> int:
        """0 番目の石から i 番目の石まで跳ぶときの最小コスト。"""
        if i == 0:
            return 0
        cost = best(i - 1) + abs(h[i] - h[i - 1])
        if i >= 2:
            cost = min(cost, best(i - 2) + abs(h[i] - h[i - 2]))
        return cost

    # 再帰の深さはおよそ n です。n が 1000〜2000 を超えるなら、先に sys.setrecursionlimit を設定するか、
    # 下のループ版を使いましょう
    answer = best(len(h) - 1)
    best.cache_clear()              # 関数がグローバルなら、次のテストケースの前に必ずキャッシュをクリアします
    return answer


def frog_table(h: List[int]) -> int:
    """ボトムアップ：dp[i] は dp[i-1] と dp[i-2] だけに依存するので、左から右へ埋めていけば十分です。"""
    dp = [0] * len(h)
    for i in range(1, len(h)):
        dp[i] = dp[i - 1] + abs(h[i] - h[i - 1])
        if i >= 2:
            dp[i] = min(dp[i], dp[i - 2] + abs(h[i] - h[i - 2]))
    return dp[-1]


# ------------------------------------------------------------
# 2. 最長増加部分列（LIS）、O(n log n) で答えを 1 つ復元する
# ------------------------------------------------------------
def lis(nums: List[int]) -> List[int]:
    """最長の「狭義」増加部分列を返します。

    「広義」（等しくてもよい）にしたいときは、bisect_left を bisect_right に変えてください。
    """
    tails = []                      # tails[k]：長さ k+1 の増加部分列の末尾として、ありうる最小の値
    tails_at = []                   # その末尾の、nums の中での位置
    prev = [-1] * len(nums)         # prev[i]：nums[i] で終わる部分列の、ひとつ前の要素の位置
    for i, x in enumerate(nums):
        # tails は必ず増加しているので二分探索できます。x は長さ k の部分列の後ろにつなげられます
        k = bisect_left(tails, x)
        if k > 0:
            prev[i] = tails_at[k - 1]
        if k == len(tails):
            tails.append(x)
            tails_at.append(i)
        else:
            tails[k], tails_at[k] = x, i    # 同じ長さで末尾がより小さければ、このあと後ろにつなげやすくなります
    out = []
    i = tails_at[-1] if tails_at else -1
    while i != -1:                  # いちばん長い部分列の末尾から、prev をたどって戻ります
        out.append(nums[i])
        i = prev[i]
    return out[::-1]


# ------------------------------------------------------------
# 3. 2 次元の表：最長共通部分列（LCS）と編集距離
# ------------------------------------------------------------
def lcs(a: str, b: str) -> str:
    """最長共通部分列のうち 1 つを返します。dp[i][j]：a の先頭 i 文字と b の先頭 j 文字の LCS の長さ。"""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]      # 1 行 1 列ぶん多く確保し、空文字列を表します
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    out = []
    i, j = n, m
    while i > 0 and j > 0:          # 右下の角から戻ります：1 歩ごとに「答えがどこから来たか」のマスへ戻ります
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


def edit_distance(a: str, b: str) -> int:
    """a を b に変えるのに、「1 文字の挿入・削除・置換」が最低何回必要かを返します。"""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i                # a の先頭 i 文字をすべて削除する
    for j in range(m + 1):
        dp[0][j] = j                # 空文字列から j 文字を挿入する
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]     # 最後の文字が同じなら、そこには手を加えなくてよい
            else:                   # 順に：a[i-1] を削除、b[j-1] を挿入、a[i-1] を b[j-1] に置換
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    return dp[n][m]


# ------------------------------------------------------------
# 4. ナップサックと硬貨の両替：1 次元配列で、ループの向きが意味を決める
# ------------------------------------------------------------
def knapsack_01(weights: List[int], values: List[int], capacity: int) -> int:
    """各品物は高々 1 回しか取れず、重さの合計は capacity 以下。価値の合計の最大値を返します。"""
    dp = [0] * (capacity + 1)       # dp[c]：容量 c 以内で得られる最大の価値
    for w, v in zip(weights, values):
        # 容量は「大きいほうから小さいほうへ」更新します。このとき dp[c - w] はまだこの品物で更新されておらず、
        # 「まだそれを取っていない」状態を表すので、各品物は高々 1 回しか数えられません。小さいほうから
        # 更新すると、dp[c - w] がすでにこの品物を取ったあとの値になっていることがあり、同じ品物を何度も
        # 取れてしまいます。それは「各品物が無限にある」個数制限なしナップサック（unbounded knapsack）です。
        for c in range(capacity, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[capacity]


def min_coins(coins: List[int], amount: int) -> int:
    """どの硬貨も無限にあるとき、amount を作るのに最低何枚必要かを返します。作れなければ -1 です。"""
    INF = float("inf")
    dp = [0] + [INF] * amount       # dp[a]：a 円を作るのに必要な最少枚数
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1


def count_ways(coins: List[int], amount: int) -> int:
    """amount を作る「組み合わせ」が何通りあるかを返します（1+2 と 2+1 は同じ 1 通りと数えます）。"""
    dp = [1] + [0] * amount         # 0 円を作る方法は 1 通りだけ：何も取らない
    for c in coins:                 # 硬貨を外側のループに：どの組み合わせも硬貨の順に 1 回だけ数えられます
        for a in range(c, amount + 1):      # 小さいほうから大きいほうへ：同じ種類の硬貨を何度でも使えます
            dp[a] += dp[a - c]
    # 2 つのループを入れ替える（金額を外側にする）と、数えるのは「順列」になります。
    # そのときは 1+2 と 2+1 が別々の 2 通りになります
    return dp[amount]


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import itertools
import random


def _subsequences(seq) -> list:
    """すべての部分列を列挙します（総当たり用なので、ごく短い列にしか使えません）。"""
    return [c for r in range(len(seq) + 1) for c in itertools.combinations(seq, r)]


def _is_sub(small, big) -> bool:
    it = iter(big)
    return all(x in it for x in small)     # 「in」はイテレータを先へ進めるので、順番も確かめられます


@lru_cache(maxsize=None)
def _edit_brute(a: str, b: str) -> int:
    """定義どおりに、先頭から比べていく再帰です（ごく短い文字列にしか使いません）。"""
    if not a or not b:
        return len(a) + len(b)
    if a[0] == b[0]:
        return _edit_brute(a[1:], b[1:])
    return 1 + min(_edit_brute(a[1:], b), _edit_brute(a, b[1:]), _edit_brute(a[1:], b[1:]))


def _self_test() -> None:
    assert frog_memo([10, 30, 40, 20]) == frog_table([10, 30, 40, 20]) == 30
    assert lis([3, 1, 4, 1, 5, 9, 2, 6]) == [1, 4, 5, 6] and lis([]) == []
    assert lcs("dynamic", "programming") == "ami" and edit_distance("python", "typhoon") == 3
    assert edit_distance("", "abc") == 3 and edit_distance("taipei", "taichung") == 5
    assert min_coins([2], 3) == -1 and count_ways([1, 2, 5], 5) == 4

    rng = random.Random(1143)
    for _ in range(300):
        h = [rng.randint(0, 20) for _ in range(rng.randint(1, 10))]
        assert frog_memo(h) == frog_table(h)
        # LIS、LCS：答えが本当に部分列になっていて、長さが「すべての部分列を列挙する」総当たりと一致すること
        nums = [rng.randint(0, 6) for _ in range(rng.randint(0, 9))]
        inc = [c for c in _subsequences(nums) if all(x < y for x, y in zip(c, c[1:]))]
        assert tuple(lis(nums)) in inc and len(lis(nums)) == max(map(len, inc))
        a, b = ("".join(rng.choice("abc") for _ in range(rng.randint(0, 7))) for _ in range(2))
        common = lcs(a, b)
        assert _is_sub(common, a) and _is_sub(common, b)
        assert len(common) == max(len(c) for c in _subsequences(a) if _is_sub(c, b))
        assert edit_distance(a, b) == _edit_brute(a, b)
        # 0/1 ナップサック：取り方をすべて列挙します
        items = [(rng.randint(1, 6), rng.randint(0, 9)) for _ in range(rng.randint(0, 6))]
        cap = rng.randint(0, 15)
        fits = [pick for pick in _subsequences(items) if sum(w for w, _ in pick) <= cap]
        best = max(sum(v for _, v in pick) for pick in fits)
        assert knapsack_01([w for w, _ in items], [v for _, v in items], cap) == best
        # 硬貨の両替：「順番を区別しない」硬貨の組み合わせをすべて列挙します
        coins, amount = rng.sample(range(1, 8), rng.randint(1, 3)), rng.randint(0, 15)
        combos = [c for r in range(amount + 1)
                  for c in itertools.combinations_with_replacement(coins, r) if sum(c) == amount]
        assert count_ways(coins, amount) == len(combos)
        assert min_coins(coins, amount) == (min(map(len, combos)) if combos else -1)


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
