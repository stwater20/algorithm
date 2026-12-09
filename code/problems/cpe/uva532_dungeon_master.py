"""
UVa 532 - Dungeon Master
題目連結：https://onlinejudge.org/external/5/532.pdf
用到的演算法：立體（三維）的廣度優先搜尋（BFS）
網站教學：https://algorithm.sectools.tw/graph/bfs/

題目在問什麼（用我們自己的話）：
    有一座好幾層樓高的立體迷宮，每一格可能是空地、岩石、起點 S 或出口 E。
    每分鐘可以往東、西、南、北移動一格，或是往上、往下移動一層（岩石不能走），
    問從 S 走到 E 最少要幾分鐘；如果怎麼走都到不了，就說被困住了。

解題想法：
    這就是網站上迷宮 BFS 的立體版：每一格是圖上的一個點，相鄰的兩個空格之間有一條邊，
    只是鄰居從平面上的 4 個方向，多了「往上一層、往下一層」，變成 6 個方向。
    每走一步都剛好花 1 分鐘，所以 BFS 第一次走到出口時記下的步數，一定就是最短的時間。
    如果佇列都空了還沒碰到出口，就代表出口被岩石擋住，怎麼走都到不了。

時間複雜度：O(L × R × C)。每一格最多進佇列一次、檢查 6 個方向；
    就算三個維度都是 30，也只有 27000 格，很快就能跑完。
"""
import sys
from collections import deque

# 6 個方向：(層, 列, 行) 的變化量，分別是上下兩層、南北、東西
DIRECTIONS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def bfs(dungeon, start, goal):
    """在立體迷宮 dungeon 裡從 start 做 BFS，回傳走到 goal 最少要幾分鐘；到不了就回傳 -1。"""
    levels, rows, cols = len(dungeon), len(dungeon[0]), len(dungeon[0][0])
    # dist[層][列][行] 記錄走到那一格要幾分鐘，-1 代表「還沒被發現」
    dist = [[[-1] * cols for _ in range(rows)] for _ in range(levels)]
    sl, sr, sc = start
    dist[sl][sr][sc] = 0
    queue = deque([start])
    while queue:
        l, r, c = queue.popleft()
        if (l, r, c) == goal:
            return dist[l][r][c]
        for dl, dr, dc in DIRECTIONS:
            nl, nr, nc = l + dl, r + dr, c + dc
            if (0 <= nl < levels and 0 <= nr < rows and 0 <= nc < cols
                    and dungeon[nl][nr][nc] != "#" and dist[nl][nr][nc] == -1):
                dist[nl][nr][nc] = dist[l][r][c] + 1
                queue.append((nl, nr, nc))
    return -1


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    out = []
    while pos + 2 < len(data):
        levels, rows, cols = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
        pos += 3
        if levels == 0 and rows == 0 and cols == 0:  # 讀到 0 0 0 代表輸入結束
            break
        # 每一列都沒有空白，所以一列剛好是一個「詞」；層與層之間的空行會自動被跳過
        dungeon = []
        start = goal = None
        for l in range(levels):
            level = []
            for r in range(rows):
                row = data[pos].decode()
                pos += 1
                if "S" in row:
                    start = (l, r, row.index("S"))
                if "E" in row:
                    goal = (l, r, row.index("E"))
                level.append(row)
            dungeon.append(level)
        minutes = bfs(dungeon, start, goal)
        if minutes >= 0:
            out.append(f"Escaped in {minutes} minute(s).")
        else:
            out.append("Trapped!")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
