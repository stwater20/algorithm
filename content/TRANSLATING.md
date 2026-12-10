# 翻譯指南（英文版與日文版）

網站有三種語言。繁體中文是原稿，英文與日文是從中文翻譯過來的版本：

| 語言 | 頁面 | 筆記本原始檔 | 網址 |
| --- | --- | --- | --- |
| 繁體中文（原稿） | `content/pages/*.html` | `content/notebooks/*.py` | `/…` |
| English | `content/en/pages/*.html` | `content/en/notebooks/*.py` | `/en/…` |
| 日本語 | `content/ja/pages/*.html` | `content/ja/notebooks/*.py` | `/ja/…` |

介面文字（導覽列、側欄、頁尾、按鈕、「用 Python 寫寫看」的說明……）已經在 `tools/i18n.py` 翻好了，翻譯頁面時不用處理。
寫作規範（語氣、結構、原創性）仍以 `content/GUIDE.md` 為準，這份文件只補充翻譯時要注意的事。

## 1. 最重要的原則

1. **原創、不抄書。** 中文原稿是我們自己寫的，翻譯也要用自己的話。英文版特別要小心：不要把 CLRS 原書的英文句子、定義、定理編號、習題編號、圖號「回想」出來放進去，也不要用書中全大寫的程序名稱（例如 `MAX-HEAPIFY`、`RB-INSERT-FIXUP`）。日文版同樣不要照抄日文譯本（『アルゴリズムイントロダクション』）的文字。
2. **溫柔、好讀。** 保留中文版陪伴式的語氣：像一位耐心的學長姊在旁邊解釋。不要逐字直譯，要寫成那個語言的讀者讀起來自然的文章。
   - English：用 "you"，句子短一點，避免艱澀用語；第一次出現的術語用一句話解釋。美式拼寫（color、behavior）。
   - 日本語：です・ます調，やさしく丁寧に。專有名詞用日本常見的說法（ヒープ、優先度付きキュー、動的計画法、償却解析、赤黒木……）。標點用「、」「。」「」；數字、變數、程式碼用半形，前後可以留一個半形空格，和中文原稿一樣好讀。
3. **結構一模一樣。** 每一個 `<h2>`、`<details class="exercise">`、互動圖解、佔位符（`{{python}}`、`{{practice}}`、`{{sections}}`……）都要保留，順序也一樣。建置工具會比對，對不上就會報錯。
4. **不要改中文原稿。** 如果發現中文版有錯，寫在回報裡，由負責人處理。

## 2. 頁面（content/en/pages、content/ja/pages）

- 檔名和中文版相同（例如 `content/en/pages/heapsort.html`）。
- front matter：
  - **翻譯**：`title`、`desc`、`h1`、`nav`、`card`、`eyebrow`（如果有）。
  - **保持不變**：`id`、`kind`、`slug`（不要加 `en/`，建置時會自動加上）、`chapter`、`notebooks`、`order`。
  - 小節頁的 `en`（英文副標）：日文版保留英文；英文版可以保留（不會顯示）。
  - `title` 與 `desc` 要顧到搜尋：英文版放進大家會搜尋的英文說法（例如 "Heapsort Explained: Max-Heaps, Building a Heap and Priority Queues"）；日文版放進日文的說法（例如「ヒープソートをやさしく解説」）。`desc` 英文 50～320 字元，日文 40～200 字。
- 內文：
  - 站內連結一律用 `{{link:id}}`、`{{root}}`，建置時會自動指向同一個語言的頁面。不要手寫 `/en/...`。
  - 只在中文讀者才懂的說法（例如台灣的 CPE 檢定、注音、夜市）要改寫成那個語言的讀者也懂的說法，或加一句說明；例子的「數字」保持不變。
  - 互動圖解 `<figure class="viz" data-viz="…">` 裡的文字（`<figcaption>`、沒開 JavaScript 時的說明）要翻譯；`data-*` 屬性不要動。
  - **圖解旁的程式碼 `<ol class="code">`：一行都不能多、不能少**。只翻譯註解和字串，程式本身不變（建置時會編譯檢查，並比對行數；行數不同，播放時就會亮錯行）。
  - `<pre><code class="language-python">` 的範例程式：翻譯註解與字串，確認仍然可以執行。
- 給姊妹站（sectools.tw、research.sectools.tw……）的連結保留；英文、日文版可以註明它們是中文網站（例如 "(in Chinese)"、「（中国語）」）。

## 3. 筆記本（content/en/notebooks、content/ja/notebooks）

- 檔名和中文版相同；`_check.py` 已經翻好了，直接 `# %% [include] _check.py`。
- 翻譯 Markdown 格子、註解、docstring、`print` 的文字。程式邏輯、函式名稱、測試資料、`# %% site` 標記、`### BEGIN/END SOLUTION`、`### BEGIN/END EXERCISE` 都保持不變。
- 開頭的「搭配網站文章」連結改成那個語言的網址（`https://algorithm.sectools.tw/en/...`、`https://algorithm.sectools.tw/ja/...`）。
- 自己寫的 `print` 不要用到失敗訊息的字樣（英文："is not finished yet"、"Almost there"；日文：「まだ完成していません」「あと少し」），測試會把它們當成失敗。

## 4. 互動圖解（assets/viz.js、assets/viz/*.js）

三種語言共用同一份 JavaScript。所有給讀者看的文字都改寫成：

```js
V.L('中文原文', 'English text', '日本語のテキスト')
```

- 中文那一份**一個字都不能改**（中文網站必須和現在完全一樣）。
- 三種文字都要給，少一個執行時就會丟出錯誤。
- 包含：每一步的說明（`msg`）、圖例、按鈕、欄位名稱、`aria-label`、表格標題、節點上的文字（例如「起」「終」）。
- 範本字串照樣可以用變數：``V.L(`比較 ${a} 和 ${b}`, `Compare ${a} and ${b}`, `${a} と ${b} を比較`)``。
- 數字格式用 `V.locale`（不要寫死 `'zh-TW'`）：`n.toLocaleString(V.locale)`。
- 如果某段文字是拿來比對的（例如用中文字當 key），先確認改寫後邏輯不變。
- 程式碼註解不用翻譯。

## 5. 檢查

```bash
python3 tools/build.py --check content/en/pages/heapsort.html     # 頁面：結構對照、連結、佔位符
python3 tools/check_viz.py heap                                     # 圖解：三種語言都跑一次（英文版不能出現中日文）
python3 tools/check_notebooks.py --lang=en ch06                     # 筆記本：解答版要全部通過，練習版不能當掉
python3 tools/build.py --preview /tmp/某個資料夾                    # 寫到另一個資料夾，用瀏覽器看看
```

連到「還沒翻譯的頁面」只會出現（提醒），不算錯誤；所有頁面翻完之後就會消失。
