"""
LeetCode 43. Multiply Strings
題目連結：https://leetcode.com/problems/multiply-strings/
用到的演算法：直式乘法（把數字看成係數，做多項式乘法再進位）；超長輸入時可改用 FFT
網站教學：https://algorithm.sectools.tw/topics/fft/

題目在問什麼（用我們自己的話）：
    給你兩個用字串寫成的非負整數，請算出它們的乘積，一樣用字串回傳。
    不能偷懶直接把整個字串轉成整數再相乘，要自己一位一位處理。

解題想法：
    一個十進位整數，就是把 x = 10 代進一個多項式：例如 352 = 2 + 5·10 + 3·10²。
    所以兩個整數相乘，等於先把兩個「係數 list」做多項式乘法，最後再處理進位。
    我們把字串反過來，讓個位數放在索引 0：第 i 位乘上第 j 位，結果就累加到第 i + j 格。
    全部乘完之後，從低位往高位，把每一格超過 9 的部分進位到下一格，最後去掉前導 0。
    這就是小學的直式乘法，只是把「每一列對齊、往左移」換成了「加到第 i + j 格」。

    如果兩個數字長到幾十萬位，O(mn) 的直式乘法就太慢了。這時可以用快速傅立葉轉換（FFT）：
    把兩個係數 list 轉成點值、一對一對相乘、再轉回係數，只要 O(n log n)，最後一樣做進位。
    這一題的長度不大，直式乘法寫起來最穩、也沒有浮點誤差的煩惱，所以這裡用它；
    FFT 的版本請看網站的第 30 章和它的 Jupyter 筆記本。

時間複雜度：O(mn)，m、n 是兩個字串的長度；空間複雜度：O(m + n)（存放每一位的結果）
"""
import random


class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        if num1 == "0" or num2 == "0":
            return "0"                          # 任何數乘 0 都是 0，先處理掉，最後就不會留下一串 0

        a = [ord(ch) - 48 for ch in reversed(num1)]     # 個位數放在最前面
        b = [ord(ch) - 48 for ch in reversed(num2)]
        cells = [0] * (len(a) + len(b))         # m 位 × n 位，乘積最多 m + n 位

        # 1. 兩兩相乘，第 i 位 × 第 j 位累加到第 i + j 格（先不進位）
        for i, x in enumerate(a):
            if x == 0:
                continue                        # 這一位是 0，整列都不用算
            for j, y in enumerate(b):
                cells[i + j] += x * y

        # 2. 從低位往高位進位，每一格最後只留下 0～9
        carry = 0
        for k in range(len(cells)):
            total = cells[k] + carry
            cells[k] = total % 10
            carry = total // 10
        # m + n 格一定裝得下，所以這裡 carry 一定是 0

        # 3. 去掉最高位多出來的 0，再反過來接成字串
        while len(cells) > 1 and cells[-1] == 0:
            cells.pop()
        return "".join(chr(48 + d) for d in reversed(cells))


# ------------------------------------------------------------
# 以下只是在自己電腦上測試用的程式碼，提交到 LeetCode 時不需要複製。
# ------------------------------------------------------------
def _brute_force(num1: str, num2: str) -> str:
    """對照用：Python 的整數沒有位數上限，可以直接相乘。"""
    return str(int(num1) * int(num2))


def _random_number(rng: random.Random, max_len: int) -> str:
    length = rng.randint(1, max_len)
    if length == 1:
        return str(rng.randint(0, 9))
    return str(rng.randint(1, 9)) + "".join(str(rng.randint(0, 9)) for _ in range(length - 1))


def _tests():
    sol = Solution()

    # 1. 手挑的邊界情況
    assert sol.multiply("0", "0") == "0"
    assert sol.multiply("0", "4096") == "0"                 # 有一邊是 0
    assert sol.multiply("5813", "0") == "0"
    assert sol.multiply("1", "7") == "7"                    # 乘 1
    assert sol.multiply("6", "7") == "42"                   # 一位數，會進位
    assert sol.multiply("25", "4") == "100"                 # 進位一路推到最高位
    assert sol.multiply("99", "99") == "9801"
    assert sol.multiply("305", "20") == "6100"              # 中間和尾巴都有 0
    assert sol.multiply("1000", "1000") == "1000000"
    assert sol.multiply("9" * 30, "9" * 30) == "9" * 29 + "8" + "0" * 29 + "1"

    # 2. 隨機測試：和 Python 內建的大整數比對
    rng = random.Random(43)
    for _ in range(500):
        x, y = _random_number(rng, 40), _random_number(rng, 40)
        assert sol.multiply(x, y) == _brute_force(x, y), (x, y)

    # 3. 比較長的輸入（一兩百位），確認速度和正確性都沒問題
    for _ in range(20):
        x, y = _random_number(rng, 200), _random_number(rng, 200)
        assert sol.multiply(x, y) == _brute_force(x, y), (x, y)

    print("全部測試通過 ✓")


if __name__ == "__main__":
    _tests()
