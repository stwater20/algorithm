# %% [markdown]
# # van Emde Boas 木
#
# サイトの解説記事：[van Emde Boas 木](https://algorithm.sectools.tw/ja/advanced-ds/van-emde-boas/)
#
# 1. 準備：`high`、`low`、`index` と、いちばん素朴なビットベクトル
# 2. `TwoLevel.successor` を自分で書く：√u 個のクラスターと summary 1 つ
# 3. `veb_insert` を自分で書く：最小値を外に置いて、各段の再帰を 1 回だけにする
# 4. `veb_successor` を自分で書く
# 5. チャレンジ：vEB 木で座席予約システムを作る（LeetCode 1845 のタイプ）
# 6. 小さな実験：再帰の段数は本当に log log u なの？

# %% [include] _check.py

# %% [markdown]
# ## 1. 準備：数を 2 つに分ける
#
# キーはすべて 0 から u − 1 までの整数で、u は 2 のべき乗です。u を √u 個の「クラスター」に分け、各クラスターが連続する √u 個の数を受け持つと考えます。
#
# - `high(x)`：x が何番目のクラスターにあるか。x をクラスターの大きさで割った商です。
# - `low(x)`：x がクラスターの中で何番目か。割った余りです。
# - `index(h, l)`：逆に、クラスター番号とクラスターの中の位置を元の数に戻します。
#
# u が平方数でない場合（たとえば 2⁵ = 32）は、クラスターの大きさを 2^⌊k/2⌋、クラスターの個数を 2^⌈k/2⌉ にします。

# %%
def split_sizes(u):
    """(クラスターの個数, 各クラスターの大きさ) を返します。u は 2 のべき乗で、4 以上でなければなりません。"""
    k = u.bit_length() - 1
    return 1 << ((k + 1) // 2), 1 << (k // 2)


def bitvector_successor(bits, x):
    """いちばん素朴なやり方：x + 1 から 1 マスずつうしろへ探します。最悪で u マス見ることになります。"""
    for y in range(x + 1, len(bits)):
        if bits[y]:
            return y
    return None


upper, lower = split_sizes(16)
x = 13
print(f"u = 16：クラスターは {upper} 個、各クラスターに数が {lower} 個")
print(f"high({x}) = {x // lower}、low({x}) = {x % lower}、元に戻すと {x // lower} × {lower} + {x % lower} = {x}")
bits = [False] * 16
for v in (1, 4, 6, 9, 11, 14):
    bits[v] = True
print("ビットベクトル：", "".join("1" if b else "0" for b in bits), "  successor(6) =", bitvector_successor(bits, 6))

# %% [markdown]
# ## 2. `TwoLevel.successor` を自分で書く
#
# ビットベクトルの上に「1 段重ねます」。`summary[h]` は、クラスター h に 1 が少なくとも 1 つあるかどうかを記録します。x の後続を探すときは、次のようにします。
#
# 1. まず x 自身のクラスターの中で、`low(x) + 1` からうしろを探します。見つかったらそれが答えです。
# 2. 見つからなければ、`summary` の中で `high(x)` よりうしろにある最初の空でないクラスター h' を探します。
# 3. 答えはクラスター h' の中の最初の 1 です。
#
# どのステップも見るのは多くても √u マスなので、O(√u) です。O(u) よりはずっとよいのですが、まだ十分ではありません。次の節の vEB 木で、これを O(log log u) にします。

# %% site
class TwoLevel:
    def __init__(self, u):
        self.u = u
        self.upper, self.lower = split_sizes(u)
        self.bits = [False] * u
        self.summary = [False] * self.upper

    def insert(self, x):
        self.bits[x] = True
        self.summary[x // self.lower] = True

    def delete(self, x):
        self.bits[x] = False
        h = x // self.lower
        start = h * self.lower
        self.summary[h] = any(self.bits[start:start + self.lower])

    def successor(self, x):
        """x より大きい最小の要素を返します。なければ None を返します。"""
        ### BEGIN SOLUTION
        h, l = divmod(x, self.lower)
        for j in range(l + 1, self.lower):              # 1. 自分のクラスターの中でうしろを探す
            if self.bits[h * self.lower + j]:
                return h * self.lower + j
        for g in range(h + 1, self.upper):              # 2. 次の空でないクラスター
            if self.summary[g]:
                for j in range(self.lower):             # 3. そのクラスターの最初の 1
                    if self.bits[g * self.lower + j]:
                        return g * self.lower + j
        return None
        ### END SOLUTION

# %%
def two_level_answers(u, members):
    s = TwoLevel(u)
    for v in members:
        s.insert(v)
    return [s.successor(x) for x in range(u)]


def brute_answers(u, members):
    return [min((v for v in members if v > x), default=None) for x in range(u)]


def make_set(rng):
    u = 1 << rng.randint(2, 7)
    return (u, rng.sample(range(u), rng.randint(0, u)))


check(two_level_answers, [
    ((16, [1, 4, 6, 9, 11, 14]), [1, 4, 4, 4, 6, 6, 9, 9, 9, 11, 11, 14, 14, 14, None, None]),
    ((4, []), [None, None, None, None]),
    ((32, [31]), [31] * 31 + [None]),
], name="TwoLevel.successor")
check(two_level_answers, random_cases(make_set, brute_answers), name="TwoLevel.successor")

# %% [markdown]
# ## 3. van Emde Boas 木の構造
#
# 前の節の考え方を「再帰」させます。各クラスターと summary も、それ自体が（もっと小さな）vEB 木です。
# さらに鍵となる小さな変更を 1 つ加えます。**どの木も自分の `min` と `max` を直接覚えておき、しかも `min` はクラスターに入れません。**
#
# このセルには、構造そのもの、`member`、そして削除 `veb_delete`（考え方は記事で説明しています）が入っています。そのまま実行してください。

# %%
class VEB:
    def __init__(self, u):
        self.u = u
        self.min = None
        self.max = None
        if u > 2:
            self.upper, self.lower = split_sizes(u)
            self.summary = VEB(self.upper)
            self.cluster = [VEB(self.lower) for _ in range(self.upper)]

    def high(self, x):
        return x // self.lower

    def low(self, x):
        return x % self.lower

    def index(self, h, l):
        return h * self.lower + l


def veb_member(V, x):
    if x == V.min or x == V.max:
        return True
    if V.u == 2:
        return False
    return veb_member(V.cluster[V.high(x)], V.low(x))


def veb_delete(V, x):
    """x を削除します（呼び出す前に x は必ず集合に入っています）。"""
    if V.min == V.max:                      # 要素が 1 つしか残っていない
        V.min = V.max = None
        return
    if V.u == 2:                            # 大きさ 2 で、0 と 1 の 2 つの要素がちょうどある
        V.min = V.max = 1 - x
        return
    if x == V.min:                          # 最小値を消す：最初の空でないクラスターから 1 つ借りて上げる
        first = V.summary.min
        x = V.index(first, V.cluster[first].min)
        V.min = x
    h = V.high(x)
    veb_delete(V.cluster[h], V.low(x))
    if V.cluster[h].min is None:            # クラスターが空になったら、summary からも消す
        veb_delete(V.summary, h)
        if x == V.max:
            last = V.summary.max
            V.max = V.min if last is None else V.index(last, V.cluster[last].max)
    elif x == V.max:
        V.max = V.index(h, V.cluster[h].max)


def contents(V):
    return [x for x in range(V.u) if veb_member(V, x)]

# %% [markdown]
# ### `veb_insert` を自分で書く
#
# 1. 木が空なら、`min` と `max` の両方を x にして終わりです。（クラスターには 1 つも触りません！）
# 2. x が `min` より小さければ、2 つを入れ替えます。x が新しい `min` になり、代わりに古い `min` を下に置くことにします。
# 3. u > 2 なら、h = `high(x)`、l = `low(x)` とします。
#    - クラスター h が空なら：まず `veb_insert(summary, h)` をして、それからクラスター h の `min` と `max` を直接 l にします（一発で完了し、再帰はしません）。
#    - クラスター h が空でなければ：`veb_insert(cluster[h], l)` をします。
# 4. x が `max` より大きければ、`max` を更新します。
#
# どの場合でも、各段で本当の再帰呼び出しは 1 回だけなので、O(log log u) です。テストデータでは、x が元々木の中にないことが保証されています。

# %% site
def veb_insert(V, x):
    """x を vEB 木 V に挿入します（x は元々 V の中にありません）。"""
    ### BEGIN SOLUTION
    if V.min is None:                       # 空：一発で完了
        V.min = V.max = x
        return
    if x < V.min:                           # 新しい最小値は外に置き、古いほうを下へ
        V.min, x = x, V.min
    if V.u > 2:
        h, l = V.high(x), V.low(x)
        if V.cluster[h].min is None:
            veb_insert(V.summary, h)        # ただ 1 回の再帰：クラスター h に中身ができたと登録する
            V.cluster[h].min = V.cluster[h].max = l
        else:
            veb_insert(V.cluster[h], l)     # ただ 1 回の再帰：クラスター h に入れる
    if x > V.max:
        V.max = x
    ### END SOLUTION

# %%
def build_veb(u, members):
    V = VEB(u)
    for v in members:
        veb_insert(V, v)
    return V


def insert_result(u, members):
    V = build_veb(u, members)
    return contents(V), V.min, V.max


check(insert_result, [
    ((16, [9, 3, 10]), ([3, 9, 10], 3, 10)),
    ((16, [7]), ([7], 7, 7)),
    ((2, [1, 0]), ([0, 1], 0, 1)),
    ((16, []), ([], None, None)),
], name="veb_insert")
check(insert_result, random_cases(
    lambda rng: (lambda u: (u, rng.sample(range(u), rng.randint(0, u))))(1 << rng.randint(1, 8)),
    lambda u, members: (sorted(members), min(members, default=None), max(members, default=None)),
), name="veb_insert")

# %% [markdown]
# ## 4. `veb_successor` を自分で書く
#
# 1. 大きさ 2 の木：「x が 0 で、しかも max が 1」のときだけ答えは 1 です。それ以外は後続がありません。
# 2. x が `min` より小さければ、答えは `min` です。
# 3. h = `high(x)`、l = `low(x)` とします。クラスター h の `max` があって、しかも l より大きければ、答えはクラスター h の中にあります。
#    `index(h, veb_successor(cluster[h], l))` です。
# 4. そうでなければ、summary の中で h の後続 h' を探します。見つからなければ答えはなく、見つかれば答えは `index(h', cluster[h'].min)` です。
#
# ステップ 3 とステップ 4 はどちらか一方しか起こらないので、やはり各段で再帰は 1 回だけです。

# %% site
def veb_successor(V, x):
    """V の中で x より大きい最小の要素を返します。なければ None を返します。"""
    ### BEGIN SOLUTION
    if V.u == 2:
        return 1 if x == 0 and V.max == 1 else None
    if V.min is not None and x < V.min:
        return V.min
    h, l = V.high(x), V.low(x)
    max_low = V.cluster[h].max
    if max_low is not None and l < max_low:         # 答えは自分のクラスターにある
        return V.index(h, veb_successor(V.cluster[h], l))
    nxt = veb_successor(V.summary, h)               # 次の空でないクラスター
    if nxt is None:
        return None
    return V.index(nxt, V.cluster[nxt].min)
    ### END SOLUTION

# %%
def veb_answers(u, members):
    V = build_veb(u, members)
    return [veb_successor(V, x) for x in range(u)]


def mixed_ops(u, ops):
    """挿入・削除・問い合わせを混ぜて行い、各問い合わせの答えを返します。"""
    V, out = VEB(u), []
    for op, x in ops:
        if op == "add" and not veb_member(V, x):
            veb_insert(V, x)
        elif op == "remove" and veb_member(V, x):
            veb_delete(V, x)
        elif op == "next":
            out.append(veb_successor(V, x))
    return out


def brute_mixed(u, ops):
    have, out = set(), []
    for op, x in ops:
        if op == "add":
            have.add(x)
        elif op == "remove":
            have.discard(x)
        elif op == "next":
            out.append(min((v for v in have if v > x), default=None))
    return out


check(veb_answers, [
    ((16, [1, 4, 6, 9, 11, 14]), [1, 4, 4, 4, 6, 6, 9, 9, 9, 11, 11, 14, 14, 14, None, None]),
    ((16, []), [None] * 16),
    ((2, [1]), [1, None]),
], name="veb_successor")
check(veb_answers, random_cases(make_set, brute_answers), name="veb_successor")
check(mixed_ops, random_cases(
    lambda rng: (lambda u: (u, [(rng.choice(["add", "add", "remove", "next"]), rng.randrange(u)) for _ in range(rng.randint(0, 80))]))(1 << rng.randint(1, 8)),
    brute_mixed,
), name="veb_successor")

# %% [markdown]
# ## 5. チャレンジ：座席予約システム
#
# 教室に n 個の座席（番号 1 から n）があり、最初はすべて空いています。次のクラスを書いてください。
#
# - `reserve()`：「番号がいちばん小さい空席」を予約し、その番号を返します。
# - `unreserve(seat)`：ある座席の予約を取り消し、空席に戻します。
# - `reserve_from(k)`：「番号が k 以上の空席のうち、いちばん小さいもの」を予約して番号を返します。そのような空席がなければ -1 を返します。
#
# 最初の 2 つの操作は、LeetCode [1845. Seat Reservation Manager](https://leetcode.com/problems/seat-reservation-manager/) のタイプそのものです。
# 3 つ目の操作には「後続」の問い合わせが必要で、二分ヒープでは手に負えません。まさに vEB 木の出番です。
# テストでは、`reserve()` が呼ばれるときには必ず空席が残っていて、`unreserve` に渡す座席は必ず予約済みであることが保証されています。
#
# ヒント：「空席」を vEB 木に入れておきます。宇宙の大きさは「n より大きい最小の 2 のべき乗」にします。「k 以上」は「k − 1 より大きい」と同じです。

# %%
class SeatManager:
    def __init__(self, n):
        ### BEGIN SOLUTION
        u = 2
        while u <= n:
            u *= 2
        self.n = n
        self.free = VEB(u)
        for seat in range(1, n + 1):        # 最初はすべて空席
            veb_insert(self.free, seat)
        ### END SOLUTION

    def reserve(self):
        ### BEGIN SOLUTION
        seat = self.free.min
        veb_delete(self.free, seat)
        return seat
        ### END SOLUTION

    def unreserve(self, seat):
        ### BEGIN SOLUTION
        veb_insert(self.free, seat)
        ### END SOLUTION

    def reserve_from(self, k):
        ### BEGIN SOLUTION
        if k > self.n:                      # 座席番号は最大でも n まで
            return -1
        seat = veb_successor(self.free, k - 1)
        if seat is None:
            return -1
        veb_delete(self.free, seat)
        return seat
        ### END SOLUTION

# %%
def run_seats(n, ops):
    m, out = SeatManager(n), []
    for op in ops:
        if op[0] == "reserve":
            out.append(m.reserve())
        elif op[0] == "from":
            out.append(m.reserve_from(op[1]))
        else:
            m.unreserve(op[1])
            out.append(None)
    return out


def brute_seats(n, ops):
    free, out = set(range(1, n + 1)), []
    for op in ops:
        if op[0] == "reserve":
            seat = min(free)
            free.remove(seat)
            out.append(seat)
        elif op[0] == "from":
            seat = min((s for s in free if s >= op[1]), default=-1)
            free.discard(seat)
            out.append(seat)
        else:
            free.add(op[1])
            out.append(None)
    return out


def make_seat_ops(rng):
    n = rng.randint(1, 40)
    free, taken, ops = set(range(1, n + 1)), set(), []
    for _ in range(rng.randint(0, 60)):
        r = rng.random()
        if r < 0.4 and free:
            seat = min(free)
            ops.append(("reserve",))
        elif r < 0.7:
            k = rng.randint(1, n + 2)
            seat = min((s for s in free if s >= k), default=None)
            ops.append(("from", k))
        elif taken:
            seat = rng.choice(sorted(taken))
            ops.append(("unreserve", seat))
            taken.remove(seat)
            free.add(seat)
            continue
        else:
            continue
        if seat is not None:
            free.remove(seat)
            taken.add(seat)
    return (n, ops)


check(run_seats, [
    ((5, [("reserve",), ("reserve",), ("unreserve", 1), ("reserve",), ("from", 4), ("from", 4), ("from", 5)]), [1, 2, None, 1, 4, 5, -1]),
    ((1, [("from", 2), ("reserve",)]), [-1, 1]),
], name="SeatManager")
check(run_seats, random_cases(make_seat_ops, brute_seats), name="SeatManager")

# %% [markdown]
# ## 6. 小さな実験：再帰の段数
#
# `veb_successor` を、段数を数える版（中で元の関数を呼びます）にこっそり差し替えて、宇宙が大きくなると最大で何段まで潜るかを見てみます。
# u を 2⁴ から 2¹⁶ にすると 4000 倍も大きくなるのに、段数は 3 から 5 になるだけです。1 段増えるごとに、宇宙の「桁数」が 2 倍になるのです。

# %%
def deepest_call(u, count=300, seed=20):
    rng = random.Random(seed)
    V = VEB(u)
    for v in rng.sample(range(u), min(count, u // 2)):
        veb_insert(V, v)
    original = globals()["veb_successor"]
    depth = best = 0

    def counting(T, x):
        nonlocal depth, best
        depth += 1
        best = max(best, depth)
        try:
            return original(T, x)
        finally:
            depth -= 1

    globals()["veb_successor"] = counting
    try:
        for x in rng.sample(range(u), min(u, 2000)):
            counting(V, x)
    finally:
        globals()["veb_successor"] = original
    return best


try:
    for k in (4, 8, 16):
        print(f"u = 2^{k:<2}（{1 << k:>6,}）：最大 {deepest_call(1 << k)} 段、log₂ log₂ u = {k.bit_length() - 1}")
except NotImplementedError:
    print("✏️ 先に上の veb_insert と veb_successor を完成させてから、このセルを実行してください。")

# %% [markdown]
# 段数はおよそ log₂ log₂ u です（最後に大きさ 2 の小さな木に当たるので、もう 1 段加わります）。宇宙が 2³² ほど大きくても、5、6 段で済みます。
# 代償は空間です。上の u = 2¹⁶ の木は、中にいくつ数を入れるかに関係なく、作るだけで何万個もの小さなオブジェクトを用意しなければなりません。
# 記事の最後で触れたハッシュ表版や y-fast トライは、この問題を解決するためのものです。
#
# ## 次に学ぶこと
#
# - この章の考え方は、LeetCode 1845（座席予約）のような「整数の範囲がそれほど大きくなく、次の空きを探す」問題と組み合わせて練習するのにぴったりです。
# - 次のノートブックは `ch20-elementary-graph-algorithms.ipynb` です。第 6 部に入り、グラフの上で答えを探し始めます。
