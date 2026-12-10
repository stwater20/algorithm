# %% [markdown]
# # 確率的解析と乱択アルゴリズム
#
# 対応する記事：[確率的解析と乱択アルゴリズム](https://algorithm.sectools.tw/ja/basics/probabilistic-analysis/)
#
# 1. 引っ越し問題：`count_moves` を自分で書き、「平均 Hₙ 回引っ越す」ことをシミュレーションで確かめる
# 2. Fisher–Yates シャッフルを自分で書く（LeetCode 384 のタイプ）
# 3. 小さな実験：素朴なシャッフルが公平でない理由（すべての引き方を書き出す）
# 4. 誕生日問題の正確な確率を自分で書く
# 5. チャレンジ：リザーバーサンプリング（LeetCode 382 のタイプ）
# 6. 小さな実験：ボールと箱、クーポン収集、いちばん長い表の連続、家探しの 1/e の法則

# %% [include] _check.py

# %% [markdown]
# ## 1. 引っ越し問題
#
# これから家を 1 軒ずつ見ていき、1 軒見るたびにその場で決めます。いま住んでいる家より良ければ引っ越します（最初の 1 軒には必ず入居します）。
# 引っ越すたびにお金がかかるので、知りたいのは **全部で何回引っ越すか** です。
#
# `count_moves(scores)` を書いてください。`scores` は見た順に並んだ点数（すべて異なる）で、引っ越しの回数を返します。

# %% site
def count_moves(scores):
    """家を順に見て、いま住んでいる家より良ければ引っ越します。引っ越しの回数を返します（最初の 1 軒も 1 回と数えます）。"""
    ### BEGIN SOLUTION
    best = float("-inf")
    moves = 0
    for s in scores:
        if s > best:          # 「ここまででいちばん良い」家に出会った
            best = s
            moves += 1
    return moves
    ### END SOLUTION

# %%
def moves_brute(scores):
    """i 軒目で引っ越すのは、それが前のどの家よりも良いときだけです。"""
    return sum(1 for i, s in enumerate(scores) if all(s > t for t in scores[:i]))


check(count_moves, [(([],), 0), (([42],), 1), (([1, 2, 3, 4],), 4), (([4, 3, 2, 1],), 1), (([52, 71, 64, 88, 40, 93, 77, 60],), 4)])
check(count_moves, random_cases(lambda rng: (rng.sample(range(1000), rng.randint(0, 15)),), moves_brute))

# %% [markdown]
# **指示確率変数で期待値を求める。** Xᵢ = 1 を「i 軒目で引っ越す」、そうでなければ 0 とします。引っ越しの総回数は X = X₁ + X₂ + … + Xₙ です。
# ランダムな順番では、最初の i 軒のどれもが同じ確率でいちばん良い家になりうるので、P(Xᵢ = 1) = 1/i です。
# 期待値の線形性のおかげで、一つずつ足し合わせられます：E[X] = 1 + 1/2 + … + 1/n = Hₙ ≈ ln n。
#
# 下のシミュレーションで、これを確かめてみましょう。

# %%
def harmonic(n):
    return sum(1 / k for k in range(1, n + 1))


rng = random.Random(5)
for n in [5, 10, 50, 200]:
    trials = 4000
    try:
        total = 0
        for _ in range(trials):
            order = list(range(n))
            rng.shuffle(order)
            total += count_moves(order)
        print(f"n = {n:>3}：シミュレーションの平均 {total / trials:.3f} 回、理論値 Hₙ = {harmonic(n):.3f}、最悪の場合は {n} 回")
    except NotImplementedError:
        print("✏️ 先に上の count_moves を書き上げてから、このセルを実行してください。")
        break

# %% [markdown]
# ## 2. Fisher–Yates シャッフル
#
# どの並べ方も同じ確率で現れるようにするには、最後の位置から前に向かって、1 か所ずつ決めていきます。
#
# 1. 位置 i を n − 1 から始めて、1 まで下げていきます。
# 2. 各ステップで、0〜i のあいだから整数 j を公平に 1 つ引きます（i 自身が引かれてもかまいません）。
# 3. a[i] と a[j] を入れ替えます。位置 i はこれで確定し、もう動きません。
#
# 確かめられるように、くじ引きは引数 `rand_int(lo, hi)`（lo〜hi の両端を含む範囲から整数を 1 つ返す）に任せます。
# 実際に使うときは `random.randint` を渡せば大丈夫です。`rand_int(0, i)` は **上の順番どおりに** 呼んでください。
# これはまさに LeetCode [384. Shuffle an Array](https://leetcode.com/problems/shuffle-an-array/) の核心です。

# %% site
def fisher_yates(a, rand_int):
    """リスト a をその場でシャッフルして a を返します。i を n − 1 から 1 まで下げ、毎回 j = rand_int(0, i) として a[i] と a[j] を入れ替えます。"""
    ### BEGIN SOLUTION
    for i in range(len(a) - 1, 0, -1):
        j = rand_int(0, i)            # まだ決まっていない位置から公平に 1 つ引く
        a[i], a[j] = a[j], a[i]
    return a
    ### END SOLUTION

# %%
def scripted(choices, log):
    """「台本どおりにくじを引く」rand_int を作ります。choices を順に返し、呼ばれたときの範囲を記録します。"""
    it = iter(choices)

    def rand_int(lo, hi):
        log.append((lo, hi))
        return next(it)

    return rand_int


def shuffle_with_choices(a, choices):
    log = []
    out = fisher_yates(a, scripted(choices, log))
    return out, log


def shuffle_reference(a, choices):
    a = list(a)
    for i, j in zip(range(len(a) - 1, 0, -1), choices):
        a[i], a[j] = a[j], a[i]
    return a, [(0, i) for i in range(len(a) - 1, 0, -1)]


def make_shuffle_case(rng):
    n = rng.randint(0, 9)
    return ([rng.randint(0, 99) for _ in range(n)], [rng.randint(0, i) for i in range(n - 1, 0, -1)])


check(shuffle_with_choices, [
    ((["A", "B", "C"], [2, 1]), (["A", "B", "C"], [(0, 2), (0, 1)])),
    ((["A", "B", "C"], [0, 0]), (["B", "C", "A"], [(0, 2), (0, 1)])),
    ((["X"], []), (["X"], [])),
    (([], []), ([], [])),
], name="fisher_yates")
check(shuffle_with_choices, random_cases(make_shuffle_case, shuffle_reference), name="fisher_yates")

# %% [markdown]
# なぜ公平なのでしょうか？n 枚のカードでは n − 1 回くじを引くので、引き方は n × (n − 1) × … × 2 = n! 通りあり、どれも同じ確率です。
# 下では 4 枚のカードの 24 通りの引き方をすべて書き出し、できあがる 24 通りの並びが **すべて異なる** こと、つまりどの並べ方もちょうど 1 通りの引き方に対応していることを確かめます。

# %%
import itertools

try:
    outcomes = []
    for choices in itertools.product(range(4), range(3), range(2)):   # i = 3、2、1 のときの j
        out, _ = shuffle_with_choices(list("ABCD"), list(choices))
        outcomes.append("".join(out))
    print(f"引き方は全部で {len(outcomes)} 通り、できた並びは {len(set(outcomes))} 通り")
except NotImplementedError:
    print("✏️ 先に上の fisher_yates を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 3. 小さな実験：素朴なシャッフルが公平でない理由
#
# はじめてシャッフルを書く人の多くは、「どの位置も **任意の** 位置と入れ替える」と書きます。こちらのほうがよく混ざりそうに見えますが、実はかえって公平ではありません。
# n 枚のカードでは同じくらい起こりやすい引き方が nⁿ 通りあるのに、並べ方は n! 通りしかありません。nⁿ はふつう n! で割り切れないので、均等に配ることはできないのです。

# %%
from collections import Counter


def naive_outcomes(n):
    counts = Counter()
    for choices in itertools.product(range(n), repeat=n):
        a = list("ABCDEFG"[:n])
        for i, j in enumerate(choices):
            a[i], a[j] = a[j], a[i]
        counts["".join(a)] += 1
    return counts


for n in [3, 4]:
    counts = naive_outcomes(n)
    total = n ** n
    most, least = counts.most_common()[0], counts.most_common()[-1]
    print(f"カード {n} 枚：{total} 通りの引き方を {len(counts)} 通りの並べ方に配る（{total} ÷ {len(counts)} = {total / len(counts):.2f}、整数ではない）")
    print(f"   いちばん多い {most[0]}：{most[1]}/{total}、いちばん少ない {least[0]}：{least[1]}/{total}。公平ならどれも 1/{len(counts)} のはず")

# %% [markdown]
# ## 4. 誕生日問題
#
# 一年が `days` 日で、部屋に `k` 人いて、それぞれの誕生日が独立に、どの日にも均等に決まるとします。**少なくとも二人の誕生日が同じ** である確率はいくつでしょうか？
#
# ヒント：まず「全員ばらばら」の確率を求めます。1 人目は何日でもよく、2 人目は 1 日を、3 人目は 2 日を避ける必要があり……。
# それを 1 から引きます。`Fraction` を使って正確な分数で求めてください（`from fractions import Fraction`）。

# %%
from fractions import Fraction


def birthday_probability(k, days=365):
    """k 人の中に誕生日が同じ二人が少なくとも 1 組いる確率（Fraction）を返します。"""
    ### BEGIN SOLUTION
    all_different = Fraction(1)
    for i in range(k):
        all_different *= Fraction(days - i, days)   # i + 1 人目は、すでに使われた i 日を避ける
    return 1 - all_different
    ### END SOLUTION

# %%
def birthday_brute(k, days):
    """daysᵏ 通りの誕生日の組み合わせをすべて書き出して数えます。"""
    total = hit = 0
    for combo in itertools.product(range(days), repeat=k):
        total += 1
        hit += len(set(combo)) < k
    return Fraction(hit, total)


check(birthday_probability, [((1, 365), Fraction(0)), ((2, 2), Fraction(1, 2)), ((3, 2), Fraction(1)), ((366, 365), Fraction(1)), ((0, 10), Fraction(0))])
check(birthday_probability, random_cases(lambda rng: (rng.randint(1, 5), rng.randint(2, 6)), birthday_brute, count=60))

# %%
try:
    for k in [5, 10, 20, 23, 30, 40, 50, 60, 70]:
        print(f"{k:>2} 人：{float(birthday_probability(k)):7.2%}")
except NotImplementedError:
    print("✏️ 先に上の birthday_probability を書き上げてから、このセルを実行してください。")

# %% [markdown]
# 23 人でもう半分を超えます。直感的な理由はこうです。23 人からは 253 組ができ、それぞれの組の誕生日が重なる確率は 1/365 なので、
# 指示確率変数で数えると、平均で 253/365 ≈ 0.69 組が重なります。
#
# ## 5. チャレンジ：リザーバーサンプリング（reservoir sampling）
#
# ものが 1 つずつ流れてきますが、全部でいくつあるかはわからず、それぞれ一度しか見られません。最後に、その中の 1 つを **公平に** 手元に残すにはどうすればよいでしょうか？
#
# 方法：i 個目（i は 1 から数えます）を見たら、確率 1/i で手元のものをそれに取り替えます。
# 確かめられるように、i 個目を見たら `rand_int(1, i)` を呼び、1 が返ってきたら取り替えてください。
#
# これは LeetCode [382. Linked List Random Node](https://leetcode.com/problems/linked-list-random-node/) のタイプの問題です
# （発展版：[398. Random Pick Index](https://leetcode.com/problems/random-pick-index/)）。

# %%
def reservoir_sample(stream, rand_int):
    """一度しか読めない stream から、要素を 1 つ公平に残します。i 個目を見たら rand_int(1, i) を呼び、結果が 1 なら取り替えます。"""
    ### BEGIN SOLUTION
    chosen = None
    for i, x in enumerate(stream, start=1):
        if rand_int(1, i) == 1:       # 確率 1/i
            chosen = x
    return chosen
    ### END SOLUTION

# %%
def reservoir_with_choices(stream, choices):
    log = []
    return reservoir_sample(iter(stream), scripted(choices, log)), log


def reservoir_reference(stream, choices):
    chosen = None
    for x, c in zip(stream, choices):
        if c == 1:
            chosen = x
    return chosen, [(1, i) for i in range(1, len(stream) + 1)]


def make_stream_case(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(0, 99) for _ in range(n)], [rng.randint(1, i) for i in range(1, n + 1)])


check(reservoir_with_choices, [
    (([7], [1]), (7, [(1, 1)])),
    (([5, 6, 7], [1, 2, 1]), (7, [(1, 1), (1, 2), (1, 3)])),
    (([5, 6, 7], [1, 1, 3]), (6, [(1, 1), (1, 2), (1, 3)])),
], name="reservoir_sample")
check(reservoir_with_choices, random_cases(make_stream_case, reservoir_reference), name="reservoir_sample")

# %% [markdown]
# なぜ公平なのでしょうか？i 個目が最後まで残るには、「見たときに取り替えられ」（確率 1/i）、しかもそのあとのどれにも取り替えられない必要があります。
# (1/i) × (i/(i+1)) × ((i+1)/(i+2)) × … × ((n−1)/n) = 1/n。前後が次々と約分されて、どれもちょうど 1/n になります。

# %%
try:
    picks = Counter(reservoir_sample(iter("ABCDE"), random.randint) for _ in range(50000))
    print("各文字が残った割合：", {k: f"{v / 50000:.3f}" for k, v in sorted(picks.items())}, "（理想は 0.200）")
except NotImplementedError:
    print("✏️ 先に上の reservoir_sample を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 6. 小さな実験：確率の四つの定番現象
#
# どれもコードを書く必要はありません。実行してみて、サイトの説明と見比べてください。

# %%
import math

rng = random.Random(2026)

# ボールと箱：n 個のボールを n 個の箱にランダムに投げ入れる
n = 10000
bins = Counter(rng.randrange(n) for _ in range(n))
print(f"【ボールと箱】{n} 個のボールを {n} 個の箱へ：空の箱の割合は約 {1 - len(bins) / n:.3f}（理論値 1/e ≈ {1 / math.e:.3f}）、いちばん多い箱には {max(bins.values())} 個")

# クーポン収集：毎回 n 種類のカードのうち 1 種類がランダムにもらえるとき、全種類そろうまで平均で何回？
def draws_to_collect(n, rng):
    seen, draws = set(), 0
    while len(seen) < n:
        seen.add(rng.randrange(n))
        draws += 1
    return draws


for n in [10, 50]:
    avg = sum(draws_to_collect(n, rng) for _ in range(2000)) / 2000
    print(f"【クーポン収集】カード {n} 種類：平均 {avg:.1f} 回、理論値 n·Hₙ = {n * harmonic(n):.1f}")

# いちばん長い表の連続：公平なコインを n 回投げる
def longest_run(flips):
    best = cur = 0
    for f in flips:
        cur = cur + 1 if f else 0
        best = max(best, cur)
    return best


for n in [100, 1000, 10000]:
    avg = sum(longest_run([rng.random() < 0.5 for _ in range(n)]) for _ in range(300)) / 300
    print(f"【表の連続】{n:>5} 回投げる：いちばん長い表の連続は平均 {avg:.2f} 回、log₂ n = {math.log2(n):.2f}")

# オンラインの家探し：最初の k 軒は「見るだけで引っ越さない」。そのあと、最初の k 軒のどれよりも良い家に出会ったらすぐ決める（引っ越しは一度だけ）
def success_rate(n, k, trials, rng):
    win = 0
    for _ in range(trials):
        order = list(range(n))
        rng.shuffle(order)
        bar = max(order[:k]) if k else -1
        pick = next((x for x in order[k:] if x > bar), order[-1])
        win += pick == n - 1
    return win / trials


n = 20
rates = {k: success_rate(n, k, 3000, rng) for k in range(0, n, 2)}
best_k = max(rates, key=rates.get)
print(f"【家探し】n = {n}：", "、".join(f"k={k}:{r:.2f}" for k, r in rates.items()))
print(f"   いちばん良い k はおよそ {best_k}（n/e ≈ {n / math.e:.1f}）、成功率は約 {rates[best_k]:.2f}（1/e ≈ {1 / math.e:.2f}）")

# %% [markdown]
# - ボールと箱：空の箱の割合は 1/e に近くなります。これは第 11 章のハッシュ表でまた出てきます（各スロットが 1 つの箱です）。
# - クーポン収集：n 種類すべてそろえるには平均 n·Hₙ ≈ n ln n 回かかります。はじめはすぐ集まりますが、最後の数枚はなかなか出てきません。
# - 表の連続：コインを n 回投げると、いちばん長い表の連続はおよそ log₂ n で、それよりずっと長くも短くもなりません。
# - 家探し：まず最初のおよそ n/e 軒を観察し、そのあと観察期間のどの家よりも良い家に出会ったら決めると、およそ 1/e ≈ 37% の確率で全体の中でいちばん良い家を選べます。
#
# ## 次に学ぶこと
#
# - LeetCode：[384. Shuffle an Array](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0384_shuffle_an_array.py)、[382. Linked List Random Node](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0382_linked_list_random_node.py)。解答のコメントは繁体字中国語です。
# - 次のノートブックは `ch06-heapsort.ipynb` です。「親は子より大きい」木を使ってソートします。
