"""
LeetCode 721. Accounts Merge
題目連結：https://leetcode.com/problems/accounts-merge/
用到的演算法：不相交集合（Union-Find），以 email 為點、同一個帳號裡的 email 互相合併
網站教學：https://algorithm.sectools.tw/advanced-ds/disjoint-sets/

題目在問什麼（用我們自己的話）：
    給你一串帳號，每個帳號是「名字，後面接著幾個 email」。只要兩個帳號有任何一個 email 相同，
    它們就屬於同一個人（同名的人不一定是同一個人）。請把同一個人的帳號合併，
    每個人輸出成「名字，後面接著他所有的 email，由小到大排好、不重複」；人和人之間的順序不限。

解題想法：
    把每一個 email 當成一個點。同一個帳號裡的 email 都屬於同一個人，所以把它們全部和這個帳號的第一個 email 合併。
    「有共同的 email」會讓兩個帳號自然地連在一起：共同的那個 email 同時和兩邊的第一個 email 在同一組。
    全部合併完之後，依照每個 email 的代表分組，每一組就是一個人；名字從那一組任何一個 email 記下的名字拿就好。
    為了方便，我們先替每個不同的 email 編上整數號碼，不相交集合就能用一般的 list。

時間複雜度：O(E log E)，E 是所有 email 的總數，主要花在把每個人的 email 排序；
    合併本身只要 O(E α(E))。空間複雜度：O(E)
"""
import random
from typing import Dict, List


class Solution:
    def accountsMerge(self, accounts: List[List[str]]) -> List[List[str]]:
        email_id: Dict[str, int] = {}       # email → 編號
        owner: List[str] = []               # 編號 → 名字
        for name, *emails in accounts:
            for e in emails:
                if e not in email_id:
                    email_id[e] = len(owner)
                    owner.append(name)

        parent = list(range(len(owner)))
        size = [1] * len(owner)

        def find(x: int) -> int:
            root = x
            while parent[root] != root:
                root = parent[root]
            while parent[x] != root:                # 路徑壓縮
                parent[x], x = root, parent[x]
            return root

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra == rb:
                return
            if size[ra] < size[rb]:                 # 小的那一組接到大的那一組底下（按大小合併）
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]

        for _, *emails in accounts:
            first = email_id[emails[0]]
            for e in emails[1:]:
                union(first, email_id[e])           # 同一個帳號裡的 email 都屬於同一個人

        groups: Dict[int, List[str]] = {}
        for e, k in email_id.items():
            groups.setdefault(find(k), []).append(e)
        return [[owner[root]] + sorted(es) for root, es in groups.items()]


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _normalize(result: List[List[str]]) -> List[List[str]]:
    """題目允許任意順序輸出，比對前先把每個人排好。"""
    return sorted(result)


def _brute_force(accounts: List[List[str]]) -> List[List[str]]:
    """對照用：帳號當成點，有共同 email 的帳號之間連一條邊，再找連通塊。"""
    n = len(accounts)
    seen = [False] * n
    out = []
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        stack, emails = [s], set()
        while stack:
            u = stack.pop()
            emails |= set(accounts[u][1:])
            for v in range(n):
                if not seen[v] and set(accounts[u][1:]) & set(accounts[v][1:]):
                    seen[v] = True
                    stack.append(v)
        out.append([accounts[s][0]] + sorted(emails))
    return out


def _random_case(rng: random.Random) -> List[List[str]]:
    """隨機產生帳號：同一個人可能有好幾個帳號，帳號之間有時共用 email。"""
    people = rng.randint(1, 6)
    names = [rng.choice(["Ann", "Bo", "Cy", "Di"]) for _ in range(people)]  # 故意讓不同的人同名
    pool = [[f"p{p}_{k}@mail.tw" for k in range(rng.randint(1, 5))] for p in range(people)]
    accounts = []
    for p in range(people):
        for _ in range(rng.randint(1, 3)):
            emails = rng.sample(pool[p], rng.randint(1, len(pool[p])))
            accounts.append([names[p]] + emails)
    rng.shuffle(accounts)
    return accounts


def _tests():
    sol = Solution()

    # 1. 手挑的情況
    accounts = [
        ["Mei", "mei@a.tw", "mei.work@b.tw"],
        ["Mei", "mei@a.tw", "mei.home@c.tw"],
        ["Mei", "other.mei@d.tw"],                      # 同名但沒有共同 email：是另一個人
        ["Ken", "ken@e.tw"],
    ]
    assert _normalize(sol.accountsMerge(accounts)) == [
        ["Ken", "ken@e.tw"],
        ["Mei", "mei.home@c.tw", "mei.work@b.tw", "mei@a.tw"],
        ["Mei", "other.mei@d.tw"],
    ]
    # 間接相連：A 和 B 共用 x，B 和 C 共用 y，三個帳號都是同一個人
    chain = [["Lu", "a@t.tw", "x@t.tw"], ["Lu", "x@t.tw", "y@t.tw"], ["Lu", "y@t.tw", "b@t.tw"]]
    assert _normalize(sol.accountsMerge(chain)) == [["Lu", "a@t.tw", "b@t.tw", "x@t.tw", "y@t.tw"]]
    # 同一個帳號裡重複寫了同一個 email
    assert sol.accountsMerge([["Yu", "y@t.tw", "y@t.tw"]]) == [["Yu", "y@t.tw"]]

    # 2. 隨機測試：和「帳號之間兩兩比較」的做法比對
    rng = random.Random(721)
    for _ in range(400):
        accounts = _random_case(rng)
        assert _normalize(sol.accountsMerge(accounts)) == _normalize(_brute_force(accounts)), accounts

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
