"""
LeetCode 587. Erect the Fence
題目連結：https://leetcode.com/problems/erect-the-fence/
用到的演算法：凸包（Andrew 單調鏈），保留邊上的共線點
網站教學：https://algorithm.sectools.tw/topics/computational-geometry/

題目在問什麼（用我們自己的話）：
    花園裡有一些樹，每棵樹是一個整數座標的點。要用最短的繩子把所有的樹圍起來，
    請回傳「剛好在繩子上」的那些樹，順序不限。注意：繩子的直線段中間如果剛好經過某棵樹，那棵樹也要算。

解題想法：
    最短的繩子就是這些點的凸包。Andrew 單調鏈先把點依 (x, y) 排好，從左到右建立下凸殼、
    再從右到左建立上凸殼：每放進一個新的點之前，看看堆疊最上面兩個點和新的點是不是「向右轉」
    （叉積 < 0），是的話，最上面那個點就被包在裡面了，把它彈出。
    一般的凸包連「共線」（叉積 = 0）也會彈出，但這一題要保留繩子上的每一棵樹，所以只在叉積 < 0 時才彈出。
    這樣一來，所有點都共線時，上下兩趟會把同樣的點各收一次，最後用集合去掉重複就好。
    座標都是整數，叉積只用到乘法和減法，完全沒有浮點數的誤差。

時間複雜度：O(n log n)（排序），建立凸殼本身 O(n)；空間複雜度：O(n)
"""
import random
from typing import List


def cross(o, a, b) -> int:
    """向量 o→a 和 o→b 的叉積：正的是左轉，負的是右轉，0 是共線。"""
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


class Solution:
    def outerTrees(self, trees: List[List[int]]) -> List[List[int]]:
        pts = sorted(set(map(tuple, trees)))
        if len(pts) <= 2:
            return [list(p) for p in pts]

        def half(seq):
            st = []
            for p in seq:
                # 只有「向右轉」才彈出；共線的點留著，因為它們也在繩子上
                while len(st) >= 2 and cross(st[-2], st[-1], p) < 0:
                    st.pop()
                st.append(p)
            return st

        fence = set(half(pts)) | set(half(reversed(pts)))
        return [list(p) for p in fence]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _on_segment(a, b, p) -> bool:
    return (cross(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def _brute_force(trees: List[List[int]]) -> List[List[int]]:
    """O(n³)：找出所有「其他點都在左邊或線上」的有向邊 p→q，凡是落在這些邊上的點都在繩子上。"""
    pts = sorted(set(map(tuple, trees)))
    if len(pts) <= 2:
        return [list(p) for p in pts]
    edges = [(p, q) for p in pts for q in pts if p != q and all(cross(p, q, r) >= 0 for r in pts)]
    on_fence = {r for p, q in edges for r in pts if _on_segment(p, q, r)}
    return [list(p) for p in on_fence]


def _tests():
    sol = Solution()
    norm = lambda pts: sorted(map(tuple, pts))

    # 1. 手挑的邊界情況
    assert norm(sol.outerTrees([[3, 3]])) == [(3, 3)]                                   # 只有一棵樹
    assert norm(sol.outerTrees([[1, 1], [4, 2]])) == [(1, 1), (4, 2)]                   # 兩棵樹
    assert norm(sol.outerTrees([[0, 0], [1, 1], [2, 2], [3, 3]])) == [(0, 0), (1, 1), (2, 2), (3, 3)]   # 全部共線
    square = [[0, 0], [2, 0], [4, 0], [4, 4], [0, 4], [2, 2], [0, 2]]
    assert norm(sol.outerTrees(square)) == [(0, 0), (0, 2), (0, 4), (2, 0), (4, 0), (4, 4)]   # 邊上的點要算，(2, 2) 在裡面
    assert norm(sol.outerTrees([[5, 5], [5, 5], [6, 7]])) == [(5, 5), (6, 7)]           # 重複的點只算一次

    # 2. 隨機測試：和暴力法比對（座標範圍小，才會有很多共線的情況）
    rng = random.Random(587)
    for _ in range(1500):
        trees = [[rng.randint(0, 6), rng.randint(0, 6)] for _ in range(rng.randint(1, 15))]
        assert norm(sol.outerTrees(trees)) == norm(_brute_force(trees)), trees

    # 3. 比較大的資料
    trees = [[rng.randint(0, 100), rng.randint(0, 100)] for _ in range(3000)]
    assert len(sol.outerTrees(trees)) >= 3

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
