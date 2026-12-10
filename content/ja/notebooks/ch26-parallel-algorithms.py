# %% [markdown]
# # 並列アルゴリズム（Parallel Algorithms）
#
# サイトの解説ページ：[並列アルゴリズム（Parallel Algorithms）](https://algorithm.sectools.tw/ja/topics/parallel-algorithms/)
#
# 1. 並列プログラムを計算 DAG として描き、仕事量（work）とスパン（span）を求める
# 2. 貪欲スケジューラを自分で書く：プロセッサが p 個しかないとき、何ステップで終わる？
# 3. 競合状態：二人の作業者のあらゆる交互実行を列挙して、どんな答えが出るか見る
# 4. 並列マージソート：ふつうの Python で「同時に行う」ことをまねて、スパンがどれだけ短くなるか測る
# 5. チャレンジ：LeetCode 1114 Print in Order（`threading.Event` で順番を決める）
# 6. 小さな実験：本当にスレッドをいくつも動かして競合状態を観察し、`Lock` で直す
#
# ひとこと注意です。CPython では、同時に Python のコードを実行できるスレッドは一つだけです（これを GIL といいます）。
# そのため、このノートブックで扱うのは並列プログラムの**構造**と**分析の方法**で、Python で本当の速度向上を出すことではありません。

# %% [include] _check.py

# %% [markdown]
# ## 0. PFib を計算 DAG として描く
#
# サイトに出てくる `pfib` は次のとおりです（`spawn`、`sync` はコメントに書いてあり、コメントを取り除けばふつうの再帰です）。
#
# ```python
# def pfib(n):
#     if n <= 1:
#         return n
#     x = pfib(n - 1)   # spawn：この呼び出しは別のプロセッサに任せられる
#     y = pfib(n - 2)   # 同時に、自分はこちらを計算する
#     # sync：spawn した呼び出しが終わるのを待ってから x を使う
#     return x + y
# ```
#
# `pfib(k)`（k ≥ 2）の呼び出しは、それぞれ三つの連続した命令のまとまり（ストランド）に分かれます。
# `k`（k ≤ 1 かどうかを調べて spawn する）、`k′`（自分で pfib(k − 2) を呼ぶ）、`k+`（sync のあとで足し合わせる）です。
# 下の `fib_dag(n)` はこの図を作ります。ノードの番号はサイトの図解と同じです。
# 図は `(ノード数, 辺)` で表し、`edges` の `(u, v)` は「v は u が終わるまで始められない」ことを意味します。

# %%
def fib_dag(n):
    """PFib(n) の計算 DAG を返す：(ノード数, 辺, 各ノードのラベル)。"""
    labels, edges = [], []

    def build(k):
        if k <= 1:
            labels.append(str(k))
            v = len(labels) - 1
            return v, v
        a = len(labels)
        labels.append(str(k))           # 1 つめの部分：k を調べて pfib(k − 1) を spawn する
        left = build(k - 1)
        b = len(labels)
        labels.append(f"{k}′")          # 2 つめの部分：自分で pfib(k − 2) を呼ぶ
        right = build(k - 2)
        d = len(labels)
        labels.append(f"{k}+")          # 3 つめの部分：sync のあとで二つの答えを足す
        edges.extend([(a, b), (a, left[0]), (b, right[0]), (left[1], d), (right[1], d)])
        return a, d                     # この呼び出しの最初の部分と最後の部分

    build(n)
    return len(labels), edges, labels


n_nodes, edges, labels = fib_dag(3)
print("PFib(3) のノードは", n_nodes, "個：", labels)
print("辺：", [(labels[u], labels[v]) for u, v in edges])

# %% [markdown]
# ## 1. 仕事量とスパン
#
# - **仕事量（work）** T₁：すべてのノードの数。プロセッサが 1 個のときにかかるステップ数です。
# - **スパン（span）** T∞：いちばん長い経路にあるノードの数。プロセッサをいくら増やしても省けないステップ数です。
#
# `work_and_span(n_nodes, edges)` を完成させて、`(仕事量, スパン)` を返してください。
# ヒント：ノードの番号は前後関係の順に並んでいる**とは限りません**。まず「入次数が 0 になったらキューに入れる」方法（Kahn のトポロジカルソート）で
# 処理の順番を決め、`longest[v]`（v で終わるいちばん長い経路にあるノードの数）を順に更新していきましょう。ノードが一つもないときのスパンは 0 です。

# %% site
def work_and_span(n_nodes, edges):
    """(仕事量, スパン) を返す：仕事量はノードの数、スパンはいちばん長い経路にあるノードの数。"""
    ### BEGIN SOLUTION
    succs = [[] for _ in range(n_nodes)]
    indegree = [0] * n_nodes
    for u, v in edges:
        succs[u].append(v)
        indegree[v] += 1
    longest = [1] * n_nodes          # longest[v]：v で終わるいちばん長い経路にあるノードの数
    queue = [v for v in range(n_nodes) if indegree[v] == 0]
    for u in queue:                  # トポロジカル順：u の前提の作業はすべて処理済み
        for v in succs[u]:
            longest[v] = max(longest[v], longest[u] + 1)
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    return n_nodes, max(longest, default=0)
    ### END SOLUTION

# %%
def brute_span(n_nodes, edges):
    """遅い方法：すべての点から出発して、あらゆる経路をたどり、いちばん長いものを記録する。"""
    succs = [[] for _ in range(n_nodes)]
    for u, v in edges:
        succs[u].append(v)

    def walk(v):
        return 1 + max((walk(w) for w in succs[v]), default=0)

    return n_nodes, max((walk(v) for v in range(n_nodes)), default=0)


def random_dag(rng):
    """ランダムな DAG：まず隠れた前後関係を決め、前から後ろへだけ辺をつなぐ。そのあと番号をシャッフルする。"""
    n = rng.randint(0, 8)
    order = rng.sample(range(n), n)
    edges = [(order[i], order[j]) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.35]
    return (n, edges)


check(work_and_span, [
    ((*fib_dag(2)[:2],), (5, 4)),
    ((*fib_dag(5)[:2],), (29, 10)),
    ((0, []), (0, 0)),
    ((3, []), (3, 1)),                               # お互いに関係のない三つの作業
    ((4, [(3, 2), (2, 1), (1, 0)]), (4, 4)),        # 一本の鎖、番号は逆順
    ((5, [(0, 4), (1, 4), (2, 4), (3, 4)]), (5, 2)),
])
check(work_and_span, random_cases(random_dag, brute_span))

# %% [markdown]
# できたら、PFib(n) の並列度 T₁ / T∞ が n とともにどう変わるか見てみましょう。
# 仕事量はフィボナッチ数のように指数的に増えますが、スパンは 2n しかないので、並列度はとても速く大きくなります。

# %%
try:
    for n in range(2, 13, 2):
        n_nodes, edges, _ = fib_dag(n)
        work, span = work_and_span(n_nodes, edges)
        print(f"PFib({n:>2})：仕事量 {work:>4}、スパン {span:>2}、並列度 ≈ {work / span:6.1f}")
except NotImplementedError:
    print("✏️ 先に上の work_and_span を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# ## 2. 貪欲スケジューラ
#
# プロセッサが `p` 個しかないとき、貪欲スケジューラは各ステップで同じことをします。
# 「前提の作業がすべて終わった」ノード（準備ができたノード）の中から、**番号の小さい順に**最大 `p` 個を選んで実行するのです。
#
# - 準備ができたノードが `p` 個以上あるとき：これは**完全ステップ**で、どのプロセッサにも仕事があります。
# - `p` 個に満たないとき：これは**不完全ステップ**で、全部を実行し、手の空くプロセッサが出ます。
#
# `greedy_steps(n_nodes, edges, p)` を完成させて、全部終わるまでに何ステップかかるかを返してください。
# サイトの図解は、このルールどおりに一歩ずつ描かれています。PFib(5) で見比べてみてください。

# %% site
def greedy_steps(n_nodes, edges, p):
    """貪欲スケジューリング：各ステップで準備ができたノードを最大 p 個（番号の小さい順に）選び、必要なステップ数を返す。"""
    ### BEGIN SOLUTION
    waiting = [0] * n_nodes        # 終わっていない前提の作業がいくつあるか
    succs = [[] for _ in range(n_nodes)]
    for u, v in edges:
        waiting[v] += 1
        succs[u].append(v)
    ready = [v for v in range(n_nodes) if waiting[v] == 0]
    steps = 0
    while ready:
        steps += 1
        ready.sort()               # 番号の小さいものから実行する
        if len(ready) >= p:        # 完全ステップ：p 個のプロセッサすべてに仕事がある
            run, ready = ready[:p], ready[p:]
        else:                      # 不完全ステップ：全部実行し、手が空くプロセッサがある
            run, ready = ready, []
        for u in run:
            for v in succs[u]:
                waiting[v] -= 1
                if waiting[v] == 0:
                    ready.append(v)
    return steps
    ### END SOLUTION

# %%
def brute_greedy(n_nodes, edges, p):
    """遅い方法：各ステップで、すべてのノードを見直して準備ができたものを探す。"""
    done = [False] * n_nodes
    steps = 0
    while not all(done):
        ready = [v for v in range(n_nodes) if not done[v] and all(done[u] for u, w in edges if w == v)]
        for v in ready[:p]:
            done[v] = True
        steps += 1
    return steps


def random_schedule(rng):
    n, edges = random_dag(rng)
    return (n, edges, rng.randint(1, 4))


PFIB5 = fib_dag(5)[:2]
check(greedy_steps, [
    ((*PFIB5, 1), 29),          # プロセッサ 1 個：1 ステップに 1 ノードなので、仕事量と同じ
    ((*PFIB5, 2), 16),
    ((*PFIB5, 3), 13),
    ((*PFIB5, 6), 10),          # プロセッサが十分にあれば：スパンと同じ
    ((0, [], 3), 0),
    ((5, [], 2), 3),            # 独立した五つの作業、プロセッサ 2 個：2 + 2 + 1
    ((4, [(0, 1), (1, 2), (2, 3)], 4), 4),
])
check(greedy_steps, random_cases(random_schedule, brute_greedy))

# %% [markdown]
# 次に、この章でいちばん大切な定理を確かめましょう。貪欲スケジューリングのステップ数 T_p は、必ず次を満たします。
#
# max(⌈T₁ / p⌉, T∞) ≤ T_p ≤ T₁ / p + T∞
#
# 左側はどんなスケジュールでも逃れられない下限（仕事量の法則とスパンの法則）、右側は貪欲スケジューリングの保証です。

# %%
import math

try:
    rng = random.Random(26)
    count = 0
    for _ in range(2000):
        n, edges = random_dag(rng)
        p = rng.randint(1, 5)
        work, span = work_and_span(n, edges)
        t = greedy_steps(n, edges, p)
        assert max(math.ceil(work / p), span) <= t <= work / p + span, (n, edges, p)
        count += 1
    print(f"ランダムな {count} 個の例が、すべて max(⌈T₁/p⌉, T∞) ≤ T_p ≤ T₁/p + T∞ を満たしました。")
    n_nodes, edges, _ = fib_dag(8)
    work, span = work_and_span(n_nodes, edges)
    print(f"PFib(8)：T₁ = {work}、T∞ = {span}、並列度 ≈ {work / span:.1f}")
    for p in (1, 2, 4, 8, 16, 32):
        t = greedy_steps(n_nodes, edges, p)
        print(f"  p = {p:>2}：T_p = {t:>3}、速度向上 {work / t:5.2f} 倍、上限 T₁/p + T∞ = {work / p + span:6.1f}")
except NotImplementedError:
    print("✏️ 先に上の work_and_span と greedy_steps を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# p が並列度よりずっと小さいうちは、速度向上はほぼ p 倍です。p が並列度に近づいたり超えたりすると、速度向上はスパンに頭打ちにされます。
#
# ## 3. 競合状態：あらゆる交互実行
#
# 二人の作業者 A と B が変数 `x` を共有していて、それぞれ 0 から始まる自分のレジスタ `r` を持っています。各作業者のプログラムは動作の並びです。
#
# | 動作 | 意味 |
# | --- | --- |
# | `"read"` | r = x（x を自分のレジスタに写す） |
# | `"add1"` | r = r + 1 |
# | `"double"` | r = r * 2 |
# | `"write"` | x = r（レジスタの値を x に書き戻す） |
#
# 同じ作業者の動作は順番どおりに行わなければなりませんが、二人の間ではどう入り混じってもかまいません。
# `all_outcomes(prog_a, prog_b, x0)` を完成させてください。**すべての**交互実行を試し、最後に `x` がとりうる値を（小さい順に、重複なしで）返します。
# ヒント：再帰を使いましょう。状態は「A がいくつめまで進んだか、B がいくつめまで進んだか、いまの x、二人のレジスタ」で、各ステップで次の動作をどちらに任せるかを決めます。

# %%
def apply(op, x, r):
    """動作を一つ実行して、新しい (x, r) を返す。x は共有の変数、r はこの作業者自身のレジスタ。"""
    if op == "read":
        return x, x
    if op == "add1":
        return x, r + 1
    if op == "double":
        return x, r * 2
    if op == "write":
        return r, r
    raise ValueError(f"知らない動作です：{op}")

# %% site
def all_outcomes(prog_a, prog_b, x0):
    """A と B の動作の並びについて、あらゆる交互実行を試し、最後に x がとりうる値を（小さい順に）返す。"""
    ### BEGIN SOLUTION
    results = set()

    def go(i, j, x, ra, rb):
        if i == len(prog_a) and j == len(prog_b):
            results.add(x)                     # 二人とも終わった
            return
        if i < len(prog_a):                    # 次の動作を A に任せる
            nx, nra = apply(prog_a[i], x, ra)
            go(i + 1, j, nx, nra, rb)
        if j < len(prog_b):                    # または B に任せる
            nx, nrb = apply(prog_b[j], x, rb)
            go(i, j + 1, nx, ra, nrb)

    go(0, 0, x0, 0, 0)
    return sorted(results)
    ### END SOLUTION

# %%
import itertools


def brute_outcomes(prog_a, prog_b, x0):
    """遅い方法：すべての位置の中から A の位置を選び、その順に一歩ずつ実行する。"""
    n = len(prog_a) + len(prog_b)
    results = set()
    for spots in itertools.combinations(range(n), len(prog_a)):
        x, regs, pos = x0, [0, 0], [0, 0]
        for k in range(n):
            w = 0 if k in spots else 1
            prog = prog_a if w == 0 else prog_b
            x, regs[w] = apply(prog[pos[w]], x, regs[w])
            pos[w] += 1
        results.add(x)
    return sorted(results)


OPS = ["read", "add1", "double", "write"]


def random_programs(rng):
    a = [rng.choice(OPS) for _ in range(rng.randint(0, 4))]
    b = [rng.choice(OPS) for _ in range(rng.randint(0, 4))]
    return (a, b, rng.randint(0, 5))


INC = ["read", "add1", "write"]
check(all_outcomes, [
    ((INC, INC, 10), [11, 12]),                              # サイトの例：1 回分足りないか、正しいか
    ((["read", "double", "write"], INC, 3), [4, 6, 7, 8]),   # 足してから掛ける、掛けてから足す、上書きし合う
    ((INC, [], 5), [6]),                                     # 一人だけなら競合はない
    (([], [], 7), [7]),
    ((INC + INC, INC, 0), [1, 2, 3]),
])
check(all_outcomes, random_cases(random_programs, brute_outcomes))

# %% [markdown]
# 二人がそれぞれ `x = x + 1` を 1 回ずつ実行しても、結果が 11 になることがあります。二つの並列な作業が同じ場所に書き込むなら、こういうことが起こりえるのです。
# 下で数えてみましょう。20 通りの交互実行のうち、正しいのは何通りでしょうか？

# %%
ok = 0
for spots in itertools.combinations(range(6), 3):
    order = "".join("A" if k in spots else "B" for k in range(6))
    x, regs, pos = 10, [0, 0], [0, 0]
    for ch in order:
        w = 0 if ch == "A" else 1
        x, regs[w] = apply(INC[pos[w]], x, regs[w])
        pos[w] += 1
    ok += x == 12
    print(order, "→", x, "正しい" if x == 12 else "1 回分足りない")
print(f"20 通りの交互実行のうち、正しいのは {ok} 通りだけです。")

# %% [markdown]
# ## 4. 並列マージソート
#
# マージソートの二つの再帰呼び出しは同時に行えます。でも「マージ」が一つずつ比べる方法のままだと、スパンは少なくとも Θ(n) になり、
# 並列度は Θ(log n) しかありません。並列マージの考え方は次のとおりです。
#
# 1. `a` を長いほうのリストとし、そのちょうど真ん中の数 `x` を取り出す。
# 2. 二分探索で `b` の中に `x` より小さい数がいくつあるかを求め、`b` を二つに分ける。
# 3. 「x より小さい二つの部分」と「x 以上の二つの部分」をそれぞれマージする。この二つは**同時に行える**。`x` は真ん中に置く。
#
# どの再帰呼び出しも受け取るデータは多くても 3/4 なので、マージのスパンは Θ(log² n)、並列マージソートのスパンは Θ(log³ n) です。
# 下ではふつうの Python でまねをします。各関数は結果に加えて「仕事量」と「スパン」（単位は比較の回数）も返します。
# 同時に行える二つの呼び出しは、仕事量は足し算、スパンは大きいほうをとります。

# %%
import bisect


def p_merge(a, b):
    """並列マージ：a と b（どちらもソート済み）をマージし、(結果, 仕事量, スパン) を返す。"""
    if len(a) < len(b):
        a, b = b, a                              # a を長いほうにする
    if not a:
        return [], 0, 0
    mid = len(a) // 2
    x = a[mid]
    k = bisect.bisect_left(b, x)                 # b[:k] はすべて x より小さい
    cost = 1 + math.ceil(math.log2(len(b) + 1))  # 二分探索で比べる回数
    left, w1, s1 = p_merge(a[:mid], b[:k])       # spawn
    right, w2, s2 = p_merge(a[mid + 1:], b[k:])  # 前の行と同時に実行する
    # sync
    return left + [x] + right, w1 + w2 + cost, max(s1, s2) + cost


def p_merge_sort(a, parallel_merge=True):
    """並列マージソート：(結果, 仕事量, スパン) を返す。parallel_merge=False のときは一つずつ比べるマージを使う。"""
    if len(a) <= 1:
        return a[:], 1, 1
    half = len(a) // 2
    left, w1, s1 = p_merge_sort(a[:half], parallel_merge)   # spawn
    right, w2, s2 = p_merge_sort(a[half:], parallel_merge)  # 前の行と同時に実行する
    # sync
    if parallel_merge:
        merged, w3, s3 = p_merge(left, right)
    else:
        merged, w3, s3 = sorted(left + right), len(a), len(a)  # ふつうのマージ：1 ステップに 1 回比べる
    return merged, w1 + w2 + w3, max(s1, s2) + s3


rng = random.Random(2026)
print("     n | 仕事量（並列マージ） | スパン（ふつうのマージ） | スパン（並列マージ） | 並列度（並列マージ）")
for e in range(4, 15, 2):
    n = 2 ** e
    data = [rng.randint(0, 10 ** 6) for _ in range(n)]
    result, work, span = p_merge_sort(data)
    assert result == sorted(data)
    _, _, span_serial = p_merge_sort(data, parallel_merge=False)
    print(f"{n:>6} | {work:>16} | {span_serial:>14} | {span:>14} | {work / span:>14.1f}")

# %% [markdown]
# ふつうのマージのスパンはおよそ 2n で、n が 4 倍になるとスパンも 4 倍になります。並列マージのスパンはずっとゆっくりとしか増えないので、
# 並列度は n とともにどんどん上がっていきます。n がとても小さいうちは、二分探索の余分なコストのせいで並列マージのスパンが少し大きくなりますが、
# n が少し大きくなれば、すぐに大きく引き離します。（ここでは読みやすさを優先してスライス `a[:mid]` を使っています。本当の実装ではインデックスを渡し、リストをコピーしません。）
#
# ## 5. チャレンジ：LeetCode 1114 Print in Order
#
# 問題の要点（私たち自身の言葉で）：あるクラスの三つのメソッド `first`、`second`、`third` が、それぞれ別のスレッドから呼び出されます。
# しかも三つのスレッドは、**どれが先に始まってもおかしくありません**。それでも、出力の順番が必ず first、second、third になるようにしてください。
#
# これはまさに「計算 DAG」の二本の辺、first → second → third です。
# `threading.Event` を使えば辺を作れます。前の部分が終わったら `set()` し、後ろの部分は始める前に `wait()` するのです。
# 下の `Foo` を完成させてください。各メソッドが受け取る引数は「何かを出力する」関数で、それを呼び出せば出力したことになります。

# %%
import threading


class Foo:
    def __init__(self):
        ### BEGIN SOLUTION
        self.first_done = threading.Event()
        self.second_done = threading.Event()
        ### END SOLUTION

    def first(self, print_first):
        ### BEGIN SOLUTION
        print_first()
        self.first_done.set()        # 辺 first → second
        ### END SOLUTION

    def second(self, print_second):
        ### BEGIN SOLUTION
        self.first_done.wait()       # first が終わるのを待つ
        print_second()
        self.second_done.set()       # 辺 second → third
        ### END SOLUTION

    def third(self, print_third):
        ### BEGIN SOLUTION
        self.second_done.wait()      # second が終わるのを待つ
        print_third()
        ### END SOLUTION

# %%
import time


def test_foo(rounds=20):
    """三つのスレッドを 6 通りの順番で起動し、それぞれ何度か試して、出力の順番を確かめる。"""
    rng = random.Random(1114)
    for start_order in itertools.permutations(["first", "second", "third"]):
        for _ in range(rounds):
            out, errors = [], []
            try:
                foo = Foo()
            except NotImplementedError:
                print("✏️ Foo はまだ書きかけのようです。書けたら、このセルをもう一度実行してください。")
                return False

            def worker(name, delay):
                time.sleep(delay)
                try:
                    getattr(foo, name)(lambda: out.append(name))
                except NotImplementedError:
                    errors.append(name)

            threads = [threading.Thread(target=worker, args=(name, rng.random() / 500), daemon=True)
                       for name in start_order]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=2)
            if errors:
                print("✏️ Foo はまだ書きかけのようです。書けたら、このセルをもう一度実行してください。")
                return False
            if any(t.is_alive() for t in threads):
                print(f"✗ 起動順が {start_order} のとき、待ち続けているスレッドがあります。止まってしまったのかもしれません。set() がちゃんと呼ばれているか確かめてみましょう。")
                return False
            if out != ["first", "second", "third"]:
                print(f"✗ 起動順が {start_order} のとき、出力の順番が {out} になりました。")
                return False
    print(f"✓ 6 通りの起動順をそれぞれ {rounds} 回ずつ試して、出力の順番はすべて正しくなりました。よくできました！")
    return True


test_foo()

# %% [markdown]
# ## 6. 小さな実験：本当にスレッドをいくつも動かす
#
# 下では 4 つのスレッドが、共有のカウンターにそれぞれ 2000 回ずつ 1 を足します。「読む」と「書く」の間で割り込まれやすくするために、
# 間に `time.sleep(0)` を入れてあります。「ほかのスレッドに先を譲ってもいいですよ」という意味です。
# 何も守らない版では、たいてい数え漏れが起きます。`Lock` で「読む、足す、書く」を割り込まれない一つのまとまりにすると、必ず正しくなります。
# 実行するたびに結果が変わるかもしれません。それこそが、競合状態のやっかいなところです。

# %%
def count_with_threads(use_lock, workers=4, times=2000):
    counter = {"x": 0}
    lock = threading.Lock()

    def unsafe():
        for _ in range(times):
            r = counter["x"]          # 読む
            time.sleep(0)             # ほかのスレッドが割り込むチャンスを作る
            counter["x"] = r + 1      # 1 を足して書き戻す

    def safe():
        for _ in range(times):
            with lock:                # 同時に入れるスレッドは一つだけ
                r = counter["x"]
                time.sleep(0)
                counter["x"] = r + 1

    threads = [threading.Thread(target=safe if use_lock else unsafe) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter["x"]


expected = 4 * 2000
got = count_with_threads(use_lock=False)
if got == expected:
    print(f"Lock なし：今回はたまたま {got} になりました。運がよかったですね。何度か実行すると、たいてい数え漏れが見られます。")
else:
    print(f"Lock なし：{expected} になるはずが、実際は {got} で、{expected - got} 回分の数え漏れがありました。")
print(f"Lock あり：{count_with_threads(use_lock=True)} になりました（{expected} になるはずです）。")

# %% [markdown]
# Lock で答えは正しくなりましたが、スレッドたちはカウンターの前で順番待ちをすることになり、並列にする利点は減ってしまいました。
# たいていは、アルゴリズムを書き直すほうがよい方法です。各スレッドがまず自分の変数に足し込み、最後にいくつかの小計を足し合わせれば、
# そもそも同じ場所を奪い合うことがありません。
#
# ## 次のステップ
#
# - LeetCode の問題：[1114. Print in Order の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/1114_print_in_order.py)（コメントは中国語）
# - 次のノートブックは `ch27-online-algorithms.ipynb` です。データが一件ずつ届き、そのたびにすぐ決めなければならないとき、大きく負けないためにはどうすればよいかを考えます。
