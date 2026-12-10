"""
Fast input/output template for CPE and UVa
(CPE is Taiwan's Collegiate Programming Examination; its problems come from the UVa Online Judge.)
Lesson: https://algorithm.sectools.tw/en/practice/templates/

When to use this:
    CPE and UVa test data often has hundreds of thousands of numbers, and calling input() once per line
    can easily run out of time. A safer approach: read all of standard input in one go, split it into
    tokens, and take them one at a time. Collect your answers in a list too, and write them out once
    at the end. You can start almost any problem from this file.

Common traps (details are in the comments below):
    1. Extra spaces at the end of a line, or Windows line endings (CRLF): splitting into tokens ignores
       them, but you need to handle them when you read line by line.
    2. "A blank line between cases" is not the same as "a blank line after every case."
       One extra blank line after the last case can be judged wrong.
    3. Input may run until EOF (end of file), or it may end with a special value such as 0.
       Check which one your problem uses first.

Complexity (time / space; L is the total input length, K is the total output length):
    Scanner / int_stream       O(L)    O(L)
    read_lines / split_blocks  O(L)    O(L)
    write_output               O(K)    O(K)

Usage: sc = Scanner(); n = sc.next_int(); nums = sc.next_ints(n)
"""
import io
import sys
from typing import Iterator, List


# ------------------------------------------------------------
# 1. Read everything at once and split into tokens: enough for most problems
# ------------------------------------------------------------
class Scanner:
    """Reads the whole input at once, splits it into tokens, and hands them out one by one."""

    def __init__(self) -> None:
        # With no arguments, bytes.split() treats spaces, tabs and newlines (including \r) as separators,
        # so trailing spaces, extra blank lines and Windows line endings don't change the result
        self.tokens = sys.stdin.buffer.read().split()
        self.pos = 0

    def has_next(self) -> bool:
        """Are there tokens left? Use this as your loop condition when the input runs until EOF."""
        return self.pos < len(self.tokens)

    def next_str(self) -> str:
        self.pos += 1
        return self.tokens[self.pos - 1].decode()

    def next_int(self) -> int:
        self.pos += 1
        return int(self.tokens[self.pos - 1])   # int() accepts bytes directly: int(b"-42") == -42

    def next_ints(self, k: int) -> List[int]:
        """Read k integers at once."""
        self.pos += k
        return [int(t) for t in self.tokens[self.pos - k:self.pos]]


def int_stream() -> Iterator[int]:
    """The leanest version: after ints = int_stream(), each next(ints) gives you the next integer."""
    # At EOF, next(ints, None) returns None, which you can use to detect the end of the input
    return map(int, sys.stdin.buffer.read().split())


# ------------------------------------------------------------
# 2. Line-by-line reading: when blank lines matter, or each whole line is one record
# ------------------------------------------------------------
def read_lines() -> List[str]:
    """Read every line and strip the newline and trailing spaces from each one."""
    text = sys.stdin.buffer.read().decode()   # for non-ASCII input, you can switch to decode("latin-1")
    # splitlines() understands both \n and \r\n; rstrip() also strips trailing spaces: "abc \r" -> "abc"
    return [line.rstrip() for line in text.splitlines()]


def split_blocks(lines: List[str]) -> List[List[str]]:
    """Split the lines into groups at blank lines. Several blank lines in a row count as one break."""
    blocks, current = [], []
    for line in lines:
        if line.strip():
            current.append(line)
        elif current:               # a blank line while we're holding data: this group is done
            blocks.append(current)
            current = []
    if current:                     # the last group may not be followed by a blank line
        blocks.append(current)
    return blocks


# ------------------------------------------------------------
# 3. Output: collect first, write once at the end
# ------------------------------------------------------------
def write_output(answers: List[str], blank_line_between: bool = False) -> None:
    """Write all answers at once; the last line ends with a newline too.

    blank_line_between=True means "a blank line between cases."
    """
    if answers:
        # Joining the cases with "\n\n" puts blank lines only *between* cases, never after the last one.
        # If the problem wants "a blank line after every case," add "\n" to each answer, then join
        sep = "\n\n" if blank_line_between else "\n"
        sys.stdout.write(sep.join(answers) + "\n")


# ------------------------------------------------------------
# 4. A main() skeleton: read until EOF; each case gives n, then n integers
# ------------------------------------------------------------
def solve(nums: List[int]) -> int:
    """Put the core logic of the problem here.

    Keeping it apart from input and output makes it easy to test on its own.
    """
    return sum(nums)


def main() -> None:
    # Only needed with recursion: by default, Python raises RecursionError around 1000 levels deep
    # sys.setrecursionlimit(1 << 20)
    sc = Scanner()
    out = []
    case = 0
    while sc.has_next():            # read until EOF
        n = sc.next_int()
        if n == 0:                  # some problems end with 0; if yours doesn't, delete these two lines
            break
        case += 1
        out.append(f"Case {case}: {solve(sc.next_ints(n))}")
    write_output(out)


# ------------------------------------------------------------
# Self-test: runs when you execute this file directly. You don't need it when you copy the template
# ------------------------------------------------------------
import random


def _run(func, raw: bytes):
    """Run func with raw pretending to be standard input.

    Returns (func's return value, what it wrote to standard output).
    """
    old_in, old_out = sys.stdin, sys.stdout
    sys.stdin = io.TextIOWrapper(io.BytesIO(raw))
    sys.stdout = io.StringIO()
    try:
        value = func()
        return value, sys.stdout.getvalue()
    finally:
        sys.stdin, sys.stdout = old_in, old_out


def _scan_all() -> List[int]:
    """Keep reading integers with Scanner until EOF."""
    sc = Scanner()
    seen = []
    while sc.has_next():
        seen.append(sc.next_int())
    return seen


def _self_test() -> None:
    # main(): trailing spaces, CRLF and extra blank lines are harmless; it stops at 0 and reads no further
    assert _run(main, b"3 1 2 3  \r\n\r\n2\r\n-5 10\r\n0\r\n9 9\r\n")[1] == "Case 1: 6\nCase 2: 5\n"
    assert _run(main, b"1\n7")[1] == "Case 1: 7\n"        # no 0, so it reads straight to EOF
    assert _run(main, b"")[1] == ""                       # no input at all
    assert _run(lambda: Scanner().next_str(), b"  hello \r\n")[0] == "hello"

    # read_lines / split_blocks: lines with only spaces, several blank lines in a row
    lines = _run(read_lines, b"2\r\n\r\nab  \r\ncd\r\n \r\n\r\nef")[0]
    assert lines == ["2", "", "ab", "cd", "", "", "ef"]
    assert split_blocks(lines) == [["2"], ["ab", "cd"], ["ef"]]
    assert split_blocks(["", "", "x"]) == [["x"]] and split_blocks([]) == []

    # write_output: plain newlines, and a blank line between cases
    assert _run(lambda: write_output(["A", "B"]), b"")[1] == "A\nB\n"
    assert _run(lambda: write_output(["A\nA", "B"], True), b"")[1] == "A\nA\n\nB\n"
    assert _run(lambda: write_output([]), b"")[1] == ""

    # Random tests: join integers with all sorts of odd whitespace;
    # Scanner and int_stream must both read back the same numbers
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
    print("All tests passed ✓")
