# %% [markdown]
# # Dynamic Programming
#
# Companion article on the website: [Dynamic Programming](https://algorithm.sectools.tw/en/techniques/dynamic-programming/)
#
# 1. First, see how bad "repeated work" can get: counting the calls for Fibonacci numbers
# 2. Write `cut_rod` yourself: rod cutting, filling the table bottom-up and then rebuilding the cuts
# 3. Write `lcs` yourself: the longest common subsequence, filling the table and then walking back through it
# 4. Take a look: where to put the parentheses in matrix-chain multiplication
# 5. Challenge: fewest coins (the LeetCode 322 pattern)
# 6. Challenge: edit distance (the LeetCode 72 pattern)

# %% [include] _check.py

# %% [markdown]
# ## 1. How bad can "repeated work" get?
#
# The Fibonacci numbers satisfy F(n) = F(n − 1) + F(n − 2). If you write the recursion straight from that definition, the same F(k) is computed many, many times.
# Below we count how many calls each of two versions makes: one is plain recursion, the other adds a "memo" that writes down every answer it has already worked out.

# %%
def fib_naive(n, counter):
    counter[0] += 1
    if n <= 1:
        return n
    return fib_naive(n - 1, counter) + fib_naive(n - 2, counter)


def fib_memo(n, memo, counter):
    counter[0] += 1
    if n in memo:                # already in the memo: just use it
        return memo[n]
    answer = n if n <= 1 else fib_memo(n - 1, memo, counter) + fib_memo(n - 2, memo, counter)
    memo[n] = answer             # write it down once it's computed
    return answer


for n in [10, 20, 25]:
    c1, c2 = [0], [0]
    value = fib_naive(n, c1)
    fib_memo(n, {}, c2)
    print(f"F({n}) = {value:>6}: plain recursion made {c1[0]:>7,} calls, the memo version only {c2[0]:>3}")

# %% [markdown]
# The number of calls in plain recursion grows almost exponentially (each time n goes up by 1, it gets about 1.6 times bigger). With a memo, the number of calls is 2n − 1, which is only linear.
# This is the most important sentence in dynamic programming: **solve each subproblem only once.**
#
# Python also has a ready-made tool, `functools.lru_cache` (or `functools.cache` from 3.9 on). Put it on top of a function and it remembers the answers for you automatically.
# But when the recursion gets too deep you'll hit Python's default limit of about 1000 levels, so when solving problems people often rewrite it as a "bottom-up" loop instead. That's what the next section does.

# %% [markdown]
# ## 2. Rod cutting
#
# A steel rod of length n can be cut into several pieces and sold; `prices[i]` is the price of a piece of length i (`prices[0]` is always 0).
# Write `cut_rod(prices, n)` that returns `(the most money you can get, one best way to cut)`. The way to cut is a list of piece lengths, such as `[2, 3, 3]`.
#
# Hints:
# - Let `best[j]` be the most money a rod of length j can bring in, with `best[0] = 0`.
# - If the first cut on a rod of length j takes off length i (1 ≤ i ≤ j), the rest can earn at most `best[j - i]`, so `best[j] = max(prices[i] + best[j - i])`.
# - Use `first[j]` to record "how long the best first cut is." At the end, start from n and walk back to rebuild the cuts.

# %% site
def cut_rod(prices, n):
    """Return (the most money for length n, one best way to cut). prices[i] is the price for length i, prices[0] = 0."""
    ### BEGIN SOLUTION
    r = [0] * (n + 1)              # r[j]: most money for length j; r[0] = 0
    s = [0] * (n + 1)              # s[j]: length of the first cut that reaches r[j]
    for j in range(1, n + 1):      # short to long, so every r[j - i] we need is ready
        best = -1
        for i in range(1, j + 1):  # first cut takes off length i
            if prices[i] + r[j - i] > best:
                best = prices[i] + r[j - i]
                s[j] = i
        r[j] = best
    pieces, k = [], n              # follow the "first cuts" back to rebuild the plan
    while k > 0:
        pieces.append(s[k])
        k -= s[k]
    return r[n], pieces
    ### END SOLUTION

# %%
def cut_rod_report(prices, n):
    """Check that the returned pieces really add up to n and sell for the returned amount."""
    value, pieces = cut_rod(prices, n)
    return value, sum(pieces) == n, sum(prices[p] for p in pieces) == value


def cut_rod_brute(prices, n):
    """Brute force: try every way to cut (a rod of length n has 2 to the power n − 1 of them)."""
    if n == 0:
        return 0
    return max(prices[i] + cut_rod_brute(prices, n - i) for i in range(1, n + 1))


def make_rod_case(rng):
    n = rng.randint(0, 11)
    prices = [0] + [rng.randint(1, 30) for _ in range(max(n, 1))]
    return (prices, n)


my_prices = [0, 2, 5, 9, 10, 14, 17, 19, 22]   # the price table from the website article
check(cut_rod_report, [
    ((my_prices, 8), (23, True, True)),
    ((my_prices, 4), (11, True, True)),
    ((my_prices, 1), (2, True, True)),
    ((my_prices, 0), (0, True, True)),
    (([0, 1, 5, 6], 3), (6, True, True)),
], name="cut_rod")
check(cut_rod_report, random_cases(make_rod_case, lambda p, n: (cut_rod_brute(p, n), True, True)), name="cut_rod")

# %%
try:
    for n in range(1, 9):
        value, pieces = cut_rod(my_prices, n)
        print(f"Length {n}: sells for at most {value:>2}, cut as {pieces}")
except NotImplementedError:
    print("✏️ Finish cut_rod above first, then come back and run this cell.")

# %% [markdown]
# ## 3. Longest common subsequence (LCS)
#
# A subsequence is what you get by picking some characters out of a string without changing their order. For example, `"ONE"` is a subsequence of `"STONE"`.
# Write `lcs(x, y)` that returns **one** longest common subsequence of x and y (as a string). There may be more than one answer, and any of them counts as correct.
#
# Hints:
# - Let `c[i][j]` be the LCS length of "the first i characters of x" and "the first j characters of y." Row 0 and column 0 are all 0.
# - If `x[i - 1] == y[j - 1]`, then `c[i][j] = c[i - 1][j - 1] + 1`; otherwise `c[i][j] = max(c[i - 1][j], c[i][j - 1])`.
# - Once the table is full, walk back from `(len(x), len(y))`: if the two characters match, keep it and step up-left; otherwise step toward the larger neighbor.

# %% site
def lcs(x, y):
    """Return one longest common subsequence of x and y."""
    ### BEGIN SOLUTION
    m, n = len(x), len(y)
    c = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                c[i][j] = c[i - 1][j - 1] + 1          # pair up the last characters
            else:
                c[i][j] = max(c[i - 1][j], c[i][j - 1])
    picked, i, j = [], m, n
    while i > 0 and j > 0:                             # walk from bottom-right back to top-left
        if x[i - 1] == y[j - 1]:
            picked.append(x[i - 1])
            i, j = i - 1, j - 1
        elif c[i - 1][j] >= c[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(picked))
    ### END SOLUTION

# %%
def is_subsequence(s, t):
    """Is s a subsequence of t?"""
    it = iter(t)
    return all(ch in it for ch in s)


def lcs_report(x, y):
    s = lcs(x, y)
    return len(s), is_subsequence(s, x), is_subsequence(s, y)


def lcs_length_brute(x, y):
    """Brute force: list every subsequence of x and see which ones are also subsequences of y."""
    best = 0
    for mask in range(1 << len(x)):
        s = "".join(x[i] for i in range(len(x)) if mask >> i & 1)
        if len(s) > best and is_subsequence(s, y):
            best = len(s)
    return best


check(lcs_report, [
    (("STONE", "LONGEST"), (3, True, True)),
    (("", "ABC"), (0, True, True)),
    (("ABC", "XYZ"), (0, True, True)),
    (("AAAA", "AA"), (2, True, True)),
    (("慢慢來比較快", "快樂比較慢來"), (2, True, True)),   # Chinese characters work too
], name="lcs")
check(lcs_report, random_cases(
    lambda rng: ("".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9))),
                 "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9)))),
    lambda x, y: (lcs_length_brute(x, y), True, True),
), name="lcs")

# %% [markdown]
# ## 4. Take a look: matrix-chain multiplication
#
# When you multiply a chain of matrices, the result doesn't depend on where the parentheses go, but the number of multiplications can differ a lot. Each pair of neighbors in `dims` is the size of one matrix:
# `dims = [5, 4, 6, 2, 7]` means A1 is 5×4, A2 is 4×6, A3 is 6×2 and A4 is 2×7.
# `cost[i][j]` is the fewest multiplications needed to multiply Ai through Aj, and we fill the table by chain length, from short to long. This cell is a complete demonstration; just run it.

# %%
def matrix_chain(dims):
    n = len(dims) - 1                       # number of matrices
    cost = [[0] * n for _ in range(n)]
    split = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):          # short chains first, then longer ones
        for i in range(n - length + 1):
            j = i + length - 1
            cost[i][j] = float("inf")
            for k in range(i, j):           # the last multiplication happens between Ak and Ak+1
                c = cost[i][k] + cost[k + 1][j] + dims[i] * dims[k + 1] * dims[j + 1]
                if c < cost[i][j]:
                    cost[i][j], split[i][j] = c, k
    return cost, split


def parenthesize(split, i, j):
    if i == j:
        return f"A{i + 1}"
    k = split[i][j]
    return f"({parenthesize(split, i, k)} {parenthesize(split, k + 1, j)})"


dims = [5, 4, 6, 2, 7]
cost, split = matrix_chain(dims)
print("Fewest multiplications:", cost[0][-1])
print("Best parentheses:", parenthesize(split, 0, len(dims) - 2))
print("For comparison, left to right ((A1 A2) A3) A4 needs", 5 * 4 * 6 + 5 * 6 * 2 + 5 * 2 * 7, "multiplications")

# %% [markdown]
# ## 5. Challenge: fewest coins
#
# You're given some coin denominations (with an unlimited supply of each) and an amount. What is the fewest number of coins that adds up to exactly that amount? If it can't be done, return −1.
# This is the pattern of LeetCode [322. Coin Change](https://leetcode.com/problems/coin-change/).
#
# Hint: let `need[a]` be the fewest coins that make amount a. If the last coin has value c, the coins before it must make a − c, so
# `need[a] = min(need[a - c] + 1)`, taking the minimum over every denomination c ≤ a.

# %%
def min_coins(coins, amount):
    """Return the fewest coins needed to make amount, or -1 if it can't be made."""
    ### BEGIN SOLUTION
    INF = float("inf")
    need = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and need[a - c] + 1 < need[a]:
                need[a] = need[a - c] + 1
    return -1 if need[amount] == INF else need[amount]
    ### END SOLUTION

# %%
def min_coins_brute(coins, amount):
    """Brute force: try layer by layer, where layer k means k coins used (this is really breadth-first search)."""
    reach, k = {0}, 0
    while reach:
        if amount in reach:
            return k
        reach = {s + c for s in reach for c in coins if s + c <= amount}
        k += 1
    return -1


check(min_coins, [
    (([1, 5, 10, 50], 68), 6),
    (([1, 3, 4], 6), 2),
    (([4], 6), -1),
    (([7], 0), 0),
    (([2, 5], 11), 4),
])
check(min_coins, random_cases(
    lambda rng: (rng.sample(range(1, 13), rng.randint(1, 4)), rng.randint(0, 40)),
    min_coins_brute,
))

# %% [markdown]
# ## 6. Challenge: edit distance
#
# To turn string a into string b, each step may insert one character, delete one character, or replace one character with another. What is the fewest number of steps?
# This is the pattern of LeetCode [72. Edit Distance](https://leetcode.com/problems/edit-distance/), and it's also a basic tool behind spell checkers and DNA comparison.
#
# Hint: let `d[i][j]` be the fewest steps to turn the first i characters of a into the first j characters of b. `d[i][0] = i` (delete everything) and `d[0][j] = j` (insert everything).
# If the last characters match, it costs nothing: `d[i][j] = d[i - 1][j - 1]`. If not, pick the cheapest of delete, insert and replace, and add 1.

# %%
def edit_distance(a, b):
    """Return the fewest steps to turn a into b (insert, delete and replace each count as one step)."""
    ### BEGIN SOLUTION
    m, n = len(a), len(b)
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        d[i][0] = i
    for j in range(n + 1):
        d[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                d[i][j] = d[i - 1][j - 1]
            else:
                d[i][j] = 1 + min(d[i - 1][j],        # delete the last character of a
                                  d[i][j - 1],        # insert the last character of b at the end
                                  d[i - 1][j - 1])    # replace a's last character with b's
    return d[m][n]
    ### END SOLUTION

# %%
def edit_distance_brute(a, b):
    """Recursion without a memo: just try all three choices (only good for very short strings)."""
    if not a:
        return len(b)
    if not b:
        return len(a)
    if a[-1] == b[-1]:
        return edit_distance_brute(a[:-1], b[:-1])
    return 1 + min(edit_distance_brute(a[:-1], b), edit_distance_brute(a, b[:-1]), edit_distance_brute(a[:-1], b[:-1]))


check(edit_distance, [
    (("", ""), 0),
    (("abc", ""), 3),
    (("", "xy"), 2),
    (("weekend", "weekday"), 3),
    (("演算法", "算法"), 1),
    (("慢慢來", "快快來"), 2),
    (("stone", "longest"), 5),
])
check(edit_distance, random_cases(
    lambda rng: ("".join(rng.choice("ab") for _ in range(rng.randint(0, 5))),
                 "".join(rng.choice("abc") for _ in range(rng.randint(0, 5)))),
    edit_distance_brute,
))

# %% [markdown]
# Look back at the four problems in this notebook. They are all written in much the same way:
#
# 1. First decide what one cell of the table stands for ("the first i and first j characters," "amount a," "length j").
# 2. Think through which choices the "last move" has, and write down how a cell relates to smaller cells.
# 3. Fill the table in an order where every cell you need is already computed.
# 4. If you need the best solution itself, also record "which option was chosen," and walk back at the end.
#
# ## What's next
#
# - UVa problems: [solution to UVa 674](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva674_coin_change.py), [solution to UVa 10405](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10405_longest_common_subsequence.py)
# - LeetCode: [72. Edit Distance](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0072_edit_distance.py), [300. Longest Increasing Subsequence](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0300_longest_increasing_subsequence.py), [322. Coin Change](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0322_coin_change.py)
# - The next notebook is `ch15-greedy.ipynb`: if every step has one choice that "looks best" and it truly never hurts, you don't need to fill a whole table.
