# %% [markdown]
# # 近似アルゴリズム（Approximation Algorithms）
#
# 対応する記事：[近似アルゴリズム（Approximation Algorithms）](https://algorithm.sectools.tw/ja/topics/approximation/)
#
# 1. 頂点被覆の 2 近似（練習）を、総当たりで見つけた最適解と比べる
# 2. メトリック TSP：最小全域木 ＋ 行きがけ順（練習）
# 3. 集合被覆の貪欲法（練習）
# 4. 小さな実験：ランダムな MAX-3-SAT、線形計画の丸め、部分和問題の FPTAS
# 5. チャレンジ：最短の共通超文字列（LeetCode 943 のタイプ）の厳密解と、貪欲法による近似
#
# どの近似アルゴリズムも「総当たりで見つけた最適解」と並べて、保証が本当に成り立っていることを自分の目で確かめられるようにしています。

# %% [include] _check.py

# %%
import itertools
import math

# %% [markdown]
# ## 1. 頂点被覆：両端をどちらも取る
#
# 毎回、まだ覆われていない辺 `(u, v)` を 1 本とり、`u` と `v` の両方を答えに入れて、それらに接する辺をすべて消します。
# 「どれか 1 本の辺を選ぶ」ときは `edges` の順番に従い、毎回リストに残っている最初の辺をとってください。`set` を返します。

# %% site
def approx_vertex_cover(edges):
    """頂点被覆の 2 近似：頂点の集合を返します。大きさは最適な答えの 2 倍以下であることが保証されます。"""
    ### BEGIN SOLUTION
    cover = set()
    remaining = list(edges)                  # まだ覆われていない辺
    while remaining:
        u, v = remaining[0]                  # どれか 1 本の辺を選ぶ
        cover.update((u, v))                 # 両端をどちらも取る
        remaining = [(a, b) for a, b in remaining
                     if a not in cover and b not in cover]
    return cover
    ### END SOLUTION

# %%
def min_vertex_cover_size(n, edges):
    """総当たり：大きさを小さいほうから順に試して、最小の頂点被覆を見つけます。とても小さなグラフ専用です。"""
    for size in range(n + 1):
        for group in itertools.combinations(range(n), size):
            s = set(group)
            if all(u in s or v in s for u, v in edges):
                return size
    return n


def cover_report(n, edges):
    """（正しい被覆か、最適の 2 倍以内か）を返します。"""
    c = approx_vertex_cover(edges)
    valid = all(u in c or v in c for u, v in edges)
    return (valid, len(c) <= 2 * min_vertex_cover_size(n, edges))


def make_graph(rng):
    n = rng.randint(1, 8)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.35]
    rng.shuffle(edges)                       # 順番を混ぜるのは、「どれか 1 本の辺を選ぶ」方法を変えるのと同じ
    return (n, edges)


STAR = [(0, k) for k in range(1, 6)]         # 中心 0 が 1～5 と結ばれている
PAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]     # 離ればなれの 4 本の辺
check(approx_vertex_cover, [
    ((STAR,), {0, 1}),                       # 最適は {0}：ちょうど 2 倍
    ((PAIRS,), set(range(8))),               # 最適は 4 個：ちょうど 2 倍
    (([],), set()),
    (([(0, 1), (1, 2), (2, 3)],), {0, 1, 2, 3}),
])
check(cover_report, random_cases(make_graph, lambda n, edges: (True, True)))

# %% [markdown]
# 小さな実験：たくさんのランダムなグラフで、近似解はふつう最適解の何倍くらいになるでしょうか。

# %%
try:
    rng = random.Random(35)
    ratios = []
    for _ in range(300):
        n, edges = make_graph(rng)
        if edges:
            ratios.append(len(approx_vertex_cover(edges)) / min_vertex_cover_size(n, edges))
    print(f"比の平均 {sum(ratios) / len(ratios):.2f}、最悪 {max(ratios):.2f}。保証された上限は 2 です")
except NotImplementedError:
    print("✏️ 先に上の approx_vertex_cover を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 2. メトリック TSP：最小全域木に沿って歩く
#
# 下に第 21 章のプリム法を用意しました。地点 0 から最小全域木を育て、各地点の木の中での親を返します（地点 0 の親は −1）。
# `approx_tsp` を完成させてください。各頂点の子を番号の小さい順に並べ、行きがけ順でたどり、最後に 0 に戻ります。
# 返す巡回路は `[0, 3, 1, 2, 0]` のように、0 で始まり 0 で終わります。

# %%
def prim_mst(dist):
    """dist[i][j] は 2 地点間の距離。parent を返します。parent[v] は最小全域木での v の親です。"""
    n = len(dist)
    best, parent, done = [math.inf] * n, [-1] * n, [False] * n
    best[0] = 0
    for _ in range(n):
        u = min((v for v in range(n) if not done[v]), key=lambda v: best[v])
        done[u] = True
        for v in range(n):
            if not done[v] and dist[u][v] < best[v]:
                best[v], parent[v] = dist[u][v], u
    return parent

# %% site
def approx_tsp(dist):
    """メトリック TSP の 2 近似：最小全域木を行きがけ順でたどり、出発地点に戻ります。"""
    ### BEGIN SOLUTION
    parent = prim_mst(dist)                  # 地点 0 から MST を育てる
    n = len(dist)
    children = [[] for _ in range(n)]
    for v in range(1, n):
        children[parent[v]].append(v)        # 番号の小さい順に加わる
    order = []

    def preorder(u):
        order.append(u)                      # 初めて訪れたときに記録する
        for c in children[u]:
            preorder(c)

    preorder(0)
    return order + [0]                       # 順番どおりに回り、出発地点に戻る
    ### END SOLUTION

# %%
def tour_length(dist, tour):
    return sum(dist[a][b] for a, b in zip(tour, tour[1:]))


def best_tour_length(dist):
    n = len(dist)
    return min(tour_length(dist, (0,) + p + (0,)) for p in itertools.permutations(range(1, n)))


def distances(points):
    return [[math.dist(p, q) for q in points] for p in points]


def tsp_report(points):
    """（正しい巡回路か、長さが最適の 2 倍以内か）を返します。"""
    dist = distances(points)
    tour = approx_tsp(dist)
    valid = tour[0] == tour[-1] == 0 and sorted(tour[:-1]) == list(range(len(points)))
    return (valid, tour_length(dist, tour) <= 2 * best_tour_length(dist) + 1e-9)


SQUARE = [(0, 0), (4, 0), (4, 3), (0, 3), (2, 6)]
check(approx_tsp, [
    ((distances(SQUARE),), [0, 3, 4, 2, 1, 0]),
    ((distances([(0, 0), (5, 5)]),), [0, 1, 0]),
    ((distances([(0, 0)]),), [0, 0]),
    ((distances([(0, 0), (1, 0), (2, 0), (3, 0)]),), [0, 1, 2, 3, 0]),
])
check(tsp_report, random_cases(
    lambda rng: ([(rng.randint(0, 50), rng.randint(0, 50)) for _ in range(rng.randint(2, 7))],),
    lambda pts: (True, True),
))

# %% [markdown]
# 小さな実験：MST の長さ、近似の巡回路、最適な巡回路は、いつも MST ≤ 最適 ≤ 近似 ≤ 2 × MST を満たします。

# %%
try:
    rng = random.Random(2026)
    for trial in range(5):
        pts = [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(8)]
        dist = distances(pts)
        parent = prim_mst(dist)
        mst = sum(dist[v][parent[v]] for v in range(1, len(pts)))
        approx = tour_length(dist, approx_tsp(dist))
        opt = best_tour_length(dist)
        print(f"MST {mst:6.1f} ≤ 最適 {opt:6.1f} ≤ 近似 {approx:6.1f} ≤ 2·MST {2 * mst:6.1f}   比 {approx / opt:.2f}")
except NotImplementedError:
    print("✏️ 先に上の approx_tsp を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 3. 集合被覆：毎回いちばんお得なものを選ぶ
#
# `sets` は Python の `set` のリストです。毎回「まだ覆われていない要素との共通部分がいちばん大きい」集合を選びます。
# **同点なら番号のいちばん小さいもの**を選び、すべて覆われるまで続けます。選んだ番号を（選んだ順に）返してください。必ず全体を覆えると仮定してかまいません。

# %% site
def greedy_set_cover(universe, sets):
    """集合被覆の貪欲法：毎回、新しい要素をいちばん多く覆う集合を選びます。"""
    ### BEGIN SOLUTION
    uncovered = set(universe)                # まだ覆われていない要素
    chosen = []
    while uncovered:
        best = max(range(len(sets)),
                   key=lambda i: len(sets[i] & uncovered))   # 同点なら max は最初のものを残す
        chosen.append(best)
        uncovered -= sets[best]
    return chosen
    ### END SOLUTION

# %%
def greedy_reference(universe, sets):
    uncovered, chosen = set(universe), []
    while uncovered:
        gains = [len(s & uncovered) for s in sets]
        best = gains.index(max(gains))
        chosen.append(best)
        uncovered -= sets[best]
    return chosen


def make_set_cover(rng):
    n = rng.randint(1, 8)
    sets = [set(rng.sample(range(1, n + 1), rng.randint(1, n))) for _ in range(rng.randint(1, 6))]
    for x in range(1, n + 1):                # どの要素も少なくとも 1 つの集合に入るようにする
        if not any(x in s for s in sets):
            rng.choice(sets).add(x)
    return (set(range(1, n + 1)), sets)


TRAP = [{1, 2, 3}, {4, 5, 6}, {1, 2, 4, 5}, {2, 3}, {5, 6}]
check(greedy_set_cover, [
    ((range(1, 7), TRAP), [2, 0, 1]),        # 最適は [0, 1] だけで足りるが、貪欲法は 1 つ多く使う
    (({1, 2, 3}, [{1}, {2}, {3}, {1, 2, 3}]), [3]),
    (({1, 2}, [{1}, {2}]), [0, 1]),
    ((set(), [{1}]), []),
])
check(greedy_set_cover, random_cases(make_set_cover, greedy_reference))

# %% [markdown]
# 小さな実験：貪欲法が使う集合の数を、最適な答えや H(s) の保証と比べるとどうでしょうか？（s はいちばん大きな集合の大きさ）

# %%
def min_set_cover_size(universe, sets):
    for k in range(len(sets) + 1):
        for group in itertools.combinations(sets, k):
            if set().union(*group) >= set(universe):
                return k
    return len(sets)


def bigger_set_cover(rng, n=10, m=8):
    sets = [set(rng.sample(range(1, n + 1), rng.randint(2, 5))) for _ in range(m)]
    for x in range(1, n + 1):
        if not any(x in s for s in sets):
            rng.choice(sets).add(x)
    return set(range(1, n + 1)), sets


try:
    rng = random.Random(7)
    worse, worst = 0, 1.0
    examples = [(set(range(1, 7)), TRAP)] + [bigger_set_cover(rng) for _ in range(300)]
    for universe, sets in examples:
        g, opt = len(greedy_set_cover(universe, sets)), min_set_cover_size(universe, sets)
        h = sum(1 / k for k in range(1, max(len(s) for s in sets) + 1))
        assert g <= h * opt + 1e-9               # 保証はいつも成り立つ
        worse += g > opt
        worst = max(worst, g / opt)
    print(f"{len(examples)} 個の例のうち、貪欲法が最適より多くの集合を使ったのは {worse} 回、最悪でも最適の {worst:.2f} 倍で、")
    print("H(s) の保証を超えたものは 1 つもありませんでした。")
except NotImplementedError:
    print("✏️ 先に上の greedy_set_cover を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 4. 3 つの小さな実験（コードはすべて書いてあるので、実行するだけです）
#
# ### 4-1 ランダムな MAX-3-SAT
#
# 各変数についてコインを 1 回投げます。各節（3 つの異なる変数）が成り立つ確率は 7/8 なので、平均すると 7m/8 個の節が成り立ちます。

# %%
def count_satisfied(clauses, values):
    return sum(any(values[abs(x)] == (x > 0) for x in c) for c in clauses)


rng = random.Random(8)
n, m = 12, 100
clauses = [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), 3)] for _ in range(m)]
results = []
for _ in range(3000):
    values = {v: rng.random() < 0.5 for v in range(1, n + 1)}
    results.append(count_satisfied(clauses, values))
best = max(count_satisfied(clauses, dict(zip(range(1, n + 1), bits)))
           for bits in itertools.product([False, True], repeat=n))
print(f"ランダムな設定で成り立つ節は平均 {sum(results) / len(results):.1f} 個（7m/8 = {7 * m / 8}）、最適は {best} 個")

# %% [markdown]
# ### 4-2 線形計画の丸め（重み付き頂点被覆）
#
# 頂点被覆の線形計画には特別な性質があります。どの xᵥ も 0、½、1 のどれかになる最適解が必ずあるのです。
# そこで小さなグラフでは、こうした「半整数」の解 3ⁿ 通りをすべて試すことで線形計画を解き、xᵥ ≥ ½ の頂点を選びます。

# %%
def lp_vertex_cover(n, edges, w):
    best, best_x = math.inf, None
    for x in itertools.product([0, 0.5, 1], repeat=n):
        if all(x[u] + x[v] >= 1 for u, v in edges):
            cost = sum(w[v] * x[v] for v in range(n))
            if cost < best:
                best, best_x = cost, x
    return best, best_x


def weighted_opt(n, edges, w):
    return min(sum(w[v] for v in range(n) if mask >> v & 1)
               for mask in range(1 << n)
               if all(mask >> u & 1 or mask >> v & 1 for u, v in edges))


rng = random.Random(3)
for trial in range(5):
    n = 6
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.45]
    w = [rng.randint(1, 9) for _ in range(n)]
    lp, x = lp_vertex_cover(n, edges, w)
    rounded = sum(w[v] for v in range(n) if x[v] >= 0.5)
    opt = weighted_opt(n, edges, w)
    print(f"LP の下限 {lp:5.1f} ≤ 最適 {opt:3} ≤ 丸めた結果 {rounded:3} ≤ 2 × 下限 {2 * lp:5.1f}")

# %% [markdown]
# ### 4-3 部分和問題の FPTAS
#
# 刈り込みのおかげで、リストはずっと短いままです。ε が小さいほど答えは正確になりますが、リストは長くなります。

# %%
def trim(sums, delta):
    kept = [sums[0]]
    for y in sums[1:]:
        if y > kept[-1] * (1 + delta):       # 最後に残した数から十分離れているときだけ残す
            kept.append(y)
    return kept


def approx_subset_sum(nums, target, eps):
    delta, sums, longest = eps / (2 * len(nums)), [0], 1
    for x in nums:
        merged = sorted(set(sums + [s + x for s in sums]))
        sums = [s for s in trim(merged, delta) if s <= target]
        longest = max(longest, len(sums))
    return max(sums), longest


def exact_subset_sum(nums, target):
    sums = {0}
    for x in nums:
        sums |= {s + x for s in sums if s + x <= target}
    return max(sums), len(sums)


rng = random.Random(11)
nums = [rng.randint(1000, 9999) for _ in range(18)]
target = sum(nums) // 3
exact, size = exact_subset_sum(nums, target)
print(f"厳密な答え {exact}。厳密なリストは {size:,} 個の合計にまでふくらみます")
for eps in [0.5, 0.1, 0.01]:
    value, longest = approx_subset_sum(nums, target, eps)
    print(f"ε = {eps:<4}：近似の答え {value}（差 {(exact - value) / exact:.3%}）、リストの長さは最大でも {longest}")

# %% [markdown]
# ## 5. チャレンジ：最短の共通超文字列
#
# いくつかの文字列（どれもほかの文字列の部分文字列ではない）が与えられたとき、そのすべてを含むいちばん短い文字列を求めます。
# この問題は NP困難ですが、文字列が十数個くらいなら、ビットマスクを使った動的計画法で正確に解けます。
# `dp[mask][last]` =「mask の文字列を使い終え、最後が last である」ときの最短の長さ、とします。
# LeetCode [943. Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/) がまさにこのタイプの問題です。
#
# ヒント：まず `overlap[i][j]`、つまり文字列 i の末尾と文字列 j の先頭が最大で何文字重なるかを計算します。そうすると j をつなげるときに増えるのは `len(words[j]) - overlap[i][j]` 文字だけです。
# 最後に文字列を組み立て直せるように、「どこから来たか」を記録しておくのを忘れずに。

# %%
def shortest_superstring(words):
    """words のすべての単語を含む、いちばん短い文字列を返します。"""
    ### BEGIN SOLUTION
    n = len(words)
    overlap = [[0] * n for _ in range(n)]
    for i, a in enumerate(words):
        for j, b in enumerate(words):
            if i != j:
                for k in range(min(len(a), len(b)) - 1, 0, -1):
                    if a.endswith(b[:k]):
                        overlap[i][j] = k
                        break
    full = (1 << n) - 1
    dp = [[math.inf] * n for _ in range(1 << n)]
    back = [[-1] * n for _ in range(1 << n)]
    for i in range(n):
        dp[1 << i][i] = len(words[i])
    for mask in range(1 << n):
        for last in range(n):
            if dp[mask][last] == math.inf:
                continue
            for nxt in range(n):
                if mask >> nxt & 1:
                    continue
                cand = dp[mask][last] + len(words[nxt]) - overlap[last][nxt]
                if cand < dp[mask | 1 << nxt][nxt]:
                    dp[mask | 1 << nxt][nxt] = cand
                    back[mask | 1 << nxt][nxt] = last
    last = min(range(n), key=lambda i: dp[full][i])
    order, mask = [], full
    while last != -1:                        # back[] を逆にたどって、つなぐ順番を得る
        order.append(last)
        mask, last = mask ^ (1 << last), back[mask][last]
    order.reverse()
    result = words[order[0]]
    for a, b in zip(order, order[1:]):
        result += words[b][overlap[a][b]:]
    return result
    ### END SOLUTION

# %%
def merge_in_order(words):
    """文字列を順番につなげます。毎回できるだけ多く重ねます。"""
    result = words[0]
    for w in words[1:]:
        k = next(k for k in range(min(len(result), len(w)), -1, -1) if result.endswith(w[:k]))
        result += w[k:]
    return result


def brute_superstring_length(words):
    return min(len(merge_in_order(list(p))) for p in itertools.permutations(words))


def superstring_report(words):
    s = shortest_superstring(words)
    return (all(w in s for w in words), len(s))


def make_words(rng):
    while True:
        words = list({"".join(rng.choice("abc") for _ in range(rng.randint(2, 5))) for _ in range(rng.randint(1, 5))})
        if not any(a != b and a in b for a in words for b in words):
            return (sorted(words),)


check(superstring_report, [
    ((["cat", "atom", "tomb"],), (True, 6)),           # catomb
    ((["ab", "bc", "ca"],), (True, 4)),                 # abca、bcab、cabc のどれか
    ((["xyz"],), (True, 3)),
    ((["ab", "cd"],), (True, 4)),                       # 重なりがないので、そのままつなげる
])
check(superstring_report, random_cases(make_words, lambda words: (True, brute_superstring_length(words))))

# %% [markdown]
# 文字列がたくさんあると、2ⁿ の動的計画法でも追いつきません。よく使われる近似は**貪欲な結合**で、毎回いちばん多く重なる 2 つの文字列を 1 つにまとめます。
# 下で厳密な答えと比べてみます（長さは最適の 3.5 倍以下であることがわかっていて、2 倍を超えることはないと予想されています）。

# %%
def greedy_superstring(words):
    words = list(words)
    while len(words) > 1:
        best = (-1, 0, 1)
        for i, a in enumerate(words):
            for j, b in enumerate(words):
                if i != j:
                    k = next(k for k in range(min(len(a), len(b)), -1, -1) if a.endswith(b[:k]))
                    best = max(best, (k, -i, -j))
        k, i, j = best[0], -best[1], -best[2]
        merged = words[i] + words[j][k:]
        words = [w for t, w in enumerate(words) if t not in (i, j)] + [merged]
    return words[0]


try:
    rng = random.Random(943)
    worst = 1.0
    for _ in range(200):
        (words,) = make_words(rng)
        worst = max(worst, len(greedy_superstring(words)) / len(shortest_superstring(words)))
    print(f"ランダムな文字列の組 200 個で、貪欲な結合は最悪でも厳密な答えの {worst:.2f} 倍でした")
except NotImplementedError:
    print("✏️ 先に上の shortest_superstring を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 次に進むには
#
# - LeetCode：[943. Find the Shortest Superstring の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0943_find_the_shortest_superstring.py)（解答のコメントは中国語です）
# - 次のノートブックは `appA-summations.ipynb` です：この章で使った調和数や対数の見積もりなど、和の道具をしっかり固めます。
