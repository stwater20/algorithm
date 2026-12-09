"""
UVa 10583 - Ubiquitous Religions
題目連結：https://onlinejudge.org/external/105/10583.pdf
用到的演算法：不相交集合（Union-Find，按秩合併 + 路徑壓縮）
網站教學：https://algorithm.sectools.tw/advanced-ds/disjoint-sets/

題目在問什麼（用我們自己的話）：
    學校裡有 n 位學生（編號 1 到 n）。我們不能直接問每個人的宗教，只知道 m 組「這兩位同學信仰相同」的資訊。
    請問全校「最多」可能有幾種不同的宗教？每組資料的開頭是 n 和 m，讀到 n = m = 0 代表輸入結束，
    答案要印成 Case 編號: 數量 的格式。

解題想法：
    「信仰相同」會傳遞：A 和 B 相同、B 和 C 相同，A 和 C 就一定相同。
    所以每一組「被資訊串在一起」的同學，最少也得共用一種宗教；而不同組之間沒有任何限制，
    要讓宗教數最多，就讓每一組各信一種。答案就是「組數」，也就是圖的連通塊數量。
    一開始每個人自己一組，共 n 組；每讀到一對 (i, j)，如果兩人原本不在同一組就合併，組數少 1。
    n 最多約五萬、m 可能非常大，所以 find 用迴圈加上路徑壓縮，不用遞迴，也就不怕 Python 的遞迴深度限制。

時間複雜度：每組資料 O(n + m α(n))，幾乎和讀入資料的時間一樣。
"""
import sys


def count_groups(n, pairs):
    """n 個人、pairs 是一串 (i, j)（編號從 1 開始），回傳最後剩下幾組。"""
    parent = list(range(n + 1))
    rank = [0] * (n + 1)
    groups = n

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:            # 路徑壓縮：路上的點都直接指向樹根
            parent[x], x = root, parent[x]
        return root

    for i, j in pairs:
        ri, rj = find(i), find(j)
        if ri == rj:
            continue                        # 本來就同一組，資訊是多餘的
        if rank[ri] < rank[rj]:             # 按秩合併：矮的樹接到高的樹底下
            ri, rj = rj, ri
        parent[rj] = ri
        if rank[ri] == rank[rj]:
            rank[ri] += 1
        groups -= 1
    return groups


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    case = 0
    out = []
    while pos + 1 < len(data):
        n, m = int(data[pos]), int(data[pos + 1])
        pos += 2
        if n == 0 and m == 0:               # 輸入結束
            break
        pairs = [(int(data[pos + 2 * k]), int(data[pos + 2 * k + 1])) for k in range(m)]
        pos += 2 * m
        case += 1
        out.append(f"Case {case}: {count_groups(n, pairs)}")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
