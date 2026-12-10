# 寫作與開發指南

這份指南寫給所有為「演算法，慢慢來」（https://algorithm.sectools.tw）撰寫內容的人。
網站是《Introduction to Algorithms》（CLRS）第四版全書的**溫柔導讀**：每一章一頁，
有原創的中文解說、可以操作的互動圖解、可以在自己電腦上執行的 Jupyter 筆記本（練習版＋解答版），
以及相關的 CPE / LeetCode 題解。

網站另有英文版（`/en/`）與日文版（`/ja/`），都是從這份中文原稿翻譯的。新增或修改中文頁面之後，
英文版、日文版也要跟著更新，規範請看 [`content/TRANSLATING.md`](TRANSLATING.md)。

---

## 1. 法律與授權（最重要，請先讀）

- **不可以複製 CLRS 的任何文字、圖、虛擬碼、習題、問題（Problems）或它們的解答。**
  我們只用「主題」：演算法本身不受著作權保護，但書的文字表達受保護。
  - 解說、比喻、例子、圖解的資料、虛擬碼、習題，全部要自己重新寫。
  - 虛擬碼用我們自己的風格（見 §4.6），不要照抄書上的 `MAX-HEAPIFY(A, i)` 那種排版與變數順序。
  - 不要寫「CLRS 習題 6.1-3 的解答」這種東西。可以寫「對應第 6 章」這種事實性的對照。
  - 不要貼書的頁碼、圖號、定理編號。
- 不可以複製 LeetCode / UVa / 任何網站的題目敘述、範例輸入輸出。用自己的一兩句話描述題意，測資全部自己出。
- 不可以複製維基百科或其他教學網站的文字。可以參考概念，但要用自己的話寫。
- 不使用任何外部程式庫、字型、CDN、圖片。全站只有我們自己寫的 HTML、CSS、JavaScript。
- 名詞第一次出現時，用「中文（English）」的形式，例如「堆積（heap）」。

## 2. 語氣與用詞

網站的承諾是「讓人看了不會不舒服」。請像一位很有耐心的學長姐在旁邊陪讀：

- 一律使用**台灣繁體中文**與台灣慣用的術語（陣列、鏈結串列、遞迴、佇列、堆疊、雜湊、指標、函式、物件、資料結構、時間複雜度、程式碼、記憶體……）。
  不要用簡體或中國大陸用語（數組、鏈表、遞歸、隊列、棧、哈希、指針、函數→函式、對象、內存、代碼）。
- 用「你」稱呼讀者。句子可以長一點，把「為什麼」說清楚。**敘述要長、要細**：每一章至少 3500 字以上的中文正文（不含程式碼），
  重要的觀念用比喻先建立直覺，再給精確的說法，最後用一個小例子走一遍。
- **禁止**：「顯然」、「很簡單」、「眾所周知」、「易證」、「留給讀者」、「這都不會？」這類會讓人有壓力的字眼。
  難的地方就老實說「這裡比較抽象，我們慢慢來」。
- 數學證明可以寫，但要先講直覺，再寫證明，並且在證明前提醒「第一次讀可以先跳過」。
- 不用 emoji 當裝飾（筆記本裡的 ✏️、✓ 等提示符號例外）。

## 3. 一頁的檔案格式

每一頁是 `content/pages/` 裡的一個 `.html` 檔（只有內文片段，不含 `<html>`、`<head>`、`<h1>`）。
檔案開頭是一段 HTML 註解，裡面放 **JSON**（不能有註解、不能有結尾逗號）：

```html
<!--
{
  "id": "ch06",
  "kind": "chapter",
  "chapter": "ch06",
  "slug": "sorting/heapsort/",
  "title": "堆積排序 Heapsort 視覺化教學：最大堆積、建堆與優先佇列",
  "h1": "堆積排序（Heapsort）",
  "nav": "堆積排序",
  "desc": "搜尋引擎看到的描述，60～160 字，自然地帶到這一章的重點關鍵字……",
  "card": "一句話摘要，會出現在首頁目錄卡片與搜尋結果。",
  "notebooks": ["ch06-heapsort"]
}
-->
<p class="lede">……</p>
```

| 欄位 | 說明 |
|---|---|
| `id` | 章：`ch06`、補充章：`ext-fib`、附錄：`appA`。小節：`ch02-insertion-sort` 這種形式。 |
| `kind` | `chapter`（一章的主頁）或 `section`（掛在某一章底下的小節頁）。 |
| `chapter` | 所屬章的 id（章自己也要寫）。 |
| `slug` | 網址。**章的 slug 已經在 `tools/build.py` 的 `CHAPTERS` 固定好，必須一致。** |
| `title` | `<title>` 用，可以比較長、包含搜尋關鍵字。 |
| `h1` | 頁面大標題，例如「堆積排序（Heapsort）」。 |
| `nav` | 側欄與卡片用的短標題（2～8 個字）。 |
| `desc` | meta description，40～200 字。 |
| `card` | 一句話摘要（20～40 字）。 |
| `notebooks` | 這一頁的筆記本檔名（不含副檔名），對應 `content/notebooks/<名稱>.py`。 |
| `order` | （小節才需要）同一章底下小節的順序，整數。 |
| `en` | （小節可選）英文名稱。 |

檔名用 slug 最後一段，例如 `content/pages/heapsort.html`、`content/pages/hash-tables.html`。

### 3.1 全書章節與網址

完整清單在 `tools/build.py` 的 `CHAPTERS`（第四版章號；補充章節來自第三版）。連到其他章時，請用佔位符
`{{link:ch12}}`（會變成正確的相對網址），例如 `<a href="{{link:ch12}}">二元搜尋樹</a>`；
連到小節用它的 id：`{{link:ch20-bfs}}`。連到首頁目錄用 `{{root}}#contents`。
連到還沒寫好的章節沒關係，檢查工具只會給「提醒」。

已經存在、可以連過去的頁面：`ch02-insertion-sort`、`ch02-merge-sort`、`ch02-bubble-sort`、`ch02-binary-search`、
`ch03`（漸近符號）、`ch07`（快速排序）、`ch20-bfs`、`ch22-dijkstra`。

### 3.2 建議的內文結構

不是硬性規定，但請盡量照這個順序，讓全站讀起來一致：

1. `<p class="lede">` 開場：這一章要解決什麼問題、為什麼值得學。2～4 句。
2. `<h2>先從一個畫面開始</h2>`（或類似）：生活化的比喻，建立直覺。
3. 一個或多個 `<h2>`：每個重要演算法／資料結構一節。內容依序是直覺 → 互動圖解 → 一步一步拆解 → 正確性（為什麼對）→ 時間與空間。
4. 複雜度整理表（`.table-wrap` 包住的 `<table>`）。
5. `{{python}}`：自動插入「用 Python 寫寫看」一節（從筆記本節錄程式碼，附練習版／解答版下載按鈕）。標題是自動產生的，**不要**自己再寫 `<h2>`。
6. `<h2>小練習</h2>`：3～6 題 `details.exercise`，答案要完整、溫柔、有推導過程。題目全部自己出。
7. `{{practice}}`：自動插入「解題練習」（有題解的話才會出現）。
8. `<h2>接下來</h2>`：一小段話，連到下一章或相關章節。

`<h2>` 會自動產生右側的「本頁閱讀路線」，所以標題要短（4～14 字）。小標用 `<h3>`。
**不要**在 `<h2>` 裡放連結或複雜標記。

### 3.3 可以用的 HTML 元件

| 用途 | 寫法 |
|---|---|
| 開場段落 | `<p class="lede">…</p>` |
| 小提醒 | `<div class="note">…</div>` |
| 重點／定義／常見錯誤／想一想 | `<aside class="callout key"><p class="callout-title">重點</p><p>…</p></aside>`，variant：`key`、`def`（定義）、`warn`（常見錯誤）、`think`（想一想） |
| 數學式（獨立一行） | `<div class="formula">T(<var>n</var>) = 2T(<var>n</var>/2) + Θ(<var>n</var>)</div>` |
| 行內變數 | `<var>n</var>`，上下標用 `<sup>`、`<sub>`，例如 <code>&lt;var&gt;n&lt;/var&gt;&lt;sup&gt;2&lt;/sup&gt;</code>、`log<sub>2</sub>` |
| 表格 | `<div class="table-wrap"><table><thead>…</thead><tbody>…</tbody></table></div>` |
| 程式碼區塊 | `<pre data-title="heap.py"><code class="language-python">…（要 HTML 跳脫 &lt; &gt; &amp;）…</code></pre>`，建置時會自動上色並加上「複製」按鈕 |
| 行內程式碼 | `<code>heapq.heappush</code>` |
| 小練習 | `<details class="exercise"><summary>題目</summary><p>答案……</p></details>` |
| 本章小節卡片 | `{{sections}}`（只有底下有小節的章需要，例如第 2、20、22 章） |
| 步驟清單 | 一般的 `<ol>` / `<ul>` |
| 靜態圖（SVG） | `<figure class="diagram"><svg viewBox="…" role="img" aria-label="…">…</svg><figcaption>說明</figcaption></figure>`，顏色只用 `currentColor` 或 CSS 變數（見 §4.4） |

數學符號直接用 Unicode：Θ Ω ω ≤ ≥ ≠ ≈ ∞ ∑ ∏ ⌊ ⌋ ⌈ ⌉ → ← ∈ ∉ ⊆ ∪ ∩ ∅ √ · × − （減號用 U+2212 「−」）。
不要用 LaTeX、MathJax。

## 4. 互動圖解

每一章**至少一個**、最好兩三個可以操作的圖解。圖解是這個網站最重要的價值：
讓讀者可以按「下一步」一格一格看，每一步都有一句溫柔的中文說明，旁邊 Python 程式碼對應的那一行會亮起來。

### 4.1 HTML

```html
<figure class="viz" data-viz="heap-sort">
  <div class="viz-stage"></div>
  <p class="viz-msg" aria-live="polite">準備好了的話，按下「播放」，或是用「下一步」一格一格慢慢看。</p>
  <ol class="code" aria-label="堆積排序的 Python 程式碼">
<li>def heap_sort(a):</li>
<li>    n = len(a)</li>
<li>    for i in range(n // 2 - 1, -1, -1):</li>
<li>        sift_down(a, i, n)  # 由下往上整理成堆積</li>
<li>    ……</li>
  </ol>
  <noscript><p>這個互動圖解需要開啟 JavaScript 才能播放，不過下面的文字說明一樣完整。</p></noscript>
</figure>
```

- `data-viz` 的名稱全站唯一，用小寫英文與連字號，建議加上章的主題，例如 `heap-build`、`bst-insert`、`lcs-table`。
- `ol.code` 裡每個 `<li>` 是一行真正的 Python（四個空白縮排、索引從 0 開始、不要用跨行字串、`<` `>` `&` 要跳脫），全部接起來必須能編譯；建置時會自動上色並用 `compile()` 檢查。沒有程式碼的圖解（例如純粹的資料結構操作）可以省略 `ol.code`。frame 的 `line` 是從 1 開始數的行號，0 代表不亮任何一行。
- 不想要播放器、只想要即時互動（拖拉滑桿、點按）的圖解也可以，自己在 setup 裡處理就好（參考 `assets/viz.js` 的 `setupGrowth`）。

### 4.2 JavaScript：放在 `assets/viz/<你的檔名>.js`

每個檔案是一個獨立的 IIFE，透過 `window.AlgoViz`（下面簡稱 `V`）註冊。建置程式會自動掃描 `register('名稱'`，
需要這個圖解的頁面才會載入你的檔案。**不要修改 `assets/viz.js`**（核心），需要新功能請在自己的檔案裡寫。

```js
(() => {
  'use strict';
  const V = window.AlgoViz;

  // 1. 純函式：把演算法完整跑一次，記錄每一步。不能碰 DOM。
  function heapSortFrames(input) {
    const a = input.slice(), F = [];
    const snap = (o) => F.push({ arr: a.slice(), ...o });
    snap({ line: 1, msg: '這是一排還沒整理過的數字。' });
    // ……
    return F;
  }

  // 2. setup：把 figure 接上畫面與播放器
  function setup(fig) {
    const player = V.mount(fig, (stage) => V.bars(stage), [['compare', '正在比較'], ['sorted', '已經就位']]);
    const run = (data) => player.load(heapSortFrames(data));
    player.extra.append(V.button('換一組隨機數字', () => run(randomData())));
    run(randomData());
  }

  // 3. 註冊，第三個參數是 selftest：回傳一串（或多串）frames，供離線檢查
  V.register('heap-sort', setup, () => [heapSortFrames([5, 1, 4, 2, 8]), heapSortFrames([1])]);
})();
```

一個 frame 就是一個普通物件：`msg`（這一步的說明，**必填**，溫柔、完整的一兩句話）、`line`（虛擬碼行號），
以及 renderer 需要的資料。frames 要能自由往前往後跳，所以每個 frame 都要存「完整的狀態快照」（複製陣列），不要存差異。

### 4.3 核心提供的工具（`V.*`）

| 工具 | 說明 |
|---|---|
| `V.L('中文', 'English', '日本語')` | **所有給讀者看的文字都要用它**（說明、圖例、按鈕、標籤）。三種語言都要給，否則會丟出錯誤；網頁的 `<html lang>` 決定顯示哪一種。數字格式用 `n.toLocaleString(V.locale)`。 |
| `V.mount(fig, makeRenderer, legendItems, opts)` | 最常用。建立圖例與播放器，回傳 `player`。`opts.speed` 0～4（預設 2）。 |
| `player.load(frames)` | 載入一串 frames 並回到第一步。 |
| `player.extra` | 放額外按鈕／輸入框的容器（在播放控制列下方）。 |
| `V.bars(stage)` | 長條圖。frame：`arr`、`compare`、`swap`、`sorted`（索引陣列）、`key`、`pivot`（單一索引）、`range: [lo, hi]`（範圍外變淡）、`marks: {索引: '小字'}`、`states: {索引: '狀態'}`（直接指定，優先） |
| `V.cells(stage, {index, indexBase})` | 一排格子（陣列、雜湊表槽、佇列）。frame：`cells` 或 `arr`、`states: {索引: '狀態'}`、`marks: {索引: '小字'}`、`range`、`indexLabels` |
| `V.matrix(stage, {rowLabels, colLabels, corner, caption})` | 表格（DP 表、距離矩陣、矩陣運算）。frame：`grid`（二維陣列，`null` 顯示空白，`Infinity` 顯示 ∞）、`states: {'r,c': '狀態'}`、`rowStates`、`colStates`、`rowLabels`、`colLabels` |
| `V.graph(stage, spec)` | 點和邊的圖。`spec = { width, height, nodes: [{id, x, y, label?, sub?: 'above'/'below'}], edges: [{u, v, w?, directed?, bend?}], directed?, r?, label }`。frame：`node: {id: '狀態'}`、`nodeSub: {id: '小字'}`、`nodeLabel`、`edge: {邊的索引: '狀態'}`、`edgeLabel: {邊的索引: '文字'}`。兩點之間有來回兩條有向邊時，給其中一條 `bend: 18` 讓它彎曲。 |
| `V.tree(stage, {binary, gapX, gapY, r, label, empty})` | 樹或森林。frame：`tree`（根節點）或 `forest`（根節點陣列）。節點：`{label, cls?, sub?, edgeCls?, edgeLabel?, children?: [...]}`。`binary: true` 時 `children` 固定是 `[左, 右]`（可以是 `null`），會依中序排好位置。label 比較長（例如 B 樹的 `"10 · 20 · 30"`）會自動變成圓角矩形。 |
| `V.legend(fig, [['狀態', '說明'], ...])` | 圖例（`mount` 已經幫你呼叫）。 |
| `V.el(tag, cls, text)`、`V.button(label, onClick)`、`V.field(label, control)` | 建立元素、按鈕、帶標籤的輸入框。 |
| `V.svg(tag, attrs, parent)` | 建立 SVG 元素。 |
| `V.rand(lo, hi)`、`V.shuffle(a)`、`V.span(lo, hi)`、`V.narrow()` | 亂數、洗牌、`[lo..hi]` 陣列、是否是手機窄螢幕（資料量請在窄螢幕縮小）。 |

同一個 figure 也可以放兩個 renderer（例如上面一棵樹、下面一排陣列）：自己在 `.viz-stage` 裡建立兩個 `div`，
分別交給 `V.tree(div1)`、`V.cells(div2)`，再用 `new V.Player(fig, (f) => { r1(f); r2(f); })` 組起來，
記得先呼叫 `V.legend(fig, ...)` 並給 `.viz-stage` 加上 `aria-hidden="true"`。

### 4.4 狀態與顏色

所有 renderer 共用同一套狀態名稱，CSS 會給它們一致的明亮配色。**只能用這些名稱**：

| 狀態 | 意思 | 顏色 |
|---|---|---|
| `compare` | 正在比較／正在看 | 黃 |
| `swap` | 剛剛交換／剛剛移動 | 紅 |
| `sorted` | 已經就位／完成 | 綠 |
| `pivot` | 基準點／特別的那一個 | 紫 |
| `key` | 手上拿著的值／正在插入 | 藍 |
| `found` | 找到了 | 青綠 |
| `mid` | 中間位置 | 藍 |
| `current` | 正在處理的節點 | 橘 |
| `frontier` | 在佇列裡等待 | 淡黃 |
| `visited` | 已經拜訪 | 淡藍 |
| `done` | 已經確定（例如最短距離） | 綠 |
| `path` | 路徑／答案 | 靛藍 |
| `tree` | 樹邊／選中的邊 | 綠 |
| `active` | 正在使用的邊或格子 | 藍 |
| `changed` | 剛剛被更新的數值 | 黃色底 |
| `good` / `bad` | 符合／違反條件 | 綠 / 紅 |
| `red` / `black` | 紅黑樹的節點顏色 | 紅 / 深灰 |
| `wall` | 牆壁、不能用的格子 | 深灰 |
| `dim` | 目前不處理的部分 | 變淡 |

可以同時給多個狀態，用空白分開，例如 `'compare dim'`。靜態 SVG 圖請使用 `currentColor` 或這些 CSS 變數：
`var(--c-compare)`、`var(--c-swap)`、`var(--c-sorted)`、`var(--c-pivot)`、`var(--c-key)`、`var(--c-path)`、`var(--c-current)`、`var(--ink)`、`var(--muted)`、`var(--line)`。

### 4.5 好圖解的標準

- 每一步的 `msg` 都是完整的句子，會說「現在在做什麼」和「為什麼」，數字要帶入實際的值。例：「6 比它的孩子 9 小，違反了最大堆積的規則，所以兩個交換。」
- 第一個 frame 介紹畫面上的東西；最後一個 frame 做一個溫柔的總結。
- 提供「換一組隨機資料」以及一兩個有教育意義的情境按鈕（最壞情況、特殊情況）。
- 資料量要小到看得清楚：長條 8～14 個、樹 7～15 個節點、圖 5～9 個點、表格 6×8 以內。`V.narrow()` 時再縮小。
- 互動要能讓讀者「自己試」：可以輸入數字、點格子、選起點……
- 不要用 `alert`、`prompt`、`confirm`、`setTimeout` 動畫（播放由 Player 負責）。不要用 `innerHTML` 塞使用者輸入。

### 4.6 虛擬碼風格

> **2026-12-09 起改用 Python：網站上不再使用虛擬碼。**圖解旁的 `<ol class="code">` 每一行改成一行真正的 Python（四個空白縮排、索引從 0 開始，全部接起來要能通過 `compile()`），frame 的 `line` 對應新的行號；內文裡的虛擬碼區塊改成 `<pre data-title="檔名.py"><code class="language-python">` 可以直接執行的 Python。下面的舊規則只剩「不要照抄書上的排版與變數命名」仍然適用。

- 用英文的程序名稱（PascalCase，例如 `SiftDown`、`BuildMaxHeap`）、變數用小寫，關鍵字用 `if`、`for`、`while`、`return`。
- 中文註解用 `// `，賦值用 `=`，比較用 `≤ ≥ ≠`，範圍用 `for i = 1 to n`，陣列索引**從 0 開始**（和 Python 一致）。
- 一行一個 `<li>`，縮排用兩個空白，行數盡量在 12 行以內。`<` 要寫成 `&lt;`。

## 5. Jupyter 筆記本

每一章（或小節）一本筆記本，原始檔是 `content/notebooks/<名稱>.py`（Jupytext 的 percent 格式），
建置時會自動產生兩個版本：`code/notebooks/<名稱>.ipynb`（練習版）和 `code/notebooks/solutions/<名稱>.ipynb`（解答版）。
**不要手動編輯 `.ipynb`。** 參考範例：`content/notebooks/ch07-quick-sort.py`、`ch02b-merge-sort.py`。

命名：章 `chNN-主題`，小節 `chNNa-主題`（a、b、c… 依序），補充章 `ext-主題`，附錄 `appA-主題`。
本次預先分配好的名稱：見你收到的任務說明。

### 5.1 格子標記

```python
# %% [markdown]
# # 堆積排序（Heapsort）
#
# 搭配網站文章：[堆積排序](https://algorithm.sectools.tw/sorting/heapsort/)
#
# 1. 第一節在做什麼
# 2. ……

# %% [include] _check.py

# %% [markdown]
# ## 1. ……

# %% site
def sift_down(a, i, n):
    """說明。"""
    ### BEGIN SOLUTION
    ...解答...
    ### END SOLUTION

# %%
check(sift_down_works, [...])
```

- `# %% [markdown]`：Markdown 格子，每一行以 `# ` 開頭。
- `# %% [include] _check.py`：放入共用的檢查小幫手 `check(func, cases, name=None)` 與 `random_cases(make_args, answer, count=200, seed=2026)`，
  也會 `import copy, random`。**每本筆記本第一個 Markdown 之後都要 include 它。**
- `# %%`：一般的程式碼格子。
- `# %% site`：程式碼格子，而且會被節錄到網站上的「用 Python 寫寫看」（解答版的樣子）。每本 1～3 格，選最核心的實作。
- `### BEGIN SOLUTION` / `### END SOLUTION`：練習版會把這段換成
  `raise NotImplementedError('還沒寫好也沒關係，慢慢來')`（縮排和標記一樣）。
- 緊接在 SOLUTION 後面的 `### BEGIN EXERCISE` / `### END EXERCISE`：只出現在練習版的內容（可以是空的，用來把一整段只在解答版顯示）。

### 5.2 規則

- 練習版要能「全部執行」而**不出錯**：只有 `check(...)` 會呼叫讀者要寫的函式（它會溫柔地接住 `NotImplementedError`）；
  其他會呼叫這些函式的格子（示範、計時實驗）要自己 `try: ... except NotImplementedError: print('✏️ 先完成上面的 xxx，再回來執行這一格。')`。
- 解答版的所有 `check` 都要通過（輸出 ✓）。
- 每本筆記本 2～4 個練習，由淺入深；至少一個「挑戰」題，連到 CPE 或 LeetCode 題型（只寫題號和連結，題目用自己的話描述）。
- 測試：手寫的邊界情況＋`random_cases` 對照暴力解。
- 只用 Python 標準函式庫（matplotlib 可選，必須用 `try: import matplotlib ... except ImportError:` 包起來，圖的文字用英文）。
- 不要用 IPython magic（`%timeit` 等）、不要讀寫檔案、不要連網路。每個版本要在 60 秒內跑完。
- 程式碼註解用繁體中文，識別字用英文（snake_case）。Python 3.8 以上都要能跑。
- 最後一格 Markdown 寫「接下來」：相關題解的 GitHub 連結（如果有）和下一本筆記本的名稱。

## 6. 題解（可選，但很歡迎）

如果這一章有很經典的題目，可以在 `code/problems/leetcode/`（檔名 `NNNN_snake_case_title.py`，題號補滿四位）
或 `code/problems/cpe/`（`uvaNNN_snake_case.py`，測資放在 `code/problems/cpe/tests/<檔名>/1.in`、`1.out`……）新增題解。
格式請完全照現有的檔案（例如 `code/problems/leetcode/0215_kth_largest_element_in_an_array.py`、
`code/problems/cpe/uva10810_ultra_quicksort.py`）。docstring 裡的 `網站教學：` 一定要寫你的頁面網址
（`https://algorithm.sectools.tw/<slug>`），網站會自動把題目列到那一頁的「解題練習」。
**不要修改兩個資料夾裡的 README.md**（會統一更新）。

## 7. 檢查工具（交件前全部跑一次）

```bash
python3 tools/build.py --check content/pages/你的頁面.html   # 只檢查你的頁面（front matter、佔位符、連結、HTML 標籤是否成對）
python3 tools/check_viz.py 你的圖解檔名                      # 離線執行圖解的 selftest
python3 tools/check_notebooks.py 你的筆記本名稱               # 執行練習版與解答版
python3 code/problems/leetcode/NNNN_xxx.py                   # 題解自己的測試
```

**不要**執行不帶參數的 `python3 tools/build.py`（它會寫入整個網站，其他人也正在寫作）；也不要執行 git。
