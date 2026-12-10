# %% [markdown]
# # Computational Geometry
#
# Companion article: [Computational Geometry](https://algorithm.sectools.tw/en/topics/computational-geometry/)
#
# 1. The cross product: tell left turns, right turns and collinear points apart using only integers
# 2. Write `orientation` yourself
# 3. Write `segments_intersect` yourself: do two segments intersect? (the collinear cases are the easiest to get wrong)
# 4. Write `convex_hull` yourself: Andrew's monotone chain (the LeetCode 587 pattern)
# 5. Challenge: `closest_pair_sq`, finding the closest pair with divide and conquer (the UVa 10245 judge problem)
# 6. Small experiments: polygon area with the shoelace formula, and a speed race between brute force and divide and conquer
#
# Throughout this notebook, a point is always a tuple of integer coordinates `(x, y)`. Integer multiplication and subtraction are perfectly exact, with no floating-point rounding error.

# %% [include] _check.py

# %% [markdown]
# ## 1. The cross product
#
# `cross(o, a, b)` computes the cross product of the vectors o→a and o→b: `(a.x − o.x)(b.y − o.y) − (a.y − o.y)(b.x − o.x)`.
#
# - Greater than 0: looking from o toward a, b is on the left (o → a → b is counterclockwise).
# - Less than 0: b is on the right (clockwise).
# - Equal to 0: the three points are collinear.
#
# Its absolute value is exactly twice the area of triangle oab.

# %%
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


for o, a, b in [((0, 0), (4, 0), (1, 3)), ((0, 0), (4, 0), (2, -2)), ((0, 0), (2, 1), (6, 3))]:
    c = cross(o, a, b)
    word = "left turn (counterclockwise)" if c > 0 else "right turn (clockwise)" if c < 0 else "collinear"
    print(f"o = {o}, a = {a}, b = {b}: cross product = {c:>3}, {word}, triangle area = {abs(c) / 2}")

# %% [markdown]
# ## 2. Orientation
#
# Write `orientation(p, q, r)`: return 1 if p → q → r is counterclockwise, −1 if it's clockwise, and 0 if the points are collinear. The `cross` above is all you need.

# %%
def orientation(p, q, r):
    """Return 1 for counterclockwise, -1 for clockwise, 0 if the three points are collinear."""
    ### BEGIN SOLUTION
    c = cross(p, q, r)
    return (c > 0) - (c < 0)
    ### END SOLUTION

# %%
def orientation_by_area(p, q, r):
    # another way to write it: twice the "signed area" from the shoelace formula
    s = p[0] * q[1] - q[0] * p[1] + q[0] * r[1] - r[0] * q[1] + r[0] * p[1] - p[0] * r[1]
    return (s > 0) - (s < 0)


def random_point(rng, lo=-6, hi=6):
    return (rng.randint(lo, hi), rng.randint(lo, hi))


check(orientation, [(((0, 0), (4, 0), (1, 3)), 1), (((0, 0), (4, 0), (2, -2)), -1), (((0, 0), (2, 1), (6, 3)), 0),
                    (((1, 1), (1, 1), (5, 2)), 0), (((10**9, 0), (0, 10**9), (-10**9, 0)), 1)])
check(orientation, random_cases(lambda rng: (random_point(rng), random_point(rng), random_point(rng)), orientation_by_area))

# %% [markdown]
# ## 3. Do two segments intersect?
#
# Take segment ab and segment cd. First compute four cross products:
#
# - `side_a = cross(c, d, a)` and `side_b = cross(c, d, b)`: which side of the line cd a and b are on;
# - `side_c = cross(a, b, c)` and `side_d = cross(a, b, d)`: which side of the line ab c and d are on.
#
# If side_a and side_b have **opposite signs**, and side_c and side_d also have **opposite signs**, the segments cross each other and definitely intersect.
# Otherwise, the only case left is "an endpoint lands right on the other segment": some cross product is 0 (collinear), **and** that endpoint's coordinates fall within the other segment's range.
# Without the range check, two segments that are collinear but apart would be wrongly reported as intersecting.

# %% site
def on_segment(a, b, p):
    """Given that p is collinear with a and b, decide whether p lies on segment ab (endpoints included)."""
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def segments_intersect(a, b, c, d):
    """Do segment ab and segment cd share any point (touching at an endpoint counts)?"""
    ### BEGIN SOLUTION
    side_a, side_b = cross(c, d, a), cross(c, d, b)     # which side of line cd a and b are on
    side_c, side_d = cross(a, b, c), cross(a, b, d)     # which side of line ab c and d are on
    if side_a * side_b < 0 and side_c * side_d < 0:
        return True                                     # opposite signs: they cross each other
    # the remaining case: an endpoint is collinear with the other segment and within its range
    return ((side_a == 0 and on_segment(c, d, a)) or (side_b == 0 and on_segment(c, d, b))
            or (side_c == 0 and on_segment(a, b, c)) or (side_d == 0 and on_segment(a, b, d)))
    ### END SOLUTION

# %% [markdown]
# A brute-force reference: use fractions (`fractions.Fraction`) to solve exactly for the parameters t and u where the two lines meet, and check whether both fall between 0 and 1;
# when the segments are parallel (or shrink to a single point), check one endpoint at a time whether it lands right on the other segment.

# %%
from fractions import Fraction


def point_on_segment_exact(p, a, b):
    if a == b:
        return p == a
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = Fraction((p[0] - a[0]) * dx + (p[1] - a[1]) * dy, dx * dx + dy * dy)   # where p projects onto line ab
    return 0 <= t <= 1 and (a[0] + t * dx, a[1] + t * dy) == p


def segments_intersect_brute(a, b, c, d):
    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    w = (c[0] - a[0], c[1] - a[1])
    den = r[0] * s[1] - r[1] * s[0]
    if den != 0:                            # not parallel: a unique meeting point; are both parameters in [0, 1]?
        t = Fraction(w[0] * s[1] - w[1] * s[0], den)
        u = Fraction(w[0] * r[1] - w[1] * r[0], den)
        return 0 <= t <= 1 and 0 <= u <= 1
    return (point_on_segment_exact(a, c, d) or point_on_segment_exact(b, c, d)
            or point_on_segment_exact(c, a, b) or point_on_segment_exact(d, a, b))


check(segments_intersect, [
    (((0, 0), (4, 4), (0, 4), (4, 0)), True),       # crossing each other
    (((0, 0), (4, 0), (2, 0), (2, 5)), True),       # T shape: an endpoint on the other segment
    (((0, 0), (2, 2), (3, 3), (5, 5)), False),      # collinear but apart
    (((0, 0), (3, 3), (2, 2), (5, 5)), True),       # collinear and overlapping
    (((0, 0), (2, 2), (2, 2), (5, 0)), True),       # touching at just one endpoint
    (((0, 0), (4, 0), (5, -1), (5, 1)), False),     # only the extension would touch
    (((1, 1), (1, 1), (0, 0), (2, 2)), True),       # shrunk to a single point, lying on the segment
    (((1, 2), (1, 2), (0, 0), (2, 2)), False),
])
check(segments_intersect, random_cases(
    lambda rng: tuple(random_point(rng, 0, 5) for _ in range(4)), segments_intersect_brute, count=600))

# %% [markdown]
# ## 4. Convex hull: Andrew's monotone chain
#
# 1. Sort the points by (x, y) from smallest to largest, and remove duplicates.
# 2. **Lower hull**: from left to right, put the points onto a stack one at a time. Before each one goes on, as long as the top two points of the stack and the new point **don't make a left turn** (cross product ≤ 0), pop the top point.
# 3. **Upper hull**: from right to left, do it again with exactly the same rule.
# 4. Join the two parts, removing the repeated points at the ends.
#
# Write `convex_hull(points)`: return the hull's vertices in **counterclockwise** order, starting from the smallest (x, y), without counting collinear points on the edges.
# If there's only one distinct point, return `[that point]`; if all the points are collinear, return `[the smallest point, the largest point]`.

# %% site
def convex_hull(points):
    """Andrew's monotone chain. Returns the hull's vertices in counterclockwise order (without collinear points on edges), O(n log n)."""
    ### BEGIN SOLUTION
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def half(seq):
        st = []
        for p in seq:
            while len(st) >= 2 and cross(st[-2], st[-1], p) <= 0:
                st.pop()                    # not a left turn: the top point isn't on the hull
            st.append(p)
        return st

    lower, upper = half(pts), half(reversed(pts))
    return lower[:-1] + upper[:-1]          # both parts share their end points; drop one copy of each
    ### END SOLUTION

# %%
def convex_hull_brute(points):
    """O(n³): the directed edge p→q is on the hull if and only if every other point is on its left or lies on segment pq."""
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
    (([(0, 0), (2, 0), (4, 0), (4, 4), (0, 4)],), [(0, 0), (4, 0), (4, 4), (0, 4)]),   # (2, 0) on an edge doesn't count
    (([(3, 3), (1, 1), (2, 2)],), [(1, 1), (3, 3)]),                                   # all collinear
])
check(convex_hull, random_cases(lambda rng: ([random_point(rng, 0, 8) for _ in range(rng.randint(1, 18))],), convex_hull_brute))

# %% [markdown]
# LeetCode [587. Erect the Fence](https://leetcode.com/problems/erect-the-fence/) is the same pattern, except that **collinear points on the edges count too**:
# just change the pop condition from "cross product ≤ 0" to "cross product < 0," then remove duplicates from the result.
# The complete solution is [here](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0587_erect_the_fence.py).
#
# ## 5. Challenge: the closest pair
#
# Divide and conquer:
#
# 1. Sort the points by x. With ≤ 3 points, compare every pair directly.
# 2. Split down the middle, recurse on each side, and let δ² be the smaller of the two answers (working with **squared distances** keeps everything an integer).
# 3. Pick out the points whose x is less than δ from the dividing line, and sort them by y. Each point only needs to be compared with the later points whose y differs by less than δ, and there are only a few of those.
#
# For a true O(n log n), the recursion should also return "the points sorted by y" and merge them the way merge sort does, instead of re-sorting at every level.
# This is exactly how you solve the judge problem [UVa 10245 The Closest Pair Problem](https://onlinejudge.org/external/102/10245.pdf).
#
# Write `closest_pair_sq(points)`, returning the **squared** distance between the closest two points. points has at least two points and may contain duplicates (in which case the answer is 0).

# %%
def closest_pair_sq(points):
    """Return the squared distance of the closest pair (an integer), by divide and conquer in O(n log n)."""
    ### BEGIN SOLUTION
    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def solve(px):
        """px is sorted by x; returns (closest squared distance, the same points sorted by y)."""
        n = len(px)
        if n <= 3:
            best = min(d2(px[i], px[j]) for i in range(n) for j in range(i + 1, n)) if n >= 2 else float("inf")
            return best, sorted(px, key=lambda p: p[1])
        mid = n // 2
        line_x = px[mid][0]
        dl, left = solve(px[:mid])
        dr, right = solve(px[mid:])
        best = min(dl, dr)
        # merge the two "sorted by y" lists, just like merge sort
        py, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            if left[i][1] <= right[j][1]:
                py.append(left[i])
                i += 1
            else:
                py.append(right[j])
                j += 1
        py += left[i:] + right[j:]
        strip = [p for p in py if (p[0] - line_x) ** 2 < best]   # points less than δ from the dividing line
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
    (([(2, 2), (7, 1), (2, 2), (9, 9)],), 0),          # duplicate points
    (([(0, 0), (1, 0), (2, 0), (3, 0), (10, 0)],), 1),  # all on one horizontal line
    (([(0, 0), (0, 5), (0, 7), (0, 20)],), 4),          # all on one vertical line
    (([(1, 2), (2, 8), (4, 5), (6, 1), (7, 7), (9, 6), (11, 2), (12, 9), (14, 4), (15, 8)],), 5),   # the closest pair crosses the middle
])
check(closest_pair_sq, random_cases(
    lambda rng: ([random_point(rng, 0, 30) for _ in range(rng.randint(2, 40))],), closest_pair_brute))

# %% [markdown]
# ## 6. Small experiments
#
# ### 6.1 The shoelace formula
#
# List the polygon's vertices in order, "cross-multiply and subtract" each pair of neighbors, add everything up and divide by 2, and you have the area; it's positive when the vertices go counterclockwise.
# What it really does is cut the polygon into many triangles that all have a corner at the origin, then add up their signed areas using cross products.

# %%
def polygon_area2(poly):
    """Twice the polygon's area (positive when counterclockwise)."""
    return sum(poly[k - 1][0] * poly[k][1] - poly[k][0] * poly[k - 1][1] for k in range(len(poly)))


try:
    pts = [(1, 3), (3, 7), (4, 1), (5, 4), (7, 8), (8, 2), (9, 5), (11, 7), (12, 3), (6, 6)]
    hull = convex_hull(pts)
    print("Convex hull:", hull)
    print("Area of the hull:", polygon_area2(hull) / 2)
except NotImplementedError:
    print("✏️ Finish convex_hull above first, then come back and run this cell.")

# %% [markdown]
# ### 6.2 A speed race: brute force versus divide and conquer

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
        print(f"n = {n:>4}: brute force {t_brute:7.1f} ms, divide and conquer {t_fast:6.1f} ms, answers {'match ✓' if fast == brute else 'differ'}")
    except NotImplementedError:
        print(f"n = {n:>4}: brute force {t_brute:7.1f} ms; ✏️ come back and compare once closest_pair_sq is done.")

# %% [markdown]
# Each time n doubles, brute force takes about four times as long, while divide and conquer takes only a little more than twice as long.
#
# ## What's next
#
# - LeetCode: [587. Erect the Fence](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0587_erect_the_fence.py)
# - The next notebook is `ch34-np-completeness.ipynb`: some problems may have no fast solution at all.
