# 演算法，慢慢來

用互動視覺化與溫柔的文字，一步一步學演算法。

網站：<https://algorithm.sectools.tw/>

## 結構

| 路徑 | 說明 |
| --- | --- |
| `content/` | 每一頁的內文（HTML 片段），文章都在這裡編輯 |
| `tools/build.py` | 產生器：套上共用版型、SEO 標籤與結構化資料，輸出 HTML、`sitemap.xml` 與 `robots.txt` |
| `assets/style.css` | 全站樣式（支援深色模式與減少動態效果） |
| `assets/viz.js` | 互動圖解：先記錄演算法的每一步，再由播放器逐格畫出 |
| 其餘 `index.html` | 產生出來的頁面，GitHub Pages 直接提供 |

## 修改與新增文章

```bash
python3 tools/build.py
```

1. 在 `content/` 新增或修改內文片段。
2. 新文章要在 `tools/build.py` 的 `PAGES` 加上一筆設定（標題、描述、分類；順序即學習順序）。
3. 執行上面的指令重新產生頁面，再 commit 產生出來的檔案。

只需要 Python 3，沒有任何外部套件或前端框架。

## 本機預覽

```bash
python3 -m http.server 4317
```

然後打開 <http://localhost:4317/>。
