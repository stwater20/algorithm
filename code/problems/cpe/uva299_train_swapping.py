"""
UVa 299 - Train Swapping
題目連結：https://onlinejudge.org/external/2/299.pdf
用到的演算法：泡沫排序（計算相鄰交換的次數）
網站教學：https://algorithm.sectools.tw/sorting/bubble-sort/

題目在問什麼（用我們自己的話）：
    一列車廂的編號是 1 到 L 的某種排列，每次只能把相鄰的兩節車廂對調。
    請算出最少要對調幾次，才能讓編號由小到大排好。

解題想法：
    「每次只能交換相鄰的兩個」正好就是泡沫排序在做的事，所以我們真的跑一次泡沫排序，
    一邊排、一邊數它交換了幾次。
    為什麼這個次數就是最少的呢？把「大的編號排在小的編號前面」的一對稱為一個逆序。
    交換相鄰的兩節車廂，只會改變這兩節之間的前後關係，所以每次最多只能消掉一個逆序；
    而泡沫排序只在相鄰兩節順序錯了的時候才交換，每一次都剛好消掉一個逆序，沒有浪費。
    所以泡沫排序的交換次數就等於逆序的總數，也就是最少的次數。

時間複雜度：每組資料 O(L²)。L 最多 50，一組最多只要比較 50 × 49 / 2 = 1225 次，一下子就完成了。
"""
import sys


def count_swaps(train):
    """用泡沫排序把車廂排好，回傳過程中交換相鄰車廂的次數。"""
    cars = list(train)  # 複製一份再排序，不去改動傳進來的資料
    n = len(cars)
    swaps = 0
    for i in range(n - 1):
        swapped = False
        # 每走完一趟，還沒排好的車廂裡編號最大的就會「浮」到最後面，所以下一趟可以少看一節
        for j in range(n - 1 - i):
            if cars[j] > cars[j + 1]:
                cars[j], cars[j + 1] = cars[j + 1], cars[j]
                swaps += 1
                swapped = True
        if not swapped:
            break  # 整趟都沒有交換，代表已經排好了，可以提早結束
    return swaps


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    cases = int(data[0])
    pos = 1
    out = []
    for _ in range(cases):
        length = int(data[pos])
        pos += 1
        # L = 0 時那一行可能是空的；因為我們是一個一個「詞」讀，空行自然會被跳過
        train = [int(x) for x in data[pos:pos + length]]
        pos += length
        out.append(f"Optimal train swapping takes {count_swaps(train)} swaps.")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
