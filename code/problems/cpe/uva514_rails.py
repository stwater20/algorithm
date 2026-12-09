"""
UVa 514 - Rails
題目連結：https://onlinejudge.org/external/5/514.pdf
用到的演算法：堆疊（stack）模擬
網站教學：https://algorithm.sectools.tw/data-structures/elementary/

題目在問什麼（用我們自己的話）：
    一列火車的車廂依照 1, 2, …, N 的順序，從 A 方向開進一個轉運站，再開往 B 方向。
    轉運站只有一個出入口，車廂進站之後，只能讓「最後進來的那一節」先離開（像一疊盤子）。
    車廂進站之後就不能再回到 A 方向，開往 B 之後也不能再回來。
    每次給你一個 B 方向想要的出站順序，問能不能做到。
    輸入有好幾組：每組先給 N，接著好幾行，每行是一種想要的順序；一行只有 0 代表這一組結束；
    N 是 0 代表整個輸入結束。每一行順序輸出 Yes 或 No，每一組結束後多印一個空行。

解題想法：
    轉運站就是一個堆疊。依序看想要的每一節車廂 want：
    - 如果 want 還沒進站，就把下一節、再下一節……一路推進站，直到 want 進站為止；
    - 這時候 want 必須剛好在最上面，才能讓它開出去；如果最上面是別的車廂，want 就被壓住了，做不到。
    為什麼「能推就推、需要時才推」不會錯過任何做法？因為比 want 早編號的車廂一定要先進站，
    而比 want 晚編號的車廂現在推進去只會把 want 壓住，沒有任何好處。所以這樣模擬一次就能判斷。

時間複雜度：每一行 O(N)，每節車廂最多進站、出站各一次。
"""
import sys


def can_arrange(order):
    """order 是 1..N 的一種排列，回傳能不能用轉運站（堆疊）排出這個出站順序。"""
    station = []           # 轉運站裡的車廂，最後一個是最靠近出入口的
    nxt = 1                # A 方向下一節還沒進站的車廂
    for want in order:
        while nxt <= want:                  # want 還沒進站：把它之前的車廂都推進去
            station.append(nxt)
            nxt += 1
        if not station or station[-1] != want:
            return False                    # want 被別的車廂壓住了
        station.pop()                       # want 開往 B 方向
    return True


def main():
    data = sys.stdin.read().split()
    pos = 0
    out = []
    while pos < len(data):
        n = int(data[pos])
        pos += 1
        if n == 0:                          # 整個輸入結束
            break
        while pos < len(data):
            first = int(data[pos])
            if first == 0:                  # 這一組結束
                pos += 1
                break
            order = [int(x) for x in data[pos:pos + n]]
            pos += n
            out.append("Yes" if can_arrange(order) else "No")
        out.append("")                      # 每一組後面空一行
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
