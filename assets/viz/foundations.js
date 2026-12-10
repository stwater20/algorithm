/*
 * 第一部「基礎」（第 1～3 章）的互動圖解
 *
 *   ch01-sorter               實例 → 演算法 → 輸出：自己餵一組數字，再用規格檢查輸出對不對
 *   ch01-race                 好演算法和快電腦賽跑：O(n²) 的快電腦 vs. O(n log n) 的舊筆電
 *   ch02-invariant-max        迴圈不變量：找最大值（初始化、維持、終止）
 *   ch02-insertion-invariant  迴圈不變量：插入排序
 *   ch02-cost-count           RAM 模型：數一數插入排序每一行被執行了幾次
 *   ch02-recursion-tree       分治法的遞迴樹：T(n) = T(⌈n/2⌉) + T(⌊n/2⌋) + n
 *   ch03-bounds               O、Ω、Θ 的「證人」c 與 n₀：挑兩個函數，調整 c，看從哪裡開始成立
 *
 * 規範請看 content/GUIDE.md。產生 frames 的函式都是純函式（不碰 DOM），可以離線檢查。
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具（純函式）                                              */
  /* ------------------------------------------------------------------ */
  const group3 = (x) => String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  const listText = (a) => '[' + a.join(', ') + ']';
  const round1 = (x) => Math.round(x * 10) / 10;
  const SUP = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '-': '⁻' };
  const SUB = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };
  const sup = (k) => String(k).split('').map((ch) => SUP[ch] || ch).join('');
  const sub = (k) => String(k).split('').map((ch) => SUB[ch] || ch).join('');
  const sum = (a) => a.reduce((s, x) => s + x, 0);

  /** 用「萬、億、兆」寫大數字，例如 23000000 → 2,300 萬。 */
  function zhCount(x) {
    const unit = (v, u) => (v >= 100 ? group3(Math.round(v)) : String(round1(v))) + ' ' + u;
    if (x < 1e4) return group3(Math.round(x));
    if (x < 1e8) return unit(x / 1e4, '萬');
    if (x < 1e12) return unit(x / 1e8, '億');
    if (x < 1e16) return unit(x / 1e12, '兆');
    return '約 10' + sup(Math.round(Math.log10(x)));
  }

  /** 把秒數寫成好讀的中文。 */
  function zhDuration(s) {
    if (s < 1e-6) return '不到 1 微秒';
    if (s < 1e-3) return `約 ${Math.max(1, Math.round(s * 1e6))} 微秒`;
    if (s < 1) return `約 ${Math.max(1, Math.round(s * 1e3))} 毫秒`;
    if (s < 60) return `約 ${s < 10 ? round1(s) : Math.round(s)} 秒`;
    if (s < 3600) return `約 ${round1(s / 60)} 分鐘`;
    if (s < 86400) return `約 ${round1(s / 3600)} 小時`;
    const days = s / 86400;
    if (days < 365.25) return `約 ${days < 10 ? round1(days) : Math.round(days)} 天`;
    const y = days / 365.25;
    if (y < 1e4) return `約 ${y < 10 ? round1(y) : group3(Math.round(y))} 年`;
    if (y < 1e8) return `約 ${group3(Math.round(y / 1e4))} 萬年`;
    if (y < 1.38e10) return `約 ${round1(y / 1e8)} 億年`;
    return '比宇宙目前的年齡還要久';
  }

  /* 英文與日文版的大數字和時間（中文版用上面的 zhCount、zhDuration） */
  /** 英文的大數字：23000000 → 23 million。 */
  function enCount(x) {
    const unit = (v, u) => (v >= 100 ? group3(Math.round(v)) : String(round1(v))) + ' ' + u;
    if (x < 1e6) return group3(Math.round(x));
    if (x < 1e9) return unit(x / 1e6, 'million');
    if (x < 1e12) return unit(x / 1e9, 'billion');
    if (x < 1e15) return unit(x / 1e12, 'trillion');
    return 'about 10' + sup(Math.round(Math.log10(x)));
  }
  /** 日文和中文一樣用「万、億、兆」。 */
  const jaCount = (x) => zhCount(x).replace('萬', '万');
  const count = (x) => V.L(zhCount(x), enCount(x), jaCount(x));
  /** 英文的單複數：plural(1, 'step', 'steps') → '1 step'。 */
  const plural = (k, one, many) => `${k} ${k === 1 ? one : many}`;

  function enDuration(s) {
    const about = (v, u) => `about ${v} ${u}${v === 1 ? '' : 's'}`;
    if (s < 1e-6) return 'under 1 microsecond';
    if (s < 1e-3) return about(Math.max(1, Math.round(s * 1e6)), 'microsecond');
    if (s < 1) return about(Math.max(1, Math.round(s * 1e3)), 'millisecond');
    if (s < 60) return about(s < 10 ? round1(s) : Math.round(s), 'second');
    if (s < 3600) return about(round1(s / 60), 'minute');
    if (s < 86400) return about(round1(s / 3600), 'hour');
    const days = s / 86400;
    if (days < 365.25) return about(days < 10 ? round1(days) : Math.round(days), 'day');
    const y = days / 365.25;
    if (y < 1e6) return about(y < 10 ? round1(y) : group3(Math.round(y)), 'year');
    if (y < 1e9) return `about ${y < 1e8 ? round1(y / 1e6) : Math.round(y / 1e6)} million years`;
    if (y < 1.38e10) return `about ${round1(y / 1e9)} billion years`;
    return 'longer than the universe has existed';
  }

  function jaDuration(s) {
    if (s < 1e-6) return '1 マイクロ秒未満';
    if (s < 1e-3) return `約 ${Math.max(1, Math.round(s * 1e6))} マイクロ秒`;
    if (s < 1) return `約 ${Math.max(1, Math.round(s * 1e3))} ミリ秒`;
    if (s < 60) return `約 ${s < 10 ? round1(s) : Math.round(s)} 秒`;
    if (s < 3600) return `約 ${round1(s / 60)} 分`;
    if (s < 86400) return `約 ${round1(s / 3600)} 時間`;
    const days = s / 86400;
    if (days < 365.25) return `約 ${days < 10 ? round1(days) : Math.round(days)} 日`;
    const y = days / 365.25;
    if (y < 1e4) return `約 ${y < 10 ? round1(y) : group3(Math.round(y))} 年`;
    if (y < 1e8) return `約 ${group3(Math.round(y / 1e4))} 万年`;
    if (y < 1.38e10) return `約 ${round1(y / 1e8)} 億年`;
    return '宇宙の今の年齢よりも長い時間';
  }
  const duration = (s) => V.L(zhDuration(s), enDuration(s), jaDuration(s));
  /** 日文句子裡，數字開頭的時間前面補一個半形空格：「では 1 マイクロ秒未満」。 */
  const jaSp = (t) => (/^\d/.test(t) ? ` ${t}` : t);

  const pad = (a, n) => a.concat(Array(Math.max(0, n - a.length)).fill(null));

  /** 一排格子用的小容器：不依賴 .viz-stage.cells 的樣式，自己排成一列。 */
  function rowBox(stage, title) {
    const t = V.el('p', null, title);
    t.style.cssText = 'margin:0.5rem 0 0.15rem;font-size:0.8rem;color:var(--muted)';
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.1rem';
    stage.append(t, box);
    return box;
  }

  /** 迴圈不變量的說明框：上面一行是階段，下面一行是代入實際數值的不變量。 */
  function invariantPanel(stage) {
    const box = V.el('div');
    box.style.cssText = 'margin-top:0.7rem;padding:0.6rem 0.9rem;border:1px dashed var(--line-strong);border-radius:12px;font-size:0.9rem;line-height:1.7';
    const phase = V.el('strong');
    const text = V.el('span');
    box.append(phase, text);
    stage.append(box);
    return (f) => {
      phase.textContent = f.phase ? V.L(`【${f.phase}】`, `${f.phase}: `, `【${f.phase}】`) : '';
      text.textContent = f.inv || '';
    };
  }

  /** 沒有播放器的圖解，用 figure 裡現成的 .viz-msg（沒有就自己建一個）。 */
  function messageOf(fig) {
    let msg = fig.querySelector('.viz-msg');
    if (!msg) {
      msg = V.el('p', 'viz-msg');
      msg.setAttribute('aria-live', 'polite');
      fig.querySelector('.viz-stage').after(msg);
    }
    return msg;
  }

  const select = (options, value) => {
    const s = V.el('select');
    options.forEach(([v, label]) => {
      const o = V.el('option', null, label);
      o.value = String(v);
      s.append(o);
    });
    s.value = String(value);
    return s;
  };

  const flexRow = () => {
    const d = V.el('div');
    d.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:0.5rem 1rem;margin:0.2rem 0 0.5rem';
    return d;
  };

  /* ================================================================== */
  /* ch01-sorter：實例 → 演算法 → 輸出                                    */
  /* ================================================================== */
  function verifyFrames(inst, out, algo, F) {
    const n = out.length;
    const base = { inp: inst.slice(), out: out.slice(), line: 0 };
    const bad = [];
    for (let k = 0; k + 1 < n; k++) if (out[k] > out[k + 1]) bad.push(k);
    const st = {};
    for (let k = 0; k < n; k++) st[k] = 'good';
    bad.forEach((k) => { st[k] = 'bad'; st[k + 1] = 'bad'; });
    let first;
    if (n <= 1) first = V.L(`用排序問題的規格來檢查。第一個條件「每個數字都不大於右邊的鄰居」：輸出只有 ${n} 個數字，沒有鄰居可以比，自然成立。`, `Let's check the output against the specification of the sorting problem. Condition one, "no number is bigger than its right-hand neighbor": the output has only ${plural(n, 'number', 'numbers')}, so there are no neighbors to compare, and the condition holds automatically.`, `ソート問題の仕様で確かめます。一つ目の条件「どの数字も右隣より大きくない」：出力には数字が ${n} 個しかなく、比べる隣がないので、自然に成り立ちます。`);
    else if (bad.length) first = V.L(`用排序問題的規格來檢查。第一個條件「每個數字都不大於右邊的鄰居」：${out[bad[0]]} 卻比右邊的 ${out[bad[0] + 1]} 大${bad.length > 1 ? `，一共有 ${bad.length} 對鄰居順序反了` : ''}，不符合（紅色）。`, `Let's check the output against the specification of the sorting problem. Condition one, "no number is bigger than its right-hand neighbor": but ${out[bad[0]]} is bigger than ${out[bad[0] + 1]} on its right${bad.length > 1 ? `, and ${bad.length} pairs of neighbors are out of order in all` : ''}. The condition fails (red).`, `ソート問題の仕様で確かめます。一つ目の条件「どの数字も右隣より大きくない」：ところが ${out[bad[0]]} は右隣の ${out[bad[0] + 1]} より大きくなっています${bad.length > 1 ? `。順番が逆の隣どうしは全部で ${bad.length} 組あります` : ''}。条件を満たしていません（赤）。`);
    else first = V.L(`用排序問題的規格來檢查。第一個條件「每個數字都不大於右邊的鄰居」：${n - 1} 對鄰居全部符合（綠色）。`, `Let's check the output against the specification of the sorting problem. Condition one, "no number is bigger than its right-hand neighbor": ${n - 1 === 1 ? 'the one pair of neighbors passes' : `all ${n - 1} pairs of neighbors pass`} (green).`, `ソート問題の仕様で確かめます。一つ目の条件「どの数字も右隣より大きくない」：隣どうしの ${n - 1} 組がすべて満たしています（緑）。`);
    F.push({ ...base, outStates: st, msg: first });
    const sortedIn = inst.slice().sort((x, y) => x - y), sortedOut = out.slice().sort((x, y) => x - y);
    const same = listText(sortedIn) === listText(sortedOut);
    F.push({
      ...base,
      outStates: st,
      msg: same
        ? V.L(`第二個條件「輸出用的正好是輸入的那些數字」：兩邊整理一下都是 ${listText(sortedIn)}，一個不多、一個不少，符合。`, `Condition two, "the output uses exactly the numbers from the input": tidied up, both sides are ${listText(sortedIn)}, with nothing extra and nothing missing. The condition holds.`, `二つ目の条件「出力は入力の数字をちょうどそのまま使っている」：両方を整理すると、どちらも ${listText(sortedIn)} で、多すぎも足りなさもありません。条件を満たしています。`)
        : V.L(`第二個條件「輸出用的正好是輸入的那些數字」：輸入是 ${listText(sortedIn)}，輸出卻是 ${listText(sortedOut)}，不符合。`, `Condition two, "the output uses exactly the numbers from the input": the input is ${listText(sortedIn)}, but the output is ${listText(sortedOut)}. The condition fails.`, `二つ目の条件「出力は入力の数字をちょうどそのまま使っている」：入力は ${listText(sortedIn)} なのに、出力は ${listText(sortedOut)} です。条件を満たしていません。`),
    });
    const ok = !bad.length && same;
    let msg;
    if (algo === 'select') {
      msg = ok
        ? V.L(`兩個條件都符合，這個實例的輸出是正確的。而且不管你餵它哪一組數字，「每次挑最小的」都會停下來並給出正確的輸出，所以我們說它是一個正確的演算法。`, `Both conditions hold, so the output for this instance is correct. What's more, no matter which numbers you feed it, "pick the smallest each time" always stops and gives a correct output. That is why we call it a correct algorithm.`, `二つの条件をどちらも満たしているので、このインスタンスの出力は正しいです。しかも、どんな数字の組を与えても「毎回いちばん小さいものを選ぶ」方法は必ず止まり、正しい出力を返します。だから、これは正しいアルゴリズムだと言えます。`)
        : V.L(`輸出不符合規格，這個實例讓方法一出錯了。`, `The output does not meet the specification: this instance trips up method 1.`, `出力が仕様を満たしていません。このインスタンスで方法 1 は間違えました。`);
    } else {
      msg = ok
        ? V.L(`兩個條件都符合，這一次碰巧答對了。不過「只掃一趟」並不是正確的演算法：正確的演算法必須對「每一個」實例都答對，換成 [3, 2, 1] 試試看，它就會出錯。`, `Both conditions hold, so this time it happened to get the right answer. But "just one pass" is not a correct algorithm: a correct algorithm must get every single instance right. Try [3, 2, 1] instead and it goes wrong.`, `二つの条件をどちらも満たしていて、今回はたまたま正解でした。でも「1 回だけ走査する」方法は正しいアルゴリズムではありません。正しいアルゴリズムは「すべての」インスタンスで正解しなければならないからです。[3, 2, 1] で試すと、間違えてしまいます。`)
        : V.L(`輸出不符合規格，所以 ${listText(inst)} 這個實例讓「只掃一趟」出錯了。只要找得到一個會出錯的實例，就足以說明這個方法不是正確的演算法。`, `The output does not meet the specification, so the instance ${listText(inst)} trips up "just one pass." Finding even one instance where a method fails is enough to show that it is not a correct algorithm.`, `出力が仕様を満たしていないので、${listText(inst)} というインスタンスで「1 回だけ走査する」方法は間違えました。間違える例が一つでも見つかれば、その方法が正しいアルゴリズムではないと示すのに十分です。`);
    }
    F.push({ ...base, outStates: st, msg });
    return F;
  }

  function selectFrames(inst) {
    const n = inst.length, taken = new Set(), B = [], F = [];
    const dims = () => { const s = {}; taken.forEach((k) => { s[k] = 'dim'; }); return s; };
    const snap = (o) => F.push({ inp: inst.slice(), out: pad(B, n), ...o, inStates: { ...dims(), ...(o.inStates || {}) } });
    snap({ line: 1, msg: V.L(`${listText(inst)} 是排序問題的一個「實例」（instance）。演算法要把它變成一列由小到大的輸出，而且輸出必須正好用到這些數字。`, `${listText(inst)} is one instance of the sorting problem: one concrete input. The algorithm has to turn it into an output that runs from smallest to largest and uses exactly these numbers.`, `${listText(inst)} はソート問題の一つの「インスタンス」（instance、具体的な入力）です。アルゴリズムはこれを小さい順に並んだ出力に変えなければならず、しかも出力はちょうどこれらの数字を使う必要があります。`) });
    snap({ line: 2, msg: V.L('方法一的想法很樸素：先準備一列空的輸出，然後每次從輸入裡挑出最小的數字，接到輸出的最後面。', 'Method 1 has a plain and simple idea: start with an empty output row, then keep picking the smallest number from the input and adding it to the end of the output.', '方法 1 の考え方は素朴です。まず空の出力の列を用意し、入力からいちばん小さい数字を選んでは、出力の最後につなげていきます。') });
    while (taken.size < n) {
      let m = -1;
      for (let k = 0; k < n; k++) if (!taken.has(k) && (m < 0 || inst[k] < inst[m])) m = k;
      const left = inst.filter((_, k) => !taken.has(k));
      snap({
        line: 4,
        inStates: { [m]: 'compare' },
        msg: left.length === 1 ? V.L(`輸入只剩下 ${inst[m]} 一個數字，它自然就是最小的。`, `Only ${inst[m]} is left in the input, so it is naturally the smallest.`, `入力には ${inst[m]} が一つ残っているだけなので、それが当然いちばん小さい数字です。`) : V.L(`輸入裡還剩 ${listText(left)}，其中最小的是 ${inst[m]}。`, `The input still holds ${listText(left)}; the smallest of these is ${inst[m]}.`, `入力にはまだ ${listText(left)} が残っています。その中でいちばん小さいのは ${inst[m]} です。`),
      });
      taken.add(m);
      B.push(inst[m]);
      snap({ line: 6, outStates: { [B.length - 1]: 'swap' }, msg: V.L(`把 ${inst[m]} 從輸入拿走，接到輸出的最後面。輸出現在是 ${listText(B)}。`, `Take ${inst[m]} out of the input and add it to the end of the output. The output is now ${listText(B)}.`, `${inst[m]} を入力から取り出し、出力の最後につなげます。出力はいま ${listText(B)} です。`) });
    }
    snap({ line: 7, msg: V.L(`輸入已經拿空了，回傳輸出 ${listText(B)}。演算法說它做完了，但輸出到底對不對？接下來用規格檢查看看。`, `The input is empty, so return the output ${listText(B)}. The algorithm says it is done, but is the output really right? Let's check it against the specification.`, `入力が空になったので、出力 ${listText(B)} を返します。アルゴリズムは終わったと言っていますが、出力は本当に正しいのでしょうか？次に仕様で確かめてみましょう。`) });
    return verifyFrames(inst, B, 'select', F);
  }

  function onePassFrames(inst) {
    const a = inst.slice(), n = a.length, F = [];
    const snap = (o) => F.push({ inp: inst.slice(), out: a.slice(), ...o });
    F.push({ inp: inst.slice(), out: pad([], n), line: 8, msg: V.L(`實例是 ${listText(inst)}。方法二想偷懶：把輸入抄一份到輸出，從左到右只走一趟，看到相鄰的兩個順序反了就交換。`, `The instance is ${listText(inst)}. Method 2 tries to cut corners: copy the input to the output, walk from left to right just once, and swap any two neighbors that are out of order.`, `インスタンスは ${listText(inst)} です。方法 2 は手を抜こうとします。入力を出力に写し、左から右へ 1 回だけ進みながら、順番が逆の隣どうしを見つけたら入れ替えます。`) });
    snap({ line: 9, msg: V.L('先把輸入原封不動地抄到輸出，接下來只在輸出這一列上動手。', 'First, copy the input to the output exactly as it is. From here on we only work on the output row.', 'まず入力をそのまま出力に写します。ここからは出力の列だけを操作します。') });
    for (let i = 0; i + 1 < n; i++) {
      if (a[i] > a[i + 1]) {
        snap({ line: 11, outStates: { [i]: 'compare', [i + 1]: 'compare' }, msg: V.L(`比較 ${a[i]} 和 ${a[i + 1]}：左邊比較大，順序反了，交換它們。`, `Compare ${a[i]} and ${a[i + 1]}: the left one is bigger, so they are out of order. Swap them.`, `${a[i]} と ${a[i + 1]} を比べます：左のほうが大きく、順番が逆なので入れ替えます。`) });
        [a[i], a[i + 1]] = [a[i + 1], a[i]];
        snap({ line: 12, outStates: { [i]: 'swap', [i + 1]: 'swap' }, msg: V.L(`交換好了，輸出現在是 ${listText(a)}。`, `Swapped. The output is now ${listText(a)}.`, `入れ替えました。出力はいま ${listText(a)} です。`) });
      } else {
        snap({ line: 11, outStates: { [i]: 'compare', [i + 1]: 'compare' }, msg: V.L(`比較 ${a[i]} 和 ${a[i + 1]}：左邊沒有比較大，順序是對的，不用動。`, `Compare ${a[i]} and ${a[i + 1]}: the left one is not bigger, so they are in order. Leave them be.`, `${a[i]} と ${a[i + 1]} を比べます：左のほうが大きくはないので、順番は正しく、そのままで大丈夫です。`) });
      }
    }
    snap({ line: 13, msg: V.L(`走完一趟就停下來，回傳 ${listText(a)}。它真的排好了嗎？接下來用規格檢查看看。`, `After one pass it stops and returns ${listText(a)}. Is that really sorted? Let's check it against the specification.`, `1 回走査したところで止まり、${listText(a)} を返します。本当に並んでいるでしょうか？次に仕様で確かめてみましょう。`) });
    return verifyFrames(inst, a, 'onepass', F);
  }

  const sorterFrames = (inst, algo) => (algo === 'onepass' ? onePassFrames(inst) : selectFrames(inst));

  /** 把使用者輸入的文字變成數字陣列（最多 10 個，每個介於 −99 和 999 之間）。 */
  function parseNumbers(text) {
    const parts = String(text).split(/[\s,，、;；]+/).filter(Boolean);
    const nums = [];
    for (const p of parts) {
      if (!/^-?\d+$/.test(p)) return null;
      const v = parseInt(p, 10);
      if (v < -99 || v > 999) return null;
      nums.push(v);
    }
    return nums.length && nums.length <= 10 ? nums : null;
  }

  function setupSorter(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const r1 = V.cells(rowBox(stage, V.L('輸入（這一次的實例）', 'Input (this instance)', '入力（今回のインスタンス）')));
    const r2 = V.cells(rowBox(stage, V.L('輸出', 'Output', '出力')));
    V.legend(fig, [['compare', V.L('正在看的數字', 'Number being looked at', '見ている数字')], ['swap', V.L('剛剛放進輸出', 'Just added to the output', '出力に入れたところ')], ['dim', V.L('已經從輸入拿走', 'Taken from the input', '入力から取り出し済み')], ['good', V.L('符合規格', 'Meets the specification', '仕様を満たす')], ['bad', V.L('違反規格', 'Breaks the specification', '仕様に反する')]]);
    const player = new V.Player(fig, (f) => {
      r1({ cells: f.inp, states: f.inStates });
      r2({ cells: f.out, states: f.outStates });
    });
    const input = V.el('input');
    input.type = 'text';
    input.setAttribute('aria-label', V.L('輸入幾個整數，用逗號或空白分開', 'Enter a few integers, separated by commas or spaces', '整数をいくつか、カンマか空白で区切って入力してください'));
    const algo = select([['select', V.L('方法一：每次挑最小的', 'Method 1: pick the smallest each time', '方法 1：毎回いちばん小さいものを選ぶ')], ['onepass', V.L('方法二：只掃一趟', 'Method 2: just one pass', '方法 2：1 回だけ走査する')]], 'select');
    const run = () => {
      const nums = parseNumbers(input.value);
      if (!nums) {
        player.load([{ inp: [], out: [], line: 0, msg: V.L('看不太懂這組輸入。請輸入 1 到 10 個介於 −99 和 999 之間的整數，用逗號或空白分開，例如 5, 2, 9, 1。', 'Hmm, that input is hard to read. Please enter 1 to 10 integers between −99 and 999, separated by commas or spaces, for example 5, 2, 9, 1.', 'この入力はうまく読み取れませんでした。−99 から 999 までの整数を 1〜10 個、カンマか空白で区切って入力してください。例：5, 2, 9, 1') }]);
        return;
      }
      player.load(sorterFrames(nums, algo.value));
    };
    const use = (nums) => { input.value = nums.join(', '); run(); };
    const randomInstance = () => Array.from({ length: V.narrow() ? 5 : 7 }, () => V.rand(1, 60));
    input.addEventListener('change', run);
    algo.addEventListener('change', run);
    player.extra.append(
      V.field(V.L('實例', 'Instance', 'インスタンス'), input),
      V.field(V.L('演算法', 'Algorithm', 'アルゴリズム'), algo),
      V.button(V.L('換一個隨機實例', 'New random instance', 'ランダムなインスタンスに変える'), () => use(randomInstance())),
      V.button(V.L('讓方法二出錯的實例', 'An instance that breaks method 2', '方法 2 が間違えるインスタンス'), () => { algo.value = 'onepass'; use([3, 2, 1]); }),
      V.button(V.L('方法二碰巧答對的實例', 'An instance method 2 gets right by luck', '方法 2 がたまたま正解するインスタンス'), () => { algo.value = 'onepass'; use([1, 2, 5, 4]); }),
    );
    use([5, 2, 9, 1, 7]);
  }

  /* ================================================================== */
  /* ch01-race：好演算法 vs. 快電腦                                       */
  /* ================================================================== */
  // 我們自己的設定：新的電競桌機每秒 300 億步，跑一個需要 n² 步的方法；
  // 十年前的舊筆電每秒只有 5,000 萬步，跑一個需要 60·n·log₂n 步的方法（常數故意給得很不利）。
  const RACE = { fast: 3e10, slow: 5e7, cSlow: 60 };
  const raceTimes = (n, boost) => ({
    fast: (n * n) / (RACE.fast * boost),
    slow: (RACE.cSlow * n * Math.log2(Math.max(n, 2))) / RACE.slow,
  });
  function raceCrossover(boost) {
    const K = (RACE.cSlow * RACE.fast * boost) / RACE.slow; // 打平時 n = K · log₂ n
    let n = K * 20;
    for (let k = 0; k < 60; k++) n = K * Math.log2(n);
    return n;
  }
  const sig2 = (x) => { const p = 10 ** (Math.floor(Math.log10(x)) - 1); return Math.round(x / p) * p; };

  /** 數字後面接單位：「35 筆」、「70 萬筆」。 */
  const withUnit = (x, u) => { const s = zhCount(x); return /\d$/.test(s) ? `${s} ${u}` : `${s}${u}`; };
  const timesText = (r) => (r >= 1e4 ? `${withUnit(r, '倍')}` : `${r < 10 ? round1(r) : group3(Math.round(r))} 倍`);
  const withUnitJa = (x, u) => { const s = jaCount(x); return /\d$/.test(s) ? `${s} ${u}` : `${s}${u}`; };
  const timesEn = (r) => `${r < 10 ? round1(r) : enCount(r)} times`;
  const timesJa = (r) => (r >= 1e4 ? withUnitJa(r, '倍') : `${r < 10 ? round1(r) : group3(Math.round(r))} 倍`);

  function raceReport(n, boost) {
    const t = raceTimes(n, boost), cross = sig2(raceCrossover(boost));
    const pc = boost > 1 ? V.L(`速度再快 ${group3(boost)} 倍的電競桌機`, `gaming PC, now ${group3(boost)} times faster,`, `さらに ${group3(boost)} 倍速くしたゲーミング PC`) : V.L('電競桌機', 'gaming PC', 'ゲーミング PC');
    const head = V.L(`要排好 ${withUnit(n, '筆')}資料：${pc}跑 n² 步的方法，需要${zhDuration(t.fast)}；十年前的舊筆電跑 n log n 等級的方法，需要${zhDuration(t.slow)}。`, `Sorting ${enCount(n)} items: the ${pc} running the n²-step method takes ${enDuration(t.fast)}, while the ten-year-old laptop running an n log n method takes ${enDuration(t.slow)}. `, `${withUnitJa(n, '件')}のデータを並べ替えるのにかかる時間は、${pc}（n² ステップの方法）では${jaSp(jaDuration(t.fast))}、10 年前の古いノート PC（n log n クラスの方法）では${jaSp(jaDuration(t.slow))}です。`);
    const r = Math.max(t.fast, t.slow) / Math.min(t.fast, t.slow);
    let who;
    if (r < 1.15) who = V.L('這時候兩台幾乎一樣快。', 'Right now the two are almost exactly as fast. ', 'いまは二台の速さがほぼ同じです。');
    else if (t.fast < t.slow) who = V.L(`這時候桌機比較快，快了大約 ${timesText(r)}。`, `Right now the gaming PC wins: it is about ${timesEn(r)} faster. `, `いまはゲーミング PC のほうが約 ${timesJa(r)}速いです。`);
    else who = V.L(`這時候舊筆電反而比較快，快了大約 ${timesText(r)}。`, `Right now the old laptop actually wins: it is about ${timesEn(r)} faster. `, `いまは古いノート PC のほうが、かえって約 ${timesJa(r)}速いです。`);
    const tail = n < cross
      ? V.L(`兩者大約在 n ≈ ${withUnit(cross, '時')}打平；資料比這少的時候，硬體的優勢還看得出來。`, `The two break even at around n ≈ ${enCount(cross)}; with less data than that, the hardware advantage still shows.`, `二台は n ≈ ${jaCount(cross)}あたりで並びます。データがそれより少ないうちは、ハードウェアの強みがまだ見えます。`)
      : V.L(`兩者大約在 n ≈ ${withUnit(cross, '時')}就打平了；超過這個點之後，好演算法的領先只會越拉越大。`, `The two break even at around n ≈ ${enCount(cross)}; past that point, the better algorithm's lead only keeps growing.`, `二台は n ≈ ${jaCount(cross)}あたりで並びます。そこを越えると、よいアルゴリズムのリードは広がる一方です。`);
    return head + who + tail;
  }

  function setupRace(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = messageOf(fig);
    let n = 23000000, boost = 1;

    const control = flexRow();
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '10';
    slider.max = '90';
    slider.step = '1';
    slider.style.flex = '1 1 12rem';
    slider.setAttribute('aria-label', V.L('資料量 n（對數刻度，從 10 到 10 億）', 'Input size n (log scale, from 10 to 1 billion)', 'データ量 n（対数目盛り、10 から 10 億まで）'));
    const out = V.el('output');
    out.style.cssText = 'font-weight:700;min-width:8em;font-variant-numeric:tabular-nums';
    control.append(V.el('span', null, V.L('資料量', 'Input size', 'データ量')), slider, out);

    const makeRow = (name) => {
      const wrap = V.el('div');
      wrap.style.cssText = 'display:grid;grid-template-columns:5.2rem minmax(0,1fr);gap:0.25rem 0.9rem;align-items:center;padding:0.7rem 0;border-bottom:1px solid var(--line)';
      const label = V.el('strong', null, name);
      label.style.fontSize = '0.92rem';
      const track = V.el('div');
      track.style.cssText = 'height:0.65rem;border-radius:99px;background:var(--line);overflow:hidden';
      const fill = V.el('div');
      fill.style.cssText = 'height:100%;width:0;border-radius:99px;transition:width 0.3s ease';
      track.append(fill);
      const meta = V.el('div');
      meta.style.cssText = 'grid-column:2;display:flex;flex-wrap:wrap;justify-content:space-between;gap:0 1rem;font-size:0.82rem;color:var(--muted)';
      const info = V.el('span'), time = V.el('span');
      time.style.cssText = 'font-weight:700;color:var(--ink)';
      meta.append(info, time);
      wrap.append(label, track, meta);
      return { wrap, fill, info, time };
    };
    const A = makeRow(V.L('電競桌機', 'Gaming PC', 'ゲーミング PC')), B = makeRow(V.L('舊筆電', 'Old laptop', '古いノート PC'));
    const note = V.el('p', null, V.L('長條的長度是「需要的時間」，用對數刻度畫：每往右一大格，時間就多十倍。', 'Bar length shows the time needed, drawn on a log scale: each equal step to the right means ten times more time.', 'バーの長さは「かかる時間」で、対数目盛りで描いています。右へ一定の幅だけ進むごとに、時間は 10 倍になります。'));
    note.style.cssText = 'margin:0.5rem 0 0;font-size:0.8rem;color:var(--muted)';
    stage.replaceChildren(control, A.wrap, B.wrap, note);
    V.legend(fig, [['good', V.L('比較快的那一台', 'The faster machine', '速いほうのマシン')], ['bad', V.L('比較慢的那一台', 'The slower machine', '遅いほうのマシン')]]);

    const pct = (s) => Math.max(1.5, Math.min(100, ((Math.log10(Math.max(s, 1e-7)) + 7) / 17) * 100));
    const update = () => {
      const t = raceTimes(n, boost);
      out.textContent = `n = ${count(n)}`;
      A.info.textContent = V.L(`n² 步的方法 · 每秒 ${withUnit(RACE.fast * boost, '步')}`, `Method with n² steps · ${enCount(RACE.fast * boost)} steps per second`, `n² ステップの方法 · 毎秒 ${withUnitJa(RACE.fast * boost, 'ステップ')}`);
      B.info.textContent = V.L(`60 n log₂ n 步的方法 · 每秒 ${withUnit(RACE.slow, '步')}`, `Method with 60 n log₂ n steps · ${enCount(RACE.slow)} steps per second`, `60 n log₂ n ステップの方法 · 毎秒 ${withUnitJa(RACE.slow, 'ステップ')}`);
      A.time.textContent = duration(t.fast);
      B.time.textContent = duration(t.slow);
      A.fill.style.width = pct(t.fast) + '%';
      B.fill.style.width = pct(t.slow) + '%';
      const aWins = t.fast <= t.slow;
      A.fill.style.background = aWins ? 'var(--c-good)' : 'var(--c-bad)';
      B.fill.style.background = aWins ? 'var(--c-bad)' : 'var(--c-good)';
      msg.textContent = raceReport(n, boost);
    };
    const setN = (v) => { n = v; slider.value = String(Math.round(10 * Math.log10(v))); update(); };
    slider.addEventListener('input', () => { n = Math.round(10 ** (+slider.value / 10)); update(); });

    const boostSel = select([[1, V.L('原本的桌機', 'The original PC', '元のゲーミング PC')], [10, V.L('桌機快 10 倍', 'PC 10 times faster', 'PC を 10 倍速く')], [100, V.L('桌機快 100 倍', 'PC 100 times faster', 'PC を 100 倍速く')], [1000, V.L('桌機快 1,000 倍', 'PC 1,000 times faster', 'PC を 1,000 倍速く')]], 1);
    boostSel.addEventListener('change', () => { boost = +boostSel.value; update(); });
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.button(V.L('一個班級（35 人）', 'One class (35 students)', '1 クラス（35 人）'), () => setN(35)),
      V.button(V.L('一所大學的學生（2 萬人）', 'Students at a university (20,000)', '大学の学生（2 万人）'), () => setN(20000)),
      V.button(V.L('全台灣的人口（約 2,300 萬）', 'Population of Taiwan (about 23 million)', '台湾の人口（約 2,300 万人）'), () => setN(23000000)),
      V.button(V.L('10 億筆網站紀錄', '1 billion website log entries', 'ウェブサイトの記録 10 億件'), () => setN(1e9)),
      V.field(V.L('硬體升級', 'Hardware upgrade', 'ハードウェアの強化'), boostSel),
    );
    msg.after(extra);
    setN(n);
  }

  /* ================================================================== */
  /* ch02-invariant-max：找最大值的迴圈不變量                              */
  /* ================================================================== */
  function maxFrames(input) {
    const a = input.slice(), n = a.length, F = [];
    let best = a[0], bi = 0;
    const seen = (i) => listText(a.slice(0, i));
    const st = (i, extra) => {
      const s = {};
      for (let k = 0; k < i; k++) s[k] = 'visited';
      s[bi] = 'pivot';
      return Object.assign(s, extra || {});
    };
    const mk = (i) => (i === bi ? { [bi]: 'best' } : { [bi]: 'best', [i]: 'i' });
    const snap = (o) => F.push({ arr: a.slice(), ...o });
    snap({
      line: 1, states: {}, phase: V.L('目標', 'Goal', '目標'),
      inv: V.L('不變量：每一輪開始前，best 都是 A[0..i−1]（已經看過的那一段）裡最大的數。', 'Invariant: before each round, best is the largest number in A[0..i−1] (the part we have already seen).', '不変条件：各回の始まりに、best は A[0..i−1]（もう見た部分）の中で最大の数である。'),
      msg: V.L(`我們想找出這 ${n} 個數字裡最大的一個。整個迴圈靠一句話撐著：「每一輪開始前，best 都是已經看過的那一段裡最大的數。」這句話就叫做迴圈不變量（loop invariant）。`, `We want the largest of these ${n} numbers. The whole loop rests on one sentence: "Before each round, best is the largest number in the part we have already seen." A sentence like this is called a loop invariant.`, `この ${n} 個の数字の中から最大のものを見つけます。ループ全体を支えているのは、「各回の始まりに、best はもう見た部分の中で最大の数である」という一文です。このような文をループ不変条件（loop invariant）と呼びます。`),
    });
    snap({
      line: 2, states: st(1), marks: { 0: 'best' }, phase: V.L('初始化', 'Initialization', '初期化'),
      inv: V.L(`best = ${best}，已經看過 A[0..0] = ${seen(1)}，其中最大的就是 ${best} ✓`, `best = ${best}; we have seen A[0..0] = ${seen(1)}, and its largest number is ${best} ✓`, `best = ${best}。見たのは A[0..0] = ${seen(1)} で、その最大は ${best} ✓`),
      msg: V.L(`初始化：先讓 best = A[0] = ${best}。這時候只看過 A[0] 一個數字，best 當然是其中最大的，所以第一輪開始前，不變量就已經成立了。`, `Initialization: set best = A[0] = ${best}. So far we have seen only one number, A[0], so best is of course the largest of them. The invariant already holds before the first round.`, `初期化：まず best = A[0] = ${best} とします。この時点で見たのは A[0] の一つだけなので、best がその中で最大なのは当然です。つまり 1 回目が始まる前に、不変条件はもう成り立っています。`),
    });
    for (let i = 1; i < n; i++) {
      snap({
        line: 4, states: st(i, { [i]: 'compare' }), marks: mk(i), phase: V.L('維持', 'Maintenance', '維持'),
        inv: V.L(`i = ${i}：best = ${best} 是 A[0..${i - 1}] = ${seen(i)} 裡最大的 ✓`, `i = ${i}: best = ${best} is the largest in A[0..${i - 1}] = ${seen(i)} ✓`, `i = ${i}：best = ${best} は A[0..${i - 1}] = ${seen(i)} の中で最大 ✓`),
        msg: V.L(`第 ${i} 輪開始前（i = ${i}）：已經看過 A[0..${i - 1}] = ${seen(i)}，best = ${best} 確實是其中最大的，不變量成立。`, `Before round ${i} (i = ${i}): we have seen A[0..${i - 1}] = ${seen(i)}, and best = ${best} really is the largest of them. The invariant holds.`, `${i} 回目の始まり（i = ${i}）：もう見たのは A[0..${i - 1}] = ${seen(i)} で、best = ${best} は確かにその中で最大です。不変条件は成り立っています。`),
      });
      if (a[i] > best) {
        const old = best;
        snap({
          line: 5, states: st(i, { [i]: 'compare' }), marks: mk(i), phase: V.L('維持', 'Maintenance', '維持'),
          inv: V.L(`正在比較 A[${i}] = ${a[i]} 和 best = ${old}`, `Comparing A[${i}] = ${a[i]} with best = ${old}`, `A[${i}] = ${a[i]} と best = ${old} を比較中`),
          msg: V.L(`比較 A[${i}] = ${a[i]} 和 best = ${old}：${a[i]} 比較大，看過的數字裡出現了新的最大值。`, `Compare A[${i}] = ${a[i]} with best = ${old}: ${a[i]} is bigger, so there is a new largest number among the ones we have seen.`, `A[${i}] = ${a[i]} と best = ${old} を比べます：${a[i]} のほうが大きいので、見た数字の中に新しい最大値が現れました。`),
        });
        best = a[i];
        bi = i;
        snap({
          line: 6, states: st(i + 1), marks: mk(i), phase: V.L('維持', 'Maintenance', '維持'),
          inv: V.L(`best = ${best} 是 A[0..${i}] = ${seen(i + 1)} 裡最大的 ✓`, `best = ${best} is the largest in A[0..${i}] = ${seen(i + 1)} ✓`, `best = ${best} は A[0..${i}] = ${seen(i + 1)} の中で最大 ✓`),
          msg: V.L(`把 best 改成 ${best}。現在看過的是 A[0..${i}]，best 依然是其中最大的，所以下一輪開始前，不變量照樣成立。這一步就是「維持」。`, `Change best to ${best}. We have now seen A[0..${i}], and best is still the largest of them, so the invariant holds again before the next round. This step is what we call "maintenance."`, `best を ${best} に変えます。見たのはいま A[0..${i}] で、best は相変わらずその中で最大なので、次の回の始まりにも不変条件は成り立ちます。この一歩が「維持」です。`),
        });
      } else {
        snap({
          line: 5, states: st(i + 1, { [i]: 'compare' }), marks: mk(i), phase: V.L('維持', 'Maintenance', '維持'),
          inv: V.L(`best = ${best} 是 A[0..${i}] = ${seen(i + 1)} 裡最大的 ✓`, `best = ${best} is the largest in A[0..${i}] = ${seen(i + 1)} ✓`, `best = ${best} は A[0..${i}] = ${seen(i + 1)} の中で最大 ✓`),
          msg: V.L(`比較 A[${i}] = ${a[i]} 和 best = ${best}：${a[i]} 沒有比較大，best 不用改。${best} 依然是 A[0..${i}] 裡最大的，下一輪開始前不變量照樣成立。`, `Compare A[${i}] = ${a[i]} with best = ${best}: ${a[i]} is not bigger, so best stays the same. ${best} is still the largest in A[0..${i}], so the invariant holds again before the next round.`, `A[${i}] = ${a[i]} と best = ${best} を比べます：${a[i]} は大きくないので、best はそのままです。${best} は相変わらず A[0..${i}] の中で最大なので、次の回の始まりにも不変条件は成り立ちます。`),
        });
      }
    }
    snap({
      line: 7, states: st(n), marks: { [bi]: 'best' }, phase: V.L('終止', 'Termination', '終了'),
      inv: V.L(`i = ${n}：best = ${best} 是 A[0..${n - 1}]，也就是全部數字裡最大的 ✓`, `i = ${n}: best = ${best} is the largest in A[0..${n - 1}], which is every number ✓`, `i = ${n}：best = ${best} は A[0..${n - 1}]、つまりすべての数字の中で最大 ✓`),
      msg: V.L(`終止：當 i 變成 n = ${n}，迴圈就停了。把 i = ${n} 代入不變量，得到「best 是 A[0..${n - 1}] 裡最大的數」，而 A[0..${n - 1}] 正是全部的數字，所以回傳的 ${best} 一定是正確答案。`, `Termination: once i reaches n = ${n}, the loop stops. Plugging i = ${n} into the invariant gives "best is the largest number in A[0..${n - 1}]," and A[0..${n - 1}] is every number we have. So the ${best} we return must be the right answer.`, `終了：i が n = ${n} になると、ループは止まります。不変条件に i = ${n} を代入すると「best は A[0..${n - 1}] の中で最大の数である」となり、A[0..${n - 1}] はまさにすべての数字です。だから返す ${best} は必ず正しい答えです。`),
    });
    snap({
      line: 0, states: st(n), marks: { [bi]: 'best' }, phase: V.L('回顧', 'Looking back', 'ふり返り'),
      inv: V.L('初始化讓它一開始就成立；維持讓它每一輪都不會壞掉；終止時把它和迴圈停下來的條件放在一起，就得到正確性。', 'Initialization makes it true from the start; maintenance keeps it from breaking in any round; at termination, combining it with the reason the loop stopped gives us correctness.', '初期化で最初から成り立たせ、維持でどの回でも崩れないようにし、終了でループが止まる条件と組み合わせると、正しさが得られます。'),
      msg: V.L('回顧一下：這就像推倒一排骨牌。第一塊會倒（初始化），每一塊倒下都會推倒下一塊（維持），所以最後一塊一定會倒（終止）。迴圈不變量就是用這種方式，保證迴圈結束時答案是對的。', 'Looking back: it is like a row of dominoes. The first one falls (initialization), and each falling domino knocks over the next (maintenance), so the last one is sure to fall (termination). That is how a loop invariant guarantees the answer is right when the loop ends.', 'ふり返ってみましょう。これはドミノ倒しに似ています。最初の一枚が倒れ（初期化）、どの一枚も倒れると次の一枚を倒す（維持）ので、最後の一枚も必ず倒れます（終了）。ループ不変条件は、こうしてループが終わったときの答えが正しいことを保証します。'),
    });
    return F;
  }

  function setupInvariantMax(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.1rem';
    stage.append(box);
    const r1 = V.cells(box);
    const r2 = invariantPanel(stage);
    V.legend(fig, [['visited', V.L('已經看過的 A[0..i−1]', 'A[0..i−1], already seen', 'もう見た A[0..i−1]')], ['pivot', V.L('目前的 best', 'The current best', 'いまの best')], ['compare', V.L('正在看的 A[i]', 'A[i], the one being looked at', '見ている A[i]')]]);
    const player = new V.Player(fig, (f) => { r1(f); r2(f); });
    const size = () => (V.narrow() ? 6 : 8);
    const run = (d) => player.load(maxFrames(d));
    const randomData = () => Array.from({ length: size() }, () => V.rand(1, 60));
    player.extra.append(
      V.button(V.L('換一組隨機數字', 'New random numbers', 'ランダムな数字に変える'), () => run(randomData())),
      V.button(V.L('最大的在最前面', 'Largest comes first', '最大が先頭'), () => run(randomData().sort((x, y) => y - x))),
      V.button(V.L('一個比一個大', 'Each bigger than the last', 'だんだん大きくなる'), () => run(randomData().sort((x, y) => x - y))),
    );
    run([23, 8, 41, 17, 56, 32, 9, 44].slice(0, size()));
  }

  /* ================================================================== */
  /* ch02-insertion-invariant：插入排序的迴圈不變量                        */
  /* ================================================================== */
  function insertionInvFrames(input) {
    const a = input.slice(), n = a.length, orig = input.slice(), F = [];
    const snap = (o) => F.push({ arr: a.slice(), ...o });
    const green = (hi, extra) => {
      const s = {};
      for (let k = 0; k <= hi; k++) s[k] = 'sorted';
      return Object.assign(s, extra || {});
    };
    const invText = (i) => V.L(`A[0..${i - 1}] = ${listText(a.slice(0, i))}，正是原本前 ${i} 個數 ${orig.slice(0, i).join('、')} 排好的樣子 ✓`, `A[0..${i - 1}] = ${listText(a.slice(0, i))} is exactly the original first ${i} numbers (${orig.slice(0, i).join(', ')}) in sorted order ✓`, `A[0..${i - 1}] = ${listText(a.slice(0, i))} は、もとの先頭 ${i} 個 ${orig.slice(0, i).join('、')} を並べた形そのもの ✓`);
    const moving = V.L('搬移的途中，左邊這一段會暫時被打亂；不變量不需要每一刻都成立，只要在每一輪「開始前」成立就好。', 'While numbers are being shifted, the left part is briefly out of order. That is fine: the invariant does not have to hold every moment, only at the start of each round.', '移動の途中では、左側の部分が一時的に乱れます。不変条件はいつでも成り立つ必要はなく、各回の「始まり」に成り立っていれば十分です。');
    snap({
      line: 1, states: {}, phase: V.L('目標', 'Goal', '目標'),
      inv: V.L('不變量：每一輪開始前，A[0..i−1] 由原本的前 i 個數組成，而且已經由小到大排好。', 'Invariant: before each round, A[0..i−1] consists of the original first i numbers, already sorted from smallest to largest.', '不変条件：各回の始まりに、A[0..i−1] はもとの先頭 i 個の数でできていて、小さい順に並んでいる。'),
      msg: V.L(`插入排序的迴圈不變量是：「每一輪開始前，左邊的 A[0..i−1] 正好是原本的前 i 個數，而且已經排好。」綠色的區域就是這一段，我們一起看它怎麼一路成立到最後。`, `The loop invariant for insertion sort is: "Before each round, the left part A[0..i−1] is exactly the original first i numbers, already sorted." The green area is that part. Let's watch it stay true all the way to the end.`, `挿入ソートのループ不変条件は「各回の始まりに、左側の A[0..i−1] はちょうどもとの先頭 i 個の数で、もう並んでいる」です。緑の部分がその区間です。これが最後までずっと成り立つ様子を一緒に見ていきましょう。`),
    });
    for (let i = 1; i < n; i++) {
      snap({
        line: 3, states: green(i - 1), marks: { [i]: 'i' }, phase: i === 1 ? V.L('初始化', 'Initialization', '初期化') : V.L('維持', 'Maintenance', '維持'),
        inv: invText(i),
        msg: i === 1
          ? V.L(`初始化：i = 1 時，左邊的 A[0..0] = [${a[0]}] 只有一個數字。它就是原本的第一個數，而一個數字自己就算是排好的，所以不變量一開始就成立。`, `Initialization: when i = 1, the left part A[0..0] = [${a[0]}] holds a single number. It is the original first number, and one number on its own counts as sorted, so the invariant holds right from the start.`, `初期化：i = 1 のとき、左側の A[0..0] = [${a[0]}] は数字一つだけです。これはもとの最初の数で、数字一つならそれだけで並んでいると言えるので、不変条件は最初から成り立ちます。`)
          : V.L(`第 ${i} 輪開始前（i = ${i}）：綠色的 A[0..${i - 1}] = ${listText(a.slice(0, i))} 由原本前 ${i} 個數組成，而且已經排好，不變量成立。`, `Before round ${i} (i = ${i}): the green A[0..${i - 1}] = ${listText(a.slice(0, i))} is made of the original first ${i} numbers and is already sorted. The invariant holds.`, `${i} 回目の始まり（i = ${i}）：緑の A[0..${i - 1}] = ${listText(a.slice(0, i))} はもとの先頭 ${i} 個の数でできていて、もう並んでいます。不変条件は成り立っています。`),
      });
      const key = a[i];
      let j = i - 1, pos = i;
      snap({ line: 4, states: green(i - 1, { [i]: 'key' }), phase: V.L('維持', 'Maintenance', '維持'), inv: invText(i), msg: V.L(`拿起 key = A[${i}] = ${key}，讓 j 從 ${j} 開始往左找，準備在排好的那一段裡替它找一個位置。`, `Pick up key = A[${i}] = ${key}, and let j start at ${j} and move left, looking for a spot for it in the sorted part.`, `key = A[${i}] = ${key} を手に取り、j を ${j} から左へ動かして、並んだ部分の中に置き場所を探します。`) });
      while (j >= 0 && a[j] > key) {
        snap({ line: 6, states: green(i, { [pos]: 'key', [j]: 'compare' }), phase: V.L('搬移中', 'Shifting', '移動中'), inv: moving, msg: V.L(`A[${j}] = ${a[j]} 比 key = ${key} 大，請它往右挪一格。`, `A[${j}] = ${a[j]} is bigger than key = ${key}, so we ask it to shift one step right.`, `A[${j}] = ${a[j]} は key = ${key} より大きいので、右へ一つずれてもらいます。`) });
        a[j + 1] = a[j];
        a[j] = key;
        pos = j;
        j--;
        snap({ line: 7, states: green(i, { [pos]: 'key', [pos + 1]: 'swap' }), phase: V.L('搬移中', 'Shifting', '移動中'), inv: moving, msg: V.L(`${a[pos + 1]} 挪到了位置 ${pos + 1}，key 也跟著往左靠近一格。`, `${a[pos + 1]} moved to position ${pos + 1}, and key moved one step closer to the left.`, `${a[pos + 1]} は位置 ${pos + 1} に移り、key も一つ左へ近づきました。`) });
      }
      const why = j < 0 ? V.L(`key = ${key} 一路走到了最前面，它比左邊所有的數都小。`, `key = ${key} went all the way to the front: it is smaller than every number that was on its left. `, `key = ${key} は先頭まで進みました。左側のどの数よりも小さいからです。`) : V.L(`A[${j}] = ${a[j]} 沒有比 key = ${key} 大，停下來。`, `A[${j}] = ${a[j]} is not bigger than key = ${key}, so we stop. `, `A[${j}] = ${a[j]} は key = ${key} より大きくないので、ここで止まります。`);
      snap({
        line: 9, states: green(i, { [pos]: 'key' }), phase: V.L('維持', 'Maintenance', '維持'),
        inv: V.L(`A[0..${i}] = ${listText(a.slice(0, i + 1))}，是原本前 ${i + 1} 個數排好的樣子 ✓`, `A[0..${i}] = ${listText(a.slice(0, i + 1))} is the original first ${i + 1} numbers in sorted order ✓`, `A[0..${i}] = ${listText(a.slice(0, i + 1))} は、もとの先頭 ${i + 1} 個を並べた形 ✓`),
        msg: V.L(`${why}把 ${key} 放在位置 ${pos}。現在 A[0..${i}] 是原本前 ${i + 1} 個數排好的樣子，下一輪開始前不變量依然成立，這就是「維持」。`, `${why}Put ${key} at position ${pos}. Now A[0..${i}] is the original first ${i + 1} numbers in sorted order, so the invariant still holds before the next round. That is "maintenance."`, `${why}${key} を位置 ${pos} に置きます。これで A[0..${i}] はもとの先頭 ${i + 1} 個を並べた形になり、次の回の始まりにも不変条件は成り立ちます。これが「維持」です。`),
      });
    }
    snap({
      line: 10, states: green(n - 1), phase: V.L('終止', 'Termination', '終了'),
      inv: V.L(`i = ${n}：A[0..${n - 1}] = ${listText(a)}，是原本全部 ${n} 個數排好的樣子 ✓`, `i = ${n}: A[0..${n - 1}] = ${listText(a)} is ${n === 1 ? 'the one original number' : `all ${n} original numbers`} in sorted order ✓`, `i = ${n}：A[0..${n - 1}] = ${listText(a)} は、もとの ${n} 個すべてを並べた形 ✓`),
      msg: V.L(`終止：i 變成 n = ${n} 時迴圈結束。把 i = ${n} 代入不變量，就得到「A[0..${n - 1}]，也就是整個陣列，由原本的 ${n} 個數組成，而且排好了」。這正是排序問題要求的輸出。`, `Termination: the loop ends when i becomes n = ${n}. Plugging i = ${n} into the invariant gives "A[0..${n - 1}], the whole array, consists of the original ${n === 1 ? 'number' : `${n} numbers`} and is sorted." That is exactly the output the sorting problem asks for.`, `終了：i が n = ${n} になるとループは終わります。不変条件に i = ${n} を代入すると「A[0..${n - 1}]、つまり配列全体は、もとの ${n} 個の数でできていて、並んでいる」となります。これこそソート問題が求める出力です。`),
    });
    return F;
  }

  function setupInsertionInvariant(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.1rem';
    stage.append(box);
    const r1 = V.cells(box);
    const r2 = invariantPanel(stage);
    V.legend(fig, [['sorted', V.L('不變量說的那一段 A[0..i−1]', 'A[0..i−1], the part the invariant talks about', '不変条件が述べる区間 A[0..i−1]')], ['key', V.L('手上的 key', 'The key in hand', '手に持っている key')], ['compare', V.L('正在比較', 'Comparing', '比較中')], ['swap', V.L('剛剛往右挪', 'Just shifted right', '右へずれたところ')]]);
    const player = new V.Player(fig, (f) => { r1(f); r2(f); });
    const size = () => (V.narrow() ? 5 : 7);
    const run = (d) => player.load(insertionInvFrames(d));
    const randomData = () => Array.from({ length: size() }, () => V.rand(1, 60));
    player.extra.append(
      V.button(V.L('換一組隨機數字', 'New random numbers', 'ランダムな数字に変える'), () => run(randomData())),
      V.button(V.L('已經排好的情況', 'Already sorted', 'もう並んでいる場合'), () => run(randomData().sort((x, y) => x - y))),
      V.button(V.L('完全反過來的情況', 'Completely reversed', '完全に逆順の場合'), () => run(randomData().sort((x, y) => y - x))),
    );
    run([31, 12, 45, 7, 26, 50, 19].slice(0, size()));
  }

  /* ================================================================== */
  /* ch02-cost-count：RAM 模型，數一數每一行執行了幾次                      */
  /* ================================================================== */
  const COST_ROWS = [
    [V.L('第 2 行', 'Line 2', '2 行目'), V.L('for 的檢查', 'for check', 'for の判定')],
    [V.L('第 3 行', 'Line 3', '3 行目'), 'key = a[i]'],
    [V.L('第 4 行', 'Line 4', '4 行目'), 'j = i - 1'],
    [V.L('第 5 行', 'Line 5', '5 行目'), V.L('while 的檢查', 'while check', 'while の判定')],
    [V.L('第 6 行', 'Line 6', '6 行目'), 'a[j + 1] = a[j]'],
    [V.L('第 7 行', 'Line 7', '7 行目'), 'j -= 1'],
    [V.L('第 8 行', 'Line 8', '8 行目'), 'a[j + 1] = key'],
  ];

  /** 只數次數、不記錄過程：給「最好／最壞情況」比較用。 */
  function costCounts(input) {
    const a = input.slice(), n = a.length, cnt = [0, 0, 0, 0, 0, 0, 0];
    for (let i = 1; i < n; i++) {
      cnt[0]++; cnt[1]++; cnt[2]++;
      const key = a[i];
      let j = i - 1;
      for (;;) {
        cnt[3]++;
        if (!(j >= 0 && a[j] > key)) break;
        a[j + 1] = a[j];
        j--;
        cnt[4]++; cnt[5]++;
      }
      a[j + 1] = key;
      cnt[6]++;
    }
    cnt[0]++;
    return cnt;
  }

  function costFrames(input) {
    const a = input.slice(), n = a.length, F = [], cnt = [0, 0, 0, 0, 0, 0, 0];
    const green = (hi, extra) => {
      const s = {};
      for (let k = 0; k <= hi; k++) s[k] = 'sorted';
      return Object.assign(s, extra || {});
    };
    const snap = (rows, o) => {
      const mstates = {};
      rows.forEach((r) => { mstates[`${r},0`] = 'active'; mstates[`${r},1`] = 'changed'; });
      if (rows.length) mstates[`${COST_ROWS.length},1`] = 'changed';
      const grid = COST_ROWS.map((r, k) => [r[1], cnt[k]]).concat([[V.L('每一行的成本都當作 1', 'Each line costs 1', '各行のコストを 1 とする'), sum(cnt)]]);
      F.push({ arr: a.slice(), grid, mstates, ...o });
    };
    snap([], {
      line: 1, cellStates: {},
      msg: V.L(`用 RAM 模型來數步驟：假設每一行程式執行一次，都花固定的時間（這裡簡單當作 1）。這樣只要數清楚每一行「被執行了幾次」，加起來就是總步數。這個實例有 n = ${n} 個數字。`, `Let's count steps with the RAM model: assume that every time a line of code runs, it takes a fixed amount of time (here we simply call it 1). Then all we need is how many times each line runs, and the total is the number of steps. This instance has n = ${n} ${n === 1 ? 'number' : 'numbers'}.`, `RAM モデルでステップを数えます。プログラムの各行は、1 回実行するたびに一定の時間がかかるとします（ここでは簡単に 1 とします）。すると、各行が「何回実行されたか」を数えて足せば、それが全体のステップ数になります。このインスタンスの数字は n = ${n} 個です。`),
    });
    for (let i = 1; i < n; i++) {
      cnt[0]++;
      snap([0], { line: 2, cellStates: green(i - 1), msg: V.L(`第 2 行：檢查 i = ${i} ≤ n − 1 = ${n - 1}，成立，進入第 ${i} 輪。第 2 行目前執行了 ${cnt[0]} 次。`, `Line 2: check i = ${i} ≤ n − 1 = ${n - 1}. It holds, so round ${i} begins. So far line 2 has run ${plural(cnt[0], 'time', 'times')}.`, `2 行目：i = ${i} ≤ n − 1 = ${n - 1} を判定します。成り立つので ${i} 回目に入ります。2 行目はここまでに ${cnt[0]} 回実行されました。`) });
      const key = a[i];
      let j = i - 1, pos = i, t = 0;
      cnt[1]++; cnt[2]++;
      snap([1, 2], { line: 3, cellStates: green(i - 1, { [i]: 'key' }), msg: V.L(`第 3、4 行：拿起 key = ${key}，讓 j = ${j}。這兩行每一輪都剛好執行一次，不管輸入長什麼樣子。`, `Lines 3 and 4: pick up key = ${key} and set j = ${j}. These two lines run exactly once per round, no matter what the input looks like.`, `3、4 行目：key = ${key} を手に取り、j = ${j} とします。この 2 行は、入力がどんな形でも、各回ちょうど 1 回ずつ実行されます。`) });
      for (;;) {
        cnt[3]++;
        t++;
        const go = j >= 0 && a[j] > key;
        const look = j >= 0 ? { [j]: 'compare' } : {};
        let m;
        if (j < 0) m = V.L(`第 5 行：j = −1，已經走到最前面了，條件不成立，離開 while。這最後一次「不成立」的檢查也要算一步。`, `Line 5: j = −1, so we have reached the front. The condition is false, so we leave the while loop. This last "false" check counts as a step too.`, `5 行目：j = −1 で、もう先頭まで来ました。条件は成り立たないので while を抜けます。この最後の「成り立たない」判定も 1 ステップに数えます。`);
        else if (go) m = V.L(`第 5 行：A[${j}] = ${a[j]} 比 key = ${key} 大，條件成立，要再搬一次。第 5 行目前執行了 ${cnt[3]} 次。`, `Line 5: A[${j}] = ${a[j]} is bigger than key = ${key}, so the condition holds and we shift once more. So far line 5 has run ${plural(cnt[3], 'time', 'times')}.`, `5 行目：A[${j}] = ${a[j]} は key = ${key} より大きいので、条件が成り立ち、もう一度ずらします。5 行目はここまでに ${cnt[3]} 回実行されました。`);
        else m = V.L(`第 5 行：A[${j}] = ${a[j]} 沒有比 key = ${key} 大，條件不成立，離開 while。這最後一次「不成立」的檢查也要算一步。`, `Line 5: A[${j}] = ${a[j]} is not bigger than key = ${key}, so the condition is false and we leave the while loop. This last "false" check counts as a step too.`, `5 行目：A[${j}] = ${a[j]} は key = ${key} より大きくないので、条件は成り立たず、while を抜けます。この最後の「成り立たない」判定も 1 ステップに数えます。`);
        snap([3], { line: 5, cellStates: green(i, { [pos]: 'key', ...look }), msg: m });
        if (!go) break;
        a[j + 1] = a[j];
        a[j] = key;
        pos = j;
        j--;
        cnt[4]++; cnt[5]++;
        snap([4, 5], { line: 6, cellStates: green(i, { [pos]: 'key', [pos + 1]: 'swap' }), msg: V.L(`第 6、7 行：把 ${a[pos + 1]} 往右搬一格，j 變成 ${j < 0 ? '−' + (-j) : j}。這兩行要執行幾次，取決於 key 得往左走多遠。`, `Lines 6 and 7: shift ${a[pos + 1]} one step right, and j becomes ${j < 0 ? '−' + (-j) : j}. How many times these two lines run depends on how far left key has to travel.`, `6、7 行目：${a[pos + 1]} を右へ一つずらし、j は ${j < 0 ? '−' + (-j) : j} になります。この 2 行が何回実行されるかは、key が左へどこまで進むかで決まります。`) });
      }
      cnt[6]++;
      snap([6], { line: 8, cellStates: green(i), msg: V.L(`第 8 行：把 key = ${key} 放進位置 ${pos}。這一輪第 5 行一共檢查了 ${t} 次，我們把它記成 t${sub(i)} = ${t}。`, `Line 8: put key = ${key} at position ${pos}. In this round, line 5 checked ${plural(t, 'time', 'times')} in all; we record that as t${sub(i)} = ${t}.`, `8 行目：key = ${key} を位置 ${pos} に置きます。この回で 5 行目は全部で ${t} 回判定しました。これを t${sub(i)} = ${t} と書きます。`) });
    }
    cnt[0]++;
    snap([0], { line: 2, cellStates: green(n - 1), msg: V.L(`第 2 行：i = ${n} 已經超過 n − 1 = ${n - 1}，迴圈結束。這最後一次失敗的檢查也算，所以第 2 行一共執行了 n = ${n} 次。`, `Line 2: i = ${n} is now past n − 1 = ${n - 1}, so the loop ends. This last failed check counts too, so line 2 ran n = ${n} ${n === 1 ? 'time' : 'times'} in all.`, `2 行目：i = ${n} は n − 1 = ${n - 1} を超えたので、ループは終わります。この最後の失敗した判定も数えるので、2 行目は全部で n = ${n} 回実行されました。`) });
    const ascending = [], descending = [];
    for (let k = 0; k < n; k++) { ascending.push(k); descending.push(n - k); }
    const best = sum(costCounts(ascending)), worst = sum(costCounts(descending));
    snap([], {
      line: 0, cellStates: green(n - 1),
      msg: V.L(`完成！這個實例一共執行了 ${sum(cnt)} 步。同樣是 n = ${n}，已經排好的輸入只要 ${best} 步（最好情況），完全反過來的輸入要 ${worst} 步（最壞情況）。差別全部來自第 5～7 行：內層迴圈要跑幾次，取決於輸入長什麼樣子。`, `Done! This instance took ${plural(sum(cnt), 'step', 'steps')} in all. With the same n = ${n}, an input that is already sorted needs only ${plural(best, 'step', 'steps')} (the best case), while a completely reversed input needs ${plural(worst, 'step', 'steps')} (the worst case). The whole difference comes from lines 5 to 7: how many times the inner loop runs depends on what the input looks like.`, `完成です！このインスタンスでは全部で ${sum(cnt)} ステップ実行しました。同じ n = ${n} でも、もう並んでいる入力なら ${best} ステップ（最良の場合）、完全に逆順の入力なら ${worst} ステップ（最悪の場合）です。違いはすべて 5〜7 行目から来ています。内側のループが何回回るかは、入力の形で決まるのです。`),
    });
    return F;
  }

  function setupCostCount(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.6rem';
    const tableBox = V.el('div', 'matrix');
    stage.append(box, tableBox);
    const r1 = V.cells(box);
    const r2 = V.matrix(tableBox, { rowLabels: COST_ROWS.map((r) => r[0]).concat([V.L('合計', 'Total', '合計')]), colLabels: [V.L('這一行在做什麼', 'What this line does', 'この行がしていること'), V.L('執行次數', 'Times run', '実行回数')], corner: V.L('行號', 'Line', '行') });
    V.legend(fig, [['key', V.L('手上的 key', 'The key in hand', '手に持っている key')], ['compare', V.L('正在比較', 'Comparing', '比較中')], ['swap', V.L('剛剛往右搬', 'Just shifted right', '右へずらしたところ')], ['changed', V.L('剛剛加一的次數', 'Count that just went up by one', 'いま 1 増えた回数')]]);
    const player = new V.Player(fig, (f) => {
      r1({ arr: f.arr, states: f.cellStates });
      r2({ grid: f.grid, states: f.mstates });
    });
    const size = () => (V.narrow() ? 5 : 7);
    const run = (d) => player.load(costFrames(d));
    const randomData = () => Array.from({ length: size() }, () => V.rand(1, 60));
    player.extra.append(
      V.button(V.L('換一組隨機數字', 'New random numbers', 'ランダムな数字に変える'), () => run(randomData())),
      V.button(V.L('最好情況：已經排好', 'Best case: already sorted', '最良の場合：もう並んでいる'), () => run(randomData().sort((x, y) => x - y))),
      V.button(V.L('最壞情況：完全反過來', 'Worst case: completely reversed', '最悪の場合：完全に逆順'), () => run(randomData().sort((x, y) => y - x))),
    );
    run([24, 9, 37, 15, 8, 42, 30].slice(0, size()));
  }

  /* ================================================================== */
  /* ch02-recursion-tree：合併排序的遞迴樹                                 */
  /* ================================================================== */
  function levelSizes(n) {
    const levels = [];
    let cur = [n];
    while (cur.length) {
      levels.push(cur);
      const next = [];
      cur.forEach((s) => { if (s > 1) next.push(Math.ceil(s / 2), Math.floor(s / 2)); });
      cur = next;
    }
    return levels;
  }
  const nodeCost = (s) => (s > 1 ? s : 1);

  function rtBuild(size, depth, maxDepth, cur) {
    const node = { label: String(size), sub: V.L(`花 ${nodeCost(size)}`, `cost ${nodeCost(size)}`, `コスト ${nodeCost(size)}`), cls: cur < 0 ? 'done' : depth === cur ? 'current' : 'visited' };
    if (size > 1 && depth < maxDepth) node.children = [rtBuild(Math.ceil(size / 2), depth + 1, maxDepth, cur), rtBuild(Math.floor(size / 2), depth + 1, maxDepth, cur)];
    return node;
  }

  /** 把一層的大小整理成「2 個大小 3、2 個大小 2」以及「2 × 3 + 2 × 2」。 */
  function describeLevel(sizes) {
    const counts = new Map();
    sizes.forEach((s) => counts.set(s, (counts.get(s) || 0) + 1));
    const keys = [...counts.keys()].sort((x, y) => y - x);
    const words = V.L(keys.map((s) => `${counts.get(s)} 個大小 ${s} 的子問題`).join('、'), keys.map((s) => `${plural(counts.get(s), 'subproblem', 'subproblems')} of size ${s}`).join(' and '), keys.map((s) => `大きさ ${s} の部分問題が ${counts.get(s)} 個`).join('、'));
    const terms = keys.map((s) => (counts.get(s) === 1 ? `${nodeCost(s)}` : `${counts.get(s)} × ${nodeCost(s)}`));
    return { words, expr: terms.join(' + ') };
  }

  function rtFrames(n) {
    const levels = levelSizes(n), D = levels.length - 1, F = [];
    const costs = levels.map((ls) => sum(ls.map(nodeCost)));
    const T = sum(costs);
    const pow2 = (n & (n - 1)) === 0;
    F.push({
      tree: rtBuild(n, 0, 0, 0), line: n > 1 ? 1 : 2,
      msg: n === 1 ? V.L('只有 1 個數字時不用再切，直接回傳，花 1 步：T(1) = 1。', 'With just 1 number there is nothing to split, so we return right away at a cost of 1 step: T(1) = 1.', '数字が 1 個だけなら切る必要はなく、そのまま返します。かかるのは 1 ステップ：T(1) = 1。') : V.L(`要排好 n = ${n} 個數字，合併排序會切成兩半、各自排好，再花大約 ${n} 步把兩半合併。寫成遞迴式就是 T(${n}) = T(${Math.ceil(n / 2)}) + T(${Math.floor(n / 2)}) + ${n}。圓圈裡是子問題的大小，底下的小字是它「自己這一層」要花的步數。`, `To sort n = ${n} numbers, merge sort cuts them in half, sorts each half, then spends about ${n} steps merging the two halves. As a recurrence, that is T(${n}) = T(${Math.ceil(n / 2)}) + T(${Math.floor(n / 2)}) + ${n}. Each circle shows the size of a subproblem, and the small text below it is the number of steps spent at that node itself.`, `n = ${n} 個の数字を並べるために、マージソートは半分に切ってそれぞれを並べ、最後に約 ${n} ステップかけて二つをマージします。漸化式で書くと T(${n}) = T(${Math.ceil(n / 2)}) + T(${Math.floor(n / 2)}) + ${n} です。円の中は部分問題の大きさ、下の小さな字はその節点「自身」がかけるステップ数です。`),
    });
    for (let d = 1; d <= D; d++) {
      const sizes = levels[d];
      const allLeaves = sizes.every((s) => s === 1);
      const { words, expr } = describeLevel(sizes);
      const how = allLeaves
        ? V.L('它們都只剩 1 個數字，不用再切，在第 2、3 行直接回傳，每個花 1 步。', 'Each of them holds just 1 number, so there is nothing more to split: they return right away at lines 2 and 3, at a cost of 1 step each. ', 'どれも数字が 1 個だけなので、もう切る必要はなく、2、3 行目でそのまま返します。それぞれ 1 ステップです。')
        : sizes.some((s) => s === 1)
          ? V.L('大小 1 的直接回傳、花 1 步；其他的子問題合併時，要花和自己大小一樣多的步數。', 'The ones of size 1 return right away at a cost of 1 step; each of the others spends as many steps merging as its own size. ', '大きさ 1 のものはそのまま返して 1 ステップ。ほかの部分問題は、マージに自分の大きさと同じだけのステップがかかります。')
          : V.L('每個子問題合併時，要花和自己大小一樣多的步數。', 'Each subproblem spends as many steps merging as its own size. ', 'どの部分問題も、マージに自分の大きさと同じだけのステップがかかります。');
      F.push({
        tree: rtBuild(n, 0, d, d), line: allLeaves ? 2 : 5,
        msg: V.L(`往下展開第 ${d} 層：這一層有 ${words}。${how}這一層加起來是 ${expr} = ${costs[d]}。`, `Expanding level ${d}: this level has ${words}. ${how}This level adds up to ${expr} = ${costs[d]}.`, `第 ${d} 層を展開します：この層には${words}あります。${how}この層の合計は ${expr} = ${costs[d]} です。`),
      });
    }
    const tail = pow2
      ? V.L(`n 是 2 的次方時，總共有 log₂ n + 1 = ${D + 1} 層，每一層剛好都是 n = ${n}，所以 T(n) = n log₂ n + n = ${T}。它成長的速度是 Θ(n log n)。`, `When n is a power of 2, there are log₂ n + 1 = ${D + 1} ${D + 1 === 1 ? 'level' : 'levels'}, and each one adds up to exactly n = ${n}, so T(n) = n log₂ n + n = ${T}. It grows like Θ(n log n).`, `n が 2 のべき乗のとき、層は全部で log₂ n + 1 = ${D + 1} 個あり、どの層の合計もちょうど n = ${n} なので、T(n) = n log₂ n + n = ${T} です。増え方は Θ(n log n) です。`)
      : V.L(`n 不是 2 的次方時，每一層最多是 n = ${n}，層數是 ⌈log₂ n⌉ + 1 = ${D + 1}，所以 T(n) 依然是 Θ(n log n) 的等級。`, `When n is not a power of 2, each level adds up to at most n = ${n}, and there are ⌈log₂ n⌉ + 1 = ${D + 1} levels, so T(n) still grows like Θ(n log n).`, `n が 2 のべき乗でないとき、各層の合計は多くても n = ${n} で、層の数は ⌈log₂ n⌉ + 1 = ${D + 1} なので、T(n) はやはり Θ(n log n) のオーダーです。`);
    F.push({ tree: rtBuild(n, 0, D, -1), line: 7, msg: V.L(`全部展開了，一共 ${D + 1} 層。把每一層的總和加起來：${costs.join(' + ')} = ${T}，這就是 T(${n})。${tail}`, `Fully expanded: ${plural(D + 1, 'level', 'levels')} in all. Adding up the level totals: ${costs.join(' + ')} = ${T}, which is T(${n}). ${tail}`, `すべて展開しました。層は全部で ${D + 1} 個です。各層の合計を足すと ${costs.join(' + ')} = ${T}、これが T(${n}) です。${tail}`) });
    return F;
  }

  function setupRecursionTree(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { label: V.L('合併排序的遞迴樹', 'The recursion tree of merge sort', 'マージソートの再帰木'), gapX: 40, gapY: 70 }), [['current', V.L('剛剛展開的這一層', 'Level just expanded', 'いま展開した層')], ['visited', V.L('已經展開的層', 'Levels already expanded', '展開済みの層')], ['done', V.L('全部加總完成', 'All added up', 'すべて合計済み')]]);
    const options = V.narrow() ? [4, 6, 8] : [4, 6, 8, 11, 16];
    const sel = select(options.map((k) => [k, `n = ${k}`]), 8);
    sel.addEventListener('change', () => player.load(rtFrames(+sel.value)));
    player.extra.append(V.field(V.L('資料量', 'Input size', 'データ量'), sel));
    player.load(rtFrames(8));
  }

  /* ================================================================== */
  /* ch03-bounds：O、Ω、Θ 的證人 c 與 n₀                                  */
  /* ================================================================== */
  const lg2 = (n) => Math.log2(n);
  // cls = [指數的底數 a, 多項式次方 b, log 的次方 k, 領頭係數]：函數大約是 係數 · aⁿ · nᵇ · (log n)ᵏ
  // exact：f 只有領頭那一項（沒有更小的項）。f 的其他項都是正的，所以常數剛好等於領頭係數時，答案可以直接判斷。
  const B_FUNCS = {
    f: [
      { label: '3n² + 5n + 20', v: (n) => 3 * n * n + 5 * n + 20, cls: [1, 2, 0, 3] },
      { label: 'n(n + 1) / 2', v: (n) => (n * (n + 1)) / 2, cls: [1, 2, 0, 0.5] },
      { label: '50n + 300', v: (n) => 50 * n + 300, cls: [1, 1, 0, 50] },
      { label: '4n log₂ n + 10', v: (n) => 4 * n * lg2(n) + 10, cls: [1, 1, 1, 4] },
      { label: '10√n', v: (n) => 10 * Math.sqrt(n), cls: [1, 0.5, 0, 10], exact: true },
      { label: 'n³ / 6', v: (n) => (n * n * n) / 6, cls: [1, 3, 0, 1 / 6], lead: '1/6', exact: true },
      { label: '2ⁿ', v: (n) => 2 ** n, ln: (n) => n * Math.LN2, cls: [2, 0, 0, 1], exact: true },
    ],
    g: [
      { label: '1', v: () => 1, cls: [1, 0, 0, 1] },
      { label: 'log₂ n', v: (n) => lg2(n), cls: [1, 0, 1, 1] },
      { label: '√n', v: (n) => Math.sqrt(n), cls: [1, 0.5, 0, 1] },
      { label: 'n', v: (n) => n, cls: [1, 1, 0, 1] },
      { label: 'n log₂ n', v: (n) => n * lg2(n), cls: [1, 1, 1, 1] },
      { label: 'n²', v: (n) => n * n, cls: [1, 2, 0, 1] },
      { label: 'n³', v: (n) => n * n * n, cls: [1, 3, 0, 1] },
      { label: '2ⁿ', v: (n) => 2 ** n, ln: (n) => n * Math.LN2, cls: [2, 0, 0, 1] },
    ],
  };
  const C_VALUES = [0.01, 0.02, 0.05, 0.1, 0.2, 0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 20, 28, 50, 100, 200, 500, 1000];
  const fmtC = (c) => (Number.isInteger(c) ? group3(c) : String(c));
  const fmtN = (n) => (n < 1e7 ? group3(n) : V.L(`約 10${sup(Math.round(Math.log10(n)))}`, `about 10${sup(Math.round(Math.log10(n)))}`, `約 10${sup(Math.round(Math.log10(n)))}`));

  const lnOf = (fn, n) => (fn.ln ? fn.ln(n) : Math.log(fn.v(n)));
  /** k1 · fn1(n) ≤ k2 · fn2(n)？數字太大時改用對數比較。 */
  function le(fn1, k1, fn2, k2, n) {
    const x = k1 * fn1.v(n), y = k2 * fn2.v(n);
    if (Number.isFinite(x) && Number.isFinite(y)) return x <= y;
    return Math.log(k1) + lnOf(fn1, n) <= Math.log(k2) + lnOf(fn2, n);
  }
  /**
   * 回傳一個 test(n)：這個 n 讓不等式成立嗎？
   * 常數剛好等於領頭係數時（例如 4n log₂ n + 10 和 4 · n log₂ n），差別只在很小的項，
   * n 很大時浮點數會把它們吃掉，所以直接用「f 的其他項都是正的」來判斷，不靠數值。
   */
  function makeTest(F, G, mode, c, c1) {
    const same = classCmp(F.cls, G.cls) === 0, L = F.cls[3] / G.cls[3];
    const upperK = c, lowerK = mode === 'Omega' ? c : c1;
    const upper = same && upperK === L ? () => !!F.exact : (n) => le(F, 1, G, upperK, n);
    const lower = same && lowerK === L ? () => true : (n) => le(G, lowerK, F, 1, n);
    if (mode === 'O') return upper;
    if (mode === 'Omega') return lower;
    return (n) => lower(n) && upper(n);
  }

  // 檢查的 n：1 到 2,000 每一個整數都看，之後每次放大 5%，一路看到 10¹⁵。
  const SCAN = (() => {
    const pts = [];
    for (let n = 1; n <= 2000; n++) pts.push(n);
    let x = 2000;
    while (x < 1e15) { x = Math.min(1e15, Math.floor(x * 1.05) + 1); pts.push(x); }
    return pts;
  })();

  /** n0：從這裡開始一直成立；failFrom：從這裡開始一直不成立。在 10¹⁵ 之內找不到就是 null。 */
  function scanBound(test) {
    let lastFail = -1, lastHold = -1;
    for (let k = 0; k < SCAN.length; k++) { if (test(SCAN[k])) lastHold = k; else lastFail = k; }
    const end = SCAN.length - 1;
    const refine = (k, want) => {
      let lo = SCAN[k], hi = SCAN[k + 1];
      while (hi - lo > 1) {
        const mid = Math.floor((lo + hi) / 2);
        if (test(mid) === want) hi = mid; else lo = mid;
      }
      return hi;
    };
    return {
      n0: lastFail === -1 ? 1 : lastFail === end ? null : refine(lastFail, true),
      failFrom: lastHold === -1 ? 1 : lastHold === end ? null : refine(lastHold, false),
    };
  }

  function classCmp(a, b) {
    for (let k = 0; k < 3; k++) if (a[k] !== b[k]) return a[k] < b[k] ? -1 : 1;
    return 0;
  }

  /** 純函式：算出 n₀ 與說明文字。 */
  function boundsReport(fi, gi, mode, c, c1, N) {
    const F = B_FUNCS.f[fi], G = B_FUNCS.g[gi];
    const fl = F.label, gl = G.label, cs = fmtC(c), c1s = fmtC(c1);
    const cmp = classCmp(F.cls, G.cls), L = F.cls[3] / G.cls[3], Ls = F.lead || fmtC(L);
    const test = makeTest(F, G, mode, c, c1);
    const scan = scanBound(test);
    let theory; // 'yes'：一定找得到 n₀；'no'：不可能；'tie'：常數剛好等於領頭係數，要看比較小的項
    if (mode === 'O') theory = cmp < 0 || (cmp === 0 && c > L) ? 'yes' : cmp > 0 || c < L ? 'no' : 'tie';
    else if (mode === 'Omega') theory = cmp > 0 || (cmp === 0 && c < L) ? 'yes' : cmp < 0 || c > L ? 'no' : 'tie';
    else theory = cmp !== 0 || c1 > L || c < L ? 'no' : c1 < L && c > L ? 'yes' : 'tie';

    const symName = mode === 'O' ? 'O' : mode === 'Omega' ? 'Ω' : 'Θ';
    const sym = `${fl} = ${symName}(${gl})`;
    const rel = mode === 'O' ? `${fl} ≤ ${cs} · ${gl}` : mode === 'Omega' ? `${fl} ≥ ${cs} · ${gl}` : `${c1s} · ${gl} ≤ ${fl} ≤ ${cs} · ${gl}`;
    const consts = mode === 'Theta' ? V.L(`c₁ = ${c1s}、c₂ = ${cs}`, `c₁ = ${c1s} and c₂ = ${cs}`, `c₁ = ${c1s}、c₂ = ${cs}`) : `c = ${cs}`;

    const okMsg = (n0) => {
      const pair = mode === 'Theta' ? `(c₁, c₂, n₀) = (${c1s}, ${cs}, ${fmtN(n0)})` : `(c, n₀) = (${cs}, ${fmtN(n0)})`;
      let m = V.L(`${consts} 時，從 n₀ = ${fmtN(n0)} 開始，${rel} 就一直成立（綠色區域）。所以 ${pair} 是一組「證人」，說明了 ${sym}。`, `With ${consts}, ${rel} holds for every n from n₀ = ${fmtN(n0)} on (the green area). So ${pair} is a set of "witnesses" showing that ${sym}.`, `${consts} のとき、n₀ = ${fmtN(n0)} から先では ${rel} がずっと成り立ちます（緑の部分）。だから ${pair} は ${sym} を示す「証人」の組です。`);
      m += n0 > 1 ? V.L('n₀ 之前不成立（紅色區域）也沒關係，定義只在乎夠大的 n。', ' It is fine that it fails before n₀ (the red area): the definition only cares about large enough n.', 'n₀ より前で成り立たない（赤い部分）のは問題ありません。定義が気にするのは十分大きな n だけです。') : V.L('這一組常數從 n = 1 就成立了。', ' These constants work right from n = 1.', 'この定数の組は n = 1 から成り立っています。');
      if (n0 > N) m += V.L('目前的 n₀ 在畫面的右邊，把「n 的範圍」調大一點就看得到。', ' This n₀ is past the right edge of the chart; widen the "Range of n" to see it.', 'いまの n₀ は画面の右の外にあります。「n の範囲」を広げると見えます。');
      return m;
    };
    const failTail = (ff) => {
      if (ff == null) return V.L(`以目前的 ${consts} 來說，這一天要到 10¹⁵ 之後才會來，但它終究會來。`, `With the current ${consts}, that day does not come until after 10¹⁵, but it does come eventually.`, `いまの ${consts} では、その日が来るのは 10¹⁵ より先ですが、いつかは必ず来ます。`);
      return V.L(`以目前的 ${consts} 來說，從 n = ${fmtN(ff)} 開始就一直不成立了${ff > N ? '（在畫面的右邊）' : '（紅色區域）'}。`, `With the current ${consts}, it fails for every n from ${fmtN(ff)} on ${ff > N ? '(past the right edge of the chart)' : '(the red area)'}.`, `いまの ${consts} では、n = ${fmtN(ff)} から先はずっと成り立ちません${ff > N ? '（画面の右の外）' : '（赤い部分）'}。`);
    };

    let ok, n0 = null, msg;
    if (theory === 'yes') {
      ok = true;
      if (scan.n0 != null) { n0 = scan.n0; msg = okMsg(n0); }
      else {
        let why;
        if (mode === 'O') why = cmp < 0 ? V.L(`${gl} 成長得比 ${fl} 快`, `${gl} grows faster than ${fl}`, `${gl} は ${fl} より速く増える`) : V.L(`兩者是同一個等級，而 c = ${cs} 比 f 的領頭係數 ${Ls} 大`, `the two grow at the same rate, and c = ${cs} is larger than f's leading coefficient ${Ls}`, `両者は同じオーダーで、c = ${cs} が f の最高次の係数 ${Ls} より大きい`);
        else if (mode === 'Omega') why = cmp > 0 ? V.L(`${fl} 成長得比 ${gl} 快`, `${fl} grows faster than ${gl}`, `${fl} は ${gl} より速く増える`) : V.L(`兩者是同一個等級，而 c = ${cs} 比 f 的領頭係數 ${Ls} 小`, `the two grow at the same rate, and c = ${cs} is smaller than f's leading coefficient ${Ls}`, `両者は同じオーダーで、c = ${cs} が f の最高次の係数 ${Ls} より小さい`);
        else why = V.L(`兩者是同一個等級，而且 f 的領頭係數 ${Ls} 落在 c₁ 和 c₂ 之間`, `the two grow at the same rate, and f's leading coefficient ${Ls} lies between c₁ and c₂`, `両者は同じオーダーで、f の最高次の係数 ${Ls} が c₁ と c₂ の間にある`);
        msg = V.L(`理論上一定找得到 n₀，因為${/^[A-Za-z0-9√]/.test(why) ? ' ' : ''}${why}；只是在 ${consts} 時，n₀ 比 10¹⁵ 還大，畫面放不下。所以 ${sym} 依然成立。`, `In theory an n₀ must exist, because ${why}; it is just that with ${consts}, n₀ is larger than 10¹⁵ and does not fit on the chart. So ${sym} still holds.`, `理論上 n₀ は必ず見つかります。${why}からです。ただ ${consts} のときは n₀ が 10¹⁵ より大きく、画面に収まりません。だから ${sym} はやはり成り立ちます。`);
      }
    } else if (theory === 'no') {
      ok = false;
      if (mode === 'O') {
        msg = cmp > 0
          ? V.L(`${fl} 成長得比 ${gl} 快：不管 c 選多大，總有一天 f(n) 會超過 c · g(n)，所以 ${fl} 不是 O(${gl})。${failTail(scan.failFrom)}`, `${fl} grows faster than ${gl}: no matter how big you make c, f(n) eventually overtakes c · g(n), so ${fl} is not O(${gl}). ${failTail(scan.failFrom)}`, `${fl} は ${gl} より速く増えます。c をどんなに大きくしても、いつかは f(n) が c · g(n) を超えるので、${fl} は O(${gl}) ではありません。${failTail(scan.failFrom)}`)
          : V.L(`兩者是同一個等級，但 f 的領頭係數是 ${Ls}，比 c = ${cs} 大，所以夠大的 n 都會讓 f(n) 超過 ${cs} · ${gl}。${failTail(scan.failFrom)}把 c 調到比 ${Ls} 大試試看：只要 c 選對，${fl} 確實是 O(${gl})。`, `The two grow at the same rate, but f's leading coefficient is ${Ls}, which is larger than c = ${cs}, so for every large enough n, f(n) exceeds ${cs} · ${gl}. ${failTail(scan.failFrom)} Try setting c above ${Ls}: with the right c, ${fl} really is O(${gl}).`, `両者は同じオーダーですが、f の最高次の係数は ${Ls} で、c = ${cs} より大きいので、十分大きな n ではいつも f(n) が ${cs} · ${gl} を超えます。${failTail(scan.failFrom)}c を ${Ls} より大きくしてみてください。c を正しく選べば、${fl} は確かに O(${gl}) です。`);
      } else if (mode === 'Omega') {
        msg = cmp < 0
          ? V.L(`${fl} 成長得比 ${gl} 慢：不管 c 選得多小（只要大於 0），總有一天 c · g(n) 會超過 f(n)，所以 ${fl} 不是 Ω(${gl})。${failTail(scan.failFrom)}`, `${fl} grows more slowly than ${gl}: no matter how small you make c (as long as it is above 0), c · g(n) eventually overtakes f(n), so ${fl} is not Ω(${gl}). ${failTail(scan.failFrom)}`, `${fl} は ${gl} より遅く増えます。c をどんなに小さくしても（0 より大きい限り）、いつかは c · g(n) が f(n) を超えるので、${fl} は Ω(${gl}) ではありません。${failTail(scan.failFrom)}`)
          : V.L(`兩者是同一個等級，但 c = ${cs} 比 f 的領頭係數 ${Ls} 大，所以夠大的 n 都會讓 ${cs} · ${gl} 超過 f(n)。${failTail(scan.failFrom)}把 c 調到比 ${Ls} 小試試看：只要 c 選對，${fl} 確實是 Ω(${gl})。`, `The two grow at the same rate, but c = ${cs} is larger than f's leading coefficient ${Ls}, so for every large enough n, ${cs} · ${gl} exceeds f(n). ${failTail(scan.failFrom)} Try setting c below ${Ls}: with the right c, ${fl} really is Ω(${gl}).`, `両者は同じオーダーですが、c = ${cs} が f の最高次の係数 ${Ls} より大きいので、十分大きな n ではいつも ${cs} · ${gl} が f(n) を超えます。${failTail(scan.failFrom)}c を ${Ls} より小さくしてみてください。c を正しく選べば、${fl} は確かに Ω(${gl}) です。`);
      } else if (cmp !== 0) {
        msg = V.L(`${fl} 和 ${gl} 不是同一個等級（f 成長得比較${cmp > 0 ? '快' : '慢'}），所以不管 c₁、c₂ 怎麼選，都不可能把 f 一直夾在中間：${fl} 不是 Θ(${gl})。`, `${fl} and ${gl} do not grow at the same rate (f grows ${cmp > 0 ? 'faster' : 'more slowly'}), so no choice of c₁ and c₂ can keep f squeezed between them: ${fl} is not Θ(${gl}).`, `${fl} と ${gl} は同じオーダーではありません（f のほうが${cmp > 0 ? '速く' : '遅く'}増えます）。だから c₁、c₂ をどう選んでも、f をずっと間に挟んでおくことはできません：${fl} は Θ(${gl}) ではありません。`);
      } else {
        const which = c1 > c ? V.L('c₁ 比 c₂ 還大，中間根本沒有空間', 'c₁ is larger than c₂, so there is no room in between at all', 'c₁ が c₂ より大きく、間にすき間がまったくありません') : c1 > L ? V.L(`c₁ = ${c1s} 太大了`, `c₁ = ${c1s} is too large`, `c₁ = ${c1s} が大きすぎます`) : V.L(`c₂ = ${cs} 太小了`, `c₂ = ${cs} is too small`, `c₂ = ${cs} が小さすぎます`);
        msg = V.L(`兩者是同一個等級，f 的領頭係數是 ${Ls}。要把 f 夾在中間，需要 c₁ < ${Ls} < c₂（剛好相等時要看後面比較小的項）；目前 ${which}。${failTail(scan.failFrom)}`, `The two grow at the same rate, and f's leading coefficient is ${Ls}. To squeeze f in between, you need c₁ < ${Ls} < c₂ (when one is exactly equal, the smaller terms decide). Right now, ${which}. ${failTail(scan.failFrom)}`, `両者は同じオーダーで、f の最高次の係数は ${Ls} です。f を間に挟むには c₁ < ${Ls} < c₂ が必要です（ちょうど等しいときは、後ろの小さい項しだいです）。いまは ${which}。${failTail(scan.failFrom)}`);
      }
    } else {
      // 常數剛好等於領頭係數：交給數值檢查（後面比較小的項決定成不成立）
      ok = scan.n0 != null;
      if (ok) { n0 = scan.n0; msg = okMsg(n0) + V.L(`（這裡的常數剛好等於 f 的領頭係數 ${Ls}，能不能成立要看後面比較小的項，這一次剛好可以。）`, ` (Here the constant is exactly f's leading coefficient ${Ls}, so whether it works depends on the smaller terms. This time it does.)`, `（ここでは定数がちょうど f の最高次の係数 ${Ls} に等しいので、成り立つかどうかは後ろの小さい項しだいです。今回はうまくいきます。）`); }
      else msg = V.L(`常數剛好等於 f 的領頭係數 ${Ls}，這時候要看後面比較小的項：在這裡它們讓 f(n) 永遠比 ${cs} · ${gl} 多出一點點，所以不管 n 多大都不成立。把 ${mode === 'Theta' ? 'c₂' : 'c'} 往上多調一格，就找得到 n₀ 了。`, `The constant is exactly f's leading coefficient ${Ls}, so the smaller terms decide. Here they keep f(n) always a little above ${cs} · ${gl}, so it fails no matter how large n gets. Move ${mode === 'Theta' ? 'c₂' : 'c'} up one notch and you will find an n₀.`, `定数がちょうど f の最高次の係数 ${Ls} に等しいので、後ろの小さい項しだいです。ここではそれらのせいで f(n) がいつも ${cs} · ${gl} より少しだけ大きくなるため、n をどんなに大きくしても成り立ちません。${mode === 'Theta' ? 'c₂' : 'c'} を一目盛り上げれば、n₀ が見つかります。`);
    }
    return { ok, n0, msg, test };
  }

  /** 英文版縱軸刻度：12k、3.4M、5B。 */
  function compactEn(v) {
    const a = Math.abs(v);
    if (a < 1e6) return `${round1(v / 1e3)}k`;
    if (a < 1e9) return `${round1(v / 1e6)}M`;
    return `${round1(v / 1e9)}B`;
  }

  /** 縱軸刻度用的精簡寫法。 */
  function compact(v) {
    if (v === 0) return '0';
    const a = Math.abs(v);
    if (a < 1) return String(Math.round(v * 100) / 100);
    if (a < 1e4) return group3(Math.round(v));
    if (a < 1e8) return V.L(`${round1(v / 1e4)}萬`, compactEn(v), `${round1(v / 1e4)}万`);
    if (a < 1e12) return V.L(`${round1(v / 1e8)}億`, compactEn(v), `${round1(v / 1e8)}億`);
    return `10${sup(Math.round(Math.log10(a)))}`;
  }

  function drawBounds(svg, st) {
    const { F, G, mode, c, c1, N, logScale, n0, test } = st;
    const W = 560, H = 300, PL = 54, PR = 78, PT = 16, PB = 34;
    const xs = [];
    if (N <= 300) for (let n = 1; n <= N; n++) xs.push(n);
    else for (let k = 0; k <= 300; k++) xs.push(1 + ((N - 1) * k) / 300);
    const series = [{ fn: F, k: 1, name: 'f(n)', style: 'stroke:var(--c-key);stroke-width:3' }];
    series.push({ fn: G, k: c, name: `${fmtC(c)} · g(n)`, style: 'stroke:var(--c-pivot);stroke-width:2.5;stroke-dasharray:7 5' });
    if (mode === 'Theta') series.push({ fn: G, k: c1, name: `${fmtC(c1)} · g(n)`, style: 'stroke:var(--c-current);stroke-width:2.5;stroke-dasharray:3 4' });

    let useLog = logScale;
    const raw = series.map((s) => xs.map((x) => s.k * s.fn.v(x)));
    if (!useLog && raw.some((ys) => ys.some((y) => !Number.isFinite(y) || y > 1e300))) useLog = true;
    const val = (s, x) => (useLog ? (Math.log(s.k) + lnOf(s.fn, x)) / Math.LN10 : s.k * s.fn.v(x));
    const pts = series.map((s) => xs.map((x) => val(s, x)));
    const finite = pts.flat().filter(Number.isFinite);
    let ymin = useLog ? Math.floor(Math.min(...finite)) : 0;
    let ymax = Math.max(...finite);
    let ystep = 1;
    if (useLog) { ymin = Math.max(ymin, Math.ceil(ymax) - 30); ymax = Math.ceil(ymax); }
    else {
      // 好讀的刻度：每格是 1、2、5 乘上 10 的次方
      const raw = Math.max(ymax, 1e-9) / 4, p10 = 10 ** Math.floor(Math.log10(raw)), m = raw / p10;
      ystep = (m <= 1 ? 1 : m <= 2 ? 2 : m <= 5 ? 5 : 10) * p10;
      ymax = Math.ceil((ymax * 1.02) / ystep) * ystep;
    }
    if (!(ymax > ymin)) ymax = ymin + 1;
    const px = (x) => PL + ((x - 1) / Math.max(1, N - 1)) * (W - PL - PR);
    const py = (y) => PT + (1 - (Math.max(ymin, Math.min(ymax, Number.isFinite(y) ? y : ymin)) - ymin) / (ymax - ymin)) * (H - PT - PB);

    svg.replaceChildren();
    const g = (attrs) => V.svg('g', attrs || {}, svg);
    const text = (parent, x, y, s, attrs) => { const t = V.svg('text', { x, y, ...(attrs || {}) }, parent); t.textContent = s; return t; };

    // 成立／不成立的區域
    const bands = g();
    const step = N <= 1000 ? 1 : Math.ceil(N / 1000);
    let runStart = null, runKind = null;
    const flush = (end) => {
      if (runKind == null) return;
      const x1 = Math.max(PL, px(runStart - step / 2)), x2 = Math.min(W - PR, px(end + step / 2));
      const color = runKind === 'good' ? 'fill:var(--c-good);opacity:0.2' : 'fill:var(--c-bad);opacity:0.15';
      V.svg('rect', { x: x1, y: PT, width: Math.max(0, x2 - x1), height: H - PT - PB, style: color }, bands);
    };
    for (let n = 1; n <= N; n += step) {
      const ok = test(n);
      const kind = !ok ? 'bad' : n0 != null && n >= n0 ? 'good' : null;
      if (kind !== runKind) { flush(n - step); runStart = n; runKind = kind; }
    }
    flush(N);

    // 座標軸與刻度
    const axes = g({ style: 'stroke:var(--line-strong);stroke-width:1' });
    V.svg('line', { x1: PL, y1: H - PB, x2: W - PR, y2: H - PB }, axes);
    V.svg('line', { x1: PL, y1: PT, x2: PL, y2: H - PB }, axes);
    const labels = g({ style: 'fill:var(--muted);font-size:11px' });
    const xt = [...new Set([1, Math.round(N / 4), Math.round(N / 2), Math.round((3 * N) / 4), N])];
    xt.forEach((x) => {
      V.svg('line', { x1: px(x), y1: H - PB, x2: px(x), y2: H - PB + 4 }, axes);
      text(labels, px(x), H - PB + 17, group3(x), { 'text-anchor': 'middle' });
    });
    text(labels, W - PR + 8, H - PB + 4, 'n');
    if (useLog) {
      const span = ymax - ymin, every = Math.max(1, Math.ceil(span / 5));
      for (let k = Math.ceil(ymin); k <= ymax; k += every) {
        V.svg('line', { x1: PL - 4, y1: py(k), x2: PL, y2: py(k) }, axes);
        text(labels, PL - 7, py(k) + 4, `10${sup(k)}`, { 'text-anchor': 'end' });
      }
    } else {
      for (let y = 0; y <= ymax + ystep / 2; y += ystep) {
        V.svg('line', { x1: PL - 4, y1: py(y), x2: PL, y2: py(y) }, axes);
        text(labels, PL - 7, py(y) + 4, compact(y), { 'text-anchor': 'end' });
      }
    }
    if (useLog && !logScale) text(labels, PL + 6, PT + 12, V.L('數字太大，自動改用對數刻度', 'The numbers got too big, so this switched to a log scale', '数が大きすぎるので、自動で対数目盛りにしました'));

    // n₀ 的位置
    if (n0 != null && n0 <= N) {
      const x = px(n0);
      V.svg('line', { x1: x, y1: PT, x2: x, y2: H - PB, style: 'stroke:var(--ink);stroke-width:1.2;stroke-dasharray:4 4' }, svg);
      text(svg, Math.min(x + 5, W - PR - 40), PT + 26, `n₀ = ${group3(n0)}`, { style: 'fill:var(--ink);font-size:12px;font-weight:700' });
    }

    // 曲線與右端的名字
    const ends = [];
    series.forEach((s, k) => {
      const d = xs.map((x, i) => `${i ? 'L' : 'M'}${px(x).toFixed(1)},${py(pts[k][i]).toFixed(1)}`).join(' ');
      V.svg('path', { d, style: `fill:none;${s.style}` }, svg);
      ends.push({ y: py(pts[k][xs.length - 1]), name: s.name });
    });
    ends.sort((p, q) => p.y - q.y);
    for (let k = 1; k < ends.length; k++) if (ends[k].y - ends[k - 1].y < 14) ends[k].y = ends[k - 1].y + 14;
    ends.forEach((e) => text(svg, W - PR + 6, Math.min(H - PB, e.y + 4), e.name, { style: 'fill:var(--ink);font-size:11.5px' }));
  }

  function setupBounds(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = messageOf(fig);
    const selF = select(B_FUNCS.f.map((x, k) => [k, x.label]), 0);
    const selG = select(B_FUNCS.g.map((x, k) => [k, x.label]), 5);
    const selMode = select([['O', V.L('O：f(n) ≤ c · g(n)', 'O: f(n) ≤ c · g(n)', 'O：f(n) ≤ c · g(n)')], ['Omega', V.L('Ω：f(n) ≥ c · g(n)', 'Ω: f(n) ≥ c · g(n)', 'Ω：f(n) ≥ c · g(n)')], ['Theta', V.L('Θ：c₁ · g(n) ≤ f(n) ≤ c₂ · g(n)', 'Θ: c₁ · g(n) ≤ f(n) ≤ c₂ · g(n)', 'Θ：c₁ · g(n) ≤ f(n) ≤ c₂ · g(n)')]], 'O');
    const selN = select([[10, V.L('1～10', '1–10', '1〜10')], [20, V.L('1～20', '1–20', '1〜20')], [50, V.L('1～50', '1–50', '1〜50')], [100, V.L('1～100', '1–100', '1〜100')], [1000, V.L('1～1,000', '1–1,000', '1〜1,000')]], 20);
    const selScale = select([['lin', V.L('一般刻度', 'Linear scale', '通常の目盛り')], ['log', V.L('對數刻度', 'Log scale', '対数目盛り')]], 'lin');
    const slider = (c) => {
      const s = V.el('input');
      s.type = 'range';
      s.min = '0';
      s.max = String(C_VALUES.length - 1);
      s.step = '1';
      s.value = String(C_VALUES.indexOf(c));
      return s;
    };
    const sC = slider(4), sC1 = slider(1);
    const oC = V.el('output'), oC1 = V.el('output');
    [oC, oC1].forEach((o) => { o.style.cssText = 'min-width:2.6em;font-weight:700;color:var(--ink)'; });
    const fC = V.field('c', sC);
    fC.append(oC);
    const fC1 = V.field(V.L('c₁（下方）', 'c₁ (lower)', 'c₁（下側）'), sC1);
    fC1.append(oC1);
    const row1 = flexRow(), row2 = flexRow();
    row1.append(V.field('f(n)', selF), V.field('g(n)', selG), V.field(V.L('關係', 'Relation', '関係'), selMode));
    row2.append(fC, fC1, V.field(V.L('n 的範圍', 'Range of n', 'n の範囲'), selN), V.field(V.L('縱軸', 'Vertical axis', '縦軸'), selScale));
    const svg = V.svg('svg', { viewBox: '0 0 560 300', role: 'img', 'aria-label': V.L('f(n) 與 c·g(n) 兩條曲線，綠色區域表示從 n₀ 開始不等式一直成立', 'Two curves, f(n) and c·g(n); the green area shows where the inequality holds for every n from n₀ on', 'f(n) と c·g(n) の 2 本の曲線。緑の部分は、n₀ から先で不等式がずっと成り立つ範囲です') });
    svg.style.cssText = 'display:block;width:100%;height:auto;margin-top:0.3rem';
    const legend = V.el('ul', 'viz-legend');
    const item = (style, label) => {
      const li = V.el('li');
      const sw = V.el('span');
      sw.style.cssText = `display:inline-block;width:1.4rem;height:0;border-top:3px ${style};vertical-align:middle`;
      li.append(sw, document.createTextNode(label));
      return li;
    };
    const swatch = (cls, label) => { const li = V.el('li'); li.append(V.el('span', 'swatch ' + cls), document.createTextNode(label)); return li; };
    legend.append(item('solid var(--c-key)', 'f(n)'), item('dashed var(--c-pivot)', V.L('c · g(n)（Θ 時是 c₂）', 'c · g(n) (c₂ for Θ)', 'c · g(n)（Θ では c₂）')), item('dotted var(--c-current)', V.L('c₁ · g(n)（只有 Θ）', 'c₁ · g(n) (Θ only)', 'c₁ · g(n)（Θ のみ）')), swatch('good', V.L('從 n₀ 開始一直成立', 'Holds from n₀ on', 'n₀ から先ずっと成り立つ')), swatch('bad', V.L('不成立的 n', 'n where it fails', '成り立たない n')));
    stage.replaceChildren(row1, row2, svg, legend);

    const update = () => {
      const fi = +selF.value, gi = +selG.value, mode = selMode.value, N = +selN.value;
      const c = C_VALUES[+sC.value], c1 = C_VALUES[+sC1.value];
      fC1.style.display = mode === 'Theta' ? '' : 'none';
      fC.firstChild.textContent = mode === 'Theta' ? V.L('c₂（上方）', 'c₂ (upper)', 'c₂（上側）') : 'c';
      oC.textContent = fmtC(c);
      oC1.textContent = fmtC(c1);
      const rep = boundsReport(fi, gi, mode, c, c1, N);
      drawBounds(svg, { F: B_FUNCS.f[fi], G: B_FUNCS.g[gi], mode, c, c1, N, logScale: selScale.value === 'log', n0: rep.n0, test: rep.test });
      msg.textContent = rep.msg;
    };
    [selF, selG, selMode, selN, selScale].forEach((s) => s.addEventListener('change', update));
    [sC, sC1].forEach((s) => s.addEventListener('input', update));
    const preset = (fi, gi, mode, c, c1, N) => () => {
      selF.value = String(fi); selG.value = String(gi); selMode.value = mode; selN.value = String(N);
      sC.value = String(C_VALUES.indexOf(c)); sC1.value = String(C_VALUES.indexOf(c1));
      update();
    };
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.button('3n² + 5n + 20 = O(n²)', preset(0, 5, 'O', 4, 1, 20)),
      V.button(V.L('n³ / 6 不是 O(n²)', 'n³ / 6 is not O(n²)', 'n³ / 6 は O(n²) ではない'), preset(5, 5, 'O', 10, 1, 100)),
      V.button(V.L('2ⁿ 終究會追過 n³', '2ⁿ eventually overtakes n³', '2ⁿ はいつか n³ を追い越す'), preset(6, 6, 'Omega', 1, 1, 20)),
      V.button(V.L('用 Θ 夾住 4n log₂ n + 10', 'Squeeze 4n log₂ n + 10 with Θ', '4n log₂ n + 10 を Θ で挟む'), preset(3, 4, 'Theta', 5, 4, 20)),
    );
    msg.after(extra);
    update();
  }

  /* ------------------------------------------------------------------ */
  /* 註冊（第三個參數是離線檢查用的 selftest）                            */
  /* ------------------------------------------------------------------ */
  V.register('ch01-sorter', setupSorter, () => [
    sorterFrames([5, 2, 9, 1, 7], 'select'), sorterFrames([3, 2, 1], 'onepass'), sorterFrames([1, 2, 5, 4], 'onepass'),
    sorterFrames([4], 'select'), sorterFrames([4], 'onepass'), sorterFrames([2, 2, 1], 'select'),
  ]);
  V.register('ch01-race', setupRace, () => [1, 10, 100, 1000].map((b) => [10, 35, 20000, 700000, 2300000, 23000000, 1e9].map((n) => ({ msg: raceReport(n, b) }))));
  V.register('ch02-invariant-max', setupInvariantMax, () => [maxFrames([23, 8, 41, 17, 56, 32, 9, 44]), maxFrames([9, 3, 3]), maxFrames([5])]);
  V.register('ch02-insertion-invariant', setupInsertionInvariant, () => [insertionInvFrames([31, 12, 45, 7, 26, 50, 19]), insertionInvFrames([3, 3, 1]), insertionInvFrames([1, 2, 3]), insertionInvFrames([7])]);
  V.register('ch02-cost-count', setupCostCount, () => [costFrames([24, 9, 37, 15, 8, 42, 30]), costFrames([1, 2, 3, 4]), costFrames([4, 3, 2, 1]), costFrames([5])]);
  V.register('ch02-recursion-tree', setupRecursionTree, () => [1, 2, 4, 6, 8, 11, 16].map(rtFrames));
  V.register('ch03-bounds', setupBounds, () => {
    const lists = [];
    ['O', 'Omega', 'Theta'].forEach((mode) => {
      [[4, 1], [0.5, 0.25], [1000, 0.01], [3, 3], [50, 4]].forEach(([c, c1]) => {
        const frames = [];
        B_FUNCS.f.forEach((_, fi) => B_FUNCS.g.forEach((__, gi) => frames.push({ msg: boundsReport(fi, gi, mode, c, c1, 20).msg })));
        lists.push(frames);
      });
    });
    return lists;
  });
})();
