# %% [markdown]
# # 中央値と順序統計量（Medians and Order Statistics）
#
# 対応する記事：[中央値と順序統計量](https://algorithm.sectools.tw/ja/sorting/order-statistics/)
#
# 1. `min_max` を自分で書く：最小値と最大値を同時に探し、比較は 3⌊n/2⌋ 回以内
# 2. `quickselect` を自分で書く：ランダムなピボットで平均 O(n)
# 3. `mom_select` を自分で書く：中央値の中央値で、最悪でも O(n)
# 4. チャレンジ：原点にいちばん近い k 個の点（LeetCode 973 のタイプ）
# 5. 小さな実験：3 つの方法はそれぞれ何回比べた？

# %% [include] _check.py

# %% [markdown]
# ## 1. 最小値と最大値を同時に探す
#
# あなたのコードが何回比べたかを数えるために、テストでは各数を `Counted` オブジェクトで包みます。数と同じように使えますが（`<`、`>`、`min`、`max` が使えます）、
# 比べるたびにその回数が記録されます。比較の回数が 3⌊n/2⌋ 回を超えないようにしてください。
#
# ヒント：2 つずつ 1 組にします。まずその組どうしで 1 回比べ、小さいほうは今の最小とだけ、大きいほうは今の最大とだけ比べます。
# n が奇数なら最初の数を今の最小と今の最大の両方にし、n が偶数ならまず最初の 2 つを比べます。

# %%
class Counted:
    """数を包んだもの：<、>、<=、>= で比べるたびに記録されます。"""
    comparisons = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        Counted.comparisons += 1
        return self.v < other.v

    def __gt__(self, other):
        Counted.comparisons += 1
        return self.v > other.v

    def __le__(self, other):
        Counted.comparisons += 1
        return self.v <= other.v

    def __ge__(self, other):
        Counted.comparisons += 1
        return self.v >= other.v

    def __repr__(self):
        return repr(self.v)

# %% site
def min_max(a):
    """(最小値, 最大値) を返します。a には少なくとも 1 つの要素があります。比較は 3 * (len(a) // 2) 回以内。"""
    ### BEGIN SOLUTION
    n = len(a)
    if n % 2 == 1:                          # 奇数個：最初の数を最小と最大の両方に
        mn = mx = a[0]
        start = 1
    else:                                   # 偶数個：まず最初の 2 つを比べる
        mn, mx = a[0], a[1]
        if mx < mn:
            mn, mx = mx, mn
        start = 2
    for i in range(start, n - 1, 2):        # 2 つずつ 1 組に
        s, b = a[i], a[i + 1]
        if b < s:                           # まずこのペアどうしで比べる
            s, b = b, s
        if s < mn:                          # 小さいほうは今の最小にだけ挑戦すればよい
            mn = s
        if b > mx:                          # 大きいほうは今の最大にだけ挑戦すればよい
            mx = b
    return mn, mx
    ### END SOLUTION

# %%
def min_max_check(values):
    """(最小値, 最大値, 比較回数が 3⌊n/2⌋ 以内かどうか) を返します。"""
    Counted.comparisons = 0
    mn, mx = min_max([Counted(v) for v in values])
    return (mn.v, mx.v, Counted.comparisons <= 3 * (len(values) // 2))


check(min_max_check, [
    (([5],), (5, 5, True)),
    (([8, 3],), (3, 8, True)),
    (([31, 7, 58, 22, 90, 14, 66, 3, 45],), (3, 90, True)),
    (([31, 7, 58, 22, 90, 14, 66, 3, 45, 72],), (3, 90, True)),
    (([4, 4, 4, 4],), (4, 4, True)),
], name="min_max")
check(min_max_check, random_cases(
    lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(1, 40))],),
    lambda v: (min(v), max(v), True),
), name="min_max")

# %% [markdown]
# ## 2. `quickselect` を自分で書く
#
# 並べたあとの**位置 k**（0 から数えます）にある数を返してください。渡された `a` は書き換えないでください。再帰ではなくループで書きます。
# 各回でランダムにピボットを 1 つ選んで分割し、ピボットが k に落ちたら返します。k より左なら右側だけを、右なら左側だけを見ます。
#
# ひとこと注意：データには同じ数が大量にあるかもしれません。3 分割（ピボットより小さい・等しい・大きい）を使うのがいちばん安心です。
# k が「等しい」グループに落ちたら、答えはピボットです。

# %% site
def quickselect(a, k):
    """a を並べたあとの位置 k にある数を返します（k は 0 から）。平均 O(n)。"""
    ### BEGIN SOLUTION
    a = list(a)
    lo, hi = 0, len(a) - 1                  # 答えは必ず a[lo..hi] の中にある
    while True:
        pivot = a[random.randint(lo, hi)]
        lt, i, gt = lo, lo, hi              # 3 分割：< pivot | == pivot | > pivot
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1                     # 答えは小さいほうのグループ
        elif k > gt:
            lo = gt + 1                     # 答えは大きいほうのグループ
        else:
            return pivot                    # 「等しい」グループに落ちた
    ### END SOLUTION

# %%
check(quickselect, [
    (([7], 0), 7),
    (([9, 4, 7, 1, 8, 2], 2), 4),
    (([9, 4, 7, 1, 8, 2], 0), 1),
    (([9, 4, 7, 1, 8, 2], 5), 9),
    (([5, 5, 5, 5, 5], 3), 5),
    (([3, 1, 3, 1, 3], 1), 1),
])
check(quickselect, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 20) for _ in range(rng.randint(1, 40))]),
    lambda a, k: sorted(a)[k],
))
try:
    many = [7] * 100000                     # 全部同じ：2 分割なら O(n²)、3 分割なら 1 回で終わる
    print("同じ数 10 万個の中央値は", quickselect(many, 50000))
except NotImplementedError:
    print("✏️ 先に上の quickselect を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 3. `mom_select` を自分で書く：中央値の中央値
#
# 手順：
# 1. 残りが 5 個以下なら、そのまま並べて答えます。
# 2. 5 個ずつ 1 グループにして各グループを並べ、各グループの中央値を取り出します（5 個に満たないグループは `(len - 1) // 2` の位置の数をとります）。
# 3. それらの中央値に対して **`mom_select` を再帰的に呼び出し**、その中央値 `x` を見つけます。
# 4. `x` でデータを `x` より小さい・`x` と等しい・`x` より大きいの 3 グループに分け、k がどのグループに落ちるかを見て、そのグループだけで再帰します（または `x` をそのまま返します）。

# %% site
def mom_select(a, k):
    """a を並べたあとの位置 k にある数を返します（k は 0 から）。最悪の場合でも O(n)。"""
    ### BEGIN SOLUTION
    if len(a) <= 5:
        return sorted(a)[k]
    groups = [sorted(a[i:i + 5]) for i in range(0, len(a), 5)]
    medians = [g[(len(g) - 1) // 2] for g in groups]
    x = mom_select(medians, (len(medians) - 1) // 2)      # 中央値の中央値
    less = [v for v in a if v < x]
    greater = [v for v in a if v > x]
    equal = len(a) - len(less) - len(greater)
    if k < len(less):
        return mom_select(less, k)
    if k < len(less) + equal:
        return x
    return mom_select(greater, k - len(less) - equal)
    ### END SOLUTION

# %%
check(mom_select, [
    (([7], 0), 7),
    (([9, 4, 7, 1, 8, 2], 2), 4),
    ((list(range(100, 0, -1)), 49), 50),
    (([2] * 30 + [1] * 30, 29), 1),
    (([2] * 30 + [1] * 30, 30), 2),
])
check(mom_select, random_cases(
    lambda rng: (lambda a: (a, rng.randint(0, len(a) - 1)))([rng.randint(0, 50) for _ in range(rng.randint(1, 80))]),
    lambda a, k: sorted(a)[k],
))

# %% [markdown]
# ## 4. チャレンジ：原点にいちばん近い k 個の点
#
# 平面上のいくつかの点 `[x, y]` と整数 `k` が与えられます。原点 (0, 0) にいちばん近い `k` 個の点を返してください（順番は問いません）。
# これは LeetCode [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) のタイプの問題です。
#
# ヒント：並べる必要はありません。「距離の 2 乗 x² + y²」を基準にクイックセレクトを行い、先頭の k 個の位置がちょうどいちばん近い k 個の点になるようにすれば、平均 O(n) です。
# 距離が同じ点はどれを選んでもかまいません。テストは正しい答えならどれでも受け付けます。

# %%
def k_closest(points, k):
    """原点にいちばん近い k 個の点を返します（1 ≤ k ≤ len(points)）。順番は問いません。"""
    ### BEGIN SOLUTION
    pts = list(points)
    dist = lambda p: p[0] * p[0] + p[1] * p[1]
    lo, hi, target = 0, len(pts) - 1, k - 1  # 位置 0..k-1 がちょうどいちばん近い k 個になるようにする
    while lo < hi:
        r = random.randint(lo, hi)
        pts[r], pts[hi] = pts[hi], pts[r]
        pivot, i = dist(pts[hi]), lo
        for j in range(lo, hi):
            if dist(pts[j]) < pivot:
                pts[i], pts[j] = pts[j], pts[i]
                i += 1
        pts[i], pts[hi] = pts[hi], pts[i]
        if i == target:
            break
        if i < target:
            lo = i + 1
        else:
            hi = i - 1
    return pts[:k]
    ### END SOLUTION

# %%
from collections import Counter


def k_closest_ok(points, k):
    """答えを確かめます：ちょうど k 個で、どれももとの点から選ばれ、選んだ点はどれも選ばなかった点より遠くない。"""
    got = k_closest([list(p) for p in points], k)
    if got is None or len(got) != k:
        return False
    d = lambda p: p[0] * p[0] + p[1] * p[1]
    chosen, everything = Counter(map(tuple, got)), Counter(map(tuple, points))
    if chosen - everything:
        return False
    rest = list((everything - chosen).elements())
    return max(map(d, got)) <= min(map(d, rest), default=float("inf"))


check(k_closest_ok, [
    (([[1, 3], [-2, 2]], 1), True),
    (([[3, 3], [5, -1], [-2, 4]], 2), True),
    (([[0, 1], [1, 0], [0, -1]], 3), True),
    (([[2, 2], [2, 2], [1, 1]], 2), True),
], name="k_closest")
check(k_closest_ok, random_cases(
    lambda rng: (lambda pts: (pts, rng.randint(1, len(pts))))([[rng.randint(-6, 6), rng.randint(-6, 6)] for _ in range(rng.randint(1, 25))]),
    lambda pts, k: True,
), name="k_closest")

# %% [markdown]
# ## 5. 小さな実験：3 つの方法はそれぞれ何回比べた？
#
# `Counted` で数えてみます。n 個の異なる数から中央値を探すとき、`quickselect`、`mom_select`、「先に並べる」はそれぞれ何回比べるでしょうか。

# %%
def comparisons_for(func, values):
    Counted.comparisons = 0
    func([Counted(v) for v in values])
    return Counted.comparisons


ROUNDS = 3                                  # n ごとに 3 組のデータで平均をとり、運の影響を減らす
for n in [1000, 10000, 50000]:
    samples = [random.sample(range(10 * n), n) for _ in range(ROUNDS)]
    mid = (n - 1) // 2
    row = [f"n = {n:>6}"]
    for label, func in [("quickselect", lambda a: quickselect(a, mid)),
                        ("mom_select", lambda a: mom_select(a, mid)),
                        ("先に並べる", lambda a: sorted(a)[mid])]:
        try:
            c = sum(comparisons_for(func, values) for values in samples) / ROUNDS
            row.append(f"{label} {c / n:5.1f} n")
        except NotImplementedError:
            row.append(f"{label}（未完成）")
    print("　".join(row))

# %% [markdown]
# 2 つの選択アルゴリズムの「比較回数 ÷ n」は、だいたいある定数のあたりにとどまり、n とともに大きくなり続けることはありません。これが線形時間です。先に並べる列のほうは、log n に合わせて少しずつ大きくなります。
# クイックセレクトは運に頼るので、実行するたびに数字が少しずつ変わります。`mom_select` の定数はたいてい大きめですが、その代わりに「最悪の場合でも線形」という保証が得られます。
# ときどき `mom_select` がとても少なくなるのは、中央値の中央値がたまたま答えそのもので、早く終わったからです。
# （ここでの 3 分割は 1 つの数を見るたびに最大 2 回比べるので、クイックセレクトの回数は記事で紹介した約 3.4n より少し多くなります。）
#
# ## 次に進むには
#
# - CPE の問題（CPE は台湾で行われている、UVa の問題を使うプログラミング能力検定です）：[UVa 10041 の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10041_vitos_family.py)（家の位置の中央値）、[UVa 10107 の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10107_what_is_the_median.py)
# - LeetCode：[973. K Closest Points to Origin](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0973_k_closest_points_to_origin.py)、[215. Kth Largest Element in an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0215_kth_largest_element_in_an_array.py)（解答のコメントは中国語です）
# - 次のノートブックは `ch10-elementary-data-structures.ipynb` です。スタック、キュー、連結リストを扱います。
