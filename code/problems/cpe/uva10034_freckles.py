"""
UVa 10034 - Freckles
題目連結：https://onlinejudge.org/external/100/10034.pdf
用到的演算法：最小生成樹（稠密圖上 O(V²) 的 Prim）
網站教學：https://algorithm.sectools.tw/graph/minimum-spanning-trees/

題目在問什麼（用我們自己的話）：
    平面上有 n 個點（座標是實數）。要用直線把它們全部連成一體（可以經過別的點），
    每條線的長度就是兩點的直線距離，問線的總長度最少是多少，印到小數點後兩位。
    輸入一開始是測資的組數，每組之前有一個空行；輸出時，相鄰兩組答案之間也要空一行。

解題想法：
    任兩點之間都可以連線，所以這是一張完全圖，要找的就是它的最小生成樹。
    點最多一百個左右，邊大約五千條，用 Kruskal 也很快；不過完全圖用網站上 Prim 的陣列版本最自然：
    每個點記一個 key（目前接到樹上的最短距離），每一輪挑出 key 最小的樹外點接上去，
    再用它更新其他樹外點的 key。距離當場用 math.hypot 算，不必先把邊存起來。
    讀輸入時直接把整份檔案切成一個個「詞」，空行自然就被略過了。

時間複雜度：每組 O(n²)；空間複雜度：O(n)。
"""
import math
import sys


def prim_total(points):
    """回傳把 points 全部連起來的最短總長度（O(n²) 的 Prim）。"""
    n = len(points)
    key = [math.inf] * n                        # 接到樹上的最短距離
    in_tree = [False] * n
    total = 0.0
    if n:
        key[0] = 0.0
    for _ in range(n):
        u = -1
        for x in range(n):                      # 找出 key 最小的樹外點
            if not in_tree[x] and (u == -1 or key[x] < key[u]):
                u = x
        in_tree[u] = True
        total += key[u]
        ux, uy = points[u]
        for v in range(n):                      # 用 u 更新其他樹外點的 key
            if not in_tree[v]:
                d = math.hypot(ux - points[v][0], uy - points[v][1])
                if d < key[v]:
                    key[v] = d
    return total


def main():
    data = sys.stdin.read().split()
    if not data:
        return
    cases = int(data[0])
    pos = 1
    out = []
    for _ in range(cases):
        n = int(data[pos])
        pos += 1
        points = []
        for _ in range(n):
            points.append((float(data[pos]), float(data[pos + 1])))
            pos += 2
        out.append(f"{prim_total(points):.2f}")
    sys.stdout.write("\n\n".join(out) + "\n")    # 兩組答案之間空一行


if __name__ == "__main__":
    main()
