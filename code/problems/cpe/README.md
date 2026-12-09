# CPE 經典題解（Python）

CPE 是「大學程式能力檢定」（Collegiate Programming Examination），透過上機寫程式解題，檢驗能不能把想法變成真正可以執行的程式。題目大多來自 UVa Online Judge：程式從標準輸入（stdin）讀進資料，再把答案寫到標準輸出（stdout）。考試的規則、時間與可以使用的程式語言，請以官方網站 <https://cpe.cse.nsysu.edu.tw/> 的公告為準。

這個資料夾挑了幾題常見的經典題，每一題都對應到網站上的一篇演算法教學。讀完教學之後，可以來看看同一個演算法在真正的題目裡是怎麼派上用場的。

## 在自己的電腦上執行

每個解法都是一個獨立的 Python 檔，只用到標準函式庫，Python 3.8 以上都能執行。在這個資料夾裡，用 `<` 把測試資料交給程式當作輸入：

```bash
python3 uva299_train_swapping.py < tests/uva299_train_swapping/1.in
```

想確認答案對不對，可以和對應的 `.out` 檔比較。`diff` 什麼都沒有印出來，就代表完全一樣：

```bash
python3 uva299_train_swapping.py < tests/uva299_train_swapping/1.in | diff - tests/uva299_train_swapping/1.out
```

每一題的測試資料都放在 `tests/<檔名>/` 裡：`1.in` 是輸入，`1.out` 是預期的輸出，`2.in`、`2.out` 以此類推。想一次檢查全部，可以這樣做：

```bash
for inp in tests/*/*.in; do
  stem=$(basename "$(dirname "$inp")")
  if python3 "$stem.py" < "$inp" | cmp -s - "${inp%.in}.out"; then echo "PASS $inp"; else echo "FAIL $inp"; fi
done
```

小提醒：Windows 的 PowerShell 不支援 `<`，可以改成 `Get-Content tests\uva299_train_swapping\1.in | python uva299_train_swapping.py`。

## 題目清單

<!-- 題目列表：由 tools/build.py 自動產生，請不要手動修改 -->

### 第 2 章 · 插入排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10107](https://onlinejudge.org/external/101/10107.pdf) | What is the Median? | 插入排序的想法（用 bisect.insort 把新數字插進一直排好的串列） | [插入排序](https://algorithm.sectools.tw/sorting/insertion-sort/) | [uva10107_what_is_the_median.py](uva10107_what_is_the_median.py) |

### 第 2 章 · 合併排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10810](https://onlinejudge.org/external/108/10810.pdf) | Ultra-QuickSort | 合併排序（一邊合併、一邊數逆序），用由下而上的迴圈寫法 | [合併排序](https://algorithm.sectools.tw/sorting/merge-sort/) | [uva10810_ultra_quicksort.py](uva10810_ultra_quicksort.py) |

### 第 2 章 · 泡沫排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 299](https://onlinejudge.org/external/2/299.pdf) | Train Swapping | 泡沫排序（計算相鄰交換的次數） | [泡沫排序](https://algorithm.sectools.tw/sorting/bubble-sort/) | [uva299_train_swapping.py](uva299_train_swapping.py) |
| [UVa 10327](https://onlinejudge.org/external/103/10327.pdf) | Flip Sort | 泡沫排序（相鄰交換的次數，也就是逆序數） | [泡沫排序](https://algorithm.sectools.tw/sorting/bubble-sort/) | [uva10327_flip_sort.py](uva10327_flip_sort.py) |

### 第 2 章 · 二分搜尋

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10474](https://onlinejudge.org/external/104/10474.pdf) | Where is the Marble? | 先排序，再用二分搜尋找「第一個大於或等於 x 的位置」（lower_bound） | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [uva10474_where_is_the_marble.py](uva10474_where_is_the_marble.py) |

### 第 7 章 · 快速排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10041](https://onlinejudge.org/external/100/10041.pdf) | Vito's Family | 快速選擇（借用快速排序「選基準點、分成兩邊」的想法來找中位數） | [快速排序](https://algorithm.sectools.tw/sorting/quick-sort/) | [uva10041_vitos_family.py](uva10041_vitos_family.py) |

### 第 8 章 · 線性時間排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 11462](https://onlinejudge.org/external/114/11462.pdf) | Age Sort | 計數排序（數字的範圍很小，只要數每個值出現幾次） | [線性時間排序](https://algorithm.sectools.tw/sorting/linear-time-sorting/) | [uva11462_age_sort.py](uva11462_age_sort.py) |

### 第 10 章 · 基本資料結構

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 514](https://onlinejudge.org/external/5/514.pdf) | Rails | 堆疊（stack）模擬 | [基本資料結構](https://algorithm.sectools.tw/data-structures/elementary/) | [uva514_rails.py](uva514_rails.py) |

### 第 14 章 · 動態規劃

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 674](https://onlinejudge.org/external/6/674.pdf) | Coin Change | 動態規劃（數組合數：一種一種面額加進來，避免把同一組硬幣的不同順序重複計算） | [動態規劃](https://algorithm.sectools.tw/techniques/dynamic-programming/) | [uva674_coin_change.py](uva674_coin_change.py) |
| [UVa 10405](https://onlinejudge.org/external/104/10405.pdf) | Longest Common Subsequence | 動態規劃（最長共同子序列，只保留表格的兩列） | [動態規劃](https://algorithm.sectools.tw/techniques/dynamic-programming/) | [uva10405_longest_common_subsequence.py](uva10405_longest_common_subsequence.py) |

### 第 19 章 · 不相交集合

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10583](https://onlinejudge.org/external/105/10583.pdf) | Ubiquitous Religions | 不相交集合（Union-Find，按秩合併 + 路徑壓縮） | [不相交集合](https://algorithm.sectools.tw/advanced-ds/disjoint-sets/) | [uva10583_ubiquitous_religions.py](uva10583_ubiquitous_religions.py) |
| [UVa 10608](https://onlinejudge.org/external/106/10608.pdf) | Friends | 不相交集合（Union-Find，依照大小合併 + 路徑壓縮），順便記錄每一組有幾個人 | [不相交集合](https://algorithm.sectools.tw/advanced-ds/disjoint-sets/) | [uva10608_friends.py](uva10608_friends.py) |

### 第 20 章 · 基本圖論演算法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 572](https://onlinejudge.org/external/5/572.pdf) | Oil Deposits | 圖的搜尋（DFS，用自己的堆疊）、連通分量 | [基本圖論演算法](https://algorithm.sectools.tw/graph/elementary/) | [uva572_oil_deposits.py](uva572_oil_deposits.py) |

### 第 20 章 · 廣度優先搜尋

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 439](https://onlinejudge.org/external/4/439.pdf) | Knight Moves | 廣度優先搜尋（BFS），在 8 × 8 的棋盤上找最少步數 | [廣度優先搜尋](https://algorithm.sectools.tw/graph/bfs/) | [uva439_knight_moves.py](uva439_knight_moves.py) |
| [UVa 532](https://onlinejudge.org/external/5/532.pdf) | Dungeon Master | 立體（三維）的廣度優先搜尋（BFS） | [廣度優先搜尋](https://algorithm.sectools.tw/graph/bfs/) | [uva532_dungeon_master.py](uva532_dungeon_master.py) |

### 第 21 章 · 最小生成樹

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10034](https://onlinejudge.org/external/100/10034.pdf) | Freckles | 最小生成樹（稠密圖上 O(V²) 的 Prim） | [最小生成樹](https://algorithm.sectools.tw/graph/minimum-spanning-trees/) | [uva10034_freckles.py](uva10034_freckles.py) |

### 第 22 章 · 單源最短路徑

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 558](https://onlinejudge.org/external/5/558.pdf) | Wormholes | Bellman–Ford 偵測負環 | [單源最短路徑](https://algorithm.sectools.tw/graph/shortest-paths/) | [uva558_wormholes.py](uva558_wormholes.py) |

### 第 22 章 · Dijkstra 最短路徑

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10986](https://onlinejudge.org/external/109/10986.pdf) | Sending email | Dijkstra 最短路徑演算法（用 heapq 當作優先佇列） | [Dijkstra 最短路徑](https://algorithm.sectools.tw/graph/dijkstra/) | [uva10986_sending_email.py](uva10986_sending_email.py) |

### 第 23 章 · 全點對最短路徑

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10171](https://onlinejudge.org/external/101/10171.pdf) | Meeting Prof. Miguel... | Floyd–Warshall 全點對最短路徑（兩張圖各跑一次） | [全點對最短路徑](https://algorithm.sectools.tw/graph/all-pairs-shortest-paths/) | [uva10171_meeting_prof_miguel.py](uva10171_meeting_prof_miguel.py) |

### 第 24 章 · 最大流

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 820](https://onlinejudge.org/external/8/820.pdf) | Internet Bandwidth | 最大流（Edmonds–Karp：在殘餘網路上用 BFS 找增廣路徑） | [最大流](https://algorithm.sectools.tw/graph/maximum-flow/) | [uva820_internet_bandwidth.py](uva820_internet_bandwidth.py) |

### 第 25 章 · 二分圖匹配

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 10080](https://onlinejudge.org/external/100/10080.pdf) | Gopher II | 二分圖最大匹配（增廣路徑） | [二分圖匹配](https://algorithm.sectools.tw/graph/bipartite-matching/) | [uva10080_gopher_ii.py](uva10080_gopher_ii.py) |

### 第 31 章 · 數論演算法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 374](https://onlinejudge.org/external/3/374.pdf) | Big Mod | 反覆平方求冪（modular exponentiation by repeated squaring） | [數論演算法](https://algorithm.sectools.tw/topics/number-theory/) | [uva374_big_mod.py](uva374_big_mod.py) |
| [UVa 10235](https://onlinejudge.org/external/102/10235.pdf) | Simply Emirp | 埃拉托斯特尼篩法（先建好質數表，之後每次查詢 O(1)） | [數論演算法](https://algorithm.sectools.tw/topics/number-theory/) | [uva10235_simply_emirp.py](uva10235_simply_emirp.py) |

### 第 32 章 · 字串比對

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| [UVa 455](https://onlinejudge.org/external/4/455.pdf) | Periodic Strings | KMP 的前綴函數 π（最長的相同前後綴決定最小週期） | [字串比對](https://algorithm.sectools.tw/topics/string-matching/) | [uva455_periodic_strings.py](uva455_periodic_strings.py) |

<!-- 題目列表結束 -->

## 關於題目與測試資料

題目的完整敘述只在上面連結的 UVa Online Judge 頁面上，請到那裡閱讀。這個資料夾只收錄我們自己寫的解法，以及我們自己設計的測試資料（`tests/` 裡的 `.in` 與 `.out`）；題目原文和官方的範例輸入輸出都沒有放在這裡。

## 關於執行速度

Python 寫起來輕鬆，執行速度卻比 C/C++ 慢一些。大部分題目的資料量不大，完全不用擔心；比較需要留意的是 UVa 10810，一組資料最多有將近 50 萬個數字。這時 O(n²) 的方法要比較上千億次，怎麼等都跑不完，所以那一題用 O(n log n) 的合併排序來數逆序數，並且寫成由下而上的迴圈、不用遞迴，避免碰到 Python 的遞迴深度限制。即使這樣，在最大的輸入上 Python 仍然可能要花一到數秒，這是 Python 本身的速度，不是你哪裡寫錯了。
