# %% [markdown]
# # アルゴリズムの役割
#
# 対応する記事：[アルゴリズムの役割](https://algorithm.sectools.tw/ja/basics/role-of-algorithms/)
#
# この章では、まだ複雑なアルゴリズムは学びません。そのかわりに、いちばん基本になる考え方をいくつか、コードを書きながら自分の手で確かめていきます。
#
# 1. 問題・インスタンス・出力：「ソートの出力が正しいか」を確かめる小さな道具を書く
# 2. 正しさ：手抜きの方法を間違わせるインスタンスを自動で見つける
# 3. アルゴリズムも技術のひとつ：ゲーミング PC と古いノート PC の逆転する点を計算する
# 4. チャレンジ：同じ問題を O(n²) と O(n) の 2 通りで解く（LeetCode のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. 問題・インスタンス・出力
#
# ソート問題の仕様には**二つ**の条件があります。
#
# - 条件 1：出力は小さい順に並んでいる。つまり、どの数字も右隣より大きくない。
# - 条件 2：出力は入力の数字をちょうどそのまま使っている。多すぎも足りなさもない（同じ数字がいくつあるかも同じ）。
#
# 関数 `is_sorted_output(instance, output)` を書いてください。`instance` は一つのインスタンス（入力）、`output` はあるアルゴリズムが返した出力です。
# 二つの条件をどちらも満たせば `True`、そうでなければ `False` を返します。
#
# ヒント：条件 2 は、dict で各数字が何回出てくるかを数えると確かめられます。まずは `sorted()` を使わずに、自分で確かめてみましょう。

# %% site
def is_sorted_output(instance, output):
    """output は instance というインスタンスの正しいソート結果でしょうか？二つの条件をどちらも満たす必要があります。"""
    ### BEGIN SOLUTION
    # 条件 1：どの数字も右隣より大きくない
    for k in range(len(output) - 1):
        if output[k] > output[k + 1]:
            return False
    # 条件 2：ちょうど同じ数字の集まり。まず入力を数え、出力で 1 つずつ差し引く
    if len(instance) != len(output):
        return False
    counts = {}
    for x in instance:
        counts[x] = counts.get(x, 0) + 1
    for x in output:
        if counts.get(x, 0) == 0:     # 入力にない（またはもう使い切った）数字が出力に余分にある
            return False
        counts[x] -= 1
    return True
    ### END SOLUTION

# %%
def make_output_case(rng):
    """インスタンスを 1 つと、「正しいかもしれないし、間違っているかもしれない」出力を作ります。"""
    instance = [rng.randint(0, 6) for _ in range(rng.randint(0, 8))]
    output = sorted(instance)
    trick = rng.randint(0, 4)
    if trick == 1 and len(output) >= 2:            # 2 つの位置を入れ替える
        i, j = rng.sample(range(len(output)), 2)
        output[i], output[j] = output[j], output[i]
    elif trick == 2 and output:                    # 数字を 1 つこっそり変える
        k = rng.randrange(len(output))
        output[k] = rng.randint(0, 6)
        output.sort()
    elif trick == 3 and output:                    # 数字を 1 つ減らす
        output.pop(rng.randrange(len(output)))
    elif trick == 4:                               # 数字を 1 つ増やす
        output.append(rng.randint(0, 6))
        output.sort()
    return (instance, output)


check(is_sorted_output, [
    (([5, 2, 9, 1, 7], [1, 2, 5, 7, 9]), True),
    (([5, 2, 9, 1, 7], [1, 2, 5, 9, 7]), False),   # 条件 1 に反する
    (([3, 3, 1], [1, 3]), False),                  # 3 が 1 つ足りない
    (([3, 3, 1], [1, 1, 3]), False),               # 小さい順だが、同じ数字の集まりではない
    (([2, 1], [1, 2, 3]), False),                  # 3 が 1 つ多い
    (([], []), True),
    (([4], [4]), True),
])
check(is_sorted_output, random_cases(make_output_case, lambda inst, out: sorted(inst) == out))

# %% [markdown]
# ## 2. 正しさ：反例は一つあれば十分
#
# 記事に出てきた二つの方法は、こちらで書いておきました。さらに「正しそうに見える」方法を二つ加えています。

# %%
def sort_by_selecting(a):
    """方法 1：残りの中でいちばん小さいものを選び、出力の最後につなげる。（入力 a は空になります）"""
    out = []  # 空の出力の列
    while a:  # 入力にまだ数字が残っている
        m = min(a)  # いちばん小さいものを選ぶ
        a.remove(m)  # 入力から取り出す
        out.append(m)  # 出力の最後につなげる
    return out


def sort_one_pass(a):
    """方法 2：左から右へ 1 回だけ走査し、順番が逆の隣どうしを入れ替える。"""
    out = list(a)  # まず入力を出力に写す
    for i in range(len(out) - 1):
        if out[i] > out[i + 1]:
            out[i], out[i + 1] = out[i + 1], out[i]
    return out


def sort_without_duplicates(a):
    """賢そうに見える方法：set で重複を取り除いてからソートする。"""
    return sorted(set(a))


def sort_first_and_last(a):
    """最初の数が最後の数より大きければ入れ替え、あとは真ん中を並べる。"""
    a = list(a)
    if len(a) >= 2 and a[0] > a[-1]:
        a[0], a[-1] = a[-1], a[0]
    return a[:1] + sorted(a[1:-1]) + a[-1:] if len(a) >= 2 else a


for name, algo in [("方法 1", sort_by_selecting), ("方法 2", sort_one_pass)]:
    print(f"{name}：[5, 2, 9, 1, 7] → {algo([5, 2, 9, 1, 7])}、[3, 2, 1] → {algo([3, 2, 1])}")

# %% [markdown]
# 10 組のデータで正しかったからといって、アルゴリズムが正しいとは限りません。でも、間違えるインスタンス（反例）が**一つ**でも見つかれば、正しくないと断言できます。
#
# `find_counterexample(algorithm, max_len)` を書いてください。長さが 0 から `max_len` まで、各数字が 0 から `max_len − 1` までの list を
# すべて試し、`algorithm` が間違った出力を返す最初のインスタンスを見つけたらそれを返します。すべて正しければ `None` を返します。
#
# ヒント：`itertools.product(range(max_len), repeat=length)` は、長さ `length` の組み合わせを順番にすべて作ってくれます。
# 出力を確かめるときは、第 1 節で書いた `is_sorted_output` が使えます。

# %%
import itertools


def find_counterexample(algorithm, max_len):
    """algorithm が間違えるインスタンス（list）を返します。見つからなければ None を返します。"""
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
    """確認の手伝い：見つけた反例は、本当にアルゴリズムを間違わせるでしょうか？"""
    found = find_counterexample(algorithm, max_len)
    if found is None:
        return "反例は見つからない"
    if sorted(found) != algorithm(list(found)):
        return "本物の反例が見つかった"
    return "返したインスタンスでは実は間違えていない"


check(counterexample_status, [
    ((sort_one_pass, 3), "本物の反例が見つかった"),
    ((sort_without_duplicates, 3), "本物の反例が見つかった"),
    ((sort_first_and_last, 4), "本物の反例が見つかった"),
    ((sort_one_pass, 2), "反例は見つからない"),         # 長さ 2 までなら、1 回の走査で必ず足りる
    ((sort_by_selecting, 4), "反例は見つからない"),
    ((sorted, 4), "反例は見つからない"),
], name="find_counterexample")

# %%
try:
    for name, algo in [("1 回だけ走査", sort_one_pass), ("先に重複を除く", sort_without_duplicates), ("両端だけ入れ替え", sort_first_and_last)]:
        bad = find_counterexample(algo, 4)
        print(f"「{name}」の反例：{bad} → 出力は {algo(list(bad))}、正しい答えは {sorted(bad)}")
except NotImplementedError:
    print("✏️ 先に上の find_counterexample を完成させてから、このセルを実行してください。")

# %% [markdown]
# 注意：`find_counterexample(sort_by_selecting, 4)` で反例が見つからないのは、「長さ 4 まで、数字が 0 から 3 までのインスタンス」ではすべて正しい、というだけです。
# 方法 1 が正しいことを証明したわけではありません。本当に証明するには、次の章で学ぶループ不変条件が必要です。
#
# ## 3. アルゴリズムも技術のひとつ
#
# 記事に出てきた競争です。
#
# - ゲーミング PC は毎秒 300 億ステップで、n² ステップかかる方法を使います。
# - 古いノート PC は毎秒 5,000 万ステップで、60 · n · log₂ n ステップかかる方法を使います。
#
# まず、いくつかの n でかかる時間を見てみましょう。

# %%
import math

FAST, SLOW, C_SLOW = 3e10, 5e7, 60


def seconds_fast(n):
    return n * n / FAST


def seconds_slow(n):
    return C_SLOW * n * math.log2(n) / SLOW


def pretty(sec):
    for unit, size in [("時間", 3600), ("分", 60), ("秒", 1)]:
        if sec >= size:
            return f"{sec / size:,.1f} {unit}"
    return f"{sec * 1000:,.3f} ミリ秒"


for n in [35, 20_000, 700_000, 23_000_000, 1_000_000_000]:
    winner = "ゲーミング PC" if seconds_fast(n) < seconds_slow(n) else "古いノート PC"
    print(f"n = {n:>13,}：ゲーミング PC {pretty(seconds_fast(n)):>14}、古いノート PC {pretty(seconds_slow(n)):>14}、{winner}のほうが速い")

# %% [markdown]
# `crossover(speed_fast, speed_slow, c_slow)` を書いてください。n = 2 から上へ順に調べ、古いノート PC が「真に速く」なる**最初の** n を返します。つまり次の式が成り立つ最初の n です。
#
# c_slow · n · log₂ n ÷ speed_slow < n² ÷ speed_fast
#
# ヒント：浮動小数点数の割り算は誤差が出やすいので、両辺に `speed_fast * speed_slow` を掛けてから比べるとよいでしょう。1 つずつ上へ試していけば大丈夫です。

# %% site
def crossover(speed_fast, speed_slow, c_slow):
    """n log n の方法（遅いコンピュータ）が n² の方法（速いコンピュータ）より速くなる最初の n（n ≥ 2）を返します。"""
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
    print(f"記事の競争：n = {n_star:,} からは、古いノート PC のほうがゲーミング PC より速くなります。")
except NotImplementedError:
    print("✏️ 先に上の crossover を完成させてから、このセルを実行してください。")

# %% [markdown]
# ゲーミング PC をさらに 10 倍、100 倍、1,000 倍速くしたらどうなるでしょう？逆転する点はとても大きくなり、1 つずつ試していては時間がかかりすぎます。
# 下の `crossover_fast` は、まず n を 2 倍ずつ増やして「もう速くなっている」n を見つけ、そのあと二分探索で範囲を絞り込みます。
# （ある点を過ぎると古いノート PC のリードは広がる一方だ、という事実を利用しています。二分探索は第 2 章の節で正式に登場します。）

# %%
def crossover_fast(speed_fast, speed_slow, c_slow):
    slower = lambda n: c_slow * n * math.log2(n) * speed_fast >= n * n * speed_slow   # 古いノート PC はまだ速くない
    lo = 2
    while slower(lo * 2):
        lo *= 2
    hi = lo * 2                      # hi では古いノート PC がもう速い
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if slower(mid):
            lo = mid
        else:
            hi = mid
    return hi


for boost in [1, 10, 100, 1000]:
    print(f"PC を {boost:>5,} 倍速くすると：逆転する点はおよそ n = {crossover_fast(FAST * boost, SLOW, C_SLOW):>13,}")

# %% [markdown]
# PC を 1,000 倍速くしても、逆転する点は 70 万あたりから 10 億あたりへ後ろにずれるだけで、結局は追い越されてしまいます。
# ハードウェアは逆転する点を先へ延ばせますが、増え方の形そのものは変えられません。
#
# ## 4. チャレンジ：2 つの数の和
#
# 整数の列 `nums` と目標値 `target` が与えられたとき、`nums[i] + nums[j] == target` となる異なる位置 `i < j` を見つけてください。
# これは LeetCode [1. Two Sum](https://leetcode.com/problems/two-sum/) のタイプの問題です（少しだけ変えて、見つからないときは `None` を返すことにしました）。
#
# いちばん素直なのは、二重ループですべての組を試す方法で、O(n²) かかります。O(n) の版を書いてください。
# 左から右へ 1 回だけ進み、dict で「各数字が最初に出てきた位置」を覚えておきます。`nums[j]` を見たら、`target - nums[j]` がもう出てきたかを調べます。
#
# 答えを 1 つに決めるため、**j がいちばん小さい**組を返してください。j が同じなら、**i がいちばん小さい**組を返します。

# %%
def two_sum(nums, target):
    """i < j かつ nums[i] + nums[j] == target となる (i, j) を返します。見つからなければ None を返します。O(n) で終わらせてください。"""
    ### BEGIN SOLUTION
    first_seen = {}                       # 数字 → それが最初に出てきた位置
    for j, x in enumerate(nums):
        need = target - x
        if need in first_seen:
            return (first_seen[need], j)
        if x not in first_seen:           # いちばん早い位置だけを覚えるので、i が最小になる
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
# 小さな実験：「答えが見つからない」最悪の場合、二つの方法はどれくらい時間がかかるでしょうか？n が 2 倍になるたびに、O(n²) の時間はおよそ 4 倍、O(n) は 2 倍にしかなりません。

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
    nums = list(range(0, 2 * n, 2))        # すべて偶数
    t_brute = timed(two_sum_brute, nums, 1)  # 目標は奇数なので、決して見つからない
    t_fast = timed(two_sum, nums, 1)
    fast_text = "（未完成）" if t_fast is None else f"{t_fast:7.2f} ミリ秒"
    print(f"n = {n:>4}：二重ループ {t_brute:8.1f} ミリ秒、dict を使う方法 {fast_text}")

# %% [markdown]
# 同じコンピュータで同じ問題を解いても、アルゴリズムを変えるだけで、差は n とともにどんどん広がっていきます。これこそ、この章でいちばん感じてほしいことです。
#
# ## 次へ
#
# - LeetCode：[1. Two Sum](https://leetcode.com/problems/two-sum/)（第 4 節のチャレンジのタイプ）
# - 次のノートブックは `ch02-getting-started.ipynb` です。ループ不変条件でアルゴリズムの正しさを証明し、1 行ずつ何ステップかかるかを数えます。
