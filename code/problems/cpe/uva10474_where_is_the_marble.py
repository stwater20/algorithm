"""
UVa 10474 - Where is the Marble?
題目連結：https://onlinejudge.org/external/104/10474.pdf
用到的演算法：先排序，再用二分搜尋找「第一個大於或等於 x 的位置」（lower_bound）
網站教學：https://algorithm.sectools.tw/searching/binary-search/

題目在問什麼（用我們自己的話）：
    每組資料有一些寫著數字的彈珠。把它們由小到大排好之後，對每個詢問的數字 x，
    回答 x 第一次出現在第幾個位置（從 1 開始數），或是告訴對方根本沒有 x。

解題想法：
    先把彈珠排序一次，之後每個詢問都用二分搜尋來找。
    我們要找的是「第一個大於或等於 x 的位置」：這個位置左邊的數都比 x 小，
    從這個位置開始的數都大於或等於 x，正好是二分搜尋最擅長找的「分界點」。
    找到之後看一眼那個位置：如果上面的數剛好是 x，它就是 x 第一次出現的地方；否則 x 根本不在裡面。
    就算 x 重複出現好幾次也不用擔心，因為我們找的一定是最左邊的那一個。

時間複雜度：排序 O(N log N)，每個詢問 O(log N)，每組資料總共 O((N + Q) log N)。
"""
import sys


def lower_bound(sorted_nums, target):
    """回傳第一個 >= target 的位置（從 0 開始數）；如果每個數都比 target 小，就回傳 len(sorted_nums)。"""
    lo, hi = 0, len(sorted_nums)  # 答案一定落在 lo 到 hi 之間（包含兩端）
    while lo < hi:
        mid = (lo + hi) // 2
        if sorted_nums[mid] < target:
            lo = mid + 1  # mid 和它左邊的數都太小了，答案只可能在 mid 的右邊
        else:
            hi = mid  # mid 可能就是答案，所以把它留在範圍裡，繼續往左邊找找看
    return lo


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    case_no = 0
    out = []
    while pos + 1 < len(data):
        n, q = int(data[pos]), int(data[pos + 1])
        pos += 2
        if n == 0 and q == 0:  # 讀到 0 0 代表輸入結束
            break
        marbles = sorted(int(x) for x in data[pos:pos + n])
        pos += n
        queries = [int(x) for x in data[pos:pos + q]]
        pos += q
        case_no += 1
        out.append(f"CASE# {case_no}:")
        for x in queries:
            p = lower_bound(marbles, x)
            if p < len(marbles) and marbles[p] == x:
                out.append(f"{x} found at {p + 1}")  # 題目的位置從 1 開始數，所以要加 1
            else:
                out.append(f"{x} not found")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
