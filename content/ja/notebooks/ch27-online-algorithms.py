# %% [markdown]
# # オンラインアルゴリズム（Online Algorithms）
#
# サイトの解説ページ：[オンラインアルゴリズム](https://algorithm.sectools.tw/ja/topics/online-algorithms/)
#
# オンラインアルゴリズムに見えるのは、いつも「今」だけです。データは一つずつ届き、そのたびにすぐ決めなければならず、全部を見てから考えることはできません。
# 「後から答えを知っている最善のやり方」（オフライン最適、OPT）をものさしにして、オンラインの戦略が最大でどれだけ負けるかを測ってみましょう。
#
# 1. シェアサイクルを借りるか自転車を買うか：`rent_or_buy_cost` を自分で書き、最悪の比を見つける
# 2. 探索リスト：`mtf_cost`（Move-to-Front のコスト）を自分で書く
# 3. キャッシュ：`lru_misses` と `opt_misses` を自分で書き、OPT は総当たりと照らし合わせる
# 4. 挑戦：O(1) の LRU キャッシュ（LeetCode 146 のタイプの問題）
# 5. 小さな実験：敵対者は LRU をどこまで追い詰められるか

# %% [include] _check.py

# %% [markdown]
# ## 1. シェアサイクルを借りるか、自転車を買うか
#
# シェアサイクルは 1 日 `rent` ドルで借りられ、自転車は 1 台 `buy` ドルで買えます。全部で何日乗るかは分かりません。今日も乗るかどうかは、毎朝になって初めて分かります。
#
# 戦略は「何日目に買うつもりか」で表せます。`buy_day = x` は、最初の x − 1 日は借り、x 日目に（その日も乗るなら）買って、その後は無料で乗ることを表します。
# `buy_day = None` は、買わずにずっと借り続けることを表します。
#
# `rent_or_buy_cost(days, buy_day, rent, buy)` を書いてください。実際に `days` 日乗ったとき、この戦略では合計いくらかかるでしょうか。
#
# ヒント：「買う日になる前に乗るのをやめた」場合と、「買う日まで乗った」場合に分けて考えましょう。

# %% site
def rent_or_buy_cost(days, buy_day, rent, buy):
    """実際に days 日乗り、buy_day 日目に買うつもり（None ならずっと借りる）のときの合計の支出。"""
    ### BEGIN SOLUTION
    if buy_day is None or days < buy_day:
        return rent * days                  # 買う日になる前にやめた：全部レンタル代
    return rent * (buy_day - 1) + buy       # 最初の buy_day − 1 日は借り、buy_day 日目に買う
    ### END SOLUTION


def offline_best(days, rent, buy):
    """後から振り返って：days 日乗ると分かっていたときの、いちばん安い支出。"""
    return min(rent * days, buy)

# %%
def _simulate(days, buy_day, rent, buy):
    """いちばん素直な照合用：1 日ずつシミュレーションする。"""
    spent, owned = 0, False
    for t in range(1, days + 1):
        if owned:
            continue
        if buy_day is not None and t == buy_day:
            spent += buy
            owned = True
        else:
            spent += rent
    return spent


check(rent_or_buy_cost, [
    ((3, 10, 50, 500), 150),        # 3 日しか乗らず、買う日にはならない
    ((10, 10, 50, 500), 950),       # 買ったちょうどその日を最後にやめる
    ((30, 10, 50, 500), 950),       # 買ったあとは、どれだけ乗ってもお金はかからない
    ((5, 1, 50, 500), 500),         # 初日に買う
    ((7, None, 50, 500), 350),      # ずっと借りる
    ((1, 2, 40, 120), 40),
])
check(rent_or_buy_cost, random_cases(
    lambda rng: (rng.randint(1, 40), rng.choice([None] + list(range(1, 41))), rng.randint(1, 60), rng.randint(1, 900)),
    _simulate,
))

# %% [markdown]
# ### 何日目に買うのがいちばん良い？
#
# ある戦略の**競合比**は、考えられるすべての未来の中での「オンラインの支出 ÷ オフライン最適の支出」の最大値です。
# 次のセルでは、買う日をひとつずつすべて試し（未来は最長 60 日まで見ます）、分数を使って最悪の比を正確に計算します。
# `buy / rent` 日目に買う（損益分岐戦略）ときの最悪の比がいちばん小さく、しかも 2 より小さいことが分かるはずです。

# %%
from fractions import Fraction


def worst_ratio(buy_day, rent, buy, max_days=60):
    """1 日から max_days 日までのすべての未来の中で、最悪の比と、それがどの未来かを求める。"""
    worst, when = Fraction(0), 0
    for days in range(1, max_days + 1):
        r = Fraction(rent_or_buy_cost(days, buy_day, rent, buy), offline_best(days, rent, buy))
        if r > worst:
            worst, when = r, days
    return worst, when


try:
    rent, buy = 50, 500
    for x in [1, 3, 5, 8, 9, 10, 11, 12, 15, 20, None]:
        r, when = worst_ratio(x, rent, buy)
        name = "ずっと借りる" if x is None else f"{x:>2} 日目に買う"
        print(f"{name}：最悪の比 {float(r):.3f}（{when} 日だけ乗ったとき）")
except NotImplementedError:
    print("✏️ 先に上の rent_or_buy_cost を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# 「ずっと借りる」の最悪の比は `max_days` とともに大きくなっていくので（60 を 600 に変えて試してみてください）、決まった競合比はそもそもありません。
# 10 日目に買うときの最悪の比は (450 + 500) / 500 = 1.9 = 2 − 1/10 です。これが、サイトで説明した「損益分岐戦略は 2-競合的」ということです。
#
# ## 2. 探索リスト：Move-to-Front
#
# リストにいくつかのものが入っていて、誰かがあるもの `x` を探すたびに、先頭から 1 つずつ後ろへ見ていきます。
# i 番目（1 から数えます）で見つかったら、手間は i です。
#
# **Move-to-Front（MTF）** の規則は、見つけたら `x` をリストの先頭へ移す、というものです（ここでは移動は無料とします）。
# `mtf_cost(items, requests)` を書いてください。リスト `items` から始めて `requests` を順に処理し、探すのにかかったコストの合計を返します。渡された `items` は変更しないでください。

# %% site
def mtf_cost(items, requests):
    """requests を順に処理する。i 番目で見つけたらコスト i、見つけたら先頭へ移す。合計のコストを返す。"""
    ### BEGIN SOLUTION
    lst = list(items)                    # コピーを作り、渡されたリストは変えない
    total = 0
    for x in requests:
        i = lst.index(x)                 # 先頭から探す。位置 i（0 から数える）ならコストは i + 1
        total += i + 1
        lst.insert(0, lst.pop(i))        # 先頭へ移す
    return total
    ### END SOLUTION

# %%
def _mtf_by_recency(items, requests):
    """別の計算方法：MTF のリストは、実は「最後に探された時刻」の新しい順に並んでいる。
    x の位置 = 1 + x より最近に探されたものの個数（x が一度も探されていなければ、もともと x より前にあって、まだ探されていないものの個数も足す）。"""
    last = {}
    total = 0
    for t, x in enumerate(requests):
        if x in last:
            pos = 1 + sum(1 for y, s in last.items() if s > last[x])
        else:
            pos = 1 + len(last) + sum(1 for y in items[:items.index(x)] if y not in last)
        total += pos
        last[x] = t
    return total


check(mtf_cost, [
    ((["A", "B", "C"], []), 0),
    ((["A", "B", "C"], ["A"]), 1),
    ((["A", "B", "C"], ["C", "C", "C"]), 3 + 1 + 1),
    ((["A", "B", "C", "D"], ["D", "C", "D", "C"]), 4 + 4 + 2 + 2),
    ((["A", "B", "C", "D", "E", "F"], ["C", "E", "C", "F", "C", "E"]), 3 + 5 + 2 + 6 + 2 + 3),
])
check(mtf_cost, random_cases(
    lambda rng: (lambda items: (items, [rng.choice(items) for _ in range(rng.randint(0, 25))]))(
        [chr(65 + i) for i in range(rng.randint(1, 8))]),
    _mtf_by_recency,
))

# %% [markdown]
# ### ほかのやり方と比べてみる
#
# - **動かさない（static）**：順番をまったく並べ替えない。
# - **Transpose**：見つけたら、一つ前とだけ入れ替える。
#
# Transpose にいちばん不利なリクエストは、最後の二つを交互に探すことです。二つはずっと入れ替わり続け、いつまでも後ろに押し込められたままです。
# MTF は最初に少し多く払うだけで、その後は毎回 2 しかかかりません。

# %%
def access(lst, x, rule):
    """x に 1 回アクセスし（lst を直接書き換える）、今回のコストを返す。サイトの図解の横にあるコードと同じです。"""
    i = 0
    while lst[i] != x:  # 先頭から探す。見つけたときのコストは i + 1
        i += 1
    if i == 0:
        return 1  # もう先頭にあるので、動かさない
    if rule == "mtf":
        lst.insert(0, lst.pop(i))  # MTF：先頭へ移す
    else:  # Transpose：一つ前と入れ替える
        lst[i - 1], lst[i] = lst[i], lst[i - 1]
    return i + 1


def transpose_cost(items, requests):
    lst = list(items)
    return sum(access(lst, x, "transpose") for x in requests)


def static_cost(items, requests):
    return sum(items.index(x) + 1 for x in requests)


items = [chr(65 + i) for i in range(10)]          # A から J
tests = {
    "最後の二つを交互に": ["J", "I"] * 50,
    "ランダム": [random.Random(27).choice(items) for _ in range(100)],
    "同じものをよく探す": (["G"] * 4 + ["B"]) * 20,
}
try:
    for label, reqs in tests.items():
        print(f"{label:<10} MTF {mtf_cost(items, reqs):>4}　Transpose {transpose_cost(items, reqs):>4}　動かさない {static_cost(items, reqs):>4}")
except NotImplementedError:
    print("✏️ 先に上の mtf_cost を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# ## 3. キャッシュ：LRU と OPT
#
# キャッシュには一度に最大 `k` ページまで入ります。リクエストはそれぞれ 1 ページを使います。そのページがすでにキャッシュにあれば**ヒット**、なければ**ミス**（miss）で、
# ページを運び込まなければならず、キャッシュがいっぱいなら先に 1 ページ追い出す必要があります。ここではミスの回数だけを数えます。
#
# - **LRU**（Least Recently Used）：「いちばん長く使われていない」ページを追い出す。
# - **OPT**（furthest in future）：未来をのぞき見して、「次に使われるのがいちばん遅い」ページを追い出す。この先もう使われないページは、追い出すのにうってつけです。
#
# まず参考として FIFO をプレゼントします。`lru_misses(requests, k)` と `opt_misses(requests, k)` を書いてください。

# %%
def fifo_misses(requests, k):
    """FIFO：いちばん早く入ってきたページを追い出す。"""
    cache, order, misses = set(), [], 0
    for p in requests:
        if p in cache:
            continue
        misses += 1
        if len(cache) == k:
            cache.remove(order.pop(0))
        cache.add(p)
        order.append(p)
    return misses

# %% [markdown]
# サイトの図解の横にあるコードは、3 つの戦略を同じ骨組み `count_misses` で書いています。違いは、追い出すページを `pick_victim` がどう選ぶかだけです。
# ここでの `cache` は入ってきた順に並んでいるので、FIFO はいちばん前のページを選ぶだけで済みます。OPT の `opt_victim` は未来のリクエストをのぞき見しています。

# %%
def count_misses(requests, k, pick_victim):
    cache, misses = [], 0
    for t, p in enumerate(requests):
        if p in cache:
            continue  # ヒット：何もしなくてよい
        misses += 1  # ミス：p を運び込む
        if len(cache) == k:  # キャッシュがいっぱいなので、先に 1 ページ追い出す
            cache.remove(pick_victim(cache, requests, t))
        cache.append(p)  # キャッシュに入れる
    return misses


def lru_victim(cache, requests, t):
    last = {q: max(s for s in range(t) if requests[s] == q) for q in cache}
    return min(cache, key=last.get)


def fifo_victim(cache, requests, t):
    return cache[0]


def opt_victim(cache, requests, t):
    def next_use(q):
        for s in range(t + 1, len(requests)):
            if requests[s] == q:
                return s
        return len(requests)  # この先二度と使われない：いちばん遅いとみなす
    return max(cache, key=next_use)


reqs = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
for pick in (lru_victim, fifo_victim, opt_victim):
    print(f"{pick.__name__:<12} ミス {count_misses(reqs, 3, pick)} 回")
print("FIFO の別の書き方でも", fifo_misses(reqs, 3), "回になりました")

# %% [markdown]
# 今度はあなたの番です。骨組みを使わずに、LRU と OPT のミスの回数を直接書いてみましょう。

# %% site
def lru_misses(requests, k):
    """LRU：ミスしてキャッシュがいっぱいのとき、いちばん長く使われていないページを追い出す。ミスの回数を返す。"""
    ### BEGIN SOLUTION
    last_used = {}                       # キャッシュにある各ページ → 最後に使われた時刻
    misses = 0
    for t, p in enumerate(requests):
        if p not in last_used:
            misses += 1
            if len(last_used) == k:
                victim = min(last_used, key=last_used.get)
                del last_used[victim]
        last_used[p] = t                 # ヒットでも運び込んだ直後でも、「いま使った」に更新する
    return misses
    ### END SOLUTION


def opt_misses(requests, k):
    """OPT：ミスしてキャッシュがいっぱいのとき、次に使われるのがいちばん遅いページを追い出す。ミスの回数を返す。"""
    ### BEGIN SOLUTION
    cache, misses = set(), 0
    for t, p in enumerate(requests):
        if p in cache:
            continue
        misses += 1
        if len(cache) == k:
            def next_use(q):
                for s in range(t + 1, len(requests)):
                    if requests[s] == q:
                        return s
                return float("inf")      # この先二度と使われない
            cache.remove(max(cache, key=next_use))
        cache.add(p)
    return misses
    ### END SOLUTION

# %%
def _lru_reference(requests, k):
    """照合用：「古い順」に並べた list で LRU をシミュレーションする。"""
    order, misses = [], 0
    for p in requests:
        if p in order:
            order.remove(p)
        else:
            misses += 1
            if len(order) == k:
                order.pop(0)
        order.append(p)
    return misses


def _opt_brute(requests, k):
    """照合用：「ミスのたびにどのページを追い出すか」の選び方をすべて試し、いちばん少ないミスの回数をとる。"""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def best(i, cache):
        if i == len(requests):
            return 0
        p = requests[i]
        if p in cache:
            return best(i + 1, cache)
        if len(cache) < k:
            return 1 + best(i + 1, cache | {p})
        return 1 + min(best(i + 1, (cache - {q}) | {p}) for q in cache)

    return best(0, frozenset())


def _make_paging_case(rng):
    pages = rng.randint(2, 6)
    return ([rng.randint(1, pages) for _ in range(rng.randint(0, 12))], rng.randint(1, 4))


check(lru_misses, [
    (([], 3), 0),
    (([1, 1, 1], 1), 1),
    (([1, 2, 3, 1, 2, 3], 3), 3),
    (([1, 2, 3, 4, 1, 2, 3, 4], 3), 8),            # k + 1 ページを順に回す：毎回ミス
    (([1, 2, 1, 3, 1, 4], 2), 4),
    (([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3), 10),
])
check(lru_misses, random_cases(_make_paging_case, _lru_reference))
check(opt_misses, [
    (([], 2), 0),
    (([1, 2, 3, 1, 2, 3], 3), 3),
    (([1, 2, 3, 4, 1, 2, 3, 4], 3), 5),
    (([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3), 7),
    (([1, 2, 1, 3, 1, 4], 2), 4),
])
check(opt_misses, random_cases(_make_paging_case, _opt_brute))
check(lru_misses, random_cases(_make_paging_case, lambda r, k: count_misses(r, k, lru_victim), seed=146), name="lru_misses（骨組み版と照合）")
check(opt_misses, random_cases(_make_paging_case, lambda r, k: count_misses(r, k, opt_victim), seed=146), name="opt_misses（骨組み版と照合）")

# %% [markdown]
# OPT の答えは、総当たりの答えと毎回一致します。「次に使われるのがいちばん遅いページを追い出す」は、本当に最善の選択なのです。
# その理由は、サイトで「交換論法」を使って説明しています。
#
# ## 4. 挑戦：O(1) の LRU キャッシュ
#
# 実際に使われる LRU キャッシュは、次の二つを O(1) 時間でこなせなければなりません。
#
# - `get(key)`：key がキャッシュにあればその値を返し、「いま使った」印をつける。なければ −1 を返す。
# - `put(key, value)`：データを入れるか更新し、これも「いま使った」印をつける。それで容量を超えたら、いちばん長く使われていないデータを追い出す。
#
# これはまさに LeetCode [146. LRU Cache](https://leetcode.com/problems/lru-cache/) のタイプの問題です。
# やり方は「ハッシュ表＋双方向連結リスト」です。ハッシュ表で key から連結リストのノードを直接見つけ、
# 連結リストは古い順に並べて、いちばん古いものを先頭に置きます。ノードを動かすのは、ポインタを何本か付け替えるだけで済みます。
#
# ヒント：リストの先頭と末尾に、データを持たない「番兵」ノードを一つずつ置いておくと、挿入や削除のときに端の特別扱いが要らなくなります。
# （Python の `collections.OrderedDict` でも同じことができますが、まずは自分でポインタをつないでみてください。）

# %%
class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        ### BEGIN SOLUTION
        self.capacity = capacity
        self.table = {}                              # key → ノード
        self.head, self.tail = _Node(), _Node()      # 番兵：head の次がいちばん古く、tail の前がいちばん新しい
        self.head.next, self.tail.prev = self.tail, self.head
        ### END SOLUTION

    def _unlink(self, node):
        ### BEGIN SOLUTION
        node.prev.next, node.next.prev = node.next, node.prev
        ### END SOLUTION

    def _append(self, node):
        """ノードをいちばん新しい位置（tail の前）につなぐ。"""
        ### BEGIN SOLUTION
        last = self.tail.prev
        last.next, node.prev = node, last
        node.next, self.tail.prev = self.tail, node
        ### END SOLUTION

    def get(self, key):
        ### BEGIN SOLUTION
        node = self.table.get(key)
        if node is None:
            return -1
        self._unlink(node)                           # いま使った：いちばん新しい位置へ移す
        self._append(node)
        return node.value
        ### END SOLUTION

    def put(self, key, value):
        ### BEGIN SOLUTION
        node = self.table.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
        else:
            node = _Node(key, value)
            self.table[key] = node
        self._append(node)
        if len(self.table) > self.capacity:
            oldest = self.head.next                  # いちばん長く使われていないデータ
            self._unlink(oldest)
            del self.table[oldest.key]
        ### END SOLUTION

# %%
def run_cache(capacity, ops):
    """ops（("put", key, value) または ("get", key)）を順に実行し、get の結果をすべて返す。"""
    cache, out = LRUCache(capacity), []
    for op in ops:
        if op[0] == "put":
            cache.put(op[1], op[2])
        else:
            out.append(cache.get(op[1]))
    return out


def _cache_reference(capacity, ops):
    """照合用：(key, value) を「古い順」の list に入れ、毎回先頭から探す。遅いけれど素直なやり方。"""
    items, out = [], []
    for op in ops:
        found = [kv for kv in items if kv[0] == op[1]]
        if found:
            items.remove(found[0])
        if op[0] == "put":
            items.append((op[1], op[2]))
            if len(items) > capacity:
                items.pop(0)
        else:
            if found:
                items.append(found[0])
            out.append(found[0][1] if found else -1)
    return out


def _make_cache_case(rng):
    ops = []
    for _ in range(rng.randint(1, 30)):
        key = rng.randint(1, 6)
        ops.append(("put", key, rng.randint(0, 99)) if rng.random() < 0.5 else ("get", key))
    return (rng.randint(1, 4), ops)


check(run_cache, [
    ((1, [("get", 1)]), [-1]),
    ((1, [("put", 1, 10), ("get", 1), ("put", 2, 20), ("get", 1), ("get", 2)]), [10, -1, 20]),
    ((2, [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2), ("get", 1), ("get", 3)]), [1, -1, 1, 3]),
    ((2, [("put", 1, 1), ("put", 1, 5), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2)]), [5, -1]),
], name="LRUCache")
check(run_cache, random_cases(_make_cache_case, _cache_reference), name="LRUCache")

# %% [markdown]
# ## 5. 小さな実験：敵対者は LRU をどこまで追い詰められるか
#
# 決定的なオンライン戦略には弱点があります。次の一手が予測できてしまうことです。リクエストが k + 1 ページのあいだを順に回り、
# 毎回「たったいま追い出されたページ」を要求すると、LRU は一度もヒットしません。一方 OPT は、およそ k 回のリクエストに 1 回しかミスしません。
# これが「決定的な戦略の競合比は k より良くはなれない」ことの直感です。
#
# 「局所性のある」リクエスト（最近使ったページがすぐまた使われやすい）も試してみましょう。このとき LRU はたいていとても良い成績を出します。実際に LRU がこれほど好まれているのは、このためです。

# %%
def local_requests(n, pages, rng):
    reqs = []
    for _ in range(n):
        if reqs and rng.random() < 0.6:
            reqs.append(reqs[-rng.randint(1, min(3, len(reqs)))])     # 最近使ったページを繰り返す
        else:
            reqs.append(rng.randint(1, pages))
    return reqs


rng = random.Random(2027)
try:
    for k in [2, 4, 8]:
        cyclic = [t % (k + 1) for t in range(240)]
        local = local_requests(240, 3 * k, rng)
        uniform = [rng.randint(1, 2 * k) for _ in range(240)]
        rows = []
        for label, reqs in [("k+1 ページを順に", cyclic), ("局所性あり", local), ("完全にランダム", uniform)]:
            lru, fifo, opt = lru_misses(reqs, k), fifo_misses(reqs, k), opt_misses(reqs, k)
            rows.append(f"  {label:<10} LRU {lru:>3}　FIFO {fifo:>3}　OPT {opt:>3}　LRU / OPT ≈ {lru / max(opt, 1):.2f}")
        print(f"k = {k}")
        print("\n".join(rows))
except NotImplementedError:
    print("✏️ 先に上の lru_misses と opt_misses を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# 「k + 1 ページを順に」の行では、LRU は毎回ミスし、LRU / OPT の比は k とともに大きくなります。リクエストが長くなるほど、この比は k に近づきます。敵対者は確かに、決定的な戦略を最悪の保証の近くまで追い詰められるのです。
# でも局所性のあるリクエストでは、LRU と OPT の差はずっと小さくなります。競合比は「最悪の場合」の保証で、現実の世界はたいていもっと穏やかです。
#
# ## 次のステップ
#
# - LeetCode：[146. LRU Cache の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0146_lru_cache.py)（コメントは中国語）
# - 次のノートブックは `ch28-matrix-operations.ipynb` です。連立一次方程式の解き方、LU 分解、そして逆行列を扱います。
