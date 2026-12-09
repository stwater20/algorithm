"""
LeetCode 48. Rotate Image
題目連結：https://leetcode.com/problems/rotate-image/
用到的演算法：矩陣的轉置 + 每一列左右反轉（原地、O(1) 額外空間）
網站教學：https://algorithm.sectools.tw/math/matrices/

題目在問什麼（用我們自己的話）：
    給一個 n × n 的方陣，請把它「原地」順時針轉 90 度：直接修改傳進來的方陣，不可以另外開一個新的方陣來放答案。

解題想法：
    先想清楚每個數字要去哪裡：轉完之後的 (i, j) 位置，放的是原本的 (n − 1 − j, i)。
    直接照這個公式搬，需要一份新的方陣；但這個動作其實可以拆成兩個「只需要兩兩交換」的步驟：
      1. 轉置（transpose）：沿著左上到右下的主對角線翻過去，(i, j) 和 (j, i) 對調。
         轉置之後，(i, j) 放的是原本的 (j, i)。
      2. 每一列左右反轉：第 j 個和第 n − 1 − j 個對調。
         反轉之後，(i, j) 放的是轉置後的 (i, n − 1 − j)，也就是原本的 (n − 1 − j, i)，剛好是我們要的。
    兩個步驟都只交換元素，不需要額外的方陣。
    用附錄 D 的說法：轉置和「左右鏡射」各自都是很單純的變換，把它們接在一起，就得到旋轉。
    （逆時針轉 90 度的話，把兩個步驟的順序反過來就好：先左右反轉，再轉置。）

時間複雜度：O(n²)，每個元素只被交換常數次；空間複雜度：O(1)
"""
import random
from typing import List


class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)

        # 1. 轉置：只走主對角線右上方的一半，每一對 (i, j)、(j, i) 只交換一次
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]

        # 2. 每一列左右反轉
        for row in matrix:
            left, right = 0, n - 1
            while left < right:
                row[left], row[right] = row[right], row[left]
                left += 1
                right -= 1


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(matrix: List[List[int]]) -> List[List[int]]:
    """最直接的做法：開一個新的方陣，照「新的 (i, j) = 舊的 (n − 1 − j, i)」搬過去。"""
    n = len(matrix)
    return [[matrix[n - 1 - j][i] for j in range(n)] for i in range(n)]


def _tests():
    sol = Solution()

    def run(matrix):
        rows = [id(row) for row in matrix]
        sol.rotate(matrix)
        assert [id(row) for row in matrix] == rows      # 每一列還是原本那個 list：真的是原地修改
        return matrix

    # 1. 手挑的小例子
    assert run([[5]]) == [[5]]                                          # 1 × 1：轉了也一樣
    assert run([[1, 2], [3, 4]]) == [[3, 1], [4, 2]]
    assert run([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
    assert run([[0, -1], [-2, 0]]) == [[-2, 0], [0, -1]]                # 有負數
    assert run([[7, 7], [7, 7]]) == [[7, 7], [7, 7]]                    # 全部一樣

    # 2. 轉四次會回到原樣
    m = [[r * 4 + c for c in range(4)] for r in range(4)]
    original = [row[:] for row in m]
    for _ in range(4):
        run(m)
    assert m == original

    # 3. 隨機測試：和「開新方陣」的暴力解比對
    rng = random.Random(48)
    for _ in range(500):
        n = rng.randint(1, 20)
        m = [[rng.randint(-1000, 1000) for _ in range(n)] for _ in range(n)]
        expected = _brute_force(m)
        assert run(m) == expected, m

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
