"""
UVa 10080 - Gopher II
題目連結：https://onlinejudge.org/external/100/10080.pdf
用到的演算法：二分圖最大匹配（增廣路徑）
網站教學：https://algorithm.sectools.tw/graph/bipartite-matching/

題目在問什麼（用我們自己的話）：
    草地上有 n 隻地鼠和 m 個洞，每隻地鼠和每個洞都有自己的座標。老鷹再過 s 秒就會來，
    地鼠的速度是 v，所以一隻地鼠只能躲進距離不超過 s × v 的洞；而且每個洞只躲得下一隻地鼠。
    請算出最少會有幾隻地鼠來不及躲起來。輸入有好幾組，一直讀到檔案結束。

解題想法：
    「哪隻地鼠跑得到哪個洞」正好是一張二分圖：左邊是地鼠、右邊是洞，跑得到就連一條邊。
    每個洞只能躲一隻、每隻地鼠只躲一個洞，所以能躲起來的地鼠數量，就是這張圖的最大匹配。
    答案是「地鼠總數 − 最大匹配」。
    最大匹配用增廣路徑來找：輪流替每隻地鼠找一個洞；如果想去的洞已經有地鼠了，
    就問問那隻地鼠能不能換到別的洞（遞迴），能換的話就沿路調整，配對數加一。
    比較距離時用平方，避免開根號；座標是小數，所以多留一點點誤差範圍。

時間複雜度：O(n · n · m)，n、m 都不超過 100，非常快。
"""
import sys


def max_matching(n_left, n_right, adj):
    """adj[u] 是地鼠 u 跑得到的洞。回傳最大匹配的大小。"""
    match_right = [-1] * n_right  # match_right[h]：躲在洞 h 的地鼠

    def try_augment(u, seen):
        for h in adj[u]:
            if seen[h]:
                continue
            seen[h] = True
            if match_right[h] == -1 or try_augment(match_right[h], seen):
                match_right[h] = u  # 沿著增廣路徑翻轉：洞 h 改給地鼠 u
                return True
        return False

    return sum(1 for u in range(n_left) if try_augment(u, [False] * n_right))


def main():
    data = sys.stdin.read().split()
    pos = 0
    out = []
    while pos + 4 <= len(data):
        n, m = int(data[pos]), int(data[pos + 1])
        s, v = float(data[pos + 2]), float(data[pos + 3])
        pos += 4
        gophers = [(float(data[pos + 2 * k]), float(data[pos + 2 * k + 1])) for k in range(n)]
        pos += 2 * n
        holes = [(float(data[pos + 2 * k]), float(data[pos + 2 * k + 1])) for k in range(m)]
        pos += 2 * m
        reach = (s * v) ** 2 + 1e-9  # 跑得到的最遠距離（平方），留一點誤差
        adj = [[h for h, (hx, hy) in enumerate(holes) if (gx - hx) ** 2 + (gy - hy) ** 2 <= reach]
               for gx, gy in gophers]
        out.append(str(n - max_matching(n, m, adj)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
