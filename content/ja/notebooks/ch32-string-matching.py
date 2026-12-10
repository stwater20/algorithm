# %% [markdown]
# # 文字列照合（String Matching）
#
# 対応する記事：[文字列照合](https://algorithm.sectools.tw/ja/topics/string-matching/)
#
# 1. まず数えてみる：素朴法は実際に何回比較しているか
# 2. `prefix_function` を自分で書く：KMP 法の π 表
# 3. `kmp_search` を自分で書く：現れる位置をすべて見つける
# 4. `rabin_karp` を自分で書く：ローリングハッシュ。偽ヒットの処理を忘れずに
# 5. チャレンジ：文字列の最小の周期（CPE＝台湾の大学生向けプログラミング能力検定で出題された UVa 455、LeetCode 459 のタイプ）
# 6. 小さな実験：接尾辞配列と LCP 配列

# %% [include] _check.py

# %% [markdown]
# ## 1. 素朴法は何回比較しているか
#
# パターンをありうる開始位置のひとつひとつに置き、1 文字ずつ比べて、違う文字に出会ったら次の開始位置へ移ります。
# ふつうのテキストならすぐに違う文字に出会うので、遅くは見えません。でも「よく似ているのに少しだけ違う」データでは、比較回数が (n − m + 1) × m に近づきます。

# %%
def naive_comparisons(text, pattern):
    n, m, count, found = len(text), len(pattern), 0, []
    for s in range(n - m + 1):
        j = 0
        while j < m:
            count += 1
            if text[s + j] != pattern[j]:
                break
            j += 1
        if j == m:
            found.append(s)
    return found, count


for text, pattern in [("the cat sat on the mat", "at"), ("a" * 30 + "b", "a" * 6 + "b")]:
    found, count = naive_comparisons(text, pattern)
    n, m = len(text), len(pattern)
    print(f"n = {n:>2}, m = {m}：見つかった位置 {found}、比較 {count} 回（上限 (n − m + 1) × m = {(n - m + 1) * m}）")

# %% [markdown]
# ## 2. π 表（接頭辞関数）
#
# `pi[i]` は、`p[:i + 1]` という区間だけを見たときに、「先頭でもあり末尾でもある」部分のいちばん長い長さです（区間全体そのものは除きます）。
# たとえば `"abcab"` の先頭 `"ab"` は末尾でもあるので、`pi[4] == 2` です。
#
# 線形時間のやり方：`k` で 1 つ前のマスの答えを覚えておきます。延ばしたいときは `p[i]` と `p[k]` を比べます。
# 同じなら `k += 1`、違うなら次に短い候補 `k = pi[k - 1]` に下がり、`k == 0` になるまで続けます。

# %% site
def prefix_function(p):
    """π 表を返す：pi[i] は p[:i + 1] の中で、先頭でもあり末尾でもある（全体は除く）部分のいちばん長い長さ。"""
    ### BEGIN SOLUTION
    pi = [0] * len(p)
    k = 0                                   # いまのいちばん長いボーダーの長さ
    for i in range(1, len(p)):
        while k > 0 and p[i] != p[k]:
            k = pi[k - 1]                   # 延ばせなかった：次に短い候補に替える
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    return pi
    ### END SOLUTION

# %%
def prefix_function_brute(p):
    return [max(k for k in range(i + 1) if p[:k] == p[i - k + 1:i + 1]) for i in range(len(p))]


check(prefix_function, [(("",), []), (("a",), [0]), (("aaaa",), [0, 1, 2, 3]), (("abcab",), [0, 0, 0, 1, 2]),
                        (("aabaaab",), [0, 1, 0, 1, 2, 2, 3]), (("abcd",), [0, 0, 0, 0])])
check(prefix_function, random_cases(lambda rng: ("".join(rng.choice("ab") for _ in range(rng.randint(0, 25))),),
                                    prefix_function_brute))

# %% [markdown]
# ## 3. KMP 法による検索
#
# `q` で「パターンが何文字まで一致したか」を覚えます。テキストを読む位置 `i` は前にしか進みません。
#
# - `text[i] == pattern[q]`：一致が 1 文字増えるので `q += 1`。
# - 違っていて `q > 0`：`q = pi[q - 1]` とし（パターンを右へずらす）、`i` は**動かさずに**もう一度比べる。
# - 違っていて `q == 0`：このマスには望みがないので、`i` を進める。
# - `q == len(pattern)`：1 回見つかった。開始位置は `i - len(pattern) + 1`。続けて `q = pi[q - 1]` とし、次を探す（重なってもよい）。
#
# `kmp_search(text, pattern)` を書いてください。現れる位置をすべて（小さい順に）返します。pattern は少なくとも 1 文字あります。

# %% site
def kmp_search(text, pattern):
    """text の中で pattern が現れる開始位置をすべて返す（重なってもよい）。時間は O(n + m)。"""
    ### BEGIN SOLUTION
    pi = prefix_function(pattern)
    m, q, found = len(pattern), 0, []
    for i, ch in enumerate(text):
        while q > 0 and ch != pattern[q]:
            q = pi[q - 1]                   # パターンを右へずらす。i は戻らない
        if ch == pattern[q]:
            q += 1
        if q == m:
            found.append(i - m + 1)
            q = pi[q - 1]                   # 次を探し続ける（重なってもよい）
    return found
    ### END SOLUTION

# %%
def search_brute(text, pattern, *args):
    m = len(pattern)
    return [s for s in range(len(text) - m + 1) if text[s:s + m] == pattern]


def make_search_case(rng):
    text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 30)))
    return (text, "".join(rng.choice("ab") for _ in range(rng.randint(1, 4))))


check(kmp_search, [(("abababa", "aba"), [0, 2, 4]), (("aaaa", "a"), [0, 1, 2, 3]), (("abc", "abcd"), []),
                   (("", "a"), []), (("mississippi", "issi"), [1, 4]), (("abcabd", "abd"), [3])])
check(kmp_search, random_cases(make_search_case, search_brute))

# %% [markdown]
# ## 4. ラビン–カープ法
#
# 長さ m の各区間を「base 進数の数」と見なし、`mod` で割った余りをその指紋にします。
# 開始位置 s から s + 1 へずらすときは、計算し直す必要はありません。
#
# `t = ((t - ord(text[s]) * h) * base + ord(text[s + m])) % mod`、ただし `h = base の (m − 1) 乗 % mod`。
#
# Python の `%` は負の数に対しても 0 以上の結果を返すので、特別な処理はいりません。指紋が同じときは、**必ず 1 文字ずつ確かめて**ください。
# 違う文字列がたまたま同じ指紋になることもあるからです（偽ヒット）。テストではわざと小さな `mod` を使って、偽ヒットをたくさん起こします。

# %% site
def rabin_karp(text, pattern, base=256, mod=1_000_000_007):
    """ローリングハッシュで pattern が現れる開始位置をすべて見つける。指紋が同じときは 1 文字ずつ確かめる。"""
    ### BEGIN SOLUTION
    n, m = len(text), len(pattern)
    if m > n:
        return []
    h = pow(base, m - 1, mod)               # 最上位の桁の重み
    p = t = 0
    for k in range(m):                      # まずパターンと最初のウィンドウの指紋を計算する
        p = (p * base + ord(pattern[k])) % mod
        t = (t * base + ord(text[k])) % mod
    found = []
    for s in range(n - m + 1):
        if p == t and text[s:s + m] == pattern:   # 指紋が同じでも、1 文字ずつ確かめる
            found.append(s)
        if s < n - m:                       # 次のウィンドウへ：いちばん左を除き、いちばん右を足す
            t = ((t - ord(text[s]) * h) * base + ord(text[s + m])) % mod
    return found
    ### END SOLUTION

# %%
check(rabin_karp, [(("abababa", "aba"), [0, 2, 4]), (("3141592653589793", "59"), [4]), (("abc", "abcd"), []),
                   (("aaaa", "aa", 10, 3), [0, 1, 2]), (("abcabd", "abd", 256, 2), [3])])
check(rabin_karp, random_cases(lambda rng: make_search_case(rng) + (rng.randint(2, 300), rng.randint(2, 13)), search_brute))

# %% [markdown]
# ## 5. チャレンジ：文字列の最小の周期
#
# ある文字列が短い断片の何回かのくり返しでできているとき、たとえば `"abcabcabc"` は `"abc"` を 3 回くり返したものなので、3 はその周期です。
# いちばん小さい周期を最小の周期と呼びます。`"abcd"` はもっと短い断片からは作れないので、最小の周期はそれ自身の長さ 4 です。
#
# ヒント：文字列全体の π の値 `pi[n - 1]` は、先頭でもあり末尾でもある部分のいちばん長い長さ L です。`n - L` が n を割り切るなら答えは `n - L`、そうでなければ答えは n です。
# なぜそうなるのか考えてみましょう（記事の練習問題にくわしい説明があります）。
#
# これは CPE で出題された [UVa 455 Periodic Strings](https://onlinejudge.org/external/4/455.pdf) の核心です。
# LeetCode [459. Repeated Substring Pattern](https://leetcode.com/problems/repeated-substring-pattern/) が問うているのは、「最小の周期が n より小さいかどうか」です。

# %%
def smallest_period(s):
    """空でない文字列 s の最小の周期 k を返す：s は s[:k] を n / k 回くり返したもの。"""
    ### BEGIN SOLUTION
    n = len(s)
    k = n - prefix_function(s)[-1]
    return k if n % k == 0 else n
    ### END SOLUTION

# %%
def smallest_period_brute(s):
    n = len(s)
    return min(k for k in range(1, n + 1) if n % k == 0 and s[:k] * (n // k) == s)


def make_period_case(rng):
    unit = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
    s = unit * rng.randint(1, 5)
    if rng.random() < 0.3:                  # ときどき 1 文字壊して、周期がないようにする
        k = rng.randrange(len(s))
        s = s[:k] + ("a" if s[k] == "b" else "b") + s[k + 1:]
    return (s,)


check(smallest_period, [(("abcabcabc",), 3), (("abcd",), 4), (("aaaa",), 1), (("a",), 1), (("abab",), 2), (("abaaba",), 3),
                        (("abaab",), 5), (("xyxyxy",), 2)])
check(smallest_period, random_cases(make_period_case, smallest_period_brute))

# %% [markdown]
# ## 6. 小さな実験：接尾辞配列と LCP 配列
#
# 文字列の各接尾辞（ある位置から終わりまで）を辞書順に並べ、その開始位置を書き留めたものが**接尾辞配列**（suffix array）です。
# 並べたあとで、隣り合う 2 つの接尾辞の「最長の共通の先頭」の長さを並べたものを **LCP 配列**と呼びます。
#
# 下の作り方は「ダブリング」です。まず 1 文字目で順位をつけ、次に最初の 2 文字、4 文字、8 文字……で順位をつけます。
# 各回では「前半の順位、後半の順位」という数の組で並べ替えます。全部で O(log n) 回、各回の並べ替えが O(n log n) なので、全体で O(n log² n) です。
# LCP 配列は Kasai の方法で O(n) で求めます。元の文字列の順に接尾辞を処理すると、共通の先頭の長さは 1 回ごとに多くても 1 しか減りません。

# %%
def suffix_array(s):
    """接尾辞配列を返す：s のすべての接尾辞を辞書順に並べたときの、それぞれの開始位置。O(n log² n)。"""
    n = len(s)
    rank = [ord(c) for c in s]
    sa = list(range(n))
    k = 1
    while True:
        # 「最初の k 文字の順位、その次の k 文字の順位」の組で並べる。終わりを越えた部分は −1（最小）とする
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)
        sa.sort(key=key)
        new_rank = [0] * n
        for j in range(1, n):
            new_rank[sa[j]] = new_rank[sa[j - 1]] + (key(sa[j]) != key(sa[j - 1]))
        rank = new_rank
        if n == 0 or rank[sa[-1]] == n - 1:    # どの接尾辞も順位が異なるようになったら終わり
            return sa
        k *= 2


def lcp_array(s, sa):
    """lcp[j] は接尾辞 sa[j] と sa[j + 1] の最長の共通の先頭の長さ（Kasai、O(n)）。"""
    n = len(s)
    rank = [0] * n
    for j, i in enumerate(sa):
        rank[i] = j
    lcp, h = [0] * max(0, n - 1), 0
    for i in range(n):                      # 元の文字列の順に各接尾辞を処理する
        if rank[i] + 1 < n:
            j = sa[rank[i] + 1]             # 並べた順でその次にある接尾辞
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            h = max(h - 1, 0)               # 次の接尾辞の共通の先頭は多くても 1 しか減らない
        else:
            h = 0
    return lcp

# %%
word = "banana" + "bandana"
sa = suffix_array(word)
lcp = lcp_array(word, sa)
for j, i in enumerate(sa):
    print(f"{i:>2}  {word[i:]:<14} {'次との LCP = ' + str(lcp[j]) if j < len(lcp) else ''}")

# %% [markdown]
# この 2 つの配列があれば、多くの問題が簡単になります。
#
# - **異なる部分文字列はいくつあるか？** 各接尾辞は「自分の長さ − 1 つ前の接尾辞との LCP」個の新しい先頭をもたらします。それを足し合わせたものが答えです。
# - **最長の繰り返し部分文字列は何か？** LCP 配列の最大値に対応する先頭そのものです。
# - **あるパターンはどこに現れるか？** 接尾辞は並べてあるので、パターンで始まる接尾辞をすべて二分探索で見つけられます。
#
# 総当たりと照合してみましょう。

# %%
def distinct_substrings(s):
    sa = suffix_array(s)
    return len(s) * (len(s) + 1) // 2 - sum(lcp_array(s, sa))


def longest_repeat(s):
    sa = suffix_array(s)
    lcp = lcp_array(s, sa)
    if not lcp or max(lcp) == 0:
        return ""
    j = max(range(len(lcp)), key=lambda t: lcp[t])
    return s[sa[j]:sa[j] + lcp[j]]


rng = random.Random(32)
ok = True
for _ in range(300):
    s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 25)))
    brute_sa = sorted(range(len(s)), key=lambda i: s[i:])
    brute_count = len({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)})
    brute_repeat = max((len(t) for t in {s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)}
                        if s.find(t) != s.rfind(t)), default=0)
    ok &= suffix_array(s) == brute_sa and distinct_substrings(s) == brute_count and len(longest_repeat(s)) == brute_repeat
print("接尾辞配列・異なる部分文字列の数・最長の繰り返し部分文字列を総当たりと 300 組照合：", "すべて一致 ✓" if ok else "一致しないものがあります")
print("papaya の異なる部分文字列は", distinct_substrings("papaya"), "個、最長の繰り返し部分文字列は", repr(longest_repeat("papaya")))

# %% [markdown]
# ## 次に学ぶこと
#
# - CPE の問題：[UVa 455 Periodic Strings の解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva455_periodic_strings.py)（私たちの解法、コメントは繁体字中国語）
# - LeetCode：[28. Find the Index of the First Occurrence in a String](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0028_find_the_index_of_the_first_occurrence_in_a_string.py)、[214. Shortest Palindrome](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0214_shortest_palindrome.py)（私たちの解法、コメントは繁体字中国語）
# - 次のノートブックは `ch33-machine-learning.ipynb` です：コンピュータにデータから自分で規則性を見つけさせます。
