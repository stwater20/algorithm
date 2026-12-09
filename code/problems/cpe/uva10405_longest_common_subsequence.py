"""
UVa 10405 - Longest Common Subsequence
題目連結：https://onlinejudge.org/external/104/10405.pdf
用到的演算法：動態規劃（最長共同子序列，只保留表格的兩列）
網站教學：https://algorithm.sectools.tw/techniques/dynamic-programming/

題目在問什麼（用我們自己的話）：
    輸入由很多組組成，每一組是連續的兩行字串（每行最多 1000 個字元，可能含有空白，甚至是空行）。
    每一組請輸出這兩個字串的最長共同子序列有多長。子序列是「挑出一些字元、但不改變先後順序」得到的字串。

解題想法：
    c[i][j] 表示「第一個字串的前 i 個字」和「第二個字串的前 j 個字」的最長共同子序列長度。看最後一個字：
      - 一樣：把它們配成一對，c[i][j] = c[i-1][j-1] + 1。
      - 不一樣：至少有一個用不到，c[i][j] = max(c[i-1][j], c[i][j-1])。
    第 0 列、第 0 行都是 0。這題只要長度，不需要還原子序列本身，所以每一列只要保留上一列就夠了，
    記憶體從 1000 × 1000 降到 1000。
    讀輸入時要特別小心：字串裡可能有空白，所以不能用 split() 切；要一行一行讀，只去掉行尾的換行（包含 Windows 的 \r）。

時間複雜度：每組 O(m × n)，兩個字串都是 1000 字元時大約一百萬次運算；
    Python 每組大約需要零點幾秒（看電腦的速度）。空間複雜度：O(n)。
"""
import sys


def lcs_length(a, b):
    """回傳 a 和 b 的最長共同子序列長度，只用兩列表格。"""
    if len(b) > len(a):
        a, b = b, a                         # 讓 b 是比較短的那一個，每一列就短一點
    prev = [0] * (len(b) + 1)
    for ch in a:
        cur = [0]
        left = 0                            # cur[j - 1]
        for j, other in enumerate(b, 1):
            if ch == other:
                left = prev[j - 1] + 1      # 最後一個字配成一對
            elif prev[j] > left:
                left = prev[j]              # 來自上面那格
            cur.append(left)                # 否則維持左邊那格的值
        prev = cur
    return prev[-1]


def main():
    lines = sys.stdin.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()                         # 檔案最後的換行不算一行
    lines = [ln.rstrip("\r") for ln in lines]
    out = []
    for k in range(0, len(lines) - 1, 2):   # 兩行一組；最後落單的一行就忽略
        out.append(str(lcs_length(lines[k], lines[k + 1])))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
