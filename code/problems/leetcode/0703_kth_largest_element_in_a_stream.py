"""
LeetCode 703. Kth Largest Element in a Stream
題目連結：https://leetcode.com/problems/kth-largest-element-in-a-stream/
用到的演算法：大小為 k 的最小堆積（隨時維護前 k 名）
網站教學：https://algorithm.sectools.tw/sorting/heapsort/

題目在問什麼（用我們自己的話）：
    設計一個物件：一開始給你 k 和一串初始的數字，之後數字會一個一個加進來。
    每加進一個數字，就要回報「到目前為止所有數字裡，第 k 大的是多少」。
    題目保證每次回報時，數字至少已經有 k 個。

解題想法：
    第 k 大，就是「前 k 名裡最小的那一位」。所以我們只要一直記住目前的前 k 名，
    並且能隨時看到其中最小的那一個：這正是大小為 k 的最小堆積。
    新數字進來時，如果堆積還不滿 k 個，直接放進去；如果已經滿了，就和樹根（門檻）比：
    比門檻大，就把門檻換掉（heapreplace 一次完成「取出樹根、放入新值」）；不比門檻大，它連前 k 名都排不上，直接略過。
    不管總共來了多少數字，堆積裡永遠只有 k 個，記憶體只需要 O(k)。

時間複雜度：建構時 O(n log k)，每次 add 是 O(log k)；空間複雜度：O(k)
"""
import heapq
import random
from typing import List


class KthLargest:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.heap = []                      # 最小堆積：目前的前 k 名，樹根是第 k 大
        for x in nums:
            self.add(x)

    def add(self, val: int) -> int:
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, val)
        elif val > self.heap[0]:
            heapq.heapreplace(self.heap, val)   # 踢掉門檻，讓新數字進來
        return self.heap[0]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(seen: List[int], k: int) -> int:
    """最直接的做法：每次都由大到小排好，拿第 k 個。"""
    return sorted(seen, reverse=True)[k - 1]


def _tests():
    # 1. 手挑的情況
    obj = KthLargest(3, [6, 2, 9, 4])           # 目前由大到小是 9, 6, 4, 2
    assert obj.add(1) == 4                      # 1 排不上前 3 名
    assert obj.add(7) == 6                      # 9, 7, 6
    assert obj.add(7) == 7                      # 9, 7, 7：一樣大的數字要分開算
    assert obj.add(10) == 7                     # 10, 9, 7

    obj = KthLargest(1, [])                     # k = 1：就是目前的最大值
    assert obj.add(-5) == -5
    assert obj.add(-8) == -5
    assert obj.add(0) == 0

    obj = KthLargest(2, [3])                    # 一開始只有 k − 1 個數字
    assert obj.add(1) == 1
    assert obj.add(5) == 3

    # 2. 隨機測試：和「每次都排序」的做法比對
    rng = random.Random(703)
    for _ in range(300):
        k = rng.randint(1, 6)
        start = [rng.randint(-30, 30) for _ in range(rng.randint(k - 1, 10))]
        obj, seen = KthLargest(k, start), list(start)
        for _ in range(rng.randint(1, 20)):
            x = rng.randint(-30, 30)
            seen.append(x)
            assert obj.add(x) == _brute_force(seen, k), (k, seen)

    # 3. 大量資料：堆積永遠只有 k 個，十萬次 add 也很快
    obj = KthLargest(100, [])
    for x in range(100000):
        last = obj.add(x)
    assert last == 99900 and len(obj.heap) == 100

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
