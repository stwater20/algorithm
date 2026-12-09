"""
UVa 10107 - What is the Median?
題目連結：https://onlinejudge.org/external/101/10107.pdf
用到的演算法：插入排序的想法（用 bisect.insort 把新數字插進一直排好的串列）
網站教學：https://algorithm.sectools.tw/sorting/insertion-sort/

題目在問什麼（用我們自己的話）：
    整數會一個一個讀進來，每讀進一個，就要印出「到目前為止所有數字」的中位數。
    數字個數是偶數時，取中間兩個數的平均，再無條件捨去成整數。

解題想法：
    插入排序就像整理手上的撲克牌：手上的牌一直是排好的，新拿到一張，就插進它該在的位置。
    我們也照這樣維護一個永遠排好的串列。每讀到一個新數字，就用 bisect.insort 插進去：
    它先用二分搜尋找出該插入的位置，再把後面的數字往後挪一格，讓出空位。
    因為串列隨時都是排好的，中位數就在正中間，直接拿出來就好，不需要每次重新排序。

時間複雜度：找位置只要 O(log n)，但把後面的數字往後挪最壞要 O(n)，所以全部是 O(n²)。
    數字少於 10000 個，而且「往後挪」是 Python 內部一口氣搬移記憶體，實際上一眨眼就跑完了。
"""
import bisect
import sys


def running_medians(numbers):
    """依序把 numbers 插進排好的串列，回傳每讀進一個數字之後的中位數。"""
    sorted_nums = []
    medians = []
    for x in numbers:
        bisect.insort(sorted_nums, x)  # 像插入排序一樣，把 x 放進它該在的位置
        n = len(sorted_nums)
        mid = n // 2
        if n % 2 == 1:
            medians.append(sorted_nums[mid])
        else:
            # 兩數都不是負數，所以 // 就是「平均後無條件捨去」。
            # 小提醒：用 C/C++ 時兩個接近 2³¹ 的數相加會超過 int，記得用 long long；
            # Python 的整數沒有這個煩惱。
            medians.append((sorted_nums[mid - 1] + sorted_nums[mid]) // 2)
    return medians


def main():
    data = sys.stdin.buffer.read().split()
    # 一個一個「詞」讀，多出來的空白或換行都會自動被忽略
    numbers = [int(x) for x in data]
    out = [str(m) for m in running_medians(numbers)]
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
