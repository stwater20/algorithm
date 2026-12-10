# 演算法，慢慢來

用互動圖解、溫柔的中文與可以執行的 Python，一章一章讀懂 CLRS《Introduction to Algorithms》全書的導讀網站。

網站：<https://algorithm.sectools.tw/>（English：<https://algorithm.sectools.tw/en/>・日本語：<https://algorithm.sectools.tw/ja/>）

- **全書章節**：對應第四版第 1～35 章與附錄 A～D，另外保留第三版才有的費氏堆積、van Emde Boas 樹與計算幾何。
- **互動圖解**：每一章都有可以一步一步播放、倒帶、換資料的動畫，旁邊的 Python 程式碼會亮起正在執行的那一行。
- **Jupyter 筆記本**：每一章都有練習版（留空＋自動檢查）與解答版，見 [`code/`](code/)。
- **解題練習**：依章節整理的 CPE（UVa）與 LeetCode 題解，以及可以直接套用的 Python 模板。
- **英文版與日文版**：全站另有英文版（`/en/`）與日文版（`/ja/`），都由這份中文原稿翻譯而來；每一頁的右上角都可以切換語言。

本站是獨立撰寫的學習導讀，不是那本書的翻譯、摘要或習題解答；所有文字、圖解、程式碼與測資都是原創，
與原書作者及出版社沒有任何關係。

## 專案結構

| 路徑 | 說明 |
| --- | --- |
| `content/pages/` | 每一頁的內文（HTML 片段，開頭是 JSON 格式的頁面設定） |
| `content/notebooks/` | 筆記本的原始檔（Jupytext 的 percent 格式），練習版與解答版都從這裡產生 |
| `content/GUIDE.md` | 撰寫指南：法律與授權、語氣、頁面結構、圖解 API、筆記本格式 |
| `content/en/`、`content/ja/` | 英文版與日文版的頁面、筆記本與題解說明（結構和中文版一一對應） |
| `content/TRANSLATING.md` | 翻譯規範：原創性、語氣、必須和中文版一致的結構，以及檢查方式 |
| `tools/i18n.py` | 版型上各語言的文字（導覽、按鈕、頁尾、章節名稱） |
| `assets/style.css` | 全站樣式（明亮的玻璃質感） |
| `assets/site.js` | 搜尋、目錄、閱讀進度、已讀紀錄、複製程式碼 |
| `assets/viz.js`、`assets/viz/*.js` | 互動圖解的核心與各章的圖解 |
| `code/` | 產生出來的筆記本、題解、模板與測試 |
| `tools/build.py` | 產生器：套上版型、SEO 標籤與結構化資料，輸出所有頁面、`sitemap.xml`、搜尋索引與筆記本 |
| 其餘 `*/index.html` | 產生出來的頁面，GitHub Pages 直接提供 |

## 建置與檢查

只需要 Python 3，沒有任何外部套件或前端框架。

```bash
python3 tools/build.py                               # 產生全部頁面、筆記本、sitemap 與搜尋索引
python3 tools/build.py --check                       # 只檢查，不寫入
python3 tools/build.py --check content/pages/fft.html   # 只檢查某幾頁
python3 tools/check_viz.py                           # 執行每個圖解的自我測試（需要 node 或 macOS 內建的 jsc）
python3 tools/check_notebooks.py                     # 執行每本筆記本的練習版與解答版
python3 tools/check_notebooks.py --lang=en           # 只檢查英文版的筆記本（日文版用 --lang=ja）
python3 -m unittest discover -s code/tests -v        # 模板、題解、筆記本的測試
```

## 本機預覽

```bash
python3 -m http.server 4317
```

然後打開 <http://localhost:4317/>。

## 回饋

發現錯字、說明不清楚的地方或程式錯誤，歡迎在 [Issues](https://github.com/stwater20/algorithm/issues) 告訴我們。

由 [SecTools.tw](https://sectools.tw/) 維護。
