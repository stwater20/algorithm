"""
LeetCode 943. Find the Shortest Superstring
題目連結：https://leetcode.com/problems/find-the-shortest-superstring/
用到的演算法：位元遮罩動態規劃（類似旅行推銷員的 Held–Karp）；貪婪合併是常用的近似演算法
網站教學：https://algorithm.sectools.tw/topics/approximation/

題目在問什麼（用我們自己的話）：
    給十幾個字串（彼此都不是對方的子字串），找出一個最短的字串，讓每個給定的字串都出現在它裡面。
    答案不只一個時，回傳任何一個都可以。

解題想法：
    把字串排成一個順序 w1, w2, ……，相鄰的兩個盡量重疊，接起來就是一個超字串；
    問題於是變成「挑一個順序，讓總共省下的重疊最多」，這其實就是一個旅行推銷員問題，
    一般情況下是 NP 困難的。好在字串最多十幾個，可以用 2ⁿ 的動態規劃精確求解：
      1. 先算 overlap[i][j]：字串 i 的結尾和字串 j 的開頭最多能重疊幾個字元。
      2. dp[mask][last]：用過 mask 這些字串、最後一個是 last 時，超字串最短的長度。
         接上下一個字串 nxt，只要多出 len(words[nxt]) - overlap[last][nxt] 個字元。
      3. 用 parent 記下每個狀態是從哪個 last 來的，最後沿著它走回去，拼出字串。
    小提醒（近似演算法）：字串很多時，2ⁿ 撐不住。常見的做法是「貪婪合併」：
    每次把重疊最多的兩個字串合併成一個，重複到只剩一個。已經證明它的長度不會超過最佳的 3.5 倍，
    而大家猜測其實不會超過 2 倍；實務上通常非常接近最佳。下面的 _greedy 就是這個方法。

時間複雜度：O(n² · 2ⁿ + n² · L²)（L 是字串長度，用來算重疊）；空間複雜度：O(n · 2ⁿ)
"""
import itertools
import random
from typing import List


class Solution:
    def shortestSuperstring(self, words: List[str]) -> str:
        n = len(words)
        # 1. 兩兩之間的重疊長度（彼此不是子字串，所以重疊一定比兩個字串都短）
        overlap = [[0] * n for _ in range(n)]
        for i, a in enumerate(words):
            for j, b in enumerate(words):
                if i == j:
                    continue
                for k in range(min(len(a), len(b)) - 1, 0, -1):
                    if a.endswith(b[:k]):
                        overlap[i][j] = k
                        break

        # 2. dp[mask][last]：用過 mask、最後一個是 last 的最短長度
        INF = float("inf")
        full = (1 << n) - 1
        dp = [[INF] * n for _ in range(1 << n)]
        parent = [[-1] * n for _ in range(1 << n)]
        for i in range(n):
            dp[1 << i][i] = len(words[i])
        for mask in range(1, 1 << n):
            for last in range(n):
                cur = dp[mask][last]
                if cur == INF:
                    continue
                for nxt in range(n):
                    if mask >> nxt & 1:
                        continue            # nxt 已經用過了
                    cand = cur + len(words[nxt]) - overlap[last][nxt]
                    new_mask = mask | (1 << nxt)
                    if cand < dp[new_mask][nxt]:
                        dp[new_mask][nxt] = cand
                        parent[new_mask][nxt] = last

        # 3. 從最好的結尾沿著 parent 走回去，得到拼接的順序
        last = min(range(n), key=lambda i: dp[full][i])
        order, mask = [], full
        while last != -1:
            order.append(last)
            mask, last = mask ^ (1 << last), parent[mask][last]
        order.reverse()
        result = words[order[0]]
        for a, b in zip(order, order[1:]):
            result += words[b][overlap[a][b]:]   # 只接上沒有重疊的那一段
        return result


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _merge_in_order(words: List[str]) -> str:
    result = words[0]
    for w in words[1:]:
        k = next(k for k in range(min(len(result), len(w)), -1, -1) if result.endswith(w[:k]))
        result += w[k:]
    return result


def _brute_force_length(words: List[str]) -> int:
    """試遍所有順序，回傳最短超字串的長度。"""
    return min(len(_merge_in_order(list(p))) for p in itertools.permutations(words))


def _greedy(words: List[str]) -> str:
    """近似演算法：每次合併重疊最多的兩個字串。"""
    words = list(words)
    while len(words) > 1:
        best = None
        for i, a in enumerate(words):
            for j, b in enumerate(words):
                if i != j:
                    k = next(k for k in range(min(len(a), len(b)), -1, -1) if a.endswith(b[:k]))
                    if best is None or k > best[0]:
                        best = (k, i, j)
        k, i, j = best
        merged = words[i] + words[j][k:]
        words = [w for t, w in enumerate(words) if t not in (i, j)] + [merged]
    return words[0]


def _random_words(rng: random.Random) -> List[str]:
    while True:
        words = list({"".join(rng.choice("abc") for _ in range(rng.randint(2, 6))) for _ in range(rng.randint(1, 6))})
        if not any(a != b and a in b for a in words for b in words):
            return words


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    assert sol.shortestSuperstring(["solo"]) == "solo"                      # 只有一個字串
    assert sol.shortestSuperstring(["cat", "atom", "tomb"]) == "catomb"      # 一路重疊下去
    assert len(sol.shortestSuperstring(["ab", "cd", "ef"])) == 6             # 完全沒有重疊
    ans = sol.shortestSuperstring(["ab", "bc", "ca"])
    assert len(ans) == 4 and all(w in ans for w in ["ab", "bc", "ca"])     # 例如 abca
    ans = sol.shortestSuperstring(["tomb", "cat", "atom"])                  # 順序打亂也一樣
    assert ans == "catomb"

    # 2. 隨機測試：每個字串都要在答案裡，而且長度和暴力法一樣短
    rng = random.Random(943)
    worst = 1.0
    for _ in range(300):
        words = _random_words(rng)
        ans = sol.shortestSuperstring(words)
        assert all(w in ans for w in words), (words, ans)
        assert len(ans) == _brute_force_length(words), (words, ans)
        g = _greedy(words)
        assert all(w in g for w in words)
        worst = max(worst, len(g) / len(ans))

    # 3. 字串最多時（12 個、每個 20 字元）也要在一兩秒內完成
    words = []
    while len(words) < 12:
        w = "".join(rng.choice("ab") for _ in range(20))
        if all(w not in x and x not in w for x in words):
            words.append(w)
    ans = sol.shortestSuperstring(words)
    assert all(w in ans for w in words)
    assert len(ans) <= len(_greedy(words))

    print(f"全部測試通過 ✓（貪婪近似在隨機測資裡最差是最佳的 {worst:.2f} 倍）")


if __name__ == "__main__":
    _tests()
