# %% [markdown]
# # 分治法（Divide-and-Conquer）
#
# 搭配網站文章：[分治法](https://algorithm.sectools.tw/basics/divide-and-conquer/)
#
# 1. 先看分治法怎麼找「最大子陣列」
# 2. 自己寫分治版的 `max_subarray_dc`
# 3. 挑戰：一次掃過去的 Kadane 演算法（LeetCode 53 題型）
# 4. 自己寫 Strassen 矩陣乘法，並用數字驗證它真的對
# 5. 自己寫 `master_case`：判斷主定理的三種情況
# 6. 小實驗：遞迴樹每一層的工作量，以及 T(2n) / T(n) 的比值

# %% [include] _check.py

# %% [markdown]
# ## 1. 先看它怎麼動
#
# 最大子陣列（maximum subarray）：在一排有正有負的數字裡，找出「連續的一段」，讓總和最大。
#
# 分治法的想法：把陣列切成左右兩半，最好的那一段只有三種可能——完全在左半、完全在右半、或是跨過中間。
# 左右兩半交給遞迴；跨過中間的那一種，從中間往兩邊各掃一次就能找到。每往右縮排一層，就代表遞迴往下走了一層。

# %%
def max_subarray_trace(a, lo=0, hi=None, depth=0):
    if hi is None:
        hi = len(a) - 1
    pad = "    " * depth
    if lo == hi:
        print(f"{pad}a[{lo}] = {a[lo]}：只有一個數字，答案就是 {a[lo]}")
        return a[lo]
    mid = (lo + hi) // 2
    print(f"{pad}處理 a[{lo}..{hi}] = {a[lo:hi + 1]}，從位置 {mid} 和 {mid + 1} 之間切開")
    left = max_subarray_trace(a, lo, mid, depth + 1)
    right = max_subarray_trace(a, mid + 1, hi, depth + 1)
    # 跨過中間：從 mid 往左、從 mid + 1 往右，各自累加並記下最大值
    s, best_left = 0, float("-inf")
    for i in range(mid, lo - 1, -1):
        s += a[i]
        best_left = max(best_left, s)
    s, best_right = 0, float("-inf")
    for j in range(mid + 1, hi + 1):
        s += a[j]
        best_right = max(best_right, s)
    cross = best_left + best_right
    answer = max(left, right, cross)
    print(f"{pad}左半 {left}、右半 {right}、跨過中間 {cross} → 這一段的答案是 {answer}")
    return answer


max_subarray_trace([2, -4, 3, -1, 2, -3, 4, -6])

# %% [markdown]
# ## 2. 自己寫分治版
#
# 先寫 `max_crossing(a, lo, mid, hi)`：回傳「一定同時包含 `a[mid]` 和 `a[mid + 1]`」的連續段的最大總和。
# 提示：左邊從 `mid` 往 `lo` 一路累加，記下累加過程中最大的值；右邊從 `mid + 1` 往 `hi` 一樣做。兩個最大值相加就是答案。
#
# 再寫 `max_subarray_dc(a, lo, hi)`：只剩一個數字時直接回傳它；否則切半、遞迴，回傳三位候選人裡最大的那一個。
# 這一題只要回傳「最大總和」，不用回傳位置。

# %% site
def max_crossing(a, lo, mid, hi):
    """回傳一定同時包含 a[mid] 和 a[mid + 1] 的連續段（範圍在 a[lo..hi] 裡）的最大總和。"""
    ### BEGIN SOLUTION
    total, best_left = 0, float("-inf")
    for i in range(mid, lo - 1, -1):      # 從中間往左
        total += a[i]
        best_left = max(best_left, total)
    total, best_right = 0, float("-inf")
    for j in range(mid + 1, hi + 1):      # 從中間往右
        total += a[j]
        best_right = max(best_right, total)
    return best_left + best_right
    ### END SOLUTION


def max_subarray_dc(a, lo=0, hi=None):
    """回傳 a[lo..hi] 裡「連續、非空」子陣列的最大總和。分治法，O(n log n)。"""
    if hi is None:
        hi = len(a) - 1
    ### BEGIN SOLUTION
    if lo == hi:                          # 只剩一個數字
        return a[lo]
    mid = (lo + hi) // 2
    return max(max_subarray_dc(a, lo, mid),        # 完全在左半
               max_subarray_dc(a, mid + 1, hi),    # 完全在右半
               max_crossing(a, lo, mid, hi))       # 跨過中間
    ### END SOLUTION

# %%
def brute_max_subarray(a):
    """最直接的做法：每一段都加加看。"""
    return max(sum(a[i:j + 1]) for i in range(len(a)) for j in range(i, len(a)))


check(max_crossing, [
    (([2, -4, 3, -1, 2, -3, 4, -6], 0, 3, 7), 5),
    (([1, 2], 0, 0, 1), 3),
    (([-5, -1], 0, 0, 1), -6),
    (([4, -10, 1, 1, -10, 4], 0, 2, 5), 2),
])
check(max_subarray_dc, [
    (([5],), 5),
    (([-3, -1, -2],), -1),
    (([2, -4, 3, -1, 2, -3, 4, -6],), 5),
    (([1, 2, 3],), 6),
    (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6),
])
check(max_subarray_dc, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 30))],), brute_max_subarray))

# %% [markdown]
# ## 3. 挑戰：Kadane，一次掃過去
#
# 分治法很好理解，但最大子陣列其實有更快的 O(n) 做法。從左到右走一趟，同時記住兩個數字：
#
# - `cur`：「一定要以目前這一格結尾」的最大總和。看到新的數字 `x` 時，只有兩種選擇——接在前面那一段後面（`cur + x`），或是從 `x` 重新開始（`x`）。挑大的那一個。
# - `best`：一路上看過最大的 `cur`。
#
# 這正是 LeetCode [53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) 的題型。

# %%
def kadane(a):
    """回傳 a（至少有一個數字）的最大子陣列總和。只能走一趟，O(n)。"""
    ### BEGIN SOLUTION
    cur = best = a[0]
    for x in a[1:]:
        cur = max(x, cur + x)     # 接下去，或是重新開始
        best = max(best, cur)
    return best
    ### END SOLUTION

# %%
check(kadane, [(([5],), 5), (([-3, -1, -2],), -1), (([2, -4, 3, -1, 2, -3, 4, -6],), 5), (([0, 0, 0],), 0), (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6)])
check(kadane, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(1, 30))],), brute_max_subarray))

# %% [markdown]
# 速度比一比：暴力法是 O(n²)（這裡用前綴和，避免變成 O(n³)），分治法是 O(n log n)，Kadane 是 O(n)。

# %%
import time


def brute_prefix(a):
    best = a[0]
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            best = max(best, s)
    return best


def timed(func, data):
    start = time.perf_counter()
    try:
        func(data)
    except NotImplementedError:
        return None
    return (time.perf_counter() - start) * 1000


for n in [500, 1000, 2000]:
    data = [random.randint(-100, 100) for _ in range(n)]
    row = [f"n = {n:>4}"]
    for label, func in [("暴力 O(n²)", brute_prefix), ("分治 O(n log n)", max_subarray_dc), ("Kadane O(n)", kadane)]:
        ms = timed(func, data)
        row.append(f"{label} {'（尚未完成）' if ms is None else f'{ms:8.2f} 毫秒'}")
    print("　".join(row))

# %% [markdown]
# ## 4. Strassen 矩陣乘法
#
# 把兩個 n × n 的矩陣各切成四塊 n/2 × n/2 的小矩陣：
#
# ```
# A = | A11 A12 |      B = | B11 B12 |
#     | A21 A22 |          | B21 B22 |
# ```
#
# 直接照定義做，需要 8 次小矩陣乘法（例如 C11 = A11·B11 + A12·B21），T(n) = 8T(n/2) + Θ(n²) = Θ(n³)，並沒有比較快。
# Strassen 的巧思是：先算出 7 個「組合過的乘積」，再用加減法拼回答案，於是 T(n) = 7T(n/2) + Θ(n²) = Θ(n^log₂7) ≈ Θ(n^2.81)。
#
# ```
# M1 = (A11 + A22)(B11 + B22)      C11 = M1 + M4 − M5 + M7
# M2 = (A21 + A22) B11             C12 = M3 + M5
# M3 = A11 (B12 − B22)             C21 = M2 + M4
# M4 = A22 (B21 − B11)             C22 = M1 − M2 + M3 + M6
# M5 = (A11 + A12) B22
# M6 = (A21 − A11)(B11 + B12)
# M7 = (A12 − A22)(B21 + B22)
# ```
#
# 不用背！這些式子的重點是「可以做到 7 次」，我們等一下會用數字驗證它真的對。
# 下面先準備好加法、減法、切塊和拼回去的小工具。

# %%
def mat_add(A, B):
    return [[x + y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_sub(A, B):
    return [[x - y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def naive_multiply(A, B):
    """照定義做的矩陣乘法，Θ(n³)。"""
    n, m, p = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def split(M):
    """把 n × n 的矩陣切成四塊。"""
    h = len(M) // 2
    return ([row[:h] for row in M[:h]], [row[h:] for row in M[:h]],
            [row[:h] for row in M[h:]], [row[h:] for row in M[h:]])


def join(C11, C12, C21, C22):
    """把四塊拼回一個矩陣。"""
    top = [r1 + r2 for r1, r2 in zip(C11, C12)]
    bottom = [r1 + r2 for r1, r2 in zip(C21, C22)]
    return top + bottom


# 先用一個 2 × 2 的例子，手動驗證 7 個乘積拼得回正確答案
A = [[1, 3], [7, 5]]
B = [[6, 8], [4, 2]]
a11, a12, a21, a22 = 1, 3, 7, 5
b11, b12, b21, b22 = 6, 8, 4, 2
m = [(a11 + a22) * (b11 + b22), (a21 + a22) * b11, a11 * (b12 - b22), a22 * (b21 - b11),
     (a11 + a12) * b22, (a21 - a11) * (b11 + b12), (a12 - a22) * (b21 + b22)]
print("M1～M7 =", m)
print("拼回來：", [[m[0] + m[3] - m[4] + m[6], m[2] + m[4]], [m[1] + m[3], m[0] - m[1] + m[2] + m[5]]])
print("照定義：", naive_multiply(A, B))

# %% [markdown]
# 現在請把它寫成遞迴：矩陣是 1 × 1 時直接相乘；否則切成四塊，算出 M1～M7（每一個都遞迴呼叫 `strassen`），再拼回 C。

# %% site
def strassen(A, B):
    """A、B 是 n × n 的方陣（n 是 2 的次方）。回傳 A × B，每一層只做 7 次遞迴乘法。"""
    n = len(A)
    if n == 1:
        return [[A[0][0] * B[0][0]]]
    A11, A12, A21, A22 = split(A)
    B11, B12, B21, B22 = split(B)
    ### BEGIN SOLUTION
    M1 = strassen(mat_add(A11, A22), mat_add(B11, B22))
    M2 = strassen(mat_add(A21, A22), B11)
    M3 = strassen(A11, mat_sub(B12, B22))
    M4 = strassen(A22, mat_sub(B21, B11))
    M5 = strassen(mat_add(A11, A12), B22)
    M6 = strassen(mat_sub(A21, A11), mat_add(B11, B12))
    M7 = strassen(mat_sub(A12, A22), mat_add(B21, B22))
    C11 = mat_add(mat_sub(mat_add(M1, M4), M5), M7)
    C12 = mat_add(M3, M5)
    C21 = mat_add(M2, M4)
    C22 = mat_add(mat_add(mat_sub(M1, M2), M3), M6)
    ### END SOLUTION
    return join(C11, C12, C21, C22)

# %%
def make_square_pair(rng):
    n = 2 ** rng.randint(0, 3)          # 1、2、4、8
    rand_matrix = lambda: [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
    return (rand_matrix(), rand_matrix())


check(strassen, [
    (([[3]], [[-4]]), [[-12]]),
    (([[1, 3], [7, 5]], [[6, 8], [4, 2]]), [[18, 14], [62, 66]]),
    (([[1, 0], [0, 1]], [[9, 8], [7, 6]]), [[9, 8], [7, 6]]),
])
check(strassen, random_cases(make_square_pair, naive_multiply, count=60))

# %% [markdown]
# 數一數「純量乘法」的次數：照定義是 n³，Strassen 是 7 的 log₂ n 次方。n 越大，差距越明顯。
# 不過在 Python 裡，Strassen 多出來的加減法和切塊很花時間，要到 n 很大才會真的比較快——這就是「漸近比較快」和「實際比較快」的差別。

# %%
for k in range(1, 8):
    n = 2 ** k
    print(f"n = {n:>3}：照定義 {n ** 3:>9,} 次乘法，Strassen {7 ** k:>9,} 次，比例 {7 ** k / n ** 3:.2f}")

big_a = [[random.randint(-9, 9) for _ in range(64)] for _ in range(64)]
big_b = [[random.randint(-9, 9) for _ in range(64)] for _ in range(64)]
for label, func in [("照定義", naive_multiply), ("Strassen", strassen)]:
    ms = timed(lambda d: func(*d), (big_a, big_b))
    print(f"64 × 64，{label}：{'（尚未完成）' if ms is None else f'{ms:.0f} 毫秒'}")

# %% [markdown]
# ## 5. 主定理的三種情況
#
# 遞迴式 T(n) = a·T(n/b) + Θ(n^d)（a ≥ 1、b > 1、d ≥ 0）。遞迴樹每往下一層，該層的總工作量會變成上一層的 a / b^d 倍：
#
# - a / b^d > 1：越往下越重，**葉子主導**，第一種情況，T(n) = Θ(n^(log_b a))。
# - a / b^d = 1：每一層一樣重，第二種情況，T(n) = Θ(n^d log n)。
# - a / b^d < 1：越往下越輕，**樹根主導**，第三種情況，T(n) = Θ(n^d)。
#
# 請寫 `master_case(a, b, d)`，回傳 1、2 或 3。提示：比較 `a` 和 `b ** d` 就好，不需要算 log。

# %%
def master_case(a, b, d):
    """T(n) = a T(n/b) + Θ(n^d)。回傳主定理的情況編號 1、2 或 3。"""
    ### BEGIN SOLUTION
    leaves_vs_root = b ** d
    if a > leaves_vs_root:
        return 1
    if a == leaves_vs_root:
        return 2
    return 3
    ### END SOLUTION

# %%
import math


def master_case_by_log(a, b, d):
    """另一種寫法：直接比較 log_b a 和 d（用來對答案）。"""
    c = math.log(a) / math.log(b)
    if abs(c - d) < 1e-9:
        return 2
    return 1 if c > d else 3


check(master_case, [
    ((2, 2, 1), 2),   # 合併排序
    ((1, 2, 0), 2),   # 二分搜尋
    ((8, 2, 2), 1),   # 樸素的分治矩陣乘法
    ((7, 2, 2), 1),   # Strassen
    ((2, 2, 2), 3),
    ((3, 4, 1), 3),
    ((4, 2, 2), 2),
    ((2, 4, 0.5), 2),
])
check(master_case, random_cases(lambda rng: (rng.randint(1, 16), rng.randint(2, 5), rng.randint(0, 3)), master_case_by_log))

# %%
def power(e):
    """把 n^e 寫得好讀一點。"""
    if e == 0:
        return "1"
    if e == 1:
        return "n"
    return f"n^{e:g}"


def theta_text(a, b, d):
    """把主定理的結論寫成文字。"""
    try:
        case = master_case(a, b, d)
    except NotImplementedError:
        return "（先完成 master_case）"
    if case == 1:
        c = math.log(a) / math.log(b)
        return f"Θ({power(round(c)) if abs(c - round(c)) < 1e-9 else f'n^{c:.3f}'})"
    if case == 2:
        return "Θ(log n)" if d == 0 else f"Θ({power(d)} log n)"
    return f"Θ({power(d)})"


for a, b, d, name in [(2, 2, 1, "合併排序"), (1, 2, 0, "二分搜尋"), (8, 2, 2, "樸素的分治矩陣乘法"), (7, 2, 2, "Strassen"), (3, 2, 1, "Karatsuba 大數乘法"), (2, 2, 2, "樹根主導的例子")]:
    recurrence = f"T(n) = {'' if a == 1 else a}T(n/{b}) + {power(d)}"
    print(f"{recurrence:<20} →  {theta_text(a, b, d):<14}（{name}）")

# %% [markdown]
# ## 6. 小實驗：遞迴樹的每一層，以及 T(2n) / T(n)
#
# 我們直接用遞迴算出 T(n)（T(1) = 1），列出每一層的工作量。再看看 n 變成兩倍時，T(n) 變成幾倍：
# Θ(n) 會趨近 2 倍、Θ(n log n) 稍微多於 2 倍、Θ(n²) 趨近 4 倍、Θ(n^log₂7) 趨近 7 倍。

# %%
def levels(a, b, d, n):
    """回傳遞迴樹每一層的總工作量（最後一層是葉子，每片葉子算 1）。"""
    out, count, size = [], 1, n
    while size > 1:
        out.append(count * size ** d)
        count, size = count * a, size // b
    out.append(count)
    return out


def T(a, b, d, n):
    return 1 if n <= 1 else a * T(a, b, d, n // b) + n ** d


for a, b, d in [(2, 2, 1), (8, 2, 2), (2, 2, 2)]:
    lv = levels(a, b, d, 64)
    heavy = "每一層都一樣重" if max(lv) == min(lv) else f"最重的是第 {lv.index(max(lv))} 層"
    print(f"T(n) = {a}T(n/{b}) + {power(d)}，n = 64：每一層 {lv}，{heavy}，總和 {sum(lv):,}")

print()
for a, b, d in [(2, 2, 1), (7, 2, 2), (2, 2, 2)]:
    ratios = [T(a, b, d, 2 * n) / T(a, b, d, n) for n in (2 ** 8, 2 ** 10, 2 ** 12)]
    print(f"T(n) = {a}T(n/{b}) + {power(d)}：T(2n)/T(n) = " + "、".join(f"{r:.3f}" for r in ratios))

# %% [markdown]
# 第一組（合併排序）每一層都是 64，一樣重；第二組越往下越重，最重的是葉子；第三組最重的是樹根。
# 比值也印證了主定理：第一組是 2 倍再多一點點（多出來的是 log n 的貢獻，而且會慢慢縮小），第二組趨近 7 倍，第三組趨近 4 倍。
#
# ## 接下來
#
# - LeetCode：[53. Maximum Subarray](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0053_maximum_subarray.py)、[50. Pow(x, n)](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0050_powx_n.py)（快速冪也是一種分治法：T(n) = T(n/2) + O(1)）
# - 下一本筆記本是 `ch05-probabilistic-analysis.ipynb`：用機率來分析演算法，並讓演算法自己擲骰子。
