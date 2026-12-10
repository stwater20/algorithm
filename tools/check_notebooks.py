#!/usr/bin/env python3
"""
執行筆記本的練習版與解答版，確認它們在自己電腦上「全部執行」不會出錯。

    python3 tools/check_notebooks.py                 # 檢查全部
    python3 tools/check_notebooks.py ch06 heap       # 只檢查檔名含有 ch06 或 heap 的筆記本

規則：
- 解答版：每一格都要能執行，而且輸出裡不能出現 ✗、⚠️、「還沒有完成」、「還差一點點」。
- 練習版：每一格都要能執行（還沒寫的函式由 check() 溫柔地提醒，其他格子要自己接住 NotImplementedError）。

每本筆記本在獨立的 Python 行程裡執行（MPLBACKEND=Agg，不會跳出圖表視窗），預設逾時 180 秒。
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import notebook_builder  # noqa: E402
from i18n import NOTEBOOK, lang_of_path  # noqa: E402

SRC = ROOT / "content" / "notebooks"
SRCS = {"zh": SRC, "en": ROOT / "content" / "en" / "notebooks", "ja": ROOT / "content" / "ja" / "notebooks"}
BAD_SOLUTION = NOTEBOOK["zh"]["bad"]
TIMEOUT = 180


def script_for(path: pathlib.Path, edition: str) -> str:
    nb = notebook_builder.notebook(path, edition)
    chunks = []
    for k, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = cell["source"]
        code = "".join(src) if isinstance(src, list) else src
        chunks.append(f"# ---- 第 {k + 1} 格 ----\nprint('\\x00cell {k + 1}', flush=True)\n{code}\n")
    return "\n".join(chunks)


def run(path: pathlib.Path, edition: str) -> tuple[bool, str]:
    code = script_for(path, edition)
    with tempfile.TemporaryDirectory() as tmp:
        f = pathlib.Path(tmp) / f"{path.stem}-{edition}.py"
        f.write_text(code, "utf-8")
        env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8")
        try:
            proc = subprocess.run([sys.executable, str(f)], capture_output=True, text=True, timeout=TIMEOUT, cwd=tmp, env=env)
        except subprocess.TimeoutExpired:
            return False, f"超過 {TIMEOUT} 秒還沒執行完"
    out = proc.stdout.replace("\x00", "")
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.strip().splitlines()[-12:])
        last = [ln for ln in out.splitlines() if ln.startswith("cell ")][-1:] or ["?"]
        return False, f"在 {last[0]} 發生錯誤：\n{tail}"
    if edition == "solution":
        bad = [ln for ln in out.splitlines() if any(b in ln for b in NOTEBOOK[lang_of_path(path)]["bad"])]
        if bad:
            return False, "解答版的輸出出現了失敗訊息：\n" + "\n".join(bad[:8])
    return True, out


def main(argv: list[str]) -> int:
    # --lang=en 只檢查英文版；預設檢查所有語言。其他參數是檔名的一部分（例如 ch06）。
    langs = [a[7:] for a in argv if a.startswith("--lang=")] or list(SRCS)
    names = [a for a in argv if not a.startswith("--")]
    paths = [p for lang in langs if SRCS[lang].is_dir() for p in notebook_builder.sources(SRCS[lang])
             if not names or any(a in p.stem for a in names)]
    if not paths:
        print("沒有符合的筆記本")
        return 1
    failed = 0
    for path in paths:
        for edition in ("solution", "exercise"):
            ok, info = run(path, edition)
            mark = "ok  " if ok else "FAIL"
            lang = lang_of_path(path)
            tag = "" if lang == "zh" else f"[{lang}] "
            print(f"{mark} {tag}{path.stem}（{'解答版' if edition == 'solution' else '練習版'}）")
            if not ok:
                failed += 1
                print("     " + info.replace("\n", "\n     "))
            elif edition == "exercise" and NOTEBOOK[lang]["todo"] not in info:
                print("     （提醒）練習版裡沒有任何 check() 提示「還沒有完成」，確定有留練習給讀者嗎？")
    print(f"{len(paths)} 本筆記本，{failed} 個版本失敗")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
