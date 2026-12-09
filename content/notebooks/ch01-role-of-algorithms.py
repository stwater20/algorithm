# %% [markdown]
# # 演算法在計算中的角色
#
# 搭配網站文章：[演算法在計算中的角色](https://algorithm.sectools.tw/basics/role-of-algorithms/)
#
# 這一章還沒有要學什麼複雜的演算法，而是要把幾個最基本的觀念，用程式親手摸一遍：
#
# 1. 問題、實例與輸出：寫一個「檢查排序輸出對不對」的小工具
# 2. 正確性：自動找出一個會讓偷懶方法出錯的實例
# 3. 演算法也是一種技術：算出電競桌機和舊筆電的交叉點
# 4. 挑戰：同一個問題，O(n²) 和 O(n) 的兩種解法（LeetCode 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 問題、實例與輸出
#
# 排序問題的規格有**兩個**條件：
#
# - 條件一：輸出由小到大，也就是每個數字都不大於它右邊的鄰居。
# - 條件二：輸出用的正好是輸入的那些數字，一個不多、一個不少（重複的數字也要一樣多）。
#
# 請寫一個函式 `is_sorted_output(instance, output)`：`instance` 是一個實例（輸入），`output` 是某個演算法給出的輸出，
# 兩個條件都符合就回傳 `True`，否則回傳 `False`。
#
# 提示：條件二可以用一個 dict 數一數每個數字出現幾次。請先不要用 `sorted()`，試試看自己檢查。

# %% site
def is_sorted_output(instance, output):
    """output 是不是 instance 這個實例的正確排序結果？兩個條件都要符合。"""
    ### BEGIN SOLUTION
    # 條件一：每個數字都不大於右邊的鄰居
    for k in range(len(output) - 1):
        if output[k] > output[k + 1]:
            return False
    # 條件二：正好是同一批數字。先數輸入，再用輸出一個一個扣掉
    if len(instance) != len(output):
        return False
    counts = {}
    for x in instance:
        counts[x] = counts.get(x, 0) + 1
    for x in output:
        if counts.get(x, 0) == 0:     # 輸出裡多了一個輸入沒有（或已經用完）的數字
            return False
        counts[x] -= 1
    return True
    ### END SOLUTION

# %%
def make_output_case(rng):
    """產生一個實例，以及一個「可能對、也可能錯」的輸出。"""
    instance = [rng.randint(0, 6) for _ in range(rng.randint(0, 8))]
    output = sorted(instance)
    trick = rng.randint(0, 4)
    if trick == 1 and len(output) >= 2:            # 交換兩個位置
        i, j = rng.sample(range(len(output)), 2)
        output[i], output[j] = output[j], output[i]
    elif trick == 2 and output:                    # 偷偷改掉一個數字
        k = rng.randrange(len(output))
        output[k] = rng.randint(0, 6)
        output.sort()
    elif trick == 3 and output:                    # 少一個數字
        output.pop(rng.randrange(len(output)))
    elif trick == 4:                               # 多一個數字
        output.append(rng.randint(0, 6))
        output.sort()
    return (instance, output)


check(is_sorted_output, [
    (([5, 2, 9, 1, 7], [1, 2, 5, 7, 9]), True),
    (([5, 2, 9, 1, 7], [1, 2, 5, 9, 7]), False),   # 違反條件一
    (([3, 3, 1], [1, 3]), False),                  # 少了一個 3
    (([3, 3, 1], [1, 1, 3]), False),               # 由小到大，但不是同一批數字
    (([2, 1], [1, 2, 3]), False),                  # 多了一個 3
    (([], []), True),
    (([4], [4]), True),
])
check(is_sorted_output, random_cases(make_output_case, lambda inst, out: sorted(inst) == out))

# %% [markdown]
# ## 2. 正確性：只要一個反例就夠了
#
# 文章裡的兩種方法，我們先幫你寫好了。另外再加上兩個「看起來好像會對」的方法。

# %%
def sort_by_selecting(a):
    """方法一：每次挑出剩下最小的，接到輸出的最後面。（會把輸入 a 拿空）"""
    out = []  # 一列空的輸出
    while a:  # 輸入裡還有數字
        m = min(a)  # 挑出最小的
        a.remove(m)  # 從輸入拿走
        out.append(m)  # 接到輸出最後面
    return out


def sort_one_pass(a):
    """方法二：從左到右只掃一趟，相鄰的順序反了就交換。"""
    out = list(a)  # 先抄一份到輸出
    for i in range(len(out) - 1):
        if out[i] > out[i + 1]:
            out[i], out[i + 1] = out[i + 1], out[i]
    return out


def sort_without_duplicates(a):
    """看起來很聰明：先用 set 去掉重複，再排序。"""
    return sorted(set(a))


def sort_first_and_last(a):
    """只要第一個比最後一個大，就把它們交換，然後把中間排好。"""
    a = list(a)
    if len(a) >= 2 and a[0] > a[-1]:
        a[0], a[-1] = a[-1], a[0]
    return a[:1] + sorted(a[1:-1]) + a[-1:] if len(a) >= 2 else a


for name, algo in [("方法一", sort_by_selecting), ("方法二", sort_one_pass)]:
    print(f"{name}：[5, 2, 9, 1, 7] → {algo([5, 2, 9, 1, 7])}，[3, 2, 1] → {algo([3, 2, 1])}")

# %% [markdown]
# 測試十組資料都對，不代表演算法正確；但只要找到**一個**會出錯的實例（反例），就能確定它不正確。
#
# 請寫 `find_counterexample(algorithm, max_len)`：把所有長度 0 到 `max_len`、每個數字介於 0 到 `max_len − 1` 的 list
# 都試一遍，找到第一個讓 `algorithm` 輸出錯誤的實例就回傳它；全部都對就回傳 `None`。
#
# 提示：`itertools.product(range(max_len), repeat=length)` 會依序產生所有長度為 `length` 的組合。
# 檢查輸出時，可以用你在第 1 節寫的 `is_sorted_output`。

# %%
import itertools


def find_counterexample(algorithm, max_len):
    """回傳一個讓 algorithm 出錯的實例（list）；找不到就回傳 None。"""
    ### BEGIN SOLUTION
    for length in range(max_len + 1):
        for combo in itertools.product(range(max_len), repeat=length):
            instance = list(combo)
            if not is_sorted_output(instance, algorithm(list(instance))):
                return instance
    return None
    ### END SOLUTION

# %%
def counterexample_status(algorithm, max_len):
    """幫忙檢查：找到的反例是不是真的會出錯？"""
    found = find_counterexample(algorithm, max_len)
    if found is None:
        return "找不到反例"
    if sorted(found) != algorithm(list(found)):
        return "找到真正的反例"
    return "回傳的實例其實沒有出錯"


check(counterexample_status, [
    ((sort_one_pass, 3), "找到真正的反例"),
    ((sort_without_duplicates, 3), "找到真正的反例"),
    ((sort_first_and_last, 4), "找到真正的反例"),
    ((sort_one_pass, 2), "找不到反例"),         # 長度 2 以內，掃一趟一定夠
    ((sort_by_selecting, 4), "找不到反例"),
    ((sorted, 4), "找不到反例"),
], name="find_counterexample")

# %%
try:
    for name, algo in [("只掃一趟", sort_one_pass), ("先去掉重複", sort_without_duplicates), ("只換頭尾", sort_first_and_last)]:
        bad = find_counterexample(algo, 4)
        print(f"「{name}」的反例：{bad} → 它輸出 {algo(list(bad))}，正確答案是 {sorted(bad)}")
except NotImplementedError:
    print("✏️ 先完成上面的 find_counterexample，再回來執行這一格。")

# %% [markdown]
# 注意：`find_counterexample(sort_by_selecting, 4)` 找不到反例，只代表「長度 4 以內、數字 0 到 3 的實例」都對，
# 並不等於證明了方法一正確。要真正證明，需要下一章的迴圈不變量。
#
# ## 3. 演算法也是一種技術
#
# 文章裡的比賽：
#
# - 電競桌機每秒 300 億步，用需要 n² 步的方法；
# - 舊筆電每秒 5,000 萬步，用需要 60 · n · log₂ n 步的方法。
#
# 先看看幾個 n 的時間：

# %%
import math

FAST, SLOW, C_SLOW = 3e10, 5e7, 60


def seconds_fast(n):
    return n * n / FAST


def seconds_slow(n):
    return C_SLOW * n * math.log2(n) / SLOW


def pretty(sec):
    for unit, size in [("小時", 3600), ("分鐘", 60), ("秒", 1)]:
        if sec >= size:
            return f"{sec / size:,.1f} {unit}"
    return f"{sec * 1000:,.3f} 毫秒"


for n in [35, 20_000, 700_000, 23_000_000, 1_000_000_000]:
    winner = "桌機" if seconds_fast(n) < seconds_slow(n) else "舊筆電"
    print(f"n = {n:>13,}：桌機 {pretty(seconds_fast(n)):>14}，舊筆電 {pretty(seconds_slow(n)):>14}，{winner}比較快")

# %% [markdown]
# 請寫 `crossover(speed_fast, speed_slow, c_slow)`：從 n = 2 開始往上找，回傳**第一個**讓舊筆電「嚴格比較快」的 n，也就是
#
# c_slow · n · log₂ n ÷ speed_slow < n² ÷ speed_fast
#
# 提示：浮點數除法容易有誤差，可以把兩邊都乘上 `speed_fast * speed_slow` 再比較。一個一個往上試就可以了。

# %% site
def crossover(speed_fast, speed_slow, c_slow):
    """回傳第一個讓 n log n 方法（慢電腦）比 n² 方法（快電腦）更快的 n（n ≥ 2）。"""
    ### BEGIN SOLUTION
    n = 2
    while c_slow * n * math.log2(n) * speed_fast >= n * n * speed_slow:
        n += 1
    return n
    ### END SOLUTION

# %%
def crossover_brute(speed_fast, speed_slow, c_slow):
    n = 2
    while not (c_slow * n * math.log2(n) / speed_slow < n * n / speed_fast):
        n += 1
    return n


def make_race(rng):
    slow = rng.randint(1, 20)
    return (slow * rng.randint(1, 40), slow, rng.randint(1, 10))


check(crossover, [((1, 1, 1), 2), ((8, 1, 1), 44), ((100, 2, 3), 1597), ((10, 10, 3), 10)])
check(crossover, random_cases(make_race, crossover_brute, count=150))

# %%
try:
    n_star = crossover(FAST, SLOW, C_SLOW)
    print(f"文章裡的比賽：從 n = {n_star:,} 開始，舊筆電就比電競桌機快了。")
except NotImplementedError:
    print("✏️ 先完成上面的 crossover，再回來執行這一格。")

# %% [markdown]
# 如果桌機再快 10 倍、100 倍、1,000 倍呢？交叉點會變得很大，一個一個試會太慢。
# 下面的 `crossover_fast` 先每次把 n 翻倍，找到一個「已經比較快」的 n，再用二分搜尋縮小範圍。
# （它利用了一個事實：過了某個點之後，舊筆電的領先只會越來越大。二分搜尋會在第 2 章的小節裡正式登場。）

# %%
def crossover_fast(speed_fast, speed_slow, c_slow):
    slower = lambda n: c_slow * n * math.log2(n) * speed_fast >= n * n * speed_slow   # 舊筆電還沒比較快
    lo = 2
    while slower(lo * 2):
        lo *= 2
    hi = lo * 2                      # 在 hi 時舊筆電已經比較快
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if slower(mid):
            lo = mid
        else:
            hi = mid
    return hi


for boost in [1, 10, 100, 1000]:
    print(f"桌機快 {boost:>5,} 倍：交叉點大約在 n = {crossover_fast(FAST * boost, SLOW, C_SLOW):>13,}")

# %% [markdown]
# 桌機快了 1,000 倍，交叉點也只是從七十萬左右往後推到十億左右，終究還是會被追過。
# 硬體能把交叉點往後推，但沒辦法改變成長的樣子。
#
# ## 4. 挑戰：兩數之和
#
# 給你一串整數 `nums` 和一個目標 `target`，請找出兩個不同的位置 `i < j`，讓 `nums[i] + nums[j] == target`。
# 這是 LeetCode [1. Two Sum](https://leetcode.com/problems/two-sum/) 的題型（我們稍微改了一下：找不到時回傳 `None`）。
#
# 最直接的做法是兩層迴圈把每一對都試一遍，需要 O(n²)。請寫出 O(n) 的版本：
# 從左到右走一次，用一個 dict 記住「每個數字最早出現在哪裡」；看到 `nums[j]` 時，查一查 `target - nums[j]` 有沒有出現過。
#
# 為了讓答案唯一，請回傳 **j 最小**的那一對；j 相同時，回傳 **i 最小**的那一對。

# %%
def two_sum(nums, target):
    """回傳 (i, j)，i < j 且 nums[i] + nums[j] == target；找不到就回傳 None。請在 O(n) 內完成。"""
    ### BEGIN SOLUTION
    first_seen = {}                       # 數字 → 它最早出現的位置
    for j, x in enumerate(nums):
        need = target - x
        if need in first_seen:
            return (first_seen[need], j)
        if x not in first_seen:           # 只記最早的位置，i 才會最小
            first_seen[x] = j
    return None
    ### END SOLUTION

# %%
def two_sum_brute(nums, target):
    for j in range(len(nums)):
        for i in range(j):
            if nums[i] + nums[j] == target:
                return (i, j)
    return None


check(two_sum, [
    (([3, 8, 1, 6], 9), (1, 2)),
    (([3, 8, 1, 6], 7), (2, 3)),
    (([5, 5], 10), (0, 1)),
    (([5], 10), None),
    (([], 0), None),
    (([2, 2, 2, 7], 4), (0, 1)),
    (([-4, 9, 4, 0], 0), (0, 2)),
])
check(two_sum, random_cases(
    lambda rng: ([rng.randint(-10, 10) for _ in range(rng.randint(0, 12))], rng.randint(-15, 15)),
    two_sum_brute,
))

# %% [markdown]
# 小實驗：在「找不到答案」的最壞情況下，兩種方法要花多少時間？n 每變成兩倍，O(n²) 的時間大約變成四倍，O(n) 只變成兩倍。

# %%
import time


def timed(func, *args):
    start = time.perf_counter()
    try:
        func(*args)
    except NotImplementedError:
        return None
    return (time.perf_counter() - start) * 1000


for n in [1000, 2000, 4000]:
    nums = list(range(0, 2 * n, 2))        # 全部是偶數
    t_brute = timed(two_sum_brute, nums, 1)  # 目標是奇數，永遠找不到
    t_fast = timed(two_sum, nums, 1)
    fast_text = "（尚未完成）" if t_fast is None else f"{t_fast:7.2f} 毫秒"
    print(f"n = {n:>4}：兩層迴圈 {t_brute:8.1f} 毫秒，用 dict {fast_text}")

# %% [markdown]
# 同一台電腦、同一個問題，只是換了一個演算法，差距就隨著 n 不斷拉大。這正是這一章最想讓你感受到的事。
#
# ## 接下來
#
# - LeetCode：[1. Two Sum](https://leetcode.com/problems/two-sum/)（第 4 節的挑戰題型）
# - 下一本筆記本是 `ch02-getting-started.ipynb`：用迴圈不變量證明演算法正確，並且一行一行數它要花多少步。
