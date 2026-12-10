# %% [markdown]
# # 挿入ソート（Insertion Sort）
#
# 対応する記事：[挿入ソート（Insertion Sort）](https://algorithm.sectools.tw/ja/sorting/insertion-sort/)
#
# 1. 文字のアニメーションで動きを見る
# 2. 挿入ソートを自分で書いてみる
# 3. 並んだ list に数を 1 つ差しこむ
# 4. チャレンジ：データを読みながら中央値を報告する（CPE のタイプ）
# 5. 小さな実験：データが並んだ状態に近いほど速い

# %% [include] _check.py

# %% [markdown]
# ## 1. まずは動きを見る
#
# 縦線 `|` の左側が「もう並んでいる手札」、右側がまだ手に取っていないカードです。1 行ごとに新しいカードを 1 枚差しこんでいます。

# %%
def insertion_sort_trace(a):
    a = list(a)
    print("はじめ　 ", *a[:1], "|", *a[1:])
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
        print(f"挿入 {key:>2}　", *a[: i + 1], "|", *a[i + 1:])
    return a


insertion_sort_trace([8, 3, 6, 1, 7, 2])

# %% [markdown]
# ## 2. 自分で書いてみる
#
# `insertion_sort` を完成させてください。list を小さい順に並べて、それを返します。
#
# ヒント：2 番目の数から始めて、それを `key` に覚えておきます。左を見ていき、`key` より大きい数は右へ一つずらし、最後に空いた場所へ `key` を入れます。

# %% site
def insertion_sort(a):
    """list a を小さい順に並べて返します。トランプを整えるように、1 枚ずつ左側の並んだ部分へ差しこみます。"""
    ### BEGIN SOLUTION
    for i in range(1, len(a)):
        key = a[i]                # 手に取ったこのカード
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]       # key より大きいものは右へ一つずれる
            j -= 1
        a[j + 1] = key            # 空いた場所に入れる
    return a
    ### END SOLUTION


### BEGIN SOLUTION
print(insertion_sort([8, 3, 6, 1, 7, 2]))   # [1, 2, 3, 6, 7, 8]
### END SOLUTION
### BEGIN EXERCISE
### END EXERCISE

# %%
check(insertion_sort, [
    (([],), []),
    (([7],), [7]),
    (([2, 1],), [1, 2]),
    (([8, 3, 6, 1, 7, 2],), [1, 2, 3, 6, 7, 8]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([1, 2, 3, 4],), [1, 2, 3, 4]),
    (([4, 3, 2, 1],), [1, 2, 3, 4]),
])
check(insertion_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 30))],), sorted))

# %% [markdown]
# ## 3. 並んだ list に数を 1 つ差しこむ
#
# 挿入ソートの各回がしているのは、実はいつも同じことです。「もう並んでいる list に、数を 1 つ差しこむ」。この動きを関数として取り出しておきましょう。あとのチャレンジ問題で使います。

# %%
def insert_sorted(sorted_list, x):
    """sorted_list はもう小さい順に並んでいます。x を正しい位置に差しこみ（直接書きかえます）、その list を返します。"""
    ### BEGIN SOLUTION
    sorted_list.append(x)
    j = len(sorted_list) - 2
    while j >= 0 and sorted_list[j] > x:
        sorted_list[j + 1] = sorted_list[j]
        j -= 1
    sorted_list[j + 1] = x
    return sorted_list
    ### END SOLUTION


check(insert_sorted, [
    (([], 5), [5]),
    (([1, 3, 5], 4), [1, 3, 4, 5]),
    (([1, 3, 5], 0), [0, 1, 3, 5]),
    (([1, 3, 5], 9), [1, 3, 5, 9]),
    (([2, 2], 2), [2, 2, 2]),
])
check(insert_sorted, random_cases(
    lambda rng: (sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 12))), rng.randint(0, 20)),
    lambda s, x: sorted(s + [x]),
))

# %% [markdown]
# 実は Python には、同じことをする道具が組みこまれています。`bisect.insort` です。位置を二分探索で見つけるので、位置探しは O(log n) で済みます。
# ただし、差しこむときに後ろの要素をずらす必要があるので、全体ではやはり O(n) です。

# %%
import bisect

data = [1, 4, 9]
bisect.insort(data, 5)
print(data)   # [1, 4, 5, 9]

# %% [markdown]
# ## 4. チャレンジ：データを読みながら中央値を報告する
#
# 数が 1 つずつ送られてきます。1 つ受け取るたびに、「ここまでのすべての数の中央値」を報告します。
# 数が偶数個のときは、中央の 2 つの平均をとり、小数点以下を切り捨てて整数にします。
#
# これは台湾のプログラミング検定 CPE の問題 [UVa 10107 What is the Median?](https://onlinejudge.org/external/101/10107.pdf) の核心です。
# ヒント：いつも並んだ状態の list を 1 つ保ち、数を受け取るたびに `insert_sorted` で差しこみます。

# %%
def running_medians(nums):
    """nums を順に読み、1 つ読むたびにその時点の中央値を記録して、最後にそれらの中央値を返します。"""
    ### BEGIN SOLUTION
    seen = []
    medians = []
    for x in nums:
        insert_sorted(seen, x)
        k = len(seen)
        if k % 2 == 1:
            medians.append(seen[k // 2])
        else:
            medians.append((seen[k // 2 - 1] + seen[k // 2]) // 2)
    return medians
    ### END SOLUTION

# %%
def running_medians_brute(nums):
    result = []
    for k in range(1, len(nums) + 1):
        s = sorted(nums[:k])
        result.append(s[k // 2] if k % 2 else (s[k // 2 - 1] + s[k // 2]) // 2)
    return result


check(running_medians, [
    (([],), []),
    (([5, 15, 1, 3],), [5, 10, 5, 4]),
    (([2, 2, 2],), [2, 2, 2]),
    (([10, 1],), [10, 5]),
])
check(running_medians, random_cases(lambda rng: ([rng.randint(0, 100) for _ in range(rng.randint(0, 20))],), running_medians_brute))

# %% [markdown]
# ## 5. 小さな実験：データが並んだ状態に近いほど速い
#
# 挿入ソートが「場所を空けてもらう」回数は、データのなかの順番が逆になっている組の数にちょうど等しくなります。4 種類のデータを用意して、ずらす回数と時間がどれだけ違うかを見てみましょう。

# %%
import time


def insertion_sort_shifts(a):
    a = list(a)
    shifts = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
            shifts += 1
        a[j + 1] = key
    return shifts


n = 1500
nearly = list(range(n))
for _ in range(10):                       # ほんの少しだけ乱す
    k = random.randrange(n - 1)
    nearly[k], nearly[k + 1] = nearly[k + 1], nearly[k]

datasets = {
    "もう並んでいる": list(range(n)),
    "ほぼ並んでいる": nearly,
    "ランダム": random.sample(range(n), n),
    "完全に逆順": list(range(n, 0, -1)),
}
for label, data in datasets.items():
    start = time.perf_counter()
    shifts = insertion_sort_shifts(data)
    print(f"{label}：ずらした回数 {shifts:>9,} 回、かかった時間 {(time.perf_counter() - start) * 1000:7.1f} ミリ秒")

# %% [markdown]
# ほぼ並んだデータは 10 回くらいずらすだけで、ほとんど一瞬です。完全に逆順のデータは 100 万回以上ずらす必要があります。
# 多くの組みこみのソートが、小さな部分やほぼ並んだデータを扱うときに挿入ソートに切りかえるのは、このためです。
#
# ## 次へ
#
# - CPE の問題：[UVa 10107 の解答例](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10107_what_is_the_median.py)（コメントは中国語）
# - LeetCode：[147. Insertion Sort List の解答例](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0147_insertion_sort_list.py)（コメントは中国語）
# - 次のノートブックは `ch02b-merge-sort.ipynb` です。まず分けて、それから合わせます。
