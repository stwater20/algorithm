# -*- coding: utf-8 -*-
"""
把 content/notebooks/ 裡的 percent 格式 .py 原始檔，轉成兩個版本的 Jupyter 筆記本：

  練習版（code/notebooks/）           標記為解答的程式碼會換成 ✏️ 提示，請讀者自己動手寫。
  解答版（code/notebooks/solutions/） 完整的程式碼，可以從頭執行到尾。

原始檔格式（和 VS Code、Jupytext 的 percent 格式相容）：

  # %% [markdown]        開始一個文字格子，每一行以 "# " 開頭
  # %%                   開始一個程式格子
  # %% site              開始一個程式格子，網站文章的「用 Python 寫寫看」會引用它
  # %% [include] 檔名     插入 content/notebooks/ 裡另一個檔案，當作一個程式格子

版本標記（程式與文字格子都適用，標記行本身不會出現在輸出裡）：

  ### BEGIN SOLUTION / ### END SOLUTION   只出現在解答版
  ### BEGIN EXERCISE / ### END EXERCISE   只出現在練習版

如果解答區塊後面沒有緊接著練習區塊，練習版會自動放上 ✏️ 提示與 NotImplementedError。
"""
from __future__ import annotations

import json
import pathlib
import re

REPO_BLOB = "https://github.com/stwater20/algorithm/blob/main/code/notebooks"

PLACEHOLDER = [
    "# ✏️ 在這裡寫下你的程式碼。寫好之後，執行下面的測試格子看看結果。",
    "raise NotImplementedError('還沒寫好也沒關係，慢慢來')",
]

INTRO = {
    "exercise": (
        "**這是練習版。** 看到 ✏️ 的地方，就是請你動手寫的程式碼；寫好之後，執行它下面的測試格子，就會知道對不對。\n"
        "\n"
        "- 從上到下，一格一格按 `Shift + Enter` 執行。\n"
        "- 每一格都可以自由修改、重新執行；弄亂了也沒關係，重新下載一份就好。\n"
        "- 卡住的時候，先回去看看網站上的動畫，再試一次。真的想不出來，也可以打開[解答版]({solution})對照看看。"
    ),
    "solution": (
        "**這是解答版。** 所有程式碼都已經完成，可以直接從頭執行到尾。\n"
        "\n"
        "建議先試著自己完成[練習版]({exercise})，再回來對照；就算寫法和這裡不一樣，只要測試都通過，就是很好的答案。"
    ),
}

MARK = re.compile(r"^(\s*)### (BEGIN|END) (SOLUTION|EXERCISE)\s*$")


def parse(path: pathlib.Path) -> list[dict]:
    """讀取 percent 格式的原始檔，回傳格子清單。"""
    cells: list[dict] = []
    current = None
    for raw in path.read_text("utf-8").splitlines():
        if raw.startswith("# %%"):
            header = raw[4:].strip()
            if header.startswith("[markdown]"):
                current = {"kind": "markdown", "lines": [], "tags": []}
            elif header.startswith("[include]"):
                name = header[len("[include]"):].strip()
                text = (path.parent / name).read_text("utf-8")
                cells.append({"kind": "code", "lines": text.splitlines(), "tags": []})
                current = None
                continue
            else:
                current = {"kind": "code", "lines": [], "tags": header.split()}
            cells.append(current)
            continue
        if current is None:
            continue
        if current["kind"] == "markdown":
            if raw.startswith("# "):
                raw = raw[2:]
            elif raw.strip() == "#":
                raw = ""
        current["lines"].append(raw)
    return cells


def _segments(lines: list[str]) -> list[dict]:
    segs = [{"kind": None, "indent": "", "lines": []}]
    for line in lines:
        m = MARK.match(line)
        if not m:
            segs[-1]["lines"].append(line)
            continue
        indent, which, kind = m.groups()
        if which == "BEGIN":
            segs.append({"kind": kind, "indent": indent, "lines": []})
        else:
            segs.append({"kind": None, "indent": "", "lines": []})
    return segs


def edition_lines(cell: dict, edition: str) -> list[str]:
    """依照版本（exercise 或 solution）取出這個格子該有的內容。"""
    segs = _segments(cell["lines"])
    out: list[str] = []
    for i, seg in enumerate(segs):
        if seg["kind"] is None:
            out += seg["lines"]
        elif seg["kind"] == "EXERCISE":
            if edition == "exercise":
                out += seg["lines"]
        else:  # SOLUTION
            if edition == "solution":
                out += seg["lines"]
                continue
            explicit = (
                i + 2 < len(segs)
                and segs[i + 1]["kind"] is None
                and not segs[i + 1]["lines"]
                and segs[i + 2]["kind"] == "EXERCISE"
            )
            if not explicit and cell["kind"] == "code":
                out += [seg["indent"] + p for p in PLACEHOLDER]
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def notebook(path: pathlib.Path, edition: str) -> dict:
    stem = path.stem
    cells = parse(path)
    links = {
        "exercise": f"{REPO_BLOB}/{stem}.ipynb",
        "solution": f"{REPO_BLOB}/solutions/{stem}.ipynb",
    }
    rendered: list[tuple[str, list[str]]] = []
    for idx, cell in enumerate(cells):
        lines = edition_lines(cell, edition)
        if lines:
            rendered.append((cell["kind"], lines))
        if idx == 0:  # 標題格子之後，放上「怎麼使用」的說明
            rendered.append(("markdown", INTRO[edition].format(**links).splitlines()))

    nb_cells = []
    for i, (kind, lines) in enumerate(rendered):
        source = [line + "\n" for line in lines[:-1]] + [lines[-1]]
        cid = f"{stem}-{edition[0]}{i:02d}"
        if kind == "markdown":
            nb_cells.append({"cell_type": "markdown", "id": cid, "metadata": {}, "source": source})
        else:
            nb_cells.append({
                "cell_type": "code",
                "execution_count": None,
                "id": cid,
                "metadata": {},
                "outputs": [],
                "source": source,
            })
    return {
        "cells": nb_cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def site_code(path: pathlib.Path) -> str:
    """取出標記為 site 的程式格子（解答版），給網站文章顯示。"""
    parts = []
    for cell in parse(path):
        if cell["kind"] == "code" and "site" in cell["tags"]:
            parts.append("\n".join(edition_lines(cell, "solution")))
    return "\n\n\n".join(parts)


def sources(src_dir: pathlib.Path) -> list[pathlib.Path]:
    return sorted(p for p in src_dir.glob("*.py") if not p.name.startswith("_"))


def dump(nb: dict) -> str:
    return json.dumps(nb, ensure_ascii=False, indent=1) + "\n"


def build_all(src_dir: pathlib.Path, out_dir: pathlib.Path) -> list[pathlib.Path]:
    written = []
    for path in sources(src_dir):
        for edition, folder in (("exercise", out_dir), ("solution", out_dir / "solutions")):
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / f"{path.stem}.ipynb"
            target.write_text(dump(notebook(path, edition)), "utf-8")
            written.append(target)
    return written
