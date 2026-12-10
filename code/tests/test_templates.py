"""每一份解題模板（code/templates/*.py）都附有自我測試：直接執行，應該看到「全部測試通過 ✓」。"""
from __future__ import annotations

import unittest

from _helpers import CODE, run_python, tail

# 中文版在 code/templates/，英文與日文版在 code/templates/en/、code/templates/ja/
TEMPLATES = sorted(p for d in ("", "en", "ja") for p in (CODE / "templates" / d).glob("*.py") if not p.name.startswith("_"))
PASSED = ("全部測試通過", "All tests passed", "すべてのテストに合格")


class TemplateTests(unittest.TestCase):
    def test_templates_exist(self):
        self.assertTrue(TEMPLATES, "找不到任何模板，code/templates/ 是不是空的？")

    def test_each_template_passes_its_self_test(self):
        for path in TEMPLATES:
            with self.subTest(template=path.relative_to(CODE / "templates").as_posix()):
                proc = run_python([path], cwd=path.parent)
                self.assertEqual(proc.returncode, 0, f"{path.name} 執行失敗：\n{tail(proc.stderr)}")
                self.assertTrue(any(m in proc.stdout for m in PASSED), f"{path.name} 沒有印出「全部測試通過」")


if __name__ == "__main__":
    unittest.main(verbosity=2)
