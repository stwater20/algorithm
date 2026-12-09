"""
LeetCode 493. Reverse Pairs
題目連結：https://leetcode.com/problems/reverse-pairs/
用到的演算法：合併排序（在合併之前順便計數）
網站教學：https://algorithm.sectools.tw/sorting/merge-sort/

題目在問什麼（用我們自己的話）：
    數一數陣列裡有幾組位置 i < j，前面的 nums[i] 比後面 nums[j] 的兩倍還要大。

解題想法：
    合併排序會把範圍切成左右兩半，所以每一組 (i, j) 只有三種情況：都在左半、都在右半、i 在左而 j 在右。
    前兩種交給遞迴去數；第三種「跨越左右」的，就趁左右兩半都已經排好、還沒合併的時候數。
    因為兩半都由小到大，左邊的數字越大，右邊能配對的範圍只會往右延伸、不會縮回來，
    所以用一根只往前走的指標 j，就能在 O(n) 內數完這一層所有跨越左右的配對。
    數完再照常合併，上一層拿到的就又是兩個排好的半邊了。

時間複雜度：O(n log n)；空間複雜度：O(n)
"""
from typing import List


class Solution:
    def reversePairs(self, nums: List[int]) -> int:
        arr = list(nums)            # 複製一份來排序，不改動傳進來的串列
        buf = [0] * len(arr)        # 合併時共用的暫存陣列

        def sort_and_count(lo: int, hi: int) -> int:
            """把 arr[lo..hi] 排好，並回傳這個範圍裡一共有幾組符合條件的配對。"""
            if lo >= hi:
                return 0
            mid = (lo + hi) // 2
            # 遞迴每次把範圍切成一半，深度只有大約 log n 層，不用擔心遞迴上限
            count = sort_and_count(lo, mid) + sort_and_count(mid + 1, hi)

            # 數「i 在左半、j 在右半」的配對。
            # j 停在第一個「不再滿足 arr[i] > 2 * arr[j]」的位置，
            # 所以右半從 mid + 1 到 j - 1 都能和 arr[i] 配成一組。
            # （Python 的整數不會溢位；換成 C++ 或 Java 時，2 * arr[j] 記得用 long。）
            j = mid + 1
            for i in range(lo, mid + 1):
                while j <= hi and arr[i] > 2 * arr[j]:
                    j += 1
                count += j - (mid + 1)

            # 照常合併兩個排好的半邊
            i, j, k = lo, mid + 1, lo
            while i <= mid and j <= hi:
                if arr[i] <= arr[j]:
                    buf[k] = arr[i]
                    i += 1
                else:
                    buf[k] = arr[j]
                    j += 1
                k += 1
            while i <= mid:
                buf[k] = arr[i]
                i += 1
                k += 1
            while j <= hi:
                buf[k] = arr[j]
                j += 1
                k += 1
            arr[lo:hi + 1] = buf[lo:hi + 1]
            return count

        return sort_and_count(0, len(arr) - 1)


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import random


def _brute_force(nums: List[int]) -> int:
    """最直接的做法：把每一組 i < j 都檢查一次，O(n²)。"""
    n = len(nums)
    return sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] > 2 * nums[j])


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    cases = [
        ([], 0),                            # 空陣列
        ([5], 0),                           # 只有一個數字
        ([2, 1], 0),                        # 2 剛好等於 2 × 1，「大於」才算，所以不算
        ([3, 1], 1),
        ([10, 4, 1], 3),                    # (10, 4)、(10, 1)、(4, 1) 都算
        ([1, 2, 4, 8], 0),                  # 由小到大
        ([0, 0, 0], 0),                     # 全部是 0
        ([-1, -1, -1], 3),                  # -1 > -2：負數的兩倍反而更小，要小心
        ([-4, -3], 1),                      # -4 > -6
        ([2147483647, 1073741823], 1),      # 2147483647 > 2147483646
        ([2147483647, 2147483647], 0),
    ]
    for nums, expected in cases:
        assert sol.reversePairs(nums) == expected, (nums, expected)
        assert _brute_force(nums) == expected, (nums, expected)

    # 2. 不會改動傳進來的串列
    nums = [5, 1, 4, 2, 3]
    sol.reversePairs(nums)
    assert nums == [5, 1, 4, 2, 3]

    # 3. 隨機測試：和 O(n²) 的暴力解比對
    rng = random.Random(493)
    for _ in range(300):
        nums = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
        assert sol.reversePairs(nums) == _brute_force(nums), nums

    # 4. 長一點的陣列，答案可以直接算出來
    #    前一半全是 3、後一半全是 1：每個 3 都能和每個 1 配對（3 > 2），共 10000 × 10000 組
    assert sol.reversePairs([3] * 10000 + [1] * 10000) == 10000 * 10000
    #    由大到小的 20000, 19999, ..., 1：x 後面每個小於 x / 2 的數字都能配對，共 (x - 1) // 2 個
    expected = sum((x - 1) // 2 for x in range(1, 20001))
    assert sol.reversePairs(list(range(20000, 0, -1))) == expected

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
