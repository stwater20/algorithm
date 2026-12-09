"""
UVa 11462 - Age Sort
題目連結：https://onlinejudge.org/external/114/11462.pdf
用到的演算法：計數排序（數字的範圍很小，只要數每個值出現幾次）
網站教學：https://algorithm.sectools.tw/sorting/linear-time-sorting/

題目在問什麼（用我們自己的話）：
    有好幾組資料，每組先給人數 n，接著是 n 個人的年齡（都是 1 到 99 之間的整數）。
    請把每一組的年齡由小到大印在同一行，數字之間只隔一個空白。n = 0 代表輸入結束。
    一組最多會有大約兩百萬個年齡，資料量很大，讀和寫都要有效率。

解題想法：
    年齡只有 99 種可能，這正是計數排序最擅長的情況：不需要比較，只要準備 100 個格子，
    數一數每個年齡出現幾次，再從 1 歲到 99 歲依序「照次數印出來」就排好了，時間是 O(n + 99)。
    兩百萬個數字時，瓶頸其實在輸入輸出，所以這裡一次讀進全部的資料（sys.stdin.buffer），
    數次數時直接用 Counter 數原始的位元組字串，最後再換成整數放進對應的格子，
    輸出時把每個年齡的字串重複「出現次數」那麼多次，一次寫出一整行。

時間複雜度：每組 O(n + k)，k = 99；空間複雜度：O(n)（一次讀進全部輸入、組出整行輸出）
"""
import sys
from collections import Counter

MAX_AGE = 99


def age_sort(tokens):
    """tokens 是一組年齡（位元組字串或整數皆可），回傳由小到大排好、用空白隔開的一行字串。"""
    counts = [0] * (MAX_AGE + 1)
    for token, times in Counter(tokens).items():
        counts[int(token)] += times        # 同一個年齡可能寫成不同字串（例如 07 和 7），所以用加的
    parts = []
    for age in range(1, MAX_AGE + 1):
        if counts[age]:
            parts.append(" ".join([str(age)] * counts[age]))
    return " ".join(parts)


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    out = []
    while pos < len(data):
        n = int(data[pos])
        pos += 1
        if n == 0:  # n = 0 代表輸入結束
            break
        out.append(age_sort(data[pos:pos + n]))
        pos += n
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
