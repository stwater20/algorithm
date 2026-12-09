"""
LeetCode 384. Shuffle an Array
題目連結：https://leetcode.com/problems/shuffle-an-array/
用到的演算法：Fisher–Yates 洗牌
網站教學：https://algorithm.sectools.tw/basics/probabilistic-analysis/

題目在問什麼（用我們自己的話）：
    設計一個類別，建立時給它一個沒有重複數字的陣列。shuffle() 要回傳這個陣列隨機打亂後的結果，
    而且每一種排列出現的機會都必須一樣；reset() 要回傳最一開始的陣列。

解題想法：
    Fisher–Yates：從最後一個位置往前，一次決定一個位置。輪到位置 i 時，從還沒定下來的位置 0～i 裡
    公平地抽一個 j，把 a[i] 和 a[j] 交換，位置 i 就定下來了。
    一共抽 n − 1 次籤，抽法有 n × (n − 1) × … × 2 = n! 種，而且不同的抽法洗出不同的順序，
    所以每一種排列剛好對應一種抽法，機會都是 1/n!。

    常見的錯誤寫法是「每個位置都和任何一個位置交換」（j 從 0～n − 1 裡抽）：它有 nⁿ 種抽法，
    nⁿ 通常不能被 n! 整除，所以某些排列一定會比較常出現。下面的測試會把這件事實際驗證一次。

    另外，洗牌時要先複製一份，不能動到原本的陣列，reset() 才回得去。

時間複雜度：shuffle O(n)、reset O(n)（複製一份回傳）；空間複雜度：O(n)
"""
import itertools
import random
from collections import Counter
from typing import List


class Solution:
    def __init__(self, nums: List[int]):
        self.original = list(nums)          # 自己留一份，不受外面修改影響

    def reset(self) -> List[int]:
        return list(self.original)

    def shuffle(self) -> List[int]:
        a = list(self.original)             # 在副本上洗，原本的陣列保持不變
        for i in range(len(a) - 1, 0, -1):
            j = random.randint(0, i)        # 從還沒定下來的位置 0～i 裡公平地抽一個
            a[i], a[j] = a[j], a[i]         # 位置 i 從此定下來
        return a


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _naive_shuffle_counts(n: int) -> Counter:
    """錯誤的洗法：把 nⁿ 種抽法全部列出來，數每一種排列出現幾次。"""
    counts = Counter()
    for choices in itertools.product(range(n), repeat=n):
        a = list(range(n))
        for i, j in enumerate(choices):
            a[i], a[j] = a[j], a[i]
        counts[tuple(a)] += 1
    return counts


def _tests():
    random.seed(384)                        # 固定亂數，讓每次執行的結果都一樣

    # 1. 基本行為：shuffle 是原陣列的一種排列，reset 回到原本的樣子
    nums = [1, 2, 3, 4, 5]
    sol = Solution(nums)
    for _ in range(100):
        out = sol.shuffle()
        assert sorted(out) == [1, 2, 3, 4, 5]
        assert sol.reset() == [1, 2, 3, 4, 5]
    nums.append(6)                          # 外面改了傳進來的陣列，也不影響 reset
    assert sol.reset() == [1, 2, 3, 4, 5]
    assert Solution([]).shuffle() == []     # 邊界：空陣列與只有一個數字
    assert Solution([7]).shuffle() == [7]

    # 2. 公平性：3 個數字有 6 種排列，各洗 60000 次，每一種都應該在 10000 次左右
    sol = Solution([1, 2, 3])
    counts = Counter(tuple(sol.shuffle()) for _ in range(60000))
    assert len(counts) == 6
    for perm, c in counts.items():
        assert abs(c - 10000) < 500, (perm, c)          # 誤差超過 5% 幾乎不可能發生

    # 3. 4 個數字的 24 種排列也都要出現，而且次數差不多
    sol = Solution([1, 2, 3, 4])
    counts = Counter(tuple(sol.shuffle()) for _ in range(48000))
    assert len(counts) == 24 and max(counts.values()) - min(counts.values()) < 400

    # 4. 對照：錯誤的洗法在數學上就不公平（27 種抽法分給 6 種排列，不可能平均）
    naive = _naive_shuffle_counts(3)
    assert sum(naive.values()) == 27 and sorted(naive.values()) == [4, 4, 4, 5, 5, 5]

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
