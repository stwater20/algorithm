"""
LeetCode 912. Sort an Array
題目連結：https://leetcode.com/problems/sort-an-array/
用到的演算法：合併排序
網站教學：https://algorithm.sectools.tw/sorting/merge-sort/

題目在問什麼（用我們自己的話）：
    不使用內建的排序功能，自己把一個整數陣列由小到大排好並回傳。

解題想法：
    照著網站上合併排序的步驟：把範圍從正中間切成兩半，各自排好，再用兩根手指合併起來。
    合併時兩邊一樣大就先拿左邊的，所以這是穩定的排序。
    每次都把範圍切成一半，遞迴深度只有大約 log n 層（幾萬個數字也只有十幾層），不用擔心遞迴上限。
    不管資料長什麼樣子都是 O(n log n)，不會像「每次選最右邊當基準點」的快速排序那樣，
    在已經排好或很多重複數字的資料上變慢。全程共用同一個暫存陣列，不必每次合併都配置新的串列。

時間複雜度：O(n log n)；空間複雜度：O(n)
"""
from typing import List


class Solution:
    def sortArray(self, nums: List[int]) -> List[int]:
        arr = list(nums)            # 複製一份來排序，不改動傳進來的串列
        buf = [0] * len(arr)        # 合併時共用的暫存陣列

        def merge_sort(lo: int, hi: int) -> None:
            """把 arr[lo..hi]（包含兩端）排好。"""
            if lo >= hi:            # 只剩一個（或沒有）數字，本來就是排好的
                return
            mid = (lo + hi) // 2
            merge_sort(lo, mid)         # 先把左半邊排好
            merge_sort(mid + 1, hi)     # 再把右半邊排好
            merge(lo, mid, hi)          # 最後把兩個排好的半邊合併

        def merge(lo: int, mid: int, hi: int) -> None:
            """arr[lo..mid] 和 arr[mid+1..hi] 都已經排好，把它們合併成排好的一整段。"""
            i, j, k = lo, mid + 1, lo
            while i <= mid and j <= hi:
                if arr[i] <= arr[j]:    # 一樣大時先拿左邊的，保持穩定
                    buf[k] = arr[i]
                    i += 1
                else:
                    buf[k] = arr[j]
                    j += 1
                k += 1
            # 其中一邊拿完了，另一邊剩下的數字直接接在後面
            while i <= mid:
                buf[k] = arr[i]
                i += 1
                k += 1
            while j <= hi:
                buf[k] = arr[j]
                j += 1
                k += 1
            arr[lo:hi + 1] = buf[lo:hi + 1]

        merge_sort(0, len(arr) - 1)
        return arr


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況（只有在測試裡才用 sorted() 當作標準答案）
    cases = [
        [],                               # 空陣列
        [1],                              # 只有一個數字
        [2, 1],                           # 兩個數字、順序相反
        [1, 2, 3, 4, 5, 6],               # 已經排好
        [6, 5, 4, 3, 2, 1],               # 完全相反
        [7, 7, 7, 7],                     # 全部一樣
        [3, -1, 0, -1, 3, 8, -20],        # 有負數、有重複
        [10 ** 9, -10 ** 9, 0, 10 ** 9],  # 很大和很小的數字
    ]
    for nums in cases:
        assert sol.sortArray(nums) == sorted(nums), nums

    # 2. 不會改動傳進來的串列
    nums = [3, 1, 2]
    assert sol.sortArray(nums) == [1, 2, 3]
    assert nums == [3, 1, 2]

    # 3. 隨機測試：和 sorted() 比對
    rng = random.Random(912)
    for _ in range(300):
        nums = [rng.randint(-50, 50) for _ in range(rng.randint(0, 60))]
        assert sol.sortArray(nums) == sorted(nums), nums

    # 4. 比較大的資料：隨機、已經排好、很多重複，都一樣是 O(n log n)
    big = [rng.randint(-10 ** 5, 10 ** 5) for _ in range(50000)]
    assert sol.sortArray(big) == sorted(big)
    assert sol.sortArray(list(range(50000))) == list(range(50000))
    few_values = [rng.randint(0, 2) for _ in range(50000)]
    assert sol.sortArray(few_values) == sorted(few_values)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
