"""
文字列のテンプレート：KMP（接頭辞関数）、Z 関数、2 つの法を使うローリングハッシュ、周期の判定
サイトの解説記事：https://algorithm.sectools.tw/ja/topics/string-matching/

どんなときに使うか：
    長い文字列の中から、あるパターン（pattern）が現れる「すべての」位置を探したいとき、2 つの部分文字列が
    同じかどうかを大量に比べたいとき、文字列が短い一部分のくり返しでできているかを判定したいとき。
    最初の位置だけでよいなら、組み込みの text.find() でたいてい十分速いです。

計算量（時間 / 空間。n は文字列の長さ、m はパターンの長さ）：
    prefix_function           O(n)        O(n)
    kmp_search                O(n + m)    O(m)
    z_function / z_search     O(n + m)    O(n + m)
    RollingHash               O(n)        O(n)    表を作ったあとは、部分文字列のハッシュ値を 1 回 O(1) で取れる
    smallest_period           O(n)        O(n)

使い方：kmp_search("abababa", "aba")   # [0, 2, 4]
"""
import random
from typing import List, Optional, Tuple


# ------------------------------------------------------------
# 1. KMP：接頭辞関数と検索
# ------------------------------------------------------------
def prefix_function(s: str) -> List[int]:
    """pi[i]：s[:i+1] の中で「接頭辞でもあり、接尾辞でもある」部分の最長の長さ（全体そのものは除く）。"""
    pi = [0] * len(s)
    for i in range(1, len(s)):
        k = pi[i - 1]               # まず、ひとつ前のマスの答えを 1 文字延ばせないか試します
        while k > 0 and s[i] != s[k]:
            k = pi[k - 1]           # つながらない：次に長い候補まで下がって、もう一度試します
        if s[i] == s[k]:
            k += 1
        pi[i] = k
    return pi


def kmp_search(text: str, pattern: str) -> List[int]:
    """text の中で pattern が現れるすべての位置（開始位置）を返します（重なっていてもかまいません）。"""
    if not pattern:
        return list(range(len(text) + 1))   # 空文字列はどの位置にも「現れる」とします
    pi = prefix_function(pattern)
    result = []
    k = 0                           # いま pattern の先頭 k 文字まで一致しています
    for i, ch in enumerate(text):
        while k > 0 and ch != pattern[k]:
            k = pi[k - 1]           # 一致しないとき、text は戻らなくてよく、k を戻すだけで済みます
        if ch == pattern[k]:
            k += 1
        if k == len(pattern):       # pattern 全体が一致しました
            result.append(i - k + 1)
            k = pi[k - 1]           # 続けて次を探します
    return result


# ------------------------------------------------------------
# 2. Z 関数
# ------------------------------------------------------------
def z_function(s: str) -> List[int]:
    """z[i]：s[i:] と s 自身の最長共通接頭辞の長さ。z[0] は len(s) と定めます。"""
    n = len(s)
    z = [0] * n
    if n:
        z[0] = n
    left = right = 0                # s[left:right]：「先頭と同じ」区間のうち、いま右端がいちばん遠いもの
    for i in range(1, n):
        if i < right:
            z[i] = min(right - i, z[i - left])  # この部分はすでに比べ終えているので、答えをそのまま借りられます
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > right:
            left, right = i, i + z[i]
    return z


def z_search(text: str, pattern: str) -> List[int]:
    """pattern + text に対して Z 関数を計算します。z[i] >= m となる位置が、pattern が 1 回現れた場所です。"""
    m = len(pattern)
    if m == 0:
        return list(range(len(text) + 1))
    z = z_function(pattern + text)
    # i >= m の位置はすべて text の中にあります。間に区切り文字をはさむ必要がないので、
    # text にどんな文字が入っていてもかまいません
    return [i - m for i in range(m, len(z)) if z[i] >= m]


# ------------------------------------------------------------
# 3. ローリングハッシュ（2 つの法）：任意の 2 つの部分文字列を O(1) で比べる
# ------------------------------------------------------------
class RollingHash:
    """h[i] は s[:i] のハッシュ値です。比べてよいのは「長さが同じ」部分文字列だけです。

    別の文字列どうしを比べるときは、同じ base を使ってください。
    """

    MOD1, MOD2 = 1_000_000_007, 998_244_353

    def __init__(self, s: str, base: Optional[int] = None) -> None:
        # base をランダムにしておけば、衝突するテストデータをわざと作られにくくなります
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
        """s[left:right] のハッシュ値（整数の組）を返します。"""
        # h[right] には「h[left] × base の (right - left) 乗」が余分に入っているので、それを引きます
        x1 = (self.h1[right] - self.h1[left] * self.p1[right - left]) % self.MOD1
        x2 = (self.h2[right] - self.h2[left] * self.p2[right - left]) % self.MOD2
        return x1, x2


# ------------------------------------------------------------
# 4. 周期：接頭辞関数を使って、文字列がある一部分のくり返しでできているかを判定する
# ------------------------------------------------------------
def smallest_period(s: str) -> int:
    """最小周期 p を返します。範囲内のすべての i について s[i] == s[i + p] が成り立ちます。

    たとえば "abcabcab" の最小周期は 3 です。
    """
    # 「接頭辞と接尾辞が一致する」最長の長さが k なら、文字列を右に n - k 文字ずらすと、
    # 自分自身とぴったり重なります
    return len(s) - prefix_function(s)[-1] if s else 0


def is_repetition(s: str) -> bool:
    """s が、ある一部分をちょうど 2 回以上くり返したものになっているかを返します。

    たとえば "abab" はなっていて、"aba" はなっていません。
    """
    p = smallest_period(s)
    return 0 < p < len(s) and len(s) % p == 0


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
def _self_test() -> None:
    assert kmp_search("abababa", "aba") == z_search("abababa", "aba") == [0, 2, 4]
    assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
    assert z_function("aabxaab") == [7, 1, 0, 0, 3, 1, 0]
    assert smallest_period("abcabcab") == 3 and is_repetition("abab") and not is_repetition("aba")

    rng = random.Random(28)
    for _ in range(400):
        alphabet = rng.choice(["ab", "abc"])           # 文字の種類が少ないと、くり返しや周期が出やすくなります
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 25)))
        pat = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
        n = len(s)
        found = [i for i in range(n - len(pat) + 1) if s[i:i + len(pat)] == pat]
        assert kmp_search(s, pat) == z_search(s, pat) == found
        # 接頭辞関数、Z 関数：定義どおりに総当たりで照らし合わせます
        pi, z = prefix_function(s), z_function(s)
        for i in range(n):
            assert pi[i] == max(k for k in range(i + 1) if s[:k] == s[i + 1 - k:i + 1])
            assert z[i] == max(k for k in range(n - i + 1) if s[:k] == s[i:i + k])
        # 周期
        periods = [p for p in range(1, n + 1) if all(s[i] == s[i + p] for i in range(n - p))]
        assert smallest_period(s) == (periods[0] if s else 0)
        assert is_repetition(s) == any(s[:d] * (n // d) == s for d in range(1, n) if n % d == 0)
        # ローリングハッシュ：長さが同じ部分文字列なら、ハッシュ値が同じ ⇔ 中身が同じ
        rh = RollingHash(s)
        for _ in range(20):
            length = rng.randint(0, n)
            i, j = rng.randint(0, n - length), rng.randint(0, n - length)
            same = s[i:i + length] == s[j:j + length]
            assert (rh.get(i, i + length) == rh.get(j, j + length)) == same
        # 回文：前から読んだ s[i:j] と、逆順の文字列の中で対応する部分が同じであること
        # （2 つの文字列で同じ base を使う必要があります）
        rev = RollingHash(s[::-1], base=rh.base)
        i, j = sorted(rng.sample(range(n + 1), 2)) if n else (0, 0)
        assert (rh.get(i, j) == rev.get(n - j, n - i)) == (s[i:j] == s[i:j][::-1])


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
