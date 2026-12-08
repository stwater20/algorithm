#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「演算法，慢慢來」靜態網站產生器

用法：
    python3 tools/build.py

讀取 content/ 裡每一頁的內文片段，套上共用版型（標頭、側欄、上下篇導覽、
SEO 標籤與結構化資料），輸出成 HTML 到專案根目錄，讓 GitHub Pages 直接提供。
同時產生 sitemap.xml。只使用 Python 標準函式庫，不需要安裝任何套件。

新增一篇文章：
    1. 在 content/ 新增一個 .html 內文片段
    2. 在下方 PAGES 加上一筆設定（順序就是學習順序）
    3. 重新執行本程式
"""
from __future__ import annotations

import datetime
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

SITE_NAME = "演算法，慢慢來"
SITE_TAGLINE = "用看得見的方式，溫柔地學演算法"
SITE_URL = "https://algorithm.sectools.tw/"
BASE_PATH = "/"
REPO_URL = "https://github.com/stwater20/algorithm"
LANG = "zh-Hant-TW"
TODAY = datetime.date.today().isoformat()

PAGES = [
    {
        "slug": "",
        "src": "home.html",
        "kind": "home",
        "title": "演算法，慢慢來｜用互動視覺化溫柔學習演算法",
        "desc": "一個用互動動畫與溫柔文字解說演算法的學習網站。從時間複雜度、排序、二分搜尋，到廣度優先搜尋與 Dijkstra 最短路徑，每一步都能自己操作、慢慢看懂。",
    },
    {
        "slug": "basics/big-o/",
        "src": "big-o.html",
        "kind": "article",
        "section": "入門",
        "nav": "時間複雜度",
        "h1": "時間複雜度：用直覺理解「快」與「慢」",
        "title": "時間複雜度與 Big-O 入門：互動圖解",
        "desc": "用生活化的例子與互動工具理解時間複雜度與 Big-O 記號：為什麼要數步驟而不是計時、O(n log n) 和 O(n²) 差在哪裡，以及資料量變大時各種演算法需要多少時間。",
        "card": "怎麼說一個方法比較快？從數步驟開始，建立對 Big-O 的直覺。",
    },
    {
        "slug": "sorting/bubble-sort/",
        "src": "bubble-sort.html",
        "kind": "article",
        "section": "排序",
        "nav": "泡沫排序",
        "h1": "泡沫排序（Bubble Sort）",
        "title": "泡沫排序 Bubble Sort 視覺化教學：原理、虛擬碼與時間複雜度",
        "desc": "透過互動動畫一步一步看懂泡沫排序：相鄰元素如何比較與交換、為什麼最大的數字會浮到最後、提早結束的小技巧，以及 O(n²) 時間複雜度與穩定性。",
        "card": "一次只看相鄰的兩個數字，讓大的慢慢浮到最後面。",
    },
    {
        "slug": "sorting/insertion-sort/",
        "src": "insertion-sort.html",
        "kind": "article",
        "section": "排序",
        "nav": "插入排序",
        "h1": "插入排序（Insertion Sort）",
        "title": "插入排序 Insertion Sort 視覺化教學：像整理撲克牌一樣排序",
        "desc": "用整理撲克牌的直覺理解插入排序，搭配可逐步播放的動畫與虛擬碼，說明它在資料幾乎排好時為何特別快、最壞情況的 O(n²)，以及實務上的用途。",
        "card": "像整理手上的撲克牌，把每張牌插進它該在的位置。",
    },
    {
        "slug": "sorting/merge-sort/",
        "src": "merge-sort.html",
        "kind": "article",
        "section": "排序",
        "nav": "合併排序",
        "h1": "合併排序（Merge Sort）",
        "title": "合併排序 Merge Sort 視覺化教學：分治法與 O(n log n)",
        "desc": "從「先拆開、再合起來」的分治想法出發，用互動動畫看懂合併排序的遞迴與合併過程，並理解它為什麼在任何情況下都是 O(n log n)。",
        "card": "先拆成小份、再兩兩合併，穩定又可靠的分治法。",
    },
    {
        "slug": "sorting/quick-sort/",
        "src": "quick-sort.html",
        "kind": "article",
        "section": "排序",
        "nav": "快速排序",
        "h1": "快速排序（Quick Sort）",
        "title": "快速排序 Quick Sort 視覺化教學：基準點與分割",
        "desc": "用互動動畫看懂快速排序如何選擇基準點（pivot）並分割陣列，理解平均 O(n log n) 與最壞 O(n²) 的原因，以及隨機選擇基準點的小技巧。",
        "card": "選一個基準點，讓比它小的站左邊、其他的站右邊。",
    },
    {
        "slug": "searching/binary-search/",
        "src": "binary-search.html",
        "kind": "article",
        "section": "搜尋",
        "nav": "二分搜尋",
        "h1": "二分搜尋（Binary Search）",
        "title": "二分搜尋 Binary Search 視覺化教學：每次把範圍縮小一半",
        "desc": "用猜數字遊戲的直覺理解二分搜尋，透過互動動畫觀察 lo、mid、hi 如何移動，並了解它的前提條件、O(log n) 的效率與常見的邊界錯誤。",
        "card": "在排好的資料裡，每猜一次就排除一半的可能。",
    },
    {
        "slug": "graph/bfs/",
        "src": "bfs.html",
        "kind": "article",
        "section": "圖論",
        "nav": "廣度優先搜尋",
        "h1": "廣度優先搜尋（BFS）",
        "title": "廣度優先搜尋 BFS 視覺化教學：在迷宮裡找最短路徑",
        "desc": "在可以自己畫牆壁的迷宮裡，看廣度優先搜尋像水波一樣一圈圈擴散，理解佇列的角色、為什麼 BFS 能找到最短路徑，以及 O(V + E) 的時間複雜度。",
        "card": "像水波一樣一圈圈往外擴散，在迷宮裡找出最短的路。",
    },
    {
        "slug": "graph/dijkstra/",
        "src": "dijkstra.html",
        "kind": "article",
        "section": "圖論",
        "nav": "Dijkstra 最短路徑",
        "h1": "Dijkstra 最短路徑演算法",
        "title": "Dijkstra 最短路徑演算法視覺化教學",
        "desc": "用互動圖解看懂 Dijkstra 演算法如何在有距離的地圖上找出最短路徑：每次選擇目前最近的點、鬆弛（relax）相鄰的邊，以及為什麼邊的長度不能是負數。",
        "card": "路有長有短時，每次先確定目前最近的那個地方。",
    },
    {
        "slug": "about/",
        "src": "about.html",
        "kind": "about",
        "nav": "關於本站",
        "h1": "關於這個網站",
        "title": "關於本站",
        "desc": "關於「演算法，慢慢來」：網站的初衷、內容的原則、使用的技術，以及如何給我們回饋。",
    },
    {
        "slug": "404.html",
        "src": "404.html",
        "kind": "404",
        "h1": "這一頁好像迷路了",
        "title": "找不到這一頁",
        "desc": "找不到你要的頁面。",
    },
]

ARTICLES = [p for p in PAGES if p["kind"] == "article"]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def depth(slug: str) -> int:
    return slug.count("/")


def make_href(page: dict):
    """回傳一個函式：把「相對於網站根目錄的路徑」轉成這一頁可用的連結。"""
    if page["kind"] == "404":
        # 404 頁可能出現在任何網址下，所以用絕對路徑。
        return lambda to: BASE_PATH + to
    prefix = "../" * depth(page["slug"])
    return lambda to: (prefix + to) or "./"


def json_ld(data) -> str:
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>'


def structured_data(page: dict) -> str:
    url = SITE_URL + page["slug"]
    website = {
        "@type": "WebSite",
        "@id": SITE_URL + "#website",
        "name": SITE_NAME,
        "description": SITE_TAGLINE,
        "url": SITE_URL,
        "inLanguage": LANG,
    }
    if page["kind"] == "home":
        return json_ld({"@context": "https://schema.org", **website})
    graph = [
        {
            "@type": "TechArticle" if page["kind"] == "article" else "AboutPage",
            "headline": page["h1"],
            "description": page["desc"],
            "url": url,
            "inLanguage": LANG,
            "dateModified": TODAY,
            "isPartOf": {"@id": SITE_URL + "#website"},
            "isAccessibleForFree": True,
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "首頁", "item": SITE_URL},
                {"@type": "ListItem", "position": 2, "name": page["nav"], "item": url},
            ],
        },
        website,
    ]
    if page["kind"] == "article":
        graph[0]["educationalLevel"] = "入門"
        graph[0]["about"] = page["nav"]
    return json_ld({"@context": "https://schema.org", "@graph": graph})


def head(page: dict, href) -> str:
    kind = page["kind"]
    title = page["title"] if kind == "home" else f'{page["title"]}｜{SITE_NAME}'
    url = SITE_URL + page["slug"]
    has_viz = 'class="viz"' in (CONTENT / page["src"]).read_text("utf-8")
    lines = [
        "<!DOCTYPE html>",
        f'<html lang="{LANG}">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{esc(title)}</title>",
        f'<meta name="description" content="{esc(page["desc"])}">',
    ]
    if kind == "404":
        lines.append('<meta name="robots" content="noindex">')
    else:
        lines += [
            f'<link rel="canonical" href="{esc(url)}">',
            f'<meta property="og:type" content="{"website" if kind == "home" else "article"}">',
            f'<meta property="og:site_name" content="{esc(SITE_NAME)}">',
            f'<meta property="og:title" content="{esc(page.get("h1", SITE_NAME))}">',
            f'<meta property="og:description" content="{esc(page["desc"])}">',
            f'<meta property="og:url" content="{esc(url)}">',
            '<meta property="og:locale" content="zh_TW">',
            '<meta name="twitter:card" content="summary">',
        ]
    lines += [
        '<meta name="theme-color" content="#fbfaf7" media="(prefers-color-scheme: light)">',
        '<meta name="theme-color" content="#141614" media="(prefers-color-scheme: dark)">',
        f'<link rel="icon" href="{href("assets/favicon.svg")}" type="image/svg+xml">',
        f'<link rel="stylesheet" href="{href("assets/style.css")}">',
    ]
    if has_viz:
        lines.append(f'<script src="{href("assets/viz.js")}" defer></script>')
    if kind != "404":
        lines.append(structured_data(page))
    lines.append("</head>")
    return "\n".join(lines)


def header(href) -> str:
    return f"""<a class="skip" href="#main">跳到主要內容</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{href('')}">{esc(SITE_NAME)}</a>
    <nav class="site-nav" aria-label="主要導覽">
      <a href="{href('')}#topics">全部主題</a>
      <a href="{href('about/')}">關於</a>
    </nav>
  </div>
</header>"""


def footer(href) -> str:
    year = datetime.date.today().year
    return f"""<footer class="site-footer">
  <div class="wrap">
    <p>{esc(SITE_NAME)} · {esc(SITE_TAGLINE)}</p>
    <p>本站的文字、圖解與程式碼皆為原創撰寫。<a href="{REPO_URL}">在 GitHub 上查看原始碼</a> · <a href="{href('about/')}">關於本站</a></p>
    <p class="fine">© {year} {esc(SITE_NAME)}</p>
  </div>
</footer>"""


def grouped_articles():
    groups: dict[str, list[dict]] = {}
    for p in ARTICLES:
        groups.setdefault(p["section"], []).append(p)
    return groups


def sidebar(page: dict, href) -> str:
    parts = ['<aside class="sidebar">', '<nav aria-label="章節目錄">', '<p class="sidebar-title">章節目錄</p>']
    for section, items in grouped_articles().items():
        parts.append(f'<div class="sidebar-group"><p>{esc(section)}</p><ul>')
        for p in items:
            cur = ' aria-current="page"' if p is page else ""
            parts.append(f'<li><a href="{href(p["slug"])}"{cur}>{esc(p["nav"])}</a></li>')
        parts.append("</ul></div>")
    cur = ' aria-current="page"' if page["kind"] == "about" else ""
    parts.append(f'<div class="sidebar-group"><ul><li><a href="{href("about/")}"{cur}>關於本站</a></li></ul></div>')
    parts += ["</nav>", "</aside>"]
    return "\n".join(parts)


def topics(href) -> str:
    parts = []
    for section, items in grouped_articles().items():
        parts.append(f'<div class="topic-group"><h3>{esc(section)}</h3><ul class="topic-list">')
        for p in items:
            parts.append(
                f'<li><a href="{href(p["slug"])}"><span class="t">{esc(p["nav"])}</span>'
                f'<span class="d">{esc(p["card"])}</span></a></li>'
            )
        parts.append("</ul></div>")
    return "\n".join(parts)


def pager(page: dict, href) -> str:
    if page["kind"] != "article":
        return ""
    i = ARTICLES.index(page)
    prev_p = ARTICLES[i - 1] if i > 0 else None
    next_p = ARTICLES[i + 1] if i + 1 < len(ARTICLES) else None
    cells = []
    if prev_p:
        cells.append(f'<a class="prev" href="{href(prev_p["slug"])}"><small>上一篇</small>{esc(prev_p["nav"])}</a>')
    else:
        cells.append(f'<a class="prev" href="{href("")}"><small>回到</small>首頁</a>')
    if next_p:
        cells.append(f'<a class="next" href="{href(next_p["slug"])}"><small>下一篇</small>{esc(next_p["nav"])}</a>')
    else:
        cells.append(f'<a class="next" href="{href("")}#topics"><small>都看完了</small>回到全部主題</a>')
    return '<nav class="pager" aria-label="上下篇">' + "".join(cells) + "</nav>"


def render(page: dict) -> str:
    href = make_href(page)
    body = (CONTENT / page["src"]).read_text("utf-8").strip()
    body = body.replace("{{topics}}", topics(href)).replace("{{root}}", href(""))
    kind = page["kind"]

    if kind in ("home", "404"):
        h1 = "" if kind == "home" else f"<h1>{esc(page['h1'])}</h1>\n"
        main = f"""<div class="layout layout-single">
<main id="main" class="{kind}">
<article class="prose">
{h1}{body}
</article>
</main>
</div>"""
    else:
        crumbs = [f'<li><a href="{href("")}">首頁</a></li>']
        if page.get("section"):
            crumbs.append(f"<li>{esc(page['section'])}</li>")
        crumbs.append(f'<li aria-current="page">{esc(page["nav"])}</li>')
        main = f"""<div class="layout">
<main id="main">
<nav class="crumbs" aria-label="目前位置"><ol>{''.join(crumbs)}</ol></nav>
<article class="prose">
<h1>{esc(page['h1'])}</h1>
{body}
</article>
{pager(page, href)}
</main>
{sidebar(page, href)}
</div>"""

    return "\n".join([head(page, href), "<body>", header(href), main, footer(href), "</body>", "</html>", ""])


def output_path(page: dict) -> pathlib.Path:
    slug = page["slug"]
    if slug.endswith(".html"):
        return ROOT / slug
    return ROOT / slug / "index.html"


def sitemap() -> str:
    rows = []
    for p in PAGES:
        if p["kind"] == "404":
            continue
        priority = "1.0" if p["kind"] == "home" else ("0.8" if p["kind"] == "article" else "0.4")
        rows.append(
            f"  <url><loc>{SITE_URL}{p['slug']}</loc><lastmod>{TODAY}</lastmod>"
            f"<priority>{priority}</priority></url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(rows)
        + "\n</urlset>\n"
    )


def main() -> None:
    for page in PAGES:
        out = output_path(page)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(page), "utf-8")
        print("wrote", out.relative_to(ROOT))
    (ROOT / "sitemap.xml").write_text(sitemap(), "utf-8")
    print("wrote sitemap.xml")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", "utf-8")
    print("wrote robots.txt")


if __name__ == "__main__":
    main()
