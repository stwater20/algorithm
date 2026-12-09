"""
題解的測試：

- LeetCode：每個檔案的下半部都有自己的測試，直接執行應該看到「全部測試通過 ✓」。
- CPE（UVa）：每一題在 tests/<檔名>/ 底下有我們自己出的測資（N.in、N.out），
  把 N.in 當作標準輸入餵給解法，輸出要和 N.out 一樣（忽略每行結尾的空白與最後的空行）。
"""
from __future__ import annotations

import unittest

from _helpers import CODE, run_python, tail

LEETCODE = sorted((CODE / "problems" / "leetcode").glob("[0-9]*.py"))
CPE_DIR = CODE / "problems" / "cpe"
CPE = sorted(p for p in CPE_DIR.glob("*.py") if not p.name.startswith("_"))


def normalize(text: str) -> list[str]:
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


class LeetCodeTests(unittest.TestCase):
    def test_each_solution_passes_its_tests(self):
        self.assertTrue(LEETCODE, "找不到任何 LeetCode 題解")
        for path in LEETCODE:
            with self.subTest(problem=path.name):
                proc = run_python([path], cwd=path.parent)
                self.assertEqual(proc.returncode, 0, f"{path.name} 執行失敗：\n{tail(proc.stderr)}")
                self.assertIn("全部測試通過", proc.stdout, f"{path.name} 沒有印出「全部測試通過」")


class CPETests(unittest.TestCase):
    def test_every_solution_has_test_data(self):
        for path in CPE:
            with self.subTest(problem=path.name):
                cases = list((CPE_DIR / "tests" / path.stem).glob("*.in"))
                self.assertTrue(cases, f"{path.name} 還沒有測資（tests/{path.stem}/1.in、1.out）")

    def test_outputs_match(self):
        self.assertTrue(CPE, "找不到任何 CPE 題解")
        for path in CPE:
            for case in sorted((CPE_DIR / "tests" / path.stem).glob("*.in")):
                with self.subTest(problem=path.name, case=case.name):
                    expected = case.with_suffix(".out").read_text("utf-8")
                    proc = run_python([path], stdin=case.read_bytes(), cwd=path.parent)
                    self.assertEqual(proc.returncode, 0, f"{path.name} < {case.name} 執行失敗：\n{tail(proc.stderr)}")
                    got, want = normalize(proc.stdout), normalize(expected)
                    if got != want:
                        first = next((k for k, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
                        self.fail(
                            f"{path.name} < {case.name} 的輸出不一樣（第 {first + 1} 行起）：\n"
                            f"  期望：{want[first:first + 3]}\n  得到：{got[first:first + 3]}"
                        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
