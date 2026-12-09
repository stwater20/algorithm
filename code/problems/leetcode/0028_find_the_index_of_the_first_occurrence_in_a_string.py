"""
LeetCode 28. Find the Index of the First Occurrence in a String
題目連結：https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/
用到的演算法：KMP 字串比對（前綴函數 π）
網站教學：https://algorithm.sectools.tw/topics/string-matching/

題目在問什麼（用我們自己的話）：
    給你一段文字 haystack 和一小段樣式 needle，回傳 needle 第一次出現在 haystack 裡的起點（從 0 開始數）；
    如果從來沒有出現，就回傳 -1。

解題想法：
    最直覺的做法是把 needle 放到每一個起點，一個字一個字比；平常很快，但遇到「aaaa…ab」找「aaab」這種
    很像又差一點點的資料，每個起點都要比到最後一個字才失敗，會退化成 O(n·m)。
    KMP 先替 needle 算出 π 表：pi[k] 是 needle[:k + 1] 裡「既是開頭、也是結尾」的最長長度。
    比對時用 q 記住已經對上了幾個字；遇到不一樣的字，不用把文字的指標退回去，只要讓 q = pi[q - 1]，
    也就是把樣式往右滑到「開頭剛好對齊剛剛結尾」的位置，再繼續比。文字的指標只會往前走，所以是線性時間。
    題目只要第一次出現的位置，所以 q 第一次等於 needle 的長度時就可以直接回傳。

時間複雜度：O(n + m)，n、m 分別是 haystack 和 needle 的長度；空間複雜度：O(m)（π 表）
"""
import random


def prefix_function(p: str) -> list:
    """pi[i]：p[:i + 1] 裡，既是開頭也是結尾（不含整段自己）的最長長度。"""
    pi = [0] * len(p)
    k = 0                               # 目前最長的相同前後綴長度
    for i in range(1, len(p)):
        while k > 0 and p[i] != p[k]:
            k = pi[k - 1]               # 延長失敗：退到下一個比較短的候選
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    return pi


class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        if not needle:                  # 空字串視為出現在最前面（題目保證不會發生，這裡只是保險）
            return 0
        pi = prefix_function(needle)
        q = 0                           # 已經對上的字數
        for i, ch in enumerate(haystack):
            while q > 0 and ch != needle[q]:
                q = pi[q - 1]           # 樣式往右滑，文字的指標 i 不後退
            if ch == needle[q]:
                q += 1
            if q == len(needle):
                return i - len(needle) + 1
        return -1


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(haystack: str, needle: str) -> int:
    """最直接的做法：每個起點都切一段出來比。"""
    for s in range(len(haystack) - len(needle) + 1):
        if haystack[s:s + len(needle)] == needle:
            return s
    return -1


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.strStr("hello there", "the") == 6
    assert sol.strStr("pineapple", "apple") == 4
    assert sol.strStr("abc", "abcd") == -1                  # 樣式比文字長
    assert sol.strStr("abc", "abc") == 0                    # 一模一樣
    assert sol.strStr("aaaaa", "bba") == -1
    assert sol.strStr("ababcabab", "abab") == 0             # 出現兩次，回傳第一次
    assert sol.strStr("aabaabaaab", "aaab") == 6            # 需要好幾次往回滑
    assert sol.strStr("x", "x") == 0

    # 2. π 表
    assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
    assert prefix_function("abcd") == [0, 0, 0, 0]

    # 3. 隨機測試：和暴力法比對（只用 a、b 兩種字，才會有很多「差一點點」的情況）
    rng = random.Random(28)
    for _ in range(2000):
        haystack = "".join(rng.choice("ab") for _ in range(rng.randint(1, 30)))
        needle = "".join(rng.choice("ab") for _ in range(rng.randint(1, 5)))
        assert sol.strStr(haystack, needle) == _brute_force(haystack, needle), (haystack, needle)

    # 4. 樸素法的最壞情況：KMP 一樣是線性時間，一眨眼就完成
    haystack = "a" * 200000 + "b"
    assert sol.strStr(haystack, "a" * 1000 + "b") == 199000

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
