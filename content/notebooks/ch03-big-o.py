# %% [markdown]
# # 時間複雜度：數一數步驟，量一量時間
#
# 搭配網站文章：[刻畫執行時間：從直覺到 O、Ω、Θ](https://algorithm.sectools.tw/basics/big-o/)
#
# 文章裡說，比起按碼錶，我們更在意「資料變多的時候，步驟數會怎麼長大」。這本筆記本會陪你用 Python 親手驗證這件事：
#
# 1. 數一數步驟
# 2. 真的計時看看
# 3. 把成長的樣子畫出來
# 4. 動手練習
# 5. 用數字檢查證人 c 與 n₀
# 6. 成長速度排名

# %% [include] _check.py

# %% [markdown]
# ## 1. 數一數步驟
#
# 下面三個函式做的事情都很單純，但我們在裡面放了一個計數器 `steps`，記錄「最內層的動作」總共做了幾次。

# %% site
def linear_steps(n):
    """從頭到尾看過一次：O(n)"""
    steps = 0
    for _ in range(n):
        steps += 1
    return steps


def quadratic_steps(n):
    """每個人都和每個人握一次手：O(n²)"""
    steps = 0
    for _ in range(n):
        for _ in range(n):
            steps += 1
    return steps


def halving_steps(n):
    """每次把範圍砍一半，直到只剩一個：O(log n)"""
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps


for n in [10, 100, 1000]:
    print(f"n = {n:>4}：O(log n) 走了 {halving_steps(n):>2} 步，"
          f"O(n) 走了 {linear_steps(n):>4} 步，O(n²) 走了 {quadratic_steps(n):>9,} 步")

# %% [markdown]
# n 變成 10 倍的時候，O(n) 也跟著變成 10 倍；O(n²) 一口氣變成 100 倍；O(log n) 卻只多了三、四步。
# 這就是文章裡說的「成長的樣子」。
#
# ## 2. 真的計時看看
#
# 數步驟很穩定，但我們也想親眼看看真實的時間。`measure` 會把同一件事做幾次，取最快的那一次，比較不會受到電腦當下忙不忙的影響。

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
    line = f"n = {n:>4}：O(n) 花了 {t_linear * 1000:6.3f} 毫秒，O(n²) 花了 {t_quadratic * 1000:7.1f} 毫秒"
    if previous:
        line += f"（n 變兩倍，O(n²) 的時間變成約 {t_quadratic / previous:.1f} 倍）"
    previous = t_quadratic
    print(line)

# %% [markdown]
# 每台電腦算出來的毫秒數都不一樣，這很正常。值得留意的是「倍數」：n 變成兩倍時，O(n²) 的時間大約會變成四倍。
#
# ## 3. 把成長的樣子畫出來
#
# 如果你有安裝 `matplotlib`，下面這一格會畫出幾種常見複雜度的曲線；沒有安裝也沒關係，會改用文字呈現。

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
    print("沒有安裝 matplotlib，改用文字呈現。想看圖的話，可以執行：pip install matplotlib")
    for label, ys in curves.items():
        print(f"{label:>10}：n = 10 時約 {ys[9]:>6,.0f}，n = 40 時約 {ys[39]:>6,.0f}")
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
# ## 4. 動手練習
#
# ### 練習 1：大家互相握手
#
# 有 `n` 個人，每兩個人都要握一次手（同一對只握一次）。請用兩層迴圈數一數，總共要握幾次手。
#
# 提示：讓第 `i` 個人只和排在他後面的人握手，就不會重複了。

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
# 寫好了嗎？你也許會發現答案剛好是 n(n − 1) / 2。它的成長速度是 O(n²)，和文章裡說的一樣。
#
# ### 練習 2：翻倍幾次？
#
# 從 1 開始，每次乘以 2。請算出最少要乘幾次，數字才會大於或等於 `n`。這其實就是 log₂ n 無條件進位。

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
# ### 練習 3：猜猜看是哪一種複雜度
#
# 下面五段程式碼裡，`n` 都代表資料的數量。請替每一段選出最貼切的時間複雜度。
#
# **(a)**
# ```python
# total = 0
# for x in data:          # data 有 n 個數字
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
# data.sort()             # Python 內建的排序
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
    "a": "",  # ✏️ 從 "O(1)"、"O(log n)"、"O(n)"、"O(n log n)"、"O(n^2)" 裡選一個填進來
    "b": "",
    "c": "",
    "d": "",
    "e": "",
    ### END EXERCISE
}

# %%
import hashlib

# 答案用雜湊值存起來，這樣就不會不小心先看到答案。
KEY = {
    "a": ("3963250267e2", "每個數字都只被看過一次。"),
    "b": ("3963250267e2", "內層迴圈固定只跑 10 次，10 是常數喔。"),
    "c": ("ab7c4b4440c8", "i 每次變成 3 倍，想想看要乘幾次才會超過 n。"),
    "d": ("5558f13adcff", "內層迴圈總共跑 0 + 1 + 2 + … + (n − 1) 次，大約是 n² / 2。"),
    "e": ("b5f4d7644887", "Python 的內建排序（Timsort）和合併排序是同一個等級。"),
}


def _digest(text):
    return hashlib.sha256(text.replace(" ", "").replace("²", "^2").lower().encode()).hexdigest()[:12]


correct = 0
for key, (digest, hint) in KEY.items():
    given = answers.get(key, "")
    if not given:
        print(f"✏️ ({key}) 還沒有填答案。")
    elif _digest(given) == digest:
        correct += 1
        print(f"✓ ({key}) 答對了！")
    else:
        print(f"✗ ({key}) 再想想看。提示：{hint}")
print(f"\n答對 {correct} / {len(KEY)} 題。" + ("全部答對，太棒了！" if correct == len(KEY) else "慢慢來，答錯的題目看看提示再試一次。"))

# %% [markdown]
# ## 5. 用數字檢查證人 c 與 n₀
#
# 文章後半給了 O 的精確定義：如果存在正的常數 c 和 n₀，使得對所有 n ≥ n₀ 都有 f(n) ≤ c · g(n)，
# 就說 f(n) = O(g(n))。
#
# 電腦沒辦法檢查「所有」的 n，但可以檢查一大段範圍，幫我們找出 n₀ 應該取多少，或是發現某個 c 根本壓不住。
#
# 請寫 `smallest_n0(f, g, c, n_max)`：在 1 到 n_max 之間，找出**最小**的 n₀，讓 n₀、n₀ + 1、…、n_max 每一個都滿足
# f(n) ≤ c · g(n)。如果連 n_max 本身都不滿足，代表這個 c 在範圍的最後面還壓不住，請回傳 `None`。
#
# 提示：從 n_max 往回走，走到第一個不滿足的 n 就停下來，答案就是它的下一個。這樣只要掃一次。

# %%
def smallest_n0(f, g, c, n_max):
    """回傳最小的 n0，使得 n0..n_max 都滿足 f(n) <= c * g(n)；n_max 不滿足就回傳 None。"""
    ### BEGIN SOLUTION
    if not f(n_max) <= c * g(n_max):
        return None
    n = n_max
    while n > 1 and f(n - 1) <= c * g(n - 1):    # 往左延伸，直到碰到不成立的 n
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
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 4, 1000), 8),       # 文章裡的第一組證人
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 28, 1000), 1),      # 第二組證人
    ((lambda n: 3 * n * n + 5 * n + 20, lambda n: n * n, 3, 1000), None),    # c 等於領頭係數，壓不住
    ((lambda n: n ** 3, lambda n: 2 ** n, 1, 200), 10),                      # 2ⁿ 從 10 開始追過 n³
    ((lambda n: n ** 3, lambda n: 6 * n * n, 10, 1000), None),               # n³/6 不是 O(n²)
    ((lambda n: 4 * n * math.log2(n) + 10, lambda n: n * math.log2(n), 5, 500), 5),
])
check(smallest_n0, random_cases(make_poly, smallest_n0_brute))

# %% [markdown]
# 用它來做一個小實驗：同樣是 3n² + 5n + 20 = O(n²)，c 取得越大，n₀ 就能越小。

# %%
try:
    f = lambda n: 3 * n * n + 5 * n + 20
    g = lambda n: n * n
    for c in [3, 3.1, 3.5, 4, 5, 8, 28]:
        n0 = smallest_n0(f, g, c, 100_000)
        text = "在範圍內壓不住" if n0 is None else f"n₀ = {n0:,}"
        print(f"c = {c:>4}：{text}")
except NotImplementedError:
    print("✏️ 先完成上面的 smallest_n0，再回來執行這一格。")

# %% [markdown]
# c = 3 的時候壓不住，因為 3 正好是 f 的領頭係數，後面多出來的 5n + 20 永遠讓 f 比 3n² 大一點。
# c 只要比 3 大一點點，例如 3.1，就壓得住了，只是要等到 n 比較大的時候。
#
# 要小心的是：「在 1 到 n_max 之間成立」只是證據，不是證明。例如 (log₂ n)³ ≤ √n，從 3 到大約 6.2 億都**不**成立，
# 之後才永遠成立。真正的證明，還是要回到文章裡的推導。
#
# ## 6. 成長速度排名
#
# 請把下面八個函數，依照 n 很大時的成長速度，由慢到快排好，把代號依序寫成一個字串，例如 `"ABCDEFGH"`。
#
# | 代號 | 函數 |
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
ranking = ""  # ✏️ 把八個代號由慢到快排好，例如 "ABCDEFGH"
### END EXERCISE

# %%
import hashlib

RANK_KEY = "75d46f3fe765"
given = ranking.replace(" ", "").upper()
if not given:
    print("✏️ 還沒有填答案：請把 ranking 填好，再執行這一格。")
elif sorted(given) != list("ABCDEFGH"):
    print(f"✏️ 請把 A 到 H 每個代號剛好用一次（目前填的是 {given!r}）。")
elif hashlib.sha256(given.encode()).hexdigest()[:12] == RANK_KEY:
    print("✓ 排名完全正確！")
else:
    print("再想想看。提示：先把對數家族（C、E、G）、多項式家族（D、A、H）、指數與階乘（B、F）分成三群，再在每一群裡面比較。")

# %% [markdown]
# 作答完之後，可以用下面這一格驗證。直接比較這些數字很快就會超出浮點數的範圍，
# 所以我們改比較它們的 log₂：值越大，函數就越大。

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
    print(f"n = 2^{k:<2}：由小到大是 {''.join(order)}")

# %% [markdown]
# n 很小的時候，順序亂成一團（例如 n = 4 時，常數 100 竟然是最大的）；
# n 越大，順序就越穩定，最後固定在你排出來的那個答案。這正是 O、Ω、Θ 只在乎「n 夠大以後」的原因。
#
# ## 接下來
#
# 有了衡量快慢的這把尺，就可以開始認識真正的演算法了。下一本筆記本是 `ch04-divide-and-conquer.ipynb`，
# 我們會用這把尺，量一量「把大問題切成小問題」的方法有多快。
