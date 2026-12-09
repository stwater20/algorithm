# %% [markdown]
# # 二分圖匹配（Matchings in Bipartite Graphs）
#
# 搭配網站文章：[二分圖匹配](https://algorithm.sectools.tw/graph/bipartite-matching/)
#
# 1. 用增廣路徑找最大匹配（一位一位找）
# 2. Hopcroft–Karp：每個階段一次找好幾條最短的增廣路徑
# 3. 穩定配對：Gale–Shapley 演算法
# 4. 挑戰：指派問題與匈牙利演算法（LeetCode 題型）
# 5. 小實驗：Hopcroft–Karp 實際上需要幾個階段

# %% [include] _check.py

# %% [markdown]
# ## 0. 二分圖怎麼表示
#
# 左邊有 `n_left` 個點（編號 0 起），右邊有 `n_right` 個點（編號 0 起）。
# `adj[u]` 是左邊的點 `u` 可以連到的右邊點。下面是網站上的「園遊會排班」：同學 A～E 是左邊的 0～4，攤位 1～5 是右邊的 0～4。

# %%
FAIR = [[0, 1], [0, 2], [1], [2, 3, 4], [3]]      # A 會顧攤位 1、2；B 會顧 1、3；……
SHORT = [[0], [0, 1], [0], [1, 2], [2, 3]]        # 「有人一定排不到」的例子，最大匹配只有 4
CHAIN = [[1, 0], [2, 1], [3, 2], [4, 3], [4]]     # 「一條長長的增廣路徑」


def brute_matching(n_left, n_right, adj):
    """暴力解：每位左邊的點，要嘛不配對，要嘛試試每一個還沒被用掉的鄰居。"""
    used = [False] * n_right

    def best(u):
        if u == n_left:
            return 0
        answer = best(u + 1)                      # u 不配對
        for v in adj[u]:
            if not used[v]:
                used[v] = True
                answer = max(answer, 1 + best(u + 1))
                used[v] = False
        return answer

    return best(0)


def random_bipartite(rng):
    n_left, n_right = rng.randint(0, 7), rng.randint(1, 7)
    adj = [sorted(rng.sample(range(n_right), rng.randint(0, min(3, n_right)))) for _ in range(n_left)]
    return (n_left, n_right, adj)


print("園遊會排班的最大匹配：", brute_matching(5, 5, FAIR))
print("有人一定排不到的最大匹配：", brute_matching(5, 5, SHORT))

# %% [markdown]
# ## 1. 一位一位找增廣路徑
#
# `match_right[v]` 記錄右邊的點 `v` 目前和左邊的誰配對（沒有就是 -1）。
# 對每一個左邊的點 `u`，呼叫 `try_augment(u)`：
#
# - 看看 `u` 的每個鄰居 `v`（這一輪還沒問過的）：
#   - 如果 `v` 沒有配對，或是 `v` 目前的對象 `match_right[v]` 可以「換到別的地方」（遞迴呼叫 `try_augment`），
#     就讓 `v` 改和 `u` 配對，回傳 `True`。
# - 全部試過都不行，回傳 `False`。
#
# 遞迴一路成功回來的過程，就是沿著增廣路徑把邊翻轉。
# 請回傳 `(配對數, match_left)`，`match_left[u]` 是左邊的 `u` 配到的右邊點（沒有就是 -1）。

# %% site
def max_matching(n_left, n_right, adj):
    """用增廣路徑找二分圖的最大匹配，回傳 (配對數, match_left)。"""
    ### BEGIN SOLUTION
    match_right = [-1] * n_right   # 攤位 v 目前由誰顧
    def try_augment(u, seen):
        for v in adj[u]:
            if seen[v]:
                continue
            seen[v] = True         # 這一輪問過 v 了
            w = match_right[v]
            if w == -1 or try_augment(w, seen):
                match_right[v] = u # 沿路翻轉：v 改由 u 顧
                return True
        return False               # 每個攤位都換不到
    size = 0
    for u in range(n_left):
        if try_augment(u, [False] * n_right):
            size += 1
    match_left = [-1] * n_left
    for v, u in enumerate(match_right):
        if u != -1:
            match_left[u] = v
    return size, match_left
    ### END SOLUTION

# %%
def matching_is_right(n_left, n_right, adj):
    """檢查：配對都是存在的邊、沒有右邊的點被用兩次、配對數等於暴力解。"""
    size, match_left = max_matching(n_left, n_right, adj)
    pairs = [(u, v) for u, v in enumerate(match_left) if v != -1]
    return (len(match_left) == n_left and len(pairs) == size
            and all(v in adj[u] for u, v in pairs)
            and len({v for _, v in pairs}) == len(pairs)
            and size == brute_matching(n_left, n_right, adj))


check(matching_is_right, [
    ((5, 5, FAIR), True),
    ((5, 5, SHORT), True),
    ((5, 5, CHAIN), True),
    ((0, 3, []), True),
    ((2, 1, [[0], [0]]), True),
], name="max_matching")
check(matching_is_right, random_cases(random_bipartite, lambda *args: True), name="max_matching")

# %% [markdown]
# CPE 有一題經典的匹配題：[UVa 10080 - Gopher II](https://onlinejudge.org/external/100/10080.pdf)。
# 一群地鼠要在老鷹來之前躲進洞裡，每個洞只能躲一隻，跑得到的洞才算數，問最少有幾隻地鼠躲不了。
# 「誰跑得到哪個洞」就是一張二分圖，答案是「地鼠數 − 最大匹配」。
# 題解放在 [這裡](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10080_gopher_ii.py)。

# %% [markdown]
# ## 2. Hopcroft–Karp
#
# 每個階段做兩件事：
#
# 1. **BFS 分層**（`bfs_layers`，已經寫好）：從所有還沒配對的左邊點同時出發（第 0 層），沿著「沒配對的邊到右邊、配對的邊回左邊」往外走，
#    在字典 `dist` 裡記下每個左邊點的層數。`match_right[v] == -1` 代表 v 空著，所以把 -1 當成一個假想的終點：
#    `dist[-1]` 就是最短的增廣路徑走到空著的攤位時的層數。完全碰不到空著的攤位，就回傳 `None`。
# 2. **DFS 找路**：從每個沒配對的左邊點出發，只能走到 `dist` 剛好多 1 的點（包括終點 -1），找出最短的增廣路徑，邊找邊翻轉。
#    走過（不論成功或失敗）的點把 `dist` 設成 `None`，這個階段就不會再走它，找到的路徑因此彼此不共用點。
#
# 一直重複，直到 `bfs_layers` 回傳 `None`。階段數只有 O(√V)，總時間是 O(E√V)。
# 請完成 `hopcroft_karp`，回傳配對數就好。

# %% site
def bfs_layers(n_left, adj, match_left, match_right):
    """BFS 分層：dist[u] 是左邊點 u 的層數，dist[-1] 是碰到空著的右邊點的層數；碰不到就回傳 None。"""
    queue = [u for u in range(n_left) if match_left[u] == -1]
    dist = {u: 0 for u in queue}     # 沒配對的左邊點都在第 0 層
    for u in queue:                  # 新發現的點會接在後面
        for v in adj[u]:
            w = match_right[v]       # 顧著 v 的人；-1 代表 v 空著
            if w not in dist:
                dist[w] = dist[u] + 1
                if w != -1:
                    queue.append(w)
    return dist if -1 in dist else None


def hopcroft_karp(n_left, n_right, adj):
    """Hopcroft–Karp：回傳二分圖最大匹配的大小。"""
    ### BEGIN SOLUTION
    match_left = [-1] * n_left
    match_right = [-1] * n_right
    def dfs(u, dist):              # 沿著層次往下找一條路
        for v in adj[u]:
            w = match_right[v]     # -1 代表攤位空著
            if dist.get(w) != dist[u] + 1:
                continue           # 不是通往下一層的邊
            if w == -1 or dfs(w, dist):
                match_left[u], match_right[v] = v, u
                dist[u] = None     # 用過了，這個階段不再借人
                return True
        dist[u] = None             # 此路不通，這個階段不再試
        return False
    size = 0
    while True:
        dist = bfs_layers(n_left, adj, match_left, match_right)
        if dist is None:
            return size            # 走不到空著的攤位：結束
        for u in range(n_left):
            if match_left[u] == -1 and dfs(u, dist):
                size += 1
    ### END SOLUTION

# %%
check(hopcroft_karp, [((5, 5, FAIR), 5), ((5, 5, SHORT), 4), ((5, 5, CHAIN), 5), ((0, 0, []), 0), ((3, 2, [[0, 1], [0], [1]]), 2)])
check(hopcroft_karp, random_cases(random_bipartite, brute_matching))

# %% [markdown]
# ## 3. 穩定配對：Gale–Shapley
#
# 有 n 位學生和 n 間實驗室。`proposer_prefs[p]` 是提出申請的一方（例如學生）`p` 的志願序，由最想要到最不想要；
# `receiver_prefs[r]` 是接受申請的一方（實驗室）`r` 心中的排序。
#
# Gale–Shapley 的規則：
#
# - 只要還有沒對象、而且還有志願可以申請的人 `p`，就讓他向「還沒申請過的志願裡排最前面的 `r`」提出申請。
# - `r` 如果還沒有對象，就暫時答應；如果已經有對象，就比較兩個人，留下比較喜歡的那一位，婉拒另一位。
#
# 請回傳 `match`，`match[p]` 是提出申請的 `p` 最後配到的對象。
#
# 提示：先把 `receiver_prefs` 轉成「名次表」`rank[r][p]`，比較兩個人時就只要 O(1)。

# %% site
def gale_shapley(proposer_prefs, receiver_prefs):
    """回傳 match：match[p] 是提出申請的 p 最後配到的對象。"""
    ### BEGIN SOLUTION
    n = len(proposer_prefs)
    rank = [[0] * n for _ in range(n)]
    for r, prefs in enumerate(receiver_prefs):
        for k, p in enumerate(prefs):
            rank[r][p] = k         # 名次越小，越喜歡
    next_choice = [0] * n          # p 下一次申請第幾個志願
    holder = [-1] * n              # r 目前暫時答應的人
    free = list(range(n))          # 還沒有對象的人
    while free:
        p = min(free)              # 編號最小的先申請
        free.remove(p)
        r = proposer_prefs[p][next_choice[p]]
        next_choice[p] += 1
        q = holder[r]
        if q == -1:
            holder[r] = p          # 還沒有對象：先暫時答應
        elif rank[r][p] < rank[r][q]:
            holder[r] = p          # 比較喜歡 p：改答應 p
            free.append(q)         # q 被婉拒，回到沒有對象
        else:
            free.append(p)         # 比較喜歡 q：婉拒 p
    return [holder.index(p) for p in range(n)]
    ### END SOLUTION

# %% [markdown]
# 測試用的「標準答案」是暴力解：把所有配對方式都列出來，挑出穩定的那些；
# 提出申請的一方「最好的穩定配對」，就是讓每個人都拿到他在所有穩定配對裡最喜歡的對象。

# %%
import itertools


def is_stable(match, proposer_prefs, receiver_prefs):
    """找不到任何一對 (p, r)：p 比較喜歡 r 勝過自己的對象，r 也比較喜歡 p 勝過自己的對象。"""
    n = len(match)
    owner = {r: p for p, r in enumerate(match)}
    for p in range(n):
        for r in proposer_prefs[p]:
            if r == match[p]:
                break                                 # 比目前對象差的，不用看了
            q = owner[r]
            if receiver_prefs[r].index(p) < receiver_prefs[r].index(q):
                return False
    return True


def proposer_optimal(proposer_prefs, receiver_prefs):
    n = len(proposer_prefs)
    stable = [list(m) for m in itertools.permutations(range(n)) if is_stable(list(m), proposer_prefs, receiver_prefs)]
    return [min((m[p] for m in stable), key=proposer_prefs[p].index) for p in range(n)]


def random_prefs(rng):
    n = rng.randint(1, 5)
    return ([rng.sample(range(n), n) for _ in range(n)], [rng.sample(range(n), n) for _ in range(n)])


STUDENTS = [[1, 3, 2, 0], [2, 1, 0, 3], [3, 2, 0, 1], [1, 2, 3, 0]]   # 網站上的預設志願
LABS = [[1, 2, 3, 0], [2, 1, 0, 3], [0, 3, 1, 2], [3, 0, 2, 1]]
check(gale_shapley, [
    ((STUDENTS, LABS), [3, 1, 0, 2]),        # 由學生提出：小安–丁、小博–乙、小晴–甲、小德–丙
    ((LABS, STUDENTS), [1, 2, 0, 3]),        # 由實驗室提出：甲–小博、乙–小晴、丙–小安、丁–小德
    (([[0]], [[0]]), [0]),
])
check(gale_shapley, random_cases(random_prefs, proposer_optimal))

# %% [markdown]
# 第二筆測試是把兩邊的角色交換，改由實驗室提出邀請，這時 `match[r]` 是實驗室 `r` 配到的學生。
# 下面這格把兩種結果都翻譯成名字，並列出每位學生各拿到第幾志願。

# %%
NAMES_S, NAMES_L = ["小安", "小博", "小晴", "小德"], ["甲", "乙", "丙", "丁"]
try:
    by_students = gale_shapley(STUDENTS, LABS)
    by_labs = gale_shapley(LABS, STUDENTS)
    print("由學生提出：", "、".join(f"{NAMES_S[s]}–{NAMES_L[l]}" for s, l in enumerate(by_students)))
    print("由實驗室提出：", "、".join(f"{NAMES_S[s]}–{NAMES_L[l]}" for l, s in enumerate(by_labs)))
    for s in range(4):
        a, b = STUDENTS[s].index(by_students[s]) + 1, STUDENTS[s].index(by_labs.index(s)) + 1
        print(f"  {NAMES_S[s]}：學生提出時拿到第 {a} 志願，實驗室提出時拿到第 {b} 志願")
except NotImplementedError:
    print("✏️ 先完成上面的 gale_shapley，再回來執行這一格。")

# %% [markdown]
# 每一位學生在「學生提出」時都拿到比較好（或一樣好）的結果，這就是「提出的一方最占優勢」。
#
# ## 4. 挑戰：指派問題與匈牙利演算法
#
# n 位外送員、n 張訂單，`cost[i][j]` 是外送員 i 送訂單 j 要花的分鐘數。每個人送一張、每張有人送，總時間最少是多少？
#
# 網站上的做法（匈牙利演算法的表格版本）：
#
# 1. 每一列減掉那一列的最小值，每一行再減掉那一行的最小值。
# 2. 用最少的直線（整列或整行）蓋住所有的 0。如果需要 n 條，就能在 0 上選出 n 個不同列、不同行的格子，結束。
# 3. 否則，找出沒被蓋住的格子裡最小的數 m：沒被蓋住的格子減 m，被兩條線蓋住的格子加 m，回到第 2 步。
#
# 第 2 步「用最少的直線蓋住所有的 0」已經幫你寫好了（`cover_zeros`），它其實就是在 0 的格子上做最大匹配。
# 請完成 `min_cost_assignment`，回傳最少的總成本。
#
# 這是 LeetCode 題型：[1947. Maximum Compatibility Score Sum](https://leetcode.com/problems/maximum-compatibility-score-sum/)
# 要把學生和導師一對一配對、讓「相容分數」總和最大。把分數變成負數（或用「最大分數 − 分數」當成本），就是指派問題。

# %%
def cover_zeros(a):
    """回傳 (match_row, rows, cols)：match_row[r] 是 0 上的最大匹配；rows[r]、cols[c] 表示用最少的直線蓋住所有 0 時，哪些列、行被蓋住。"""
    n = len(a)
    match_col = [-1] * n

    def try_row(r, seen):
        for c in range(n):
            if a[r][c] == 0 and not seen[c]:
                seen[c] = True
                if match_col[c] == -1 or try_row(match_col[c], seen):
                    match_col[c] = r
                    return True
        return False

    for r in range(n):
        try_row(r, [False] * n)
    match_row = [-1] * n
    for c, r in enumerate(match_col):
        if r != -1:
            match_row[r] = c
    # König 定理：從沒配對的列出發，沿著「0 走到行、配對走回列」標記；沒被標記的列 + 被標記的行，就是最少的直線
    mark_r, mark_c = [m == -1 for m in match_row], [False] * n
    stack = [r for r in range(n) if mark_r[r]]
    while stack:
        r = stack.pop()
        for c in range(n):
            if a[r][c] == 0 and not mark_c[c]:
                mark_c[c] = True
                r2 = match_col[c]
                if r2 != -1 and not mark_r[r2]:
                    mark_r[r2] = True
                    stack.append(r2)
    return match_row, [not m for m in mark_r], mark_c


def min_cost_assignment(cost):
    """回傳指派問題的最小總成本（cost 是 n × n 的整數表格）。"""
    ### BEGIN SOLUTION
    n = len(cost)
    if n == 0:
        return 0
    a = [row[:] for row in cost]
    for row in a:
        m = min(row)               # 這一列的最小值
        row[:] = [x - m for x in row]
    for c in range(n):
        m = min(a[r][c] for r in range(n))  # 這一行的最小值
        for r in range(n):
            a[r][c] -= m
    while True:
        match_row, rows, cols = cover_zeros(a)  # 最少的直線
        if sum(rows) + sum(cols) == n:
            return sum(cost[r][match_row[r]] for r in range(n))
        open_r = [r for r in range(n) if not rows[r]]
        open_c = [c for c in range(n) if not cols[c]]
        m = min(a[r][c] for r in open_r for c in open_c)
        for r in range(n):         # 調整
            for c in range(n):
                if not rows[r] and not cols[c]:
                    a[r][c] -= m   # 沒被蓋住：減 m
                elif rows[r] and cols[c]:
                    a[r][c] += m   # 被蓋兩次：加 m

    ### END SOLUTION

# %%
def brute_assignment(cost):
    n = len(cost)
    return min((sum(cost[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n))), default=0)


def random_cost(rng):
    n = rng.randint(1, 6)
    return ([[rng.randint(0, 20) for _ in range(n)] for _ in range(n)],)


DELIVERY = [[10, 18, 17, 6], [15, 17, 6, 15], [7, 12, 18, 20], [13, 12, 6, 8]]   # 網站上的外送表格
check(min_cost_assignment, [
    ((DELIVERY,), 31),
    (([[5]],), 5),
    (([[1, 2], [2, 1]],), 2),
    (([[4, 4], [4, 4]],), 8),
    (([[0, 0, 0], [0, 0, 0], [0, 0, 0]],), 0),
    (([[9, 2, 7], [6, 4, 3], [5, 8, 1]],), 9),
])
check(min_cost_assignment, random_cases(random_cost, brute_assignment))

# %% [markdown]
# ## 5. 小實驗：Hopcroft–Karp 實際上需要幾個階段？
#
# 理論上階段數最多是 O(√V)。在隨機的圖上，實際的數字通常小得多。
# 下面在一個稍微大一點的隨機二分圖上，數一數 Hopcroft–Karp 做了幾個階段，也和「一位一位找」比較一下時間。

# %%
import sys
import time

sys.setrecursionlimit(10000)


def hk_phases(n_left, n_right, adj):
    """和 hopcroft_karp 一樣，只是多回傳階段數（這裡附上完整寫法，方便做實驗）。"""
    match_left, match_right = [-1] * n_left, [-1] * n_right

    def dfs(u, dist):
        for v in adj[u]:
            w = match_right[v]
            if dist.get(w) != dist[u] + 1:
                continue
            if w == -1 or dfs(w, dist):
                match_left[u], match_right[v] = v, u
                dist[u] = None
                return True
        dist[u] = None
        return False

    size = phases = 0
    while True:
        dist = bfs_layers(n_left, adj, match_left, match_right)
        if dist is None:
            return size, phases
        phases += 1
        size += sum(1 for u in range(n_left) if match_left[u] == -1 and dfs(u, dist))


rng = random.Random(25)
n = 1500
big = [rng.sample(range(n), 3) for _ in range(n)]
start = time.perf_counter()
size, phases = hk_phases(n, n, big)
print(f"n = {n}，最大匹配 {size}，Hopcroft–Karp 用了 {phases} 個階段（√(2n) ≈ {int((2 * n) ** 0.5)}），{(time.perf_counter() - start) * 1000:.0f} 毫秒")
try:
    start = time.perf_counter()
    size2, _ = max_matching(n, n, big)
    print(f"一位一位找增廣路徑：最大匹配 {size2}，{(time.perf_counter() - start) * 1000:.0f} 毫秒")
except NotImplementedError:
    print("✏️ 先完成上面的 max_matching，再回來執行這一格。")

# %% [markdown]
# 階段數比 √V 小很多，這就是 Hopcroft–Karp 在實務上很快的原因。
# 「一位一位找」在這種隨機圖上通常也不慢，但遇到刻意設計的圖，最壞會到 O(VE)。
#
# ## 接下來
#
# - CPE 題目：[UVa 10080 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10080_gopher_ii.py)
# - 下一本筆記本是 `ch26-parallel-algorithms.ipynb`：換一個完全不同的主題，看看好幾個處理器一起工作時，演算法該怎麼設計與分析。
