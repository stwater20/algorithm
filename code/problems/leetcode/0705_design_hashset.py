"""
LeetCode 705. Design HashSet
題目連結：https://leetcode.com/problems/design-hashset/
用到的演算法：雜湊表（鏈結法），負載因子太高時把表加倍
網站教學：https://algorithm.sectools.tw/data-structures/hash-tables/

題目在問什麼（用我們自己的話）：
    不使用任何內建的雜湊表，自己做一個整數集合，支援 add（加入）、remove（移除）、contains（問在不在）。
    鍵是 0 到一百萬之間的整數，操作最多一萬次左右。

解題想法：
    鍵的範圍是一百萬，直接開一個一百萬格的陣列（直接定址）其實也行，但大部分都是空的，很浪費。
    我們改用鏈結法：準備 m 個槽，鍵 k 放進第 h(k) 個槽的串列裡；同一個槽裡的鍵用一個小 list 串起來。
    雜湊函數用乘法：把 k 乘上一個大的奇數再取高位，對有規律的鍵（例如全是 1000 的倍數）也能分散得不錯。
    鍵的個數超過槽的個數（負載因子 α > 1）時，就把槽的數量加倍、所有鍵重新分配，
    讓每條串列平均只有一兩個鍵，所以每個操作平均都是 O(1)。

時間複雜度：每個操作平均 O(1)（加倍時要花 O(n)，但攤銷下來還是 O(1)）；空間複雜度：O(n)。
"""
import random


class MyHashSet:
    def __init__(self):
        self.bits = 3                                   # 槽的數量是 2^bits
        self.buckets = [[] for _ in range(1 << self.bits)]
        self.n = 0

    def _slot(self, key: int) -> int:
        # 乘法雜湊：乘上一個大奇數，取 64 位元結果的最高 bits 位當作槽號
        return ((key * 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF) >> (64 - self.bits)

    def add(self, key: int) -> None:
        bucket = self.buckets[self._slot(key)]
        if key in bucket:
            return
        bucket.append(key)
        self.n += 1
        if self.n > len(self.buckets):                  # α > 1：槽的數量加倍
            old = self.buckets
            self.bits += 1
            self.buckets = [[] for _ in range(1 << self.bits)]
            for b in old:
                for k in b:
                    self.buckets[self._slot(k)].append(k)

    def remove(self, key: int) -> None:
        bucket = self.buckets[self._slot(key)]
        if key in bucket:
            bucket.remove(key)
            self.n -= 1

    def contains(self, key: int) -> bool:
        return key in self.buckets[self._slot(key)]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _tests():
    # 1. 手挑的情況
    s = MyHashSet()
    s.add(1)
    s.add(2)
    assert s.contains(1) is True
    assert s.contains(3) is False
    s.add(2)                                    # 重複加入不會變成兩個
    assert s.contains(2) is True
    s.remove(2)
    assert s.contains(2) is False
    s.remove(42)                                # 移除不存在的鍵：什麼都不發生
    s.add(0)
    s.add(1000000)                              # 範圍的兩端
    assert s.contains(0) and s.contains(1000000)

    # 2. 隨機測試：和 Python 的 set 比對
    rng = random.Random(705)
    for _ in range(200):
        s, ref = MyHashSet(), set()
        for _ in range(rng.randint(0, 300)):
            op, key = rng.choice(["add", "add", "remove", "contains"]), rng.randint(0, 50)
            if op == "add":
                s.add(key)
                ref.add(key)
            elif op == "remove":
                s.remove(key)
                ref.discard(key)
            else:
                assert s.contains(key) == (key in ref)
        assert all(s.contains(k) == (k in ref) for k in range(51))

    # 3. 很有規律的鍵（全是 1000 的倍數），串列也不會變得很長
    s = MyHashSet()
    for k in range(0, 1000001, 1000):
        s.add(k)
    assert max(len(b) for b in s.buckets) <= 8
    assert all(s.contains(k) for k in range(0, 1000001, 1000))
    assert not s.contains(500)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
