"""
UVa 455 - Periodic Strings
題目連結：https://onlinejudge.org/external/4/455.pdf
用到的演算法：KMP 的前綴函數 π（最長的相同前後綴決定最小週期）
網站教學：https://algorithm.sectools.tw/topics/string-matching/

題目在問什麼（用我們自己的話）：
    如果一個字串可以由長度 k 的一小段重複好幾次組成，就說 k 是它的週期，例如 "xyzxyz" 的週期可以是 3 或 6。
    每組資料給你一個不含空白、長度不超過 80 的字串，請印出它最小的週期。
    第一行是資料組數，每組資料前面有一個空白行；輸出時，相鄰兩組答案之間也要空一行。

解題想法：
    字串最長只有 80，直接試每個能整除長度的 k 也來得及；這裡示範一個更漂亮的方法。
    算出整個字串的前綴函數，最後一格 π[n − 1] = L 是「既是開頭、也是結尾」的最長長度。
    開頭的 L 個字等於結尾的 L 個字，等於說「把字串往右平移 n − L 格之後，重疊的部分完全一樣」，
    也就是 s[i] == s[i + (n − L)] 對每個 i 都成立：n − L 是一個「平移之後吻合」的距離，而且是最小的那個。
    如果 n − L 剛好整除 n，字串就是長度 n − L 的那一段重複 n / (n − L) 次，答案就是 n − L；
    如果不能整除，字串沒辦法由更短的一段完整地重複組成，答案只能是 n 自己。

時間複雜度：每組 O(n)；空間複雜度：O(n)
"""
import sys


def prefix_function(s):
    """pi[i]：s[:i + 1] 裡，既是開頭也是結尾（不含整段自己）的最長長度。"""
    pi = [0] * len(s)
    k = 0
    for i in range(1, len(s)):
        while k > 0 and s[i] != s[k]:
            k = pi[k - 1]
        if s[i] == s[k]:
            k += 1
        pi[i] = k
    return pi


def smallest_period(s):
    n = len(s)
    shift = n - prefix_function(s)[-1]      # 最小的「平移後吻合」距離
    return shift if n % shift == 0 else n


def main():
    data = sys.stdin.read().split()
    if not data:
        return
    cases = int(data[0])
    answers = [str(smallest_period(s)) for s in data[1:1 + cases]]
    # 相鄰兩組答案之間空一行（最後一組後面不用）
    sys.stdout.write("\n\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
