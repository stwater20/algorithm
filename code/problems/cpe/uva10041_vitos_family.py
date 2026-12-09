"""
UVa 10041 - Vito's Family
題目連結：https://onlinejudge.org/external/100/10041.pdf
用到的演算法：快速選擇（借用快速排序「選基準點、分成兩邊」的想法來找中位數）
網站教學：https://algorithm.sectools.tw/sorting/quick-sort/

題目在問什麼（用我們自己的話）：
    一條街上住著好幾戶親戚，每戶都有自己的門牌號碼。想在這條街上挑一個門牌住下來，
    讓「到每一戶的距離（門牌號碼相差多少）」加起來最小，請印出這個最小的總和。

解題想法：
    最好的位置就是門牌號碼的中位數。想像住處往右移一格：左邊的親戚每戶都變遠 1，
    右邊的親戚每戶都變近 1。只要右邊的人比較多，往右移就划算；走到左右人數一樣多的地方，
    往哪邊移都不會更好，這個平衡點正是中位數。
    找中位數最直覺的方法是排序後拿中間那個，這樣寫也完全正確。這裡示範另一個方法「快速選擇」：
    像快速排序一樣挑一個基準點，把數字分成比它小、和它一樣、比它大三堆，
    但我們只需要繼續處理中位數所在的那一堆，另外兩堆就不用再管了。

時間複雜度：快速選擇平均 O(r)，加總距離也是 O(r)，所以每組平均 O(r)。
    親戚少於 500 戶，就算直接排序也一樣很快。
"""
import random
import sys


def quick_select(values, k):
    """回傳 values 由小到大排好之後的第 k 個數字（k 從 0 開始數）。"""
    candidates = list(values)
    while True:
        # 隨機挑基準點，就不怕遇到刻意排好、讓固定挑法變慢的資料
        pivot = random.choice(candidates)
        smaller = [x for x in candidates if x < pivot]
        larger = [x for x in candidates if x > pivot]
        equal_count = len(candidates) - len(smaller) - len(larger)
        if k < len(smaller):
            candidates = smaller  # 要找的數在「比較小」的那一堆裡
        elif k < len(smaller) + equal_count:
            return pivot  # 要找的數就是基準點本身
        else:
            k -= len(smaller) + equal_count  # 跳過前兩堆，到「比較大」的那一堆裡繼續找
            candidates = larger


def min_total_distance(streets):
    """住在門牌號碼的中位數上，回傳到每一戶親戚的距離總和。"""
    if not streets:
        return 0
    # 個數是偶數時，中間兩個數之間的任何位置都一樣好，挑哪一個都可以
    median = quick_select(streets, len(streets) // 2)
    return sum(abs(s - median) for s in streets)


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    cases = int(data[0])
    pos = 1
    out = []
    for _ in range(cases):
        r = int(data[pos])
        pos += 1
        streets = [int(x) for x in data[pos:pos + r]]
        pos += r
        out.append(str(min_total_distance(streets)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
