#!/usr/bin/env python3
"""
離線檢查所有互動圖解（assets/viz.js 與 assets/viz/*.js）。

    python3 tools/check_viz.py              # 檢查全部
    python3 tools/check_viz.py heap         # 只載入檔名含有 heap 的圖解檔

會依序尋找 Node.js、jsc（macOS 內建的 JavaScriptCore）來執行 tools/vizcheck.js。
"""
from __future__ import annotations

import pathlib
import shutil
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
JSC_PATHS = [
    "/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc",
    "/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc",
]


def engine() -> list[str] | None:
    node = shutil.which("node")
    if node:
        return [node]
    jsc = shutil.which("jsc") or next((p for p in JSC_PATHS if pathlib.Path(p).exists()), None)
    return [jsc] if jsc else None


def main(argv: list[str]) -> int:
    cmd = engine()
    if not cmd:
        print("找不到 Node.js 或 JavaScriptCore，略過圖解檢查。")
        return 0
    files = [ROOT / "assets" / "viz.js"]
    names = [a for a in argv if not a.startswith("--")]
    files += [p for p in sorted((ROOT / "assets" / "viz").glob("*.js")) if not names or any(a in p.name for a in names)]
    harness = str(ROOT / "tools" / "vizcheck.js")
    sep = [] if cmd[0].endswith("node") else ["--"]
    langs = [a[7:] for a in argv if a.startswith("--lang=")] or ["zh", "en", "ja"]
    proc = None
    bad = False
    for lang in langs:
        args = cmd + [harness] + sep + [f"--lang={lang}"] + [str(f) for f in files]
        run = subprocess.run(args, capture_output=True, text=True)
        if lang == langs[0]:
            proc = run
            print(run.stdout, end="")
        else:
            # 其他語言只列出有問題的圖解
            fails = [ln for ln in run.stdout.splitlines() if ln.startswith("FAIL") or ln.startswith("  ")]
            print(f"[{lang}] " + ("全部通過" if not fails and run.returncode == 0 else "\n".join(fails)))
        print(run.stderr, end="", file=sys.stderr)
        bad = bad or run.returncode != 0 or "FAIL" in run.stdout
    # 每一步亮起的行號，不能超過頁面上那段 Python 的行數
    panels = panel_lengths()
    for m in re.finditer(r"^ok\s+(\S+?)（.*?\[line (\d+)\]", proc.stdout, re.M):
        name, top = m.group(1), int(m.group(2))
        if name not in panels:
            continue
        where, n = panels[name]
        if top > n:
            print(f"FAIL {name}：frame 會亮第 {top} 行，可是 {where} 裡的程式碼只有 {n} 行")
            bad = True
    return 1 if bad else 0


def panel_lengths() -> dict[str, tuple[str, int]]:
    """各頁面裡每個圖解旁邊有幾行程式碼（同一個圖解出現在好幾頁時取最少的）。"""
    out: dict[str, tuple[str, int]] = {}
    for page in sorted((ROOT / "content" / "pages").glob("*.html")):
        text = page.read_text("utf-8")
        for fig in re.finditer(r'<figure class="viz[^"]*"[^>]*data-viz="([^"]+)"[^>]*>(.*?)</figure>', text, re.S):
            n = sum(len(re.findall(r"<li[\s>]", ol)) for ol in re.findall(r'<ol class="code[^"]*"[^>]*>(.*?)</ol>', fig.group(2), re.S))
            name = fig.group(1)
            if n == 0:
                continue  # 沒有程式碼的圖解（例如首頁的展示），不會亮任何一行
            if name not in out or n < out[name][1]:
                out[name] = (page.name, n)
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
