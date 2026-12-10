"""
CPE / UVa 向けの高速入出力テンプレート
（CPE は台湾の大学生向けプログラミング能力検定で、問題は UVa Online Judge から出題されます。）
サイトの解説記事：https://algorithm.sectools.tw/ja/practice/templates/

どんなときに使うか：
    CPE や UVa のテストデータには数十万個の数が並ぶこともよくあり、1 行ずつ input() を呼んでいると
    すぐに時間切れになります。安全なのは、標準入力を丸ごと一度に読み込み、トークンに切り分けてから
    順番に取り出していくやり方です。答えもリストに集めておき、最後に 1 回だけ書き出します。
    ほとんどの問題は、このファイルを書き換えるところから始められます。

よくある落とし穴（詳しくは下のコメントに書いてあります）：
    1. 行末の余分な空白や Windows の改行（CRLF）：トークンに切り分けるなら影響しませんが、
       1 行ずつ読むときは自分で取り除く必要があります。
    2. 「2 組の間に空行を 1 行」と「各組のあとに空行を 1 行」は別物です。
       最後の組のあとに空行が 1 行多いだけで不正解になることもあります。
    3. 入力は EOF まで続くこともあれば、特別な値（たとえば 0）で終わることもあります。
       問題文がどちらなのか、先によく確かめましょう。

計算量（時間 / 空間。L は入力全体の長さ、K は出力全体の長さ）：
    Scanner / int_stream       O(L)    O(L)
    read_lines / split_blocks  O(L)    O(L)
    write_output               O(K)    O(K)

使い方：sc = Scanner(); n = sc.next_int(); nums = sc.next_ints(n)
"""
import io
import sys
from typing import Iterator, List


# ------------------------------------------------------------
# 1. 一度に読み込んでトークンに切り分ける：たいていの問題はこれで十分です
# ------------------------------------------------------------
class Scanner:
    """入力全体を一度に読み込んでトークンに切り分け、ひとつずつ取り出して使います。"""

    def __init__(self) -> None:
        # bytes.split() を引数なしで呼ぶと、空白・タブ・改行（\r も含む）がすべて区切りとして扱われます。
        # そのため、行末の空白、余分な空行、Windows の改行があっても結果は変わりません
        self.tokens = sys.stdin.buffer.read().split()
        self.pos = 0

    def has_next(self) -> bool:
        """まだ読めるトークンが残っているかどうか。「EOF まで読む」問題では、これをループの条件にします。"""
        return self.pos < len(self.tokens)

    def next_str(self) -> str:
        self.pos += 1
        return self.tokens[self.pos - 1].decode()

    def next_int(self) -> int:
        self.pos += 1
        return int(self.tokens[self.pos - 1])   # int() は bytes をそのまま受け取れます：int(b"-42") == -42

    def next_ints(self, k: int) -> List[int]:
        """整数を k 個まとめて読みます。"""
        self.pos += k
        return [int(t) for t in self.tokens[self.pos - k:self.pos]]


def int_stream() -> Iterator[int]:
    """いちばん簡潔な版です。ints = int_stream() としたあと、next(ints) を呼ぶたびに次の整数が得られます。"""
    # EOF まで読み終えると next(ints, None) は None を返すので、入力の終わりの判定に使えます
    return map(int, sys.stdin.buffer.read().split())


# ------------------------------------------------------------
# 2. 1 行ずつ読む：空行に意味があるときや、1 行がまるごと 1 件のデータのとき
# ------------------------------------------------------------
def read_lines() -> List[str]:
    """すべての行を読み込み、各行の末尾の改行と空白を取り除きます。"""
    text = sys.stdin.buffer.read().decode()   # ASCII 以外の文字があれば decode("latin-1") にしてもよいです
    # splitlines() は \n と \r\n の両方を認識します。さらに rstrip() で行末の空白も取るので、
    # "abc \r" もちゃんと "abc" に戻ります
    return [line.rstrip() for line in text.splitlines()]


def split_blocks(lines: List[str]) -> List[List[str]]:
    """空行を区切りにして、行をひとまとまりずつに分けます。空行が何行続いても、区切りは 1 回と数えます。"""
    blocks, current = [], []
    for line in lines:
        if line.strip():
            current.append(line)
        elif current:               # 空行に出会い、手元にデータがある：この組はここで終わりです
            blocks.append(current)
            current = []
    if current:                     # 最後の組のあとには空行がないこともあります
        blocks.append(current)
    return blocks


# ------------------------------------------------------------
# 3. 出力：先に集めておき、最後に 1 回だけ書き出す
# ------------------------------------------------------------
def write_output(answers: List[str], blank_line_between: bool = False) -> None:
    """すべての答えを一度に書き出します。最後の行にも改行がつきます。

    blank_line_between=True は「2 組の間に空行を 1 行」の意味です。
    """
    if answers:
        # "\n\n" で各組をつなげば、空行は組と組の「間」にだけ入り、最後の組のあとに余分な行はつきません。
        # 問題が「各組のあとに必ず空行を 1 行」なら、各答えの末尾に先に "\n" を足してからつなげてください
        sep = "\n\n" if blank_line_between else "\n"
        sys.stdout.write(sep.join(answers) + "\n")


# ------------------------------------------------------------
# 4. main() の骨組み：EOF まで読む。各組はまず n、続いて n 個の整数
# ------------------------------------------------------------
def solve(nums: List[int]) -> int:
    """問題の中心となる処理はここに書きます。入出力と分けておくと、単独でテストしやすくなります。"""
    return sum(nums)


def main() -> None:
    # 再帰を使うときだけ必要です。Python はデフォルトで約 1000 段の深さで RecursionError を出します
    # sys.setrecursionlimit(1 << 20)
    sc = Scanner()
    out = []
    case = 0
    while sc.has_next():            # EOF まで読みます
        n = sc.next_int()
        if n == 0:                  # 0 で終わりを表す問題もあります。そうでなければこの 2 行を消してください
            break
        case += 1
        out.append(f"Case {case}: {solve(sc.next_ints(n))}")
    write_output(out)


# ------------------------------------------------------------
# セルフテスト：このファイルを直接実行すると動きます。テンプレートをコピーするときは、この部分は不要です
# ------------------------------------------------------------
import random


def _run(func, raw: bytes):
    """raw を標準入力に見立てて func を実行し、(func の戻り値, 標準出力に書かれた内容) を返します。"""
    old_in, old_out = sys.stdin, sys.stdout
    sys.stdin = io.TextIOWrapper(io.BytesIO(raw))
    sys.stdout = io.StringIO()
    try:
        value = func()
        return value, sys.stdout.getvalue()
    finally:
        sys.stdin, sys.stdout = old_in, old_out


def _scan_all() -> List[int]:
    """Scanner で整数を EOF まで読み続けます。"""
    sc = Scanner()
    seen = []
    while sc.has_next():
        seen.append(sc.next_int())
    return seen


def _self_test() -> None:
    # main()：行末の空白、CRLF、余分な空行は影響しません。0 を読んだら終わり、その後ろは読まれません
    assert _run(main, b"3 1 2 3  \r\n\r\n2\r\n-5 10\r\n0\r\n9 9\r\n")[1] == "Case 1: 6\nCase 2: 5\n"
    assert _run(main, b"1\n7")[1] == "Case 1: 7\n"        # 0 がなく、そのまま EOF まで読む
    assert _run(main, b"")[1] == ""                       # 入力がまったくない
    assert _run(lambda: Scanner().next_str(), b"  hello \r\n")[0] == "hello"

    # read_lines / split_blocks：空白だけの行、何行も続く空行
    lines = _run(read_lines, b"2\r\n\r\nab  \r\ncd\r\n \r\n\r\nef")[0]
    assert lines == ["2", "", "ab", "cd", "", "", "ef"]
    assert split_blocks(lines) == [["2"], ["ab", "cd"], ["ef"]]
    assert split_blocks(["", "", "x"]) == [["x"]] and split_blocks([]) == []

    # write_output：ふつうの改行と、2 組の間に空行を 1 行
    assert _run(lambda: write_output(["A", "B"]), b"")[1] == "A\nB\n"
    assert _run(lambda: write_output(["A\nA", "B"], True), b"")[1] == "A\nA\n\nB\n"
    assert _run(lambda: write_output([]), b"")[1] == ""

    # ランダムテスト：変わった空白で整数をつなげても、Scanner と int_stream の両方で同じ数を読み戻せること
    rng = random.Random(2024)
    seps = [" ", "  ", "\t", "\n", "\r\n", " \r\n\r\n", "\n\n\n"]
    for _ in range(300):
        nums = [rng.randint(-10 ** 12, 10 ** 12) for _ in range(rng.randint(0, 30))]
        text = rng.choice(["", "\n", " "]) + "".join(str(x) + rng.choice(seps) for x in nums)
        raw = text.encode()
        assert _run(_scan_all, raw)[0] == nums, raw
        assert list(_run(int_stream, raw)[0]) == nums, raw


if __name__ == "__main__":
    _self_test()
    print("すべてのテストに合格しました ✓")
