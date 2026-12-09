# LeetCode 練習題解

這個資料夾收錄和「[演算法，慢慢來](https://algorithm.sectools.tw/)」網站搭配的 LeetCode 練習題。
讀完網站上的教學之後，可以用這些題目練習把想法寫成程式。

每一題都是一個獨立的 Python 檔案：上半部是可以提交到 LeetCode 的解法，下半部是我們自己寫的測試。

## 怎麼使用

1. 先到 LeetCode 把題目讀一遍（每個檔案開頭都有題目連結）。建議先自己試著寫寫看，卡住了再回來對照，完全沒關係。
2. 每個檔案開頭的說明裡有：題目連結、用到的演算法、對應的網站教學、用我們自己的話整理的題意、解題想法，以及時間和空間複雜度。
3. 要提交到 LeetCode 時，只需要複製 `class Solution` 那一段貼上：
   - `ListNode`、`TreeNode` 這兩個類別 LeetCode 已經定義好了，不需要複製。
   - LeetCode 也已經預先匯入了常用的標準函式庫（例如 `collections`、`heapq`、`random`）。如果還是看到 `NameError`，把檔案開頭的 `import` 那幾行一起貼上就好。
   - 分隔線以下的測試程式碼不需要複製。
4. 想在自己的電腦上執行測試，先切換到這個資料夾，再執行：

   ```bash
   python3 0704_binary_search.py
   ```

   看到 `全部測試通過 ✓` 就代表所有測試都通過了。想一次跑完全部的題目，可以這樣寫：

   ```bash
   for f in [0-9]*.py; do echo "$f"; python3 "$f"; done
   ```

只需要 Python 3.8 以上的版本，不必安裝任何套件。每一題的測試都包含手挑的邊界情況（空的輸入、只有一個元素、重複的值、找不到、走不到……），以及固定亂數種子的隨機測試：把解法的答案和一個簡單但比較慢的暴力解互相比對。

## 題目列表

<!-- 題目列表：由 tools/build.py 自動產生，請不要手動修改 -->

### 第 2 章 · 插入排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 147 | [Insertion Sort List](https://leetcode.com/problems/insertion-sort-list/) | 插入排序 | [插入排序](https://algorithm.sectools.tw/sorting/insertion-sort/) | [0147_insertion_sort_list.py](0147_insertion_sort_list.py) |

### 第 2 章 · 合併排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 88 | [Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/) | 合併排序裡的「合併」步驟（從後面往前填） | [合併排序](https://algorithm.sectools.tw/sorting/merge-sort/) | [0088_merge_sorted_array.py](0088_merge_sorted_array.py) |
| 148 | [Sort List](https://leetcode.com/problems/sort-list/) | 合併排序（由下而上、不用遞迴的版本） | [合併排序](https://algorithm.sectools.tw/sorting/merge-sort/) | [0148_sort_list.py](0148_sort_list.py) |
| 493 | [Reverse Pairs](https://leetcode.com/problems/reverse-pairs/) | 合併排序（在合併之前順便計數） | [合併排序](https://algorithm.sectools.tw/sorting/merge-sort/) | [0493_reverse_pairs.py](0493_reverse_pairs.py) |
| 912 | [Sort an Array](https://leetcode.com/problems/sort-an-array/) | 合併排序 | [合併排序](https://algorithm.sectools.tw/sorting/merge-sort/) | [0912_sort_an_array.py](0912_sort_an_array.py) |

### 第 2 章 · 二分搜尋

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 33 | [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) | 二分搜尋 | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [0033_search_in_rotated_sorted_array.py](0033_search_in_rotated_sorted_array.py) |
| 34 | [Find First and Last Position of Element in Sorted Array](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/) | 二分搜尋（lower_bound / upper_bound） | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [0034_find_first_and_last_position_of_element_in_sorted_array.py](0034_find_first_and_last_position_of_element_in_sorted_array.py) |
| 35 | [Search Insert Position](https://leetcode.com/problems/search-insert-position/) | 二分搜尋 | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [0035_search_insert_position.py](0035_search_insert_position.py) |
| 69 | [Sqrt(x)](https://leetcode.com/problems/sqrtx/) | 二分搜尋（對答案做二分搜尋） | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [0069_sqrtx.py](0069_sqrtx.py) |
| 278 | [First Bad Version](https://leetcode.com/problems/first-bad-version/) | 二分搜尋（找分界點） | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [0278_first_bad_version.py](0278_first_bad_version.py) |
| 704 | [Binary Search](https://leetcode.com/problems/binary-search/) | 二分搜尋 | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [0704_binary_search.py](0704_binary_search.py) |
| 875 | [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | 二分搜尋（對答案做二分搜尋） | [二分搜尋](https://algorithm.sectools.tw/searching/binary-search/) | [0875_koko_eating_bananas.py](0875_koko_eating_bananas.py) |

### 第 4 章 · 分治法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 50 | [Pow(x, n)](https://leetcode.com/problems/powx-n/) | 分治法（快速冪，反覆平方） | [分治法](https://algorithm.sectools.tw/basics/divide-and-conquer/) | [0050_powx_n.py](0050_powx_n.py) |
| 53 | [Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) | Kadane 演算法（另附分治法 O(n log n) 的寫法對照） | [分治法](https://algorithm.sectools.tw/basics/divide-and-conquer/) | [0053_maximum_subarray.py](0053_maximum_subarray.py) |

### 第 5 章 · 機率與隨機化

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 382 | [Linked List Random Node](https://leetcode.com/problems/linked-list-random-node/) | 蓄水池抽樣（reservoir sampling） | [機率與隨機化](https://algorithm.sectools.tw/basics/probabilistic-analysis/) | [0382_linked_list_random_node.py](0382_linked_list_random_node.py) |
| 384 | [Shuffle an Array](https://leetcode.com/problems/shuffle-an-array/) | Fisher–Yates 洗牌 | [機率與隨機化](https://algorithm.sectools.tw/basics/probabilistic-analysis/) | [0384_shuffle_an_array.py](0384_shuffle_an_array.py) |

### 第 6 章 · 堆積排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 347 | [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | 雜湊表計數 + 大小為 k 的最小堆積（前 k 名） | [堆積排序](https://algorithm.sectools.tw/sorting/heapsort/) | [0347_top_k_frequent_elements.py](0347_top_k_frequent_elements.py) |
| 703 | [Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/) | 大小為 k 的最小堆積（隨時維護前 k 名） | [堆積排序](https://algorithm.sectools.tw/sorting/heapsort/) | [0703_kth_largest_element_in_a_stream.py](0703_kth_largest_element_in_a_stream.py) |

### 第 7 章 · 快速排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 75 | [Sort Colors](https://leetcode.com/problems/sort-colors/) | 快速排序的三向分割 | [快速排序](https://algorithm.sectools.tw/sorting/quick-sort/) | [0075_sort_colors.py](0075_sort_colors.py) |
| 215 | [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) | 快速選擇 Quickselect（隨機基準點 + 三向分割） | [快速排序](https://algorithm.sectools.tw/sorting/quick-sort/) | [0215_kth_largest_element_in_an_array.py](0215_kth_largest_element_in_an_array.py) |

### 第 8 章 · 線性時間排序

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 164 | [Maximum Gap](https://leetcode.com/problems/maximum-gap/) | 桶子排序的想法 + 鴿籠原理（只記每個桶子的最小值與最大值） | [線性時間排序](https://algorithm.sectools.tw/sorting/linear-time-sorting/) | [0164_maximum_gap.py](0164_maximum_gap.py) |

### 第 9 章 · 中位數與順序統計量

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 973 | [K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) | Quickselect（以距離的平方為準，只分割、不排序） | [中位數與順序統計量](https://algorithm.sectools.tw/sorting/order-statistics/) | [0973_k_closest_points_to_origin.py](0973_k_closest_points_to_origin.py) |

### 第 10 章 · 基本資料結構

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 20 | [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/) | 堆疊（stack） | [基本資料結構](https://algorithm.sectools.tw/data-structures/elementary/) | [0020_valid_parentheses.py](0020_valid_parentheses.py) |
| 232 | [Implement Queue using Stacks](https://leetcode.com/problems/implement-queue-using-stacks/) | 用兩個堆疊做出佇列（攤銷分析） | [基本資料結構](https://algorithm.sectools.tw/data-structures/elementary/) | [0232_implement_queue_using_stacks.py](0232_implement_queue_using_stacks.py) |

### 第 11 章 · 雜湊表

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 1 | [Two Sum](https://leetcode.com/problems/two-sum/) | 雜湊表（Python 的 dict） | [雜湊表](https://algorithm.sectools.tw/data-structures/hash-tables/) | [0001_two_sum.py](0001_two_sum.py) |
| 146 | [LRU Cache](https://leetcode.com/problems/lru-cache/) | 雜湊表 + 有哨兵的雙向鏈結串列 | [雜湊表](https://algorithm.sectools.tw/data-structures/hash-tables/)、[基本資料結構](https://algorithm.sectools.tw/data-structures/elementary/) | [0146_lru_cache.py](0146_lru_cache.py) |
| 705 | [Design HashSet](https://leetcode.com/problems/design-hashset/) | 雜湊表（鏈結法），負載因子太高時把表加倍 | [雜湊表](https://algorithm.sectools.tw/data-structures/hash-tables/) | [0705_design_hashset.py](0705_design_hashset.py) |

### 第 12 章 · 二元搜尋樹

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 98 | [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) | 二元搜尋樹的中序走訪（用堆疊的迴圈版） | [二元搜尋樹](https://algorithm.sectools.tw/data-structures/binary-search-trees/) | [0098_validate_binary_search_tree.py](0098_validate_binary_search_tree.py) |
| 230 | [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) | 二元搜尋樹的中序走訪（走到第 k 個就停下來） | [二元搜尋樹](https://algorithm.sectools.tw/data-structures/binary-search-trees/) | [0230_kth_smallest_element_in_a_bst.py](0230_kth_smallest_element_in_a_bst.py) |
| 450 | [Delete Node in a BST](https://leetcode.com/problems/delete-node-in-a-bst/) | 二元搜尋樹的刪除（三種情況＋用後繼接手） | [二元搜尋樹](https://algorithm.sectools.tw/data-structures/binary-search-trees/) | [0450_delete_node_in_a_bst.py](0450_delete_node_in_a_bst.py) |
| 701 | [Insert into a Binary Search Tree](https://leetcode.com/problems/insert-into-a-binary-search-tree/) | 二元搜尋樹的插入（搜尋到找不到為止） | [二元搜尋樹](https://algorithm.sectools.tw/data-structures/binary-search-trees/) | [0701_insert_into_a_binary_search_tree.py](0701_insert_into_a_binary_search_tree.py) |

### 第 14 章 · 動態規劃

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 72 | [Edit Distance](https://leetcode.com/problems/edit-distance/) | 動態規劃（二維表格，只保留兩列節省空間） | [動態規劃](https://algorithm.sectools.tw/techniques/dynamic-programming/) | [0072_edit_distance.py](0072_edit_distance.py) |
| 300 | [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/) | 動態規劃的想法，加上二分搜尋加速（「每種長度的結尾最小可以多小」） | [動態規劃](https://algorithm.sectools.tw/techniques/dynamic-programming/) | [0300_longest_increasing_subsequence.py](0300_longest_increasing_subsequence.py) |
| 322 | [Coin Change](https://leetcode.com/problems/coin-change/) | 動態規劃（由下而上填表：湊出每個金額最少要幾枚硬幣） | [動態規劃](https://algorithm.sectools.tw/techniques/dynamic-programming/) | [0322_coin_change.py](0322_coin_change.py) |

### 第 15 章 · 貪婪演算法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 435 | [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) | 貪婪演算法（活動選擇：依照結束時間排序，每次留下最早結束的） | [貪婪演算法](https://algorithm.sectools.tw/techniques/greedy/) | [0435_non_overlapping_intervals.py](0435_non_overlapping_intervals.py) |
| 455 | [Assign Cookies](https://leetcode.com/problems/assign-cookies/) | 貪婪演算法（排序之後雙指標：每塊餅乾給「吃得飽、胃口又最小」的小孩） | [貪婪演算法](https://algorithm.sectools.tw/techniques/greedy/) | [0455_assign_cookies.py](0455_assign_cookies.py) |

### 第 17 章 · 擴充資料結構

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 729 | [My Calendar I](https://leetcode.com/problems/my-calendar-i/) | 區間樹的重疊搜尋（替搜尋樹的節點多記子樹裡最晚的結束時間） | [擴充資料結構](https://algorithm.sectools.tw/advanced-ds/augmenting/) | [0729_my_calendar_i.py](0729_my_calendar_i.py) |

### 第 19 章 · 不相交集合

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 547 | [Number of Provinces](https://leetcode.com/problems/number-of-provinces/) | 不相交集合（Union-Find，按秩合併 + 路徑壓縮） | [不相交集合](https://algorithm.sectools.tw/advanced-ds/disjoint-sets/) | [0547_number_of_provinces.py](0547_number_of_provinces.py) |
| 684 | [Redundant Connection](https://leetcode.com/problems/redundant-connection/) | 不相交集合（Union-Find），用來偵測「加上這條邊會不會形成環」 | [不相交集合](https://algorithm.sectools.tw/advanced-ds/disjoint-sets/) | [0684_redundant_connection.py](0684_redundant_connection.py) |
| 721 | [Accounts Merge](https://leetcode.com/problems/accounts-merge/) | 不相交集合（Union-Find），以 email 為點、同一個帳號裡的 email 互相合併 | [不相交集合](https://algorithm.sectools.tw/advanced-ds/disjoint-sets/) | [0721_accounts_merge.py](0721_accounts_merge.py) |

### 第 20 章 · 基本圖論演算法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 207 | [Course Schedule](https://leetcode.com/problems/course-schedule/) | 拓撲排序（Kahn 演算法，入度 + 佇列）、有向圖找環 | [基本圖論演算法](https://algorithm.sectools.tw/graph/elementary/) | [0207_course_schedule.py](0207_course_schedule.py) |
| 210 | [Course Schedule II](https://leetcode.com/problems/course-schedule-ii/) | 拓撲排序（DFS 依結束時間由大到小排） | [基本圖論演算法](https://algorithm.sectools.tw/graph/elementary/) | [0210_course_schedule_ii.py](0210_course_schedule_ii.py) |
| 797 | [All Paths From Source to Target](https://leetcode.com/problems/all-paths-from-source-to-target/) | 深度優先搜尋（DFS）＋回溯、有向無環圖 | [基本圖論演算法](https://algorithm.sectools.tw/graph/elementary/) | [0797_all_paths_from_source_to_target.py](0797_all_paths_from_source_to_target.py) |

### 第 20 章 · 廣度優先搜尋

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 102 | [Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/) | 廣度優先搜尋（BFS，一次處理一整層） | [廣度優先搜尋](https://algorithm.sectools.tw/graph/bfs/) | [0102_binary_tree_level_order_traversal.py](0102_binary_tree_level_order_traversal.py) |
| 127 | [Word Ladder](https://leetcode.com/problems/word-ladder/) | 廣度優先搜尋（BFS） | [廣度優先搜尋](https://algorithm.sectools.tw/graph/bfs/) | [0127_word_ladder.py](0127_word_ladder.py) |
| 200 | [Number of Islands](https://leetcode.com/problems/number-of-islands/) | 廣度優先搜尋（BFS） | [廣度優先搜尋](https://algorithm.sectools.tw/graph/bfs/) | [0200_number_of_islands.py](0200_number_of_islands.py) |
| 994 | [Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) | 多起點的廣度優先搜尋（multi-source BFS） | [廣度優先搜尋](https://algorithm.sectools.tw/graph/bfs/) | [0994_rotting_oranges.py](0994_rotting_oranges.py) |
| 1091 | [Shortest Path in Binary Matrix](https://leetcode.com/problems/shortest-path-in-binary-matrix/) | 廣度優先搜尋（BFS，8 個方向） | [廣度優先搜尋](https://algorithm.sectools.tw/graph/bfs/) | [1091_shortest_path_in_binary_matrix.py](1091_shortest_path_in_binary_matrix.py) |

### 第 21 章 · 最小生成樹

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 1584 | [Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/) | 最小生成樹（稠密圖上 O(V²) 的 Prim） | [最小生成樹](https://algorithm.sectools.tw/graph/minimum-spanning-trees/) | [1584_min_cost_to_connect_all_points.py](1584_min_cost_to_connect_all_points.py) |

### 第 22 章 · 單源最短路徑

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 787 | [Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/) | Bellman–Ford（限制輪數） | [單源最短路徑](https://algorithm.sectools.tw/graph/shortest-paths/) | [0787_cheapest_flights_within_k_stops.py](0787_cheapest_flights_within_k_stops.py) |

### 第 22 章 · Dijkstra 最短路徑

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 743 | [Network Delay Time](https://leetcode.com/problems/network-delay-time/) | Dijkstra 最短路徑 | [Dijkstra 最短路徑](https://algorithm.sectools.tw/graph/dijkstra/) | [0743_network_delay_time.py](0743_network_delay_time.py) |
| 1514 | [Path with Maximum Probability](https://leetcode.com/problems/path-with-maximum-probability/) | Dijkstra 最短路徑（改成找成功機率最大的路） | [Dijkstra 最短路徑](https://algorithm.sectools.tw/graph/dijkstra/) | [1514_path_with_maximum_probability.py](1514_path_with_maximum_probability.py) |
| 1631 | [Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/) | Dijkstra 最短路徑（把路徑的成本換成「沿路最大的高度差」） | [Dijkstra 最短路徑](https://algorithm.sectools.tw/graph/dijkstra/) | [1631_path_with_minimum_effort.py](1631_path_with_minimum_effort.py) |

### 第 23 章 · 全點對最短路徑

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 1334 | [Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/) | Floyd–Warshall 全點對最短路徑 | [全點對最短路徑](https://algorithm.sectools.tw/graph/all-pairs-shortest-paths/) | [1334_find_the_city_with_the_smallest_number_of_neighbors_at_a_threshold_distance.py](1334_find_the_city_with_the_smallest_number_of_neighbors_at_a_threshold_distance.py) |

### 第 26 章 · 平行演算法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 1114 | [Print in Order](https://leetcode.com/problems/print-in-order/) | fork-join 平行模型、計算 DAG 的先後關係（用 threading.Event 同步） | [平行演算法](https://algorithm.sectools.tw/topics/parallel-algorithms/) | [1114_print_in_order.py](1114_print_in_order.py) |

### 第 30 章 · 多項式與 FFT

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 43 | [Multiply Strings](https://leetcode.com/problems/multiply-strings/) | 直式乘法（把數字看成係數，做多項式乘法再進位）；超長輸入時可改用 FFT | [多項式與 FFT](https://algorithm.sectools.tw/topics/fft/) | [0043_multiply_strings.py](0043_multiply_strings.py) |

### 第 31 章 · 數論演算法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 204 | [Count Primes](https://leetcode.com/problems/count-primes/) | 埃拉托斯特尼篩法（Sieve of Eratosthenes） | [數論演算法](https://algorithm.sectools.tw/topics/number-theory/) | [0204_count_primes.py](0204_count_primes.py) |

### 第 32 章 · 字串比對

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 28 | [Find the Index of the First Occurrence in a String](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/) | KMP 字串比對（前綴函數 π） | [字串比對](https://algorithm.sectools.tw/topics/string-matching/) | [0028_find_the_index_of_the_first_occurrence_in_a_string.py](0028_find_the_index_of_the_first_occurrence_in_a_string.py) |
| 214 | [Shortest Palindrome](https://leetcode.com/problems/shortest-palindrome/) | KMP 的前綴函數 π（找最長的迴文開頭） | [字串比對](https://algorithm.sectools.tw/topics/string-matching/) | [0214_shortest_palindrome.py](0214_shortest_palindrome.py) |

### 第 34 章 · NP 完備性

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 698 | [Partition to K Equal Sum Subsets](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/) | 位元遮罩動態規劃（bitmask DP）；子集合加總類的 NP 完備問題 | [NP 完備性](https://algorithm.sectools.tw/topics/np-completeness/) | [0698_partition_to_k_equal_sum_subsets.py](0698_partition_to_k_equal_sum_subsets.py) |

### 第 35 章 · 近似演算法

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 943 | [Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/) | 位元遮罩動態規劃（類似旅行推銷員的 Held–Karp）；貪婪合併是常用的近似演算法 | [近似演算法](https://algorithm.sectools.tw/topics/approximation/) | [0943_find_the_shortest_superstring.py](0943_find_the_shortest_superstring.py) |

### 補充章節 · 計算幾何

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 587 | [Erect the Fence](https://leetcode.com/problems/erect-the-fence/) | 凸包（Andrew 單調鏈），保留邊上的共線點 | [計算幾何](https://algorithm.sectools.tw/topics/computational-geometry/) | [0587_erect_the_fence.py](0587_erect_the_fence.py) |

### 附錄 D · 矩陣

| 題號 | 題名 | 用到的演算法 | 網站教學 | 解法 |
| --- | --- | --- | --- | --- |
| 48 | [Rotate Image](https://leetcode.com/problems/rotate-image/) | 矩陣的轉置 + 每一列左右反轉（原地、O(1) 額外空間） | [矩陣](https://algorithm.sectools.tw/math/matrices/) | [0048_rotate_image.py](0048_rotate_image.py) |

<!-- 題目列表結束 -->

## 關於題目內容

題目本身（敘述、範例與限制條件）都在 LeetCode 上，請透過每一題的連結閱讀原文，這裡沒有轉載任何題目內容。
這個資料夾只放我們自己寫的解法與測試：每個檔案開頭的題意，是用我們自己的話簡短整理的；測試資料也都是我們自己設計的。
