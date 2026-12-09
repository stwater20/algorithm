"""測試共用的小工具：找到專案根目錄、在獨立的 Python 行程裡執行程式。"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CODE = ROOT / "code"
TIMEOUT = int(os.environ.get("ALGO_TEST_TIMEOUT", "180"))


def run_python(args, stdin: bytes | None = None, cwd: pathlib.Path | None = None) -> subprocess.CompletedProcess:
    """用目前這個 Python 執行一支程式，回傳結果（stdout／stderr 都是文字）。"""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run(
        [sys.executable, *map(str, args)],
        input=stdin,
        cwd=str(cwd or ROOT),
        env=env,
        capture_output=True,
        timeout=TIMEOUT,
    )
    proc.stdout = proc.stdout.decode("utf-8", "replace")
    proc.stderr = proc.stderr.decode("utf-8", "replace")
    return proc


def tail(text: str, lines: int = 25) -> str:
    """錯誤訊息太長時，只留最後幾行。"""
    return "\n".join(text.strip().splitlines()[-lines:])
