#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「演算法，慢慢來」靜態網站產生器（只用 Python 標準函式庫）

    python3 tools/build.py            # 產生筆記本、所有頁面、sitemap、搜尋索引
    python3 tools/build.py --check    # 只檢查，不寫入任何檔案（適合寫作時反覆執行）

每一頁是 content/pages/ 裡的一個 HTML 內文片段，檔案開頭用 HTML 註解放一段 JSON 設定
（front matter）。全書的部與章列在下方的 PARTS、CHAPTERS。寫作規範請看 content/GUIDE.md。
"""
from __future__ import annotations

import builtins
import datetime
import html
import io
import json
import keyword
import os
import re
import subprocess
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
PAGES_DIR = CONTENT / "pages"
NB_SRC = CONTENT / "notebooks"
NB_OUT = ROOT / "code" / "notebooks"
PROBLEMS = ROOT / "code" / "problems"
TEMPLATES = ROOT / "code" / "templates"
VIZ_DIR = ROOT / "assets" / "viz"

sys.path.insert(0, str(ROOT / "tools"))
import notebook_builder  # noqa: E402
from i18n import JA_TITLES, LANGS, UI  # noqa: E402
from i18n import PARTS as PART_TEXT  # noqa: E402
from i18n import PATHS as PATH_TEXT  # noqa: E402

SITE_NAME = "演算法，慢慢來"
SITE_SUB = "CLRS 全書溫柔導讀"
SITE_TAGLINE = "用互動圖解、Python 筆記本與解題模板，一章一章讀懂《演算法導論》"
SITE_URL = "https://algorithm.sectools.tw/"
BASE_PATH = "/"
REPO = "stwater20/algorithm"
REPO_URL = f"https://github.com/{REPO}"
BLOB = f"{REPO_URL}/blob/main/"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"
SECTOOLS = "https://sectools.tw/"
LANG = "zh-Hant-TW"
TODAY = datetime.date.today().isoformat()

# --------------------------------------------------------------------------
# 語言：繁體中文在網站根目錄，英文在 en/，日文在 ja/（介面文字在 tools/i18n.py）
# --------------------------------------------------------------------------
LANG_ID = "zh"            # 目前正在產生的語言
T = UI["zh"]              # 目前語言的介面文字
ACTIVE_LANGS: list[str] = ["zh"]
PAGE_SLUGS: dict[str, dict[str, str]] = {}   # 語言 → {頁面 id: 網址}
ZH_IDS: dict[str, dict] = {}                  # 中文版的頁面，翻譯版用來對照


def set_lang(lang: str) -> None:
    global LANG_ID, T
    LANG_ID, T = lang, UI[lang]


def pages_dir(lang: str) -> Path:
    return PAGES_DIR if lang == "zh" else CONTENT / lang / "pages"


def nb_src(lang: str) -> Path:
    return NB_SRC if lang == "zh" else CONTENT / lang / "notebooks"


def nb_rel_src(lang: str) -> str:
    return "content/notebooks" if lang == "zh" else f"content/{lang}/notebooks"


def nb_out(lang: str) -> Path:
    return NB_OUT if lang == "zh" else NB_OUT / lang


def nb_rel(lang: str) -> str:
    return "code/notebooks" if lang == "zh" else f"code/notebooks/{lang}"


def tpl_dir(lang: str) -> Path:
    return TEMPLATES if lang == "zh" else TEMPLATES / lang


def tpl_rel(lang: str) -> str:
    return "code/templates" if lang == "zh" else f"code/templates/{lang}"

# --------------------------------------------------------------------------
# 全書結構：章節編號依《Introduction to Algorithms》第四版；ed3 是第三版的章號
# --------------------------------------------------------------------------
PARTS = [
    ("I", "一", "基礎", "Foundations", "演算法是什麼、怎麼衡量快慢，以及分治與隨機化這兩把最常用的工具。"),
    ("II", "二", "排序與順序統計量", "Sorting and Order Statistics", "把資料排好的各種方法，以及不必全部排好也能找到第 k 小的數字。"),
    ("III", "三", "資料結構", "Data Structures", "堆疊、佇列、鏈結串列、雜湊表與平衡的搜尋樹：讓資料各就各位。"),
    ("IV", "四", "進階設計與分析技巧", "Advanced Design and Analysis Techniques", "動態規劃、貪婪策略與攤銷分析：設計演算法的三種重要思考方式。"),
    ("V", "五", "進階資料結構", "Advanced Data Structures", "為了特定需求而打造的結構：擴充樹、B 樹、不相交集合與更快的堆積。"),
    ("VI", "六", "圖論演算法", "Graph Algorithms", "走訪、最小生成樹、最短路徑、最大流與匹配：在點與邊之間找答案。"),
    ("VII", "七", "精選主題", "Selected Topics", "平行與線上演算法、矩陣、線性規劃、FFT、數論、字串、機器學習與計算複雜度。"),
    ("A", "", "數學基礎", "Mathematical Background", "讀這本書時會用到的數學：求和、集合與圖、計數與機率、矩陣。"),
]
PART_INDEX = {p[0]: p for p in PARTS}

# (id, 編號, 所屬部, 網址, 中文章名, 英文章名, 第三版章號)
CHAPTERS = [
    ("ch01", "1", "I", "basics/role-of-algorithms/", "演算法在計算中的角色", "The Role of Algorithms in Computing", "1"),
    ("ch02", "2", "I", "basics/getting-started/", "開始入門", "Getting Started", "2"),
    ("ch03", "3", "I", "basics/big-o/", "刻畫執行時間", "Characterizing Running Times", "3"),
    ("ch04", "4", "I", "basics/divide-and-conquer/", "分治法", "Divide-and-Conquer", "4"),
    ("ch05", "5", "I", "basics/probabilistic-analysis/", "機率分析與隨機演算法", "Probabilistic Analysis and Randomized Algorithms", "5"),
    ("ch06", "6", "II", "sorting/heapsort/", "堆積排序", "Heapsort", "6"),
    ("ch07", "7", "II", "sorting/quick-sort/", "快速排序", "Quicksort", "7"),
    ("ch08", "8", "II", "sorting/linear-time-sorting/", "線性時間排序", "Sorting in Linear Time", "8"),
    ("ch09", "9", "II", "sorting/order-statistics/", "中位數與順序統計量", "Medians and Order Statistics", "9"),
    ("ch10", "10", "III", "data-structures/elementary/", "基本資料結構", "Elementary Data Structures", "10"),
    ("ch11", "11", "III", "data-structures/hash-tables/", "雜湊表", "Hash Tables", "11"),
    ("ch12", "12", "III", "data-structures/binary-search-trees/", "二元搜尋樹", "Binary Search Trees", "12"),
    ("ch13", "13", "III", "data-structures/red-black-trees/", "紅黑樹", "Red-Black Trees", "13"),
    ("ch14", "14", "IV", "techniques/dynamic-programming/", "動態規劃", "Dynamic Programming", "15"),
    ("ch15", "15", "IV", "techniques/greedy/", "貪婪演算法", "Greedy Algorithms", "16"),
    ("ch16", "16", "IV", "techniques/amortized-analysis/", "攤銷分析", "Amortized Analysis", "17"),
    ("ch17", "17", "V", "advanced-ds/augmenting/", "擴充資料結構", "Augmenting Data Structures", "14"),
    ("ch18", "18", "V", "advanced-ds/b-trees/", "B 樹", "B-Trees", "18"),
    ("ch19", "19", "V", "advanced-ds/disjoint-sets/", "不相交集合", "Data Structures for Disjoint Sets", "21"),
    ("ext-fib", "補", "V", "advanced-ds/fibonacci-heaps/", "費氏堆積", "Fibonacci Heaps", "19"),
    ("ext-veb", "補", "V", "advanced-ds/van-emde-boas/", "van Emde Boas 樹", "van Emde Boas Trees", "20"),
    ("ch20", "20", "VI", "graph/elementary/", "基本圖論演算法", "Elementary Graph Algorithms", "22"),
    ("ch21", "21", "VI", "graph/minimum-spanning-trees/", "最小生成樹", "Minimum Spanning Trees", "23"),
    ("ch22", "22", "VI", "graph/shortest-paths/", "單源最短路徑", "Single-Source Shortest Paths", "24"),
    ("ch23", "23", "VI", "graph/all-pairs-shortest-paths/", "全點對最短路徑", "All-Pairs Shortest Paths", "25"),
    ("ch24", "24", "VI", "graph/maximum-flow/", "最大流", "Maximum Flow", "26"),
    ("ch25", "25", "VI", "graph/bipartite-matching/", "二分圖匹配", "Matchings in Bipartite Graphs", None),
    ("ch26", "26", "VII", "topics/parallel-algorithms/", "平行演算法", "Parallel Algorithms", "27"),
    ("ch27", "27", "VII", "topics/online-algorithms/", "線上演算法", "Online Algorithms", None),
    ("ch28", "28", "VII", "topics/matrix-operations/", "矩陣運算", "Matrix Operations", "28"),
    ("ch29", "29", "VII", "topics/linear-programming/", "線性規劃", "Linear Programming", "29"),
    ("ch30", "30", "VII", "topics/fft/", "多項式與快速傅立葉轉換", "Polynomials and the FFT", "30"),
    ("ch31", "31", "VII", "topics/number-theory/", "數論演算法", "Number-Theoretic Algorithms", "31"),
    ("ch32", "32", "VII", "topics/string-matching/", "字串比對", "String Matching", "32"),
    ("ch33", "33", "VII", "topics/machine-learning/", "機器學習演算法", "Machine-Learning Algorithms", None),
    ("ch34", "34", "VII", "topics/np-completeness/", "NP 完備性", "NP-Completeness", "34"),
    ("ch35", "35", "VII", "topics/approximation/", "近似演算法", "Approximation Algorithms", "35"),
    ("ext-geo", "補", "VII", "topics/computational-geometry/", "計算幾何", "Computational Geometry", "33"),
    ("appA", "A", "A", "math/summations/", "求和", "Summations", "A"),
    ("appB", "B", "A", "math/sets/", "集合、關係、函數、圖與樹", "Sets, Etc.", "B"),
    ("appC", "C", "A", "math/counting-and-probability/", "計數與機率", "Counting and Probability", "C"),
    ("appD", "D", "A", "math/matrices/", "矩陣", "Matrices", "D"),
]
CH = {c[0]: dict(zip(("id", "num", "part", "slug", "title", "en", "ed3"), c)) for c in CHAPTERS}

# 首頁的三條學習路線（頁面 id 的順序就是建議的閱讀順序）
PATHS = [
    {
        "id": "starter",
        "title": "第一次學演算法",
        "desc": "還不太確定從哪裡開始也沒關係。先建立對「快」與「慢」的直覺，再認識最經典的排序、搜尋與資料結構。",
        "pages": ["ch01", "ch02-insertion-sort", "ch02-merge-sort", "ch03", "ch02-binary-search", "ch07", "ch10", "ch12", "ch20-bfs"],
    },
    {
        "id": "cpe",
        "title": "準備 CPE 程式檢定",
        "desc": "CPE 最常出現的題型：排序與逆序數、二分搜尋、圖的走訪與最短路徑、動態規劃與數論。每一章都附有 UVa 題目的解法。",
        "pages": ["ch02-bubble-sort", "ch02-merge-sort", "ch02-binary-search", "ch08", "ch14", "ch15", "ch20-bfs", "ch22-dijkstra", "ch21", "ch19", "ch31", "ch32"],
    },
    {
        "id": "leetcode",
        "title": "LeetCode 與面試",
        "desc": "面試最愛考的主題，搭配可以直接套用的 Python 模板：二分搜尋、堆積、雜湊、樹、圖、動態規劃與貪婪。",
        "pages": ["ch02-binary-search", "ch06", "ch07", "ch11", "ch10", "ch12", "ch20", "ch22", "ch14", "ch15", "ch19", "ch32"],
    },
]

REQUIRED = ("id", "kind", "slug", "title", "desc")
KINDS = ("home", "chapter", "section", "page", "404")
FRONT = re.compile(r"\A\s*<!--\s*(\{.*?\})\s*-->\s*", re.S)


ALL_SLUGS: set[str] = set()


class BuildError(Exception):
    pass


def esc(text) -> str:
    return html.escape(str(text), quote=True)


# --------------------------------------------------------------------------
# 讀取頁面
# --------------------------------------------------------------------------
def load_pages(lang: str = "zh") -> list[dict]:
    pages = []
    for path in sorted(pages_dir(lang).glob("*.html")):
        text = path.read_text("utf-8")
        m = FRONT.match(text)
        if not m:
            raise BuildError(f"{path.name}：檔案開頭缺少 <!-- {{...}} --> 設定")
        try:
            meta = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            raise BuildError(f"{path.name}：front matter 不是合法的 JSON（{e}）") from e
        meta["body"] = text[m.end():].strip()
        meta["src"] = path
        meta["lang"] = lang
        meta["name"] = path.name if lang == "zh" else f"{lang}/pages/{path.name}"
        meta["base"] = meta.get("slug", "")
        if lang != "zh" and meta.get("kind") != "404":
            meta["slug"] = LANGS[lang]["prefix"] + meta.get("slug", "")
        pages.append(meta)
    return pages


def validate_pages(pages: list[dict]) -> list[str]:
    errors = []
    ids, slugs = set(), set()
    for p in pages:
        name = p["name"]
        for key in REQUIRED:
            if not p.get(key) and not (key == "slug" and p.get("kind") == "home"):
                errors.append(f"{name}：缺少 {key}")
        if p.get("kind") not in KINDS:
            errors.append(f"{name}：kind 必須是 {', '.join(KINDS)} 其中之一")
        if p.get("id") in ids:
            errors.append(f"{name}：id 重複：{p.get('id')}")
        if p.get("slug") in slugs:
            errors.append(f"{name}：slug 重複：{p.get('slug')}")
        ids.add(p.get("id"))
        slugs.add(p.get("slug"))
        slug = p.get("base", "")
        if p.get("kind") in ("chapter", "section", "page") and not slug.endswith("/"):
            errors.append(f"{name}：slug 要以 / 結尾")
        if p.get("kind") in ("chapter", "section"):
            ch = CH.get(p.get("chapter"))
            if not ch:
                errors.append(f"{name}：chapter 必須是 CHAPTERS 裡的 id（例如 ch06）")
            elif p["kind"] == "chapter":
                if p["id"] != ch["id"]:
                    errors.append(f"{name}：章的 id 必須和 chapter 相同（{ch['id']}）")
                if slug != ch["slug"]:
                    errors.append(f"{name}：第 {ch['num']} 章的 slug 必須是 {ch['slug']}")
            for nb in p.get("notebooks", []):
                if not (nb_src(p["lang"]) / f"{nb}.py").exists():
                    errors.append(f"{name}：找不到筆記本原始檔 {nb_rel_src(p['lang'])}/{nb}.py")
            if not p.get("nav"):
                errors.append(f"{name}：缺少 nav（側欄的短標題）")
            if not p.get("card"):
                errors.append(f"{name}：缺少 card（一句話摘要）")
        if "<h1" in p["body"] and p.get("kind") != "home":
            errors.append(f"{name}：內文不要寫 <h1>，標題由版型產生")
        desc = p.get("desc", "")
        lo, hi = (50, 320) if p["lang"] == "en" else (40, 200)
        if p.get("kind") != "404" and not lo <= len(desc) <= hi:
            errors.append(f"{name}：desc 建議 {lo}～{hi} 字（目前 {len(desc)} 字）")
        if p["lang"] != "zh" and p.get("kind") == "404":
            errors.append(f"{name}：404 頁只有中文版，翻譯版不需要")
    return errors


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------
def make_href(page: dict):
    if page["kind"] == "404":
        return lambda to="": BASE_PATH + to
    prefix = "../" * page["slug"].count("/")
    return lambda to="": (prefix + to) or "./"


def chapter_label(ch: dict) -> str:
    if ch["id"].startswith("app"):
        return T["appendix"].format(n=ch["num"])
    if ch["id"].startswith("ext"):
        return T["bonus"]
    return T["chapter"].format(n=ch["num"])


def part_label(part_id: str) -> str:
    return PART_TEXT[LANG_ID][part_id][0]


def part_name(part_id: str) -> str:
    return PART_TEXT[LANG_ID][part_id][1]


def ch_title(ch: dict) -> str:
    """目前語言的章名。"""
    if LANG_ID == "en":
        return ch["en"]
    if LANG_ID == "ja":
        return JA_TITLES[ch["id"]]
    return ch["title"]


def git_date(path: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(path)],
            cwd=ROOT, capture_output=True, text=True, timeout=10,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", str(path)],
            cwd=ROOT, capture_output=True, text=True, timeout=10,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return TODAY
    return TODAY if (dirty or not out) else out


def strip_tags(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def reading_minutes(body: str, lang: str = "zh") -> int:
    text = strip_tags(re.sub(r"<(script|style)\b.*?</\1>", "", body, flags=re.S))
    cjk = len(re.findall(r"[㐀-鿿]", text))
    kana = len(re.findall(r"[぀-ヿ]", text))
    words = len(re.findall(r"[A-Za-z0-9_]+", text))
    if lang == "ja":
        return max(1, round((cjk + kana) / 500 + words / 220))
    return max(1, round(cjk / 420 + words / 220))


def json_ld(data) -> str:
    text = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>'


# --------------------------------------------------------------------------
# Python 語法上色（建置時完成，瀏覽器不需要任何程式庫）
# --------------------------------------------------------------------------
PY_BUILTINS = {n for n in dir(builtins) if not n.startswith("_")}
SOFT_KEYWORDS = {"True", "False", "None"}


def highlight_python(code: str) -> str:
    lines = code.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return esc(code)
    fstart = getattr(tokenize, "FSTRING_START", None)
    fend = getattr(tokenize, "FSTRING_END", None)
    out, pos, prev, depth, fpos = [], 0, None, 0, 0

    def at(rc):
        r, c = rc
        return offsets[r - 1] + c if r - 1 < len(offsets) else len(code)

    for tok in toks:
        start, end = at(tok.start), at(tok.end)
        if fstart is not None and tok.type == fstart:
            if depth == 0:
                fpos = start
            depth += 1
            continue
        if depth:
            if tok.type == fend:
                depth -= 1
                if depth == 0:
                    if fpos > pos:
                        out.append(esc(code[pos:fpos]))
                    out.append(f'<span class="tok-s">{esc(code[fpos:end])}</span>')
                    pos = end
            continue
        if start < pos:
            continue
        text = code[start:end]
        cls = None
        if tok.type == tokenize.COMMENT:
            cls = "c"
        elif tok.type == tokenize.STRING:
            cls = "s"
        elif tok.type == tokenize.NUMBER:
            cls = "n"
        elif tok.type == tokenize.NAME:
            if prev in ("def", "class"):
                cls = "f"
            elif keyword.iskeyword(text) or text in SOFT_KEYWORDS:
                cls = "k"
            elif text in PY_BUILTINS:
                cls = "b"
        elif tok.type == tokenize.OP and text == "@":
            cls = "k"
        if start > pos:
            out.append(esc(code[pos:start]))
        out.append(f'<span class="tok-{cls}">{esc(text)}</span>' if cls else esc(text))
        pos = end
        if tok.type == tokenize.NAME:
            prev = text
        elif tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT):
            prev = None
    out.append(esc(code[pos:]))
    return "".join(out)


def codeblock(code: str, title: str = "", lang: str = "python", actions: str = "") -> str:
    code = code.strip("\n")
    body = highlight_python(code) if lang == "python" else esc(code)
    return (
        f'<figure class="codeblock" data-lang="{esc(lang)}">'
        f'<figcaption><span class="cb-title">{esc(title or lang)}</span>'
        f'<span class="cb-actions">{actions}<button type="button" class="cb-copy">{esc(T["copy"])}</button></span></figcaption>'
        f'<pre><code class="hl lang-{esc(lang)}">{body}</code></pre></figure>'
    )


PRE = re.compile(r'<pre(?P<attrs>[^>]*)>\s*<code class="language-(?P<lang>[\w+-]+)">(?P<code>.*?)</code>\s*</pre>', re.S)


CODE_LIST = re.compile(r'<ol class="code(?P<cls>[^"]*)"(?P<attrs>[^>]*)>(?P<items>.*?)</ol>', re.S)
CORE_VIZ = {"bubble-sort", "insertion-sort", "merge-sort", "quick-sort", "binary-search", "bfs", "dijkstra"}


def split_highlighted(htm: str) -> list[str]:
    """把上好色的 HTML 依換行切開；跨行的 <span> 會在行尾關閉、下一行重新打開。"""
    lines, cur, open_tag = [], [], None
    for part in re.split(r'(<span class="[^"]*">|</span>|\n)', htm):
        if not part:
            continue
        if part == "\n":
            if open_tag:
                cur.append("</span>")
            lines.append("".join(cur))
            cur = [open_tag] if open_tag else []
        elif part.startswith("<span"):
            open_tag = part
            cur.append(part)
        elif part == "</span>":
            open_tag = None
            cur.append(part)
        else:
            cur.append(part)
    lines.append("".join(cur))
    return lines


def upgrade_code_lists(body: str, where: str) -> str:
    """
    圖解旁邊的 <ol class="code">：每一個 <li> 是一行真正的 Python。
    建置時檢查整段能不能編譯，再幫每一行上色（播放器仍然用第幾個 <li> 來亮起那一行）。
    """
    def repl(m):
        items = re.findall(r"<li(?:\s[^>]*)?>(.*?)</li>", m.group("items"), re.S)
        lines = [html.unescape(re.sub(r"<[^>]+>", "", it)) for it in items]
        code = "\n".join(lines)
        try:
            compile(code + "\n", where, "exec")
        except SyntaxError as e:
            raise BuildError(f"{where}：圖解旁的程式碼不是合法的 Python（第 {e.lineno} 行：{e.msg}）：{(e.text or '').strip()}")
        colored = split_highlighted(highlight_python(code))
        if len(colored) != len(lines):
            colored = [esc(ln) for ln in lines]
        attrs = m.group("attrs").replace("的虛擬碼", "的 Python 程式碼")
        if "aria-label" not in attrs:
            attrs += f' aria-label="{esc(T["code_aria"])}"'
        lis = "".join(f"<li>{c}</li>" for c in colored)
        return f'<ol class="code py{m.group("cls")}"{attrs}>{lis}</ol>'
    return CODE_LIST.sub(repl, body)


def upgrade_code_blocks(body: str) -> str:
    def repl(m):
        title = re.search(r'data-title="([^"]*)"', m.group("attrs"))
        return codeblock(html.unescape(m.group("code")), html.unescape(title.group(1)) if title else "", m.group("lang"))
    return PRE.sub(repl, body)


# --------------------------------------------------------------------------
# 題目、筆記本、模板
# --------------------------------------------------------------------------
def scan_problems() -> list[dict]:
    items = []
    for judge in ("cpe", "leetcode"):
        for path in sorted((PROBLEMS / judge).glob("*.py")):
            doc = re.match(r'\s*"""(.*?)"""', path.read_text("utf-8"), re.S)
            if not doc:
                continue
            lines = [ln.strip() for ln in doc.group(1).strip().splitlines()]
            info = {"judge": judge, "file": path.relative_to(ROOT).as_posix(), "title": lines[0]}
            for ln in lines:
                for key, label in (("url", "題目連結："), ("algo", "用到的演算法："), ("pages", "網站教學：")):
                    if ln.startswith(label):
                        info[key] = ln[len(label):].strip()
            info["slugs"] = [u.replace(SITE_URL, "") for u in re.findall(r"https://algorithm\.sectools\.tw/[\w/-]*", info.get("pages", ""))]
            m = re.match(r"(?:LeetCode\s+)?(\d+)\.", info["title"]) or re.match(r"UVa\s+(\d+)", info["title"])
            info["num"] = int(m.group(1)) if m else 0
            items.append(info)
    return items


def notebook_title(stem: str) -> str:
    for line in (nb_src(LANG_ID) / f"{stem}.py").read_text("utf-8").splitlines():
        if line.startswith("# # "):
            return line[4:].strip()
    return stem


def notebook_links(stem: str) -> str:
    rel = nb_rel(LANG_ID)
    ex = f"{BLOB}{rel}/{stem}.ipynb"
    so = f"{BLOB}{rel}/solutions/{stem}.ipynb"
    raw = f"{RAW}{rel}/{stem}.ipynb"
    return (
        f'<a class="button primary" href="{ex}">{T["nb_ex"]}</a>'
        f'<a class="button" href="{so}">{T["nb_sol"]}</a>'
        f'<a class="button" href="https://colab.research.google.com/github/{REPO}/blob/main/{rel}/{stem}.ipynb">Colab</a>'
        f'<a class="button ghost" href="{raw}" download="{stem}.ipynb">{T["download"]}</a>'
    )


# --------------------------------------------------------------------------
# 網站
# --------------------------------------------------------------------------
SUPPORT_STYLE = """<style>
/* SecTools.tw support */
.st-support { display: flex; justify-content: center; align-items: center; box-sizing: border-box; width: 100%; padding: 16px 0 0; }
.st-support a.st-coffee {
  display: inline-flex; align-items: center; justify-content: center;
  box-sizing: border-box; max-width: 100%; width: fit-content; min-height: 44px;
  padding: 8px; gap: 6px; border: 0; border-radius: 4px;
  background: transparent; color: inherit; text-decoration: none; text-transform: none;
  font: 500 14px/1.4 system-ui, sans-serif; letter-spacing: normal; white-space: nowrap;
}
.st-support a.st-coffee svg { flex: none; width: 16px; height: 16px; fill: none; stroke: currentColor; }
.st-support a.st-coffee span { font: inherit; color: inherit; letter-spacing: inherit; }
.st-support a.st-coffee:hover { background: transparent; color: inherit; text-decoration: underline; text-underline-offset: 3px; }
.st-support a.st-coffee:focus-visible { outline: 2px solid currentColor; outline-offset: 4px; }
@media print { .st-support, a.st-coffee { display: none; } }
</style>"""
SUPPORT_LABELS = {"zh": "小額贊助", "en": "Donate", "ja": "少額で応援"}
SUPPORT = '<div class="st-support"><a class="st-coffee" href="{support_url}" target="_blank" rel="noopener noreferrer"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9h14v6a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6ZM17 10h2a3 3 0 0 1 0 6h-2M6 5V3m4 2V2m4 3V3"/></svg><span>{label}</span></a></div>'


class Site:
    def __init__(self, pages: list[dict], lang: str = "zh"):
        set_lang(lang)
        self.lang = lang
        self.P = LANGS[lang]["prefix"]
        self.pages = pages
        self.by_id = {p["id"]: p for p in pages}
        self.by_slug = {p["slug"]: p for p in pages}
        self.by_base = {p["base"]: p for p in pages}
        self.notes: list[str] = []  # 翻譯缺漏之類的提醒
        self.problems = self.load_problems()
        self.viz_names = self.scan_viz()
        # 閱讀順序：依 CHAPTERS 排列，每章之後接它的小節
        self.sections: dict[str, list[dict]] = {}
        for p in pages:
            if p["kind"] == "section":
                self.sections.setdefault(p["chapter"], []).append(p)
        for lst in self.sections.values():
            lst.sort(key=lambda p: (p.get("order", 50), p["id"]))
        self.order = []
        for c in CHAPTERS:
            if c[0] in self.by_id:
                self.order.append(self.by_id[c[0]])
            self.order += self.sections.get(c[0], [])
        self.readable = [p for p in self.order]
        for p in pages:
            p["updated"] = git_date(p["src"])
            p["minutes"] = reading_minutes(p["body"], lang)
            p["viz"] = re.findall(r'<figure class="viz[^"]*" data-viz="([\w-]+)"', p["body"])

    def load_problems(self) -> list[dict]:
        items = scan_problems()
        if self.lang == "zh":
            return items
        path = CONTENT / self.lang / "problems.json"
        text = json.loads(path.read_text("utf-8")) if path.exists() else {}
        missing = 0
        for it in items:
            tr = text.get(it["file"])
            if tr:
                it["title"] = tr.get("title") or it["title"]
                if tr.get("algo"):
                    it["algo"] = tr["algo"]
            else:
                missing += 1
        if missing:
            self.notes.append(f"（提醒）content/{self.lang}/problems.json：還有 {missing} 題沒有翻譯題名與演算法")
        return items

    def ch_slug(self, ch: dict) -> str:
        return self.P + ch["slug"]

    @staticmethod
    def scan_viz() -> dict[str, str]:
        names = {}
        files = [ROOT / "assets" / "viz.js"] + sorted(VIZ_DIR.glob("*.js"))
        for f in files:
            text = f.read_text("utf-8")
            for name in re.findall(r"""register\(\s*['"]([\w-]+)['"]""", text):
                names[name] = f.relative_to(ROOT).as_posix()
            if f.name == "viz.js":
                for name in ("bubble-sort", "insertion-sort", "merge-sort", "quick-sort"):
                    names[name] = "assets/viz.js"
        return names

    # ---------------- 共用區塊 ----------------
    def head(self, page, href) -> str:
        kind = page["kind"]
        title = page["title"] if kind == "home" else f'{page["title"]}{T["title_sep"]}{T["site_name"]}'
        url = SITE_URL + page["slug"]
        info = LANGS[self.lang]
        out = [
            "<!DOCTYPE html>",
            f'<html lang="{info["html"]}">',
            "<head>",
            '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
            f"<title>{esc(title)}</title>",
            f'<meta name="description" content="{esc(page["desc"])}">',
        ]
        if kind == "404":
            out.append('<meta name="robots" content="noindex">')
        else:
            out += [
                f'<link rel="canonical" href="{esc(url)}">',
                *self.alternates(page),
                f'<meta property="og:type" content="{"website" if kind == "home" else "article"}">',
                f'<meta property="og:site_name" content="{esc(T["site_name"])}">',
                f'<meta property="og:title" content="{esc(page.get("h1") or page["title"])}">',
                f'<meta property="og:description" content="{esc(page["desc"])}">',
                f'<meta property="og:url" content="{esc(url)}">',
                f'<meta property="og:locale" content="{info["og"]}">',
                *[f'<meta property="og:locale:alternate" content="{LANGS[o]["og"]}">'
                  for o in ACTIVE_LANGS if o != self.lang and page["id"] in PAGE_SLUGS.get(o, {})],
                '<meta name="twitter:card" content="summary">',
            ]
            if kind in ("chapter", "section"):
                out.append(f'<meta property="article:modified_time" content="{page["updated"]}">')
        out += [
            '<meta name="theme-color" content="#fcf3e8">',
            '<meta name="color-scheme" content="light">',
            f'<link rel="icon" href="{href("assets/favicon.svg")}" type="image/svg+xml">',
            f'<link rel="stylesheet" href="{href("assets/style.css")}">',
            f'<script src="{href("assets/site.js")}" defer></script>',
        ]
        if page["viz"]:
            out.append(f'<script src="{href("assets/viz.js")}" defer></script>')
            for f in sorted({self.viz_names.get(n) for n in page["viz"]} - {None, "assets/viz.js"}):
                out.append(f'<script src="{href(f)}" defer></script>')
        if kind != "404":
            out.append(self.structured_data(page))
        if kind == "home":
            out.append(SUPPORT_STYLE)
        out.append("</head>")
        return "\n".join(out)

    def alternates(self, page) -> list[str]:
        """同一頁的其他語言版本（hreflang），x-default 指向繁體中文版。"""
        rows = []
        for lang in ACTIVE_LANGS:
            slug = PAGE_SLUGS.get(lang, {}).get(page["id"])
            if slug is not None:
                rows.append(f'<link rel="alternate" hreflang="{LANGS[lang]["hreflang"]}" href="{esc(SITE_URL + slug)}">')
        zh = PAGE_SLUGS.get("zh", {}).get(page["id"])
        if len(rows) > 1 and zh is not None:
            rows.append(f'<link rel="alternate" hreflang="x-default" href="{esc(SITE_URL + zh)}">')
        return rows if len(rows) > 1 else []

    def breadcrumbs(self, page) -> list[tuple[str, str]]:
        gap = ": " if self.lang == "en" else "　"
        crumbs = [(T["home"], self.P)]
        if page["kind"] in ("chapter", "section"):
            ch = CH[page["chapter"]]
            crumbs.append((f'{part_label(ch["part"])}{gap}{part_name(ch["part"])}', f'#part-{ch["part"]}'))
            if page["kind"] == "section" and ch["id"] in self.by_id:
                crumbs.append((f'{chapter_label(ch)}{gap}{ch_title(ch)}', self.ch_slug(ch)))
        crumbs.append((page.get("nav") or page["title"], page["slug"]))
        return crumbs

    def structured_data(self, page) -> str:
        lang = LANGS[self.lang]["html"]
        home = SITE_URL + self.P
        website = {
            "@type": "WebSite", "@id": home + "#website", "name": T["site_name"],
            "description": T["tagline"], "url": home, "inLanguage": lang,
            "publisher": {"@type": "Organization", "name": "SecTools.tw", "url": SECTOOLS},
        }
        if page["kind"] == "home":
            return json_ld({"@context": "https://schema.org", **website})
        url = SITE_URL + page["slug"]
        article = {
            "@type": "TechArticle" if page["kind"] in ("chapter", "section") else "WebPage",
            "headline": page.get("h1") or page["title"],
            "description": page["desc"],
            "url": url,
            "inLanguage": lang,
            "dateModified": page["updated"],
            "isPartOf": {"@id": home + "#website"},
            "isAccessibleForFree": True,
            "publisher": {"@type": "Organization", "name": "SecTools.tw", "url": SECTOOLS},
        }
        if page["kind"] in ("chapter", "section"):
            article["about"] = page.get("nav")
            article["learningResourceType"] = T["resource_type"]
            article["timeRequired"] = f"PT{page['minutes']}M"
        items = []
        for name, to in self.breadcrumbs(page):
            if to.startswith("#"):
                continue
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": name, "item": SITE_URL + to})
        graph = [article, {"@type": "BreadcrumbList", "itemListElement": items}, website]
        return json_ld({"@context": "https://schema.org", "@graph": graph})

    def lang_switch(self, page, href) -> str:
        if len(ACTIVE_LANGS) < 2:
            return ""
        items = []
        for lang in ACTIVE_LANGS:
            info = LANGS[lang]
            slug = PAGE_SLUGS.get(lang, {}).get(page["id"])
            if slug is None:
                slug = PAGE_SLUGS.get(lang, {}).get("home")  # 這一頁還沒有這個語言的版本：先回到那個語言的首頁
            if slug is None:
                continue
            cur = ' aria-current="true"' if lang == self.lang else ""
            items.append(f'<a href="{href(slug)}" hreflang="{info["hreflang"]}" lang="{info["html"]}" title="{esc(info["name"])}"{cur}>{esc(info["short"])}</a>')
        return f'<nav class="lang-switch" aria-label="{esc(T["lang_aria"])}">{"".join(items)}</nav>'

    def header(self, page, href) -> str:
        menu = ""
        home = href(self.P)
        if page["kind"] not in ("home", "404"):
            menu = (f'<button class="icon-btn menu-btn" type="button" aria-controls="sidebar" aria-expanded="false" '
                    f'aria-label="{esc(T["menu"])}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10"/></svg></button>')
        return f"""<a class="skip" href="#main">{esc(T["skip"])}</a>
<header class="site-header">
  <div class="bar">
    {menu}
    <a class="brand" href="{home}" aria-label="{esc(T["home_aria"].format(site=T["site_name"]))}">
      <span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32"><rect x="5" y="17" width="5" height="10" rx="2.5"/><rect x="13.5" y="11" width="5" height="16" rx="2.5"/><rect x="22" y="5" width="5" height="22" rx="2.5"/></svg></span>
      <span class="brand-text"><strong>{esc(T["site_name"])}</strong><small>{esc(T["site_sub"])}</small></span>
    </a>
    <nav class="top-nav" aria-label="{esc(T["nav_aria"])}">
      <a href="{home}#contents">{esc(T["nav_contents"])}</a>
      <a href="{href(self.P + 'practice/')}">{esc(T["nav_practice"])}</a>
      <a href="{href(self.P + 'practice/templates/')}">{esc(T["nav_templates"])}</a>
      <a href="{href(self.P + 'about/')}">{esc(T["nav_about"])}</a>
    </nav>
    <div class="bar-actions">
      {self.lang_switch(page, href)}<button class="search-btn" type="button" data-search-open aria-label="{esc(T["search_aria"])}"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg><span>{esc(T["search_btn"])}</span><kbd>/</kbd></button>
      <a class="cta" href="{SECTOOLS}">{esc(T["cta"])}</a>
      <a class="icon-btn gh" href="{REPO_URL}" aria-label="{esc(T["source_aria"])}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5a9.5 9.5 0 0 0-3 18.5c.5.1.7-.2.7-.5v-1.7c-2.7.6-3.3-1.2-3.3-1.2-.4-1.1-1.1-1.4-1.1-1.4-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.3 1.1 2.9.8.1-.6.3-1.1.6-1.3-2.1-.2-4.4-1.1-4.4-4.7 0-1 .4-1.9 1-2.6-.1-.2-.4-1.2.1-2.5 0 0 .8-.3 2.6 1a9 9 0 0 1 4.8 0c1.8-1.3 2.6-1 2.6-1 .5 1.3.2 2.3.1 2.5.6.7 1 1.6 1 2.6 0 3.7-2.3 4.5-4.4 4.7.3.3.7.9.7 1.8v2.7c0 .3.2.6.7.5A9.5 9.5 0 0 0 12 2.5Z"/></svg><span>{esc(T["source"])}</span></a>
    </div>
  </div>
</header>"""

    def footer(self, href, home=False) -> str:
        support = SUPPORT.format(support_url="https://sectools.tw/en/support" if self.lang == "en" else "https://sectools.tw/support", label=SUPPORT_LABELS[self.lang]) if home else ""
        return f"""<footer class="site-footer">
  <p>{T["footer"].format(sectools=SECTOOLS)}</p>
  <p class="credit"><a href="https://sectools.tw/about/sean" rel="author">{esc(T["credit"])}</a></p>
{support}</footer>"""

    def sidebar(self, page, href) -> str:
        current_part = CH[page["chapter"]]["part"] if page.get("chapter") else None
        total = len(self.readable)
        out = [
            f'<aside class="sidebar" id="sidebar" aria-label="{esc(T["side_aria"])}">',
            '<div class="side-card">',
            f'<p class="side-eyebrow">{esc(T["side_eyebrow"])}</p>',
            f'<p class="side-tag">{esc(T["side_tag"])}</p>',
            f'<div class="progress"><div class="progress-head"><span>{esc(T["my_progress"])}</span><b data-read-count data-total="{total}">0 / {total}</b></div><div class="meter"><i></i></div></div>',
            "</div>",
            '<nav class="book-nav">',
        ]
        for pid, *_ in PARTS:
            chs = [c for c in CHAPTERS if c[2] == pid]
            opened = " open" if pid == current_part else ""
            out.append(f'<details class="part"{opened}><summary><span class="part-no">{esc(part_label(pid))}</span><span class="part-name">{esc(part_name(pid))}</span></summary><ol>')
            for c in chs:
                ch = CH[c[0]]
                p = self.by_id.get(ch["id"])
                num = ch["num"] if ch["num"] != "補" else ("+" if LANG_ID == "en" else "＋")
                if p:
                    cur = ' aria-current="page"' if p is page else ""
                    out.append(f'<li><a href="{href(p["slug"])}" data-page-id="{p["id"]}"{cur}><span class="no">{num}</span><span>{esc(ch_title(ch))}</span></a>')
                else:
                    out.append(f'<li><span class="soon"><span class="no">{num}</span><span>{esc(ch_title(ch))}</span><small>{esc(T["writing"])}</small></span>')
                secs = self.sections.get(ch["id"], [])
                if secs:
                    out.append('<ol class="secs">')
                    for s in secs:
                        cur = ' aria-current="page"' if s is page else ""
                        out.append(f'<li><a href="{href(s["slug"])}" data-page-id="{s["id"]}"{cur}>{esc(s["nav"])}</a></li>')
                    out.append("</ol>")
                out.append("</li>")
            out.append("</ol></details>")
        out += [
            '<p class="side-links">'
            f'<a href="{href(self.P + "practice/")}">{esc(T["side_practice"])}</a>'
            f'<a href="{href(self.P + "practice/templates/")}">{esc(T["side_templates"])}</a>'
            f'<a href="{href(self.P + "about/")}">{esc(T["side_about"])}</a></p>',
            "</nav>",
            "</aside>",
        ]
        return "\n".join(out)

    def toc(self, body: str) -> str:
        heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
        if len(heads) < 2:
            return ""
        items = "".join(f'<li><a href="#{hid}">{esc(strip_tags(text))}</a></li>' for hid, text in heads)
        return f"""<aside class="toc" aria-label="{esc(T["toc"])}">
<div class="toc-card">
<p class="toc-title">{esc(T["toc"])}</p>
<ol>{items}</ol>
<div class="read-progress"><div class="progress-head"><span>{esc(T["read_progress"])}</span><b data-scroll-progress>0%</b></div><div class="meter"><i></i></div></div>
</div>
</aside>"""

    def hero(self, page, href) -> str:
        crumbs = self.breadcrumbs(page)
        items = []
        for k, (name, to) in enumerate(crumbs):
            if k == len(crumbs) - 1:
                items.append(f'<li aria-current="page">{esc(name)}</li>')
            else:
                items.append(f'<li><a href="{href(to) if not to.startswith("#") else href(self.P) + to}">{esc(name)}</a></li>')
        eyebrow, en, chips = "", "", []
        if page["kind"] in ("chapter", "section"):
            ch = CH[page["chapter"]]
            if page["kind"] == "chapter":
                eyebrow = f'{chapter_label(ch)} · {part_label(ch["part"])} {part_name(ch["part"])}'
                en = ch["en"]
            else:
                eyebrow = T["section_of"].format(chapter=chapter_label(ch), title=ch_title(ch))
                en = page.get("en", "")
            if self.lang == "en":
                en = ""  # 英文版的標題本身就是英文
            chips.append(T["minutes"].format(n=page["minutes"]))
            if page["viz"]:
                chips.append(T["viz_chip"].format(n=len(page["viz"])))
            if page.get("notebooks"):
                chips.append(T["nb_chip"])
            if page["kind"] == "chapter":
                if ch["id"].startswith("ext"):
                    chips.append(T["ed3_chip"].format(n=ch["ed3"]))
                elif ch["ed3"] is None:
                    chips.append(T["new4_chip"])
                elif ch["ed3"] != ch["num"]:
                    chips.append(T["ed3_chip"].format(n=ch["ed3"]))
            chips.append(T["updated"].format(d=page["updated"]))
        else:
            eyebrow = page.get("eyebrow", "")
        h1 = page.get("h1") or page["title"]
        chip_html = "".join(f"<li>{esc(c)}</li>" for c in chips)
        return f"""<header class="doc-hero">
<nav class="crumbs" aria-label="{esc(T["crumbs_aria"])}"><ol>{''.join(items)}</ol></nav>
{f'<p class="eyebrow">{esc(eyebrow)}</p>' if eyebrow else ''}
<h1>{esc(h1)}</h1>
{f'<p class="en" lang="en">{esc(en)}</p>' if en else ''}
{f'<ul class="chips">{chip_html}</ul>' if chips else ''}
</header>"""

    def finish_card(self, page) -> str:
        if page["kind"] not in ("chapter", "section"):
            return ""
        return f"""<section class="finish-card" aria-label="{esc(T["finish_aria"])}">
<div><p class="finish-title">{esc(T["finish_title"])}</p><p>{esc(T["finish_body"])}</p></div>
<button class="button primary" type="button" data-mark-read="{page['id']}"><span class="when-unread">{esc(T["mark_read"])}</span><span class="when-read">{esc(T["is_read"])}</span></button>
</section>"""

    def pager(self, page, href) -> str:
        if page not in self.readable:
            return ""
        i = self.readable.index(page)
        prev_p = self.readable[i - 1] if i > 0 else None
        next_p = self.readable[i + 1] if i + 1 < len(self.readable) else None

        def card(p, cls, small):
            if not p:
                return f'<a class="{cls}" href="{href(self.P)}#contents"><small>{esc(small)}</small><span>{esc(T["back_contents"])}</span></a>'
            label = chapter_label(CH[p["chapter"]]) if p["kind"] == "chapter" else T["section"]
            return f'<a class="{cls}" href="{href(p["slug"])}"><small>{esc(small)} · {esc(label)}</small><span>{esc(p["nav"])}</span></a>'

        return f'<nav class="pager" aria-label="{esc(T["pager_aria"])}">{card(prev_p, "prev", T["prev"])}{card(next_p, "next", T["next"])}</nav>'

    def closing(self) -> str:
        return f"""<section class="closing" aria-label="{esc(T["closing_aria"])}">
<p class="closing-eyebrow">KEEP LEARNING, GENTLY</p>
<p class="closing-title">{esc(T["closing_title"])}</p>
<p>{esc(T["closing_body"])}</p>
<a class="button primary" href="{SECTOOLS}">{esc(T["cta"])}</a>
</section>"""

    # ---------------- 佔位符 ----------------
    def link_to(self, key: str, href) -> str:
        if key in CH and CH[key]["id"] not in self.by_id and CH[key]["id"] in ZH_IDS:
            return href(self.P + ZH_IDS[key]["base"])
        if key in CH:
            return href(self.ch_slug(CH[key]))
        if key in self.by_id:
            return href(self.by_id[key]["slug"])
        return href(self.P + ZH_IDS[key]["base"])  # 還沒翻譯的頁面：先連到它將來的位置（檢查時會提醒）

    def expand(self, page, body: str, href) -> str:
        def sub(m):
            name, arg = m.group(1), m.group(2)
            fn = {
                "root": lambda a: href(self.P),
                "python": lambda a: self.python_block(page, a),
                "practice": lambda a: self.practice_block(page),
                "sections": lambda a: self.sections_block(page, href),
                "contents": lambda a: self.contents_block(href),
                "topics": lambda a: self.contents_block(href),
                "paths": lambda a: self.paths_block(href),
                "stats": lambda a: self.stats_block(),
                "readable": lambda a: str(len(self.readable)),
                "notebooks": lambda a: self.notebooks_block(),
                "problems": lambda a: self.problems_block(a, href),
                "template": lambda a: self.template_block(a),
                "link": lambda a: self.link_to(a, href),
            }.get(name)
            if fn is None:
                raise BuildError(f"{page['name']}：不認識的佔位符 {m.group(0)}")
            try:
                return fn(arg)
            except KeyError as e:
                raise BuildError(f"{page['name']}：{m.group(0)} 找不到 {e}") from e

        return re.sub(r"\{\{([a-z]+)(?::([\w.\-]+))?\}\}", sub, body)

    def python_block(self, page, stem=None) -> str:
        stems = [stem] if stem else page.get("notebooks", [])
        if not stems:
            raise BuildError(f"{page['name']}：用了 {{{{python}}}} 但 front matter 沒有 notebooks")
        parts = [f'<h2 id="python">{esc(T["python_h2"])}</h2>', f"<p>{esc(T['python_intro'])}</p>"]
        for s in stems:
            code = notebook_builder.site_code(nb_src(self.lang) / f"{s}.py")
            if code.strip():
                parts.append(codeblock(code, T["nb_excerpt"].format(s=s)))
            parts.append(
                f'<div class="nb-card"><div class="nb-info"><span class="nb-icon" aria-hidden="true">📓</span>'
                f'<div><strong>{esc(notebook_title(s))}</strong><span>{esc(T["nb_card_sub"].format(s=s))}</span></div></div>'
                f'<div class="nb-actions">{notebook_links(s)}</div></div>'
            )
        parts.append(f'<p class="fine">{T["setup_fine"].format()}</p>')
        return "\n".join(parts)

    def problem_item(self, p: dict) -> str:
        judge = "CPE · UVa" if p["judge"] == "cpe" else "LeetCode"
        title = p["title"].replace("LeetCode ", "")
        algo = f'<span class="p-algo">{esc(p.get("algo", ""))}</span>' if p.get("algo") else ""
        return (
            f'<li class="problem"><span class="judge {p["judge"]}">{judge}</span>'
            f'<a class="p-title" href="{esc(p.get("url", "#"))}">{esc(title)}</a>{algo}'
            f'<a class="p-sol" href="{BLOB}{p["file"]}">{esc(T["see_solution"])}</a></li>'
        )

    def practice_block(self, page) -> str:
        mine = [p for p in self.problems if page["base"] in p["slugs"]]
        if not mine:
            return ""
        mine.sort(key=lambda p: (p["judge"] != "cpe", p["num"]))
        items = "\n".join(self.problem_item(p) for p in mine)
        return (
            f'<h2 id="practice">{esc(T["practice_h2"])}</h2>\n'
            f"<p>{esc(T['practice_intro'])}</p>\n"
            f'<ul class="problem-list">\n{items}\n</ul>'
        )

    def sections_block(self, page, href) -> str:
        secs = self.sections.get(page.get("chapter"), [])
        if not secs:
            return ""
        cards = "".join(
            f'<li><a href="{href(s["slug"])}" data-page-id="{s["id"]}"><span class="t">{esc(s["nav"])}</span>'
            f'<span class="d">{esc(s["card"])}</span></a></li>'
            for s in secs
        )
        return f'<ul class="card-grid sections-grid">{cards}</ul>'

    def contents_block(self, href) -> str:
        out = ['<div class="contents">']
        for pid, *_ in PARTS:
            en_line = f'<p class="part-en" lang="en">{esc(PART_TEXT["en"][pid][1])}</p>' if self.lang != "en" else ""
            out.append(f'<section class="part-block" id="part-{pid}"><header><p class="part-no">{esc(part_label(pid))}</p>'
                       f'<h3>{esc(part_name(pid))}</h3>{en_line}<p class="part-desc">{esc(PART_TEXT[self.lang][pid][2])}</p></header><ol class="chapter-cards">')
            for c in [c for c in CHAPTERS if c[2] == pid]:
                ch = CH[c[0]]
                p = self.by_id.get(ch["id"])
                num = ch["num"] if ch["num"] != "補" else ("+" if LANG_ID == "en" else "＋")
                secs = self.sections.get(ch["id"], [])
                sec_html = ""
                if secs:
                    sec_html = '<span class="secs">' + "".join(
                        f'<a href="{href(s["slug"])}" data-page-id="{s["id"]}">{esc(s["nav"])}</a>' for s in secs) + "</span>"
                extra = f'<span class="tag">{esc(T["tag_ed3"])}</span>' if ch["id"].startswith("ext") else ""
                en = f'<span class="en" lang="en">{esc(ch["en"])}</span>' if self.lang != "en" else ""
                if p:
                    out.append(f'<li class="chapter-card"><a class="main-link" href="{href(p["slug"])}" data-page-id="{p["id"]}">'
                               f'<span class="no">{num}</span><span class="t">{esc(ch_title(ch))}{extra}</span>'
                               f'{en}<span class="d">{esc(p["card"])}</span></a>{sec_html}</li>')
                else:
                    out.append(f'<li class="chapter-card soon"><span class="main-link"><span class="no">{num}</span>'
                               f'<span class="t">{esc(ch_title(ch))}{extra}</span>{en}'
                               f'<span class="d">{esc(T["soon_card"])}</span></span></li>')
            out.append("</ol></section>")
        out.append("</div>")
        return "\n".join(out)

    def paths_block(self, href) -> str:
        out = ['<div class="paths">']
        for path in PATHS:
            pages = [self.by_id[i] for i in path["pages"] if i in self.by_id]
            if not pages:
                continue
            title, desc = PATH_TEXT[self.lang][path["id"]]
            ids = " ".join(p["id"] for p in pages)
            lis = "".join(f'<li><a href="{href(p["slug"])}" data-page-id="{p["id"]}">{esc(p["nav"])}</a></li>' for p in pages)
            out.append(
                f'<article class="path-card" data-path="{ids}"><p class="path-eyebrow">{esc(T["path_eyebrow"])}</p><h3>{esc(title)}</h3>'
                f'<p>{esc(desc)}</p><div class="progress"><div class="progress-head"><span>{esc(T["progress"])}</span><b data-path-count>0 / {len(pages)}</b></div>'
                f'<div class="meter"><i></i></div></div><ol>{lis}</ol>'
                f'<a class="button primary" data-path-next href="{href(pages[0]["slug"])}">{esc(T["start_here"])}</a></article>'
            )
        out.append("</div>")
        return "\n".join(out)

    def stats_block(self) -> str:
        chapters = sum(1 for p in self.pages if p["kind"] == "chapter")
        viz = sum(len(p["viz"]) for p in self.pages)
        nbs = len(notebook_builder.sources(nb_src(self.lang)))
        probs = len(self.problems)
        cells = [(chapters, T["stat_chapters"]), (viz, T["stat_viz"]), (nbs, T["stat_nb"]), (probs, T["stat_problems"])]
        return '<dl class="stats">' + "".join(f"<div><dt>{esc(label)}</dt><dd>{n}</dd></div>" for n, label in cells) + "</dl>"

    def notebooks_block(self) -> str:
        rows = []
        for path in notebook_builder.sources(nb_src(self.lang)):
            stem = path.stem
            rows.append(f'<tr><td><code>{esc(stem)}</code></td><td>{esc(notebook_title(stem))}</td>'
                        f'<td class="nb-links">{notebook_links(stem)}</td></tr>')
        return (f'<div class="table-wrap"><table class="nb-table"><thead><tr><th>{esc(T["nb_file"])}</th><th>{esc(T["nb_topic"])}</th>'
                f'<th>{esc(T["nb_open"])}</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")

    def problems_block(self, judge, href) -> str:
        groups: dict[str, list[dict]] = {}
        for p in self.problems:
            if p["judge"] == judge:
                key = p["slugs"][0] if p["slugs"] else ""
                groups.setdefault(key, []).append(p)
        out = []
        order = {pg["base"]: k for k, pg in enumerate(self.readable)}
        for slug in sorted(groups, key=lambda s: order.get(s, 999)):
            page = self.by_base.get(slug)
            title = page["nav"] if page else T["other"]
            link = f' <a class="more" href="{href(page["slug"])}">{esc(T["back_lesson"])}</a>' if page else ""
            items = "\n".join(self.problem_item(p) for p in sorted(groups[slug], key=lambda p: p["num"]))
            out.append(f'<h3>{esc(title)}{link}</h3>\n<ul class="problem-list">\n{items}\n</ul>')
        return "\n".join(out)

    def template_block(self, name) -> str:
        path = tpl_dir(self.lang) / name
        rel = tpl_rel(self.lang)
        if not path.exists():
            if not (TEMPLATES / name).exists():
                raise BuildError(f"找不到模板 code/templates/{name}")
            self.notes.append(f"（提醒）{tpl_rel(self.lang)}/{name}：還沒有翻譯，暫時顯示中文版")
            path, rel = TEMPLATES / name, "code/templates"
        actions = (f'<a class="cb-link" href="{BLOB}{rel}/{name}">GitHub</a>'
                   f'<a class="cb-link" href="{RAW}{rel}/{name}" download="{name}">{esc(T["download"])}</a>')
        return codeblock(path.read_text("utf-8"), name, "python", actions)

    # ---------------- 組合整頁 ----------------
    def body_html(self, page, href) -> str:
        body = self.expand(page, page["body"], href)
        body = self.expand(page, body, href)  # 佔位符產生的內容裡可能還有 {{root}}
        body = upgrade_code_blocks(body)
        body = upgrade_code_lists(body, page["name"])
        counter = iter(range(1, 999))

        def add_id(m):
            return f'<h2 id="s{next(counter)}">{m.group(1)}</h2>'

        return re.sub(r"<h2>(.*?)</h2>", add_id, body)

    def render(self, page) -> str:
        set_lang(self.lang)
        href = make_href(page)
        kind = page["kind"]
        body = self.body_html(page, href)
        if kind == "home":
            main = f'<main id="main" class="home">\n{body}\n</main>'
        elif kind == "404":
            # GitHub Pages 只有一個 404 頁：替其他語言的讀者留一條回家的路
            lost = {"en": "Page not found. <a href=\"{href}\">Go to the English home page</a>",
                    "ja": "ページが見つかりません。<a href=\"{href}\">日本語のホームへ</a>"}
            body += "".join(f'\n<p class="fine lost-langs" lang="{LANGS[o]["html"]}">{lost[o].format(href=href(LANGS[o]["prefix"]))}</p>'
                            for o in ACTIVE_LANGS if o in lost and "home" in PAGE_SLUGS.get(o, {}))
            main = f"""<main id="main" class="lost">
<div class="lost-card"><p class="eyebrow">404</p><h1>{esc(page.get("h1") or page["title"])}</h1>
{body}</div>
</main>"""
        else:
            toc = self.toc(body)
            main = f"""<div class="page{' has-toc' if toc else ''}">
{self.sidebar(page, href)}
<main id="main" class="doc">
{self.hero(page, href)}
<article class="prose">
{body}
</article>
{self.finish_card(page)}
{self.pager(page, href)}
{self.closing()}
</main>
{toc}
</div>"""
        attrs = f' data-root="{esc(href())}" data-page="{esc(page["id"])}" class="kind-{kind}"'
        return "\n".join([self.head(page, href), f"<body{attrs}>", self.header(page, href), main,
                          self.footer(href, home=kind == "home"), "</body>", "</html>", ""])

    def search_index(self) -> list[dict]:
        out = []
        for p in self.pages:
            if p["kind"] in ("404",):
                continue
            heads = [strip_tags(h) for h in re.findall(r"<h2[^>]*>(.*?)</h2>", p["body"])]
            label = ""
            if p["kind"] == "chapter":
                label = chapter_label(CH[p["chapter"]])
            elif p["kind"] == "section":
                label = f'{chapter_label(CH[p["chapter"]])} {T["section"]}'
            en = CH[p["chapter"]]["en"] if p["kind"] == "chapter" else p.get("en", "")
            out.append({
                "t": p.get("nav") or p["title"], "h": p.get("h1") or p["title"], "u": p["slug"],
                "d": p.get("card") or p["desc"], "k": label, "en": "" if self.lang == "en" else en,
                "s": heads[:12],
            })
        return out


def sitemap(sites: dict[str, Site]) -> str:
    """所有語言放在同一份 sitemap，每一頁列出其他語言的版本。"""
    rows = []
    for lang, site in sites.items():
        for p in site.pages:
            if p["kind"] == "404":
                continue
            pri = {"home": "1.0", "chapter": "0.9", "section": "0.8"}.get(p["kind"], "0.5")
            alts = ""
            if len(sites) > 1:
                links = [(LANGS[o]["hreflang"], PAGE_SLUGS[o][p["id"]]) for o in sites if p["id"] in PAGE_SLUGS.get(o, {})]
                if len(links) > 1:
                    links.append(("x-default", PAGE_SLUGS["zh"].get(p["id"], p["slug"])))
                    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{SITE_URL}{s}"/>' for h, s in links)
            rows.append(f"  <url><loc>{SITE_URL}{p['slug']}</loc><lastmod>{p['updated']}</lastmod><priority>{pri}</priority>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def output_path(page: dict) -> Path:
    slug = page["slug"]
    return ROOT / slug if slug.endswith(".html") else ROOT / slug / "index.html"


def check_links(site: Site, page: dict, html_text: str) -> list[str]:
    """檢查站內連結都指得到東西。"""
    errors = []
    future = {site.ch_slug(c) for c in CH.values()} | {site.P + z["base"] for z in ZH_IDS.values() if z["kind"] != "404"}
    known = set(site.by_slug) | future | ALL_SLUGS
    planned = future - set(site.by_slug)
    base = page["slug"] if page["kind"] != "404" else ""
    for href in re.findall(r'(?:href|src)="([^"#?]*)(?:[#?][^"]*)?"', html_text):
        if not href or re.match(r"^(https?:|mailto:|data:|//)", href):
            continue
        if page["kind"] == "404" and href.startswith("/"):
            target = href[1:]
        else:
            parts = (base.rsplit("/", 1)[0].split("/") if "/" in base else []) + href.split("/")
            stack = []
            for seg in parts:
                if seg == "..":
                    if stack:
                        stack.pop()
                elif seg not in ("", "."):
                    stack.append(seg)
            target = "/".join(stack) + ("/" if href.endswith("/") or href in ("", "./") else "")
            if href in ("./",) or target == "/":
                target = ""
        if target in known or (ROOT / target).is_file():
            if target in planned:
                errors.append(f"（提醒）{page['name']}：連到尚未完成的頁面 {target}")
            continue
        errors.append(f"{page['name']}：站內連結找不到目標：{href}")
    return errors


def html_balance(name: str, text: str) -> list[str]:
    errors = []
    for tag in ("div", "figure", "details", "section", "ol", "ul", "table", "p", "aside", "article", "nav"):
        opens = len(re.findall(rf"<{tag}[\s>]", text))
        closes = len(re.findall(rf"</{tag}>", text))
        if opens != closes:
            errors.append(f"{name}：<{tag}> 開了 {opens} 個、關了 {closes} 個")
    return errors


# --------------------------------------------------------------------------
# 翻譯版和中文版要對得起來：同樣的圖解、同樣行數的程式碼、同樣的練習
# --------------------------------------------------------------------------
def viz_shape(body: str) -> list[tuple[str, list[int]]]:
    out = []
    for m in re.finditer(r'<figure class="viz[^"]*"[^>]*data-viz="([\w-]+)"[^>]*>(.*?)</figure>', body, re.S):
        n = [len(re.findall(r"<li[\s>]", ol)) for ol in re.findall(r'<ol class="code[^"]*"[^>]*>(.*?)</ol>', m.group(2), re.S)]
        out.append((m.group(1), n))
    return out


def placeholders(body: str) -> list[str]:
    return sorted(m.group(0) for m in re.finditer(r"\{\{([a-z]+)(?::([\w.\-]+))?\}\}", body) if m.group(1) not in ("link", "root"))


def parity_errors(page: dict, zh: dict | None) -> list[str]:
    name = page["name"]
    if zh is None:
        return [f"{name}：中文版沒有 id 為 {page['id']} 的頁面（翻譯版的 id 要和中文版相同）"]
    errors = []
    for key in ("kind", "chapter", "notebooks", "order"):
        if page.get(key) != zh.get(key):
            errors.append(f"{name}：front matter 的 {key} 要和中文版相同（中文版是 {zh.get(key)!r}）")
    if page["base"] != zh["base"]:
        errors.append(f"{name}：slug 要和中文版相同（{zh['base']}）")
    mine, theirs = viz_shape(page["body"]), viz_shape(zh["body"])
    if [v for v, _ in mine] != [v for v, _ in theirs]:
        errors.append(f"{name}：互動圖解要和中文版一樣、順序也一樣（中文版：{', '.join(v for v, _ in theirs) or '無'}）")
    else:
        for (v, a), (_, b) in zip(mine, theirs):
            if a != b:
                errors.append(f"{name}：圖解 {v} 旁的程式碼行數要和中文版相同（中文版 {b}，這裡 {a}），否則播放時會亮錯行")
    if placeholders(page["body"]) != placeholders(zh["body"]):
        errors.append(f"{name}：佔位符要和中文版相同（中文版：{' '.join(placeholders(zh['body'])) or '無'}）")
    for label, pattern in (("<h2>", r"<h2[\s>]"), ('<details class="exercise">', r'<details class="exercise')):
        a, b = len(re.findall(pattern, page["body"])), len(re.findall(pattern, zh["body"]))
        if a != b:
            errors.append(f"{name}：{label} 的數量要和中文版相同（中文版 {b} 個，這裡 {a} 個）")
    return errors


# --------------------------------------------------------------------------
# 主程式
# --------------------------------------------------------------------------
def active_langs() -> list[str]:
    """有內容的語言都會產生；ALGO_LANGS=zh,en 可以只產生指定的語言（例如日文版還在翻譯時）。"""
    langs = ["zh"] + [lang for lang in ("en", "ja") if any(pages_dir(lang).glob("*.html"))]
    only = [x.strip() for x in os.environ.get("ALGO_LANGS", "").split(",") if x.strip()]
    return [lang for lang in langs if not only or lang in only or lang == "zh"]


def resolve_targets(argv: list[str]) -> list[Path]:
    out = []
    for a in argv:
        if a.startswith("--"):
            continue
        p = Path(a)
        if "/" not in a or (not p.exists() and (PAGES_DIR / p.name).exists()):
            p = PAGES_DIR / p.name  # 只給檔名時，指的是中文版的頁面
        out.append(p.resolve())
    return out


def main(argv: list[str]) -> int:
    check_only = "--check" in argv
    if "--preview" in argv:
        out_dir = argv[argv.index("--preview") + 1]
        argv = [a for a in argv if a not in ("--preview", out_dir)]
        return _run(True, [], preview_dir=Path(out_dir))
    targets = resolve_targets(argv)
    if targets:
        check_only = True  # 只檢查指定的頁面（以及它們用到的筆記本）：其他人正在寫的頁面不會干擾你
    return _run(check_only, targets)


README_START = "<!-- 題目列表：由 tools/build.py 自動產生，請不要手動修改 -->"
README_END = "<!-- 題目列表結束 -->"


def update_problem_readmes(site: "Site") -> None:
    """依照網站章節的順序，重新產生 code/problems/*/README.md 裡的題目列表。"""
    set_lang("zh")
    by_slug = {pg["slug"]: pg for pg in site.pages}
    rank = {pg["slug"]: k for k, pg in enumerate(site.readable)}
    for judge in ("cpe", "leetcode"):
        readme = PROBLEMS / judge / "README.md"
        if not readme.exists():
            continue
        items = [it for it in site.problems if it["judge"] == judge]
        groups: dict[str, list[dict]] = {}
        for it in items:
            groups.setdefault((it["slugs"] or [""])[0], []).append(it)
        out = [README_START, ""]
        for slug in sorted(groups, key=lambda s: (rank.get(s, 999), s)):
            pg = by_slug.get(slug)
            name = (pg.get("nav") or pg.get("h1") or pg["title"]) if pg else "其他"
            label = f"{chapter_label(CH[pg['chapter']])} · {name}" if pg and pg.get("chapter") in CH else name
            out += [f"### {label}", "", "| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |", "| --- | --- | --- | --- | --- |"]
            for it in sorted(groups[slug], key=lambda i: i["num"]):
                fname = Path(it["file"]).name
                title = it["title"]
                if judge == "cpe":
                    m = re.match(r"UVa\s+(\d+)\s*[-–:]\s*(.*)", title)
                    num = f"[UVa {m.group(1)}]({it.get('url', '')})" if m else title
                    name_cell = m.group(2) if m else ""
                else:
                    m = re.match(r"(?:LeetCode\s+)?(\d+)\.\s*(.*)", title)
                    num = m.group(1) if m else ""
                    name_cell = f"[{m.group(2) if m else title}]({it.get('url', '')})"
                pages_cell = "、".join(
                    f"[{(by_slug[s].get('nav') or by_slug[s]['title'])}]({SITE_URL}{s})" for s in it["slugs"] if s in by_slug)
                out.append(f"| {num} | {name_cell} | {it.get('algo', '').replace('|', '／')} | {pages_cell} | [{fname}]({fname}) |")
            out.append("")
        out.append(README_END)
        block = "\n".join(out)
        text = readme.read_text("utf-8")
        if README_START in text and README_END in text:
            head, rest = text.split(README_START, 1)
            text = head + block + rest.split(README_END, 1)[1]
        else:
            m = re.search(r"^## 題目(?:列表|清單)\n", text, re.M)
            if not m:
                text = text.rstrip() + "\n\n## 題目列表\n\n" + block + "\n"
            else:
                nxt = re.search(r"^## ", text[m.end():], re.M)
                end = m.end() + nxt.start() if nxt else len(text)
                text = text[:m.end()] + "\n" + block + "\n\n" + text[end:].lstrip("\n")
        readme.write_text(text, "utf-8")


def _run(check_only: bool, targets: list[Path], preview_dir: Path | None = None) -> int:
    langs = active_langs()
    ACTIVE_LANGS[:] = langs
    errors: list[str] = []
    all_pages: dict[str, list[dict]] = {}
    for lang in langs:
        try:
            all_pages[lang] = load_pages(lang)
        except BuildError as e:
            print("✗", e)
            return 1

    # 指定了頁面時，只回報那些頁面（與它們的筆記本）的問題
    names: set[str] = set()
    for lang in langs:
        for p in all_pages[lang]:
            if p["src"].resolve() in targets:
                names.add(p["name"])
                names.update(f"{nb_rel_src(lang)}/{nb}.py" for nb in p.get("notebooks", []))
    if targets and not names:
        print("✗ 找不到指定的頁面：" + "、".join(str(t) for t in targets))
        return 1

    def mine(msg: str) -> bool:
        if not targets:
            return True
        return any(re.search(r"(^|（提醒）|：)" + re.escape(n) + "：", msg) or msg.startswith(n) for n in names)

    ZH_IDS.clear()
    ZH_IDS.update({p["id"]: p for p in all_pages["zh"]})
    for lang in langs:
        set_lang(lang)
        pages = all_pages[lang]
        errors += validate_pages(pages)
        for path in notebook_builder.sources(nb_src(lang)):
            try:
                notebook_builder.notebook(path, "exercise")
                notebook_builder.notebook(path, "solution")
            except Exception as e:  # noqa: BLE001
                errors.append(f"{nb_rel_src(lang)}/{path.name}：{e}")
        if lang != "zh":
            for p in pages:
                errors += parity_errors(p, ZH_IDS.get(p["id"]))
            have = {p["id"] for p in pages}
            missing = [z["name"] for z in all_pages["zh"] if z["id"] not in have and z["kind"] != "404"]
            if missing and not targets and preview_dir is None:
                errors.append(f"content/{lang}/pages：還有 {len(missing)} 頁沒有翻譯：{'、'.join(missing[:8])}{'……' if len(missing) > 8 else ''}")
        ALL_SLUGS.update(p.get("slug", "") for p in pages)

    if targets or preview_dir is not None:
        broken = {p["name"] for lang in langs for p in all_pages[lang]
                  if (preview_dir is not None or p["name"] not in names) and any(e.startswith(p["name"] + "：") for e in errors)}
        for lang in langs:
            all_pages[lang] = [p for p in all_pages[lang] if p["name"] not in broken]
        if preview_dir is not None:
            for e in errors:
                print("·", e)
            errors = []
        errors = [e for e in errors if mine(e)]
    if errors:
        print("\n".join("✗ " + e for e in errors))
        return 1

    PAGE_SLUGS.clear()
    for lang in langs:
        PAGE_SLUGS[lang] = {p["id"]: p["slug"] for p in all_pages[lang] if p["kind"] != "404"}

    sites: dict[str, Site] = {}
    rendered: dict[str, dict[str, str]] = {}
    warnings: list[str] = []
    for lang in langs:
        site = sites[lang] = Site(all_pages[lang], lang)
        rendered[lang] = {}
        for p in site.pages:
            for name in p["viz"]:
                if name not in site.viz_names:
                    errors.append(f"{p['name']}：找不到互動圖解 data-viz=\"{name}\"（請在 assets/viz/*.js 用 AlgoViz.register 註冊）")
            errors += html_balance(p["name"], p["body"])
        for p in site.pages:
            try:
                html_text = site.render(p)
            except BuildError as e:
                errors.append(str(e))
                continue
            rendered[lang][p["id"]] = html_text
            if "{{" in html_text:
                errors.append(f"{p['name']}：還有沒有展開的佔位符")
            if "&lt;span class=&quot;tok-" in html_text or html_text.count('class="codeblock"') != len(
                    re.findall(r'<figure class="codeblock"[^>]*>(?:(?!</figure>).)*</figure>', html_text, re.S)):
                errors.append(f"{p['name']}：程式碼區塊被重複處理了（看得到 <span> 標籤，或是區塊裡又包了一個區塊）")
            for msg in check_links(site, p, html_text):
                (warnings if msg.startswith("（提醒）") else errors).append(msg)
        warnings += site.notes

    if preview_dir is not None:
        return write_preview(sites, rendered, preview_dir, warnings + errors)

    errors, warnings = [e for e in errors if mine(e)], [w for w in warnings if mine(w) or not targets]
    if targets:
        warnings = [w for w in warnings if mine(w)]
    for w in sorted(set(warnings)):
        print("·", w)
    if errors:
        print("\n".join("✗ " + e for e in errors))
        return 1

    counts = "、".join(f"{LANGS[lang]['short']} {len(sites[lang].pages)} 頁" for lang in langs)
    nbs = sum(len(notebook_builder.sources(nb_src(lang))) for lang in langs)
    if check_only:
        print(f"✓ 檢查通過：{counts}、{nbs} 本筆記本、{len(sites['zh'].problems)} 份題解")
        return 0

    for lang in langs:
        notebook_builder.build_all(nb_src(lang), nb_out(lang))
        for p in sites[lang].pages:
            out = output_path(p)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(rendered[lang][p["id"]], "utf-8")
        set_lang(lang)
        (ROOT / "assets" / search_index_name(lang)).write_text(
            json.dumps(sites[lang].search_index(), ensure_ascii=False, separators=(",", ":")), "utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(sites), "utf-8")
    update_problem_readmes(sites["zh"])
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /content/\nDisallow: /tools/\n\nSitemap: {SITE_URL}sitemap.xml\n", "utf-8")
    print(f"✓ 完成：{counts}、{nbs} 本筆記本、sitemap、搜尋索引")
    return 0


def search_index_name(lang: str) -> str:
    return "search-index.json" if lang == "zh" else f"search-index.{lang}.json"


def write_preview(sites: dict[str, Site], rendered: dict[str, dict[str, str]], out_dir: Path, notes: list[str]) -> int:
    """寫作期間的預覽：跳過有問題的頁面，輸出到另一個資料夾，不碰正式的網站檔案。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    assets = out_dir / "assets"
    if assets.is_symlink():
        assets.unlink()  # 舊版預覽整個連到正式的 assets/，搜尋索引會寫回網站
    assets.mkdir(exist_ok=True)
    for item in (ROOT / "assets").iterdir():
        if item.name.startswith("search-index"):
            continue
        link = assets / item.name
        if not link.exists() and not link.is_symlink():
            link.symlink_to(item)
    written = 0
    for lang, site in sites.items():
        for p in site.pages:
            if p["id"] not in rendered[lang]:
                continue
            target = out_dir / (p["slug"] if p["slug"].endswith(".html") else p["slug"] + "index.html")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(rendered[lang][p["id"]], "utf-8")
            written += 1
        set_lang(lang)
        target = assets / search_index_name(lang)
        if target.is_symlink():
            target.unlink()
        target.write_text(json.dumps(site.search_index(), ensure_ascii=False, separators=(",", ":")), "utf-8")
    for n in sorted(set(notes)):
        print("·", n)
    print(f"預覽：寫入 {written} 頁到 {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
