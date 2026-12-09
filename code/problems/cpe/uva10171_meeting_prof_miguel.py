"""
UVa 10171 - Meeting Prof. Miguel...
題目連結：https://onlinejudge.org/external/101/10171.pdf
用到的演算法：Floyd–Warshall 全點對最短路徑（兩張圖各跑一次）
網站教學：https://algorithm.sectools.tw/graph/all-pairs-shortest-paths/

題目在問什麼（用我們自己的話）：
    城市用大寫英文字母表示。每條道路都標明了只有年輕人（Y）或只有中年人（M）能走，
    是單行道（U）還是雙向道（B），以及走完要花多少力氣。
    我是年輕人，教授是中年人，我們各自從某個城市出發，想約在同一個城市見面。
    請找出「兩個人花的力氣加起來」最少是多少，以及所有能做到這個最小值的城市（照字母順序）；
    如果找不到任何兩人都到得了的城市，就印出 You will never meet.

解題想法：
    兩個人能走的道路不一樣，所以其實是兩張圖：年輕人的圖和中年人的圖，城市最多 26 個。
    在兩張圖上各跑一次 Floyd–Warshall，就知道「我從任何城市到任何城市」和「教授從任何城市到任何城市」最少要花多少力氣。
    接著把每個城市 c 都試一次：我走到 c 的力氣 + 教授走到 c 的力氣，取最小值，再把所有達到最小值的城市列出來。
    小細節：每個城市到自己的距離是 0（就算有一條從自己連到自己的路也一樣）；兩人起點相同時，最少的力氣就是 0。
    同一對城市之間有好幾條路時，留下最省力的那一條。

時間複雜度：每筆測資 O(26³ + N)，N 是道路的數量。
"""
import sys

INF = float("inf")
LETTERS = 26


def floyd_warshall(d):
    """d 是 26 × 26 的鄰接矩陣，直接在上面算出每一對城市之間的最短距離。"""
    for k in range(LETTERS):             # 中繼點 k 一定要在最外層
        dk = d[k]
        for i in range(LETTERS):
            di, dik = d[i], d[i][k]
            if dik == INF:
                continue
            for j in range(LETTERS):
                if dik + dk[j] < di[j]:
                    di[j] = dik + dk[j]


def main():
    tokens = sys.stdin.read().split()
    pos = 0
    out = []
    while pos < len(tokens):
        roads = int(tokens[pos])
        pos += 1
        if roads == 0:
            break
        young = [[0 if i == j else INF for j in range(LETTERS)] for i in range(LETTERS)]
        old = [[0 if i == j else INF for j in range(LETTERS)] for i in range(LETTERS)]
        for _ in range(roads):
            age, kind, a, b, cost = tokens[pos:pos + 5]
            pos += 5
            d = young if age == "Y" else old
            u, v, c = ord(a) - ord("A"), ord(b) - ord("A"), int(cost)
            d[u][v] = min(d[u][v], c)
            if kind == "B":              # 雙向道：反方向也能走
                d[v][u] = min(d[v][u], c)
        me, prof = ord(tokens[pos]) - ord("A"), ord(tokens[pos + 1]) - ord("A")
        pos += 2
        floyd_warshall(young)
        floyd_warshall(old)
        total = [young[me][c] + old[prof][c] for c in range(LETTERS)]
        best = min(total)
        if best == INF:
            out.append("You will never meet.")
        else:
            places = [chr(ord("A") + c) for c in range(LETTERS) if total[c] == best]
            out.append(f"{best} " + " ".join(places))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
