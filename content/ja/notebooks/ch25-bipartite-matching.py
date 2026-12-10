# %% [markdown]
# # 二部グラフのマッチング（Matchings in Bipartite Graphs）
#
# サイトの解説記事：[二部グラフのマッチング](https://algorithm.sectools.tw/ja/graph/bipartite-matching/)
#
# 1. 増加パスで最大マッチングを見つける（1 人ずつ探す）
# 2. Hopcroft–Karp 法：各フェーズで、最短の増加パスをまとめて何本も見つける
# 3. 安定マッチング：Gale–Shapley のアルゴリズム
# 4. チャレンジ：割当問題とハンガリー法（LeetCode でよく見るタイプ）
# 5. 小さな実験：Hopcroft–Karp 法は実際に何フェーズ必要か

# %% [include] _check.py

# %% [markdown]
# ## 0. 二部グラフの表し方
#
# 左側に `n_left` 個の頂点（0 から番号づけ）、右側に `n_right` 個の頂点（0 から番号づけ）があります。
# `adj[u]` は、左側の頂点 `u` がつながっている右側の頂点のリストです。下はサイトの「文化祭のシフト」で、生徒 A〜E が左側の 0〜4、ブース 1〜5 が右側の 0〜4 です。

# %%
FAIR = [[0, 1], [0, 2], [1], [2, 3, 4], [3]]      # A はブース 1、2 を担当できる。B は 1、3……
SHORT = [[0], [0, 1], [0], [1, 2], [2, 3]]        # 「だれかが必ずあぶれる」例。最大マッチングは 4 だけ
CHAIN = [[1, 0], [2, 1], [3, 2], [4, 3], [4]]     # 「長い増加パス」の例


def brute_matching(n_left, n_right, adj):
    """総当たり：左側の各頂点について、ペアにしないか、まだ使われていない隣の頂点を一つずつ試す。"""
    used = [False] * n_right

    def best(u):
        if u == n_left:
            return 0
        answer = best(u + 1)                      # u はペアにしない
        for v in adj[u]:
            if not used[v]:
                used[v] = True
                answer = max(answer, 1 + best(u + 1))
                used[v] = False
        return answer

    return best(0)


def random_bipartite(rng):
    n_left, n_right = rng.randint(0, 7), rng.randint(1, 7)
    adj = [sorted(rng.sample(range(n_right), rng.randint(0, min(3, n_right)))) for _ in range(n_left)]
    return (n_left, n_right, adj)


print("文化祭のシフトの最大マッチング：", brute_matching(5, 5, FAIR))
print("だれかが必ずあぶれる例の最大マッチング：", brute_matching(5, 5, SHORT))

# %% [markdown]
# ## 1. 1 人ずつ増加パスを探す
#
# `match_right[v]` には、右側の頂点 `v` がいま左側のだれとペアになっているかを記録します（いなければ -1）。
# 左側の各頂点 `u` について、`try_augment(u)` を呼びます。
#
# - `u` の隣の頂点 `v`（このラウンドでまだ聞いていないもの）を順に見ます。
#   - `v` にまだ相手がいないか、`v` のいまの相手 `match_right[v]` が「別の場所に移れる」（`try_augment` を再帰的に呼ぶ）なら、
#     `v` を `u` とペアにして `True` を返します。
# - どれを試してもだめなら `False` を返します。
#
# 再帰が成功しながら戻ってくる流れが、そのまま増加パスに沿って辺を反転させる作業になっています。
# `(ペアの数, match_left)` を返してください。`match_left[u]` は、左側の `u` とペアになった右側の頂点です（いなければ -1）。

# %% site
def max_matching(n_left, n_right, adj):
    """増加パスで二部グラフの最大マッチングを見つけ、(ペアの数, match_left) を返す。"""
    ### BEGIN SOLUTION
    match_right = [-1] * n_right   # ブース v をいま担当している人
    def try_augment(u, seen):
        for v in adj[u]:
            if seen[v]:
                continue
            seen[v] = True         # このラウンドで v にはもう聞いた
            w = match_right[v]
            if w == -1 or try_augment(w, seen):
                match_right[v] = u # 経路に沿って反転：v は u が担当
                return True
        return False               # どのブースにも移れなかった
    size = 0
    for u in range(n_left):
        if try_augment(u, [False] * n_right):
            size += 1
    match_left = [-1] * n_left
    for v, u in enumerate(match_right):
        if u != -1:
            match_left[u] = v
    return size, match_left
    ### END SOLUTION

# %%
def matching_is_right(n_left, n_right, adj):
    """確認：ペアはどれも実在する辺で、右側の頂点が二度使われておらず、ペアの数が総当たりの答えと等しい。"""
    size, match_left = max_matching(n_left, n_right, adj)
    pairs = [(u, v) for u, v in enumerate(match_left) if v != -1]
    return (len(match_left) == n_left and len(pairs) == size
            and all(v in adj[u] for u, v in pairs)
            and len({v for _, v in pairs}) == len(pairs)
            and size == brute_matching(n_left, n_right, adj))


check(matching_is_right, [
    ((5, 5, FAIR), True),
    ((5, 5, SHORT), True),
    ((5, 5, CHAIN), True),
    ((0, 3, []), True),
    ((2, 1, [[0], [0]]), True),
], name="max_matching")
check(matching_is_right, random_cases(random_bipartite, lambda *args: True), name="max_matching")

# %% [markdown]
# CPE（台湾の大学生向けプログラミング能力検定）には、マッチングの定番問題があります：[UVa 10080 - Gopher II](https://onlinejudge.org/external/100/10080.pdf)。
# ワシが来る前に、ホリネズミの群れが穴に隠れなければなりません。一つの穴には 1 匹しか入れず、間に合う距離の穴だけが使えます。隠れきれないホリネズミは最少で何匹か、という問題です。
# 「だれがどの穴に間に合うか」がそのまま二部グラフになり、答えは「ホリネズミの数 − 最大マッチング」です。
# 解法は[こちら](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10080_gopher_ii.py)（コメントは中国語）。

# %% [markdown]
# ## 2. Hopcroft–Karp 法
#
# 各フェーズでは、次の二つのことをします。
#
# 1. **BFS で層に分ける**（`bfs_layers`、もう書いてあります）：まだペアのない左側の頂点すべてから同時に出発し（第 0 層）、「マッチしていない辺で右へ、マッチした辺で左へ戻る」ように外へ広げていきます。
#    左側の各頂点の層番号を辞書 `dist` に記録します。`match_right[v] == -1` は v が空いているという意味なので、-1 を仮想的なゴールとして扱います。
#    `dist[-1]` は、最短の増加パスが空いているブースにたどり着くときの層番号です。空いているブースにまったく届かなければ `None` を返します。
# 2. **DFS で道を探す**：ペアのない左側の各頂点から出発し、`dist` がちょうど 1 大きい頂点（ゴールの -1 も含む）にだけ進んで、最短の増加パスを見つけ、見つけながら反転させます。
#    一度通った頂点は（成功しても失敗しても）`dist` を `None` にします。こうするとこのフェーズではもう通らないので、見つかる経路どうしは頂点を共有しません。
#
# これを `bfs_layers` が `None` を返すまで繰り返します。フェーズの数は O(√V) だけなので、全体の時間は O(E√V) です。
# `hopcroft_karp` を完成させてください。返すのはペアの数だけで大丈夫です。

# %% site
def bfs_layers(n_left, adj, match_left, match_right):
    """BFS で層に分ける：dist[u] は左側の頂点 u の層、dist[-1] は空いている右側の頂点に届いた層。届かなければ None を返す。"""
    queue = [u for u in range(n_left) if match_left[u] == -1]
    dist = {u: 0 for u in queue}     # ペアのない左側の頂点はすべて第 0 層
    for u in queue:                  # 新しく見つかった頂点は後ろにつながる
        for v in adj[u]:
            w = match_right[v]       # v を担当している人。-1 なら v は空いている
            if w not in dist:
                dist[w] = dist[u] + 1
                if w != -1:
                    queue.append(w)
    return dist if -1 in dist else None


def hopcroft_karp(n_left, n_right, adj):
    """Hopcroft–Karp 法：二部グラフの最大マッチングの大きさを返す。"""
    ### BEGIN SOLUTION
    match_left = [-1] * n_left
    match_right = [-1] * n_right
    def dfs(u, dist):              # 層に沿って下へ道を探す
        for v in adj[u]:
            w = match_right[v]     # -1 ならブースは空いている
            if dist.get(w) != dist[u] + 1:
                continue           # 次の層へ向かう辺ではない
            if w == -1 or dfs(w, dist):
                match_left[u], match_right[v] = v, u
                dist[u] = None     # 使ったので、このフェーズではもう頼まない
                return True
        dist[u] = None             # 行き止まり。このフェーズではもう試さない
        return False
    size = 0
    while True:
        dist = bfs_layers(n_left, adj, match_left, match_right)
        if dist is None:
            return size            # 空いているブースに届かない：終了
        for u in range(n_left):
            if match_left[u] == -1 and dfs(u, dist):
                size += 1
    ### END SOLUTION

# %%
check(hopcroft_karp, [((5, 5, FAIR), 5), ((5, 5, SHORT), 4), ((5, 5, CHAIN), 5), ((0, 0, []), 0), ((3, 2, [[0, 1], [0], [1]]), 2)])
check(hopcroft_karp, random_cases(random_bipartite, brute_matching))

# %% [markdown]
# ## 3. 安定マッチング：Gale–Shapley
#
# 学生が n 人、研究室が n 室あります。`proposer_prefs[p]` は申し込む側（たとえば学生）`p` の志望順で、いちばん行きたいところから並んでいます。
# `receiver_prefs[r]` は、申し込みを受ける側（研究室）`r` がつけている順位です。
#
# Gale–Shapley のルールはこうです。
#
# - 相手がいなくて、まだ申し込める志望が残っている人 `p` がいる限り、その人は「まだ申し込んでいない志望のうち、いちばん上の `r`」に申し込みます。
# - `r` にまだ相手がいなければ、ひとまず受け入れます。すでに相手がいれば二人を比べて、好きなほうを残し、もう一人にはお断りをします。
#
# `match` を返してください。`match[p]` は、申し込む側の `p` が最終的にペアになった相手です。
#
# ヒント：先に `receiver_prefs` を「順位表」`rank[r][p]` に変えておくと、二人を比べるのが O(1) でできます。

# %% site
def gale_shapley(proposer_prefs, receiver_prefs):
    """match を返す：match[p] は、申し込む側の p が最終的にペアになった相手。"""
    ### BEGIN SOLUTION
    n = len(proposer_prefs)
    rank = [[0] * n for _ in range(n)]
    for r, prefs in enumerate(receiver_prefs):
        for k, p in enumerate(prefs):
            rank[r][p] = k         # 順位が小さいほど好き
    next_choice = [0] * n          # p が次に申し込むのは第何志望か
    holder = [-1] * n              # r がいま仮に受け入れている人
    free = list(range(n))          # まだ相手がいない人
    while free:
        p = min(free)              # 番号の小さい人から申し込む
        free.remove(p)
        r = proposer_prefs[p][next_choice[p]]
        next_choice[p] += 1
        q = holder[r]
        if q == -1:
            holder[r] = p          # まだ相手がいない：ひとまず受け入れる
        elif rank[r][p] < rank[r][q]:
            holder[r] = p          # p のほうが好き：p に乗り換える
            free.append(q)         # q は断られて、相手のいない人に戻る
        else:
            free.append(p)         # q のほうが好き：p を断る
    return [holder.index(p) for p in range(n)]
    ### END SOLUTION

# %% [markdown]
# テストの「正解」は総当たりで作ります。すべてのペアの組み方を並べて、安定なものだけを選び出します。
# 申し込む側にとって「いちばんよい安定マッチング」とは、全員が、すべての安定マッチングの中でいちばん好きな相手をもらえる組み方のことです。

# %%
import itertools


def is_stable(match, proposer_prefs, receiver_prefs):
    """次のような (p, r) が一組もない：p は自分の相手より r が好きで、r も自分の相手より p が好き。"""
    n = len(match)
    owner = {r: p for p, r in enumerate(match)}
    for p in range(n):
        for r in proposer_prefs[p]:
            if r == match[p]:
                break                                 # いまの相手より下の志望は見なくてよい
            q = owner[r]
            if receiver_prefs[r].index(p) < receiver_prefs[r].index(q):
                return False
    return True


def proposer_optimal(proposer_prefs, receiver_prefs):
    n = len(proposer_prefs)
    stable = [list(m) for m in itertools.permutations(range(n)) if is_stable(list(m), proposer_prefs, receiver_prefs)]
    return [min((m[p] for m in stable), key=proposer_prefs[p].index) for p in range(n)]


def random_prefs(rng):
    n = rng.randint(1, 5)
    return ([rng.sample(range(n), n) for _ in range(n)], [rng.sample(range(n), n) for _ in range(n)])


STUDENTS = [[1, 3, 2, 0], [2, 1, 0, 3], [3, 2, 0, 1], [1, 2, 3, 0]]   # サイトの最初の志望
LABS = [[1, 2, 3, 0], [2, 1, 0, 3], [0, 3, 1, 2], [3, 0, 2, 1]]
check(gale_shapley, [
    ((STUDENTS, LABS), [3, 1, 0, 2]),        # 学生から申し込む：アン–Z、ヒロ–X、ハル–W、ダイ–Y
    ((LABS, STUDENTS), [1, 2, 0, 3]),        # 研究室から誘う：W–ヒロ、X–ハル、Y–アン、Z–ダイ
    (([[0]], [[0]]), [0]),
])
check(gale_shapley, random_cases(random_prefs, proposer_optimal))

# %% [markdown]
# 2 番目のテストは両者の役割を入れ替えて、研究室から誘う場合です。このときの `match[r]` は、研究室 `r` とペアになった学生です。
# 下のセルでは、両方の結果を名前に直し、それぞれの学生が第何志望に決まったかを並べて表示します。

# %%
NAMES_S, NAMES_L = ["アン", "ヒロ", "ハル", "ダイ"], ["W", "X", "Y", "Z"]
try:
    by_students = gale_shapley(STUDENTS, LABS)
    by_labs = gale_shapley(LABS, STUDENTS)
    print("学生から申し込む：", "、".join(f"{NAMES_S[s]}–{NAMES_L[l]}" for s, l in enumerate(by_students)))
    print("研究室から誘う：", "、".join(f"{NAMES_S[s]}–{NAMES_L[l]}" for l, s in enumerate(by_labs)))
    for s in range(4):
        a, b = STUDENTS[s].index(by_students[s]) + 1, STUDENTS[s].index(by_labs.index(s)) + 1
        print(f"  {NAMES_S[s]}：学生から申し込むと第 {a} 志望、研究室から誘うと第 {b} 志望")
except NotImplementedError:
    print("✏️ 先に上の gale_shapley を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# どの学生も「学生から申し込む」ときのほうが、よい（または同じくらいよい）結果になっています。これが「申し込む側がいちばん得をする」ということです。
#
# ## 4. チャレンジ：割当問題とハンガリー法
#
# 配達員が n 人、注文が n 件あります。`cost[i][j]` は、配達員 i が注文 j を届けるのにかかる分数です。一人が一件ずつ、どの注文もだれかが届けるとき、合計時間は最少でいくつになるでしょうか。
#
# サイトで紹介したやり方（ハンガリー法の表を使うバージョン）：
#
# 1. 各行からその行の最小値を引き、続けて各列からその列の最小値を引きます。
# 2. できるだけ少ない本数の直線（行全体か列全体）で、すべての 0 を覆います。n 本必要なら、0 のマスから行も列も重ならない n 個を選べるので、終了です。
# 3. そうでなければ、覆われていないマスの中の最小値 m を見つけます。覆われていないマスから m を引き、2 本の線が重なっているマスに m を足して、手順 2 に戻ります。
#
# 手順 2 の「できるだけ少ない直線ですべての 0 を覆う」は、もう書いてあります（`cover_zeros`）。中身は、0 のマスの上で最大マッチングを求めているだけです。
# `min_cost_assignment` を完成させて、最少の合計コストを返してください。
#
# これは LeetCode でよく見るタイプの問題です：[1947. Maximum Compatibility Score Sum](https://leetcode.com/problems/maximum-compatibility-score-sum/)
# 学生と指導役を一対一でペアにして、「相性スコア」の合計を最大にします。スコアを負の数にする（または「最大スコア − スコア」をコストにする）と、割当問題になります。

# %%
def cover_zeros(a):
    """(match_row, rows, cols) を返す：match_row[r] は 0 の上の最大マッチング。rows[r]、cols[c] は、最少の直線ですべての 0 を覆うときにどの行・列が覆われるか。"""
    n = len(a)
    match_col = [-1] * n

    def try_row(r, seen):
        for c in range(n):
            if a[r][c] == 0 and not seen[c]:
                seen[c] = True
                if match_col[c] == -1 or try_row(match_col[c], seen):
                    match_col[c] = r
                    return True
        return False

    for r in range(n):
        try_row(r, [False] * n)
    match_row = [-1] * n
    for c, r in enumerate(match_col):
        if r != -1:
            match_row[r] = c
    # König の定理：ペアのない行から出発し、「0 をたどって列へ、ペアをたどって行へ」と印をつける。印のない行 + 印のある列が、最少の直線になる
    mark_r, mark_c = [m == -1 for m in match_row], [False] * n
    stack = [r for r in range(n) if mark_r[r]]
    while stack:
        r = stack.pop()
        for c in range(n):
            if a[r][c] == 0 and not mark_c[c]:
                mark_c[c] = True
                r2 = match_col[c]
                if r2 != -1 and not mark_r[r2]:
                    mark_r[r2] = True
                    stack.append(r2)
    return match_row, [not m for m in mark_r], mark_c


def min_cost_assignment(cost):
    """割当問題の最少合計コストを返す（cost は n × n の整数の表）。"""
    ### BEGIN SOLUTION
    n = len(cost)
    if n == 0:
        return 0
    a = [row[:] for row in cost]
    for row in a:
        m = min(row)               # この行の最小値
        row[:] = [x - m for x in row]
    for c in range(n):
        m = min(a[r][c] for r in range(n))  # この列の最小値
        for r in range(n):
            a[r][c] -= m
    while True:
        match_row, rows, cols = cover_zeros(a)  # 最少の直線
        if sum(rows) + sum(cols) == n:
            return sum(cost[r][match_row[r]] for r in range(n))
        open_r = [r for r in range(n) if not rows[r]]
        open_c = [c for c in range(n) if not cols[c]]
        m = min(a[r][c] for r in open_r for c in open_c)
        for r in range(n):         # 調整する
            for c in range(n):
                if not rows[r] and not cols[c]:
                    a[r][c] -= m   # 覆われていない：m を引く
                elif rows[r] and cols[c]:
                    a[r][c] += m   # 二重に覆われている：m を足す

    ### END SOLUTION

# %%
def brute_assignment(cost):
    n = len(cost)
    return min((sum(cost[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n))), default=0)


def random_cost(rng):
    n = rng.randint(1, 6)
    return ([[rng.randint(0, 20) for _ in range(n)] for _ in range(n)],)


DELIVERY = [[10, 18, 17, 6], [15, 17, 6, 15], [7, 12, 18, 20], [13, 12, 6, 8]]   # サイトの配達の表
check(min_cost_assignment, [
    ((DELIVERY,), 31),
    (([[5]],), 5),
    (([[1, 2], [2, 1]],), 2),
    (([[4, 4], [4, 4]],), 8),
    (([[0, 0, 0], [0, 0, 0], [0, 0, 0]],), 0),
    (([[9, 2, 7], [6, 4, 3], [5, 8, 1]],), 9),
])
check(min_cost_assignment, random_cases(random_cost, brute_assignment))

# %% [markdown]
# ## 5. 小さな実験：Hopcroft–Karp 法は実際に何フェーズ必要か
#
# 理論上、フェーズの数は多くても O(√V) です。ランダムなグラフでは、実際の数はたいていもっとずっと小さくなります。
# 下では少し大きめのランダムな二部グラフで、Hopcroft–Karp 法が何フェーズかかったかを数え、「1 人ずつ探す」方法とも時間を比べてみます。

# %%
import sys
import time

sys.setrecursionlimit(10000)


def hk_phases(n_left, n_right, adj):
    """hopcroft_karp と同じですが、フェーズ数も返します（実験しやすいように、完成したコードを載せています）。"""
    match_left, match_right = [-1] * n_left, [-1] * n_right

    def dfs(u, dist):
        for v in adj[u]:
            w = match_right[v]
            if dist.get(w) != dist[u] + 1:
                continue
            if w == -1 or dfs(w, dist):
                match_left[u], match_right[v] = v, u
                dist[u] = None
                return True
        dist[u] = None
        return False

    size = phases = 0
    while True:
        dist = bfs_layers(n_left, adj, match_left, match_right)
        if dist is None:
            return size, phases
        phases += 1
        size += sum(1 for u in range(n_left) if match_left[u] == -1 and dfs(u, dist))


rng = random.Random(25)
n = 1500
big = [rng.sample(range(n), 3) for _ in range(n)]
start = time.perf_counter()
size, phases = hk_phases(n, n, big)
print(f"n = {n}、最大マッチング {size}、Hopcroft–Karp 法は {phases} フェーズ（√(2n) ≈ {int((2 * n) ** 0.5)}）、{(time.perf_counter() - start) * 1000:.0f} ミリ秒")
try:
    start = time.perf_counter()
    size2, _ = max_matching(n, n, big)
    print(f"1 人ずつ増加パスを探す方法：最大マッチング {size2}、{(time.perf_counter() - start) * 1000:.0f} ミリ秒")
except NotImplementedError:
    print("✏️ 先に上の max_matching を完成させてから、このセルに戻って実行してください。")

# %% [markdown]
# フェーズ数は √V よりずっと小さく、これが Hopcroft–Karp 法が実際に速い理由です。
# 「1 人ずつ探す」方法も、こうしたランダムなグラフではたいてい遅くありません。でも、わざと意地悪に作ったグラフでは、最悪で O(VE) かかります。
#
# ## 次のステップ
#
# - CPE の問題：[UVa 10080 の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10080_gopher_ii.py)（コメントは中国語）
# - 次のノートブックは `ch26-parallel-algorithms.ipynb` です。まったく違うテーマに移り、いくつものプロセッサが一緒に働くとき、アルゴリズムをどう設計し、どう分析するかを見ていきます。
