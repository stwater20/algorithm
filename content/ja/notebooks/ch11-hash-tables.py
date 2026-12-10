# %% [markdown]
# # ハッシュ表（Hash Tables）
#
# 対応する記事：[ハッシュ表](https://algorithm.sectools.tw/ja/data-structures/hash-tables/)
#
# 1. 直接アドレス表：キーの範囲が小さいときのいちばん簡単な方法
# 2. ハッシュ関数：除算法、乗算法、そして m を選ぶ必要がある理由
# 3. 練習：チェイン法のハッシュ集合 `ChainedHashSet`（自動で大きくなる）
# 4. 練習：オープンアドレス法のハッシュ集合 `OpenAddressSet`（線形探査、ダブルハッシュ法、墓標）
# 5. 小さな実験：負荷率が高くなると、何マス探査することになる？
# 6. チャレンジ：Two Sum（LeetCode 1 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. 直接アドレス表
#
# キーがすべて 0 から U − 1 までの整数で、U が大きくないなら、いちばん素直な方法は長さ U の配列を用意して、キー k を k 番目のマスに置くことです。
# 挿入・探索・削除はどれも 1 ステップで済みます。問題は、U がとても大きい（たとえば考えられるすべてのマイナンバー）のに実際のキーが少ないとき、配列が大きすぎて置けず、しかもほとんど空っぽになることです。

# %%
class DirectAddressTable:
    def __init__(self, universe):
        self.slots = [None] * universe

    def insert(self, key, value):
        self.slots[key] = value

    def search(self, key):
        return self.slots[key]

    def delete(self, key):
        self.slots[key] = None


seats = DirectAddressTable(50)               # 出席番号 0〜49
seats.insert(7, "ハナ")
seats.insert(23, "ユイ")
print("7 番は", seats.search(7), "、23 番は", seats.search(23), "、8 番は", seats.search(8))
print(len(seats.slots), "マス用意したのに、実際に使っているのは 2 マスだけ")

# %% [markdown]
# ## 2. ハッシュ関数
#
# ハッシュ関数 h は、とても大きなキーの空間を 0 から m − 1 までのスロット番号に押し縮めます。定番のやり方は二つです。
#
# - **除算法**：h(k) = k mod m。m はデータの規則と関係のない数を選ぶのがよく（素数がよく勧められます）、10 や 2 のべき乗は避けます。
# - **乗算法**：h(k) = ⌊m · (k·A の小数部分)⌋。A は 0 と 1 のあいだの定数で、(√5 − 1)/2 ≈ 0.618 がよく使われます。m の選び方にあまり神経質にならなくて済みます。
#
# 下のキーはすべて 10 の倍数です（値段や点数はよくこうなります）。どのスロットに落ちるかを見てみましょう。

# %%
import math

A_GOLD = (math.sqrt(5) - 1) / 2


def h_div(k, m):
    return k % m


def h_mul(k, m, a=A_GOLD):
    return int(m * ((k * a) % 1))


def bucket_sizes(keys, m, h):
    sizes = [0] * m
    for k in keys:
        sizes[h(k, m)] += 1
    return sizes


keys = list(range(10, 401, 10))              # 10 の倍数 40 個
print("除算法、m = 10：", bucket_sizes(keys, 10, h_div))
print("除算法、m = 11：", bucket_sizes(keys, 11, h_div))
print("乗算法、m = 10：", bucket_sizes(keys, 10, h_mul))

# %% [markdown]
# m = 10 では、すべてのキーが 0 番のスロットに押し寄せ、ハッシュ表は長いリスト 1 本に成り下がってしまいます。10 と公約数をもたない 11 に変えるか、乗算法を使うと、キーは散らばります。
#
# 文字列もハッシュできます。文字を数とみなし、何桁もある数を書くように組み合わせて、計算しながら余りをとれば、数が大きくなりすぎることはありません。

# %%
def hash_string(s, m, base=131):
    h = 0
    for ch in s:
        h = (h * base + ord(ch)) % m
    return h


for word in ["apple", "banana", "cherry", "アルゴリズム"]:
    print(f"{word!r} → スロット {hash_string(word, 101)}")

# %% [markdown]
# Python の組み込みの `hash()` もハッシュ関数の一つです。整数のハッシュ値はたいていその数そのものですが、文字列のハッシュ値は Python を起動するたびにランダムに変わります。
# これは、誰かがわざと衝突する文字列を大量に選んでサーバーを遅くするのを防ぐためです。「ランダム」は悪意のある入力に対するいちばんの盾で、記事のこの章で扱うユニバーサルハッシュと同じ精神です。
#
# ## 3. 練習：チェイン法のハッシュ集合
#
# 各スロットは Python の list（リストとして使います）です。リストを短く保つため、キーの数がスロットの数を超えたら（負荷率 α > 1）、
# スロットの数を 2 倍にし、すべてのキーを入れ直します（再ハッシュ）。
#
# - `add(key)`：すでにあれば `False` を返します。なければ入れて `True` を返し、必要なら表を大きくします。
# - `contains(key)`：そのキーがあるかどうか。
# - `remove(key)`：あれば取り除いて `True` を返し、なければ `False` を返します。
#
# スロット番号は `hash(key) % len(self.buckets)` で計算するので、文字列や tuple も入れられます。

# %% site
class ChainedHashSet:
    """チェイン法で衝突を処理するハッシュ集合。α が 1 を超えたらスロットの数を 2 倍にします。"""

    def __init__(self, m=8):
        self.buckets = [[] for _ in range(m)]
        self.n = 0

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def contains(self, key):
        ### BEGIN SOLUTION
        return key in self._bucket(key)      # このスロットのリストだけを見る
        ### END SOLUTION

    def add(self, key):
        ### BEGIN SOLUTION
        bucket = self._bucket(key)
        if key in bucket:
            return False
        bucket.append(key)
        self.n += 1
        if self.n > len(self.buckets):       # α > 1：スロットを 2 倍にして配り直す
            old = self.buckets
            self.buckets = [[] for _ in range(2 * len(old))]
            for b in old:
                for k in b:
                    self._bucket(k).append(k)
        return True
        ### END SOLUTION

    def remove(self, key):
        ### BEGIN SOLUTION
        bucket = self._bucket(key)
        if key not in bucket:
            return False
        bucket.remove(key)
        self.n -= 1
        return True
        ### END SOLUTION

    def __len__(self):
        return self.n

# %%
def run_set(make, ops):
    """ops を順に実行し、各操作の結果と、最後に集合に残ったすべてのキー（整列済み）を返します。"""
    s, out = make(), []
    for op, key in ops:
        out.append(getattr(s, op)(key))
    alive = sorted(k for k in range(-60, 61) if s.contains(k))
    return out, alive, len(s)


def run_set_brute(ops):
    s, out = set(), []
    for op, key in ops:
        if op == "add":
            out.append(key not in s)
            s.add(key)
        elif op == "remove":
            out.append(key in s)
            s.discard(key)
        else:
            out.append(key in s)
    return out, sorted(s), len(s)


def make_set_ops(rng, length=60, lo=-60, hi=60):
    return [(rng.choice(["add", "add", "contains", "remove"]), rng.randint(lo, hi)) for _ in range(rng.randint(0, length))]


def run_chained(ops):
    return run_set(lambda: ChainedHashSet(4), ops)


check(run_chained, [
    (([],), ([], [], 0)),
    (([("add", 5), ("add", 5), ("contains", 5), ("remove", 5), ("contains", 5)],), ([True, False, True, True, False], [], 0)),
    (([("add", k) for k in range(10)],), ([True] * 10, list(range(10)), 10)),
    (([("add", -3), ("add", 13), ("remove", 7), ("contains", 13)],), ([True, True, False, True], [-3, 13], 2)),
], name="ChainedHashSet")
check(run_chained, random_cases(lambda rng: (make_set_ops(rng),), run_set_brute), name="ChainedHashSet")


def grows():
    s = ChainedHashSet(4)
    for k in range(100):
        s.add(k)
    return len(s.buckets) >= 100 and max(len(b) for b in s.buckets) <= 3


check(grows, [((), True)], name="ChainedHashSet が自動で大きくなるか")

# %% [markdown]
# ## 4. 練習：オープンアドレス法のハッシュ集合
#
# すべてのキーを長さ m の配列に直接入れます。i 回目の探査の位置は `_probe(key, i)` が教えてくれます（もう書いてあります）。
#
# - 線形探査：(h₁(k) + i) mod m
# - ダブルハッシュ法：(h₁(k) + i · h₂(k)) mod m、ただし h₂(k) = 1 + (k mod (m − 1))。m は素数なので h₂(k) と m は互いに素になり、探査列はすべてのマスを回ります。
#
# 削除するときはマスを空にしてはいけません。墓標 `DELETED` を置きます。探索は墓標に出会っても探し続け、挿入は墓標の場所を再利用できます。
#
# - `contains(key)`：探査列に沿って探し、key に出会ったら `True`、空きマス（`None`）に出会ったら `False` を返します。m マスすべて見終わっても `False` です。
# - `add(key)`：すでにあれば `False` を返します。なければ探査列上の **最初の** 空きマスか墓標に入れて `True` を返します。どのマスにもキーが入っていたら `raise OverflowError` します。
# - `remove(key)`：見つかったら墓標に置きかえて `True` を返し、なければ `False` を返します。

# %% site
DELETED = object()                           # 墓標：ほかと区別できる唯一の目印


class OpenAddressSet:
    """オープンアドレス法のハッシュ集合（整数だけを入れます）。線形探査かダブルハッシュ法を選べます。"""

    def __init__(self, m=11, strategy="linear"):
        self.slots = [None] * m
        self.strategy = strategy
        self.n = 0

    def _probe(self, key, i):
        m = len(self.slots)
        step = 1 if self.strategy == "linear" else 1 + key % (m - 1)
        return (key % m + i * step) % m

    def contains(self, key):
        ### BEGIN SOLUTION
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None:        # 空きマスに出会った：表には絶対にない
                return False
            if self.slots[j] == key:         # 墓標やほかのキーとは等しくないので、先へ進む
                return True
        return False
        ### END SOLUTION

    def add(self, key):
        ### BEGIN SOLUTION
        if self.contains(key):
            return False
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None or self.slots[j] is DELETED:
                self.slots[j] = key
                self.n += 1
                return True
        raise OverflowError("表がいっぱいです")
        ### END SOLUTION

    def remove(self, key):
        ### BEGIN SOLUTION
        for i in range(len(self.slots)):
            j = self._probe(key, i)
            if self.slots[j] is None:
                return False
            if self.slots[j] == key:
                self.slots[j] = DELETED      # 墓標を置く。None に戻してはいけない
                self.n -= 1
                return True
        return False
        ### END SOLUTION

    def __len__(self):
        return self.n

# %%
def run_open(ops, strategy, m=11):
    def safe_add(s):
        def add(key):
            try:
                return s.add(key)
            except OverflowError:
                return "full"
        return add

    s, out = OpenAddressSet(m, strategy), []
    for op, key in ops:
        out.append(safe_add(s)(key) if op == "add" else getattr(s, op)(key))
    alive = sorted(k for k in range(0, 100) if s.contains(k))
    return out, alive, len(s)


def run_open_brute(ops, strategy, m=11):
    s, out = set(), []
    for op, key in ops:
        if op == "add":
            if key in s:
                out.append(False)
            elif len(s) == m:
                out.append("full")
            else:
                s.add(key)
                out.append(True)
        elif op == "remove":
            out.append(key in s)
            s.discard(key)
        else:
            out.append(key in s)
    return out, sorted(s), len(s)


def make_open_case(rng):
    m = rng.choice([5, 7, 11])
    ops = make_set_ops(rng, length=50, lo=0, hi=40)
    return (ops, rng.choice(["linear", "double"]), m)


check(run_open, [
    (([("add", 12), ("add", 23), ("add", 34), ("contains", 34)], "linear"), ([True, True, True, True], [12, 23, 34], 3)),
    (([("add", 12), ("add", 23), ("add", 34), ("remove", 23), ("contains", 34)], "linear"), ([True, True, True, True, True], [12, 34], 2)),
    (([("add", 12), ("add", 23), ("remove", 12), ("add", 23), ("add", 45)], "double"), ([True, True, True, False, True], [23, 45], 2)),
    (([("add", k) for k in range(6)] + [("add", 99)], "linear", 5), ([True] * 5 + ["full", "full"], [0, 1, 2, 3, 4], 5)),
    (([("add", 1), ("remove", 1), ("remove", 1), ("contains", 1)], "double"), ([True, True, False, False], [], 0)),
], name="OpenAddressSet")
check(run_open, random_cases(make_open_case, run_open_brute), name="OpenAddressSet")

# %% [markdown]
# 2 番目のテストこそ、墓標が必要な理由です。34 はかつて 23 の場所をよけて後ろに入れられました。そのあと 23 が削除されます。
# もし削除のときにマスを空にしていたら、34 を探すときにその空きマスで止まってしまい、34 は表にないとまちがえて判断してしまいます。
#
# ## 5. 小さな実験：負荷率が高くなると、何マス探査することになる？
#
# このセルは自分で簡単なオープンアドレス法の表を用意します（あなたのコードは使いません）。表を少しずつ埋めながら、「存在しないキーを探す」と平均で何マス探査するかを測ります。
# 理論上は、「どのキーの探査列もランダムな順列のように見える」理想的な場合でおよそ 1/(1 − α)、線形探査はクラスタ化のせいでおよそ ½(1 + 1/(1 − α)²) です。

# %%
def failed_search_cost(m, alpha, strategy, rng, samples=2000):
    table = [False] * m

    def probe(k, i):
        step = 1 if strategy == "linear" else 1 + k % (m - 1)
        return (k % m + i * step) % m

    for _ in range(int(alpha * m)):
        k = rng.randrange(10 ** 9)
        i = 0
        while table[probe(k, i)]:
            i += 1
        table[probe(k, i)] = True
    total = 0
    for _ in range(samples):
        k = rng.randrange(10 ** 9)
        i = 0
        while table[probe(k, i)]:
            i += 1
        total += i + 1                       # 最後の空きマスも数える
    return total / samples


rng = random.Random(11)
m = 4001
print("  α    線形探査（理論値）   ダブルハッシュ法（理論値）")
for alpha in [0.25, 0.5, 0.75, 0.9]:
    lin = failed_search_cost(m, alpha, "linear", rng)
    dbl = failed_search_cost(m, alpha, "double", rng)
    print(f"{alpha:5.2f}  {lin:6.2f}（{0.5 * (1 + 1 / (1 - alpha) ** 2):6.2f}）     {dbl:6.2f}（{1 / (1 - alpha):5.2f}）")

# %% [markdown]
# α = 0.5 ではどちらの方法もまだ楽ですが、α が 0.9 になると、線形探査のコストはもうダブルハッシュ法の何倍にもなっています。
# Python の `dict` もオープンアドレス法を使っていて、およそ 3 分の 2 まで埋まると表を大きくし、α をいつも小さな範囲に保っています。
#
# ## 6. チャレンジ：Two Sum（LeetCode 1 のタイプ）
#
# [LeetCode 1. Two Sum](https://leetcode.com/problems/two-sum/) を私たちの言葉でいうと、整数の並びの中から、`nums[i] + nums[j] == target` となる異なる位置 i < j を見つける問題です。
#
# 答えを一つに決めるため、ここでは **j がいちばん小さい** 組を返すことにします。j が同じなら **i がいちばん小さい** ものを返します。見つからなければ `None` を返します。
#
# 二重ループでは O(n²) かかります。そこで辞書を使って「これまでに見た数が最初に現れた位置」を覚えておき、左から右へ 1 回なめます。
# `nums[j]` を見たときに、辞書に `target - nums[j]` があるかを聞くだけで、平均 O(n) の時間で終わります。

# %%
def two_sum(nums, target):
    """i < j かつ nums[i] + nums[j] == target となる (i, j) を返します。ルールは上の説明のとおりです。見つからなければ None を返します。"""
    ### BEGIN SOLUTION
    first_seen = {}                          # 値 → 最初に現れた位置
    for j, x in enumerate(nums):
        need = target - x
        if need in first_seen:
            return (first_seen[need], j)
        if x not in first_seen:              # 最初の位置だけを覚えるので、i がいちばん小さくなる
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
    (([2, 7, 11, 15], 9), (0, 1)),
    (([3, 3], 6), (0, 1)),
    (([1, 2, 3], 7), None),
    (([], 0), None),
    (([5], 10), None),
    (([4, 1, 4, 4], 8), (0, 2)),
    (([-3, 8, 5, 3], 0), (0, 3)),
])
check(two_sum, random_cases(lambda rng: ([rng.randint(-10, 10) for _ in range(rng.randint(0, 25))], rng.randint(-15, 15)), two_sum_brute))

# %% [markdown]
# 速さのテスト：10 万個の数で、しかも答えはいちばん最後にあります。O(n) の書き方ならまばたきする間に終わりますが、O(n²) の書き方ではおよそ 50 億回比べることになり、何分も待つかもしれません。

# %%
import time

try:
    big = list(range(0, 200000, 2)) + [7]   # 偶数が 10 万個、最後にたった一つの奇数
    start = time.perf_counter()
    answer = two_sum(big, 199998 + 7)
    print(f"答えは {answer}、かかった時間は {(time.perf_counter() - start) * 1000:.1f} ミリ秒")
except NotImplementedError:
    print("✏️ 先に上の two_sum を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 次に学ぶこと
#
# - LeetCode：[1. Two Sum](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0001_two_sum.py)、[705. Design HashSet](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0705_design_hashset.py)、[146. LRU Cache](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0146_lru_cache.py)（ハッシュ表に第 10 章の双方向連結リストを組み合わせます）。解答のコメントは繁体字中国語です。
# - 次のノートブックは `ch12-binary-search-trees.ipynb` です。ハッシュ表は速いけれど「大きさの順に」たどることはできません。二分探索木ならできます。
