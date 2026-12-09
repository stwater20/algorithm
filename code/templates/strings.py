"""
字串模板：KMP（前綴函式）、Z 函式、雙模數滾動雜湊、週期判斷
相關教學：https://algorithm.sectools.tw/topics/string-matching/

什麼時候用：
    在長字串裡找某個樣式（pattern）出現的「所有」位置、大量比較兩段子字串是否相同、
    或判斷字串是不是由某一小段重複組成。只要找第一個位置的話，內建的 text.find() 通常就夠快了。

複雜度（時間 / 空間，n 是字串長度，m 是 pattern 長度）：
    prefix_function           O(n)        O(n)
    kmp_search                O(n + m)    O(m)
    z_function / z_search     O(n + m)    O(n + m)
    RollingHash               O(n)        O(n)    建表之後，每次取子字串的雜湊值是 O(1)
    smallest_period           O(n)        O(n)

用法：kmp_search("abababa", "aba")   # [0, 2, 4]
"""
import random
from typing import List, Optional, Tuple


# ------------------------------------------------------------
# 1. KMP：前綴函式與搜尋
# ------------------------------------------------------------
def prefix_function(s: str) -> List[int]:
    """pi[i]：s[:i+1] 裡「既是前綴、也是後綴」的最長長度（不能是整段自己）。"""
    pi = [0] * len(s)
    for i in range(1, len(s)):
        k = pi[i - 1]               # 先試著把上一格的答案再延長一個字
        while k > 0 and s[i] != s[k]:
            k = pi[k - 1]           # 接不上：退到次長的候選，繼續試
        if s[i] == s[k]:
            k += 1
        pi[i] = k
    return pi


def kmp_search(text: str, pattern: str) -> List[int]:
    """pattern 在 text 裡所有出現位置的起點（可以互相重疊）。"""
    if not pattern:
        return list(range(len(text) + 1))   # 空字串在每個位置都「出現」
    pi = prefix_function(pattern)
    result = []
    k = 0                           # 目前已經對上 pattern 的前 k 個字
    for i, ch in enumerate(text):
        while k > 0 and ch != pattern[k]:
            k = pi[k - 1]           # 對不上時，text 不用倒退，只要把 k 退回去
        if ch == pattern[k]:
            k += 1
        if k == len(pattern):       # 整個 pattern 都對上了
            result.append(i - k + 1)
            k = pi[k - 1]           # 繼續找下一個
    return result


# ------------------------------------------------------------
# 2. Z 函式
# ------------------------------------------------------------
def z_function(s: str) -> List[int]:
    """z[i]：s[i:] 和 s 本身最長的共同前綴長度；z[0] 定義成 len(s)。"""
    n = len(s)
    z = [0] * n
    if n:
        z[0] = n
    left = right = 0                # s[left:right] 是目前右端最遠的「和開頭一樣」的區段
    for i in range(1, n):
        if i < right:
            z[i] = min(right - i, z[i - left])  # 這一段已經比對過，可以直接借用答案
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > right:
            left, right = i, i + z[i]
    return z


def z_search(text: str, pattern: str) -> List[int]:
    """對 pattern + text 算 Z 函式，z[i] >= m 的位置就是 pattern 的一次出現。"""
    m = len(pattern)
    if m == 0:
        return list(range(len(text) + 1))
    z = z_function(pattern + text)
    # i >= m 的位置都落在 text 裡；不需要在中間塞分隔字元，所以 text 裡有什麼字都沒關係
    return [i - m for i in range(m, len(z)) if z[i] >= m]


# ------------------------------------------------------------
# 3. 滾動雜湊（兩個模數）：O(1) 比較任意兩段子字串
# ------------------------------------------------------------
class RollingHash:
    """h[i] 是 s[:i] 的雜湊值。只比較「長度相同」的子字串；不同字串之間比較時，要用同一個 base。"""

    MOD1, MOD2 = 1_000_000_007, 998_244_353

    def __init__(self, s: str, base: Optional[int] = None) -> None:
        # 隨機的 base 讓別人很難故意造出會碰撞的測資
        self.base = base or random.randrange(10 ** 5, 10 ** 6)
        n = len(s)
        self.h1, self.h2 = [0] * (n + 1), [0] * (n + 1)
        self.p1, self.p2 = [1] * (n + 1), [1] * (n + 1)
        for i, ch in enumerate(s):
            c = ord(ch)
            self.h1[i + 1] = (self.h1[i] * self.base + c) % self.MOD1
            self.h2[i + 1] = (self.h2[i] * self.base + c) % self.MOD2
            self.p1[i + 1] = self.p1[i] * self.base % self.MOD1
            self.p2[i + 1] = self.p2[i] * self.base % self.MOD2

    def get(self, left: int, right: int) -> Tuple[int, int]:
        """s[left:right] 的雜湊值（一對整數）。"""
        # h[right] 裡多算了「h[left] 乘上 base 的 (right - left) 次方」，把它扣掉
        x1 = (self.h1[right] - self.h1[left] * self.p1[right - left]) % self.MOD1
        x2 = (self.h2[right] - self.h2[left] * self.p2[right - left]) % self.MOD2
        return x1, x2


# ------------------------------------------------------------
# 4. 週期：用前綴函式判斷字串是不是某一段重複組成
# ------------------------------------------------------------
def smallest_period(s: str) -> int:
    """最小週期 p：所有合法的 i 都滿足 s[i] == s[i + p]。例如 "abcabcab" 的最小週期是 3。"""
    # 最長的「相同前綴與後綴」長度是 k 的話，把字串往右挪 n - k 格，和自己剛好重疊對齊
    return len(s) - prefix_function(s)[-1] if s else 0


def is_repetition(s: str) -> bool:
    """s 能不能由某一段剛好重複兩次以上組成，例如 "abab" 可以、"aba" 不行。"""
    p = smallest_period(s)
    return 0 < p < len(s) and len(s) % p == 0


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
def _self_test() -> None:
    assert kmp_search("abababa", "aba") == z_search("abababa", "aba") == [0, 2, 4]
    assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
    assert z_function("aabxaab") == [7, 1, 0, 0, 3, 1, 0]
    assert smallest_period("abcabcab") == 3 and is_repetition("abab") and not is_repetition("aba")

    rng = random.Random(28)
    for _ in range(400):
        alphabet = rng.choice(["ab", "abc"])           # 字母少，比較容易出現重複和週期
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 25)))
        pat = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
        n = len(s)
        found = [i for i in range(n - len(pat) + 1) if s[i:i + len(pat)] == pat]
        assert kmp_search(s, pat) == z_search(s, pat) == found
        # 前綴函式、Z 函式：照定義暴力比對
        pi, z = prefix_function(s), z_function(s)
        for i in range(n):
            assert pi[i] == max(k for k in range(i + 1) if s[:k] == s[i + 1 - k:i + 1])
            assert z[i] == max(k for k in range(n - i + 1) if s[:k] == s[i:i + k])
        # 週期
        periods = [p for p in range(1, n + 1) if all(s[i] == s[i + p] for i in range(n - p))]
        assert smallest_period(s) == (periods[0] if s else 0)
        assert is_repetition(s) == any(s[:d] * (n // d) == s for d in range(1, n) if n % d == 0)
        # 滾動雜湊：長度相同的子字串，雜湊值相同 ⇔ 內容相同
        rh = RollingHash(s)
        for _ in range(20):
            length = rng.randint(0, n)
            i, j = rng.randint(0, n - length), rng.randint(0, n - length)
            same = s[i:i + length] == s[j:j + length]
            assert (rh.get(i, i + length) == rh.get(j, j + length)) == same
        # 迴文：正著讀的 s[i:j] 和反轉字串裡對應的那一段相同（兩個字串要用同一個 base）
        rev = RollingHash(s[::-1], base=rh.base)
        i, j = sorted(rng.sample(range(n + 1), 2)) if n else (0, 0)
        assert (rh.get(i, j) == rev.get(n - j, n - i)) == (s[i:j] == s[i:j][::-1])


if __name__ == "__main__":
    _self_test()
    print("全部測試通過 ✓")
