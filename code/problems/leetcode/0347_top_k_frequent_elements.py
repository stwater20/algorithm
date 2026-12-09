"""
LeetCode 347. Top K Frequent Elements
題目連結：https://leetcode.com/problems/top-k-frequent-elements/
用到的演算法：雜湊表計數 + 大小為 k 的最小堆積（前 k 名）
網站教學：https://algorithm.sectools.tw/sorting/heapsort/

題目在問什麼（用我們自己的話）：
    給你一串整數和 k，請找出「出現次數最多的 k 個不同數字」，回傳的順序不限。
    題目保證答案只有一種（第 k 名和第 k + 1 名的次數不會一樣）。

解題想法：
    先用 Counter 數出每個數字出現幾次，問題就變成「在這些 (數字, 次數) 裡，挑出次數最大的 k 個」。
    這正是堆積最拿手的「前 k 名」：維護一個大小最多為 k 的最小堆積，堆積裡放的是目前次數最多的 k 個，
    樹根是其中次數最少的那一個，也就是「門檻」。新的數字次數比門檻多，就把門檻換掉；否則直接略過。
    最小堆積聽起來有點反直覺，但我們要的正是隨時看得到「最容易被淘汰的那一位」。
    另一種做法是「依照次數分桶」：次數一定在 1 到 n 之間，準備 n 個桶子，從次數最多的桶子往回收，
    就是線性時間排序裡桶子排序的想法，可以做到 O(n)。

時間複雜度：O(n + m log k)，m 是不同數字的個數（m ≤ n）；空間複雜度：O(m)
"""
import heapq
import random
from collections import Counter
from typing import List


class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        count = Counter(nums)                   # 數字 → 出現次數
        heap = []                               # 最小堆積，放 (次數, 數字)，最多 k 個
        for value, times in count.items():
            if len(heap) < k:
                heapq.heappush(heap, (times, value))
            elif times > heap[0][0]:
                # 比門檻（堆積裡次數最少的）還多：把門檻請出去，讓它進來
                heapq.heapreplace(heap, (times, value))
        return [value for _, value in heap]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(nums: List[int], k: int) -> List[int]:
    """最直接的做法：依照次數由多到少排好，拿前 k 個。"""
    ranked = sorted(Counter(nums).items(), key=lambda item: -item[1])
    return [value for value, _ in ranked[:k]]


def _answer_is_unique(nums: List[int], k: int) -> bool:
    """題目保證第 k 名和第 k + 1 名的次數不同；隨機測資要先確認這件事。"""
    times = sorted(Counter(nums).values(), reverse=True)
    return k == len(times) or times[k - 1] != times[k]


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sorted(sol.topKFrequent([4], 1)) == [4]                              # 只有一個數字
    assert sorted(sol.topKFrequent([5, 5, 5, 2, 2, 9], 2)) == [2, 5]
    assert sorted(sol.topKFrequent([5, 5, 5, 2, 2, 9], 1)) == [5]
    assert sorted(sol.topKFrequent([-3, -3, 0, 7, 7, 7, 0, -3, -3], 2)) == [-3, 7]  # 負數也可以
    assert sorted(sol.topKFrequent([1, 2, 3], 3)) == [1, 2, 3]                  # k 等於不同數字的個數

    # 2. 隨機測試：和「排好再拿前 k 個」比對（順序不限，所以排序後再比）
    rng = random.Random(347)
    tested = 0
    while tested < 500:
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(1, 60))]
        k = rng.randint(1, len(set(nums)))
        if not _answer_is_unique(nums, k):
            continue
        assert sorted(sol.topKFrequent(nums, k)) == sorted(_brute_force(nums, k)), (nums, k)
        tested += 1

    # 3. 大量資料：十萬個數字，一下子就能完成
    big = [rng.randint(0, 5000) for _ in range(100000)] + [42] * 1000
    assert sol.topKFrequent(big, 1) == [42]

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
