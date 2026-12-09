"""
LeetCode 455. Assign Cookies
題目連結：https://leetcode.com/problems/assign-cookies/
用到的演算法：貪婪演算法（排序之後雙指標：每塊餅乾給「吃得飽、胃口又最小」的小孩）
網站教學：https://algorithm.sectools.tw/techniques/greedy/

題目在問什麼（用我們自己的話）：
    每個小孩有一個胃口值，每塊餅乾有一個大小；餅乾大小不小於胃口，那個小孩就會滿足。
    每個小孩最多拿一塊、每塊餅乾最多給一個小孩，最多能讓幾個小孩滿足？

解題想法：
    把胃口和餅乾都由小到大排好。從最小的餅乾開始看：
      - 如果它能滿足「目前胃口最小、還沒吃到的小孩」，就給他。
      - 如果連胃口最小的小孩都不夠，這塊餅乾給誰都沒用，直接跳過。
    為什麼這樣不會吃虧？假設某個最好的分法沒有把這塊小餅乾給胃口最小的小孩，
    我們可以把兩人手上的餅乾交換（或把小孩手上那塊換成這塊小的），滿足的人數不會變少，
    還把比較大的餅乾省下來留給胃口更大的人。這就是貪婪演算法常用的「交換論證」。

時間複雜度：O(n log n + m log m)（排序）；空間複雜度：O(n + m)（排序後的複本）
"""
from typing import List


class Solution:
    def findContentChildren(self, g: List[int], s: List[int]) -> int:
        greed = sorted(g)                   # 胃口由小到大
        cookies = sorted(s)                 # 餅乾由小到大
        child = 0                           # 目前胃口最小、還沒吃到的小孩
        for size in cookies:
            if child < len(greed) and size >= greed[child]:
                child += 1                  # 這塊餅乾剛好可以給他
            # 否則：連胃口最小的都不夠，這塊餅乾直接跳過
        return child


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(g: List[int], s: List[int]) -> int:
    """試遍每一種「第幾個小孩拿第幾塊餅乾（或不拿）」的分法，只適合很小的資料。"""
    def best(i, used):
        if i == len(g):
            return 0
        answer = best(i + 1, used)                  # 這個小孩不拿
        for j, size in enumerate(s):
            if not used >> j & 1 and size >= g[i]:
                answer = max(answer, 1 + best(i + 1, used | 1 << j))
        return answer
    return best(0, 0)


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.findContentChildren([], [3, 4]) == 0           # 沒有小孩
    assert sol.findContentChildren([2, 2], []) == 0           # 沒有餅乾
    assert sol.findContentChildren([5, 1, 3], [2, 4]) == 2    # 2 給胃口 1、4 給胃口 3
    assert sol.findContentChildren([4, 4, 4], [1, 2, 3]) == 0  # 餅乾都太小
    assert sol.findContentChildren([1, 1], [9, 9, 9]) == 2    # 餅乾比小孩多
    assert sol.findContentChildren([3, 6, 2, 8], [7, 1, 3, 2]) == 3

    # 2. 隨機測試：和暴力法比對
    import random
    rng = random.Random(455)
    for _ in range(400):
        g = [rng.randint(1, 8) for _ in range(rng.randint(0, 6))]
        s = [rng.randint(1, 8) for _ in range(rng.randint(0, 6))]
        assert sol.findContentChildren(g, s) == _brute_force(g, s), (g, s)

    # 3. 大資料
    assert sol.findContentChildren(list(range(1, 30001)), list(range(30000, 0, -1))) == 30000

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
