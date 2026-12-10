# %% [markdown]
# # Bubble Sort
#
# Companion article: [Bubble Sort](https://algorithm.sectools.tw/en/sorting/bubble-sort/)
#
# 1. Watch it move with a text animation
# 2. Write bubble sort yourself
# 3. Count the swaps (a favorite in CPE problems)
# 4. A small experiment: the best and worst cases

# %% [include] _check.py

# %% [markdown]
# ## 1. First, watch it move
#
# `bubble_sort_trace` prints every swap. The two numbers inside `[ ]` are the ones that were just swapped.

# %%
def show(a, *marks):
    """Print the list on one line, with the positions in marks wrapped in [ ]."""
    return " ".join(f"[{x}]" if i in marks else f" {x} " for i, x in enumerate(a))


def bubble_sort_trace(a):
    a = list(a)
    n = len(a)
    print("Start      ", show(a))
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                print(f"Pass {i + 1} swap", show(a, j, j + 1))
        print(f"Pass {i + 1} done", show(a), f"← the last {i + 1} are in place")
        if not swapped:
            print("No swaps at all in this pass, so the list is already sorted. We can stop early.")
            break
    return a


bubble_sort_trace([5, 1, 4, 2, 8])

# %% [markdown]
# ## 2. Write it yourself
#
# Finish `bubble_sort`: sort the list from small to large and return it.
#
# Hint: two loops. The outer loop decides "which pass this is," and the inner loop compares neighboring numbers from left to right. If a whole pass goes by without a single swap, you can stop early.

# %% site
def bubble_sort(a):
    """Sort list a from small to large and return it (changing a directly is fine too)."""
    ### BEGIN SOLUTION
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):        # the last i numbers are already in place, so skip them
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:                   # a whole pass with no swaps: it is already sorted
            break
    return a
    ### END SOLUTION


### BEGIN SOLUTION
print(bubble_sort([5, 1, 4, 2, 8]))       # [1, 2, 4, 5, 8]
### END SOLUTION
### BEGIN EXERCISE
### END EXERCISE

# %%
check(bubble_sort, [
    (([],), []),
    (([7],), [7]),
    (([2, 1],), [1, 2]),
    (([5, 1, 4, 2, 8],), [1, 2, 4, 5, 8]),
    (([3, 3, 1, 2, 1],), [1, 1, 2, 3, 3]),
    (([-2, 7, 0, -9],), [-9, -2, 0, 7]),
    (([1, 2, 3, 4],), [1, 2, 3, 4]),
    (([4, 3, 2, 1],), [1, 2, 3, 4]),
])
check(bubble_sort, random_cases(lambda rng: ([rng.randint(-50, 50) for _ in range(rng.randint(0, 30))],), sorted))

# %% [markdown]
# ## 3. Count the swaps
#
# Bubble sort only ever swaps two *neighboring* numbers, so the total number of swaps it makes is exactly "the fewest neighbor swaps needed to sort the data."
# That number also equals the number of pairs in the data where "an earlier number is bigger than a later one." It is called the **number of inversions**.
#
# [UVa 299 Train Swapping](https://onlinejudge.org/external/2/299.pdf) and [UVa 10327 Flip Sort](https://onlinejudge.org/external/103/10327.pdf), two problems from Taiwan's CPE programming exam, ask exactly this.

# %%
def count_swaps(a):
    """Return how many swaps bubble sort makes in total while sorting a."""
    ### BEGIN SOLUTION
    a = list(a)
    swaps = 0
    for i in range(len(a) - 1):
        for j in range(len(a) - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
    return swaps
    ### END SOLUTION

# %%
def inversions_brute(a):
    """The most direct way: count how many pairs have "an earlier number bigger than a later one"."""
    return sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])


check(count_swaps, [
    (([],), 0),
    (([1, 2, 3],), 0),
    (([3, 2, 1],), 3),
    (([1, 3, 2],), 1),
    (([5, 1, 4, 2, 8],), 4),
    (([2, 2, 1],), 2),
])
check(count_swaps, random_cases(lambda rng: ([rng.randint(0, 9) for _ in range(rng.randint(0, 25))],), inversions_brute))

# %% [markdown]
# ## 4. A small experiment: the best and worst cases
#
# Let's give bubble sort a counter and see how many comparisons it makes on different kinds of data.

# %%
def bubble_sort_comparisons(a):
    a = list(a)
    comparisons = 0
    for i in range(len(a) - 1):
        swapped = False
        for j in range(len(a) - 1 - i):
            comparisons += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return comparisons


n = 200
experiments = {
    "Already sorted": list(range(n)),
    "Completely reversed": list(range(n, 0, -1)),
    "Randomly shuffled": random.sample(range(n), n),
}
for label, data in experiments.items():
    print(f"{label:<19}: {bubble_sort_comparisons(data):>6,} comparisons")
print(f"For reference: n(n − 1) / 2 = {n * (n - 1) // 2:,}")

# %% [markdown]
# Data that is already sorted needs only n − 1 comparisons (thanks to the early exit with `swapped`), while completely reversed data needs n(n − 1) / 2.
# Random data usually comes close to the worst case too, which is why we say bubble sort is O(n²).
#
# ## What's next
#
# - Try using your `count_swaps` to solve the CPE problems: [our solution to UVa 299](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva299_train_swapping.py), [our solution to UVa 10327](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10327_flip_sort.py) (comments in Chinese).
# - The next notebook is `ch02d-binary-search.ipynb`: every guess rules out half.
