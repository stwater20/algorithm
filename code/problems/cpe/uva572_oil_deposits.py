"""
UVa 572 - Oil Deposits
題目連結：https://onlinejudge.org/external/5/572.pdf
用到的演算法：圖的搜尋（DFS，用自己的堆疊）、連通分量
網站教學：https://algorithm.sectools.tw/graph/elementary/

題目在問什麼（用我們自己的話）：
    一塊長方形的土地被切成 m × n 格，每一格不是有油（@）就是沒有油（*）。
    有油的格子只要上下左右或斜對角相鄰，就算是同一個油田。問一共有幾個油田。
    輸入有很多組，讀到 m = 0 時結束。

解題想法：
    把每個有油的格子當成圖上的點，八個方向相鄰的兩個油格之間有一條邊，
    問的就是這張無向圖有幾個連通分量。做法和網站上 DFS 的主迴圈一樣：
    依序掃過每一格，碰到還沒去過的油格，就從它出發把整個油田走完並全部標記起來，計數加一。
    之後再掃到同一個油田的其他格子時，它們都已經標記過，不會重複計算。
    格子最多一萬格，整片都是油時遞迴會太深，所以用自己的堆疊做 DFS。

時間複雜度：每組 O(m × n)，每一格最多被放進堆疊一次、檢查八個方向；空間複雜度：O(m × n)。
"""
import sys

# 八個方向：上下左右加上四個斜角
DIRECTIONS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def count_deposits(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen = [[False] * cols for _ in range(rows)]
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "@" or seen[r][c]:
                continue
            count += 1                          # 發現一個新的油田
            seen[r][c] = True
            stack = [(r, c)]
            while stack:                        # 把整個油田走完
                y, x = stack.pop()
                for dy, dx in DIRECTIONS:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == "@" and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((ny, nx))
    return count


def main():
    data = sys.stdin.read().split()
    pos = 0
    out = []
    while pos + 1 < len(data):
        m, n = int(data[pos]), int(data[pos + 1])
        pos += 2
        if m == 0:                              # m = 0 代表輸入結束
            break
        grid = data[pos:pos + m]                # 每一列沒有空白，剛好是一個「詞」
        pos += m
        out.append(str(count_deposits(grid)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
