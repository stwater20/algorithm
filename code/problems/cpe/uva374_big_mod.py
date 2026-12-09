"""
UVa 374 - Big Mod
題目連結：https://onlinejudge.org/external/3/374.pdf
用到的演算法：反覆平方求冪（modular exponentiation by repeated squaring）
網站教學：https://algorithm.sectools.tw/topics/number-theory/

題目在問什麼（用我們自己的話）：
    每組資料給你三個整數 B、P、M，請算出 B 的 P 次方除以 M 的餘數。
    B 和 P 可以大到二十幾億，M 不超過四萬多。三個數字之間可能隔著空白行，讀到檔案結尾為止。

解題想法：
    P 有二十幾億，一個一個乘絕對來不及，而且 B 的 P 次方本身大到沒辦法寫下來。兩個關鍵：
    1. 每乘一次就取一次 mod M，數字就永遠不會超過 M²，不會失控。
    2. 把 P 寫成二進位，從最低位往最高位看：準備一個 base，依序是 B、B²、B⁴、B⁸……（每次把自己平方），
       遇到是 1 的位元，就把當時的 base 乘進答案。P 有幾個位元，就只要做大約兩倍那麼多次乘法，
       二十幾億也只有 31 個位元。
    小心兩個邊界：P = 0 時答案是 1 mod M；M = 1 時任何數除以 1 都餘 0，所以答案一開始要設成 1 % M。
    （Python 內建的 pow(B, P, M) 做的就是同一件事，這裡自己寫一次，順便看懂它。）

時間複雜度：每組 O(log P)；空間複雜度：O(1)
"""
import sys


def mod_pow(base, exp, mod):
    """回傳 base 的 exp 次方除以 mod 的餘數。"""
    result = 1 % mod          # mod = 1 時，答案一定是 0
    base %= mod
    while exp > 0:
        if exp & 1:           # 這一個位元是 1：把目前的 base 乘進答案
            result = result * base % mod
        base = base * base % mod
        exp >>= 1             # 換看下一個位元
    return result


def main():
    data = sys.stdin.buffer.read().split()
    out = []
    # 每三個數字一組；空白行在 split() 之後自然就消失了
    for k in range(0, len(data) - 2, 3):
        b, p, m = int(data[k]), int(data[k + 1]), int(data[k + 2])
        out.append(str(mod_pow(b, p, m)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
