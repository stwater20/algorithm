"""
UVa 10327 - Flip Sort
題目連結：https://onlinejudge.org/external/103/10327.pdf
用到的演算法：泡沫排序（相鄰交換的次數，也就是逆序數）
網站教學：https://algorithm.sectools.tw/sorting/bubble-sort/

題目在問什麼（用我們自己的話）：
    有好幾組整數，每次只能交換相鄰的兩個數字。
    對每一組，請算出最少要交換幾次，才能把它由小到大排好。

解題想法：
    這題和 UVa 299 是同一個想法，只是數字可能重複。
    把「前面的數比後面的數大」的一對稱為一個逆序，例如 3 1 2 裡有 (3, 1) 和 (3, 2) 兩個逆序。
    交換相鄰的兩個數，最多只能消掉一個逆序；泡沫排序只在「左邊嚴格大於右邊」時才交換，
    每次都剛好消掉一個逆序，所以它的交換次數就是逆序數，也就是最少的次數。
    一樣大的兩個數不算逆序，泡沫排序也不會去交換它們（這就是它「穩定」的地方），
    所以重複的數字不需要特別處理。

時間複雜度：每組 O(N²)。N ≤ 1000，最壞情況大約比較 50 萬次，Python 也只需要零點幾秒。
    如果數字多到幾十萬個，可以參考 UVa 10810 的解法，用合併排序在 O(N log N) 內數出逆序數。
"""
import sys


def count_flips(numbers):
    """用泡沫排序把 numbers 排好，回傳交換相鄰兩數的次數（也就是逆序數）。"""
    nums = list(numbers)  # 複製一份再排序，不去改動傳進來的資料
    n = len(nums)
    flips = 0
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            # 只有左邊「嚴格大於」右邊才交換；一樣大的數本來就不必換
            if nums[j] > nums[j + 1]:
                nums[j], nums[j + 1] = nums[j + 1], nums[j]
                flips += 1
                swapped = True
        if not swapped:
            break  # 整趟都沒有交換，代表已經排好了，可以提早結束
    return flips


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    out = []
    # 一直讀到輸入結束（EOF）為止
    while pos < len(data):
        n = int(data[pos])
        pos += 1
        numbers = [int(x) for x in data[pos:pos + n]]
        pos += n
        out.append(f"Minimum exchange operations : {count_flips(numbers)}")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
