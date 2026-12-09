"""
UVa 10235 - Simply Emirp
題目連結：https://onlinejudge.org/external/102/10235.pdf
用到的演算法：埃拉托斯特尼篩法（先建好質數表，之後每次查詢 O(1)）
網站教學：https://algorithm.sectools.tw/topics/number-theory/

題目在問什麼（用我們自己的話）：
    每一行給你一個小於一百萬的正整數 N，請判斷它屬於哪一種：
    - 不是質數：印出「N is not prime.」
    - 是質數，而且把十進位的數字倒過來寫之後，得到一個「不一樣的」質數：印出「N is emirp.」
    - 其他的質數（倒過來不是質數，或倒過來還是自己，例如迴文質數）：印出「N is prime.」

解題想法：
    查詢的數字可能很多，每次都用試除法會重複做很多工作。不如一開始就用篩法，把 0 到 999999
    每一個數是不是質數全部算好：遇到還沒被劃掉的數 p 就是質數，把 p²、p² + p、p² + 2p……都劃掉。
    之後每次查詢只要看表。倒過來的數一樣小於一百萬（位數沒有變多），也可以直接查同一張表。
    倒過來寫時，結尾的 0 會變成開頭的 0 而消失，例如 1000 倒過來是 1；用字串反轉再轉回整數就會自動處理。

時間複雜度：建表 O(L log log L)，L = 10⁶；每次查詢 O(位數)。空間複雜度：O(L)
"""
import math
import sys

LIMIT = 1_000_000


def build_sieve(limit):
    """回傳 bytearray：is_prime[k] == 1 代表 k 是質數（0 ≤ k < limit）。"""
    is_prime = bytearray([1]) * limit
    is_prime[0] = is_prime[1] = 0
    for p in range(2, math.isqrt(limit - 1) + 1):
        if is_prime[p]:
            is_prime[p * p::p] = bytes(len(range(p * p, limit, p)))   # 從 p² 開始劃掉 p 的倍數
    return is_prime


def main():
    is_prime = build_sieve(LIMIT)
    out = []
    for token in sys.stdin.buffer.read().split():
        n = int(token)
        if not is_prime[n]:
            out.append(f"{n} is not prime.")
            continue
        rev = int(str(n)[::-1])
        if rev != n and is_prime[rev]:
            out.append(f"{n} is emirp.")
        else:
            out.append(f"{n} is prime.")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
