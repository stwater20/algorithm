"""
動態規劃模板：記憶化、由下而上的表格、LIS、LCS、0/1 背包、找零錢、編輯距離
相關教學：https://algorithm.sectools.tw/techniques/dynamic-programming/

什麼時候用：
    大問題可以拆成「長得一樣的小問題」，而且同一個小問題會被問很多次。
    先想清楚狀態（dp[i] 代表什麼）和轉移（dp[i] 由哪些格子算出來），程式就只是照順序填表。
    遞迴＋記憶化最好想；遞迴太深、或想省記憶體時，再改成由下而上的迴圈。

複雜度（時間 / 空間）：
    frog_memo / frog_table    O(n)          O(n)
    lis                       O(n log n)    O(n)
    lcs / edit_distance       O(n * m)      O(n * m)
    knapsack_01               O(n * W)      O(W)        W 是背包容量
    min_coins / count_ways    O(k * A)      O(A)        k 是硬幣種類數，A 是目標金額

用法：lis([3, 1, 4, 1, 5, 9, 2, 6])   # [1, 4, 5, 6]（答案可能不只一組，這是其中一組）
"""
from bisect import bisect_left
from functools import lru_cache
from typing import List


# ------------------------------------------------------------
# 1. 記憶化（lru_cache）與 1D 表格：同一題的兩種寫法
# ------------------------------------------------------------
# 範例：一排石頭的高度是 h，從第 0 顆出發，每次往前跳 1 或 2 顆，
#       代價是兩顆石頭的高度差。跳到最後一顆的最小總代價是多少？
def frog_memo(h: List[int]) -> int:
    """由上而下：直接照定義寫遞迴，lru_cache 負責把算過的答案記起來。"""
    @lru_cache(maxsize=None)        # maxsize=None：全部記住；參數必須能雜湊（串列要先轉成 tuple）
    def best(i: int) -> int:
        """從第 0 顆跳到第 i 顆的最小代價。"""
        if i == 0:
            return 0
        cost = best(i - 1) + abs(h[i] - h[i - 1])
        if i >= 2:
            cost = min(cost, best(i - 2) + abs(h[i] - h[i - 2]))
        return cost

    # 遞迴深度大約是 n；n 超過一兩千時要先 sys.setrecursionlimit，或改用下面的迴圈版本
    answer = best(len(h) - 1)
    best.cache_clear()              # 快取寫在全域函式上時，換下一組測資前一定要清掉
    return answer


def frog_table(h: List[int]) -> int:
    """由下而上：dp[i] 只依賴 dp[i-1] 和 dp[i-2]，從左往右填就好。"""
    dp = [0] * len(h)
    for i in range(1, len(h)):
        dp[i] = dp[i - 1] + abs(h[i] - h[i - 1])
        if i >= 2:
            dp[i] = min(dp[i], dp[i - 2] + abs(h[i] - h[i - 2]))
    return dp[-1]


# ------------------------------------------------------------
# 2. 最長遞增子序列（LIS），O(n log n) 並還原出一組答案
# ------------------------------------------------------------
def lis(nums: List[int]) -> List[int]:
    """最長的「嚴格」遞增子序列。想要「不嚴格」（可以相等）時，把 bisect_left 換成 bisect_right。"""
    tails = []                      # tails[k]：長度 k+1 的遞增子序列，結尾最小可以是多少
    tails_at = []                   # 那個結尾在 nums 裡的位置
    prev = [-1] * len(nums)         # prev[i]：以 nums[i] 結尾的那條子序列，前一個元素的位置
    for i, x in enumerate(nums):
        k = bisect_left(tails, x)   # tails 一定是遞增的，所以可以二分搜尋：x 能接在長度 k 的後面
        if k > 0:
            prev[i] = tails_at[k - 1]
        if k == len(tails):
            tails.append(x)
            tails_at.append(i)
        else:
            tails[k], tails_at[k] = x, i    # 一樣長、結尾卻更小，之後更容易接下去
    out = []
    i = tails_at[-1] if tails_at else -1
    while i != -1:                  # 從最長那條的結尾，沿著 prev 往回走
        out.append(nums[i])
        i = prev[i]
    return out[::-1]


# ------------------------------------------------------------
# 3. 2D 表格：最長共同子序列（LCS）與編輯距離
# ------------------------------------------------------------
def lcs(a: str, b: str) -> str:
    """回傳其中一組最長共同子序列。dp[i][j]：a 的前 i 個字和 b 的前 j 個字的 LCS 長度。"""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]      # 多開一列一行，代表空字串
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    out = []
    i, j = n, m
    while i > 0 and j > 0:          # 從右下角往回走：每一步都回到「答案是從哪裡來的」那一格
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


def edit_distance(a: str, b: str) -> int:
    """把 a 變成 b，最少要幾次「插入、刪除或替換一個字元」。"""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i                # a 的前 i 個字全部刪掉
    for j in range(m + 1):
        dp[0][j] = j                # 從空字串插入 j 個字
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]     # 最後一個字一樣，不用動它
            else:                   # 分別是：刪掉 a[i-1]、插入 b[j-1]、把 a[i-1] 換成 b[j-1]
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    return dp[n][m]


# ------------------------------------------------------------
# 4. 背包與找零錢：一維陣列，迴圈方向決定意義
# ------------------------------------------------------------
def knapsack_01(weights: List[int], values: List[int], capacity: int) -> int:
    """每樣物品最多拿一次，總重量不超過 capacity，最大總價值是多少。"""
    dp = [0] * (capacity + 1)       # dp[c]：容量 c 以內能拿到的最大價值
    for w, v in zip(weights, values):
        # 容量要「由大往小」更新：這時 dp[c - w] 還沒被這件物品更新過，代表「還沒拿它」的狀態，
        # 所以每件物品最多被算一次。如果由小往大，dp[c - w] 可能已經拿過這件了，
        # 同一件就會被重複拿——那變成「每樣物品無限多個」的無限背包（unbounded knapsack）。
        for c in range(capacity, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[capacity]


def min_coins(coins: List[int], amount: int) -> int:
    """每種硬幣都有無限多枚，湊出 amount 最少要幾枚；湊不出來回傳 -1。"""
    INF = float("inf")
    dp = [0] + [INF] * amount       # dp[a]：湊出 a 元最少要幾枚
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1


def count_ways(coins: List[int], amount: int) -> int:
    """湊出 amount 有幾種「組合」（1+2 和 2+1 算同一種）。"""
    dp = [1] + [0] * amount         # 湊出 0 元只有一種方法：什麼都不拿
    for c in coins:                 # 硬幣放在外層：每種組合只會照硬幣的順序被數到一次
        for a in range(c, amount + 1):      # 由小往大：同一種硬幣可以重複使用
            dp[a] += dp[a - c]
    # 兩層迴圈對調（金額放外層）的話，數到的是「排列」：1+2 和 2+1 會算成兩種
    return dp[amount]


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import itertools
import random


def _subsequences(seq) -> list:
    """列舉所有子序列（暴力法用，長度只能很短）。"""
    return [c for r in range(len(seq) + 1) for c in itertools.combinations(seq, r)]


def _is_sub(small, big) -> bool:
    it = iter(big)
    return all(x in it for x in small)     # 「in」會一路消耗迭代器，所以順序也會被檢查到


@lru_cache(maxsize=None)
def _edit_brute(a: str, b: str) -> int:
    """直接照定義遞迴，從開頭比起（只用在很短的字串上）。"""
    if not a or not b:
        return len(a) + len(b)
    if a[0] == b[0]:
        return _edit_brute(a[1:], b[1:])
    return 1 + min(_edit_brute(a[1:], b), _edit_brute(a, b[1:]), _edit_brute(a[1:], b[1:]))


def _self_test() -> None:
    assert frog_memo([10, 30, 40, 20]) == frog_table([10, 30, 40, 20]) == 30
    assert lis([3, 1, 4, 1, 5, 9, 2, 6]) == [1, 4, 5, 6] and lis([]) == []
    assert lcs("dynamic", "programming") == "ami" and edit_distance("python", "typhoon") == 3
    assert edit_distance("", "abc") == 3 and edit_distance("taipei", "taichung") == 5
    assert min_coins([2], 3) == -1 and count_ways([1, 2, 5], 5) == 4

    rng = random.Random(1143)
    for _ in range(300):
        h = [rng.randint(0, 20) for _ in range(rng.randint(1, 10))]
        assert frog_memo(h) == frog_table(h)
        # LIS、LCS：答案要真的是子序列，而且長度和「列舉所有子序列」的暴力法一樣
        nums = [rng.randint(0, 6) for _ in range(rng.randint(0, 9))]
        inc = [c for c in _subsequences(nums) if all(x < y for x, y in zip(c, c[1:]))]
        assert tuple(lis(nums)) in inc and len(lis(nums)) == max(map(len, inc))
        a, b = ("".join(rng.choice("abc") for _ in range(rng.randint(0, 7))) for _ in range(2))
        common = lcs(a, b)
        assert _is_sub(common, a) and _is_sub(common, b)
        assert len(common) == max(len(c) for c in _subsequences(a) if _is_sub(c, b))
        assert edit_distance(a, b) == _edit_brute(a, b)
        # 0/1 背包：列舉每一種拿法
        items = [(rng.randint(1, 6), rng.randint(0, 9)) for _ in range(rng.randint(0, 6))]
        cap = rng.randint(0, 15)
        fits = [pick for pick in _subsequences(items) if sum(w for w, _ in pick) <= cap]
        best = max(sum(v for _, v in pick) for pick in fits)
        assert knapsack_01([w for w, _ in items], [v for _, v in items], cap) == best
        # 找零錢：列舉每一種「不計順序」的硬幣組合
        coins, amount = rng.sample(range(1, 8), rng.randint(1, 3)), rng.randint(0, 15)
        combos = [c for r in range(amount + 1)
                  for c in itertools.combinations_with_replacement(coins, r) if sum(c) == amount]
        assert count_ways(coins, amount) == len(combos)
        assert min_coins(coins, amount) == (min(map(len, combos)) if combos else -1)


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
