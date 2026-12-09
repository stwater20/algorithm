"""
UVa 10810 - Ultra-QuickSort
題目連結：https://onlinejudge.org/external/108/10810.pdf
用到的演算法：合併排序（一邊合併、一邊數逆序），用由下而上的迴圈寫法
網站教學：https://algorithm.sectools.tw/sorting/merge-sort/

題目在問什麼（用我們自己的話）：
    給你一串數字，如果每次只能交換相鄰的兩個數，最少要交換幾次才能由小到大排好？
    每組最多會有將近 50 萬個數字。

解題想法：
    和 UVa 299、10327 一樣，答案就是逆序數：有幾對數字是「大的在前、小的在後」。
    但 50 萬個數字用 O(n²) 的方法要比較上千億次，所以我們改用合併排序來數。
    合併左右兩段排好的數字時，如果右段目前的數比較小、先被放進結果，那麼左段還沒放進去的數
    都比它大、又都排在它前面，一次就能數到「左段還剩幾個」這麼多個逆序；兩段各自內部的逆序，
    在更早的合併裡已經數過了。為了不碰到 Python 的遞迴深度限制，這裡用由下而上的寫法：
    先把長度 1 的小段兩兩合併，再合併長度 2、4、8……的段落，直到整串排好為止。

時間複雜度：O(n log n)。n 將近 50 萬時，每一輪合併要搬動 n 個數，大約做 19 輪；
    Python 在最大的資料上可能要花一到數秒（看電腦的速度），但已經比 O(n²) 快了上萬倍。
    答案最多約 1.25 × 10¹¹，超過 32 位元整數的範圍；Python 的整數不用擔心，用 C/C++ 時記得用 long long。
"""
import sys


def merge_and_count(src, dst, lo, mid, hi):
    """把 src[lo:mid] 和 src[mid:hi] 這兩段排好的數字合併到 dst[lo:hi]，回傳跨越兩段的逆序數。"""
    i, j, k = lo, mid, lo
    inversions = 0
    while i < mid and j < hi:
        if src[i] <= src[j]:
            # 一樣大時先拿左邊的：一樣大的兩個數不算逆序，也不需要交換
            dst[k] = src[i]
            i += 1
        else:
            # 右邊的 src[j] 比左段剩下的 mid - i 個數都小，而它們都排在 src[j] 前面
            inversions += mid - i
            dst[k] = src[j]
            j += 1
        k += 1
    # 其中一段已經用完了，另一段剩下的數字直接照順序接在後面
    if i < mid:
        dst[k:hi] = src[i:mid]
    else:
        dst[k:hi] = src[j:hi]
    return inversions


def count_inversions(numbers):
    """用由下而上的合併排序，數出 numbers 裡有幾對「大的在前、小的在後」。"""
    src = list(numbers)
    n = len(src)
    dst = [0] * n
    inversions = 0
    width = 1  # 目前每一小段的長度：1、2、4、8……
    while width < n:
        for lo in range(0, n, 2 * width):
            mid = min(lo + width, n)
            hi = min(lo + 2 * width, n)
            if mid == hi or src[mid - 1] <= src[mid]:
                # 右段是空的，或左段最大的數已經不比右段最小的數大：
                # 兩段本來就接得上，沒有任何逆序，直接照抄就好
                dst[lo:hi] = src[lo:hi]
            else:
                inversions += merge_and_count(src, dst, lo, mid, hi)
        src, dst = dst, src  # 這一輪的結果，變成下一輪要合併的材料
        width *= 2
    return inversions


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    out = []
    while pos < len(data):
        n = int(data[pos])
        pos += 1
        if n == 0:  # n = 0 代表輸入結束
            break
        numbers = [int(x) for x in data[pos:pos + n]]
        pos += n
        out.append(str(count_inversions(numbers)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
