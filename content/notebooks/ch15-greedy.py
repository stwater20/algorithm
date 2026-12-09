# %% [markdown]
# # 貪婪演算法（Greedy Algorithms）
#
# 搭配網站文章：[貪婪演算法（Greedy Algorithms）](https://algorithm.sectools.tw/techniques/greedy/)
#
# 1. 先看看貪婪找零：什麼時候對、什麼時候錯
# 2. 自己寫 `select_activities`：活動選擇，每次挑最早結束的
# 3. 自己寫 `first_counterexample`：找出讓貪婪找零出錯的最小金額
# 4. 自己寫 `huffman_code`：用優先佇列建出霍夫曼編碼
# 5. 挑戰：最少要拿掉幾個區間（LeetCode 435 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看看貪婪找零
#
# 「每次都拿面額最大、而且不會超過剩餘金額的硬幣」是最自然的找零方法。
# 台灣的硬幣是 1、5、10、50 元，這個方法永遠拿到最少的硬幣；但如果硬幣是 1、3、4 元，它就會出錯。

# %%
def greedy_change(coins, amount):
    """貪婪找零：回傳拿到的硬幣（由大到小）。"""
    taken = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            taken.append(c)
            amount -= c
    return taken


print("台灣硬幣找 68 元：", greedy_change([1, 5, 10, 50], 68))
print("硬幣 {1, 3, 4} 找 6 元：", greedy_change([1, 3, 4], 6), "← 用了 3 枚，可是 3 + 3 只要 2 枚")

# %% [markdown]
# 貪婪演算法每一步都只看眼前最好的選擇，而且選了就不回頭。它對不對，完全取決於問題本身有沒有「貪婪選擇性質」，
# 必須另外證明；直覺上很合理，並不代表它是對的。

# %% [markdown]
# ## 2. 活動選擇
#
# 有一些活動想借同一間教室，每個活動是一個區間 `(開始, 結束)`（時間都不是負數），結束的那一刻教室就空出來（所以 `(1, 3)` 和 `(3, 5)` 不衝突）。
# 請寫 `select_activities(intervals)`，回傳一組**互不重疊、而且數量最多**的活動（list，順序不拘）。
#
# 提示：依照結束時間排序，然後從頭掃過去；只要這個活動的開始時間不早於「上一個選到的活動的結束時間」，就選它。

# %% site
def select_activities(intervals):
    """回傳一組互不重疊、數量最多的活動。每個活動是 (開始, 結束)。"""
    ### BEGIN SOLUTION
    order = sorted(intervals, key=lambda a: a[1])  # 依照結束時間排序
    chosen = []
    last_finish = 0                                # 已選活動中最晚的結束時間
    for start, finish in order:
        if start >= last_finish:                   # 不會和已選的活動衝突
            chosen.append((start, finish))
            last_finish = finish
    return chosen
    ### END SOLUTION

# %%
def compatible(acts):
    acts = sorted(acts)
    return all(acts[k][1] <= acts[k + 1][0] for k in range(len(acts) - 1))


def activities_report(intervals):
    """回傳 (選了幾個, 互不重疊嗎, 都是原本就有的活動嗎)。"""
    chosen = select_activities(intervals)
    pool = list(intervals)
    all_from_input = True
    for iv in chosen:
        if tuple(iv) in pool:
            pool.remove(tuple(iv))
        else:
            all_from_input = False
    return len(chosen), compatible(chosen), all_from_input


def max_activities_brute(intervals):
    """暴力法：試遍所有子集合（活動很少的時候才跑得動）。"""
    best = 0
    n = len(intervals)
    for mask in range(1 << n):
        pick = [intervals[i] for i in range(n) if mask >> i & 1]
        if len(pick) > best and compatible(pick):
            best = len(pick)
    return best


def make_intervals(rng):
    out = []
    for _ in range(rng.randint(0, 10)):
        s = rng.randint(0, 15)
        out.append((s, s + rng.randint(1, 6)))
    return (out,)


check(activities_report, [
    (([],), (0, True, True)),
    (([(2, 3)],), (1, True, True)),
    (([(0, 2), (1, 5), (2, 7), (3, 4), (4, 6), (5, 11), (6, 9), (8, 10), (9, 14), (10, 13)],), (5, True, True)),
    (([(0, 10), (1, 3), (3, 5), (5, 7), (7, 9), (10, 12)],), (5, True, True)),
    (([(1, 4), (1, 4), (1, 4)],), (1, True, True)),
], name="select_activities")
check(activities_report, random_cases(make_intervals, lambda iv: (max_activities_brute(iv), True, True)), name="select_activities")

# %% [markdown]
# ## 3. 什麼時候貪婪找零會出錯？
#
# 請寫 `first_counterexample(coins, limit)`：在 1 到 `limit` 的金額裡，找出**最小的**一個金額，
# 讓貪婪找零用的硬幣數比最少的硬幣數還多；如果都沒有，就回傳 `None`。硬幣裡一定有 1 元，所以每個金額都湊得出來。
#
# 下面已經準備好 `greedy_change`（上面那一格）和 `fewest_coins`（動態規劃算出的最少硬幣數，第 14 章的寫法），你只需要把它們組合起來。

# %%
def fewest_coins(coins, amount):
    """動態規劃：湊出 amount 最少需要幾枚硬幣（硬幣裡有 1 元，一定湊得出來）。"""
    need = [0] + [amount + 1] * amount
    for a in range(1, amount + 1):
        need[a] = 1 + min(need[a - c] for c in coins if c <= a)
    return need[amount]


def first_counterexample(coins, limit):
    """回傳 1..limit 裡最小的、讓貪婪找零不是最少硬幣的金額；都沒有就回傳 None。"""
    ### BEGIN SOLUTION
    for amount in range(1, limit + 1):
        if len(greedy_change(coins, amount)) > fewest_coins(coins, amount):
            return amount
    return None
    ### END SOLUTION

# %%
def counterexample_brute(coins, limit):
    """另一種寫法：先用遞迴把每個金額的最少硬幣數算出來，再一個一個比較。"""
    best = {0: 0}
    for a in range(1, limit + 1):
        best[a] = min(best[a - c] + 1 for c in coins if c <= a)
    for a in range(1, limit + 1):
        left, used = a, 0
        for c in sorted(coins, reverse=True):
            used += left // c
            left %= c
        if used > best[a]:
            return a
    return None


check(first_counterexample, [
    (([1, 3, 4], 20), 6),
    (([1, 5, 10, 50], 200), None),
    (([1, 5, 10, 20, 25], 100), 40),
    (([1, 2], 10), None),
    (([1, 7, 10], 30), 14),
])
check(first_counterexample, random_cases(
    lambda rng: ([1] + rng.sample(range(2, 16), rng.randint(1, 3)), 60),
    counterexample_brute,
))

# %% [markdown]
# 有趣的是，在真實世界裡，大多數國家的硬幣面額都經過設計，讓貪婪找零永遠是對的。
# 這種「貪婪就是最佳解」的硬幣系統，叫做**標準硬幣系統（canonical coin system）**。

# %% [markdown]
# ## 4. 霍夫曼編碼
#
# 給你每個字元出現的次數 `freq`（dict），請寫 `huffman_code(freq)`，回傳每個字元的編碼（dict，值是由 `'0'`、`'1'` 組成的字串）。
#
# 做法：每個字元先自己是一棵小樹，全部放進優先佇列（`heapq`）。每次拿出次數最少的兩棵，接在一個新節點底下
# （左邊的邊是 0、右邊的邊是 1），新節點的次數是兩者的和，再放回佇列；直到只剩一棵樹。最後從樹根走到每片葉子，沿路的 0 和 1 就是編碼。
#
# 小提醒：
# - `heapq` 比較 tuple 時，次數一樣就會去比第二個欄位，所以放一個遞增的編號 `(次數, 編號, 樹)` 當作第二個欄位，避免直接比較兩棵樹。
# - 只有一種字元時，給它編碼 `'0'`。

# %% site
import heapq


def huffman_code(freq):
    """回傳 {字元: 編碼}，編碼是只含 '0' 和 '1' 的字串。"""
    ### BEGIN SOLUTION
    if len(freq) == 1:
        return {ch: "0" for ch in freq}
    heap = [(cnt, k, ch)                        # 每個字元是一棵小樹
            for k, (ch, cnt) in enumerate(freq.items())]
    heapq.heapify(heap)                         # 葉子就是字元本身；內部節點是 (左, 右)
    order = len(heap)
    while len(heap) > 1:
        c1, _, x = heapq.heappop(heap)          # 次數最少的兩棵樹
        c2, _, y = heapq.heappop(heap)
        z = (x, y)                              # 新節點：左邊 x 標 0，右邊 y 標 1
        heapq.heappush(heap, (c1 + c2, order, z))
        order += 1
    codes = {}

    def walk(node, path):
        if isinstance(node, tuple):             # 內部節點：往左是 0，往右是 1
            walk(node[0], path + "0")
            walk(node[1], path + "1")
        else:
            codes[node] = path

    walk(heap[0][2], "")
    return codes
    ### END SOLUTION

# %%
from collections import Counter


def prefix_free(codes):
    words = sorted(codes.values())
    return all(not words[k + 1].startswith(words[k]) for k in range(len(words) - 1))


def huffman_report(freq):
    """回傳 (每個字元都有編碼嗎, 是前綴碼嗎, 總位元數)。"""
    codes = huffman_code(freq)
    ok = set(codes) == set(freq) and all(c and set(c) <= {"0", "1"} for c in codes.values())
    return ok, prefix_free(codes), sum(freq[ch] * len(codes[ch]) for ch in freq) if ok else -1


def optimal_bits(freq):
    """另一種算法：每次把最小的兩個數加起來，所有「加起來的和」的總和，就是最少的總位元數。"""
    if len(freq) == 1:
        return sum(freq.values())
    w = sorted(freq.values())
    total = 0
    while len(w) > 1:
        s = w[0] + w[1]
        total += s
        w = sorted(w[2:] + [s])
    return total


check(huffman_report, [
    ((Counter("she sells sea shells"),), (True, True, 49)),
    ((Counter("abracadabra"),), (True, True, 23)),
    ((Counter("abcdefgh"),), (True, True, 24)),
    ((Counter("aaaa"),), (True, True, 4)),
    (({"x": 16, "y": 8, "z": 4, "w": 2, "v": 1},), (True, True, 56)),
], name="huffman_code")
check(huffman_report, random_cases(
    lambda rng: ({chr(97 + k): rng.randint(1, 30) for k in range(rng.randint(1, 9))},),
    lambda f: (True, True, optimal_bits(f)),
), name="huffman_code")

# %%
try:
    sentence = "she sells sea shells"
    codes = huffman_code(Counter(sentence))
    encoded = "".join(codes[ch] for ch in sentence)
    for ch, code in sorted(codes.items(), key=lambda kv: (len(kv[1]), kv[1])):
        print(f"{ch!r}: {code}")
    print(f"整句話編碼成 {len(encoded)} 個位元：{encoded}")
    print(f"如果每個字元都用 3 個位元，需要 {3 * len(sentence)} 個位元。")
except NotImplementedError:
    print("✏️ 先完成上面的 huffman_code，再回來執行這一格。")

# %% [markdown]
# ## 5. 挑戰：最少要拿掉幾個區間
#
# 給你一些區間，最少要拿掉幾個，剩下的才會兩兩不重疊（端點剛好碰到不算重疊）？
# 這是 LeetCode [435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) 的題型。
#
# 提示：拿掉的越少，就是留下的越多。「最多能留下幾個互不重疊的區間」不就是活動選擇嗎？

# %%
def min_removals(intervals):
    """回傳最少要拿掉幾個區間，剩下的才會兩兩不重疊。"""
    ### BEGIN SOLUTION
    kept, last_finish = 0, float("-inf")
    for start, finish in sorted(intervals, key=lambda iv: iv[1]):
        if start >= last_finish:
            kept += 1
            last_finish = finish
    return len(intervals) - kept
    ### END SOLUTION

# %%
check(min_removals, [
    (([],), 0),
    (([(0, 4), (4, 8)],), 0),
    (([(0, 4), (1, 3), (2, 6), (5, 7)],), 2),
    (([(3, 5), (3, 5), (3, 5), (3, 5)],), 3),
    (([(-5, -1), (-3, 2), (0, 1)],), 1),
])
check(min_removals, random_cases(make_intervals, lambda iv: len(iv) - max_activities_brute(iv)))

# %% [markdown]
# ## 接下來
#
# - LeetCode：[435. Non-overlapping Intervals](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0435_non_overlapping_intervals.py)、[455. Assign Cookies](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0455_assign_cookies.py)
# - 想知道貪婪找零什麼時候會出錯，最少硬幣數的動態規劃寫法在 `ch14-dynamic-programming.ipynb`。
# - 下一本筆記本是 `ch16-amortized-analysis.ipynb`：偶爾很貴、平常很便宜的操作，平均起來到底要花多少？
