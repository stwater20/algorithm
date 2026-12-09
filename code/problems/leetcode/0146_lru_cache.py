"""
LeetCode 146. LRU Cache
題目連結：https://leetcode.com/problems/lru-cache/
用到的演算法：雜湊表 + 有哨兵的雙向鏈結串列
網站教學：https://algorithm.sectools.tw/data-structures/hash-tables/ 、https://algorithm.sectools.tw/data-structures/elementary/

題目在問什麼（用我們自己的話）：
    做一個容量固定的快取，支援 get(key)（有的話回傳值，沒有回傳 −1）和 put(key, value)（新增或更新）。
    容量滿了還要放新的鍵時，就把「最久沒有被用到」的那一個丟掉。get 和 put 都算是「用到」。
    兩個操作都要在平均 O(1) 的時間內完成。

解題想法：
    要同時做到兩件事：用鍵很快找到資料，以及隨時知道誰最久沒被用。
    - 雙向鏈結串列依照「最近使用的時間」排隊：越前面越新，最後面就是最久沒用的。
      有了哨兵，「拿掉一個節點」和「插到最前面」都只要改幾個指標，不必處理串列是空的情況。
    - 雜湊表記錄「鍵 → 串列裡的節點」，所以不用沿著串列找，一步就能拿到節點。
    get：查雜湊表，找到就把節點移到最前面。put：已經有就更新值並移到最前面；
    沒有就建新節點放到最前面，如果超過容量，就拿掉哨兵前面那一個（最後面的）節點，也從雜湊表刪掉。

時間複雜度：get、put 平均都是 O(1)；空間複雜度：O(capacity)。
"""
import random


class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=0, value=0):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.where = {}                         # 鍵 → 節點
        self.nil = _Node()                      # 哨兵：nil.next 是最新的，nil.prev 是最舊的
        self.nil.next = self.nil.prev = self.nil

    def _unlink(self, x: _Node) -> None:
        x.prev.next = x.next
        x.next.prev = x.prev

    def _push_front(self, x: _Node) -> None:
        x.next = self.nil.next
        x.prev = self.nil
        self.nil.next.prev = x
        self.nil.next = x

    def get(self, key: int) -> int:
        x = self.where.get(key)
        if x is None:
            return -1
        self._unlink(x)                         # 用到了：移到最前面
        self._push_front(x)
        return x.value

    def put(self, key: int, value: int) -> None:
        x = self.where.get(key)
        if x is not None:
            x.value = value
            self._unlink(x)
            self._push_front(x)
            return
        x = _Node(key, value)
        self.where[key] = x
        self._push_front(x)
        if len(self.where) > self.capacity:     # 超過容量：丟掉最久沒用的那一個
            oldest = self.nil.prev
            self._unlink(oldest)
            del self.where[oldest.key]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
class _SlowLRU:
    """對照組：用一個 list 依照使用順序排隊（最後面是最新的），每個操作 O(n)。"""

    def __init__(self, capacity):
        self.capacity, self.items = capacity, []

    def get(self, key):
        for i, (k, v) in enumerate(self.items):
            if k == key:
                self.items.append(self.items.pop(i))
                return v
        return -1

    def put(self, key, value):
        for i, (k, _) in enumerate(self.items):
            if k == key:
                self.items.pop(i)
                break
        self.items.append((key, value))
        if len(self.items) > self.capacity:
            self.items.pop(0)


def _tests():
    # 1. 手挑的情況
    c = LRUCache(2)
    c.put(1, 10)
    c.put(2, 20)
    assert c.get(1) == 10                       # 1 被用到了，現在 2 是最久沒用的
    c.put(3, 30)                                # 超過容量：丟掉 2
    assert c.get(2) == -1
    c.put(1, 11)                                # 更新已經存在的鍵
    c.put(4, 40)                                # 丟掉 3（1 剛剛被更新過）
    assert c.get(3) == -1
    assert c.get(1) == 11 and c.get(4) == 40

    c = LRUCache(1)
    c.put(5, 50)
    c.put(6, 60)
    assert c.get(5) == -1 and c.get(6) == 60

    # 2. 隨機測試：和很慢但很直接的對照組比對
    rng = random.Random(146)
    for _ in range(300):
        cap = rng.randint(1, 4)
        fast, slow = LRUCache(cap), _SlowLRU(cap)
        for _ in range(rng.randint(0, 80)):
            key = rng.randint(0, 6)
            if rng.random() < 0.5:
                assert fast.get(key) == slow.get(key)
            else:
                value = rng.randint(0, 99)
                fast.put(key, value)
                slow.put(key, value)

    # 3. 大量操作也很快
    c = LRUCache(1000)
    for i in range(200000):
        c.put(i % 3000, i)
        c.get((i * 7) % 3000)
    assert len(c.where) == 1000

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
