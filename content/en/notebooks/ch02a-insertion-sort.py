# %% [markdown]
# # Insertion Sort
#
# Companion article: [Insertion Sort](https://algorithm.sectools.tw/en/sorting/insertion-sort/)
#
# 1. Watch it move with a text animation
# 2. Write insertion sort yourself
# 3. Insert one number into a sorted list
# 4. Challenge: report the median while the data is still coming in (a CPE-style problem)
# 5. A small experiment: the closer the data is to sorted, the faster it runs

# %% [include] _check.py

# %% [markdown]
# ## 1. First, watch it move
#
# Everything left of the bar `|` is the "hand of cards you have already sorted"; everything to the right is cards you have not picked up yet. Each line shows one new card being inserted.

# %%
def insertion_sort_trace(a):
    a = list(a)
    print("Start    ", *a[:1], "|", *a[1:])
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
        print(f"Insert {key:>2}", *a[: i + 1], "|", *a[i + 1:])
    return a


insertion_sort_trace([8, 3, 6, 1, 7, 2])

# %% [markdown]
# ## 2. Write it yourself
#
# Finish `insertion_sort`: sort the list from small to large and return it.
#
# Hint: starting from the second number, store it in `key`. Look to the left: every number bigger than `key` moves one step right to make room. Finally, put `key` into the gap that opens up.

# %% site
def insertion_sort(a):
    """Sort list a from small to large and return it. Like sorting playing cards, insert them one at a time into the sorted part on the left."""
    ### BEGIN SOLUTION
    for i in range(1, len(a)):
        key = a[i]                # the card you just picked up
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]       # numbers bigger than key move one step right
            j -= 1
        a[j + 1] = key            # drop it into the gap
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
# ## 3. Insert one number into a sorted list
#
# Every round of insertion sort really does the same thing: "insert one number into a list that is already sorted." Let's pull that action out into its own function. The challenge below will use it.

# %%
def insert_sorted(sorted_list, x):
    """sorted_list is already sorted from small to large. Insert x in the right place (changing the list directly) and return the list."""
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
# Python actually has a built-in tool that does the same thing: `bisect.insort`. It finds the position with binary search, so finding the spot takes only O(log n).
# Inserting still means shifting the later elements back, though, so the whole operation is still O(n).

# %%
import bisect

data = [1, 4, 9]
bisect.insort(data, 5)
print(data)   # [1, 4, 5, 9]

# %% [markdown]
# ## 4. Challenge: report the median while the data is still coming in
#
# Numbers arrive one at a time. Each time a number arrives, report "the median of all the numbers so far."
# When the count is even, the median is the average of the two middle numbers, rounded down to an integer.
#
# This is the heart of [UVa 10107 What is the Median?](https://onlinejudge.org/external/101/10107.pdf), a problem from Taiwan's CPE programming exam.
# Hint: keep a list that is always sorted, and use `insert_sorted` to add each new number to it.

# %%
def running_medians(nums):
    """Read nums in order, record the current median after each one, and return those medians."""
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
# ## 5. A small experiment: the closer the data is to sorted, the faster it runs
#
# The number of times insertion sort "makes room" equals exactly the number of pairs in the data that are in the wrong order. Let's prepare four kinds of data and see how much the shift counts and times differ.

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
for _ in range(10):                       # mix it up just a little
    k = random.randrange(n - 1)
    nearly[k], nearly[k + 1] = nearly[k + 1], nearly[k]

datasets = {
    "Already sorted": list(range(n)),
    "Almost sorted": nearly,
    "Randomly shuffled": random.sample(range(n), n),
    "Completely reversed": list(range(n, 0, -1)),
}
for label, data in datasets.items():
    start = time.perf_counter()
    shifts = insertion_sort_shifts(data)
    print(f"{label:<19}: {shifts:>9,} shifts, took {(time.perf_counter() - start) * 1000:7.1f} ms")

# %% [markdown]
# Almost-sorted data needs only about ten shifts and finishes in a blink. Completely reversed data needs more than a million.
# That is why many built-in sorting routines switch to insertion sort for small pieces or for data that is almost sorted.
#
# ## What's next
#
# - CPE problem: [our solution to UVa 10107](https://github.com/stwater20/algorithm/blob/main/code/problems/cpe/uva10107_what_is_the_median.py) (comments in Chinese)
# - LeetCode: [our solution to 147. Insertion Sort List](https://github.com/stwater20/algorithm/blob/main/code/problems/leetcode/0147_insertion_sort_list.py) (comments in Chinese)
# - The next notebook is `ch02b-merge-sort.ipynb`: split it apart first, then put it back together.
