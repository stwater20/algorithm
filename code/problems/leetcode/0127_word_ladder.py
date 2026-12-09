"""
LeetCode 127. Word Ladder
題目連結：https://leetcode.com/problems/word-ladder/
用到的演算法：廣度優先搜尋（BFS）
網站教學：https://algorithm.sectools.tw/graph/bfs/

題目在問什麼（用我們自己的話）：
    從 beginWord 開始，每次只能改掉一個字母，而且每次改出來的字（包含最後的 endWord）都必須在 wordList 裡。
    最少要經過幾個字（頭尾都算）才能變成 endWord？做不到就回傳 0。

解題想法：
    把每個單字想成圖上的一個點，只差一個字母的兩個字之間連一條邊，問題就變成「在圖上找最短路徑」。
    每改一次字母都算一步、代價都一樣，所以用 BFS：先處理一步能到的字，再處理兩步能到的字……
    找鄰居時不必和每一個字比對：把每個位置輪流換成 a 到 z，再查查看換出來的字在不在集合裡就好。
    第一次從佇列取出 endWord 時，記下的字數就是答案；佇列空了都還沒遇到，就代表做不到。

時間複雜度：O(N × L² × 26)，N 是單字數、L 是單字長度；空間複雜度：O(N × L)
"""
from collections import deque
from typing import List


class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        words = set(wordList)               # 放進集合，查詢「在不在裡面」會很快
        if endWord not in words:
            return 0

        letters = "abcdefghijklmnopqrstuvwxyz"
        # count[w]：從 beginWord 變到 w 的最短序列一共有幾個字；有記錄就代表「已發現」
        count = {beginWord: 1}
        queue = deque([beginWord])
        while queue:
            word = queue.popleft()
            if word == endWord:
                return count[word]
            for i in range(len(word)):
                for ch in letters:
                    if ch == word[i]:
                        continue
                    nxt = word[:i] + ch + word[i + 1:]  # 只把第 i 個字母換掉
                    if nxt in words and nxt not in count:
                        count[nxt] = count[word] + 1    # 放進佇列的當下就記錄，也等於標記為已發現
                        queue.append(nxt)
        return 0


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
import itertools
import random


def _brute_force(begin_word: str, end_word: str, word_list: List[str]) -> int:
    """不用 BFS 的慢方法：先兩兩比對、建出整張圖，再用 Floyd-Warshall 算出所有點之間的最短距離。"""
    if end_word not in word_list:
        return 0
    nodes = sorted(set(word_list) | {begin_word})
    index = {w: i for i, w in enumerate(nodes)}
    n = len(nodes)
    INF = float("inf")
    dist = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for a in nodes:
        for b in nodes:
            if len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1:
                dist[index[a]][index[b]] = 1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    steps = dist[index[begin_word]][index[end_word]]
    return steps + 1 if steps != INF else 0


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    # cold → cord → card → ward → warm：四個字母都不一樣，至少要改 4 次，所以是 5 個字
    words = ["cord", "card", "ward", "warm", "worm", "word"]
    assert sol.ladderLength("cold", "warm", words) == 5
    assert sol.ladderLength("cold", "warm", ["cord", "card", "ward"]) == 0  # endWord 不在清單裡
    assert sol.ladderLength("aaa", "bbb", ["bbb"]) == 0                     # 差太多，中間沒有橋樑
    assert sol.ladderLength("ab", "ac", ["ac"]) == 2                        # 一步就到
    assert sol.ladderLength("a", "c", ["a", "b", "c"]) == 2                 # 單一字母的字
    assert sol.ladderLength("mat", "cup", ["map", "cap", "cup", "mat"]) == 4  # beginWord 也在清單裡
    assert sol.ladderLength("mat", "cup", ["map", "cup"]) == 0              # 少了中間的 cap

    # 2. 隨機測試：字母只用 a、b、c，讓單字之間比較容易相連
    rng = random.Random(127)
    for _ in range(300):
        length = rng.randint(1, 3)
        all_words = ["".join(p) for p in itertools.product("abc", repeat=length)]
        word_list = rng.sample(all_words, rng.randint(0, min(10, len(all_words))))
        begin_word, end_word = rng.sample(all_words, 2)     # 兩個不一樣的字
        if word_list and rng.random() < 0.5:
            end_word = rng.choice(word_list)                # 一半的機率讓 endWord 在清單裡
            if end_word == begin_word:
                continue
        expected = _brute_force(begin_word, end_word, word_list)
        assert sol.ladderLength(begin_word, end_word, word_list) == expected, \
            (begin_word, end_word, word_list)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
