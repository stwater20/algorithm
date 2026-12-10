# %% [markdown]
# # 貪欲法（Greedy Algorithms）
#
# サイトの解説記事：[貪欲法（Greedy Algorithms）](https://algorithm.sectools.tw/ja/techniques/greedy/)
#
# 1. まずは貪欲なおつりの出し方を見る：うまくいくとき、失敗するとき
# 2. `select_activities` を書く：活動選択。毎回、終了がいちばん早いものを選ぶ
# 3. `first_counterexample` を書く：貪欲なおつりが失敗する最小の金額を見つける
# 4. `huffman_code` を書く：優先度付きキューでハフマン符号を作る
# 5. チャレンジ：区間を最少でいくつ取り除けばよいか（LeetCode 435 のタイプ）

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは貪欲なおつりの出し方を見る
#
# 「残りの金額を超えない範囲で、いちばん大きい硬貨を毎回出す」のは、いちばん自然なおつりの出し方です。
# 日本の硬貨（1、5、10、50、100、500 円）なら、この方法でいつも最少の枚数になります。ところが硬貨が 1、3、4 円の 3 種類だと、うまくいかなくなります。

# %%
def greedy_change(coins, amount):
    """貪欲なおつり：出した硬貨を（大きい順に）返します。"""
    taken = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            taken.append(c)
            amount -= c
    return taken


print("1・5・10・50 円玉で 68 円のおつり：", greedy_change([1, 5, 10, 50], 68))
print("硬貨 {1, 3, 4} で 6 円のおつり：", greedy_change([1, 3, 4], 6), "← 3 枚使ったけれど、3 + 3 なら 2 枚で済みます")

# %% [markdown]
# 貪欲法は、どの一手でも目の前でいちばん良い選択だけを見て、一度選んだらもう振り返りません。それが正しいかどうかは、問題そのものに「貪欲選択性」があるかどうかで決まり、
# 別に証明しなければなりません。直感的にもっともらしいからといって、正しいとは限りません。

# %% [markdown]
# ## 2. 活動選択
#
# いくつかの活動が同じ教室を借りたがっています。それぞれの活動は区間 `(開始, 終了)` で（時刻はどれも負ではありません）、終了したその瞬間に教室は空きます（なので `(1, 3)` と `(3, 5)` は重なりません）。
# `select_activities(intervals)` を書いて、**互いに重ならず、しかも数がいちばん多い**活動の組を返してください（list で、順番は問いません）。
#
# ヒント：終了時刻でソートしてから先頭から順に見ていきます。その活動の開始時刻が「直前に選んだ活動の終了時刻」より早くなければ、それを選びます。

# %% site
def select_activities(intervals):
    """互いに重ならず、数がいちばん多い活動の組を返します。各活動は (開始, 終了) です。"""
    ### BEGIN SOLUTION
    order = sorted(intervals, key=lambda a: a[1])  # 終了時刻でソートする
    chosen = []
    last_finish = 0                                # 選んだ活動のうち最も遅い終了時刻
    for start, finish in order:
        if start >= last_finish:                   # 選んだ活動と重ならない
            chosen.append((start, finish))
            last_finish = finish
    return chosen
    ### END SOLUTION

# %%
def compatible(acts):
    acts = sorted(acts)
    return all(acts[k][1] <= acts[k + 1][0] for k in range(len(acts) - 1))


def activities_report(intervals):
    """(選んだ数, 互いに重ならないか, どれももとからある活動か) を返します。"""
    chosen = select_activities(intervals)
    pool = list(intervals)
    all_from_input = True
    for iv in chosen:
        if tuple(iv) in pool:
            pool.remove(tuple(iv))
        else:
            all_from_input = False
    return len(chosen), compatible(chosen), all_from_input


def max_activities_brute(intervals):
    """総当たり：すべての部分集合を試します（活動がごく少ないときにしか動きません）。"""
    best = 0
    n = len(intervals)
    for mask in range(1 << n):
        pick = [intervals[i] for i in range(n) if mask >> i & 1]
        if len(pick) > best and compatible(pick):
            best = len(pick)
    return best


def make_intervals(rng):
    out = []
    for _ in range(rng.randint(0, 10)):
        s = rng.randint(0, 15)
        out.append((s, s + rng.randint(1, 6)))
    return (out,)


check(activities_report, [
    (([],), (0, True, True)),
    (([(2, 3)],), (1, True, True)),
    (([(0, 2), (1, 5), (2, 7), (3, 4), (4, 6), (5, 11), (6, 9), (8, 10), (9, 14), (10, 13)],), (5, True, True)),
    (([(0, 10), (1, 3), (3, 5), (5, 7), (7, 9), (10, 12)],), (5, True, True)),
    (([(1, 4), (1, 4), (1, 4)],), (1, True, True)),
], name="select_activities")
check(activities_report, random_cases(make_intervals, lambda iv: (max_activities_brute(iv), True, True)), name="select_activities")

# %% [markdown]
# ## 3. 貪欲なおつりが失敗するのはどんなとき？
#
# `first_counterexample(coins, limit)` を書いてください。1 から `limit` までの金額のうち、
# 貪欲なおつりで使う硬貨の枚数が最少の枚数より多くなる**最小の**金額を見つけます。そういう金額がなければ `None` を返します。硬貨には必ず 1 円が含まれるので、どの金額も作れます。
#
# 下には `greedy_change`（上のセル）と `fewest_coins`（動的計画法で求めた最少の枚数。動的計画法の章の書き方です）が用意してあるので、この 2 つを組み合わせるだけです。

# %%
def fewest_coins(coins, amount):
    """動的計画法：amount を作るのに必要な最少の硬貨の枚数（1 円があるので必ず作れます）。"""
    need = [0] + [amount + 1] * amount
    for a in range(1, amount + 1):
        need[a] = 1 + min(need[a - c] for c in coins if c <= a)
    return need[amount]


def first_counterexample(coins, limit):
    """1..limit のうち、貪欲なおつりが最少の枚数にならない最小の金額を返します。なければ None を返します。"""
    ### BEGIN SOLUTION
    for amount in range(1, limit + 1):
        if len(greedy_change(coins, amount)) > fewest_coins(coins, amount):
            return amount
    return None
    ### END SOLUTION

# %%
def counterexample_brute(coins, limit):
    """別の書き方：先に各金額の最少枚数をまとめて求めてから、1 つずつ比べます。"""
    best = {0: 0}
    for a in range(1, limit + 1):
        best[a] = min(best[a - c] + 1 for c in coins if c <= a)
    for a in range(1, limit + 1):
        left, used = a, 0
        for c in sorted(coins, reverse=True):
            used += left // c
            left %= c
        if used > best[a]:
            return a
    return None


check(first_counterexample, [
    (([1, 3, 4], 20), 6),
    (([1, 5, 10, 50], 200), None),
    (([1, 5, 10, 20, 25], 100), 40),
    (([1, 2], 10), None),
    (([1, 7, 10], 30), 14),
])
check(first_counterexample, random_cases(
    lambda rng: ([1] + rng.sample(range(2, 16), rng.randint(1, 3)), 60),
    counterexample_brute,
))

# %% [markdown]
# おもしろいことに、現実の世界では、たいていの国の硬貨の額面は、貪欲なおつりがいつも正しくなるように設計されています。
# このように「貪欲法がそのまま最適解になる」硬貨の体系を、**標準的な硬貨体系（canonical coin system）**と呼びます。

# %% [markdown]
# ## 4. ハフマン符号
#
# 各文字が出てくる回数 `freq`（dict）が与えられます。`huffman_code(freq)` を書いて、各文字の符号（dict。値は `'0'` と `'1'` からなる文字列）を返してください。
#
# やり方：まず各文字をそれぞれ 1 本の小さな木とし、すべて優先度付きキュー（`heapq`）に入れます。毎回、回数がいちばん少ない 2 本を取り出して新しいノードの下につなぎ
# （左の辺が 0、右の辺が 1）、新しいノードの回数を 2 本の和にして、キューに戻します。木が 1 本だけになるまで繰り返します。最後に根から各葉までたどれば、途中の 0 と 1 が符号になります。
#
# ちょっとした注意：
# - `heapq` は tuple を比べるとき、回数が同じなら 2 番目の要素を比べます。そこで増えていく番号を 2 番目に入れて `(回数, 番号, 木)` とし、2 本の木どうしを直接比べないようにします。
# - 文字が 1 種類しかないときは、その文字に符号 `'0'` を割り当てます。

# %% site
import heapq


def huffman_code(freq):
    """{文字: 符号} を返します。符号は '0' と '1' だけからなる文字列です。"""
    ### BEGIN SOLUTION
    if len(freq) == 1:
        return {ch: "0" for ch in freq}
    heap = [(cnt, k, ch)                        # どの文字も 1 本の小さな木
            for k, (ch, cnt) in enumerate(freq.items())]
    heapq.heapify(heap)                         # 葉は文字そのもの、内部ノードは (左, 右)
    order = len(heap)
    while len(heap) > 1:
        c1, _, x = heapq.heappop(heap)          # 回数がいちばん少ない 2 本の木
        c2, _, y = heapq.heappop(heap)
        z = (x, y)                              # 新しいノード：左の x が 0、右の y が 1
        heapq.heappush(heap, (c1 + c2, order, z))
        order += 1
    codes = {}

    def walk(node, path):
        if isinstance(node, tuple):             # 内部ノード：左へ行けば 0、右へ行けば 1
            walk(node[0], path + "0")
            walk(node[1], path + "1")
        else:
            codes[node] = path

    walk(heap[0][2], "")
    return codes
    ### END SOLUTION

# %%
from collections import Counter


def prefix_free(codes):
    words = sorted(codes.values())
    return all(not words[k + 1].startswith(words[k]) for k in range(len(words) - 1))


def huffman_report(freq):
    """(どの文字にも符号があるか, 接頭符号になっているか, 合計のビット数) を返します。"""
    codes = huffman_code(freq)
    ok = set(codes) == set(freq) and all(c and set(c) <= {"0", "1"} for c in codes.values())
    return ok, prefix_free(codes), sum(freq[ch] * len(codes[ch]) for ch in freq) if ok else -1


def optimal_bits(freq):
    """別の求め方：毎回いちばん小さい 2 つの数を足し、その「足した和」をすべて合計すると、最少の合計ビット数になります。"""
    if len(freq) == 1:
        return sum(freq.values())
    w = sorted(freq.values())
    total = 0
    while len(w) > 1:
        s = w[0] + w[1]
        total += s
        w = sorted(w[2:] + [s])
    return total


check(huffman_report, [
    ((Counter("she sells sea shells"),), (True, True, 49)),
    ((Counter("abracadabra"),), (True, True, 23)),
    ((Counter("abcdefgh"),), (True, True, 24)),
    ((Counter("aaaa"),), (True, True, 4)),
    (({"x": 16, "y": 8, "z": 4, "w": 2, "v": 1},), (True, True, 56)),
], name="huffman_code")
check(huffman_report, random_cases(
    lambda rng: ({chr(97 + k): rng.randint(1, 30) for k in range(rng.randint(1, 9))},),
    lambda f: (True, True, optimal_bits(f)),
), name="huffman_code")

# %%
try:
    sentence = "she sells sea shells"
    codes = huffman_code(Counter(sentence))
    encoded = "".join(codes[ch] for ch in sentence)
    for ch, code in sorted(codes.items(), key=lambda kv: (len(kv[1]), kv[1])):
        print(f"{ch!r}: {code}")
    print(f"文全体を符号にすると {len(encoded)} ビットになります：{encoded}")
    print(f"どの文字も 3 ビットで表すなら、{3 * len(sentence)} ビット必要です。")
except NotImplementedError:
    print("✏️ 先に上の huffman_code を完成させてから、このセルを実行してください。")

# %% [markdown]
# ## 5. チャレンジ：区間を最少でいくつ取り除けばよいか
#
# いくつかの区間が与えられます。残りがどの 2 つも重ならないようにするには、最少でいくつ取り除けばよいでしょうか（端点がちょうど触れているだけなら重なりとは数えません）。
# これは LeetCode [435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) のタイプの問題です。
#
# ヒント：取り除く数が少ないほど、残る数は多くなります。「互いに重ならない区間を最大でいくつ残せるか」は、まさに活動選択ではないでしょうか。

# %%
def min_removals(intervals):
    """残りがどの 2 つも重ならないようにするために、最少でいくつの区間を取り除けばよいかを返します。"""
    ### BEGIN SOLUTION
    kept, last_finish = 0, float("-inf")
    for start, finish in sorted(intervals, key=lambda iv: iv[1]):
        if start >= last_finish:
            kept += 1
            last_finish = finish
    return len(intervals) - kept
    ### END SOLUTION

# %%
check(min_removals, [
    (([],), 0),
    (([(0, 4), (4, 8)],), 0),
    (([(0, 4), (1, 3), (2, 6), (5, 7)],), 2),
    (([(3, 5), (3, 5), (3, 5), (3, 5)],), 3),
    (([(-5, -1), (-3, 2), (0, 1)],), 1),
])
check(min_removals, random_cases(make_intervals, lambda iv: len(iv) - max_activities_brute(iv)))

# %% [markdown]
# ## 次に学ぶこと
#
# - LeetCode：[435. Non-overlapping Intervals](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0435_non_overlapping_intervals.py)、[455. Assign Cookies](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0455_assign_cookies.py)（解答のコメントは中国語です）
# - 貪欲なおつりがいつ失敗するかを確かめるのに使った、最少の硬貨の枚数を求める動的計画法は `ch14-dynamic-programming.ipynb` にあります。
# - 次のノートブックは `ch16-amortized-analysis.ipynb` です。ときどきとても高くつき、ふだんはとても安い操作は、ならすと結局どれくらいかかるのでしょうか。
