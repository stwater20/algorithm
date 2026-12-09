"""
UVa 674 - Coin Change
題目連結：https://onlinejudge.org/external/6/674.pdf
用到的演算法：動態規劃（數組合數：一種一種面額加進來，避免把同一組硬幣的不同順序重複計算）
網站教學：https://algorithm.sectools.tw/techniques/dynamic-programming/

題目在問什麼（用我們自己的話）：
    有 1、5、10、25、50 分五種硬幣，每種都可以用很多枚。輸入有很多行，每行一個金額（最多 7489 分），
    請輸出「剛好湊出這個金額」一共有幾種不同的組合。組合只看每種硬幣各用了幾枚，不看放進去的先後順序。

解題想法：
    ways[a] 表示湊出金額 a 有幾種組合，ways[0] = 1（什麼都不放，也是一種）。
    關鍵是「外層跑面額、內層跑金額」：先只用 1 分硬幣把整張表填好，再把 5 分加進來、再把 10 分加進來……
    加入面額 c 的時候，ways[a] += ways[a - c]，意思是「至少用了一枚 c」的組合數，等於「湊出 a - c、而且只用目前允許的面額」的組合數。
    因為每一種面額只在自己那一輪被加進來，同一組硬幣不會因為順序不同而被算好幾次。
    如果把兩層迴圈反過來（外層金額、內層面額），算出來的會是「有順序的排列數」，例如 1 + 5 和 5 + 1 會被當成兩種，答案就錯了。
    金額最多 7489，所以先把整張表一次算好，之後每一行輸入只要查表就好。

時間複雜度：O(面額種類數 × 最大金額)，只算一次；每筆輸入 O(1) 查表。
"""
import sys

COINS = [1, 5, 10, 25, 50]
LIMIT = 7489


def build_table(limit):
    ways = [1] + [0] * limit                # ways[0] = 1：什麼都不放也是一種
    for c in COINS:                         # 一種一種面額加進來
        for a in range(c, limit + 1):
            ways[a] += ways[a - c]          # 至少用一枚 c 的組合數 = 湊出 a - c 的組合數
    return ways


def main():
    ways = build_table(LIMIT)
    out = []
    for token in sys.stdin.read().split():
        out.append(str(ways[int(token)]))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
