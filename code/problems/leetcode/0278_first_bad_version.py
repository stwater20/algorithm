"""
LeetCode 278. First Bad Version
題目連結：https://leetcode.com/problems/first-bad-version/
用到的演算法：二分搜尋（找分界點）
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    一個產品依序發布了第 1 到第 n 版。某一版開始出了問題，而且之後的每一版都是根據前一版改的，所以也都有問題。
    我們可以呼叫 isBadVersion(v) 問「第 v 版有沒有問題」，請用最少的呼叫次數，找出第一個有問題的版本。

解題想法：
    把每一版的答案排成一列，會長得像「好、好、…、好、壞、壞、…、壞」，這正是二分搜尋最喜歡的單調形狀。
    我們要找的是第一個「壞」：用 lo、hi 圍住答案可能在的範圍 [1, n]。
    如果第 mid 版是壞的，答案可能就是 mid，也可能在更前面，所以 hi = mid（不要減一，免得把答案丟掉）；
    如果第 mid 版是好的，答案一定在 mid 的後面，所以 lo = mid + 1。
    當 lo == hi 時，範圍只剩一個版本，那就是答案。每問一次就排除一半，大約問 log₂ n 次就夠了。

時間複雜度：O(log n) 次呼叫；空間複雜度：O(1)
"""


class Solution:
    def firstBadVersion(self, n: int) -> int:
        lo, hi = 1, n                       # 題目保證至少有一個壞版本，答案在 [lo, hi] 裡
        while lo < hi:
            mid = lo + (hi - lo) // 2       # 和 (lo + hi) // 2 一樣，換到其他語言也不會溢位
            if isBadVersion(mid):
                hi = mid                    # mid 是壞的：答案是 mid 或更前面
            else:
                lo = mid + 1                # mid 是好的：答案在 mid 之後
        return lo


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# LeetCode 會自己提供 isBadVersion；這裡用一個可以設定的假版本來模擬，並且數一數呼叫了幾次。
# ------------------------------------------------------------
import math
import random

_first_bad = 1
_calls = 0


def isBadVersion(version: int) -> bool:  # noqa: N802（名稱跟著 LeetCode）
    global _calls
    _calls += 1
    return version >= _first_bad


def _brute_force(n: int) -> int:
    """最直接的做法：從第 1 版開始一版一版問。"""
    for v in range(1, n + 1):
        if isBadVersion(v):
            return v
    return n


def _run(n: int, bad: int) -> int:
    global _first_bad, _calls
    _first_bad, _calls = bad, 0
    answer = Solution().firstBadVersion(n)
    # 每問一次範圍至少縮小一半，所以呼叫次數不會超過 ⌈log₂ n⌉
    assert _calls <= max(1, math.ceil(math.log2(n))) if n > 1 else _calls == 0, (n, bad, _calls)
    return answer


def _tests():
    global _first_bad

    # 1. 手挑的邊界情況
    assert _run(1, 1) == 1                          # 只有一個版本
    assert _run(5, 1) == 1                          # 第一版就壞了
    assert _run(5, 5) == 5                          # 最後一版才壞
    assert _run(5, 4) == 4
    assert _run(2, 2) == 2
    assert _run(2 ** 31 - 1, 2 ** 31 - 1) == 2 ** 31 - 1   # 題目允許的最大 n
    assert _run(2 ** 31 - 1, 1702766719) == 1702766719

    # 2. 隨機測試：和一版一版問的方法比對
    rng = random.Random(278)
    for _ in range(500):
        n = rng.randint(1, 300)
        bad = rng.randint(1, n)
        _first_bad = bad
        expected = _brute_force(n)
        assert _run(n, bad) == expected, (n, bad)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
