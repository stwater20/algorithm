# -*- coding: utf-8 -*-
"""
網站介面的三種語言：繁體中文（zh）、英文（en）、日文（ja）。

這裡只放「版型」裡的文字（導覽列、側欄、頁尾、按鈕……）與全書結構的名稱。
每一頁的內文在 content/pages（中文）、content/en/pages、content/ja/pages。
翻譯的規範請看 content/TRANSLATING.md。
"""
from __future__ import annotations

LANGS = {
    "zh": {"html": "zh-Hant-TW", "hreflang": "zh-Hant", "og": "zh_TW", "prefix": "", "short": "中", "name": "繁體中文"},
    "en": {"html": "en", "hreflang": "en", "og": "en_US", "prefix": "en/", "short": "EN", "name": "English"},
    "ja": {"html": "ja", "hreflang": "ja", "og": "ja_JP", "prefix": "ja/", "short": "日", "name": "日本語"},
}

# 部的名稱與一句話介紹：(標籤, 名稱, 介紹)
PARTS = {
    "zh": {
        "I": ("第一部", "基礎", "演算法是什麼、怎麼衡量快慢，以及分治與隨機化這兩把最常用的工具。"),
        "II": ("第二部", "排序與順序統計量", "把資料排好的各種方法，以及不必全部排好也能找到第 k 小的數字。"),
        "III": ("第三部", "資料結構", "堆疊、佇列、鏈結串列、雜湊表與平衡的搜尋樹：讓資料各就各位。"),
        "IV": ("第四部", "進階設計與分析技巧", "動態規劃、貪婪策略與攤銷分析：設計演算法的三種重要思考方式。"),
        "V": ("第五部", "進階資料結構", "為了特定需求而打造的結構：擴充樹、B 樹、不相交集合與更快的堆積。"),
        "VI": ("第六部", "圖論演算法", "走訪、最小生成樹、最短路徑、最大流與匹配：在點與邊之間找答案。"),
        "VII": ("第七部", "精選主題", "平行與線上演算法、矩陣、線性規劃、FFT、數論、字串、機器學習與計算複雜度。"),
        "A": ("附錄", "數學基礎", "讀這本書時會用到的數學：求和、集合與圖、計數與機率、矩陣。"),
    },
    "en": {
        "I": ("Part I", "Foundations", "What an algorithm is, how to measure speed, and the two everyday tools of divide-and-conquer and randomization."),
        "II": ("Part II", "Sorting and Order Statistics", "Many ways to put data in order, and how to find the k-th smallest item without sorting everything."),
        "III": ("Part III", "Data Structures", "Stacks, queues, linked lists, hash tables and balanced search trees: a place for every piece of data."),
        "IV": ("Part IV", "Advanced Design and Analysis Techniques", "Dynamic programming, greedy choices and amortized analysis: three essential ways to think about algorithm design."),
        "V": ("Part V", "Advanced Data Structures", "Structures built for special needs: augmented trees, B-trees, disjoint sets and faster heaps."),
        "VI": ("Part VI", "Graph Algorithms", "Traversal, minimum spanning trees, shortest paths, maximum flow and matching: finding answers among vertices and edges."),
        "VII": ("Part VII", "Selected Topics", "Parallel and online algorithms, matrices, linear programming, the FFT, number theory, strings, machine learning and complexity."),
        "A": ("Appendix", "Mathematical Background", "The math you will meet along the way: summations, sets and graphs, counting and probability, and matrices."),
    },
    "ja": {
        "I": ("第 I 部", "基礎", "アルゴリズムとは何か、速さをどう測るか、そして分割統治と乱択という二つの基本の道具。"),
        "II": ("第 II 部", "ソートと順序統計量", "データを並べるさまざまな方法と、全部を並べなくても k 番目に小さい値を見つける方法。"),
        "III": ("第 III 部", "データ構造", "スタック、キュー、連結リスト、ハッシュ表、平衡探索木：データをあるべき場所へ。"),
        "IV": ("第 IV 部", "高度な設計と解析の手法", "動的計画法、貪欲法、償却解析：アルゴリズムを設計するための三つの大切な考え方。"),
        "V": ("第 V 部", "高度なデータ構造", "特別な目的のための構造：拡張された木、B 木、素集合、より速いヒープ。"),
        "VI": ("第 VI 部", "グラフアルゴリズム", "探索、最小全域木、最短路、最大フロー、マッチング：頂点と辺のあいだで答えを探す。"),
        "VII": ("第 VII 部", "精選トピック", "並列・オンラインアルゴリズム、行列、線形計画法、FFT、整数論、文字列、機械学習、計算量。"),
        "A": ("付録", "数学の基礎", "本書で使う数学：和、集合とグラフ、数え上げと確率、行列。"),
    },
}

# 章名（中文版在 build.py 的 CHAPTERS 裡；英文版用 CHAPTERS 的英文章名）
JA_TITLES = {
    "ch01": "計算におけるアルゴリズムの役割", "ch02": "はじめの一歩", "ch03": "実行時間の特徴づけ",
    "ch04": "分割統治法", "ch05": "確率的解析と乱択アルゴリズム", "ch06": "ヒープソート", "ch07": "クイックソート",
    "ch08": "線形時間ソート", "ch09": "中央値と順序統計量", "ch10": "基本的なデータ構造", "ch11": "ハッシュ表",
    "ch12": "二分探索木", "ch13": "赤黒木", "ch14": "動的計画法", "ch15": "貪欲アルゴリズム", "ch16": "償却解析",
    "ch17": "データ構造の拡張", "ch18": "B 木", "ch19": "素集合のためのデータ構造", "ext-fib": "フィボナッチヒープ",
    "ext-veb": "van Emde Boas 木", "ch20": "基本的なグラフアルゴリズム", "ch21": "最小全域木", "ch22": "単一始点最短路",
    "ch23": "全点対最短路", "ch24": "最大フロー", "ch25": "二部グラフのマッチング", "ch26": "並列アルゴリズム",
    "ch27": "オンラインアルゴリズム", "ch28": "行列演算", "ch29": "線形計画法", "ch30": "多項式と FFT",
    "ch31": "整数論的アルゴリズム", "ch32": "文字列照合", "ch33": "機械学習アルゴリズム", "ch34": "NP 完全性",
    "ch35": "近似アルゴリズム", "ext-geo": "計算幾何学", "appA": "和", "appB": "集合・関係・関数・グラフ・木",
    "appC": "数え上げと確率", "appD": "行列",
}

# 首頁的三條學習路線
PATHS = {
    "zh": {
        "starter": ("第一次學演算法", "還不太確定從哪裡開始也沒關係。先建立對「快」與「慢」的直覺，再認識最經典的排序、搜尋與資料結構。"),
        "cpe": ("準備 CPE 程式檢定", "CPE 最常出現的題型：排序與逆序數、二分搜尋、圖的走訪與最短路徑、動態規劃與數論。每一章都附有 UVa 題目的解法。"),
        "leetcode": ("LeetCode 與面試", "面試最愛考的主題，搭配可以直接套用的 Python 模板：二分搜尋、堆積、雜湊、樹、圖、動態規劃與貪婪。"),
    },
    "en": {
        "starter": ("New to algorithms", "Not sure where to begin? That is fine. Build a feel for “fast” and “slow” first, then meet the classic sorting, searching and data structures."),
        "cpe": ("Preparing for programming contests", "The problem types that come up most in contests such as Taiwan's CPE: sorting and inversions, binary search, graph traversal and shortest paths, dynamic programming and number theory, each with UVa solutions."),
        "leetcode": ("LeetCode and interviews", "The topics interviewers love, with Python templates you can reuse: binary search, heaps, hashing, trees, graphs, dynamic programming and greedy algorithms."),
    },
    "ja": {
        "starter": ("はじめてのアルゴリズム", "どこから始めればいいか分からなくても大丈夫。まず「速い」「遅い」の感覚をつかんでから、定番のソート、探索、データ構造に出会いましょう。"),
        "cpe": ("プログラミング検定・競技の準備", "台湾の CPE 検定などでよく出る問題：ソートと転倒数、二分探索、グラフ探索と最短路、動的計画法、整数論。各章に UVa の解法つき。"),
        "leetcode": ("LeetCode と面接対策", "面接でよく問われるテーマを、そのまま使える Python テンプレートと一緒に：二分探索、ヒープ、ハッシュ、木、グラフ、動的計画法、貪欲法。"),
    },
}

UI = {
    "zh": {
        "site_name": "演算法，慢慢來",
        "site_sub": "CLRS 全書溫柔導讀",
        "tagline": "用互動圖解、Python 筆記本與解題模板，一章一章讀懂《演算法導論》",
        "title_sep": "｜",
        "chapter": "第 {n} 章", "appendix": "附錄 {n}", "bonus": "補充章節",
        "skip": "跳到主要內容", "menu": "開啟全書目錄", "home_aria": "{site} 首頁", "nav_aria": "主要導覽",
        "nav_contents": "完整目錄", "nav_practice": "解題練習", "nav_templates": "解題模板", "nav_about": "關於",
        "search_aria": "搜尋全站", "search_btn": "搜尋章節", "cta": "探索 SecTools.tw",
        "source_aria": "到 GitHub 幫這個專案按星星", "source": "按星星", "lang_aria": "語言",
        "footer": '由 <a href="{sectools}">SecTools.tw</a> 維護',
        "credit": "網站策劃：陳勝舢 博士（Dr. Sheng-Shan Chen）",
        "side_aria": "全書目錄", "side_eyebrow": "CLRS 溫柔導讀",
        "side_tag": "35 章與附錄，一章一章慢慢讀。讀完一章，就在文末按下「標記已讀」。",
        "my_progress": "我的進度", "writing": "撰寫中",
        "side_practice": "解題練習與筆記本", "side_templates": "解題模板", "side_about": "關於本站",
        "toc": "本頁閱讀路線", "read_progress": "閱讀進度", "crumbs_aria": "目前位置", "home": "首頁",
        "section_of": "{chapter}「{title}」的小節", "minutes": "約 {n} 分鐘", "viz_chip": "互動圖解 × {n}",
        "nb_chip": "Python 筆記本", "ed3_chip": "第三版第 {n} 章", "new4_chip": "第四版新增", "updated": "更新於 {d}",
        "finish_aria": "閱讀完成", "finish_title": "讀完這一頁了嗎？",
        "finish_body": "不用急著全部記住。標記之後，首頁和目錄會幫你記得讀到哪裡（只存在你自己的瀏覽器裡）。",
        "mark_read": "標記為已讀", "is_read": "已讀 ✓ 再按一次取消",
        "pager_aria": "上一頁與下一頁", "prev": "上一頁", "next": "下一頁", "back_contents": "回到完整目錄", "section": "小節",
        "closing_aria": "延伸探索", "closing_title": "慢慢來，其實比較快。",
        "closing_body": "演算法是一輩子都用得到的思考方式。如果你也對資訊安全有興趣，SecTools.tw 還有更多免費的學習資源。",
        "python_h2": "用 Python 寫寫看",
        "python_intro": "下面的 Python 程式碼摘自這一頁的 Jupyter 筆記本，可以直接在自己的電腦上執行。建議先打開「練習版」，"
                        "關鍵的地方會留空讓你自己寫，寫完執行測試格子就會告訴你對不對；卡住的時候，再打開「解答版」對照就好。",
        "nb_excerpt": "{s}.py · 節錄自筆記本", "nb_card_sub": "{s}.ipynb · 練習版附自動檢查，解答版是完整的參考寫法",
        "setup_fine": '第一次在自己電腦上跑 Jupyter 嗎？<a href="{{{{root}}}}practice/#setup">這裡有一步一步的安裝說明</a>。',
        "nb_ex": "練習版", "nb_sol": "解答版", "download": "下載", "copy": "複製", "see_solution": "看解法 →",
        "practice_h2": "解題練習",
        "practice_intro": "學會了之後，可以用這些題目檢驗自己。每一題都附有我們自己寫的解說與可以直接執行的 Python 解法；"
                          "題目的完整敘述請到原網站閱讀。先自己想一想，真的卡住了再看解法，這樣收穫會最多。",
        "soon_card": "這一章正在撰寫中，請再等等我們。", "tag_ed3": "第三版",
        "path_eyebrow": "學習路線", "progress": "進度", "start_here": "從這裡開始",
        "stat_chapters": "章節與附錄", "stat_viz": "互動圖解", "stat_nb": "Python 筆記本", "stat_problems": "題解（CPE / LeetCode）",
        "nb_file": "檔名", "nb_topic": "主題", "nb_open": "開啟", "other": "其他", "back_lesson": "回到教學 →",
        "resource_type": "互動教學", "code_aria": "Python 程式碼",
    },
    "en": {
        "site_name": "Algorithms, Gently",
        "site_sub": "A gentle guide to CLRS",
        "tagline": "Read Introduction to Algorithms chapter by chapter, with interactive visualizations, Python notebooks and solution templates",
        "title_sep": " | ",
        "chapter": "Chapter {n}", "appendix": "Appendix {n}", "bonus": "Bonus chapter",
        "skip": "Skip to main content", "menu": "Open the table of contents", "home_aria": "{site} home", "nav_aria": "Main navigation",
        "nav_contents": "Contents", "nav_practice": "Practice", "nav_templates": "Templates", "nav_about": "About",
        "search_aria": "Search the site", "search_btn": "Search", "cta": "Explore SecTools.tw",
        "source_aria": "Star this project on GitHub", "source": "Star", "lang_aria": "Language",
        "footer": 'Maintained by <a href="{sectools}">SecTools.tw</a>',
        "credit": "Site planning: Dr. Sheng-Shan Chen (陳勝舢)",
        "side_aria": "Table of contents", "side_eyebrow": "A gentle CLRS guide",
        "side_tag": "35 chapters and the appendices, one at a time. When you finish a chapter, press “Mark as read” at the end.",
        "my_progress": "My progress", "writing": "Coming soon",
        "side_practice": "Practice and notebooks", "side_templates": "Solution templates", "side_about": "About this site",
        "toc": "On this page", "read_progress": "Reading progress", "crumbs_aria": "You are here", "home": "Home",
        "section_of": "A section of {chapter}: {title}", "minutes": "About {n} min", "viz_chip": "{n} interactive visualizations",
        "nb_chip": "Python notebook", "ed3_chip": "Chapter {n} in the 3rd edition", "new4_chip": "New in the 4th edition", "updated": "Updated {d}",
        "finish_aria": "Finished reading", "finish_title": "Finished this page?",
        "finish_body": "No need to remember everything at once. Once you mark it, the home page and the table of contents will remember how far you have read (it is stored only in your own browser).",
        "mark_read": "Mark as read", "is_read": "Read ✓ Press again to undo",
        "pager_aria": "Previous and next page", "prev": "Previous", "next": "Next", "back_contents": "Back to the contents", "section": "Section",
        "closing_aria": "Keep exploring", "closing_title": "Going slowly is the fastest way.",
        "closing_body": "Algorithms are a way of thinking you will use for life. If you are curious about information security too, SecTools.tw has many more free learning resources.",
        "python_h2": "Try it in Python",
        "python_intro": "The Python below comes from this page's Jupyter notebook, and you can run it on your own computer. Try the exercise edition first: "
                        "the key parts are left blank for you to write, and running the test cell tells you whether your answer is right. If you get stuck, open the solution edition and compare.",
        "nb_excerpt": "{s}.py · excerpt from the notebook", "nb_card_sub": "{s}.ipynb · the exercise edition checks your answers; the solution edition is a complete reference",
        "setup_fine": 'Running Jupyter on your own computer for the first time? <a href="{{{{root}}}}practice/#setup">Here is a step-by-step setup guide</a>.',
        "nb_ex": "Exercises", "nb_sol": "Solutions", "download": "Download", "copy": "Copy", "see_solution": "Solution →",
        "practice_h2": "Practice problems",
        "practice_intro": "Once the idea clicks, test yourself with these problems. Each one links to a runnable Python solution we wrote ourselves "
                          "(its comments are in Traditional Chinese); please read the full problem statement on the original site. "
                          "Think it through first and look at the solution only when you are truly stuck: that is where most of the learning happens.",
        "soon_card": "This chapter is still being written. Please check back soon.", "tag_ed3": "3rd ed.",
        "path_eyebrow": "Learning path", "progress": "Progress", "start_here": "Start here",
        "stat_chapters": "Chapters and appendices", "stat_viz": "Interactive visualizations", "stat_nb": "Python notebooks", "stat_problems": "Solved problems (CPE / LeetCode)",
        "nb_file": "File", "nb_topic": "Topic", "nb_open": "Open", "other": "Other", "back_lesson": "Back to the lesson →",
        "resource_type": "Interactive tutorial", "code_aria": "Python code",
    },
    "ja": {
        "site_name": "アルゴリズム、ゆっくりと",
        "site_sub": "CLRS をやさしく読むガイド",
        "tagline": "インタラクティブな図解、Python ノートブック、解法テンプレートで、CLRS（Introduction to Algorithms）を一章ずつ読み解く",
        "title_sep": "｜",
        "chapter": "第 {n} 章", "appendix": "付録 {n}", "bonus": "補章",
        "skip": "本文へスキップ", "menu": "目次を開く", "home_aria": "{site} ホーム", "nav_aria": "メインナビゲーション",
        "nav_contents": "目次", "nav_practice": "演習", "nav_templates": "テンプレート", "nav_about": "サイトについて",
        "search_aria": "サイト内検索", "search_btn": "検索", "cta": "SecTools.tw を見る",
        "source_aria": "GitHub でこのプロジェクトにスターを付ける", "source": "スター", "lang_aria": "言語",
        "footer": '<a href="{sectools}">SecTools.tw</a> が運営しています',
        "credit": "サイト企画：陳勝舢 博士（Dr. Sheng-Shan Chen）",
        "side_aria": "目次", "side_eyebrow": "やさしい CLRS ガイド",
        "side_tag": "全 35 章と付録を、一章ずつゆっくりと。読み終えたら、ページの最後で「読んだ」を押してください。",
        "my_progress": "読んだ章", "writing": "執筆中",
        "side_practice": "演習とノートブック", "side_templates": "解法テンプレート", "side_about": "このサイトについて",
        "toc": "このページの内容", "read_progress": "読んだ割合", "crumbs_aria": "現在の位置", "home": "ホーム",
        "section_of": "{chapter}「{title}」の節", "minutes": "約 {n} 分", "viz_chip": "インタラクティブ図解 × {n}",
        "nb_chip": "Python ノートブック", "ed3_chip": "第 3 版では第 {n} 章", "new4_chip": "第 4 版で新設", "updated": "更新日 {d}",
        "finish_aria": "読み終えたら", "finish_title": "このページを読み終えましたか？",
        "finish_body": "全部を一度に覚えなくても大丈夫です。印をつけると、ホームと目次がどこまで読んだかを覚えておいてくれます（記録はあなたのブラウザの中だけに保存されます）。",
        "mark_read": "読んだ印をつける", "is_read": "読了 ✓ もう一度押すと取り消し",
        "pager_aria": "前後のページ", "prev": "前へ", "next": "次へ", "back_contents": "目次に戻る", "section": "節",
        "closing_aria": "さらに学ぶ", "closing_title": "ゆっくり進むのが、いちばんの近道。",
        "closing_body": "アルゴリズムは一生使える考え方です。情報セキュリティにも興味があれば、SecTools.tw にはほかにも無料の学習リソースがあります。",
        "python_h2": "Python で書いてみよう",
        "python_intro": "下の Python コードは、このページの Jupyter ノートブックから抜粋したもので、自分のパソコンでそのまま実行できます。まずは「練習版」を開いてみてください。"
                        "大事なところは空欄になっていて、書き終えたらテストのセルを実行すると、正しいかどうかを教えてくれます。行き詰まったら「解答版」と見比べれば大丈夫です。",
        "nb_excerpt": "{s}.py · ノートブックより抜粋", "nb_card_sub": "{s}.ipynb · 練習版は自動チェックつき、解答版は完成した参考解答です",
        "setup_fine": '自分のパソコンで Jupyter を動かすのは初めてですか？ <a href="{{{{root}}}}practice/#setup">手順をひとつずつ説明したセットアップガイドはこちら</a>。',
        "nb_ex": "練習版", "nb_sol": "解答版", "download": "ダウンロード", "copy": "コピー", "see_solution": "解法を見る →",
        "practice_h2": "CPE・LeetCode の問題に挑戦",
        "practice_intro": "理解できたら、これらの問題で腕試しをしてみましょう。どの問題にも、私たちが書いた実行できる Python の解法へのリンクがあります"
                          "（コメントは繁体字中国語です）。問題文の全文は元のサイトで読んでください。まず自分で考えて、本当に行き詰まったときだけ解法を見るのが、いちばん身につくやり方です。",
        "soon_card": "この章は執筆中です。もう少しお待ちください。", "tag_ed3": "第 3 版",
        "path_eyebrow": "学習ルート", "progress": "進み具合", "start_here": "ここから始める",
        "stat_chapters": "章と付録", "stat_viz": "インタラクティブ図解", "stat_nb": "Python ノートブック", "stat_problems": "解説つきの問題（CPE / LeetCode）",
        "nb_file": "ファイル", "nb_topic": "テーマ", "nb_open": "開く", "other": "その他", "back_lesson": "解説に戻る →",
        "resource_type": "インタラクティブ教材", "code_aria": "Python コード",
    },
}

# 筆記本：練習版留給讀者寫的地方，以及開頭的使用說明
NOTEBOOK = {
    "zh": {
        "placeholder": [
            "# ✏️ 在這裡寫下你的程式碼。寫好之後，執行下面的測試格子看看結果。",
            "raise NotImplementedError('還沒寫好也沒關係，慢慢來')",
        ],
        "exercise": (
            "**這是練習版。** 看到 ✏️ 的地方，就是請你動手寫的程式碼；寫好之後，執行它下面的測試格子，就會知道對不對。\n"
            "\n"
            "- 從上到下，一格一格按 `Shift + Enter` 執行。\n"
            "- 每一格都可以自由修改、重新執行；弄亂了也沒關係，重新下載一份就好。\n"
            "- 卡住的時候，先回去看看網站上的動畫，再試一次。真的想不出來，也可以打開[解答版]({solution})對照看看。"
        ),
        "solution": (
            "**這是解答版。** 所有程式碼都已經完成，可以直接從頭執行到尾。\n"
            "\n"
            "建議先試著自己完成[練習版]({exercise})，再回來對照；就算寫法和這裡不一樣，只要測試都通過，就是很好的答案。"
        ),
        # check() 的訊息：解答版不能出現 bad；練習版應該出現 todo
        "bad": ("✗", "⚠️", "還沒有完成", "還差一點點"),
        "todo": "還沒有完成",
    },
    "en": {
        "placeholder": [
            "# ✏️ Write your code here. When you are done, run the test cell below to see how it went.",
            "raise NotImplementedError('Not written yet, and that is okay. Take your time.')",
        ],
        "exercise": (
            "**This is the exercise edition.** Wherever you see ✏️, it is your turn to write the code; when you are done, run the test cell below it to find out whether it is right.\n"
            "\n"
            "- Run the cells from top to bottom, one at a time, with `Shift + Enter`.\n"
            "- Feel free to change and rerun any cell. If things get messy, just download a fresh copy.\n"
            "- When you get stuck, go back to the animation on the website and try again. If you really cannot work it out, open the [solution edition]({solution}) and compare."
        ),
        "solution": (
            "**This is the solution edition.** All the code is complete, so you can run it from top to bottom.\n"
            "\n"
            "We suggest trying the [exercise edition]({exercise}) on your own first and then coming back to compare. Even if your code looks different, it is a fine answer as long as the tests pass."
        ),
        "bad": ("✗", "⚠️", "is not finished yet", "Almost there"),
        "todo": "is not finished yet",
    },
    "ja": {
        "placeholder": [
            "# ✏️ ここにコードを書いてください。書けたら、下のテストのセルを実行して結果を見てみましょう。",
            "raise NotImplementedError('まだ書けていなくても大丈夫。ゆっくりでいいですよ')",
        ],
        "exercise": (
            "**これは練習版です。** ✏️ のところが、あなたに書いてもらうコードです。書けたら、その下のテストのセルを実行すると、正しいかどうかが分かります。\n"
            "\n"
            "- 上から順に、一つずつ `Shift + Enter` で実行してください。\n"
            "- どのセルも自由に書き換えて、何度でも実行できます。ぐちゃぐちゃになったら、もう一度ダウンロードすれば大丈夫です。\n"
            "- 行き詰まったら、サイトのアニメーションをもう一度見てから試してみましょう。どうしても分からないときは、[解答版]({solution})と見比べてください。"
        ),
        "solution": (
            "**これは解答版です。** すべてのコードが完成しているので、最初から最後までそのまま実行できます。\n"
            "\n"
            "まず[練習版]({exercise})に自分で挑戦してから、見比べに戻ってくるのがおすすめです。書き方がここと違っていても、テストがすべて通れば立派な答えです。"
        ),
        "bad": ("✗", "⚠️", "まだ完成していません", "あと少し"),
        "todo": "まだ完成していません",
    },
}


def lang_of_path(path) -> str:
    """content/en/... 或 code/notebooks/en/... 之類的路徑屬於哪個語言（預設中文）。"""
    parts = set(getattr(path, "parts", ()))
    for lang in ("en", "ja"):
        if lang in parts:
            return lang
    return "zh"
