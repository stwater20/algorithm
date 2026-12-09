"""
LeetCode 20. Valid Parentheses
題目連結：https://leetcode.com/problems/valid-parentheses/
用到的演算法：堆疊（stack）
網站教學：https://algorithm.sectools.tw/data-structures/elementary/

題目在問什麼（用我們自己的話）：
    給你一個只由 ( ) [ ] { } 組成的字串，判斷括號是不是都正確地配成對：
    每個左括號都要有同種類的右括號把它關起來，而且「後打開的要先關上」，不能交錯。

解題想法：
    「後打開的要先關上」正是堆疊後進先出的規則。從左到右讀字串：
    遇到左括號，就把它放進堆疊，表示「這個還在等人關」；
    遇到右括號，最上面那個左括號一定要是同一種，才能配成一對，配好就把它拿掉；
    如果堆疊是空的（沒有人可以配）或種類不對，就不合法。
    全部讀完之後，堆疊必須是空的，否則還有左括號沒被關上。

時間複雜度：O(n)，每個字元只會被放進、拿出堆疊各一次；空間複雜度：最壞 O(n)（全是左括號的時候）。
"""
import random


class Solution:
    def isValid(self, s: str) -> bool:
        partner = {")": "(", "]": "[", "}": "{"}   # 右括號 → 它要配的左括號
        stack = []                                  # 還在等人關的左括號
        for ch in s:
            if ch in partner:                       # 右括號：最上面那個一定要是它的另一半
                if not stack or stack[-1] != partner[ch]:
                    return False
                stack.pop()
            else:                                   # 左括號：先放著，等之後的右括號來配
                stack.append(ch)
        return not stack                            # 還有沒關上的左括號就不合法


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(s: str) -> bool:
    """最直接的做法：一直把緊貼著的「()」「[]」「{}」消掉，最後消得乾乾淨淨就是合法。"""
    while True:
        t = s.replace("()", "").replace("[]", "").replace("{}", "")
        if t == s:
            return s == ""
        s = t


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.isValid("()") is True
    assert sol.isValid("()[]{}") is True
    assert sol.isValid("{[()()]}") is True
    assert sol.isValid("(]") is False                   # 種類不對
    assert sol.isValid("([)]") is False                 # 交錯
    assert sol.isValid("(((") is False                  # 沒有關上
    assert sol.isValid(")(") is False                   # 一開始就沒有人可以配
    assert sol.isValid("") is True                      # 空字串：沒有括號，當然配好了
    assert sol.isValid("]") is False

    # 2. 隨機測試：和「一直消掉相鄰的一對」比對
    rng = random.Random(20)
    for _ in range(3000):
        s = "".join(rng.choice("()[]{}") for _ in range(rng.randint(0, 12)))
        assert sol.isValid(s) == _brute_force(s), s

    # 3. 一定合法的長字串：隨機地把配好的一對插進去
    for _ in range(200):
        s = ""
        for _ in range(rng.randint(1, 40)):
            pos = rng.randint(0, len(s))
            pair = rng.choice(["()", "[]", "{}"])
            s = s[:pos] + pair + s[pos:]
        assert sol.isValid(s) is True, s

    # 4. 很長的資料也很快
    assert sol.isValid("(" * 50000 + ")" * 50000) is True
    assert sol.isValid("(" * 50000 + ")" * 49999 + "]") is False

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
