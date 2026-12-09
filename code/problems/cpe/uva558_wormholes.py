"""
UVa 558 - Wormholes
題目連結：https://onlinejudge.org/external/5/558.pdf
用到的演算法：Bellman–Ford 偵測負環
網站教學：https://algorithm.sectools.tw/graph/shortest-paths/

題目在問什麼（用我們自己的話）：
    宇宙裡有 n 個星系（編號 0 到 n - 1，地球所在的是 0）和 m 個單向的蟲洞。
    穿過一個蟲洞會讓時間前進 t 年，t 可以是負的，也就是回到過去。
    問：從地球出發，能不能找到一種繞圈的走法，每繞一圈時間就往回倒一些，想回到多久以前都可以？
    做得到就印出 possible，否則印出 not possible。

解題想法：
    把星系當成點、蟲洞當成有向邊、t 當成邊長。「繞一圈時間就倒退」就是一個總長度是負的環（負環）。
    從地球跑 Bellman–Ford：先把每條邊鬆弛 n - 1 輪，之後再檢查一次，
    如果還有邊可以讓距離變小，就代表從地球走得到一個負環。
    某一輪什麼都沒變的話，之後也不會再變了，可以提早結束（這時一定沒有負環）。
    只看從地球走得到的部分：走不到的星系距離是無限大，無限大加上任何數還是無限大，不會被誤判。

時間複雜度：O(n · m)。n ≤ 1000、m ≤ 2000，最壞大約兩百萬次鬆弛。
"""
import sys

INF = float("inf")


def has_negative_cycle(n, edges, source):
    """從 source 跑 Bellman–Ford；source 走得到負環時回傳 True。"""
    d = [INF] * n
    d[source] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]:          # 鬆弛：經過 u 走到 v 比較早到
                d[v] = d[u] + w
                changed = True
        if not changed:
            return False                 # 已經穩定了，不可能有負環
    for u, v, w in edges:                # 最後再檢查一次
        if d[u] + w < d[v]:
            return True
    return False


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    cases = int(data[0])
    pos = 1
    out = []
    for _ in range(cases):
        n, m = int(data[pos]), int(data[pos + 1])
        pos += 2
        edges = []
        for _ in range(m):
            u, v, t = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
            pos += 3
            edges.append((u, v, t))
        out.append("possible" if has_negative_cycle(n, edges, 0) else "not possible")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
