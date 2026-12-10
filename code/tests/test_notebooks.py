"""
Jupyter 筆記本的測試（不需要安裝 Jupyter）：

- 解答版（code/notebooks/solutions/*.ipynb）：把所有程式碼格子依序執行一次，
  不能出錯，輸出裡也不能出現 ✗、⚠️、「還沒有完成」、「還差一點點」。
- 練習版（code/notebooks/*.ipynb）：同樣要能從頭執行到尾不出錯
  （還沒寫的函式會由 check() 溫柔地提醒，不算錯誤）。
- 如果專案裡有筆記本的原始檔（content/notebooks/*.py），也確認產生出來的 .ipynb 是最新的。

只想測某幾本：ALGO_NOTEBOOKS=ch06,ch07 python3 code/tests/test_notebooks.py
只測某幾種語言：ALGO_LANGS=zh,en python3 code/tests/test_notebooks.py
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import tempfile
import unittest

from _helpers import CODE, ROOT, run_python, tail

NB_DIR = CODE / "notebooks"
SRC_DIR = ROOT / "content" / "notebooks"
# 三種語言：中文在 code/notebooks/，英文與日文在 code/notebooks/en/、code/notebooks/ja/
LANG_DIRS = {"zh": NB_DIR, "en": NB_DIR / "en", "ja": NB_DIR / "ja"}
SRC_DIRS = {"zh": SRC_DIR, "en": ROOT / "content" / "en" / "notebooks", "ja": ROOT / "content" / "ja" / "notebooks"}
BAD = {
    "zh": ("✗", "⚠️", "還沒有完成", "還差一點點"),
    "en": ("✗", "⚠️", "is not finished yet", "Almost there"),
    "ja": ("✗", "⚠️", "まだ完成していません", "あと少し"),
}
ONLY = [s for s in os.environ.get("ALGO_NOTEBOOKS", "").split(",") if s]
# 和 tools/build.py 一樣：ALGO_LANGS=zh,en 時只測這幾種語言（例如日文版還在翻譯時）
_LANGS = [s.strip() for s in os.environ.get("ALGO_LANGS", "").split(",") if s.strip()]
if _LANGS:
    LANG_DIRS = {k: v for k, v in LANG_DIRS.items() if k in _LANGS or k == "zh"}
    SRC_DIRS = {k: v for k, v in SRC_DIRS.items() if k in _LANGS or k == "zh"}


def selected(paths):
    return [p for p in paths if not ONLY or any(s in p.name for s in ONLY)]


def script_of(path: pathlib.Path) -> str:
    """把筆記本的程式碼格子接成一支程式；IPython 專用的 % 與 ! 開頭的行先註解掉。"""
    nb = json.loads(path.read_text("utf-8"))
    parts = []
    for k, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = cell["source"]
        code = "".join(src) if isinstance(src, list) else src
        code = "\n".join(("# " + ln) if ln.lstrip().startswith(("%", "!")) else ln for ln in code.splitlines())
        parts.append(f"# ---- 第 {k + 1} 格 ----\n{code}\n")
    return "\n".join(parts)


def run_notebook(path: pathlib.Path):
    with tempfile.TemporaryDirectory() as tmp:
        script = pathlib.Path(tmp) / f"{path.stem}.py"
        script.write_text(script_of(path), "utf-8")
        return run_python([script], cwd=pathlib.Path(tmp))


class NotebookTests(unittest.TestCase):
    def test_solutions_run_cleanly(self):
        paths = selected(sorted((NB_DIR / "solutions").glob("*.ipynb")))
        self.assertTrue(paths or ONLY, "找不到解答版筆記本")
        for lang, folder in LANG_DIRS.items():
            for path in selected(sorted((folder / "solutions").glob("*.ipynb"))):
                name = path.relative_to(NB_DIR).as_posix()
                with self.subTest(notebook=name):
                    proc = run_notebook(path)
                    self.assertEqual(proc.returncode, 0, f"{name}（解答版）執行失敗：\n{tail(proc.stderr)}")
                    bad = [ln for ln in proc.stdout.splitlines() if any(b in ln for b in BAD[lang])]
                    self.assertFalse(bad, f"{name}（解答版）有沒通過的檢查：\n" + "\n".join(bad[:8]))

    def test_exercises_run_without_crashing(self):
        for folder in LANG_DIRS.values():
            for path in selected(sorted(folder.glob("*.ipynb"))):
                name = path.relative_to(NB_DIR).as_posix()
                with self.subTest(notebook=name):
                    proc = run_notebook(path)
                    self.assertEqual(proc.returncode, 0, f"{name}（練習版）執行失敗：\n{tail(proc.stderr)}")

    @unittest.skipUnless(SRC_DIR.exists(), "沒有筆記本原始檔（content/notebooks/），略過")
    def test_generated_notebooks_are_up_to_date(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import notebook_builder

        sources = [(lang, src) for lang, d in SRC_DIRS.items() if d.is_dir() for src in selected(notebook_builder.sources(d))]
        for lang, src in sources:
            out_dir = LANG_DIRS[lang]
            for edition, out in (("exercise", out_dir / f"{src.stem}.ipynb"), ("solution", out_dir / "solutions" / f"{src.stem}.ipynb")):
                with self.subTest(notebook=out.relative_to(CODE).as_posix()):
                    self.assertTrue(out.exists(), f"還沒有產生 {out.name}，請執行 python3 tools/build.py")
                    want = notebook_builder.dump(notebook_builder.notebook(src, edition))
                    self.assertEqual(out.read_text("utf-8"), want, f"{out.name} 不是最新的，請執行 python3 tools/build.py")


if __name__ == "__main__":
    unittest.main(verbosity=2)
