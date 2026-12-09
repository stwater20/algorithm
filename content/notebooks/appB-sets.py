# %% [markdown]
# # 集合、關係、函數、圖與樹
#
# 搭配網站文章：[集合、關係、函數、圖與樹](https://algorithm.sectools.tw/math/sets/)
#
# 1. 集合：Python 的 `set` 與笛摩根定律
# 2. 練習：列出所有子集合（冪集合）
# 3. 練習：檢查一個關係有哪些性質
# 4. 函數：單射、滿射、對射
# 5. 圖：度數加起來是邊數的兩倍
# 6. 挑戰：數連通元件（LeetCode 547 題型）
# 7. 練習：判斷一張圖是不是樹

# %% [include] _check.py

# %% [markdown]
# ## 1. 集合
#
# Python 的 `set` 就是數學裡的有限集合：元素不重複、沒有順序。`|` 是聯集、`&` 是交集、`-` 是差集、`^` 是對稱差。

# %%
A = {1, 2, 3, 4}
B = {3, 4, 5}
U = set(range(1, 8))                         # 這一節的「全集」
print("A ∪ B =", A | B)
print("A ∩ B =", A & B)
print("A − B =", A - B)
print("A △ B =", A ^ B, "（只在其中一邊的元素）")
print("A ⊆ U？", A <= U, "；{3, 4} ⊆ A？", {3, 4} <= A)

# 笛摩根定律：(A ∪ B) 的補集 = A 的補集 ∩ B 的補集
left = U - (A | B)
right = (U - A) & (U - B)
print("U − (A ∪ B) =", left, "；(U − A) ∩ (U − B) =", right, "；相等嗎？", left == right)

# %% [markdown]
# ## 2. 練習：列出所有子集合
#
# 一個有 n 個元素的集合，有 2ⁿ 個子集合（包含空集合和它自己），全部收集起來叫做冪集合（power set）。
# 想像每個元素都在問自己「要不要加入」：n 個元素、每個兩種選擇，所以是 2ⁿ。
#
# 請寫 `power_set(items)`：`items` 是一個 list（元素都不一樣），回傳所有子集合組成的 list，每個子集合用 `frozenset` 表示，順序不限。

# %%
def power_set(items):
    """回傳 items 的所有子集合（frozenset 組成的 list）。"""
    ### BEGIN SOLUTION
    subsets = [frozenset()]
    for x in items:                          # 每多一個元素，子集合就翻倍：原本的，和原本的再加上 x
        subsets += [s | {x} for s in subsets]
    return subsets
    ### END SOLUTION

# %%
from itertools import combinations


def canonical(subsets):
    """把子集合們排成固定的順序，方便比較。"""
    return sorted(tuple(sorted(s)) for s in subsets)


def power_set_checked(items):
    result = power_set(items)
    return canonical(result) if len(result) == len(set(result)) else "有重複的子集合"


def power_set_brute(items):
    return canonical(frozenset(c) for r in range(len(items) + 1) for c in combinations(items, r))


check(power_set_checked, [
    (([],), [()]),
    (([7],), [(), (7,)]),
    (([1, 2],), [(), (1,), (1, 2), (2,)]),
    (([3, 1, 2],), [(), (1,), (1, 2), (1, 2, 3), (1, 3), (2,), (2, 3), (3,)]),
], name="power_set")
check(power_set_checked, random_cases(lambda rng: (rng.sample(range(20), rng.randint(0, 8)),), power_set_brute), name="power_set")

# %% [markdown]
# ## 3. 練習：檢查一個關係有哪些性質
#
# 集合 S 上的一個二元關係 R，就是一些有序對 (a, b) 的集合。常見的四個性質：
#
# - 自反（reflexive）：每個 a ∈ S 都有 (a, a) ∈ R。
# - 對稱（symmetric）：(a, b) ∈ R 時，(b, a) 也 ∈ R。
# - 反對稱（antisymmetric）：(a, b) 和 (b, a) 都 ∈ R 時，一定 a = b。
# - 遞移（transitive）：(a, b) 和 (b, c) 都 ∈ R 時，(a, c) 也 ∈ R。
#
# 請寫 `relation_properties(elements, pairs)`，回傳四個布林值組成的 tuple：`(自反, 對稱, 反對稱, 遞移)`。
# 提示：先把 `pairs` 轉成 `set`，查詢「(a, b) 在不在 R 裡」就只要 O(1)。

# %% site
def relation_properties(elements, pairs):
    """回傳 (reflexive, symmetric, antisymmetric, transitive)。"""
    ### BEGIN SOLUTION
    R = set(pairs)
    refl = all((a, a) in R for a in elements)
    sym = all((b, a) in R for (a, b) in R)
    antisym = all(a == b or (b, a) not in R for (a, b) in R)
    after = {x: set() for x in elements}     # after[x]：x 能直接到的元素
    for (b, c) in R:
        after[b].add(c)
    trans = all(after[b] <= after[a] for (a, b) in R)   # b 能到的，a 都要能到
    return (refl, sym, antisym, trans)
    ### END SOLUTION

# %%
def relation_brute(elements, pairs):
    """對照組：直接照定義，把所有元素的組合都試一遍。"""
    R = list(pairs)
    S = list(elements)
    reflexive = all((a, a) in R for a in S)
    symmetric = all(((a, b) not in R) or ((b, a) in R) for a in S for b in S)
    antisymmetric = all(not ((a, b) in R and (b, a) in R) or a == b for a in S for b in S)
    transitive = all(not ((a, b) in R and (b, c) in R) or (a, c) in R for a in S for b in S for c in S)
    return (reflexive, symmetric, antisymmetric, transitive)


S6 = range(1, 7)


def rel(rule):
    return (list(S6), [(a, b) for a in S6 for b in S6 if rule(a, b)])


def make_relation_case(rng):
    n = rng.randint(1, 5)
    S = list(range(n))
    density = rng.random()
    pairs = [(a, b) for a in S for b in S if rng.random() < density]
    if rng.random() < 0.3:                   # 偶爾補上對角線，讓自反的情況也常常出現
        pairs = sorted(set(pairs) | {(a, a) for a in S})
    return (S, pairs)


check(relation_properties, [
    (rel(lambda a, b: a % 3 == b % 3), (True, True, False, True)),    # 等價關係
    (rel(lambda a, b: b % a == 0), (True, False, True, True)),        # 整除：偏序
    (rel(lambda a, b: a < b), (False, False, True, True)),            # 嚴格偏序
    (rel(lambda a, b: abs(a - b) <= 1), (True, True, False, False)),  # 不遞移
    (([1, 2, 3], []), (False, True, True, True)),                     # 空關係：除了自反，其他都空虛地成立
    (([1, 2], [(1, 1), (2, 2)]), (True, True, True, True)),           # 相等關係：四個都是
])
check(relation_properties, random_cases(make_relation_case, relation_brute))

# %% [markdown]
# 注意最後兩筆：空關係沒有任何一對，所以「只要……就……」的規則都找不到反例，叫做**空虛地成立**；
# 相等關係同時是對稱也是反對稱，可見這兩個名字並不是相反詞。
#
# ## 4. 函數：單射、滿射、對射
#
# 從 A 到 B 的函數 f，要讓 A 裡的**每一個**元素都剛好對應到 B 裡的一個元素。在 Python 裡可以用字典表示。
#
# - 單射（injective）：不同的輸入，輸出一定不同。
# - 滿射（surjective）：B 裡的每一個元素都被對應到。
# - 對射（bijective）：同時是單射和滿射，也就是一對一的配對。

# %%
from itertools import product


def describe(f, A, B):
    values = [f[a] for a in A]
    injective = len(set(values)) == len(values)
    surjective = set(values) == set(B)
    return injective, surjective


A3, B3 = ["a", "b", "c"], [0, 1, 2]
counts = {"單射": 0, "滿射": 0, "對射": 0}
total = 0
for outputs in product(B3, repeat=len(A3)):  # 列出所有從 A3 到 B3 的函數
    f = dict(zip(A3, outputs))
    inj, sur = describe(f, A3, B3)
    total += 1
    counts["單射"] += inj
    counts["滿射"] += sur
    counts["對射"] += inj and sur
print(f"從 3 個元素到 3 個元素的函數一共有 3³ = {total} 個，其中", counts)

# %% [markdown]
# 3 個元素到 3 個元素時，單射、滿射、對射剛好都是 3! = 6 個。這不是巧合：兩邊一樣大的有限集合之間，單射一定也是滿射。
#
# ## 5. 圖：度數加起來是邊數的兩倍
#
# 無向圖裡，一個點的度數（degree）是連著它的邊數。每條邊有兩個端點，所以度數加起來一定是邊數的兩倍（握手定理）。
# 隨機產生幾張圖驗證看看：

# %%
rng = random.Random(7)
for trial in range(3):
    n = rng.randint(4, 9)
    edges = {(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.4}
    degree = [0] * n
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    odd = sum(d % 2 for d in degree)
    print(f"{n} 個點、{len(edges)} 條邊：度數 {degree}，加起來 {sum(degree)} = 2 × {len(edges)}；奇數度的點有 {odd} 個")

# %% [markdown]
# ## 6. 挑戰：數連通元件
#
# 無向圖裡，彼此有路可以走到的點會形成一個**連通元件（connected component）**。
# LeetCode [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/) 和 CPE 的 [UVa 459 Graph Connectivity](https://onlinejudge.org/external/4/459.pdf) 都是這個題型：
# 給你點和邊，問整張圖分成幾塊。
#
# 請寫 `count_components(n, edges)`：點是 0 到 n − 1，`edges` 是一串 (u, v)。
# 做法：從每一個還沒拜訪過的點出發，用一個堆疊（或佇列）把走得到的點全部標記起來；出發了幾次，就有幾個連通元件。

# %%
def count_components(n, edges):
    """回傳無向圖的連通元件個數。"""
    ### BEGIN SOLUTION
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * n
    count = 0
    for s in range(n):
        if seen[s]:
            continue
        count += 1                           # 找到一塊新的
        seen[s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
    return count
    ### END SOLUTION

# %%
def components_brute(n, edges):
    """對照組：每個點一開始自己一組，每條邊把兩組合併（很慢，但很直接）。"""
    groups = [{v} for v in range(n)]
    for u, v in edges:
        gu = next(g for g in groups if u in g)
        gv = next(g for g in groups if v in g)
        if gu is not gv:
            groups.remove(gv)
            gu |= gv
    return len(groups)


def make_graph(rng, max_n=12):
    n = rng.randint(1, max_n)
    edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, n + 2))]
    return (n, edges)


check(count_components, [
    ((1, []), 1),
    ((4, []), 4),
    ((5, [(0, 1), (1, 2), (3, 4)]), 2),
    ((3, [(0, 0), (1, 2), (2, 1)]), 2),
    ((6, [(0, 1), (2, 3), (4, 5), (1, 2), (3, 4)]), 1),
])
check(count_components, random_cases(make_graph, components_brute))

# %% [markdown]
# ## 7. 練習：判斷一張圖是不是樹
#
# 無向圖是一棵（自由）樹，有好幾種等價的說法，其中一個最好用：**連通，而且邊數剛好是點數減 1**。
# 這也是 LeetCode 261（Graph Valid Tree）的題型。
#
# 請寫 `is_tree(n, edges)`。小心兩種陷阱：自己連到自己的邊（自環），以及兩點之間重複的邊——它們都會讓圖不是樹。
# 提示：可以直接用你剛剛寫好的 `count_components`。

# %% site
def is_tree(n, edges):
    """點是 0..n−1。回傳這張無向圖是不是一棵樹。"""
    ### BEGIN SOLUTION
    return len(edges) == n - 1 and count_components(n, edges) == 1
    ### END SOLUTION

# %%
def is_tree_brute(n, edges):
    """對照組：用另一種說法——連通而且沒有環。用「合併兩組時兩端已經同一組」來偵測環。"""
    groups = [{v} for v in range(n)]
    for u, v in edges:
        gu = next(g for g in groups if u in g)
        gv = next(g for g in groups if v in g)
        if gu is gv:
            return False                     # u 和 v 早就連在一起了，這條邊會造成環
        groups.remove(gv)
        gu |= gv
    return len(groups) == 1


def make_tree_case(rng):
    n = rng.randint(1, 9)
    if rng.random() < 0.5:                   # 一半的機會產生真正的樹，再隨機弄壞一點點
        edges = [(rng.randrange(v), v) for v in range(1, n)]
        if rng.random() < 0.4:
            edges.append((rng.randrange(n), rng.randrange(n)))
        if edges and rng.random() < 0.3:
            edges.pop(rng.randrange(len(edges)))
    else:
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, n))]
    return (n, edges)


check(is_tree, [
    ((1, []), True),
    ((2, [(0, 1)]), True),
    ((2, []), False),
    ((3, [(0, 1), (1, 0)]), False),
    ((4, [(0, 1), (1, 2), (2, 0)]), False),
    ((4, [(0, 1), (0, 2), (0, 3)]), True),
    ((3, [(0, 0), (1, 2)]), False),
])
check(is_tree, random_cases(make_tree_case, is_tree_brute))

# %% [markdown]
# ## 接下來
#
# - 圖的走訪在第 20 章會有完整的介紹：[基本圖論演算法](https://algorithm.sectools.tw/graph/elementary/)
# - 下一本筆記本是 `appC-counting-and-probability.ipynb`：數一數有幾種可能，再算算機率。
