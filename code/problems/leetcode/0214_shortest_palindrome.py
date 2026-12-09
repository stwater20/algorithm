"""
LeetCode 214. Shortest Palindrome
題目連結：https://leetcode.com/problems/shortest-palindrome/
用到的演算法：KMP 的前綴函數 π（找最長的迴文開頭）
網站教學：https://algorithm.sectools.tw/topics/string-matching/

題目在問什麼（用我們自己的話）：
    給你一個只有小寫英文字母的字串 s，只能在它的「前面」補字，讓整個字串變成迴文（正著讀、倒著讀都一樣）。
    回傳補完之後最短的那個迴文。

解題想法：
    先想清楚答案長什麼樣子：如果 s 的開頭有一段 s[:L] 本身就是迴文，那只要把剩下的 s[L:] 倒過來接在最前面，
    整個字串就是迴文了。所以 L 越長越好，問題變成「找出最長的迴文開頭」。
    s[:L] 是迴文，等於說 s[:L] 倒過來還是它自己；而「s[:L] 倒過來」正好是 reversed(s) 的最後 L 個字。
    換句話說，我們要找最長的 L，讓 s 的開頭 L 個字 == reversed(s) 的結尾 L 個字。
    這正是前綴函數最擅長的事：把兩個字串接成 t = s + "#" + reversed(s)，t 的最後一個 π 值，
    就是「s 的開頭」和「reversed(s) 的結尾」最長的共同長度。中間的 "#" 不會出現在 s 裡，
    所以這段共同的部分不會跨過中間、長度也不會超過 len(s)。

時間複雜度：O(n)；空間複雜度：O(n)
"""
import random


def prefix_function(p: str) -> list:
    """pi[i]：p[:i + 1] 裡，既是開頭也是結尾（不含整段自己）的最長長度。"""
    pi = [0] * len(p)
    k = 0
    for i in range(1, len(p)):
        while k > 0 and p[i] != p[k]:
            k = pi[k - 1]
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    return pi


class Solution:
    def shortestPalindrome(self, s: str) -> str:
        if not s:
            return s
        t = s + "#" + s[::-1]
        longest = prefix_function(t)[-1]        # 最長的迴文開頭有幾個字
        return s[longest:][::-1] + s            # 把剩下的部分倒過來，補在最前面


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(s: str) -> str:
    """從最長的開頭往短的試，第一個是迴文的開頭就是答案用到的那一段。O(n²)。"""
    for L in range(len(s), -1, -1):
        if s[:L] == s[:L][::-1]:
            return s[L:][::-1] + s
    return s


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.shortestPalindrome("") == ""
    assert sol.shortestPalindrome("z") == "z"                       # 一個字本來就是迴文
    assert sol.shortestPalindrome("level") == "level"               # 本來就是迴文，不用補
    assert sol.shortestPalindrome("ab") == "bab"
    assert sol.shortestPalindrome("abb") == "bbabb"
    assert sol.shortestPalindrome("aabc") == "cbaabc"               # 最長的迴文開頭是 "aa"
    assert sol.shortestPalindrome("abacd") == "dcabacd"             # 最長的迴文開頭是 "aba"
    assert sol.shortestPalindrome("aaab") == "baaab"

    # 2. 隨機測試：和暴力法比對
    rng = random.Random(214)
    for _ in range(3000):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 14)))
        got = sol.shortestPalindrome(s)
        assert got == _brute_force(s), s
        assert got == got[::-1] and got.endswith(s)

    # 3. 很長的字串：π 讓它維持線性時間
    s = "a" * 50000 + "b" + "a" * 50000 + "c"
    assert sol.shortestPalindrome(s) == "c" + s             # 除了最後的 c，前面整段就是迴文，只要補一個 c

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
