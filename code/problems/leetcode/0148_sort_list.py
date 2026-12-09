"""
LeetCode 148. Sort List
題目連結：https://leetcode.com/problems/sort-list/
用到的演算法：合併排序（由下而上、不用遞迴的版本）
網站教學：https://algorithm.sectools.tw/sorting/merge-sort/

題目在問什麼（用我們自己的話）：
    把一條單向鏈結串列由小到大排好，回傳排好之後的開頭，最好能做到 O(n log n)。

解題想法：
    合併排序是「先拆開、再合起來」。這裡改成由下往上做，連遞迴都不需要：
    先把每個節點各自當成長度 1 的小段，兩兩合併成長度 2，再兩兩合併成長度 4、8……
    每一輪從頭到尾依序切下兩段、合併、再接回去，直到一段的長度涵蓋整條串列為止。
    鏈結串列合併時只要改 next 指標，不需要暫存陣列，所以額外空間只有 O(1)。
    一共大約 log n 輪，每輪把所有節點看過一次，加起來就是 O(n log n)。

時間複雜度：O(n log n)；空間複雜度：O(1)
"""
from typing import List, Optional, Tuple


# LeetCode 已經幫我們定義好 ListNode，提交時不需要複製這一段；
# 寫在這裡，只是為了在自己的電腦上也能執行。
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        # 先數一數總共有幾個節點
        length = 0
        node = head
        while node is not None:
            length += 1
            node = node.next

        dummy = ListNode(0, head)       # 放在最前面的假節點，方便把合併好的段落接回來
        size = 1                        # 這一輪每一小段的長度：1、2、4、8……
        while size < length:
            tail = dummy                # 這一輪已經合併好的部分，最後一個節點
            cur = dummy.next            # 這一輪還沒處理的部分，第一個節點
            while cur is not None:
                left = cur
                right = self._cut(left, size)   # 切下長度 size 的左段，right 是剩下部分的開頭
                cur = self._cut(right, size)    # 再切下長度 size 的右段
                merged_head, merged_tail = self._merge(left, right)
                tail.next = merged_head         # 把合併好的這一段接在後面
                tail = merged_tail
            size *= 2

        return dummy.next

    def _cut(self, head: Optional[ListNode], size: int) -> Optional[ListNode]:
        """從 head 開始留下最多 size 個節點、把後面剪斷，回傳被剪下來的剩餘部分的開頭。"""
        node = head
        for _ in range(size - 1):
            if node is None:
                break
            node = node.next
        if node is None:                # 不到 size 個節點，後面沒有剩下的東西
            return None
        rest = node.next
        node.next = None
        return rest

    def _merge(self, a: Optional[ListNode],
               b: Optional[ListNode]) -> Tuple[Optional[ListNode], ListNode]:
        """合併兩段已經排好的串列，回傳合併後的（開頭, 結尾）。"""
        dummy = ListNode()
        tail = dummy
        while a is not None and b is not None:
            if a.val <= b.val:          # 一樣大時先拿左段的，保持穩定
                tail.next = a
                a = a.next
            else:
                tail.next = b
                b = b.next
            tail = tail.next
        tail.next = a if a is not None else b   # 其中一段拿完了，另一段直接接上
        while tail.next is not None:            # 走到真正的結尾，下一段才知道要接在哪裡
            tail = tail.next
        return dummy.next, tail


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
    head = Solution().sortList(nodes[0] if nodes else None)
    pairs = []
    while head is not None:
        pairs.append((head.val, position[id(head)]))
        head = head.next
    assert pairs == sorted(pairs), values
    assert len(pairs) == len(values), values


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況（長度刻意包含 2 的次方和不是 2 的次方）
    cases = [
        [],                           # 空串列
        [7],                          # 只有一個節點
        [2, 1],                       # 兩個節點、順序相反
        [3, 1, 2],                    # 長度 3：最後會剩下落單的一段
        [1, 2, 3, 4, 5, 6, 7, 8],     # 已經排好
        [8, 7, 6, 5, 4, 3, 2, 1],     # 完全相反
        [5, 5, 5, 5, 5],              # 全部一樣
        [0, -7, 12, -7, 3, 0, 9],     # 有負數、有重複
    ]
    for values in cases:
        assert _to_list(sol.sortList(_build(values))) == sorted(values), values

    # 2. 穩定性
    _check_stable([4, 1, 4, 2, 1, 4, 2])

    # 3. 隨機測試：和 Python 內建的 sorted() 比對
    rng = random.Random(148)
    for _ in range(300):
        values = [rng.randint(-20, 20) for _ in range(rng.randint(0, 40))]
        assert _to_list(sol.sortList(_build(values))) == sorted(values), values
        _check_stable(values)

    # 4. 比較長的串列：不用遞迴，所以長度再長也不會碰到遞迴上限
    values = [rng.randint(-10 ** 9, 10 ** 9) for _ in range(20000)]
    assert _to_list(sol.sortList(_build(values))) == sorted(values)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
