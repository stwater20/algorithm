"""
UVa 10986 - Sending email
題目連結：https://onlinejudge.org/external/109/10986.pdf
用到的演算法：Dijkstra 最短路徑演算法（用 heapq 當作優先佇列）
網站教學：https://algorithm.sectools.tw/graph/dijkstra/

題目在問什麼（用我們自己的話）：
    有 n 台伺服器和 m 條雙向的網路線，每條線都有自己的延遲時間。
    請算出從伺服器 S 傳訊息到伺服器 T 的最小總延遲；如果根本連不過去，就印出 unreachable。

解題想法：
    把伺服器當成點、網路線當成有長度的邊，延遲都不是負數，正好可以用 Dijkstra。
    我們用 heapq 當作優先佇列，每次取出「目前已知距離最小」的伺服器，這時它的距離就確定了；
    接著用它去鬆弛（relax）每一條連出去的線：如果經過它走到鄰居比較近，就更新鄰居的距離。
    同一台伺服器可能被放進佇列好幾次，取出時如果發現這筆記錄已經過時，跳過就好。
    兩台伺服器之間有好幾條線也沒關係，鬆弛的時候自然會留下最短的那一條；
    而終點 T 一被取出，答案就確定了，可以提早結束。

時間複雜度：O((n + m) log n)。n ≤ 20000、m ≤ 50000，大約是幾十萬次堆積操作，一下子就完成了。
"""
import heapq
import sys

INF = float("inf")


def dijkstra(graph, source, target):
    """在 graph（鄰接串列）上從 source 出發，回傳走到 target 的最短距離；到不了就回傳 None。"""
    dist = [INF] * len(graph)
    dist[source] = 0
    heap = [(0, source)]  # (目前的距離, 伺服器編號)，heapq 每次會先取出距離最小的那一筆
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue  # 過時的記錄：u 早就用更短的距離處理過了
        if u == target:
            return d  # 終點被取出時，它的距離已經確定，可以提早結束
        for v, w in graph[u]:
            if d + w < dist[v]:  # 鬆弛：經過 u 走到 v 比目前知道的路更近
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return None


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    cases = int(data[0])
    pos = 1
    out = []
    for case_no in range(1, cases + 1):
        n, m, s, t = (int(x) for x in data[pos:pos + 4])
        pos += 4
        graph = [[] for _ in range(n)]  # graph[u] 裡放著 (鄰居, 延遲)
        for _ in range(m):
            u, v, w = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
            pos += 3
            graph[u].append((v, w))  # 網路線是雙向的，兩邊都要記
            graph[v].append((u, w))
        d = dijkstra(graph, s, t)
        answer = "unreachable" if d is None else str(d)
        out.append(f"Case #{case_no}: {answer}")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
