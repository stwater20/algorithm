# %% [markdown]
# # 計算幾何（Computational Geometry）
#
# 搭配網站文章：[計算幾何](https://algorithm.sectools.tw/topics/computational-geometry/)
#
# 1. 叉積：只用整數，就能判斷左轉、右轉、共線
# 2. 自己寫 `orientation`
# 3. 自己寫 `segments_intersect`：兩條線段相交嗎？（共線的情況最容易出錯）
# 4. 自己寫 `convex_hull`：Andrew 單調鏈（LeetCode 587 題型）
# 5. 挑戰：`closest_pair_sq`，分治法找最近點對（CPE 題型 UVa 10245）
# 6. 小實驗：鞋帶公式算多邊形面積、暴力法和分治法比速度
#
# 這一本筆記本裡，點一律用整數座標的 tuple `(x, y)` 表示。整數的乘法和減法完全精確，不會有浮點數的捨入誤差。

# %% [include] _check.py

# %% [markdown]
# ## 1. 叉積
#
# `cross(o, a, b)` 計算向量 o→a 和 o→b 的叉積：`(a.x − o.x)(b.y − o.y) − (a.y − o.y)(b.x − o.x)`。
#
# - 大於 0：從 o 往 a 看，b 在左邊（o → a → b 是逆時針）。
# - 小於 0：b 在右邊（順時針）。
# - 等於 0：三點共線。
#
# 它的絕對值剛好是三角形 oab 面積的兩倍。

# %%
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


for o, a, b in [((0, 0), (4, 0), (1, 3)), ((0, 0), (4, 0), (2, -2)), ((0, 0), (2, 1), (6, 3))]:
    c = cross(o, a, b)
    word = "左轉（逆時針）" if c > 0 else "右轉（順時針）" if c < 0 else "共線"
    print(f"o = {o}, a = {a}, b = {b}：叉積 = {c:>3}，{word}，三角形面積 = {abs(c) / 2}")

# %% [markdown]
# ## 2. 方向
#
# 請寫出 `orientation(p, q, r)`：p → q → r 逆時針回傳 1，順時針回傳 −1，共線回傳 0。用上面的 `cross` 就好。

# %%
def orientation(p, q, r):
    """逆時針回傳 1、順時針回傳 -1、三點共線回傳 0。"""
    ### BEGIN SOLUTION
    c = cross(p, q, r)
    return (c > 0) - (c < 0)
    ### END SOLUTION

# %%
def orientation_by_area(p, q, r):
    # 另一種寫法：鞋帶公式算出的「有號面積」的兩倍
    s = p[0] * q[1] - q[0] * p[1] + q[0] * r[1] - r[0] * q[1] + r[0] * p[1] - p[0] * r[1]
    return (s > 0) - (s < 0)


def random_point(rng, lo=-6, hi=6):
    return (rng.randint(lo, hi), rng.randint(lo, hi))


check(orientation, [(((0, 0), (4, 0), (1, 3)), 1), (((0, 0), (4, 0), (2, -2)), -1), (((0, 0), (2, 1), (6, 3)), 0),
                    (((1, 1), (1, 1), (5, 2)), 0), (((10**9, 0), (0, 10**9), (-10**9, 0)), 1)])
check(orientation, random_cases(lambda rng: (random_point(rng), random_point(rng), random_point(rng)), orientation_by_area))

# %% [markdown]
# ## 3. 兩條線段相交嗎？
#
# 線段 ab 和線段 cd。先算四個叉積：
#
# - `side_a = cross(c, d, a)`、`side_b = cross(c, d, b)`：a、b 在直線 cd 的哪一側；
# - `side_c = cross(a, b, c)`、`side_d = cross(a, b, d)`：c、d 在直線 ab 的哪一側。
#
# 如果 side_a、side_b **一正一負**，而且 side_c、side_d 也**一正一負**，兩條線段互相跨過，一定相交。
# 否則，只剩下「某個端點剛好落在另一條線段上」這種情況：某個叉積等於 0（共線），**而且**那個端點的座標落在另一條線段的範圍內。
# 少了範圍檢查，共線但分開的兩條線段就會被誤判成相交。

# %% site
def on_segment(a, b, p):
    """已知 p 和 a、b 共線時，判斷 p 是否落在線段 ab 上（包含端點）。"""
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def segments_intersect(a, b, c, d):
    """線段 ab 和線段 cd 有沒有共同的點（碰到端點也算）。"""
    ### BEGIN SOLUTION
    side_a, side_b = cross(c, d, a), cross(c, d, b)     # a、b 在直線 cd 的哪一側
    side_c, side_d = cross(a, b, c), cross(a, b, d)     # c、d 在直線 ab 的哪一側
    if side_a * side_b < 0 and side_c * side_d < 0:
        return True                                     # 一正一負：互相跨過
    # 剩下的情況：某個端點和另一條線段共線，而且落在它的範圍內
    return ((side_a == 0 and on_segment(c, d, a)) or (side_b == 0 and on_segment(c, d, b))
            or (side_c == 0 and on_segment(a, b, c)) or (side_d == 0 and on_segment(a, b, d)))
    ### END SOLUTION

# %% [markdown]
# 暴力對照：用分數（`fractions.Fraction`）精確地解出兩條直線的交點參數 t、u，看看是不是都落在 0 到 1 之間；
# 兩條線段平行（或退化成一個點）時，再逐一檢查端點是不是剛好在另一條線段上。

# %%
from fractions import Fraction


def point_on_segment_exact(p, a, b):
    if a == b:
        return p == a
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = Fraction((p[0] - a[0]) * dx + (p[1] - a[1]) * dy, dx * dx + dy * dy)   # p 投影到直線 ab 上的位置
    return 0 <= t <= 1 and (a[0] + t * dx, a[1] + t * dy) == p


def segments_intersect_brute(a, b, c, d):
    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    w = (c[0] - a[0], c[1] - a[1])
    den = r[0] * s[1] - r[1] * s[0]
    if den != 0:                            # 不平行：交點唯一，看參數是否都在 [0, 1]
        t = Fraction(w[0] * s[1] - w[1] * s[0], den)
        u = Fraction(w[0] * r[1] - w[1] * r[0], den)
        return 0 <= t <= 1 and 0 <= u <= 1
    return (point_on_segment_exact(a, c, d) or point_on_segment_exact(b, c, d)
            or point_on_segment_exact(c, a, b) or point_on_segment_exact(d, a, b))


check(segments_intersect, [
    (((0, 0), (4, 4), (0, 4), (4, 0)), True),       # 互相跨過
    (((0, 0), (4, 0), (2, 0), (2, 5)), True),       # T 字形：端點落在另一條線段上
    (((0, 0), (2, 2), (3, 3), (5, 5)), False),      # 共線但分開
    (((0, 0), (3, 3), (2, 2), (5, 5)), True),       # 共線而且重疊
    (((0, 0), (2, 2), (2, 2), (5, 0)), True),       # 只碰到一個端點
    (((0, 0), (4, 0), (5, -1), (5, 1)), False),     # 延長線才會碰到
    (((1, 1), (1, 1), (0, 0), (2, 2)), True),       # 退化成一個點，剛好在線段上
    (((1, 2), (1, 2), (0, 0), (2, 2)), False),
])
check(segments_intersect, random_cases(
    lambda rng: tuple(random_point(rng, 0, 5) for _ in range(4)), segments_intersect_brute, count=600))

# %% [markdown]
# ## 4. 凸包：Andrew 單調鏈
#
# 1. 把點依 (x, y) 由小到大排序，並去掉重複的點。
# 2. **下凸殼**：從左到右，一個一個放進堆疊。放之前，只要堆疊最上面兩個點和新的點**沒有左轉**（叉積 ≤ 0），就把最上面的點彈出。
# 3. **上凸殼**：從右到左，用一模一樣的規則再做一次。
# 4. 兩段接起來，去掉頭尾重複的點。
#
# 請寫出 `convex_hull(points)`：回傳凸包的頂點，**逆時針**排列，從最小的 (x, y) 開始，邊上的共線點不要算進去。
# 只有一個不同的點時回傳 `[那個點]`；全部共線時回傳 `[最小的點, 最大的點]`。

# %% site
def convex_hull(points):
    """Andrew 單調鏈。回傳逆時針排列的凸包頂點（不含邊上的共線點），O(n log n)。"""
    ### BEGIN SOLUTION
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def half(seq):
        st = []
        for p in seq:
            while len(st) >= 2 and cross(st[-2], st[-1], p) <= 0:
                st.pop()                    # 沒有左轉：最上面的點不在凸包上
            st.append(p)
        return st

    lower, upper = half(pts), half(reversed(pts))
    return lower[:-1] + upper[:-1]          # 兩段的頭尾是同一個點，各去掉一次
    ### END SOLUTION

# %%
def convex_hull_brute(points):
    """O(n³)：有向邊 p→q 在凸包上，若且唯若其他每個點都在它的左邊，或落在線段 pq 上。"""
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
    (([(0, 0), (2, 0), (4, 0), (4, 4), (0, 4)],), [(0, 0), (4, 0), (4, 4), (0, 4)]),   # 邊上的 (2, 0) 不算
    (([(3, 3), (1, 1), (2, 2)],), [(1, 1), (3, 3)]),                                   # 全部共線
])
check(convex_hull, random_cases(lambda rng: ([random_point(rng, 0, 8) for _ in range(rng.randint(1, 18))],), convex_hull_brute))

# %% [markdown]
# LeetCode [587. Erect the Fence](https://leetcode.com/problems/erect-the-fence/) 是同一個題型，只差在**邊上的共線點也要算進去**：
# 只要把彈出的條件從「叉積 ≤ 0」改成「叉積 < 0」，再把結果去掉重複就好。
# 完整的解法在 [這裡](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0587_erect_the_fence.py)。
#
# ## 5. 挑戰：最近點對
#
# 分治法：
#
# 1. 點依 x 排好。點數 ≤ 3 時直接兩兩比較。
# 2. 從中間切開，左右各自遞迴，得到 δ² = 兩邊答案比較小的那一個（用**距離的平方**，全程都是整數）。
# 3. 把「x 離分界線不到 δ」的點挑出來，依 y 排好。每個點只需要和後面「y 差不到 δ」的點比較，這樣的點最多只有幾個。
#
# 想要真正的 O(n log n)，遞迴時要順便回傳「依 y 排好的點」，像合併排序那樣合併，而不是每一層重新排序。
# 這正是 CPE 題目 [UVa 10245 The Closest Pair Problem](https://onlinejudge.org/external/102/10245.pdf) 的解法。
#
# 請寫出 `closest_pair_sq(points)`，回傳最近兩點距離的**平方**。points 至少有兩個點，可能有重複的點（那答案就是 0）。

# %%
def closest_pair_sq(points):
    """回傳最近兩點距離的平方（整數），分治法 O(n log n)。"""
    ### BEGIN SOLUTION
    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def solve(px):
        """px 依 x 排好；回傳 (最近距離平方, 依 y 排好的同一批點)。"""
        n = len(px)
        if n <= 3:
            best = min(d2(px[i], px[j]) for i in range(n) for j in range(i + 1, n)) if n >= 2 else float("inf")
            return best, sorted(px, key=lambda p: p[1])
        mid = n // 2
        line_x = px[mid][0]
        dl, left = solve(px[:mid])
        dr, right = solve(px[mid:])
        best = min(dl, dr)
        # 像合併排序一樣，把兩邊「依 y 排好」的點合併
        py, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            if left[i][1] <= right[j][1]:
                py.append(left[i])
                i += 1
            else:
                py.append(right[j])
                j += 1
        py += left[i:] + right[j:]
        strip = [p for p in py if (p[0] - line_x) ** 2 < best]   # 離分界線不到 δ 的點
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
    (([(2, 2), (7, 1), (2, 2), (9, 9)],), 0),          # 重複的點
    (([(0, 0), (1, 0), (2, 0), (3, 0), (10, 0)],), 1),  # 全部在一條水平線上
    (([(0, 0), (0, 5), (0, 7), (0, 20)],), 4),          # 全部在一條鉛直線上
    (([(1, 2), (2, 8), (4, 5), (6, 1), (7, 7), (9, 6), (11, 2), (12, 9), (14, 4), (15, 8)],), 5),   # 最近的一對跨過中線
])
check(closest_pair_sq, random_cases(
    lambda rng: ([random_point(rng, 0, 30) for _ in range(rng.randint(2, 40))],), closest_pair_brute))

# %% [markdown]
# ## 6. 小實驗
#
# ### 6.1 鞋帶公式
#
# 把多邊形的頂點依序排好，相鄰兩點做「交叉相乘再相減」，全部加起來除以 2，就是面積；逆時針排列時是正的。
# 它其實就是把多邊形切成很多個以原點為頂點的三角形，再用叉積把有號面積加起來。

# %%
def polygon_area2(poly):
    """多邊形面積的兩倍（逆時針為正）。"""
    return sum(poly[k - 1][0] * poly[k][1] - poly[k][0] * poly[k - 1][1] for k in range(len(poly)))


try:
    pts = [(1, 3), (3, 7), (4, 1), (5, 4), (7, 8), (8, 2), (9, 5), (11, 7), (12, 3), (6, 6)]
    hull = convex_hull(pts)
    print("凸包：", hull)
    print("凸包的面積：", polygon_area2(hull) / 2)
except NotImplementedError:
    print("✏️ 先完成上面的 convex_hull，再回來執行這一格。")

# %% [markdown]
# ### 6.2 暴力法和分治法比速度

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
        print(f"n = {n:>4}：暴力法 {t_brute:7.1f} 毫秒，分治法 {t_fast:6.1f} 毫秒，答案{'一樣 ✓' if fast == brute else '不一樣'}")
    except NotImplementedError:
        print(f"n = {n:>4}：暴力法 {t_brute:7.1f} 毫秒；✏️ 完成 closest_pair_sq 之後，再回來比比看。")

# %% [markdown]
# n 每變成兩倍，暴力法的時間大約變成四倍，分治法只比兩倍多一點點。
#
# ## 接下來
#
# - LeetCode：[587. Erect the Fence](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0587_erect_the_fence.py)
# - 下一本筆記本是 `ch34-np-completeness.ipynb`：有些問題，可能根本沒有快速的解法。
