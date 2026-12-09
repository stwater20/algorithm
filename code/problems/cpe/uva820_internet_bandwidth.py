"""
UVa 820 - Internet Bandwidth
題目連結：https://onlinejudge.org/external/8/820.pdf
用到的演算法：最大流（Edmonds–Karp：在殘餘網路上用 BFS 找增廣路徑）
網站教學：https://algorithm.sectools.tw/graph/maximum-flow/

題目在問什麼（用我們自己的話）：
    網路上有 n 台電腦（編號 1 到 n），電腦之間有一些雙向的線路，每條線路有自己的頻寬上限；
    同一對電腦之間可能接了好幾條線路。資料可以拆成好幾份、走不同的路線同時傳送。
    請算出從電腦 s 到電腦 t，最多能同時傳多少資料。有好幾組網路，讀到 n = 0 時結束。

解題想法：
    「最多能同時送多少」正是最大流。每條雙向線路，就看成兩條方向相反、容量都是頻寬的有向邊。
    你可能會擔心：這樣兩個方向加起來會不會用超過頻寬？不會，如果兩個方向都有資料在跑，
    把它們互相抵消掉，結果一樣合法、總量也不變，所以最大流量和原本的問題相同。
    同一對電腦之間的多條線路，容量直接加起來就好；我們用 n × n 的容量表，加總時自然處理掉了。
    接著就是 Edmonds–Karp：每一輪在殘餘網路上用 BFS 找一條經過最少條邊的增廣路徑，
    沿著它送出瓶頸那麼多的流量，直到 s 再也走不到 t 為止。

時間複雜度：每一輪 BFS 在容量表上是 O(n²)，最多 O(n · m) 輪（m 是線路數）；n ≤ 100，實際上很快就結束。
"""
import sys
from collections import deque


def max_bandwidth(n, s, t, cap):
    """cap[u][v] 是 u 到 v 還能送多少（會被直接修改）。回傳從 s 到 t 的最大流量。"""
    total = 0
    while True:
        parent = [-1] * (n + 1)
        parent[s] = s
        queue = deque([s])
        while queue and parent[t] == -1:
            u = queue.popleft()
            row = cap[u]
            for v in range(1, n + 1):
                if row[v] > 0 and parent[v] == -1:
                    parent[v] = u
                    queue.append(v)
        if parent[t] == -1:
            return total  # 殘餘網路裡走不到 t：已經是最大流了
        b, v = float("inf"), t
        while v != s:  # 往回走一趟，找出瓶頸
            b = min(b, cap[parent[v]][v])
            v = parent[v]
        v = t
        while v != s:  # 再走一趟：順方向用掉 b，逆方向多出 b 可以退回
            u = parent[v]
            cap[u][v] -= b
            cap[v][u] += b
            v = u
        total += b


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    case_no = 0
    out = []
    while pos < len(data):
        n = int(data[pos])
        pos += 1
        if n == 0:
            break
        s, t, c = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
        pos += 3
        cap = [[0] * (n + 1) for _ in range(n + 1)]
        for _ in range(c):
            u, v, w = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
            pos += 3
            cap[u][v] += w  # 雙向線路：兩個方向都能送 w
            cap[v][u] += w
        case_no += 1
        out.append(f"Network {case_no}")
        out.append(f"The bandwidth is {max_bandwidth(n, s, t, cap)}.")
        out.append("")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
