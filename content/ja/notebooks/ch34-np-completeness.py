# %% [markdown]
# # NP完全性（NP-Completeness）
#
# 対応する記事：[NP完全性（NP-Completeness）](https://algorithm.sectools.tw/ja/topics/np-completeness/)
#
# 1. 証拠を確かめる：部分和問題（完成した例）、頂点被覆と 3-SAT（練習）
# 2. SAT を総当たりで解いて、実行時間が爆発するのを見る
# 3. 帰着：3-SAT を「クリークを探す」問題に変え、ランダムな論理式でテストする
# 4. チャレンジ：数を k 個のグループに、和が等しくなるように分ける（LeetCode 698 のタイプ）
#
# このノートブックの論理式では、リテラルを整数で書きます。`3` は x3、`-3` は「x3 ではない」（¬x3）という意味です。
# 節はリストで、たとえば `[1, -2, 3]` は (x1 ∨ ¬x2 ∨ x3) を表します。論理式全体は節のリストです。

# %% [include] _check.py

# %% [markdown]
# ## 1. 証拠を確かめる
#
# NP の考え方は、「答えが『はい』なら、すばやく確かめられる短い証拠（certificate）がある」というものです。
# まずは完成した例として、部分和問題から始めましょう。問いは「`nums` からいくつかの数を選んで、合計をちょうど `target` にできるか？」で、
# 証拠は選んだ位置のリストです。検証者は、位置が正しく重複もないことを確かめてから、足し合わせるだけです。

# %%
def verify_subset_sum(nums, target, picked):
    """picked は選んだ位置（インデックス）のリスト。正しい証拠かどうかを確かめます。"""
    if len(set(picked)) != len(picked):          # 同じ数を 2 回選ぶことはできない
        return False
    if any(not 0 <= i < len(nums) for i in picked):
        return False
    return sum(nums[i] for i in picked) == target


print(verify_subset_sum([3, 34, 4, 12, 5, 2], 9, [2, 4]))     # 4 + 5 = 9 → True
print(verify_subset_sum([3, 34, 4, 12, 5, 2], 9, [0, 0, 0]))  # 同じ位置を何度も選んでいる → False

# %% [markdown]
# ### ✏️ 練習 1a：頂点被覆を確かめる
#
# グラフには `n` 個の頂点（0 から n − 1 の番号）があり、`edges` は組 `(u, v)` のリストです。
# 証拠 `cover` は頂点のリストです。次の 3 つを確かめてください。頂点の番号がすべて正しいこと、同じ頂点を 1 回と数えて k 個以下であること、どの辺も少なくとも一方の端が `cover` に入っていること。

# %% site
def verify_vertex_cover(n, edges, k, cover):
    """cover は「k 個以下の頂点ですべての辺を覆う」ことの証拠になっているか？"""
    ### BEGIN SOLUTION
    chosen = set(cover)
    if any(not 0 <= v < n for v in chosen):
        return False
    if len(chosen) > k:                          # 大きすぎる集合は認めない
        return False
    for u, v in edges:
        if u not in chosen and v not in chosen:
            return False                         # この辺は覆われていない
    return True
    ### END SOLUTION

# %%
SAMPLE_EDGES = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]
check(verify_vertex_cover, [
    ((6, SAMPLE_EDGES, 3, [1, 2, 4]), True),
    ((6, SAMPLE_EDGES, 3, [1, 4]), False),            # 辺 (0, 2) が覆われていない
    ((6, SAMPLE_EDGES, 3, [0, 1, 2, 3]), False),      # k 個を超えている
    ((6, SAMPLE_EDGES, 3, [1, 1, 2, 4]), True),       # 2 回書かれた頂点は 1 回と数える
    ((6, SAMPLE_EDGES, 3, [1, 2, 9]), False),         # 頂点 9 は存在しない
    ((3, [], 0, []), True),                           # 辺がないなら空集合で十分
])


def make_cover_case(rng):
    n = rng.randint(1, 7)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.4]
    cover = [rng.randrange(n) for _ in range(rng.randint(0, n))]
    return (n, edges, rng.randint(0, n), cover)


def cover_answer(n, edges, k, cover):
    s = set(cover)
    return len(s) <= k and all(u in s or v in s for u, v in edges)


check(verify_vertex_cover, random_cases(make_cover_case, cover_answer))

# %% [markdown]
# ### ✏️ 練習 1b：3-SAT を確かめる
#
# `values` は `{1: True, 2: False, 3: True}` のような辞書で、各変数の真偽を表します。
# 論理式に出てくる変数にすべて値があること、そしてどの節にも真のリテラルが少なくとも 1 つあることを確かめてください。
# リテラル `x` が正なら真偽は `values[x]`、負なら `not values[-x]` です。

# %% site
def verify_3sat(clauses, values):
    """この真偽の割り当てで、論理式のどの節も成り立つか？"""
    ### BEGIN SOLUTION
    for clause in clauses:
        ok = False
        for lit in clause:
            var = abs(lit)
            if var not in values:
                return False                     # 値のない変数がある：証拠が不完全
            if values[var] == (lit > 0):         # このリテラルは真
                ok = True
        if not ok:
            return False                         # この節のリテラルはすべて偽
    return True
    ### END SOLUTION

# %%
FORMULA = [[1, -2, 3], [-1, 2, 3], [1, 2, -3]]
check(verify_3sat, [
    ((FORMULA, {1: True, 2: True, 3: True}), True),
    ((FORMULA, {1: False, 2: True, 3: False}), False),    # 3 つ目の節のリテラルがすべて偽
    ((FORMULA, {1: True, 2: False}), False),               # x3 の値がない
    (([], {}), True),                                      # 節がない：空の AND は真
    (([[2]], {2: True}), True),
    (([[-2]], {2: True}), False),
])


def make_sat_values(rng):
    n = rng.randint(1, 4)
    clauses = [[rng.choice([1, -1]) * rng.randint(1, n) for _ in range(rng.randint(1, 3))]
               for _ in range(rng.randint(1, 5))]
    return (clauses, {v: rng.random() < 0.5 for v in range(1, n + 1)})


check(verify_3sat, random_cases(
    make_sat_values,
    lambda clauses, values: all(any(values[abs(x)] == (x > 0) for x in c) for c in clauses),
))

# %% [markdown]
# ## 2. 総当たり：時間が爆発するのを見る
#
# 確かめるのは速いことがわかりました。では「答えを見つける」のはどうでしょうか。いちばん素直な方法は、2ⁿ 通りの真偽の設定をすべて試すことです。
#
# ### ✏️ 練習 2：`brute_force_sat`
#
# 論理式を充足する `values` 辞書を返してください（1 から n までのどの変数にも値が必要です）。充足できなければ `None` を返します。
# ヒント：`itertools.product([False, True], repeat=n)` で、すべての組み合わせを列挙できます。

# %%
import itertools
import time

# %% site
def brute_force_sat(clauses, n):
    """2ⁿ 通りの設定をすべて試し、論理式を充足する values を返します。1 つもなければ None。"""
    ### BEGIN SOLUTION
    for bits in itertools.product([False, True], repeat=n):
        values = {v: bits[v - 1] for v in range(1, n + 1)}
        if all(any(values[abs(x)] == (x > 0) for x in c) for c in clauses):
            return values
    return None
    ### END SOLUTION

# %%
def _satisfied(clauses, values):
    return all(any(values.get(abs(x)) == (x > 0) for x in c) for c in clauses)


def _is_satisfiable(clauses, n):
    return any(_satisfied(clauses, dict(zip(range(1, n + 1), bits)))
               for bits in itertools.product([False, True], repeat=n))


def sat_answer_kind(clauses, n):
    """小さなラッパー：「充足不可能」か、答えが正しければ「見つかった」を返します。"""
    values = brute_force_sat(clauses, n)
    if values is None:
        return "充足不可能"
    if set(values) != set(range(1, n + 1)):
        return "値のない変数がある"
    return "見つかった" if _satisfied(clauses, values) else "割り当てが間違っている"


def make_formula(rng):
    n = rng.randint(1, 5)
    width = min(3, n)
    clauses = [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), width)]
               for _ in range(rng.randint(1, 9))]
    return (clauses, n)


check(sat_answer_kind, [
    ((FORMULA, 3), "見つかった"),
    (([[1], [-1]], 1), "充足不可能"),
    (([[1, 2], [1, -2], [-1, 2], [-1, -2]], 2), "充足不可能"),
    (([], 2), "見つかった"),
])
check(sat_answer_kind, random_cases(make_formula, lambda c, n: "見つかった" if _is_satisfiable(c, n) else "充足不可能"))

# %% [markdown]
# ### 小さな実験：確かめる vs. 解く
#
# わざと「節が多く、おそらく充足できない」ランダムな論理式を作り、総当たりが 2ⁿ 通りをすべて試さざるをえないようにします。
# 変数が 2 つ増えるごとに時間はおよそ 4 倍になりますが、1 つの設定を確かめるのは論理式を 1 回読むだけです。

# %%
def hard_formula(n, rng):
    return [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), 3)] for _ in range(6 * n)]


try:
    rng = random.Random(34)
    rows = []
    for n in [8, 10, 12, 14]:
        clauses = hard_formula(n, rng)
        start = time.perf_counter()
        values = brute_force_sat(clauses, n)
        solve = time.perf_counter() - start
        start = time.perf_counter()
        _satisfied(clauses, {v: True for v in range(1, n + 1)})
        verify = time.perf_counter() - start
        rows.append(f"{n:>6} {2 ** n:>12,} {solve * 1000:>11.1f}ms {verify * 1000:>11.3f}ms")
    print(f"{'変数 n':>5} {'設定 2ⁿ':>10} {'総当たり':>9} {'1 回の検証':>9}")
    print("\n".join(rows))
    print("この調子だと、n = 60 の論理式では 2⁶⁰ ≈ 10¹⁸ 通りを試す必要があり、コンピュータ 1 台では何万年かけても終わりません。")
except NotImplementedError:
    print("✏️ 先に上の brute_force_sat を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 3. 帰着：3-SAT → クリーク
#
# Web サイトの図解では、論理式をグラフに変えています。リテラル 1 つが頂点 1 つ（同じ節の頂点は 1 つのグループ）で、
# 異なるグループの 2 頂点が互いに矛盾しなければ辺で結びます。論理式が充足可能なのは、グラフにサイズ k（節の数）のクリークがあるとき、かつそのときに限ります。
#
# ### ✏️ 練習 3：`sat_to_clique`
#
# `(nodes, edges, k)` を返してください。`nodes[t] = (グループ番号, リテラル)`、`edges` は組 `(a, b)`（`a < b` で、どちらも nodes のインデックス）の集合、`k` は節の数です。

# %% site
def sat_to_clique(clauses):
    """3-CNF の論理式を「サイズ k のクリークを探す」問題に翻訳します。"""
    ### BEGIN SOLUTION
    nodes = []                                   # (グループ番号, リテラル)
    for i, clause in enumerate(clauses):
        for lit in clause:
            nodes.append((i, lit))               # リテラル 1 つにつき頂点 1 つ
    edges = set()
    for a in range(len(nodes)):
        for b in range(a + 1, len(nodes)):
            (i, x), (j, y) = nodes[a], nodes[b]
            if i != j and x != -y:               # 異なるグループで、矛盾しない
                edges.add((a, b))
    return nodes, edges, len(clauses)
    ### END SOLUTION

# %%
def has_clique(n_nodes, edges, k):
    """サイズ k のクリークがあるかを総当たりで調べます（テスト専用なので、遅くてもかまいません）。"""
    return any(all((a, b) in edges for a, b in itertools.combinations(group, 2))
               for group in itertools.combinations(range(n_nodes), k))


def reduction_shape(clauses):
    nodes, edges, k = sat_to_clique(clauses)
    return (len(nodes), len(edges), k)


def reduction_agrees(clauses, n):
    """両側の答えは一致するか？「論理式が充足可能」⇔「グラフにサイズ k のクリークがある」。"""
    nodes, edges, k = sat_to_clique(clauses)
    return has_clique(len(nodes), set(edges), k) == _is_satisfiable(clauses, n)


check(reduction_shape, [
    ((FORMULA,), (9, 21, 3)),
    (([[1], [-1]],), (2, 0, 2)),
    (([[1, 2], [1, -2], [-1, 2], [-1, -2]],), (8, 16, 4)),
])
cases = random_cases(make_formula, lambda c, n: True, count=150)
print("ランダムな論理式のうち、充足不可能なものの数：", sum(not _is_satisfiable(c, n) for (c, n), _ in cases))
check(reduction_agrees, cases)

# %% [markdown]
# クリークが見つかれば、そこから真偽の割り当てに戻ることもできます。クリークの中のリテラルをすべて真にすればよいのです。
# これは完成したデモで、練習 3 ができたら実行できます。

# %%
def clique_to_values(nodes, group, n):
    values = {v: True for v in range(1, n + 1)}       # 出てこない変数はどちらでもよい
    for t in group:
        lit = nodes[t][1]
        values[abs(lit)] = lit > 0
    return values


try:
    nodes, edges, k = sat_to_clique(FORMULA)
    group = next(g for g in itertools.combinations(range(len(nodes)), k)
                 if all((a, b) in edges for a, b in itertools.combinations(g, 2)))
    values = clique_to_values(nodes, group, 3)
    print("見つかったクリーク：", [nodes[t] for t in group])
    print("対応する割り当て：", values, "→ 論理式は成り立つ？", _satisfied(FORMULA, values))
except NotImplementedError:
    print("✏️ 先に上の sat_to_clique を書き上げてから、このセルを実行してください。")

# %% [markdown]
# ## 4. チャレンジ：和が等しい k 個のグループ
#
# 正の整数のリスト `nums` と数 `k` が与えられたとき、すべての数を、和がどれも等しい k 個のグループに分けられるかを問います。
# 部分和問題の親戚で、一般には NP完全です。でも数の個数が少なければ（16 個くらいまで）、
# ビットマスクを使った動的計画法で O(n · 2ⁿ) で解けます。LeetCode [698. Partition to K Equal Sum Subsets](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/) がまさにこのタイプの問題です。
#
# ヒント：各グループの目標は `total // k` です。長さ 2ⁿ の配列 `fill[mask]` に、「mask の数を使い終えたあと、
# いまのグループにどれだけ入っているか」を記録します（グループがいっぱいになったら 0 に戻して、次のグループを始めます）。ありえない状態は −1 にしておきます。

# %%
def can_partition_k(nums, k):
    """nums を、和がどれも同じ k 個のグループに分けられるか？"""
    ### BEGIN SOLUTION
    total = sum(nums)
    if k <= 0 or total % k:
        return False
    side = total // k
    if any(x > side for x in nums):
        return False
    n = len(nums)
    fill = [-1] * (1 << n)
    fill[0] = 0
    for mask in range(1 << n):
        if fill[mask] < 0:
            continue
        for i in range(n):
            nxt = mask | (1 << i)
            if nxt != mask and fill[nxt] < 0 and fill[mask] + nums[i] <= side:
                fill[nxt] = (fill[mask] + nums[i]) % side   # いっぱいになったら次のグループへ
    return fill[(1 << n) - 1] == 0
    ### END SOLUTION

# %%
def partition_brute(nums, k):
    """各数を k 個のグループのどれかに入れる kⁿ 通りの分け方を、すべて試します。"""
    if k <= 0:
        return False
    for owner in itertools.product(range(k), repeat=len(nums)):
        sums = [0] * k
        for x, o in zip(nums, owner):
            sums[o] += x
        if len(set(sums)) == 1:
            return True
    return False


check(can_partition_k, [
    (([4, 3, 2, 3, 5, 2, 1], 4), True),     # 5、1+4、2+3、2+3
    (([1, 2, 3, 4], 3), False),             # 合計 10 は 3 で割り切れない
    (([2, 2, 2, 2, 3, 3], 2), True),
    (([4, 4, 4, 3, 5], 4), False),         # 各グループは 5 にしたいが、4 と組める 1 がない
    (([7], 1), True),
    (([1, 1, 1, 1], 4), True),
])
check(can_partition_k, random_cases(
    lambda rng: ([rng.randint(1, 6) for _ in range(rng.randint(1, 6))], rng.randint(1, 4)),
    partition_brute,
))

# %% [markdown]
# ## 次に進むには
#
# - LeetCode：[698. Partition to K Equal Sum Subsets の解答](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0698_partition_to_k_equal_sum_subsets.py)（解答のコメントは中国語です）
# - 次のノートブックは `ch35-approximation.ipynb` です：最適な答えにこだわらず、「十分よい」ことが保証された答えを求める近似アルゴリズム。
