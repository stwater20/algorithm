"""
LeetCode 973. K Closest Points to Origin
題目連結：https://leetcode.com/problems/k-closest-points-to-origin/
用到的演算法：Quickselect（以距離的平方為準，只分割、不排序）
網站教學：https://algorithm.sectools.tw/sorting/order-statistics/

題目在問什麼（用我們自己的話）：
    平面上有一些點 [x, y]，請找出離原點 (0, 0) 最近的 k 個點，回傳的順序不限。
    題目保證答案只有一種（第 k 近和第 k + 1 近的距離不一樣）。

解題想法：
    比較遠近時不需要開根號：距離的平方 x² + y² 越小，點就越近，而且全部都是整數，不會有誤差。
    「最近的 k 個」就是「依照距離排好之後的前 k 個」，但我們不需要它們彼此的順序，
    所以用 quickselect：隨機挑一個基準點，把比它近的點都搬到左邊，基準點會落在它最終的位置 p。
    p 剛好是 k − 1，前 k 個位置就是答案；p 比較小，答案的邊界在右邊；p 比較大，就在左邊。
    每一輪只往一邊走，平均總共 O(n)。另一種常見做法是大小為 k 的最大堆積，O(n log k)，
    適合點一個一個傳進來、記憶體只放得下 k 個的情況。

時間複雜度：平均 O(n)，最壞 O(n²)（隨機基準點讓這幾乎不會發生）；空間複雜度：O(1)（原地分割）
"""
import random
from typing import List


class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        def dist(p):
            return p[0] * p[0] + p[1] * p[1]

        lo, hi, target = 0, len(points) - 1, k - 1   # 讓位置 0..k-1 剛好是最近的 k 個
        while lo < hi:
            r = random.randint(lo, hi)
            points[r], points[hi] = points[hi], points[r]
            pivot = dist(points[hi])
            i = lo                                   # points[lo:i] 都比基準點近
            for j in range(lo, hi):
                if dist(points[j]) < pivot:
                    points[i], points[j] = points[j], points[i]
                    i += 1
            points[i], points[hi] = points[hi], points[i]
            if i == target:
                break
            if i < target:
                lo = i + 1                           # 邊界在右邊
            else:
                hi = i - 1                           # 邊界在左邊
        return points[:k]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(points: List[List[int]], k: int) -> List[List[int]]:
    """最直接的做法：依照距離排好，拿前 k 個。"""
    return sorted(points, key=lambda p: p[0] * p[0] + p[1] * p[1])[:k]


def _answer_is_unique(points: List[List[int]], k: int) -> bool:
    """題目保證第 k 近和第 k + 1 近的距離不同；隨機測資要先確認這件事。"""
    d = sorted(p[0] * p[0] + p[1] * p[1] for p in points)
    return k == len(d) or d[k - 1] != d[k]


def _tests():
    sol = Solution()
    key = lambda pts: sorted(map(tuple, pts))

    # 1. 手挑的情況
    assert key(sol.kClosest([[2, -1]], 1)) == [(2, -1)]                         # 只有一個點
    assert key(sol.kClosest([[4, 4], [1, -2], [-3, 0]], 1)) == [(1, -2)]
    assert key(sol.kClosest([[4, 4], [1, -2], [-3, 0]], 2)) == [(-3, 0), (1, -2)]
    assert key(sol.kClosest([[0, 5], [5, 0], [1, 1]], 3)) == [(0, 5), (1, 1), (5, 0)]  # k = n
    assert key(sol.kClosest([[3, 3], [1, 1], [1, 1], [2, 2]], 2)) == [(1, 1), (1, 1)]  # 重複的點

    # 2. 隨機測試：和「排好再拿前 k 個」比對（順序不限，所以排序後再比）
    rng = random.Random(973)
    tested = 0
    while tested < 500:
        pts = [[rng.randint(-20, 20), rng.randint(-20, 20)] for _ in range(rng.randint(1, 40))]
        k = rng.randint(1, len(pts))
        if not _answer_is_unique(pts, k):
            continue
        want = key(_brute_force(pts, k))
        assert key(sol.kClosest([p[:] for p in pts], k)) == want, (pts, k)
        tested += 1

    # 3. 大量資料：十萬個點，平均線性時間一下子就完成
    big = [[rng.randint(-10 ** 4, 10 ** 4), rng.randint(-10 ** 4, 10 ** 4)] for _ in range(100000)]
    got = sol.kClosest([p[:] for p in big], 100)
    limit = max(p[0] * p[0] + p[1] * p[1] for p in got)
    assert len(got) == 100 and sum(p[0] * p[0] + p[1] * p[1] < limit for p in big) < 100

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
