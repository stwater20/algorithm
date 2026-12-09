"""
UVa 10608 - Friends
題目連結：https://onlinejudge.org/external/106/10608.pdf
用到的演算法：不相交集合（Union-Find，依照大小合併 + 路徑壓縮），順便記錄每一組有幾個人
網站教學：https://algorithm.sectools.tw/advanced-ds/disjoint-sets/

題目在問什麼（用我們自己的話）：
    鎮上有 N 位居民（編號 1 到 N），以及 M 組「這兩個人是朋友」的關係。朋友的朋友也算同一群朋友。
    請找出人數最多的那一群朋友有幾個人。輸入一開始是測試資料的組數，每組先給 N 和 M，再給 M 對編號。

解題想法：
    「朋友的朋友也是同一群」就是在說：每一群朋友是一個連通塊。我們用不相交集合把朋友一對一對合併，
    同時在每一組的代表身上記錄這一組的人數 size。合併兩組時，人數少的那一組接到人數多的那一組底下
    （這和按秩合併一樣能讓樹保持矮矮的），新代表的人數就是兩組相加。
    每合併一次就順手更新「目前最大的一群」，全部讀完之後答案就出來了。
    沒有任何朋友關係時，每個人自己一群，答案是 1。

時間複雜度：每組資料 O(N + M α(N))。M 最多數十萬，主要的時間其實花在讀入資料上。
"""
import sys


def largest_group(n, pairs):
    """n 個人、pairs 是一串 (a, b)（編號從 1 開始），回傳人數最多的那一群有幾個人。"""
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    best = 1 if n > 0 else 0

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:            # 路徑壓縮
            parent[x], x = root, parent[x]
        return root

    for a, b in pairs:
        ra, rb = find(a), find(b)
        if ra == rb:
            continue                        # 已經在同一群了
        if size[ra] < size[rb]:             # 人少的那一群接到人多的那一群底下
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        if size[ra] > best:
            best = size[ra]
    return best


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
        pairs = [(int(data[pos + 2 * k]), int(data[pos + 2 * k + 1])) for k in range(m)]
        pos += 2 * m
        out.append(str(largest_group(n, pairs)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
