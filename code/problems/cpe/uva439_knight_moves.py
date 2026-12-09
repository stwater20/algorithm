"""
UVa 439 - Knight Moves
題目連結：https://onlinejudge.org/external/4/439.pdf
用到的演算法：廣度優先搜尋（BFS），在 8 × 8 的棋盤上找最少步數
網站教學：https://algorithm.sectools.tw/graph/bfs/

題目在問什麼（用我們自己的話）：
    西洋棋的騎士每一步走「日」字：往一個方向走兩格，再往旁邊走一格。
    給你起點和終點兩個格子（像 b1、c3 這樣的寫法），問騎士最少要走幾步才能到達終點。

解題想法：
    把棋盤上的 64 個格子看成圖上的點，騎士一步能跳到的兩個格子之間連一條邊，
    問題就變成「在每條邊都一樣長的圖上找最短路徑」，這正是 BFS 的拿手好戲。
    BFS 從起點出發，像水波一樣一圈一圈往外擴散：先找到所有 1 步能到的格子，
    再找到所有 2 步能到的格子……所以每個格子第一次被發現時記下的步數，一定就是最少步數。
    同一個起點可能被問好幾次，所以我們把每個起點的距離表存起來，下次直接查表。

時間複雜度：一次 BFS 只有 64 個格子、每格最多試 8 個方向，大約 500 個動作；
    最多也只會對 64 個不同的起點各做一次，之後每個詢問都是直接查表，非常快。
"""
import sys
from collections import deque

# 騎士一步可以跳的 8 種方向：(往右幾格, 往上幾格)
KNIGHT_JUMPS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]


def parse_square(square):
    """把像 "e2" 這樣的格子名稱換成座標 (4, 1)，行和列都從 0 開始數。"""
    return ord(square[0]) - ord("a"), int(square[1:]) - 1


def bfs(start):
    """從 start 出發做 BFS，回傳 8 × 8 的表格，記錄騎士走到每一格最少要幾步。"""
    dist = [[-1] * 8 for _ in range(8)]  # -1 代表「還沒被發現」
    x0, y0 = start
    dist[x0][y0] = 0
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in KNIGHT_JUMPS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < 8 and 0 <= ny < 8 and dist[nx][ny] == -1:
                # 放進佇列的當下就記下步數（也就是標記為已發現），保證每一格只進佇列一次
                dist[nx][ny] = dist[x][y] + 1
                queue.append((nx, ny))
    return dist


def main():
    data = sys.stdin.buffer.read().split()
    tables = {}  # 起點 -> 從這個起點出發的距離表，同一個起點只需要做一次 BFS
    out = []
    # 每兩個詞是一組：起點和終點
    for i in range(0, len(data) - 1, 2):
        a, b = data[i].decode(), data[i + 1].decode()
        start, goal = parse_square(a), parse_square(b)
        if start not in tables:
            tables[start] = bfs(start)
        moves = tables[start][goal[0]][goal[1]]
        out.append(f"To get from {a} to {b} takes {moves} knight moves.")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
