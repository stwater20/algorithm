"""
LeetCode 729. My Calendar I
題目連結：https://leetcode.com/problems/my-calendar-i/
用到的演算法：區間樹的重疊搜尋（替搜尋樹的節點多記子樹裡最晚的結束時間）
網站教學：https://algorithm.sectools.tw/advanced-ds/augmenting/

題目在問什麼（用我們自己的話）：
    設計一本行事曆。每次有人想預約一段時間 [startTime, endTime)（含開始、不含結束），
    如果它和之前已經成功的任何一筆預約有重疊，就拒絕並回傳 False；
    否則把它記下來，回傳 True。剛好一筆結束、另一筆開始，不算重疊。

解題想法：
    把成功的預約放進一棵依照開始時間排序的二元搜尋樹，每個節點多記 max：
    這棵子樹裡所有預約最晚的結束時間。兩段半開區間 [a, b) 和 [s, e) 重疊，等於 a < e 而且 s < b。
    查詢時從根往下走：目前的節點重疊就拒絕；否則如果左子樹的 max 大於 s，
    代表左邊有預約撐到 s 之後，往左；不然左邊全都在 s 之前結束，往右。
    走到空的地方代表沒有重疊，再用一般的插入把新預約放進去，沿路更新 max。
    網站上說明了為什麼「往左走卻沒找到」時，右邊也一定沒有，所以每次只要走一條路。

    補充：這一題的預約彼此都不重疊，所以其實只靠開始時間排序就夠了（結束時間也會跟著排好）。
    寫成區間樹的好處是，就算之後允許重疊的預約（例如同一間會議室可以重複預約，只是要警告），
    查詢的寫法也完全不用改。

時間複雜度：每次 book 是 O(h)，h 是樹高；資料隨機時 h 約為 O(log n)，最壞 O(n)。
            換成紅黑樹這類平衡樹，就能保證 O(log n)。空間複雜度：O(n)
"""
import random
from typing import List, Optional, Tuple


class _Node:
    def __init__(self, start: int, end: int):
        self.start, self.end = start, end
        self.max = end                      # 子樹裡最晚的結束時間
        self.left: Optional["_Node"] = None
        self.right: Optional["_Node"] = None


class MyCalendar:
    def __init__(self):
        self.root: Optional[_Node] = None

    def book(self, startTime: int, endTime: int) -> bool:
        # 第一步：找找看有沒有重疊的預約
        x = self.root
        while x is not None:
            if x.start < endTime and startTime < x.end:
                return False                # 撞到了
            if x.left is not None and x.left.max > startTime:
                x = x.left                  # 左邊有預約撐到 startTime 之後
            else:
                x = x.right                 # 左邊全都在 startTime 之前結束
        # 第二步：沒有重疊，依照開始時間插入，沿路更新 max
        new = _Node(startTime, endTime)
        if self.root is None:
            self.root = new
            return True
        x = self.root
        while True:
            x.max = max(x.max, endTime)
            if startTime < x.start:
                if x.left is None:
                    x.left = new
                    return True
                x = x.left
            else:
                if x.right is None:
                    x.right = new
                    return True
                x = x.right


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute(requests: List[Tuple[int, int]]) -> List[bool]:
    booked, out = [], []
    for s, e in requests:
        ok = all(e <= a or b <= s for a, b in booked)
        out.append(ok)
        if ok:
            booked.append((s, e))
    return out


def _run(requests: List[Tuple[int, int]]) -> List[bool]:
    cal = MyCalendar()
    return [cal.book(s, e) for s, e in requests]


def _tests():
    # 自己設計的小例子
    assert _run([(3, 8), (6, 9), (8, 12)]) == [True, False, True]          # 8 結束、8 開始不算撞到
    assert _run([(5, 6), (5, 6), (4, 5), (6, 7)]) == [True, False, True, True]
    assert _run([(0, 100), (50, 51), (100, 101), (99, 100)]) == [True, False, True, False]
    assert _run([(40, 50), (10, 20), (60, 70), (45, 65)]) == [True, True, True, False]   # 同時撞到兩筆
    assert _run([(40, 50), (10, 20), (20, 40), (50, 60), (19, 21)]) == [True, True, True, True, False]
    assert _run([]) == []

    # 隨機測試：和暴力法比對
    rng = random.Random(729)
    for _ in range(500):
        reqs = []
        for _ in range(rng.randint(0, 60)):
            s = rng.randint(0, 150)
            reqs.append((s, s + rng.randint(1, 15)))
        assert _run(reqs) == _brute(reqs), reqs

    # 大範圍的數字，順序打亂
    for _ in range(50):
        reqs = []
        for _ in range(rng.randint(1, 200)):
            s = rng.randint(0, 10 ** 9 - 1)
            reqs.append((s, min(10 ** 9, s + rng.randint(1, 10 ** 7))))
        assert _run(reqs) == _brute(reqs)

    # 時間由早到晚依序預約：樹會長成一條長鏈，用迴圈寫就不怕遞迴上限
    reqs = [(2 * i, 2 * i + 2) for i in range(1000)]
    assert _run(reqs) == [True] * 1000
    reqs += [(2 * i + 1, 2 * i + 2) for i in range(1000)]
    assert _run(reqs) == [True] * 1000 + [False] * 1000

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
