# 程式碼：筆記本、題解、模板與測試

這個資料夾收錄「[演算法，慢慢來](https://algorithm.sectools.tw/)」網站上所有可以動手的程式碼。
全部只用 Python 3.8 以上的標準函式庫，下載下來就能在自己的電腦上執行。

| 資料夾 | 內容 |
| --- | --- |
| [`notebooks/`](notebooks/) | 每一章的 Jupyter 筆記本**練習版**：關鍵的程式碼留空，旁邊附有自動檢查 |
| [`notebooks/solutions/`](notebooks/solutions/) | 同一本筆記本的**解答版**，完整的參考寫法 |
| [`problems/cpe/`](problems/cpe/) | CPE（UVa）題解，每一題附我們自己出的測資 |
| [`problems/leetcode/`](problems/leetcode/) | LeetCode 題解，每個檔案下半部附有測試 |
| [`templates/`](templates/) | 可以直接複製使用的解題模板（快速輸入輸出、二分搜尋、BFS、Dijkstra、並查集、DP、數論、字串……） |
| [`tests/`](tests/) | 一次檢查上面全部的測試 |
| [`notebooks/en/`](notebooks/en/)、[`templates/en/`](templates/en/) | 英文版的筆記本（練習版與 `solutions/` 解答版）與模板；English editions of the notebooks and templates |
| [`notebooks/ja/`](notebooks/ja/)、[`templates/ja/`](templates/ja/) | 日文版的筆記本與模板；ノートブックとテンプレートの日本語版 |

## 打開筆記本

```bash
python3 -m pip install jupyterlab
python3 -m jupyter lab code/notebooks
```

打開任何一本筆記本，選「Run → Run All Cells」，再從第一個 ✏️ 的地方開始寫。
寫完一格就執行它下面的檢查，看到綠色的 ✓ 就代表對了；卡住的時候，再打開 `solutions/` 裡的解答版對照。
不想安裝任何東西的話，也可以在網站的[解題練習](https://algorithm.sectools.tw/practice/#notebooks)頁面按「Colab」，直接在瀏覽器裡執行。

## 執行題解與模板

```bash
python3 code/templates/binary_search.py                                          # 模板的自我測試
python3 code/problems/leetcode/0704_binary_search.py                             # LeetCode 題解的測試
python3 code/problems/cpe/uva10474_where_is_the_marble.py < code/problems/cpe/tests/uva10474_where_is_the_marble/1.in
```

看到「全部測試通過 ✓」就代表一切正常。

## 一次檢查全部

```bash
python3 -m unittest discover -s code/tests -v
```

這會執行每一份模板的自我測試、每一題 LeetCode 題解的測試、每一題 CPE 題解的測資比對，
並且把每一本筆記本的解答版和練習版從頭到尾跑一次（不需要安裝 Jupyter）。全部跑完大約需要幾分鐘。
只想檢查某幾本筆記本：

```bash
ALGO_NOTEBOOKS=ch06,ch07 python3 code/tests/test_notebooks.py
```

## 關於內容

所有的程式碼、說明與測試資料都是我們自己寫的。題解只用自己的話描述題意，
題目的完整敘述、輸入輸出格式與官方範例，請到 UVa Online Judge 或 LeetCode 閱讀。
發現錯誤或有更好的寫法，歡迎到 [GitHub](https://github.com/stwater20/algorithm/issues) 告訴我們。
