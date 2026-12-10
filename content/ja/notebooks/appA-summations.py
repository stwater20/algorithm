# %% [markdown]
# # 付録 A：数列の和（Summations）
#
# 対応する記事：[数列の和（Summations）](https://algorithm.sectools.tw/ja/math/summations/)
#
# 1. 等差数列と等比数列：公式を自分で書いて、ループの結果と答え合わせ
# 2. 望遠鏡和：真ん中の項を 2 つずつ打ち消し合わせる
# 3. 小さな実験：調和級数・2 乗の和・ln n! を積分ではさむ
# 4. 練習：足りない数字を探す（LeetCode 268 のタイプ）
# 5. チャレンジ：奇数の長さの部分配列の和をすべて足す（LeetCode 1588 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. 等差数列と等比数列
#
# - 等差数列：初項 `first`、公差 `diff`、全部で `count` 項。「両端をペアにする」と、最初の項と最後の項、2 番目と最後から 2 番目、……とどの組も同じ大きさになるので、
#   和 = (初項 + 末項) × 項数 ÷ 2 です。
# - 等比数列：1 + x + x² + … + xⁿ（全部で n + 1 項）。x を掛けてから元の式を引くと、真ん中がすべて打ち消し合って、
#   (xⁿ⁺¹ − 1) / (x − 1) になります。x = 1 のときは別に扱うのを忘れずに（そのときはどの項も 1 です）。
#
# ここでは分数を `Fraction` で表すので、計算結果は正確で、浮動小数点の誤差はありません。

# %%
from fractions import Fraction

# %% site
def arithmetic_sum(first, diff, count):
    """first + (first + diff) + … を全部で count 項足した和。ループは使えません。"""
    ### BEGIN SOLUTION
    if count == 0:
        return 0
    last = first + (count - 1) * diff
    return (first + last) * count // 2     # (初項 + 末項) × 項数 ÷ 2。整数なら必ず割り切れる
    ### END SOLUTION


def geometric_sum(x, n):
    """1 + x + x² + … + xⁿ（n ≥ 0）。x は整数でも Fraction でもかまいません。ループは使えません。"""
    ### BEGIN SOLUTION
    if x == 1:
        return n + 1                       # どの項も 1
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
# アルゴリズムでとてもよく使う結論があります。0 < x < 1 のとき、無限等比級数 1 + x + x² + … = 1 / (1 − x) です。
# たとえば 1 + 1/2 + 1/4 + … = 2 で、何項足しても 2 を超えません。「各段の仕事量が半分ずつになるなら、合計は最初の段の定数倍にすぎない」理由はここにあります。

# %%
try:
    for n in [1, 2, 5, 10, 20]:
        print(f"1 + 1/2 + … + (1/2)^{n:<2} = {float(geometric_sum(Fraction(1, 2), n)):.6f}")
except NotImplementedError:
    print("✏️ 先に上の geometric_sum を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 2. 望遠鏡和（telescoping）
#
# 1/(k(k + 1)) は 1/k − 1/(k + 1) に分けられます。k = 1 から n まで全部足すと、真ん中の項が 2 つずつ打ち消し合い、最初と最後だけが残ります。
# `sum_inverse_products(n)` を公式で書いてください（ループは使えません）。戻り値は Fraction です。

# %%
def sum_inverse_products(n):
    """1/(1·2) + 1/(2·3) + … + 1/(n(n + 1)) を、望遠鏡和で正確な分数として計算します。"""
    ### BEGIN SOLUTION
    return Fraction(1) - Fraction(1, n + 1)    # 最初は 1/1、最後は 1/(n + 1)
    ### END SOLUTION

# %%
check(sum_inverse_products, [((1,), Fraction(1, 2)), ((2,), Fraction(2, 3)), ((99,), Fraction(99, 100))])
check(sum_inverse_products, random_cases(
    lambda rng: (rng.randint(1, 300),),
    lambda n: sum(Fraction(1, k * (k + 1)) for k in range(1, n + 1)),
))

# %% [markdown]
# ## 3. 小さな実験：和を積分ではさむ
#
# f が増加関数なら、各項 f(k) は 2 つの積分の間にはさめます：k − 1 から k までの ∫ ≤ f(k) ≤ k から k + 1 までの ∫。
# 全部足せば、和全体の上界と下界が得られます。減少関数（たとえば 1/x）では向きが逆になります。

# %%
import math

print("調和級数 Hₙ = 1 + 1/2 + … + 1/n：")
for n in [10, 100, 1000, 10000]:
    H = sum(1 / k for k in range(1, n + 1))
    print(f"   n = {n:>5}：ln(n + 1) = {math.log(n + 1):7.4f} ≤ Hₙ = {H:7.4f} ≤ 1 + ln n = {1 + math.log(n):7.4f}")

print("2 乗の和 1² + 2² + … + n²：")
for n in [10, 100, 1000]:
    S = sum(k * k for k in range(1, n + 1))
    print(f"   n = {n:>4}：n³/3 = {n ** 3 / 3:14,.0f} ≤ {S:14,} ≤ ((n + 1)³ − 1)/3 = {((n + 1) ** 3 - 1) / 3:14,.0f}")

print("ln n! = ln 1 + ln 2 + … + ln n：")
for n in [10, 100, 1000]:
    L = sum(math.log(k) for k in range(1, n + 1))
    print(f"   n = {n:>4}：n ln n − n + 1 = {n * math.log(n) - n + 1:9.2f} ≤ {L:9.2f} ≤ (n + 1) ln(n + 1) − n = {(n + 1) * math.log(n + 1) - n:9.2f}")

# %% [markdown]
# 3 組とも上界と下界が「同じオーダー」なので、漸近的な結論がすぐに得られます：Hₙ = Θ(log n)、Σk² = Θ(n³)、log n! = Θ(n log n)。
#
# **入れ子のループは、実は和の計算です。** たとえば次のコードでは、内側のループは i 回目に n − i 回まわるので、合計は n + (n − 1) + … + 1 = n(n + 1)/2 回です。

# %%
def count_inner_steps(n):
    steps = 0
    for i in range(n):
        for j in range(i, n):
            steps += 1
    return steps


for n in [5, 10, 100]:
    print(f"n = {n:>3}：実際にまわった回数 {count_inner_steps(n):>5}、公式 n(n + 1)/2 = {n * (n + 1) // 2:>5}")

# %% [markdown]
# ## 4. 練習：足りない数字を探す
#
# あるリストには、0、1、2、…、n の n + 1 個の数のうち n 個が入っています（どれも 1 回まで、順番はばらばら）。ちょうど 1 つだけ足りません。どれが足りないかを見つけてください。
# ソートもせず、集合も使いません。0 + 1 + … + n の合計は等差数列の公式ですぐに計算できるので、そこからリストの合計を引けば答えです。O(n) 時間、追加の領域は O(1) です。
#
# これは LeetCode [268. Missing Number](https://leetcode.com/problems/missing-number/) のタイプの問題です。

# %%
def missing_number(nums):
    """nums は 0～n から数を 1 つ抜いたもの（n = len(nums)）。抜けている数を返します。"""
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
# ## 5. チャレンジ：奇数の長さの部分配列の和をすべて足す
#
# リストが 1 つ与えられます。「長さが奇数の連続した部分配列」すべてについて、その和を全部足し合わせてください。力ずくで部分配列を全部並べると O(n³) か O(n²) かかります。
#
# 別の角度から数えてみましょう。**各要素 a[i] は何回足されるでしょうか？** 位置 i を含む部分配列は、左端の選び方が i + 1 通り、右端の選び方が n − i 通りで、
# 全部で (i + 1)(n − i) 個あります。そのうち長さが奇数のものは、ちょうど「半分を切り上げた数」、つまり ((i + 1)(n − i) + 1) // 2 個です。
# 各要素にその回数を掛けて足せば、O(n) で済みます。
#
# これは LeetCode [1588. Sum of All Odd Length Subarrays](https://leetcode.com/problems/sum-of-all-odd-length-subarrays/) のタイプの問題です。
# この「各要素が何回効いているかを数える」というテクニックは、和の問題の多くで役に立ちます。

# %%
def odd_length_subarray_sum(a):
    """a の長さが奇数の連続した部分配列すべてについて、その和を合計して返します。O(n) の「寄与」の考え方で書いてください。"""
    ### BEGIN SOLUTION
    n = len(a)
    total = 0
    for i, x in enumerate(a):
        containing = (i + 1) * (n - i)          # 位置 i を含む部分配列の個数
        total += x * ((containing + 1) // 2)    # そのうち長さが奇数のものの個数
    return total
    ### END SOLUTION

# %%
def odd_brute(a):
    n = len(a)
    return sum(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1) if (j - i) % 2 == 1)


check(odd_length_subarray_sum, [(([],), 0), (([5],), 5), (([1, 2],), 3), (([1, 4, 2, 5, 3],), 58), (([7, 7, 7],), 42)])
check(odd_length_subarray_sum, random_cases(lambda rng: ([rng.randint(-20, 20) for _ in range(rng.randint(0, 25))],), odd_brute))

# %% [markdown]
# なぜ奇数の長さのものが、ちょうど「半分を切り上げた数」になるのでしょうか。位置 i を固定すると、部分配列は左に 0～i マス（L = i + 1 通り）、右に 0～n − 1 − i マス（R = n − i 通り）伸ばせます。
# 長さは「左に伸ばした数 + 右に伸ばした数 + 1」なので、左右に伸ばした数の偶奇がそろうときだけ、長さが奇数になります。
#
# - L が偶数なら、左に「偶数マス伸ばす」選び方と「奇数マス伸ばす」選び方は同じ数だけあるので、右をどう選んでも、偶奇がそろうのはちょうど半分です。R が偶数のときも同じです。
# - L と R がどちらも奇数なら、どちらの側も「偶数マス伸ばす」ほうが 1 通り多いので、数は (LR + 1)/2 となり、半分より 1 つ多くなります。
#
# 2 つの場合を合わせると (LR + 1) // 2 です。小さな練習として、n = 5、i = 1 で自分で数えてみましょう（L = 2、R = 4。この位置を含む部分配列は 8 個、そのうち奇数の長さのものは 4 個です）。
#
# ## 次に進むには
#
# - 関連する記事：[分割統治法](https://algorithm.sectools.tw/ja/basics/divide-and-conquer/)（再帰木の各段を足し合わせるのは、和の問題そのものです）
# - 次のノートブックは `appB-sets.ipynb` です：集合・関係・関数・グラフ・木。
