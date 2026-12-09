"""
CPE / UVa 快速輸入輸出模板
相關教學：https://algorithm.sectools.tw/practice/templates/

什麼時候用：
    CPE 和 UVa 的測資常常有幾十萬個數字，一行一行呼叫 input() 很容易超時。
    比較穩的做法是：一口氣把整份標準輸入讀進來、切成一個個 token 再依序取用；
    答案也先收集在串列裡，最後只寫一次。幾乎每一題都可以從這個檔案開始改。

常見陷阱（細節寫在下面的註解裡）：
    1. 行尾多打的空白、Windows 的換行（CRLF）：切 token 不受影響，一行一行讀時要記得處理。
    2. 「每兩組之間空一行」和「每組後面都空一行」不一樣，最後一組後面多一個空行也可能被判錯。
    3. 輸入可能讀到 EOF 才結束，也可能用特殊值（例如 0）結束，先看清楚題目是哪一種。

複雜度（時間 / 空間，L 是輸入總長度，K 是輸出總長度）：
    Scanner / int_stream       O(L)    O(L)
    read_lines / split_blocks  O(L)    O(L)
    write_output               O(K)    O(K)

用法：sc = Scanner(); n = sc.next_int(); nums = sc.next_ints(n)
"""
import io
import sys
from typing import Iterator, List


# ------------------------------------------------------------
# 1. 一次讀完、切成 token：大部分的題目用這個就夠了
# ------------------------------------------------------------
class Scanner:
    """把整份輸入一次讀進來切成 token，再一個一個拿出來用。"""

    def __init__(self) -> None:
        # bytes.split() 不帶參數時，空白、Tab、換行（包含 \r）都算分隔，
        # 所以行尾空白、多餘的空行、Windows 換行都不會影響結果
        self.tokens = sys.stdin.buffer.read().split()
        self.pos = 0

    def has_next(self) -> bool:
        """還有沒有 token 可以讀；處理「讀到 EOF 為止」的題目時用它當迴圈條件。"""
        return self.pos < len(self.tokens)

    def next_str(self) -> str:
        self.pos += 1
        return self.tokens[self.pos - 1].decode()

    def next_int(self) -> int:
        self.pos += 1
        return int(self.tokens[self.pos - 1])   # int() 可以直接吃 bytes：int(b"-42") == -42

    def next_ints(self, k: int) -> List[int]:
        """一次讀 k 個整數。"""
        self.pos += k
        return [int(t) for t in self.tokens[self.pos - k:self.pos]]


def int_stream() -> Iterator[int]:
    """最精簡的版本：ints = int_stream() 之後，每次 next(ints) 就是下一個整數。"""
    # 讀到 EOF 時 next(ints, None) 會回傳 None，可以拿來判斷輸入結束
    return map(int, sys.stdin.buffer.read().split())


# ------------------------------------------------------------
# 2. 一行一行讀：空行有意義、或一整行是一筆資料的時候
# ------------------------------------------------------------
def read_lines() -> List[str]:
    """讀進所有行，並去掉每一行結尾的換行與空白。"""
    text = sys.stdin.buffer.read().decode()   # 有非 ASCII 字元時可改成 decode("latin-1")
    # splitlines() 同時認得 \n 和 \r\n；rstrip() 再去掉行尾空白，"abc \r" 才會變回 "abc"
    return [line.rstrip() for line in text.splitlines()]


def split_blocks(lines: List[str]) -> List[List[str]]:
    """用空行把所有行切成一組一組；連續好幾個空行也只算一次分隔。"""
    blocks, current = [], []
    for line in lines:
        if line.strip():
            current.append(line)
        elif current:               # 碰到空行，而且手上有資料：這一組結束了
            blocks.append(current)
            current = []
    if current:                     # 最後一組後面不一定有空行
        blocks.append(current)
    return blocks


# ------------------------------------------------------------
# 3. 輸出：先收集，最後只寫一次
# ------------------------------------------------------------
def write_output(answers: List[str], blank_line_between: bool = False) -> None:
    """一次寫出所有答案，最後一行也會換行。blank_line_between=True 代表「每兩組之間空一行」。"""
    if answers:
        # 用 "\n\n" 把各組接起來，空行只會出現在兩組「之間」，最後一組後面不會多一行；
        # 如果題目要的是「每一組後面都空一行」，改成每個答案自己先加上 "\n" 再接起來
        sep = "\n\n" if blank_line_between else "\n"
        sys.stdout.write(sep.join(answers) + "\n")


# ------------------------------------------------------------
# 4. main() 骨架：讀到 EOF 為止，每組先給 n，再給 n 個整數
# ------------------------------------------------------------
def solve(nums: List[int]) -> int:
    """題目的核心邏輯寫在這裡，和輸入輸出分開，比較好單獨測試。"""
    return sum(nums)


def main() -> None:
    # 只有用到遞迴時才需要；Python 預設大約 1000 層就會丟出 RecursionError
    # sys.setrecursionlimit(1 << 20)
    sc = Scanner()
    out = []
    case = 0
    while sc.has_next():            # 讀到 EOF 為止
        n = sc.next_int()
        if n == 0:                  # 有些題目用 0 代表結束；沒有的話，刪掉這兩行
            break
        case += 1
        out.append(f"Case {case}: {solve(sc.next_ints(n))}")
    write_output(out)


# ------------------------------------------------------------
# 自我測試：直接執行這個檔案就會跑；複製模板時不需要這一段
# ------------------------------------------------------------
import random


def _run(func, raw: bytes):
    """把 raw 假裝成標準輸入來執行 func，回傳 (func 的回傳值, 它寫到標準輸出的內容)。"""
    old_in, old_out = sys.stdin, sys.stdout
    sys.stdin = io.TextIOWrapper(io.BytesIO(raw))
    sys.stdout = io.StringIO()
    try:
        value = func()
        return value, sys.stdout.getvalue()
    finally:
        sys.stdin, sys.stdout = old_in, old_out


def _scan_all() -> List[int]:
    """用 Scanner 一直讀整數，讀到 EOF 為止。"""
    sc = Scanner()
    seen = []
    while sc.has_next():
        seen.append(sc.next_int())
    return seen


def _self_test() -> None:
    # main()：行尾空白、CRLF、多餘空行都不影響；讀到 0 就結束，後面的內容不會被讀
    assert _run(main, b"3 1 2 3  \r\n\r\n2\r\n-5 10\r\n0\r\n9 9\r\n")[1] == "Case 1: 6\nCase 2: 5\n"
    assert _run(main, b"1\n7")[1] == "Case 1: 7\n"        # 沒有 0，直接讀到 EOF
    assert _run(main, b"")[1] == ""                       # 完全沒有輸入
    assert _run(lambda: Scanner().next_str(), b"  hello \r\n")[0] == "hello"

    # read_lines / split_blocks：只有空白的行、連續好幾個空行
    lines = _run(read_lines, b"2\r\n\r\nab  \r\ncd\r\n \r\n\r\nef")[0]
    assert lines == ["2", "", "ab", "cd", "", "", "ef"]
    assert split_blocks(lines) == [["2"], ["ab", "cd"], ["ef"]]
    assert split_blocks(["", "", "x"]) == [["x"]] and split_blocks([]) == []

    # write_output：一般換行、每兩組之間空一行
    assert _run(lambda: write_output(["A", "B"]), b"")[1] == "A\nB\n"
    assert _run(lambda: write_output(["A\nA", "B"], True), b"")[1] == "A\nA\n\nB\n"
    assert _run(lambda: write_output([]), b"")[1] == ""

    # 隨機測試：用各種奇怪的空白把整數接起來，Scanner 和 int_stream 都要讀回同樣的數字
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
    print("全部測試通過 ✓")
