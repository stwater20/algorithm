"""
LeetCode 382. Linked List Random Node
題目連結：https://leetcode.com/problems/linked-list-random-node/
用到的演算法：蓄水池抽樣（reservoir sampling）
網站教學：https://algorithm.sectools.tw/basics/probabilistic-analysis/

題目在問什麼（用我們自己的話）：
    給一條單向鏈結串列。設計一個類別，每次呼叫 getRandom() 都要公平地回傳其中一個節點的值，
    每個節點被選中的機會都一樣。進階要求：假設串列非常長、長度事先不知道，而且不能用額外的大空間。

解題想法：
    最直接的做法是先把所有值存進陣列，再隨機挑一個，但那需要 O(n) 的額外空間。
    蓄水池抽樣只用 O(1) 空間：從頭走到尾，看到第 i 個節點（i 從 1 開始數）時，
    以 1/i 的機率把「手上留著的答案」換成它。

    為什麼公平？第 i 個節點能留到最後，需要「看到它時換成它」（機率 1/i），
    而且之後的第 i + 1、i + 2、…、n 個都沒有把它換掉，機率分別是 i/(i + 1)、(i + 1)/(i + 2)、…、(n − 1)/n。
    全部乘起來，分子分母一路約分，剛好剩下 1/n。每個節點都是 1/n，所以公平。

時間複雜度：每次 getRandom() O(n)；空間複雜度：O(1)
"""
import random
from collections import Counter
from typing import List, Optional


class ListNode:
    """LeetCode 會提供這個類別；這裡寫出來，方便在自己電腦上測試。"""

    def __init__(self, val: int = 0, next: "Optional[ListNode]" = None):
        self.val = val
        self.next = next


class Solution:
    def __init__(self, head: Optional[ListNode]):
        self.head = head

    def getRandom(self) -> int:
        chosen = None
        node, i = self.head, 0
        while node:
            i += 1
            if random.randint(1, i) == 1:   # 以 1/i 的機率換成第 i 個
                chosen = node.val
            node = node.next
        return chosen


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _build(values: List[int]) -> Optional[ListNode]:
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def _tests():
    random.seed(382)                        # 固定亂數，讓每次執行的結果都一樣

    # 1. 只有一個節點：每次都只能回傳它
    sol = Solution(_build([42]))
    assert all(sol.getRandom() == 42 for _ in range(100))

    # 2. 回傳的一定是串列裡的值
    values = [3, 1, 4, 1, 5, 9, 2, 6]
    sol = Solution(_build(values))
    assert all(sol.getRandom() in values for _ in range(1000))

    # 3. 公平性：5 個節點各被選中大約 1/5 的次數
    sol = Solution(_build([10, 20, 30, 40, 50]))
    counts = Counter(sol.getRandom() for _ in range(50000))
    assert set(counts) == {10, 20, 30, 40, 50}
    for v, c in counts.items():
        assert abs(c - 10000) < 500, (v, c)              # 誤差超過 5% 幾乎不可能發生

    # 4. 重複的值：值出現的比例要和它出現的節點數成正比（1 出現 2 次，應該約 2/8）
    sol = Solution(_build(values))
    counts = Counter(sol.getRandom() for _ in range(80000))
    assert abs(counts[1] - 20000) < 800 and abs(counts[9] - 10000) < 600

    # 5. 串列很長也沒問題：只用 O(1) 的額外空間
    long_list = _build(list(range(100000)))
    assert 0 <= Solution(long_list).getRandom() < 100000

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
