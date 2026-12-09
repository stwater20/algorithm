"""
LeetCode 147. Insertion Sort List
題目連結：https://leetcode.com/problems/insertion-sort-list/
用到的演算法：插入排序
網站教學：https://algorithm.sectools.tw/sorting/insertion-sort/

題目在問什麼（用我們自己的話）：
    給一條單向鏈結串列，請用插入排序的方式把節點由小到大重新串好，回傳排好之後的開頭。

解題想法：
    就像整理撲克牌：左邊是已經排好的手牌，每次拿起下一張新牌，插進它該在的位置。
    單向串列沒辦法往回走，所以改成從手牌的最前面往後找，插在最後一個「不比新牌大」的節點後面。
    如果新牌不比手牌的最後一張小，它本來就站在對的位置，直接把手牌的範圍往後延伸就好，
    所以資料幾乎排好時，差不多只要從頭走到尾一次。
    找位置時只越過「小於或等於」新牌的節點，一樣大的值會保持原本的先後順序，是穩定的排序。

時間複雜度：最壞 O(n²)，幾乎排好時接近 O(n)；空間複雜度：O(1)
"""
from typing import List, Optional


# LeetCode 已經幫我們定義好 ListNode，提交時不需要複製這一段；
# 寫在這裡，只是為了在自己的電腦上也能執行。
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class Solution:
    def insertionSortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None:
            return None

        # dummy 是放在最前面的「假節點」，有了它，新牌要插在最前面時也不用特別處理。
        dummy = ListNode(0, head)
        last_sorted = head          # 手牌（已排好的區域）的最後一個節點，一開始只有第一張
        cur = head.next             # 下一張要插入的新牌

        while cur is not None:
            if last_sorted.val <= cur.val:
                # 新牌不比手牌的最後一張小：它已經在正確的位置上，手牌直接多一張。
                last_sorted = cur
            else:
                # 從最前面開始，找出最後一個「小於或等於新牌」的節點 prev。
                # 因為 last_sorted.val > cur.val，最晚走到 last_sorted 前面就會停下，不會走出串列。
                prev = dummy
                while prev.next.val <= cur.val:
                    prev = prev.next
                # 先把新牌從原本的位置拿起來……
                last_sorted.next = cur.next
                # ……再把它插到 prev 的後面。
                cur.next = prev.next
                prev.next = cur
            cur = last_sorted.next  # 手牌後面的第一個節點，就是下一張新牌

        return dummy.next


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _build(values: List[int]) -> Optional[ListNode]:
    """把 Python 串列變成鏈結串列，回傳開頭的節點。"""
    dummy = ListNode()
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def _to_list(head: Optional[ListNode]) -> List[int]:
    """把鏈結串列轉回 Python 串列，方便比較。"""
    values = []
    while head is not None:
        values.append(head.val)
        head = head.next
    return values


def _check_stable(values: List[int]) -> None:
    """確認排序是穩定的：一樣大的值排好之後，仍然保持原本的先後順序，而且節點一個都沒少。"""
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    position = {id(node): i for i, node in enumerate(nodes)}  # 每個節點原本排在第幾個
    head = Solution().insertionSortList(nodes[0] if nodes else None)
    pairs = []
    while head is not None:
        pairs.append((head.val, position[id(head)]))
        head = head.next
    # 依照（值, 原本的位置）排好，代表值由小到大，而且一樣大的值沒有互相越過
    assert pairs == sorted(pairs), values
    assert len(pairs) == len(values), values


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    cases = [
        [],                       # 空串列
        [7],                      # 只有一個節點
        [2, 1],                   # 兩個節點、順序相反
        [1, 2, 3, 4, 5],          # 已經排好
        [9, 7, 5, 3, 1],          # 完全相反
        [6, 6, 6, 6],             # 全部一樣
        [0, -2, 8, -2, 5, 0],     # 有負數、有重複
        [3, 1, 2, 3, 1, 2],       # 同樣的值重複出現好幾輪
    ]
    for values in cases:
        assert _to_list(sol.insertionSortList(_build(values))) == sorted(values), values

    # 2. 穩定性
    _check_stable([4, 1, 4, 2, 1, 4])

    # 3. 隨機測試：和 Python 內建的 sorted() 比對
    rng = random.Random(147)
    for _ in range(300):
        values = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        assert _to_list(sol.insertionSortList(_build(values))) == sorted(values), values
        _check_stable(values)

    # 4. 幾乎排好的長串列：插入排序在這種時候特別輕鬆
    values = list(range(3000))
    values[100], values[101] = values[101], values[100]
    assert _to_list(sol.insertionSortList(_build(values))) == sorted(values)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
