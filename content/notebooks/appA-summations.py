# %% [markdown]
# # 附錄 A：求和（Summations）
#
# 搭配網站文章：[求和](https://algorithm.sectools.tw/math/summations/)
#
# 1. 等差與等比：自己寫公式，再和迴圈對答案
# 2. 伸縮和：讓中間的項兩兩抵消
# 3. 小實驗：用積分夾住調和級數、平方和與 ln n!
# 4. 練習：缺少的那個數字（LeetCode 268 題型）
# 5. 挑戰：所有奇數長度子陣列的總和（LeetCode 1588 題型）

# %% [include] _check.py

# %% [markdown]
# ## 1. 等差與等比
#
# - 等差級數：首項 `first`、公差 `diff`、一共 `count` 項。把它「頭尾配對」：第一項加最後一項、第二項加倒數第二項……每一對都一樣大，
#   所以總和 = (首項 + 末項) × 項數 ÷ 2。
# - 等比級數：1 + x + x² + … + xⁿ（一共 n + 1 項）。把它乘上 x 再減掉自己，中間全部抵消，
#   得到 (xⁿ⁺¹ − 1) / (x − 1)。別忘了 x = 1 的時候要另外處理（這時候每一項都是 1）。
#
# 這裡用 `Fraction` 表示分數，算出來的答案是精確的，不會有浮點數的誤差。

# %%
from fractions import Fraction

# %% site
def arithmetic_sum(first, diff, count):
    """first + (first + diff) + … 一共 count 項的總和。不能用迴圈。"""
    ### BEGIN SOLUTION
    if count == 0:
        return 0
    last = first + (count - 1) * diff
    return (first + last) * count // 2     # (首項 + 末項) × 項數 ÷ 2，整數時一定整除
    ### END SOLUTION


def geometric_sum(x, n):
    """1 + x + x² + … + xⁿ（n ≥ 0）。x 可以是整數或 Fraction。不能用迴圈。"""
    ### BEGIN SOLUTION
    if x == 1:
        return n + 1                       # 每一項都是 1
    return Fraction(x ** (n + 1) - 1) / (x - 1)
    ### END SOLUTION

# %%
check(arithmetic_sum, [((1, 1, 100), 5050), ((3, 4, 5), 55), ((10, -3, 4), 22), ((7, 0, 6), 42), ((5, 2, 0), 0), ((1, 1, 1), 1)])
check(arithmetic_sum, random_cases(
    lambda rng: (rng.randint(-50, 50), rng.randint(-10, 10), rng.randint(0, 40)),
    lambda first, diff, count: sum(first + k * diff for k in range(count)),
))
check(geometric_sum, [((2, 0), 1), ((2, 3), 15), ((1, 9), 10), ((Fraction(1, 2), 3), Fraction(15, 8)), ((-1, 4), 1), ((3, 4), 121)])
check(geometric_sum, random_cases(
    lambda rng: (Fraction(rng.randint(-5, 5), rng.randint(1, 4)), rng.randint(0, 12)),
    lambda x, n: sum(Fraction(x) ** k for k in range(n + 1)),
))

# %% [markdown]
# 一個在演算法裡很常用的結論：當 0 < x < 1 時，無窮等比級數 1 + x + x² + … = 1 / (1 − x)。
# 例如 1 + 1/2 + 1/4 + … = 2：不管加多少項，都不會超過 2。這就是「每層工作量減半，總和只是第一層的常數倍」背後的原因。

# %%
try:
    for n in [1, 2, 5, 10, 20]:
        print(f"1 + 1/2 + … + (1/2)^{n:<2} = {float(geometric_sum(Fraction(1, 2), n)):.6f}")
except NotImplementedError:
    print("✏️ 先完成上面的 geometric_sum，再回來執行這一格。")

# %% [markdown]
# ## 2. 伸縮和（telescoping）
#
# 1/(k(k + 1)) 可以拆成 1/k − 1/(k + 1)。把 k = 1 到 n 全部加起來，中間的項兩兩抵消，只剩下頭和尾。
# 請寫出 `sum_inverse_products(n)` 的公式版（不能用迴圈），回傳 Fraction。

# %%
def sum_inverse_products(n):
    """1/(1·2) + 1/(2·3) + … + 1/(n(n + 1))，用伸縮和算出精確的分數。"""
    ### BEGIN SOLUTION
    return Fraction(1) - Fraction(1, n + 1)    # 頭是 1/1，尾是 1/(n + 1)
    ### END SOLUTION

# %%
check(sum_inverse_products, [((1,), Fraction(1, 2)), ((2,), Fraction(2, 3)), ((99,), Fraction(99, 100))])
check(sum_inverse_products, random_cases(
    lambda rng: (rng.randint(1, 300),),
    lambda n: sum(Fraction(1, k * (k + 1)) for k in range(1, n + 1)),
))

# %% [markdown]
# ## 3. 小實驗：用積分夾住一個和
#
# 如果 f 是遞增的，每一項 f(k) 可以夾在兩段積分中間：∫ 從 k − 1 到 k ≤ f(k) ≤ ∫ 從 k 到 k + 1。
# 全部加起來，就得到整個和的上下界。遞減的 f（例如 1/x）方向相反。

# %%
import math

print("調和級數 Hₙ = 1 + 1/2 + … + 1/n：")
for n in [10, 100, 1000, 10000]:
    H = sum(1 / k for k in range(1, n + 1))
    print(f"   n = {n:>5}：ln(n + 1) = {math.log(n + 1):7.4f} ≤ Hₙ = {H:7.4f} ≤ 1 + ln n = {1 + math.log(n):7.4f}")

print("平方和 1² + 2² + … + n²：")
for n in [10, 100, 1000]:
    S = sum(k * k for k in range(1, n + 1))
    print(f"   n = {n:>4}：n³/3 = {n ** 3 / 3:14,.0f} ≤ {S:14,} ≤ ((n + 1)³ − 1)/3 = {((n + 1) ** 3 - 1) / 3:14,.0f}")

print("ln n! = ln 1 + ln 2 + … + ln n：")
for n in [10, 100, 1000]:
    L = sum(math.log(k) for k in range(1, n + 1))
    print(f"   n = {n:>4}：n ln n − n + 1 = {n * math.log(n) - n + 1:9.2f} ≤ {L:9.2f} ≤ (n + 1) ln(n + 1) − n = {(n + 1) * math.log(n + 1) - n:9.2f}")

# %% [markdown]
# 三組上下界都「同一個量級」，所以可以直接得到漸近的結論：Hₙ = Θ(log n)、Σk² = Θ(n³)、log n! = Θ(n log n)。
#
# **巢狀迴圈其實就是求和。** 例如下面這段程式，內層迴圈第 i 輪跑 n − i 次，總次數是 n + (n − 1) + … + 1 = n(n + 1)/2。

# %%
def count_inner_steps(n):
    steps = 0
    for i in range(n):
        for j in range(i, n):
            steps += 1
    return steps


for n in [5, 10, 100]:
    print(f"n = {n:>3}：實際跑了 {count_inner_steps(n):>5} 次，公式 n(n + 1)/2 = {n * (n + 1) // 2:>5}")

# %% [markdown]
# ## 4. 練習：缺少的那個數字
#
# 一個 list 裡放了 0、1、2、…、n 這 n + 1 個數字中的 n 個（每個最多出現一次、順序打亂），剛好少了一個。找出少的是哪一個。
# 不要排序、不要用集合：0 + 1 + … + n 的總和可以用等差級數的公式直接算出來，減掉 list 的總和就是答案。O(n) 時間、O(1) 額外空間。
#
# 這是 LeetCode [268. Missing Number](https://leetcode.com/problems/missing-number/) 的題型。

# %%
def missing_number(nums):
    """nums 是 0～n 少了一個數字的結果（n = len(nums)）。回傳少掉的那一個。"""
    ### BEGIN SOLUTION
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)
    ### END SOLUTION

# %%
def make_missing_case(rng):
    n = rng.randint(1, 50)
    nums = list(range(n + 1))
    nums.remove(rng.randint(0, n))
    rng.shuffle(nums)
    return (nums,)


check(missing_number, [(([1],), 0), (([0],), 1), (([3, 0, 1],), 2), (([0, 1, 2, 3, 5, 6, 4, 8, 9],), 7)])
check(missing_number, random_cases(make_missing_case, lambda nums: next(x for x in range(len(nums) + 1) if x not in nums)))

# %% [markdown]
# ## 5. 挑戰：所有奇數長度子陣列的總和
#
# 給一個 list，把所有「長度是奇數的連續子陣列」的總和全部加起來。暴力法要列出所有子陣列，O(n³) 或 O(n²)。
#
# 換個角度數：**每個元素 a[i] 會被加幾次？** 包含位置 i 的子陣列，左端點有 i + 1 種選法、右端點有 n − i 種選法，
# 一共 (i + 1)(n − i) 個子陣列；其中長度是奇數的，剛好佔「一半，四捨五入往上」，也就是 ((i + 1)(n − i) + 1) // 2 個。
# 把每個元素乘上它的次數再加起來，就是 O(n)。
#
# 這是 LeetCode [1588. Sum of All Odd Length Subarrays](https://leetcode.com/problems/sum-of-all-odd-length-subarrays/) 的題型。
# 這種「換成數每個元素貢獻幾次」的技巧，在很多求和題都會用到。

# %%
def odd_length_subarray_sum(a):
    """回傳 a 的所有奇數長度連續子陣列的總和的總和。請用 O(n) 的「貢獻」寫法。"""
    ### BEGIN SOLUTION
    n = len(a)
    total = 0
    for i, x in enumerate(a):
        containing = (i + 1) * (n - i)          # 包含位置 i 的子陣列個數
        total += x * ((containing + 1) // 2)    # 其中長度是奇數的個數
    return total
    ### END SOLUTION

# %%
def odd_brute(a):
    n = len(a)
    return sum(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1) if (j - i) % 2 == 1)


check(odd_length_subarray_sum, [(([],), 0), (([5],), 5), (([1, 2],), 3), (([1, 4, 2, 5, 3],), 58), (([7, 7, 7],), 42)])
check(odd_length_subarray_sum, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(0, 25))],), odd_brute))

# %% [markdown]
# 為什麼奇數長度剛好是「一半往上取整」？固定位置 i，子陣列往左延伸 0～i 格（L = i + 1 種）、往右延伸 0～n − 1 − i 格（R = n − i 種），
# 長度是「左延伸 + 右延伸 + 1」，所以左右延伸的格數奇偶相同時，長度才是奇數。
#
# - 如果 L 是偶數，左邊「延伸偶數格」和「延伸奇數格」的選法一樣多，不管右邊怎麼選，奇偶相同的剛好一半。R 是偶數時也一樣。
# - 如果 L 和 R 都是奇數，兩邊都是「延伸偶數格」多一種，算出來是 (LR + 1)/2，比一半多一個。
#
# 兩種情況合起來，就是 (LR + 1) // 2。小練習：用 n = 5、i = 1 自己數數看（L = 2、R = 4，包含它的子陣列有 8 個，奇數長度的有 4 個）。
#
# ## 接下來
#
# - 相關的網站文章：[分治法](https://algorithm.sectools.tw/basics/divide-and-conquer/)（遞迴樹的每一層加起來，就是一個求和問題）
# - 下一本筆記本是 `appB-sets.ipynb`：集合、關係、函數、圖與樹。
