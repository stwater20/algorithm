# %% [markdown]
# # 整数論のアルゴリズム（Number-Theoretic Algorithms）
#
# 対応する記事：[整数論のアルゴリズム](https://algorithm.sectools.tw/ja/topics/number-theory/)
#
# 1. まず、ユークリッドの互除法が問題を一歩ずつ小さくしていく様子を見る
# 2. `extended_gcd` を自分で書く：拡張ユークリッドの互除法。ついでに逆元も求まる
# 3. `mod_pow` を自分で書く：繰り返し二乗法（CPE＝台湾の大学生向けプログラミング能力検定で出題された UVa 374 のタイプ）
# 4. `crt` を自分で書く：中国剰余定理
# 5. チャレンジ：エラトステネスのふるいで素数を数える（LeetCode 204、CPE で出題された UVa 10235 のタイプ）
# 6. 小さな実験：互除法がいちばん苦労するフィボナッチ数、ミラー–ラビン素数判定法、おもちゃ版 RSA

# %% [include] _check.py

# %% [markdown]
# ## 1. ユークリッドの互除法は何をしているのか
#
# 「大きいほうを小さいほうで割り、大きいほうを余りに置き換える」ことを、余りが 0 になるまでくり返します。最後の 0 でない割る数が、最大公約数です。
# 1 行ごとに、問題を「もっと小さいのに答えは同じ」問題に置き換えています。

# %%
def gcd_trace(a, b):
    print(f"gcd({a}, {b}) を求める")
    while b:
        q, r = divmod(a, b)
        print(f"  {a} = {q} × {b} + {r}  →  gcd({b}, {r}) を求めることにする")
        a, b = b, r
    print(f"  余りが 0 になったので、答えは {a}")
    return a


gcd_trace(1428, 390)

# %% [markdown]
# ## 2. 拡張ユークリッドの互除法
#
# d = gcd(a, b) に加えて、`a * x + b * y == d` を満たす 2 つの整数 x、y もほしいとします。
#
# 再帰の考え方：`b * x1 + (a % b) * y1 == d` がもうわかっているなら、`a % b == a - (a // b) * b` なので、これを代入して整理すると、
# `a * y1 + b * (x1 - (a // b) * y1) == d` が得られます。いちばん下の段 b = 0 では `a * 1 + 0 * 0 == a` なので、そのまま `(a, 1, 0)` を返します。
#
# `extended_gcd(a, b)` を書いてください。`(d, x, y)` を返します。a、b はどちらも 0 以上の整数です。

# %% site
def extended_gcd(a, b):
    """(d, x, y) を返す。ただし d = gcd(a, b) で、a * x + b * y == d。"""
    ### BEGIN SOLUTION
    if b == 0:
        return a, 1, 0                      # a·1 + 0·0 = a
    d, x1, y1 = extended_gcd(b, a % b)     # b·x1 + (a mod b)·y1 = d
    return d, y1, x1 - (a // b) * y1        # a mod b = a − ⌊a/b⌋·b を代入して整理する
    ### END SOLUTION


def mod_inverse(a, n):
    """法 n における a の乗法逆元（0 から n − 1 の間）を返す。存在しなければ None を返す。"""
    d, x, _ = extended_gcd(a % n, n)
    return x % n if d == 1 else None

# %% [markdown]
# x と y の答えはひと通りではないので、テストは特定の数を求めず、2 つのことを確かめます。d が本当に最大公約数であること、そして `a * x + b * y == d` であることです。

# %%
import math


def extended_gcd_ok(a, b):
    d, x, y = extended_gcd(a, b)
    return d == math.gcd(a, b) and a * x + b * y == d


check(extended_gcd_ok, [((240, 46), True), ((46, 240), True), ((17, 5), True), ((0, 9), True), ((9, 0), True),
                        ((89, 55), True), ((12, 12), True), ((1, 1), True)], name="extended_gcd")
check(extended_gcd_ok, random_cases(lambda rng: (rng.randint(0, 10**6), rng.randint(0, 10**6)), lambda a, b: True),
      name="extended_gcd")
check(mod_inverse, [((3, 7), 5), ((10, 17), 12), ((4, 8), None), ((1, 2), 1)])
check(mod_inverse, random_cases(lambda rng: (rng.randint(1, 200), rng.randint(2, 200)),
                                lambda a, n: next((x for x in range(n) if a * x % n == 1), None)))

# %% [markdown]
# ## 3. 繰り返し二乗法
#
# a の e 乗を n で割った余りを求めたいとき、本当に e − 1 回掛けてはいけません。e を 2 進数で書き、最下位ビットから見ていきます。
# `base` を用意して最初は a とし、1 ビット見終わるごとに 2 乗します（a、a²、a⁴、a⁸……）。1 のビットに出会ったら、そのときの `base` を答えに掛けます。
# 各ステップで mod n をとるのを忘れなければ、数が大きくなりすぎることはありません。
#
# `mod_pow(a, e, n)` を書いてください。組み込みの `pow(a, e, n)` を直接呼ばないでください（テストはそれを使って答え合わせをします）。n ≥ 1 です。

# %% site
def mod_pow(a, e, n):
    """a の e 乗を n で割った余りを返す（e ≥ 0、n ≥ 1）。掛け算は O(log e) 回だけ。"""
    ### BEGIN SOLUTION
    result = 1 % n                  # n = 1 のとき、どんな数も 1 で割った余りは 0
    base = a % n
    while e > 0:
        if e & 1:                   # このビットが 1：いまの base を答えに掛ける
            result = result * base % n
        base = base * base % n      # base は順に a、a²、a⁴、a⁸……
        e >>= 1
    return result
    ### END SOLUTION

# %%
check(mod_pow, [((2, 10, 1000), 24), ((7, 0, 13), 1), ((0, 0, 7), 1), ((5, 3, 1), 0), ((3, 200, 13), pow(3, 200, 13)),
                ((2147483647, 2147483647, 46337), pow(2147483647, 2147483647, 46337))])
check(mod_pow, random_cases(lambda rng: (rng.randint(0, 10**9), rng.randint(0, 10**9), rng.randint(1, 10**9)), pow))

# %% [markdown]
# これがまさに、CPE で出題された [UVa 374 Big Mod](https://onlinejudge.org/external/3/374.pdf) の核心です。底も指数も 20 億を超えることがあり、
# 1 回ずつ掛けていては絶対に間に合いませんが、繰り返し二乗法なら 30 数ステップで済みます。
# 完全な解法は[こちら](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva374_big_mod.py)にあります（私たちの解法、コメントは繁体字中国語）。
#
# ## 4. 中国剰余定理
#
# 「3 で割ると 2 余り、5 で割ると 3 余り、7 で割ると 2 余る数は何か？」法がどの 2 つも互いに素なら、答えは 0 から 3 × 5 × 7 − 1 の間にちょうど 1 つあります。
#
# 組み立て方：各法 mᵢ について、Mᵢ = M / mᵢ（ほかの法の積）とし、法 mᵢ における Mᵢ の逆元 tᵢ を求めます。
# すると rᵢ · Mᵢ · tᵢ という項は「mᵢ で割ると rᵢ 余り、ほかの法ではどれも割り切れる」ものになります。全部足して mod M をとれば答えです。
#
# `crt(remainders, moduli)` を書いてください。`(x, M)` を返します。x は 0 ≤ x < M の範囲にある答え、M はすべての法の積です。
# 上の `mod_inverse` をそのまま使ってかまいません（そのため、先に 2 節の `extended_gcd` を完成させておく必要があります）。

# %%
def crt(remainders, moduli):
    """moduli はどの 2 つも互いに素。(x, M) を返す。x はすべての i で x % moduli[i] == remainders[i] を満たし、0 <= x < M。"""
    ### BEGIN SOLUTION
    M = 1
    for m in moduli:
        M *= m
    x = 0
    for r, m in zip(remainders, moduli):
        Mi = M // m                     # ほかの法の積：ほかの法ではどれも割り切れる
        ti = mod_inverse(Mi, m)         # Mi·ti を m で割ると 1 余るようにする
        x += r * Mi * ti
    return x % M, M
    ### END SOLUTION

# %%
def make_crt_case(rng):
    moduli = []
    while len(moduli) < rng.randint(1, 4):
        m = rng.randint(2, 15)
        if all(math.gcd(m, k) == 1 for k in moduli):
            moduli.append(m)
    return ([rng.randint(0, m - 1) for m in moduli], moduli)


def crt_brute(remainders, moduli):
    M = math.prod(moduli)
    x = next(x for x in range(M) if all(x % m == r for r, m in zip(remainders, moduli)))
    return (x, M)


check(crt, [(([2, 3, 2], [3, 5, 7]), (23, 105)), (([1], [4]), (1, 4)), (([0, 0], [4, 9]), (0, 36)), (([3, 4], [4, 9]), (31, 36))])
check(crt, random_cases(make_crt_case, crt_brute))

# %% [markdown]
# ## 5. チャレンジ：エラトステネスのふるい
#
# 問題ではよく、「たくさんの」数が素数かどうかを判定させられます。1 つずつ試し割りするのは遅すぎるので、0 から n までの答えを一度に全部求めてしまいましょう。
# 「素数かどうか」のマスを一列に用意し、2 から始めて、まだ消されていない数 p に出会ったらそれは素数なので、続けて p²、p² + p、p² + 2p……を全部消します。
# （p² より小さい倍数は、もっと小さい素数ですでに消されています。）
#
# `count_primes(n)` を書いてください。n **より小さい**素数の個数を返します。これはそのまま LeetCode
# [204. Count Primes](https://leetcode.com/problems/count-primes/) です。CPE の [UVa 10235 Simply Emirp](https://onlinejudge.org/external/102/10235.pdf)
# も、まず素数表をふるいで作ってから、「逆から書いても素数か」を判定します。n は 500 万にもなりうるので、数秒以内に終わるようにしてください。

# %%
def count_primes(n):
    """n より小さい素数の個数を返す。"""
    ### BEGIN SOLUTION
    if n < 3:
        return 0
    is_prime = bytearray([1]) * n         # is_prime[k] は k が素数かどうかを表す
    is_prime[0] = is_prime[1] = 0
    p = 2
    while p * p < n:
        if is_prime[p]:
            # p² から始めて、p マスおきに消す（スライスで一度に処理するとループよりずっと速い）
            is_prime[p * p::p] = bytes(len(range(p * p, n, p)))
        p += 1
    return sum(is_prime)
    ### END SOLUTION

# %%
def count_primes_brute(n):
    return sum(1 for k in range(2, n) if all(k % d for d in range(2, math.isqrt(k) + 1)))


check(count_primes, [((0,), 0), ((1,), 0), ((2,), 0), ((3,), 1), ((10,), 4), ((11,), 4), ((12,), 5), ((100,), 25)])
check(count_primes, random_cases(lambda rng: (rng.randint(0, 2000),), count_primes_brute, count=60))

# %%
import time

try:
    start = time.perf_counter()
    result = count_primes(5_000_000)
    print(f"500 万より小さい素数は {result:,} 個、かかった時間は {(time.perf_counter() - start) * 1000:.0f} ミリ秒")
except NotImplementedError:
    print("✏️ 先に上の count_primes を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 6. 小さな実験
#
# ### 6.1 互除法がいちばん苦労するフィボナッチ数
#
# 隣り合う 2 つのフィボナッチ数では、どの割り算でも商が 1 になり、問題の縮み方がいちばん遅くなります。それでも、ステップ数は数の「桁数」に比例するだけです。

# %%
def euclid_steps(a, b):
    steps = 0
    while b:
        a, b = b, a % b
        steps += 1
    return steps


fib = [1, 1]
while len(fib) < 40:
    fib.append(fib[-1] + fib[-2])
rng = random.Random(31)
for k in [10, 20, 30, 39]:
    a, b = fib[k], fib[k - 1]
    worst_random = max(euclid_steps(rng.randint(1, a), rng.randint(1, a)) for _ in range(2000))
    print(f"F({k + 1}) = {a:>12,}：隣り合うフィボナッチ数は {euclid_steps(a, b):>2} ステップ。同じ大きさのランダムな 2000 組では、多くても {worst_random:>2} ステップ")

# %% [markdown]
# ### 6.2 ミラー–ラビン素数判定法
#
# 100 桁を超える数が素数かどうかを判定するのに、試し割りはまったく使えません。ミラー–ラビン法は、フェルマーの小定理の「強化版」を使います。
# n − 1 を 2ˢ · d（d は奇数）と書き、底 a をひとつ選んで、a の d 乗、2d 乗、4d 乗……という数の列（どれも mod n をとる）を見ます。
# n が素数なら、この列は最初から 1 であるか、1 になる前に必ず n − 1 が現れるかのどちらかです。これに反していれば、n は**必ず**合成数です。
#
# 下では最初の 12 個の素数を底に使います。3.3 × 10²⁴ より小さい n なら、この底の組で間違えないことが保証されています。もっと大きな数では代わりにランダムな底を使い、誤りの確率をきわめて小さく抑えます。

# %% site
def is_probable_prime(n):
    """ミラー–ラビン素数判定法。n < 3.3 × 10²⁴ なら答えは必ず正しい。"""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:                   # n − 1 = 2^s · d、d は奇数
        d //= 2
        s += 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue                    # この底では問題が見つからなかった
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False                # n − 1 が一度も現れなかった：n は必ず合成数
    return True

# %%
small_primes = {k for k in range(2, 20000) if all(k % d for d in range(2, math.isqrt(k) + 1))}
agree = all(is_probable_prime(k) == (k in small_primes) for k in range(20000))
print("0 から 19999 まで試し割りと照合：", "すべて一致 ✓" if agree else "一致しないものがあります")
for n in [561, 1105, 2**61 - 1, 2**89 - 1, 2**89 + 1, 10**18 + 9]:
    print(f"{n:>30,} {'は素数' if is_probable_prime(n) else 'は合成数'}")

# %% [markdown]
# 561 と 1105 は「カーマイケル数」（Carmichael number）です。合成数なのに、単純なフェルマーテストはだませてしまいます。ミラー–ラビン法はひと目で見破りました。
#
# ### 6.3 おもちゃ版 RSA
#
# 自分で書いた `mod_inverse` と `mod_pow` を使って、鍵のペアを自分の手で作ってみましょう。ここでの素数はとても小さく、流れを理解するためだけのものです。
# 実際のシステムでは数千ビットの素数を使い、暗号化の前にランダムなパディング（padding）を加えます。このコードで本物の秘密を守ろうとしないでください。

# %%
try:
    p, q, e = 1009, 2003, 17
    n, phi = p * q, (p - 1) * (q - 1)
    d = mod_inverse(e, phi)
    print(f"公開鍵 (e, n) = ({e}, {n})、秘密鍵 d = {d}。検算 e × d mod φ = {e * d % phi}")
    for m in [42, 2024, 1234567]:
        c = mod_pow(m, e, n)
        back = mod_pow(c, d, n)
        print(f"  平文 {m:>8} → 暗号文 {c:>8} → 復号 {back:>8} {'✓' if back == m else '✗'}")
except NotImplementedError:
    print("✏️ 先に上の extended_gcd と mod_pow を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 次に学ぶこと
#
# - CPE の問題：[UVa 374 Big Mod の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva374_big_mod.py)、[UVa 10235 Simply Emirp の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10235_simply_emirp.py)（私たちの解法、コメントは繁体字中国語）
# - LeetCode：[204. Count Primes](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0204_count_primes.py)（私たちの解法、コメントは繁体字中国語）
# - 次のノートブックは `ch32-string-matching.ipynb` です：長いテキストの中から、短いパターンを速く見つけます。
