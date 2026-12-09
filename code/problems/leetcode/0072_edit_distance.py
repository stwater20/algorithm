"""
LeetCode 72. Edit Distance
題目連結：https://leetcode.com/problems/edit-distance/
用到的演算法：動態規劃（二維表格，只保留兩列節省空間）
網站教學：https://algorithm.sectools.tw/techniques/dynamic-programming/

題目在問什麼（用我們自己的話）：
    把一個單字變成另一個單字，每一步可以插入一個字母、刪除一個字母，或是把一個字母換成另一個，
    最少需要幾步？

解題想法：
    和最長共同子序列一樣，先看兩個字串「最後一個字」。d[i][j] 表示 word1 的前 i 個字變成 word2 的前 j 個字最少要幾步。
      - 最後一個字一樣：什麼都不用做，d[i][j] = d[i-1][j-1]。
      - 不一樣：最後一步一定是下面三種之一，挑最便宜的再加 1：
          刪掉 word1 的最後一個字        → d[i-1][j] + 1
          在最後插入 word2 的最後一個字  → d[i][j-1] + 1
          把 word1 的最後一個字換掉      → d[i-1][j-1] + 1
    邊界：d[i][0] = i（全部刪掉）、d[0][j] = j（全部插入）。
    每一列只會用到上一列，所以只要保留兩列就夠了。

時間複雜度：O(m × n)；空間複雜度：O(n)，m、n 是兩個字串的長度
"""


class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m, n = len(word1), len(word2)
        prev = list(range(n + 1))                  # 第 0 列：空字串變成 word2 的前 j 個字，要插入 j 次
        for i in range(1, m + 1):
            cur = [i] + [0] * n                    # 第 0 行：前 i 個字變成空字串，要刪除 i 次
            for j in range(1, n + 1):
                if word1[i - 1] == word2[j - 1]:
                    cur[j] = prev[j - 1]           # 最後一個字一樣，不用花力氣
                else:
                    cur[j] = 1 + min(prev[j],      # 刪除
                                     cur[j - 1],   # 插入
                                     prev[j - 1])  # 替換
            prev = cur
        return prev[n]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(a: str, b: str) -> int:
    """不記任何東西的遞迴：直接把三種選擇都試一次，只適合很短的字串。"""
    if not a:
        return len(b)
    if not b:
        return len(a)
    if a[-1] == b[-1]:
        return _brute_force(a[:-1], b[:-1])
    return 1 + min(_brute_force(a[:-1], b), _brute_force(a, b[:-1]), _brute_force(a[:-1], b[:-1]))


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.minDistance("", "") == 0
    assert sol.minDistance("abc", "") == 3              # 全部刪掉
    assert sol.minDistance("", "xyz") == 3              # 全部插入
    assert sol.minDistance("same", "same") == 0
    assert sol.minDistance("table", "cable") == 1       # 換掉第一個字母
    assert sol.minDistance("weekend", "weekday") == 3
    assert sol.minDistance("dog", "dodge") == 2         # 插入 d、插入 e
    assert sol.minDistance("abc", "cba") == 2

    # 2. 隨機測試：和暴力遞迴比對
    import random
    rng = random.Random(72)
    for _ in range(400):
        a = "".join(rng.choice("ab") for _ in range(rng.randint(0, 6)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 5)))
        assert sol.minDistance(a, b) == _brute_force(a, b), (a, b)

    # 3. 長度 500 的字串，也能很快算完
    long_a = "ab" * 250
    long_b = "ba" * 250
    assert sol.minDistance(long_a, long_b) == 2         # 刪掉開頭的 a、在最後補上 a

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
