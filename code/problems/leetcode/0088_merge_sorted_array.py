"""
LeetCode 88. Merge Sorted Array
題目連結：https://leetcode.com/problems/merge-sorted-array/
用到的演算法：合併排序裡的「合併」步驟（從後面往前填）
網站教學：https://algorithm.sectools.tw/sorting/merge-sort/

題目在問什麼（用我們自己的話）：
    nums1 的前 m 個數字和 nums2 的 n 個數字都已經由小到大排好，nums1 的後面還留著 n 個空位。
    請把 nums2 併進 nums1，讓 nums1 整個排好（直接修改 nums1，不用回傳）。

解題想法：
    這就是合併排序裡的「合併」：兩疊排好的牌，每次只要比較兩疊最上面的那一張。
    特別的是這次從「最大的那一端」開始比，把比較大的數字放進 nums1 最後面的空位。
    寫入的位置 k 一直等於 i + j + 1，只要 nums2 還沒放完（j ≥ 0），k 就一定在 i 的右邊，
    所以不會蓋掉 nums1 裡還沒處理的數字，也就不需要額外的暫存陣列。
    nums2 放完就可以結束了：nums1 剩下的數字本來就在正確的位置上。

時間複雜度：O(m + n)；空間複雜度：O(1)
"""
from typing import List


class Solution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        i = m - 1           # nums1 裡還沒放好的數字中，最大的那一個
        j = n - 1           # nums2 裡還沒放好的數字中，最大的那一個
        k = m + n - 1       # 下一個要填的位置，從最後面開始

        while j >= 0:
            # 兩邊一樣大時先放 nums2 的，原本在 nums1 的就會留在前面，保持穩定
            if i >= 0 and nums1[i] > nums2[j]:
                nums1[k] = nums1[i]
                i -= 1
            else:
                nums1[k] = nums2[j]
                j -= 1
            k -= 1


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _run(a: List[int], b: List[int], filler: int = 0) -> List[int]:
    """準備好 nums1（a 的後面接上 len(b) 個空位）來呼叫 merge，回傳合併之後的 nums1。"""
    nums1 = list(a) + [filler] * len(b)
    result = Solution().merge(nums1, len(a), list(b), len(b))
    assert result is None           # 直接修改 nums1，不需要回傳任何東西
    return nums1


def _tests():
    # 1. 手挑的邊界情況
    cases = [
        ([], []),                       # 兩邊都是空的
        ([4], []),                      # nums2 是空的
        ([], [7]),                      # nums1 沒有數字，只有空位
        ([10, 20, 30], [40, 50]),       # nums2 全部比較大
        ([40, 50], [10, 20, 30]),       # nums2 全部比較小
        ([2, 2, 2], [2, 2]),            # 全部一樣
        ([-5, 0, 3], [-5, 3, 3, 9]),    # 有負數，也有跨兩邊的重複
        ([1, 8], [2, 3, 4, 5]),         # nums2 整段夾在中間
    ]
    for a, b in cases:
        assert _run(a, b) == sorted(a + b), (a, b)

    # 2. 空位裡放的不一定是 0，程式不能依賴空位原本的內容
    assert _run([1, 3], [2, 4], filler=-999) == [1, 2, 3, 4]
    assert _run([1, 3], [2, 4], filler=999) == [1, 2, 3, 4]

    # 3. 隨機測試：和 sorted() 比對
    rng = random.Random(88)
    for _ in range(500):
        a = sorted(rng.randint(-30, 30) for _ in range(rng.randint(0, 15)))
        b = sorted(rng.randint(-30, 30) for _ in range(rng.randint(0, 15)))
        filler = rng.randint(-100, 100)
        assert _run(a, b, filler) == sorted(a + b), (a, b, filler)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
