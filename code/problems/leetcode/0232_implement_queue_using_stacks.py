"""
LeetCode 232. Implement Queue using Stacks
題目連結：https://leetcode.com/problems/implement-queue-using-stacks/
用到的演算法：用兩個堆疊做出佇列（攤銷分析）
網站教學：https://algorithm.sectools.tw/data-structures/elementary/

題目在問什麼（用我們自己的話）：
    只准使用堆疊的基本動作（放到最上面、看最上面、拿走最上面、問是不是空的），
    做出一個先進先出的佇列，要支援 push（排到最後面）、pop（拿出最前面）、peek（看最前面）、empty。

解題想法：
    準備兩個堆疊：inbox 負責收新來的元素，outbox 負責出貨。
    push 一律放進 inbox。要拿最前面的元素時，如果 outbox 是空的，
    就把 inbox 的元素一個一個拿出來、放進 outbox——這樣一倒，順序剛好反過來，
    最早進來的元素就跑到 outbox 的最上面了。outbox 不是空的時候，最上面的就是答案，不需要倒。
    每個元素一生中最多只會被「放進 inbox、搬到 outbox、從 outbox 拿走」各一次，
    所以雖然偶爾某一次 pop 要搬很多個，平均下來每個操作仍然是 O(1)。

時間複雜度：每個操作攤銷 O(1)（單次最壞 O(n)）；空間複雜度：O(n)。
"""
import random
from collections import deque


class MyQueue:
    def __init__(self):
        self.inbox = []         # 新來的元素放這裡（最上面是最新的）
        self.outbox = []        # 準備出去的元素（最上面是最舊的）

    def push(self, x: int) -> None:
        self.inbox.append(x)

    def _refill(self) -> None:
        """outbox 空了才把 inbox 整個倒過來；不空的時候千萬不要倒，否則順序會亂掉。"""
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())

    def pop(self) -> int:
        self._refill()
        return self.outbox.pop()

    def peek(self) -> int:
        self._refill()
        return self.outbox[-1]

    def empty(self) -> bool:
        return not self.inbox and not self.outbox


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
class _CountingQueue(MyQueue):
    """多數一數：每個元素總共被搬了幾次。"""

    def __init__(self):
        super().__init__()
        self.moves = 0

    def _refill(self) -> None:
        if not self.outbox:
            self.moves += len(self.inbox)
        super()._refill()


def _tests():
    # 1. 手挑的情況
    q = MyQueue()
    assert q.empty() is True
    q.push(1)
    q.push(2)
    assert q.peek() == 1
    assert q.pop() == 1
    q.push(3)                                   # outbox 裡還有 2，新來的 3 要排在它後面
    assert q.pop() == 2
    assert q.peek() == 3
    assert q.empty() is False
    assert q.pop() == 3
    assert q.empty() is True

    # 2. 隨機測試：和 Python 的 deque 比對（只在佇列不是空的時候 pop、peek，和題目的保證一樣）
    rng = random.Random(232)
    for _ in range(300):
        q, ref = MyQueue(), deque()
        for _ in range(rng.randint(0, 60)):
            op = rng.choice(["push", "push", "pop", "peek", "empty"])
            if op == "push":
                x = rng.randint(1, 9)
                q.push(x)
                ref.append(x)
            elif op == "empty":
                assert q.empty() == (not ref)
            elif ref:
                assert (q.pop() == ref.popleft()) if op == "pop" else (q.peek() == ref[0])

    # 3. 攤銷：放進 n 個、全部拿出來，總共只搬了 n 次
    q = _CountingQueue()
    n = 100000
    for i in range(n):
        q.push(i)
        if i % 3 == 0:
            q.pop()
    while not q.empty():
        q.pop()
    assert q.moves <= n

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
