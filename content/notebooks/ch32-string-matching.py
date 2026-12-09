# %% [markdown]
# # 字串比對（String Matching）
#
# 搭配網站文章：[字串比對](https://algorithm.sectools.tw/topics/string-matching/)
#
# 1. 先數一數：樸素法到底比較了幾次
# 2. 自己寫 `prefix_function`：KMP 的 π 表
# 3. 自己寫 `kmp_search`：找出所有出現的位置
# 4. 自己寫 `rabin_karp`：滾動雜湊，記得處理假警報
# 5. 挑戰：字串的最小週期（CPE 題型 UVa 455、LeetCode 459）
# 6. 小實驗：後綴陣列與 LCP 陣列

# %% [include] _check.py

# %% [markdown]
# ## 1. 樸素法比較了幾次
#
# 把樣式放到每一個可能的起點，一個字一個字比，遇到不一樣就換下一個起點。
# 平常的文字很快就會比到不一樣的字，所以看起來不慢；但遇到「很像、又差一點點」的資料，比較次數就會接近 (n − m + 1) × m。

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
    print(f"n = {n:>2}, m = {m}：找到 {found}，比較了 {count} 次（上限 (n − m + 1) × m = {(n - m + 1) * m}）")

# %% [markdown]
# ## 2. π 表（前綴函數）
#
# `pi[i]` 是：只看 `p[:i + 1]` 這一段，「既是開頭、也是結尾」的片段最長有多長（不能是整段自己）。
# 例如 `"abcab"` 的開頭 `"ab"` 也是它的結尾，所以 `pi[4] == 2`。
#
# 線性時間的做法：用 `k` 記住上一格的答案。想延長時比較 `p[i]` 和 `p[k]`；
# 一樣就 `k += 1`；不一樣就退到下一個比較短的候選 `k = pi[k - 1]`，直到 `k == 0` 為止。

# %% site
def prefix_function(p):
    """回傳 π 表：pi[i] 是 p[:i + 1] 裡，既是開頭也是結尾（不含整段）的最長長度。"""
    ### BEGIN SOLUTION
    pi = [0] * len(p)
    k = 0                                   # 目前最長的相同前後綴長度
    for i in range(1, len(p)):
        while k > 0 and p[i] != p[k]:
            k = pi[k - 1]                   # 延長失敗，換下一個比較短的候選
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
# ## 3. KMP 搜尋
#
# 用 `q` 記住「樣式已經對上了幾個字」。文字的指標 `i` 只會往前走：
#
# - `text[i] == pattern[q]`：多對上一個字，`q += 1`。
# - 不一樣而且 `q > 0`：讓 `q = pi[q - 1]`（樣式往右滑），**不要**移動 `i`，再比一次。
# - 不一樣而且 `q == 0`：這一格沒希望了，`i` 往前走。
# - `q == len(pattern)`：找到一次，起點是 `i - len(pattern) + 1`；接著讓 `q = pi[q - 1]`，繼續找下一個（可能重疊）。
#
# 請寫出 `kmp_search(text, pattern)`，回傳所有出現位置（由小到大）。pattern 至少有一個字。

# %% site
def kmp_search(text, pattern):
    """回傳 pattern 在 text 裡所有出現的起點（可以重疊），時間 O(n + m)。"""
    ### BEGIN SOLUTION
    pi = prefix_function(pattern)
    m, q, found = len(pattern), 0, []
    for i, ch in enumerate(text):
        while q > 0 and ch != pattern[q]:
            q = pi[q - 1]                   # 樣式往右滑，i 不後退
        if ch == pattern[q]:
            q += 1
        if q == m:
            found.append(i - m + 1)
            q = pi[q - 1]                   # 繼續找下一個（可能重疊）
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
# ## 4. Rabin–Karp
#
# 把長度 m 的每一段看成一個「base 進位的數字」，再除以 `mod` 取餘數，當作它的指紋。
# 從起點 s 滑到 s + 1 時，不必重新計算：
#
# `t = ((t - ord(text[s]) * h) * base + ord(text[s + m])) % mod`，其中 `h = base 的 (m − 1) 次方 % mod`。
#
# Python 的 `%` 遇到負數也會回傳非負的結果，所以不用另外處理。指紋一樣的時候，**一定要逐字確認**，
# 因為不同的字串也可能剛好有相同的指紋（假警報）。測試會故意用很小的 `mod`，製造很多假警報。

# %% site
def rabin_karp(text, pattern, base=256, mod=1_000_000_007):
    """用滾動雜湊找出 pattern 所有出現的起點；指紋相同時逐字確認。"""
    ### BEGIN SOLUTION
    n, m = len(text), len(pattern)
    if m > n:
        return []
    h = pow(base, m - 1, mod)               # 最高位的權重
    p = t = 0
    for k in range(m):                      # 先算樣式和第一個視窗的指紋
        p = (p * base + ord(pattern[k])) % mod
        t = (t * base + ord(text[k])) % mod
    found = []
    for s in range(n - m + 1):
        if p == t and text[s:s + m] == pattern:   # 指紋相同，還要逐字確認
            found.append(s)
        if s < n - m:                       # 滑到下一個視窗：去掉最左邊、補上最右邊
            t = ((t - ord(text[s]) * h) * base + ord(text[s + m])) % mod
    return found
    ### END SOLUTION

# %%
check(rabin_karp, [(("abababa", "aba"), [0, 2, 4]), (("3141592653589793", "59"), [4]), (("abc", "abcd"), []),
                   (("aaaa", "aa", 10, 3), [0, 1, 2]), (("abcabd", "abd", 256, 2), [3])])
check(rabin_karp, random_cases(lambda rng: make_search_case(rng) + (rng.randint(2, 300), rng.randint(2, 13)), search_brute))

# %% [markdown]
# ## 5. 挑戰：字串的最小週期
#
# 如果一個字串可以由某一小段重複好幾次組成，例如 `"abcabcabc"` 是 `"abc"` 重複三次，那 3 就是它的週期；
# 最小的那個週期叫做最小週期。`"abcd"` 沒辦法由更短的一段組成，最小週期就是它自己的長度 4。
#
# 提示：整個字串的 π 值 `pi[n - 1]` 是最長的相同前後綴長度 L。如果 `n - L` 可以整除 n，答案就是 `n - L`；否則答案是 n。
# 想一想為什麼（網站文章的小練習有完整的說明）。
#
# 這是 CPE 題目 [UVa 455 Periodic Strings](https://onlinejudge.org/external/4/455.pdf) 的核心；
# LeetCode [459. Repeated Substring Pattern](https://leetcode.com/problems/repeated-substring-pattern/) 問的則是「最小週期是不是比 n 小」。

# %%
def smallest_period(s):
    """回傳非空字串 s 的最小週期 k：s 是 s[:k] 重複 n / k 次。"""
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
    if rng.random() < 0.3:                  # 偶爾弄壞一個字，讓它沒有週期
        k = rng.randrange(len(s))
        s = s[:k] + ("a" if s[k] == "b" else "b") + s[k + 1:]
    return (s,)


check(smallest_period, [(("abcabcabc",), 3), (("abcd",), 4), (("aaaa",), 1), (("a",), 1), (("abab",), 2), (("abaaba",), 3),
                        (("abaab",), 5), (("xyxyxy",), 2)])
check(smallest_period, random_cases(make_period_case, smallest_period_brute))

# %% [markdown]
# ## 6. 小實驗：後綴陣列與 LCP 陣列
#
# 把字串的每一個後綴（從某個位置一直到結尾）依照字典順序排好，記下它們的起點，就是**後綴陣列**（suffix array）。
# 排好之後，相鄰兩個後綴的「最長共同開頭」長度，叫做 **LCP 陣列**。
#
# 下面的建法是「倍增」：先依照第一個字排名，再依照前 2 個字、前 4 個字、前 8 個字……排名，
# 每一輪都用「前半段的排名、後半段的排名」這一對數字排序。一共 O(log n) 輪，每輪排序 O(n log n)，總共 O(n log² n)。
# LCP 陣列用 Kasai 的方法在 O(n) 內算出來：依照原字串的順序處理後綴，共同開頭的長度每次最多只會少 1。

# %%
def suffix_array(s):
    """回傳後綴陣列：s 的所有後綴依字典順序排好之後，各自的起點。O(n log² n)。"""
    n = len(s)
    rank = [ord(c) for c in s]
    sa = list(range(n))
    k = 1
    while True:
        # 用「前 k 個字的排名、接下來 k 個字的排名」這一對來排序；超出結尾的部分算成 −1（最小）
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)
        sa.sort(key=key)
        new_rank = [0] * n
        for j in range(1, n):
            new_rank[sa[j]] = new_rank[sa[j - 1]] + (key(sa[j]) != key(sa[j - 1]))
        rank = new_rank
        if n == 0 or rank[sa[-1]] == n - 1:    # 每個後綴的排名都不同了，可以停下來
            return sa
        k *= 2


def lcp_array(s, sa):
    """lcp[j] 是 sa[j] 和 sa[j + 1] 這兩個後綴的最長共同開頭長度（Kasai，O(n)）。"""
    n = len(s)
    rank = [0] * n
    for j, i in enumerate(sa):
        rank[i] = j
    lcp, h = [0] * max(0, n - 1), 0
    for i in range(n):                      # 依照原字串的順序處理每個後綴
        if rank[i] + 1 < n:
            j = sa[rank[i] + 1]             # 排在它後面的那個後綴
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            h = max(h - 1, 0)               # 下一個後綴的共同開頭最多少 1
        else:
            h = 0
    return lcp

# %%
word = "banana" + "bandana"
sa = suffix_array(word)
lcp = lcp_array(word, sa)
for j, i in enumerate(sa):
    print(f"{i:>2}  {word[i:]:<14} {'LCP 與下一個 = ' + str(lcp[j]) if j < len(lcp) else ''}")

# %% [markdown]
# 有了這兩個陣列，很多問題都變簡單了：
#
# - **不同的子字串有幾個？** 每個後綴貢獻「它的長度 − 它和前一個後綴的 LCP」個新的開頭，加起來就是答案。
# - **最長的重複子字串是什麼？** 就是 LCP 陣列裡最大的那個值對應的開頭。
# - **某個樣式出現在哪裡？** 後綴是排好的，可以用二分搜尋找到所有以樣式開頭的後綴。
#
# 我們用暴力法對照看看。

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
print("後綴陣列、不同子字串數、最長重複子字串，和暴力法比對 300 組：", "全部一致 ✓" if ok else "有不一致的地方")
print("papaya 不同的子字串有", distinct_substrings("papaya"), "個；最長的重複子字串是", repr(longest_repeat("papaya")))

# %% [markdown]
# ## 接下來
#
# - CPE 題目：[UVa 455 Periodic Strings 的解法](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva455_periodic_strings.py)
# - LeetCode：[28. Find the Index of the First Occurrence in a String](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0028_find_the_index_of_the_first_occurrence_in_a_string.py)、[214. Shortest Palindrome](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0214_shortest_palindrome.py)
# - 下一本筆記本是 `ch33-machine-learning.ipynb`：讓電腦從資料裡自己找出規律。
