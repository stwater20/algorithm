# %% [markdown]
# # 計算幾何学（Computational Geometry）
#
# 対応する記事：[計算幾何学](https://algorithm.sectools.tw/ja/topics/computational-geometry/)
#
# 1. 外積：整数だけで、左に曲がる・右に曲がる・共線を判定する
# 2. `orientation` を自分で書く
# 3. `segments_intersect` を自分で書く：2 本の線分は交差するか？（共線の場合がいちばん間違えやすい）
# 4. `convex_hull` を自分で書く：Andrew のモノトーンチェイン（LeetCode 587 のタイプ）
# 5. チャレンジ：`closest_pair_sq`、分割統治法で最近点対を探す（CPE＝台湾の大学生向けプログラミング能力検定で出題された UVa 10245 のタイプ）
# 6. 小さな実験：靴ひも公式で多角形の面積を求める、総当たりと分割統治法の速さ比べ
#
# このノートブックでは、点はいつも整数座標のタプル `(x, y)` で表します。整数の掛け算と引き算は完全に正確で、浮動小数点数の丸め誤差がありません。

# %% [include] _check.py

# %% [markdown]
# ## 1. 外積
#
# `cross(o, a, b)` はベクトル o→a と o→b の外積を計算します：`(a.x − o.x)(b.y − o.y) − (a.y − o.y)(b.x − o.x)`。
#
# - 0 より大きい：o から a の向きを見ると、b は左側にあります（o → a → b は反時計回り）。
# - 0 より小さい：b は右側にあります（時計回り）。
# - 0 に等しい：3 点は共線です。
#
# その絶対値は、ちょうど三角形 oab の面積の 2 倍です。

# %%
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


for o, a, b in [((0, 0), (4, 0), (1, 3)), ((0, 0), (4, 0), (2, -2)), ((0, 0), (2, 1), (6, 3))]:
    c = cross(o, a, b)
    word = "左に曲がる（反時計回り）" if c > 0 else "右に曲がる（時計回り）" if c < 0 else "共線"
    print(f"o = {o}, a = {a}, b = {b}：外積 = {c:>3}、{word}、三角形の面積 = {abs(c) / 2}")

# %% [markdown]
# ## 2. 向き
#
# `orientation(p, q, r)` を書いてください。p → q → r が反時計回りなら 1、時計回りなら −1、共線なら 0 を返します。上の `cross` を使えば十分です。

# %%
def orientation(p, q, r):
    """反時計回りなら 1、時計回りなら -1、3 点が共線なら 0 を返す。"""
    ### BEGIN SOLUTION
    c = cross(p, q, r)
    return (c > 0) - (c < 0)
    ### END SOLUTION

# %%
def orientation_by_area(p, q, r):
    # 別の書き方：靴ひも公式で求めた「符号つき面積」の 2 倍
    s = p[0] * q[1] - q[0] * p[1] + q[0] * r[1] - r[0] * q[1] + r[0] * p[1] - p[0] * r[1]
    return (s > 0) - (s < 0)


def random_point(rng, lo=-6, hi=6):
    return (rng.randint(lo, hi), rng.randint(lo, hi))


check(orientation, [(((0, 0), (4, 0), (1, 3)), 1), (((0, 0), (4, 0), (2, -2)), -1), (((0, 0), (2, 1), (6, 3)), 0),
                    (((1, 1), (1, 1), (5, 2)), 0), (((10**9, 0), (0, 10**9), (-10**9, 0)), 1)])
check(orientation, random_cases(lambda rng: (random_point(rng), random_point(rng), random_point(rng)), orientation_by_area))

# %% [markdown]
# ## 3. 2 本の線分は交差するか？
#
# 線分 ab と線分 cd について、まず外積を 4 つ計算します。
#
# - `side_a = cross(c, d, a)`、`side_b = cross(c, d, b)`：a、b が直線 cd のどちら側にあるか。
# - `side_c = cross(a, b, c)`、`side_d = cross(a, b, d)`：c、d が直線 ab のどちら側にあるか。
#
# side_a と side_b が**正と負に分かれ**、しかも side_c と side_d も**正と負に分かれ**ていれば、2 本の線分はお互いをまたいでいて、必ず交差します。
# そうでなければ、残るのは「ある端点がちょうどもう一方の線分の上にある」場合だけです。ある外積が 0（共線）で、**しかも**その端点の座標がもう一方の線分の範囲に入っていることです。
# 範囲のチェックを忘れると、共線だが離れている 2 本の線分を、交差していると誤判定してしまいます。

# %% site
def on_segment(a, b, p):
    """p が a、b と共線であるとわかっているとき、p が線分 ab の上（端点を含む）にあるかを判定する。"""
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def segments_intersect(a, b, c, d):
    """線分 ab と線分 cd に共通の点があるか（端点で触れるだけでもよい）。"""
    ### BEGIN SOLUTION
    side_a, side_b = cross(c, d, a), cross(c, d, b)     # a、b が直線 cd のどちら側か
    side_c, side_d = cross(a, b, c), cross(a, b, d)     # c、d が直線 ab のどちら側か
    if side_a * side_b < 0 and side_c * side_d < 0:
        return True                                     # 正と負に分かれる：お互いをまたいでいる
    # 残る場合：ある端点がもう一方の線分と共線で、しかもその範囲に入っている
    return ((side_a == 0 and on_segment(c, d, a)) or (side_b == 0 and on_segment(c, d, b))
            or (side_c == 0 and on_segment(a, b, c)) or (side_d == 0 and on_segment(a, b, d)))
    ### END SOLUTION

# %% [markdown]
# 総当たりによる照合：分数（`fractions.Fraction`）を使って、2 本の直線の交点のパラメータ t、u を正確に求め、どちらも 0 から 1 の間に入っているかを調べます。
# 2 本の線分が平行なとき（または 1 点に縮退しているとき）は、端点がちょうどもう一方の線分の上にあるかを 1 つずつ調べます。

# %%
from fractions import Fraction


def point_on_segment_exact(p, a, b):
    if a == b:
        return p == a
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = Fraction((p[0] - a[0]) * dx + (p[1] - a[1]) * dy, dx * dx + dy * dy)   # p を直線 ab に射影した位置
    return 0 <= t <= 1 and (a[0] + t * dx, a[1] + t * dy) == p


def segments_intersect_brute(a, b, c, d):
    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    w = (c[0] - a[0], c[1] - a[1])
    den = r[0] * s[1] - r[1] * s[0]
    if den != 0:                            # 平行でない：交点はただ 1 つ。パラメータがどちらも [0, 1] にあるか
        t = Fraction(w[0] * s[1] - w[1] * s[0], den)
        u = Fraction(w[0] * r[1] - w[1] * r[0], den)
        return 0 <= t <= 1 and 0 <= u <= 1
    return (point_on_segment_exact(a, c, d) or point_on_segment_exact(b, c, d)
            or point_on_segment_exact(c, a, b) or point_on_segment_exact(d, a, b))


check(segments_intersect, [
    (((0, 0), (4, 4), (0, 4), (4, 0)), True),       # お互いをまたいでいる
    (((0, 0), (4, 0), (2, 0), (2, 5)), True),       # T 字形：端点がもう一方の線分の上
    (((0, 0), (2, 2), (3, 3), (5, 5)), False),      # 共線だが離れている
    (((0, 0), (3, 3), (2, 2), (5, 5)), True),       # 共線で重なっている
    (((0, 0), (2, 2), (2, 2), (5, 0)), True),       # 端点 1 つだけで触れている
    (((0, 0), (4, 0), (5, -1), (5, 1)), False),     # 延長線なら届く
    (((1, 1), (1, 1), (0, 0), (2, 2)), True),       # 1 点に縮退していて、ちょうど線分の上
    (((1, 2), (1, 2), (0, 0), (2, 2)), False),
])
check(segments_intersect, random_cases(
    lambda rng: tuple(random_point(rng, 0, 5) for _ in range(4)), segments_intersect_brute, count=600))

# %% [markdown]
# ## 4. 凸包：Andrew のモノトーンチェイン
#
# 1. 点を (x, y) の小さい順に並べ替え、重複する点を取り除きます。
# 2. **下側凸包**：左から右へ、1 点ずつスタックに積みます。積む前に、スタックのいちばん上の 2 点と新しい点が**左に曲がっていない**（外積 ≤ 0）あいだは、いちばん上の点を取り出します。
# 3. **上側凸包**：右から左へ、まったく同じ規則でもう一度行います。
# 4. 2 つをつなぎ、両端で重なっている点を取り除きます。
#
# `convex_hull(points)` を書いてください。凸包の頂点を、いちばん小さい (x, y) から始めて**反時計回り**に並べて返します。辺の上にある共線の点は含めません。
# 異なる点が 1 つしかないときは `[その点]` を、すべての点が共線のときは `[いちばん小さい点, いちばん大きい点]` を返します。

# %% site
def convex_hull(points):
    """Andrew のモノトーンチェイン。反時計回りに並んだ凸包の頂点を返す（辺の上の共線の点は含めない）。O(n log n)。"""
    ### BEGIN SOLUTION
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def half(seq):
        st = []
        for p in seq:
            while len(st) >= 2 and cross(st[-2], st[-1], p) <= 0:
                st.pop()                    # 左に曲がらない：いちばん上の点は凸包の上にない
            st.append(p)
        return st

    lower, upper = half(pts), half(reversed(pts))
    return lower[:-1] + upper[:-1]          # 2 つの両端は同じ点なので、1 つずつ除く
    ### END SOLUTION

# %%
def convex_hull_brute(points):
    """O(n³)：向きのついた辺 p→q が凸包の上にあるのは、ほかのどの点もその左側か線分 pq の上にあるとき、かつそのときに限る。"""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    nxt = {}
    for p in pts:
        for q in pts:
            if p != q and all(cross(p, q, r) > 0 or (cross(p, q, r) == 0 and on_segment(p, q, r)) for r in pts):
                nxt[p] = q
    hull = [pts[0]]
    while nxt[hull[-1]] != hull[0]:
        hull.append(nxt[hull[-1]])
    return hull


check(convex_hull, [
    (([(0, 0)],), [(0, 0)]),
    (([(2, 2), (2, 2)],), [(2, 2)]),
    (([(0, 0), (4, 0), (4, 4), (0, 4), (2, 2)],), [(0, 0), (4, 0), (4, 4), (0, 4)]),
    (([(0, 0), (2, 0), (4, 0), (4, 4), (0, 4)],), [(0, 0), (4, 0), (4, 4), (0, 4)]),   # 辺の上の (2, 0) は含めない
    (([(3, 3), (1, 1), (2, 2)],), [(1, 1), (3, 3)]),                                   # すべて共線
])
check(convex_hull, random_cases(lambda rng: ([random_point(rng, 0, 8) for _ in range(rng.randint(1, 18))],), convex_hull_brute))

# %% [markdown]
# LeetCode [587. Erect the Fence](https://leetcode.com/problems/erect-the-fence/) は同じタイプの問題で、違うのは**辺の上にある共線の点も含める**ことだけです。
# 取り出す条件を「外積 ≤ 0」から「外積 < 0」に変え、結果から重複を取り除けば十分です。
# 完全な解法は[こちら](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0587_erect_the_fence.py)にあります（私たちの解法、コメントは繁体字中国語）。
#
# ## 5. チャレンジ：最近点対
#
# 分割統治法：
#
# 1. 点を x の順に並べます。点が 3 個以下なら、すべての組を直接比べます。
# 2. 真ん中で分け、左右それぞれ再帰的に解いて、δ² = 2 つの答えのうち小さいほう とします（**距離の 2 乗**を使えば、最初から最後まで整数です）。
# 3. 「x が境界線から δ 未満」の点を選び出し、y の順に並べます。各点は、後ろにある「y の差が δ 未満」の点とだけ比べればよく、そういう点は数個しかありません。
#
# 本当に O(n log n) にしたければ、各段で並べ替え直すのではなく、再帰で「y の順に並んだ点」もいっしょに返し、マージソートのように併合します。
# これがまさに、CPE（台湾の大学生向けプログラミング能力検定）で出題された [UVa 10245 The Closest Pair Problem](https://onlinejudge.org/external/102/10245.pdf) の解き方です。
#
# 最も近い 2 点の距離の**2 乗**を返す `closest_pair_sq(points)` を書いてください。points には少なくとも 2 点あり、重複した点が含まれることもあります（そのときの答えは 0 です）。

# %%
def closest_pair_sq(points):
    """最も近い 2 点の距離の 2 乗（整数）を返す。分割統治法で O(n log n)。"""
    ### BEGIN SOLUTION
    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def solve(px):
        """px は x の順に並んでいる。(最短距離の 2 乗, 同じ点を y の順に並べたもの) を返す。"""
        n = len(px)
        if n <= 3:
            best = min(d2(px[i], px[j]) for i in range(n) for j in range(i + 1, n)) if n >= 2 else float("inf")
            return best, sorted(px, key=lambda p: p[1])
        mid = n // 2
        line_x = px[mid][0]
        dl, left = solve(px[:mid])
        dr, right = solve(px[mid:])
        best = min(dl, dr)
        # マージソートと同じように、左右の「y の順に並んだ」点を併合する
        py, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            if left[i][1] <= right[j][1]:
                py.append(left[i])
                i += 1
            else:
                py.append(right[j])
                j += 1
        py += left[i:] + right[j:]
        strip = [p for p in py if (p[0] - line_x) ** 2 < best]   # 境界線から δ 未満の点
        for a in range(len(strip)):
            b = a + 1
            while b < len(strip) and (strip[b][1] - strip[a][1]) ** 2 < best:
                best = min(best, d2(strip[a], strip[b]))
                b += 1
        return best, py

    return solve(sorted(points))[0]
    ### END SOLUTION

# %%
def closest_pair_brute(points):
    return min((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 for i, a in enumerate(points) for b in points[i + 1:])


check(closest_pair_sq, [
    (([(0, 0), (3, 4)],), 25),
    (([(0, 0), (5, 5), (1, 1)],), 2),
    (([(2, 2), (7, 1), (2, 2), (9, 9)],), 0),          # 重複した点
    (([(0, 0), (1, 0), (2, 0), (3, 0), (10, 0)],), 1),  # すべて 1 本の水平な直線の上
    (([(0, 0), (0, 5), (0, 7), (0, 20)],), 4),          # すべて 1 本の垂直な直線の上
    (([(1, 2), (2, 8), (4, 5), (6, 1), (7, 7), (9, 6), (11, 2), (12, 9), (14, 4), (15, 8)],), 5),   # いちばん近い組が真ん中をまたぐ
])
check(closest_pair_sq, random_cases(
    lambda rng: ([random_point(rng, 0, 30) for _ in range(rng.randint(2, 40))],), closest_pair_brute))

# %% [markdown]
# ## 6. 小さな実験
#
# ### 6.1 靴ひも公式
#
# 多角形の頂点を順番に並べ、隣り合う 2 点で「たすき掛けして引き算」し、全部足して 2 で割れば面積です。反時計回りに並んでいれば正になります。
# 実はこれは、多角形を原点を頂点とするたくさんの三角形に切り分け、外積でその符号つき面積を足し合わせているのです。

# %%
def polygon_area2(poly):
    """多角形の面積の 2 倍（反時計回りなら正）。"""
    return sum(poly[k - 1][0] * poly[k][1] - poly[k][0] * poly[k - 1][1] for k in range(len(poly)))


try:
    pts = [(1, 3), (3, 7), (4, 1), (5, 4), (7, 8), (8, 2), (9, 5), (11, 7), (12, 3), (6, 6)]
    hull = convex_hull(pts)
    print("凸包：", hull)
    print("凸包の面積：", polygon_area2(hull) / 2)
except NotImplementedError:
    print("✏️ 先に上の convex_hull を完成させてから、このセルを実行してください。")

# %% [markdown]
# ### 6.2 総当たりと分割統治法の速さ比べ

# %%
import time

rng = random.Random(33)
for n in [500, 1000, 2000]:
    pts = [(rng.randint(0, 10**6), rng.randint(0, 10**6)) for _ in range(n)]
    start = time.perf_counter()
    brute = closest_pair_brute(pts)
    t_brute = (time.perf_counter() - start) * 1000
    try:
        start = time.perf_counter()
        fast = closest_pair_sq(pts)
        t_fast = (time.perf_counter() - start) * 1000
        print(f"n = {n:>4}：総当たり {t_brute:7.1f} ミリ秒、分割統治法 {t_fast:6.1f} ミリ秒、答えは{'同じ ✓' if fast == brute else '違う'}")
    except NotImplementedError:
        print(f"n = {n:>4}：総当たり {t_brute:7.1f} ミリ秒。✏️ closest_pair_sq を完成させたら、戻ってきて比べてみましょう。")

# %% [markdown]
# n が 2 倍になるたびに、総当たりの時間はおよそ 4 倍になりますが、分割統治法は 2 倍を少し超えるくらいです。
#
# ## 次に学ぶこと
#
# - LeetCode：[587. Erect the Fence](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0587_erect_the_fence.py)（私たちの解法、コメントは繁体字中国語）
# - 次のノートブックは `ch34-np-completeness.ipynb` です：問題の中には、そもそも速い解法がないかもしれないものがあります。
