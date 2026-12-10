# %% [markdown]
# # 計算量：ステップを数え、時間を測る
#
# 対応する記事：[実行時間の特徴づけ：直感から O・Ω・Θ へ](https://algorithm.sectools.tw/ja/basics/big-o/)
#
# 記事では、ストップウォッチで測るよりも「データが増えたとき、ステップ数がどう増えていくか」のほうが大事だと説明しました。このノートブックでは、それを Python で自分の手で確かめます。
#
# 1. ステップを数える
# 2. 実際に時間を測る
# 3. 増え方をグラフにする
# 4. 手を動かして練習
# 5. 証人 c と n₀ を数値で確かめる
# 6. 増える速さのランキング

# %% [include] _check.py

# %% [markdown]
# ## 1. ステップを数える
#
# 下の三つの関数がしていることはどれも単純ですが、なかにカウンター `steps` を置いて、「いちばん内側の動作」が全部で何回行われたかを記録しています。

# %% site
def linear_steps(n):
    """最初から最後まで一度ずつ見る：O(n)"""
    steps = 0
    for _ in range(n):
        steps += 1
    return steps


def quadratic_steps(n):
    """全員が全員と 1 回ずつ握手する：O(n²)"""
    steps = 0
    for _ in range(n):
        for _ in range(n):
            steps += 1
    return steps


def halving_steps(n):
    """1 つだけ残るまで、毎回範囲を半分に削る：O(log n)"""
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps


for n in [10, 100, 1000]:
    print(f"n = {n:>4}：O(log n) は {halving_steps(n):>2} ステップ、"
          f"O(n) は {linear_steps(n):>4} ステップ、O(n²) は {quadratic_steps(n):>9,} ステップ")

# %% [markdown]
# n が 10 倍になると、O(n) も 10 倍になります。O(n²) は一気に 100 倍です。ところが O(log n) は 3、4 ステップ増えるだけです。
# これが記事で言っていた「増え方」です。
#
# ## 2. 実際に時間を測る
#
# ステップを数えるのは安定していますが、実際の時間も自分の目で見てみたいところです。`measure` は同じことを何回か行い、いちばん速かった回をとります。こうすると、そのときコンピューターが忙しいかどうかの影響を受けにくくなります。

# %%
import time


def measure(func, *args, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        func(*args)
        best = min(best, time.perf_counter() - start)
    return best


previous = None
for n in [400, 800, 1600]:
    t_linear = measure(linear_steps, n)
    t_quadratic = measure(quadratic_steps, n)
    line = f"n = {n:>4}：O(n) は {t_linear * 1000:6.3f} ミリ秒、O(n²) は {t_quadratic * 1000:7.1f} ミリ秒"
    if previous:
        line += f"（n が 2 倍になり、O(n²) の時間は約 {t_quadratic / previous:.1f} 倍）"
    previous = t_quadratic
    print(line)

# %% [markdown]
# 何ミリ秒になるかはコンピューターごとに違いますが、それでかまいません。注目してほしいのは「何倍になったか」です。n が 2 倍になると、O(n²) の時間はおよそ 4 倍になります。
#
# ## 3. 増え方をグラフにする
#
# `matplotlib` が入っていれば、下のセルはよく出てくる計算量の曲線を描きます。入っていなくても大丈夫で、そのときは文字で表示します。

# %%
import math

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

ns = list(range(1, 41))
curves = {
    "O(log n)": [math.log2(n) for n in ns],
    "O(n)": ns,
    "O(n log n)": [n * math.log2(n) for n in ns],
    "O(n²)": [n * n for n in ns],
}

if plt is None:
    print("matplotlib が入っていないので、文字で表示します。グラフを見たいときは pip install matplotlib を実行してください。")
    for label, ys in curves.items():
        print(f"{label:>10}：n = 10 で約 {ys[9]:>6,.0f}、n = 40 で約 {ys[39]:>6,.0f}")
else:
    plt.figure(figsize=(7, 4))
    for label, ys in curves.items():
        plt.plot(ns, ys, label=label, linewidth=2)
    plt.ylim(0, 400)
    plt.xlabel("n")
    plt.ylabel("steps")
    plt.title("How the number of steps grows")
    plt.legend()
    plt.show()

# %% [markdown]
# ## 4. 手を動かして練習
#
# ### 練習 1：みんなで握手
#
# `n` 人がいて、どの 2 人も 1 回ずつ握手をします（同じ 2 人は 1 回だけ）。二重ループで、握手が全部で何回になるかを数えてください。
#
# ヒント：`i` 番目の人には、自分より後ろに並んでいる人とだけ握手してもらえば、重なりません。

# %%
def count_handshakes(n):
    ### BEGIN SOLUTION
    steps = 0
    for i in range(n):
        for j in range(i + 1, n):
            steps += 1
    return steps
    ### END SOLUTION


check(count_handshakes, [((0,), 0), ((1,), 0), ((2,), 1), ((3,), 3), ((10,), 45), ((100,), 4950)])

# %% [markdown]
# 書けましたか？答えがちょうど n(n − 1) / 2 になっていることに気づいたかもしれません。その増え方は O(n²) で、記事で言っていたとおりです。
#
# ### 練習 2：何回 2 倍にする？
#
# 1 から始めて、毎回 2 をかけます。数が `n` 以上になるまでに、最少で何回かければよいかを求めてください。これは実は、log₂ n の小数点以下を切り上げたものです。

# %%
def doubling_steps(n):
    ### BEGIN SOLUTION
    steps, value = 0, 1
    while value < n:
        value *= 2
        steps += 1
    return steps
    ### END SOLUTION


check(doubling_steps, [((1,), 0), ((2,), 1), ((3,), 2), ((8,), 3), ((9,), 4), ((1000,), 10), ((10**6,), 20)])

# %% [markdown]
# ### 練習 3：どの計算量か当ててみよう
#
# 下の五つのコードでは、どれも `n` がデータの数を表します。それぞれにいちばんぴったりの時間計算量を選んでください。
#
# **(a)**
# ```python
# total = 0
# for x in data:          # data には n 個の数がある
#     total += x
# ```
#
# **(b)**
# ```python
# for i in range(n):
#     for j in range(10):
#         do_something()
# ```
#
# **(c)**
# ```python
# i = 1
# while i < n:
#     i = i * 3
# ```
#
# **(d)**
# ```python
# for i in range(n):
#     for j in range(i):
#         do_something()
# ```
#
# **(e)**
# ```python
# data.sort()             # Python に組みこまれたソート
# ```

# %%
answers = {
    ### BEGIN SOLUTION
    "a": "O(n)",
    "b": "O(n)",
    "c": "O(log n)",
    "d": "O(n^2)",
    "e": "O(n log n)",
    ### END SOLUTION
    ### BEGIN EXERCISE
    "a": "",  # ✏️ "O(1)"、"O(log n)"、"O(n)"、"O(n log n)"、"O(n^2)" から一つ選んで入れる
    "b": "",
    "c": "",
    "d": "",
    "e": "",
    ### END EXERCISE
}

# %%
import hashlib

# 答えはハッシュ値で保存してあるので、うっかり先に答えを見てしまうことはありません。
KEY = {
    "a": ("3963250267e2", "どの数も一度ずつしか見ていません。"),
    "b": ("3963250267e2", "内側のループは決まって 10 回だけです。10 は定数ですよ。"),
    "c": ("ab7c4b4440c8", "i は毎回 3 倍になります。何回かければ n を超えるか考えてみましょう。"),
    "d": ("5558f13adcff", "内側のループは全部で 0 + 1 + 2 + … + (n − 1) 回、だいたい n² / 2 回です。"),
    "e": ("b5f4d7644887", "Python に組みこまれたソート（Timsort）は、マージソートと同じクラスです。"),
}


def _digest(text):
    return hashlib.sha256(text.replace(" ", "").replace("²", "^2").lower().encode()).hexdigest()[:12]


correct = 0
for key, (digest, hint) in KEY.items():
    given = answers.get(key, "")
    if not given:
        print(f"✏️ ({key}) まだ答えが入っていません。")
    elif _digest(given) == digest:
        correct += 1
        print(f"✓ ({key}) 正解です！")
    else:
        print(f"✗ ({key}) もう一度考えてみましょう。ヒント：{hint}")
print(f"\n{len(KEY)} 問中 {correct} 問正解。" + ("全問正解、すばらしい！" if correct == len(KEY) else "あせらずに。間違えた問題はヒントを読んで、もう一度挑戦してみましょう。"))

# %% [markdown]
# ## 5. 証人 c と n₀ を数値で確かめる
#
# 記事の後半では、O の正確な定義を紹介しました。正の定数 c と n₀ があって、すべての n ≥ n₀ について f(n) ≤ c · g(n) が成り立つとき、
# f(n) = O(g(n)) と書きます。
#
# コンピューターは「すべての」n を確かめることはできません。でも広い範囲を確かめて、n₀ をいくつにとればよいかを見つけたり、ある c ではまったく押さえきれないことに気づいたりする手助けにはなります。
#
# `smallest_n0(f, g, c, n_max)` を書いてください。1 から n_max までのなかで、n₀、n₀ + 1、…、n_max のどれもが f(n) ≤ c · g(n) を満たすような**最小**の n₀ を求めます。
# n_max 自身さえ満たさないなら、その c は範囲の最後でもまだ押さえきれていないということなので、`None` を返してください。
#
# ヒント：n_max から逆向きに進み、満たさない n に最初に出会ったところで止まれば、答えはその次の数です。これなら 1 回の走査で済みます。

# %%
def smallest_n0(f, g, c, n_max):
    """n0..n_max のすべてで f(n) <= c * g(n) となる最小の n0 を返します。n_max で成り立たなければ None を返します。"""
    ### BEGIN SOLUTION
    if not f(n_max) <= c * g(n_max):
        return None
    n = n_max
    while n > 1 and f(n - 1) <= c * g(n - 1):    # 成り立たない n に当たるまで左へ広げる
        n -= 1
    return n
    ### END SOLUTION

# %%
import math


def smallest_n0_brute(f, g, c, n_max):
    for n0 in range(1, n_max + 1):
        if all(f(n) <= c * g(n) for n in range(n0, n_max + 1)):
            return n0
    return None


def make_poly(rng):
    a, b, d = rng.randint(1, 5), rng.randint(0, 30), rng.randint(0, 200)
    f = lambda n, a=a, b=b, d=d: a * n * n + b * n + d
    g = lambda n: n * n
    return (f, g, rng.randint(max(1, a - 1), a + 4), 120)


check(smallest_n0, [
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 4, 1000), 8),       # 記事に出てきた 1 組目の証人
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 28, 1000), 1),      # 2 組目の証人
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 3, 1000), None),    # c が最高次の係数と同じなので押さえきれない
    ((lambda n: n ** 3, lambda n: 2 ** n, 1, 200), 10),                      # 2ⁿ は 10 から n³ を追い越す
    ((lambda n: n ** 3, lambda n: 6 * n * n, 10, 1000), None),               # n³/6 は O(n²) ではない
    ((lambda n: 4 * n * math.log2(n) + 10, lambda n: n * math.log2(n), 5, 500), 5),
])
check(smallest_n0, random_cases(make_poly, smallest_n0_brute))

# %% [markdown]
# これを使って小さな実験をしてみましょう。同じ 3n² + 5n + 20 = O(n²) でも、c を大きくとるほど、n₀ を小さくできます。

# %%
try:
    f = lambda n: 3 * n * n + 5 * n + 20
    g = lambda n: n * n
    for c in [3, 3.1, 3.5, 4, 5, 8, 28]:
        n0 = smallest_n0(f, g, c, 100_000)
        text = "範囲内では押さえきれない" if n0 is None else f"n₀ = {n0:,}"
        print(f"c = {c:>4}：{text}")
except NotImplementedError:
    print("✏️ まず上の smallest_n0 を書いてから、このセルを実行してください。")

# %% [markdown]
# c = 3 のときに押さえきれないのは、3 がちょうど f の最高次の係数だからです。後ろに余る 5n + 20 のせいで、f はいつも 3n² より少しだけ大きくなります。
# c が 3 よりほんの少し大きければ、たとえば 3.1 なら押さえられます。ただし、n がある程度大きくなるまで待つ必要があります。
#
# 気をつけたいのは、「1 から n_max までで成り立つ」は証拠であって、証明ではないということです。たとえば (log₂ n)³ ≤ √n は、3 からおよそ 6.2 億まで**成り立たず**、
# そこから先でようやくずっと成り立つようになります。本当の証明は、やはり記事のような式の導き方に戻る必要があります。
#
# ## 6. 増える速さのランキング
#
# 下の八つの関数を、n がとても大きいときの増える速さで、遅いものから速いものへ並べてください。記号を順につなげて、`"ABCDEFGH"` のような一つの文字列にします。
#
# | 記号 | 関数 |
# |:---:|:---|
# | A | n log₂ n |
# | B | 1.5ⁿ |
# | C | 100 |
# | D | √n |
# | E | log₂(n²) |
# | F | n! |
# | G | (log₂ n)² |
# | H | n^1.5 |

# %%
### BEGIN SOLUTION
ranking = "CEGDAHBF"
### END SOLUTION
### BEGIN EXERCISE
ranking = ""  # ✏️ 八つの記号を遅いものから速いものへ並べる。例："ABCDEFGH"
### END EXERCISE

# %%
import hashlib

RANK_KEY = "75d46f3fe765"
given = ranking.replace(" ", "").upper()
if not given:
    print("✏️ まだ答えが入っていません。ranking に答えを入れてから、このセルを実行してください。")
elif sorted(given) != list("ABCDEFGH"):
    print(f"✏️ A から H までの記号を、それぞれちょうど 1 回ずつ使ってください（今の答えは {given!r}）。")
elif hashlib.sha256(given.encode()).hexdigest()[:12] == RANK_KEY:
    print("✓ ランキングは完全に正解です！")
else:
    print("もう一度考えてみましょう。ヒント：まず対数の仲間（C、E、G）、多項式の仲間（D、A、H）、指数と階乗（B、F）の三つのグループに分け、それからグループのなかで比べてみてください。")

# %% [markdown]
# 答えたら、下のセルで確かめられます。これらの数を直接比べると、すぐに浮動小数点数の範囲を超えてしまいます。
# そこで、それぞれの log₂ を比べることにします。値が大きいほど、関数も大きいということです。

# %%
FUNCS_LOG2 = {
    "A": lambda k, n: k + math.log2(k),                  # log₂(n log₂ n)
    "B": lambda k, n: n * math.log2(1.5),                # log₂(1.5ⁿ)
    "C": lambda k, n: math.log2(100),
    "D": lambda k, n: k / 2,                             # log₂ √n
    "E": lambda k, n: math.log2(2 * k),                  # log₂(log₂ n²)
    "F": lambda k, n: math.lgamma(n + 1) / math.log(2),  # log₂(n!)
    "G": lambda k, n: 2 * math.log2(k),                  # log₂((log₂ n)²)
    "H": lambda k, n: 1.5 * k,                           # log₂(n^1.5)
}

for k in [2, 4, 8, 16, 32, 64]:          # n = 2^k
    n = 2 ** k
    order = sorted(FUNCS_LOG2, key=lambda name: FUNCS_LOG2[name](k, n))
    print(f"n = 2^{k:<2}：小さい順に {''.join(order)}")

# %% [markdown]
# n が小さいうちは、順番がばらばらです（たとえば n = 4 では、定数の 100 がなんといちばん大きくなります）。
# n が大きくなるほど順番は安定し、最後にはあなたが並べた答えに落ち着きます。O・Ω・Θ が「n が十分大きくなってから」のことしか気にしないのは、まさにこのためです。
#
# ## 次へ
#
# 速さを測るこのものさしが手に入ったので、いよいよ本格的なアルゴリズムに入っていけます。次のノートブックは `ch04-divide-and-conquer.ipynb` です。
# このものさしを使って、「大きな問題を小さな問題に切り分ける」方法がどれくらい速いかを測ります。
