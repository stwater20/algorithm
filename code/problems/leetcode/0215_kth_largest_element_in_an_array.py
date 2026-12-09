"""
LeetCode 215. Kth Largest Element in an Array
題目連結：https://leetcode.com/problems/kth-largest-element-in-an-array/
用到的演算法：快速選擇 Quickselect（隨機基準點 + 三向分割）
網站教學：https://algorithm.sectools.tw/sorting/quick-sort/

題目在問什麼（用我們自己的話）：
    找出陣列裡第 k 大的數字。這裡說的是「由大到小排好之後的第 k 個」，一樣大的數字也要分開算。

解題想法：
    第 k 大，就是由小到大排好之後、位置在 n - k 的那個數字；其實不需要把整個陣列排好。
    快速排序每分割一次，基準點就會站到它最終的位置上：答案在左邊就只往左邊找，在右邊就只往右邊找。
    我們分成「小於、等於、大於」基準點三群，等於基準點的那一整群一次全部歸位，
    所以就算陣列裡有很多重複的數字，範圍也一定會縮小。
    基準點隨機挑選，平均每次都能丟掉一大部分，所以平均只要 O(n)；用迴圈代替遞迴，也不用擔心遞迴深度。

時間複雜度：平均 O(n)，最壞 O(n²)（隨機挑選讓這種情況極不容易發生）；空間複雜度：O(n)（複製了一份陣列，迴圈本身只用 O(1)）
"""
import random
from typing import List


class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        arr = list(nums)            # 複製一份來操作，不改動傳進來的串列
        target = len(arr) - k       # 由小到大排好之後，答案會在這個位置
        lo, hi = 0, len(arr) - 1    # 答案一定在 arr[lo..hi] 裡

        # 每一輪範圍至少少掉「等於基準點」的那一群，所以迴圈一定會結束
        while True:
            pivot = arr[random.randint(lo, hi)]     # 隨機挑一個基準點

            # 三向分割，結束之後：
            #   arr[lo : lt]          都比 pivot 小
            #   arr[lt : gt + 1]      都等於 pivot（它們都已經站在最終的位置上了）
            #   arr[gt + 1 : hi + 1]  都比 pivot 大
            lt, i, gt = lo, lo, hi
            while i <= gt:
                if arr[i] < pivot:
                    arr[lt], arr[i] = arr[i], arr[lt]
                    lt += 1
                    i += 1
                elif arr[i] > pivot:
                    arr[i], arr[gt] = arr[gt], arr[i]
                    gt -= 1             # 換過來的數字還沒看過，i 先不要動
                else:
                    i += 1

            if target < lt:
                hi = lt - 1             # 答案在「比較小」的那一群裡
            elif target > gt:
                lo = gt + 1             # 答案在「比較大」的那一群裡
            else:
                return pivot            # 答案就落在「等於 pivot」的那一群


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(nums: List[int], k: int) -> int:
    """最直接的做法：由大到小排好，拿第 k 個。"""
    return sorted(nums, reverse=True)[k - 1]


def _tests():
    random.seed(215)                # 固定基準點的隨機選擇，讓每次執行的過程都一樣
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.findKthLargest([5], 1) == 5                      # 只有一個數字
    assert sol.findKthLargest([4, 9, 1, 7], 1) == 9             # k = 1：最大值
    assert sol.findKthLargest([4, 9, 1, 7], 4) == 1             # k = n：最小值
    assert sol.findKthLargest([4, 9, 1, 7], 2) == 7
    assert sol.findKthLargest([2, 2, 1, 3, 3], 2) == 3          # 重複的數字要分開算
    assert sol.findKthLargest([2, 2, 1, 3, 3], 3) == 2
    assert sol.findKthLargest([-3, -1, -2], 1) == -1            # 全是負數
    for k in range(1, 11):
        assert sol.findKthLargest([8] * 10, k) == 8             # 全部一樣

    # 2. 不會改動傳進來的串列
    nums = [3, 1, 2]
    sol.findKthLargest(nums, 2)
    assert nums == [3, 1, 2]

    # 3. 隨機測試：和「排好再拿第 k 個」比對
    rng = random.Random(215)
    for _ in range(500):
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(1, 40))]
        k = rng.randint(1, len(nums))
        assert sol.findKthLargest(nums, k) == _brute_force(nums, k), (nums, k)

    # 4. 大量重複或已經排好的資料：三向分割和隨機基準點讓它們一樣很快
    assert sol.findKthLargest([5] * 100000, 50000) == 5
    assert sol.findKthLargest(list(range(100000)), 1) == 99999
    few_values = [rng.randint(0, 3) for _ in range(100000)]
    assert sol.findKthLargest(few_values, 30000) == _brute_force(few_values, 30000)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
