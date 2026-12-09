"""
LeetCode 1114. Print in Order
題目連結：https://leetcode.com/problems/print-in-order/
用到的演算法：fork-join 平行模型、計算 DAG 的先後關係（用 threading.Event 同步）
網站教學：https://algorithm.sectools.tw/topics/parallel-algorithms/

題目在問什麼（用我們自己的話）：
    有一個類別 Foo，它的三個方法 first、second、third 會分別在三個不同的執行緒裡被呼叫，
    而且哪一個執行緒先開始都有可能。每個方法會收到一個「印出東西」的函式。
    請保證不管執行緒怎麼排，印出來的順序永遠是 first、second、third。

解題想法：
    把三個方法想成計算 DAG 裡的三個節點，題目要的就是兩條邊：first → second → third。
    一條邊的意思是「後面的節點要等前面的做完才能開始」，用 threading.Event 剛好可以做出來：
    前面的節點做完時呼叫 set()，像是舉起一面旗子；後面的節點開始前呼叫 wait()，旗子沒舉起來就一直等。
    Event 一旦 set() 就會一直保持舉起的狀態，所以就算 first 比 second 早很多就做完，second 之後呼叫 wait() 也會立刻通過，
    不會錯過訊號。整個過程沒有任何「忙著反覆檢查」的迴圈，等待的執行緒會安靜地睡著。

時間複雜度：每個方法都是 O(1)（不算等待別人的時間）；空間複雜度：O(1)
"""
import threading
from typing import Callable


class Foo:
    def __init__(self):
        self.first_done = threading.Event()     # 舉起來代表 first 已經印完
        self.second_done = threading.Event()    # 舉起來代表 second 已經印完

    def first(self, printFirst: "Callable[[], None]") -> None:
        printFirst()
        self.first_done.set()                   # 邊 first → second

    def second(self, printSecond: "Callable[[], None]") -> None:
        self.first_done.wait()                  # 等 first 做完
        printSecond()
        self.second_done.set()                  # 邊 second → third

    def third(self, printThird: "Callable[[], None]") -> None:
        self.second_done.wait()                 # 等 second 做完
        printThird()


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import itertools
import random
import time


def _run_once(start_order, delays):
    """依照 start_order 啟動三個執行緒（各自先睡一小段時間），回傳實際印出的順序。"""
    foo = Foo()
    out = []
    lock = threading.Lock()

    def make_printer(word):
        def printer():
            with lock:                          # 保護 out，避免測試程式本身出現競爭
                out.append(word)
        return printer

    def worker(name, delay):
        time.sleep(delay)
        getattr(foo, name)(make_printer(name))

    threads = [threading.Thread(target=worker, args=(name, d), daemon=True) for name, d in zip(start_order, delays)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=2)
    assert not any(t.is_alive() for t in threads), f"啟動順序 {start_order} 時有執行緒卡住了"
    return out


def _tests():
    # 1. 六種啟動順序，各自沒有延遲
    for order in itertools.permutations(["first", "second", "third"]):
        assert _run_once(order, [0, 0, 0]) == ["first", "second", "third"], order

    # 2. 故意讓後面的方法先開始：third 最早、first 最晚
    assert _run_once(["third", "second", "first"], [0, 0.005, 0.01]) == ["first", "second", "third"]

    # 3. first 很早就做完，second 很晚才來：Event 會一直保持 set 的狀態
    assert _run_once(["first", "third", "second"], [0, 0.001, 0.02]) == ["first", "second", "third"]

    # 4. 隨機測試：隨機的啟動順序與延遲
    rng = random.Random(1114)
    for _ in range(300):
        order = rng.sample(["first", "second", "third"], 3)
        delays = [rng.random() / 1000 for _ in range(3)]
        assert _run_once(order, delays) == ["first", "second", "third"], (order, delays)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
