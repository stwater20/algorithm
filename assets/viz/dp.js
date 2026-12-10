/*
 * 第 14 章 動態規劃的互動圖解
 *   ch14-call-tree    遞迴樹與備忘錄：同一個子問題到底被算了幾次？
 *   ch14-rod-cutting  切鋼條：由下而上填表，再沿著「第一刀」還原切法
 *   ch14-lcs          最長共同子序列：一格一格填表，再沿著箭頭走回去
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 小工具                                                              */
  /* ------------------------------------------------------------------ */
  const range = (lo, hi) => { const r = []; for (let k = lo; k <= hi; k++) r.push(k); return r; };

  // 兩個畫面上下排列：第一個是 figure 原本的 .viz-stage，第二個緊接在它後面（圖例放在兩個畫面之後）。
  function twoStages(fig, legendItems) {
    const top = fig.querySelector('.viz-stage');
    top.setAttribute('aria-hidden', 'true');
    if (legendItems && legendItems.length) V.legend(fig, legendItems);
    const bottom = V.el('div', 'viz-stage');
    bottom.setAttribute('aria-hidden', 'true');
    top.after(bottom);
    return [top, bottom];
  }

  function selectBox(options, value) {
    const s = V.el('select');
    options.forEach(([v, label]) => {
      const o = V.el('option', null, label);
      o.value = String(v);
      s.append(o);
    });
    s.value = String(value);
    return s;
  }

  function textBox(value, maxLength) {
    const t = V.el('input');
    t.type = 'text';
    t.value = value;
    t.maxLength = maxLength;
    t.size = Math.max(6, maxLength);
    t.spellcheck = false;
    t.setAttribute('autocomplete', 'off');
    return t;
  }

  /* ------------------------------------------------------------------ */
  /* 1. 遞迴樹與備忘錄                                                    */
  /* ------------------------------------------------------------------ */
  // 我們自己的鋼條價格表：PRICES[i] 是長度 i 的鋼條可以賣的價錢（長度 0 不能賣，記成 0）。
  const PRICES = [0, 2, 5, 9, 10, 14, 17, 19, 22];

  /** 單純遞迴總共會呼叫幾次（拿來和備忘錄版比較）。 */
  function naiveCalls(kind, n) {
    if (kind === 'rod') return 2 ** n;
    const c = [1, 1];
    for (let k = 2; k <= n; k++) c.push(1 + c[k - 1] + c[k - 2]);
    return c[n];
  }

  function callTreeFrames(kind, n, useMemo, prices) {
    const p = prices || PRICES;
    const isFib = kind === 'fib';
    // 對應圖解旁 Python 程式碼的行號：上半段是 fib，下半段是 rod
    const L = isFib
      ? { intro: 1, hit: 3, base: 5, expand: 7, store: 9, ret: 10 }
      : { intro: 12, hit: 14, base: 16, expand: 18, store: 21, ret: 22 };
    const nameOf = (k) => (isFib ? `F(${k})` : `r(${k})`);
    const memo = Array(n + 1).fill(null);   // 備忘錄（只有備忘錄版會用到）
    const seen = Array(n + 1).fill(null);   // 單純遞迴版：某個子問題第一次算出來的值，方便對照
    const calls = Array(n + 1).fill(0);
    const cols = range(0, n).map(nameOf);
    const F = [];
    let total = 0, hits = 0, root = null;

    const copy = (nd) => ({ label: nd.label, cls: nd.cls, sub: nd.sub, children: nd.children.map(copy) });
    const snap = (o) => F.push({
      tree: root ? copy(root) : null,
      grid: [(useMemo ? memo : seen).slice(), calls.slice()],
      rowLabels: [useMemo ? V.L('備忘錄', 'Memo', 'メモ') : V.L('算出的值', 'Value found', '求めた値'), V.L('被呼叫幾次', 'Times called', '呼ばれた回数')],
      colLabels: cols,
      ...o,
    });

    snap({
      line: L.intro,
      msg: isFib
        ? V.L(
          `我們要算費氏數列的 F(${n})：F(0) = 0、F(1) = 1，之後每一項都是前兩項的和。${useMemo ? '這一次我們準備了一本「備忘錄」，每算出一個答案就記下來，下次遇到同一個問題直接翻來看。' : '先用最直接的遞迴：需要 F(n − 1) 和 F(n − 2)，就分別再呼叫一次。下方表格會記錄每個子問題被呼叫了幾次。'}`,
          `We want the Fibonacci number F(${n}): F(0) = 0, F(1) = 1, and every later term is the sum of the two before it. ${useMemo ? 'This time we keep a "memo": every answer we work out gets written down, so when the same question comes up again we simply look it up.' : 'First, the most direct recursion: to get F(n), call F(n − 1) and F(n − 2) separately. The table below counts how many times each subproblem gets called.'}`,
          `フィボナッチ数列の F(${n}) を求めます。F(0) = 0、F(1) = 1 で、その先の項は前の 2 項の和です。${useMemo ? '今回は「メモ」を用意して、答えが出るたびに書き留めます。同じ問題にまた出会ったら、メモを見るだけで済みます。' : 'まずはいちばん素直な再帰です。F(n − 1) と F(n − 2) が必要なら、それぞれもう一度呼び出します。下の表には、各部分問題が何回呼ばれたかを記録します。'}`)
        : V.L(
          `我們要算長度 ${n} 的鋼條最多能賣多少錢，記作 r(${n})。第一刀可以切下長度 1 到 ${n}，剩下的部分再交給 r(…) 去想。${useMemo ? '這一次我們準備了一本「備忘錄」，算過的 r(k) 都記下來。' : '先用最直接的遞迴：每一種第一刀都試試看，剩下的部分再遞迴。'}`,
          `We want the most money a rod of length ${n} can bring in, written r(${n}). The first cut can take off any length from 1 to ${n}, and r(…) takes care of whatever is left. ${useMemo ? 'This time we keep a "memo" and write down every r(k) we have computed.' : 'First, the most direct recursion: try every possible first cut and recurse on what is left.'}`,
          `長さ ${n} の棒を最高でいくらで売れるかを求めます。これを r(${n}) と書きます。最初の切れ目では長さ 1 から ${n} のどれかを切り取り、残りは r(…) に考えてもらいます。${useMemo ? '今回は「メモ」を用意して、求めた r(k) をすべて書き留めます。' : 'まずはいちばん素直な再帰です。最初の切り方をすべて試し、残りの部分をまた再帰で解きます。'}`),
    });

    const solve = (k, parent) => {
      const node = { label: nameOf(k), cls: 'current', sub: '', children: [] };
      if (parent) { parent.children.push(node); parent.cls = 'frontier'; } else root = node;
      calls[k]++;
      total++;
      const head = V.L(`第 ${total} 次呼叫：${nameOf(k)}。`, `Call #${total}: ${nameOf(k)}. `, `${total} 回目の呼び出し：${nameOf(k)}。`);
      const again = !useMemo && calls[k] > 1
        ? V.L(`這已經是第 ${calls[k]} 次遇到 ${nameOf(k)} 了，可是單純遞迴不記得，只好從頭再算一次。`,
          `We have now met ${nameOf(k)} ${calls[k]} times, but plain recursion doesn't remember, so it has to compute it all over again. `,
          `${nameOf(k)} に出会うのはこれで ${calls[k]} 回目ですが、単純な再帰は覚えていないので、最初から計算し直すしかありません。`)
        : '';
      const back = () => { if (parent) parent.cls = 'current'; };

      if (useMemo && memo[k] != null) {
        hits++;
        node.cls = 'found';
        node.sub = String(memo[k]);
        snap({ line: L.hit, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'found', [`1,${k}`]: 'changed' }, msg: V.L(`${head}備忘錄裡已經有 ${nameOf(k)} = ${memo[k]} 了，直接拿來用，不必再往下展開。`, `${head}The memo already has ${nameOf(k)} = ${memo[k]}, so we use it directly and don't need to expand any further.`, `${head}メモにはもう ${nameOf(k)} = ${memo[k]} があるので、そのまま使います。これ以上展開する必要はありません。`) });
        back();
        return memo[k];
      }

      const isBase = isFib ? k <= 1 : k === 0;
      if (isBase) {
        const v = isFib ? k : 0;
        node.cls = 'sorted';
        node.sub = String(v);
        if (seen[k] == null) seen[k] = v;
        if (useMemo) memo[k] = v;
        const why = isFib
          ? V.L(`${nameOf(k)} 是最小的情況，答案直接就是 ${v}。`, `${nameOf(k)} is a smallest case, so the answer is simply ${v}.`, `${nameOf(k)} はいちばん小さい場合なので、答えはそのまま ${v} です。`)
          : V.L('長度 0 的鋼條什麼也賣不了，答案是 0。', 'A rod of length 0 sells for nothing, so the answer is 0.', '長さ 0 の棒は何も売れないので、答えは 0 です。');
        snap({
          line: L.base, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'changed', [`1,${k}`]: 'changed' },
          msg: V.L(
            `${head}${why}${useMemo ? '順手把它記進備忘錄。' : (calls[k] > 1 ? `（這已經是第 ${calls[k]} 次遇到 ${nameOf(k)} 了。）` : '')}`,
            `${head}${why}${useMemo ? ' We jot it down in the memo while we are at it.' : (calls[k] > 1 ? ` (That makes ${calls[k]} times we have met ${nameOf(k)}.)` : '')}`,
            `${head}${why}${useMemo ? 'ついでにメモに書き留めます。' : (calls[k] > 1 ? `（${nameOf(k)} に出会うのはこれで ${calls[k]} 回目です。）` : '')}`),
        });
        back();
        return v;
      }

      snap({
        line: L.expand, colStates: { [k]: 'current' }, states: { [`1,${k}`]: 'changed' },
        msg: V.L(
          `${head}${again || `${nameOf(k)} 還沒算過，`}${isFib ? `需要先知道 F(${k - 1}) 和 F(${k - 2})。` : (k === 1 ? '第一刀只能切下長度 1，剩下的 r(0) 還要再問一次。' : `要試遍第一刀切下 1 到 ${k} 的每一種可能。`)}`,
          `${head}${again || `${nameOf(k)} hasn't been computed yet. `}${isFib ? `We first need F(${k - 1}) and F(${k - 2}).` : (k === 1 ? 'The first cut can only take off length 1, and we still have to ask about the leftover r(0).' : `We have to try every possible first cut, from 1 up to ${k}.`)}`,
          `${head}${again || `${nameOf(k)} はまだ計算していません。`}${isFib ? `まず F(${k - 1}) と F(${k - 2}) を求める必要があります。` : (k === 1 ? '最初の切れ目では長さ 1 しか切り取れません。残りの r(0) をもう一度問い合わせます。' : `最初の切り取りとして 1 から ${k} までのすべてを試します。`)}`),
      });

      let best, detail;
      if (isFib) {
        const a = solve(k - 1, node);
        const b = solve(k - 2, node);
        best = a + b;
        detail = V.L(`${nameOf(k)} = F(${k - 1}) + F(${k - 2}) = ${a} + ${b} = ${best}。`, `${nameOf(k)} = F(${k - 1}) + F(${k - 2}) = ${a} + ${b} = ${best}.`, `${nameOf(k)} = F(${k - 1}) + F(${k - 2}) = ${a} + ${b} = ${best} です。`);
      } else {
        best = -Infinity;
        const tries = [];
        for (let i = 1; i <= k; i++) {
          const rest = solve(k - i, node);
          const cand = p[i] + rest;
          tries.push(V.L(`切 ${i}：${p[i]} + ${rest} = ${cand}`, `cut ${i}: ${p[i]} + ${rest} = ${cand}`, `${i} を切る：${p[i]} + ${rest} = ${cand}`));
          if (cand > best) best = cand;
        }
        detail = V.L(`${nameOf(k)} 試過了所有的第一刀（${tries.join('、')}），最好的是 ${best}。`, `${nameOf(k)} has tried every first cut (${tries.join('; ')}), and the best is ${best}.`, `${nameOf(k)} は最初の切り取りをすべて試しました（${tries.join('、')}）。いちばん良いのは ${best} です。`);
      }
      node.cls = 'sorted';
      node.sub = String(best);
      if (seen[k] == null) seen[k] = best;
      if (useMemo) {
        snap({ line: L.expand, colStates: { [k]: 'current' }, msg: detail });
        memo[k] = best;
        snap({ line: L.store, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'changed' }, msg: V.L(`把 ${nameOf(k)} = ${best} 記進備忘錄，以後誰再問起，翻一下就知道。`, `Write ${nameOf(k)} = ${best} into the memo. If anyone asks again later, a quick look is all it takes.`, `${nameOf(k)} = ${best} をメモに書き留めます。あとでまた聞かれても、メモを見ればすぐにわかります。`) });
      } else {
        snap({ line: L.ret, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'changed' }, msg: V.L(`${detail}把答案交回給呼叫它的人。`, `${detail} Hand the answer back to whoever called it.`, `${detail}答えを呼び出し元に返します。`) });
      }
      back();
      return best;
    };

    const answer = solve(n, null);

    if (useMemo) {
      const naive = naiveCalls(kind, n);
      snap({
        line: 0,
        msg: V.L(
          `完成了，${nameOf(n)} = ${answer}。總共呼叫了 ${total} 次，其中 ${hits} 次是直接翻備忘錄（青綠色的節點），每個子問題都只真正算了一次。單純遞迴則需要呼叫 ${naive} 次。`,
          `Done: ${nameOf(n)} = ${answer}. There were ${total} calls in total, and ${hits} of them simply looked up the memo (the teal nodes), so every subproblem was truly computed only once. Plain recursion would need ${naive} calls.`,
          `完成です。${nameOf(n)} = ${answer}。呼び出しは全部で ${total} 回、そのうち ${hits} 回はメモを見ただけ（青緑色のノード）で、どの部分問題も本当に計算したのは 1 回だけです。単純な再帰なら ${naive} 回の呼び出しが必要です。`),
      });
    } else {
      // 找出被重複計算最多次的子問題（優先挑不是最小情況的那一個），把它們在樹上標出來。
      let worst = n;
      const minK = isFib ? 2 : 1;
      for (let k = minK; k <= n; k++) if (calls[k] > calls[worst]) worst = k;
      const label = nameOf(worst);
      const mark = (nd) => { if (nd.label === label) nd.cls = 'compare'; nd.children.forEach(mark); };
      const last = { line: 0 };
      snap(last);
      mark(F[F.length - 1].tree);
      F[F.length - 1].colStates = { [worst]: 'compare' };
      F[F.length - 1].states = { [`1,${worst}`]: 'compare' };
      F[F.length - 1].msg = calls[worst] > 1
        ? V.L(
          `完成了，${nameOf(n)} = ${answer}。總共呼叫了 ${total} 次，可是不同的子問題只有 ${n + 1} 個。黃色的 ${label} 就被從頭算了 ${calls[worst]} 次，這些重複的工作，正是動態規劃要省下來的。`,
          `Done: ${nameOf(n)} = ${answer}. There were ${total} calls in total, yet only ${n + 1} different subproblems. The yellow ${label} alone was computed from scratch ${calls[worst]} times. All that repeated work is exactly what dynamic programming saves.`,
          `完成です。${nameOf(n)} = ${answer}。呼び出しは全部で ${total} 回ですが、異なる部分問題は ${n + 1} 個しかありません。黄色の ${label} だけでも ${calls[worst]} 回、一から計算されました。こうした重複した仕事こそ、動的計画法が省こうとしているものです。`)
        : V.L(
          `完成了，${nameOf(n)} = ${answer}，總共呼叫了 ${total} 次。這個例子還很小，看不太出重複；把 n 調大一點，重複的子問題就會冒出來了。`,
          `Done: ${nameOf(n)} = ${answer}, with ${total} calls in total. This example is still tiny, so the repetition is hard to see. Make n a little bigger and repeated subproblems will start to show up.`,
          `完成です。${nameOf(n)} = ${answer}、呼び出しは全部で ${total} 回でした。この例はまだ小さいので重複が見えにくいですね。n を少し大きくすると、重複する部分問題が現れてきます。`);
    }
    return F;
  }

  function setupCallTree(fig) {
    const [top, bottom] = twoStages(fig, [
      ['current', V.L('正在計算', 'Computing now', '計算中')],
      ['frontier', V.L('等待孩子回傳答案', 'Waiting for its children to answer', '子の答えを待っている')],
      ['sorted', V.L('已經算完', 'Finished', '計算済み')],
      ['found', V.L('直接查備忘錄', 'Looked up in the memo', 'メモを参照')],
      ['compare', V.L('被重複計算的子問題', 'Subproblem computed more than once', '何度も計算された部分問題')],
    ]);
    const drawTree = V.tree(top, { gapX: 44, gapY: 62, label: V.L('遞迴呼叫樹', 'Recursion call tree', '再帰呼び出しの木'), empty: V.L('按「下一步」開始呼叫', 'Press Next to start calling', '「次へ」を押すと呼び出しが始まります') });
    const drawTable = V.matrix(bottom, { corner: V.L('子問題', 'Subproblem', '部分問題') });
    const player = new V.Player(fig, (f) => { drawTree(f); drawTable(f); });

    const maxN = (kind) => (kind === 'fib' ? (V.narrow() ? 5 : 6) : (V.narrow() ? 4 : 5));
    const kindSel = selectBox([['fib', V.L('費氏數列 F(n)', 'Fibonacci F(n)', 'フィボナッチ数 F(n)')], ['rod', V.L('切鋼條 r(n)', 'Rod cutting r(n)', '棒の切り分け r(n)')]], 'fib');
    const modeSel = selectBox([['naive', V.L('單純遞迴', 'Plain recursion', '単純な再帰')], ['memo', V.L('加上備忘錄', 'With a memo', 'メモ化あり')]], 'naive');
    const nSel = V.el('select');
    const fillN = (keep) => {
      const kind = kindSel.value, hi = maxN(kind);
      nSel.replaceChildren(...range(2, hi).map((k) => { const o = V.el('option', null, String(k)); o.value = String(k); return o; }));
      nSel.value = String(Math.min(keep || hi, hi));
    };
    const run = () => player.load(callTreeFrames(kindSel.value, +nSel.value, modeSel.value === 'memo'));
    kindSel.addEventListener('change', () => { fillN(kindSel.value === 'fib' ? 5 : 4); run(); });
    nSel.addEventListener('change', run);
    modeSel.addEventListener('change', run);
    player.extra.append(V.field(V.L('問題', 'Problem', '問題'), kindSel), V.field('n', nSel), V.field(V.L('做法', 'Method', '方法'), modeSel));
    fillN(V.narrow() ? 4 : 5);
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 切鋼條：由下而上填表                                              */
  /* ------------------------------------------------------------------ */
  function rodFrames(prices, n) {
    const p = prices;
    const r = Array(n + 1).fill(null), s = Array(n + 1).fill(null);
    const F = [];
    const priceRow = range(0, n).map((i) => (i === 0 ? '—' : p[i]));
    const snap = (o) => F.push({ grid: [priceRow, r.slice(), s.slice()], ...o });

    snap({
      line: 1,
      msg: V.L(
        `第一列是價格表：長度 i 的鋼條可以賣 p[i] 元。我們要從短到長，一格一格填出第二列「長度 j 最多能賣多少錢」r[j]，第三列 s[j] 則記下最好的第一刀切多長。`,
        `The first row is the price table: a piece of length i sells for p[i]. Working from short to long, we'll fill in the second row, r[j] ("the most money for length j"), one cell at a time, while the third row, s[j], records how long the best first cut is.`,
        `1 行目は価格表で、長さ i の棒は p[i] 円で売れます。短いほうから順に、2 行目の r[j]（長さ j で最高いくらで売れるか）を 1 マスずつ埋めていきます。3 行目の s[j] には、いちばん良い最初の切り取りの長さを記録します。`),
    });
    r[0] = 0;
    s[0] = '—';
    snap({ line: 2, states: { '1,0': 'changed' }, msg: V.L('長度 0 的鋼條什麼都賣不了，所以 r[0] = 0。這是所有計算的起點。', 'A rod of length 0 sells for nothing, so r[0] = 0. This is where all the computing starts.', '長さ 0 の棒は何も売れないので、r[0] = 0 です。ここがすべての計算の出発点です。') });

    for (let j = 1; j <= n; j++) {
      snap({ line: 4, colStates: { [j]: 'current' }, states: { [`1,${j}`]: 'current' }, msg: j === 1
          ? V.L('接著算長度 1。r[0] 已經填好了，等一下可以直接拿來用。', 'Next, length 1. r[0] is already filled in, so we can use it right away.', '次は長さ 1 です。r[0] はもう埋まっているので、そのまま使えます。')
          : V.L(`接著算長度 ${j}。比它短的 r[0] 到 r[${j - 1}] 都已經填好了，等一下可以直接拿來用。`, `Next, length ${j}. Everything shorter, r[0] through r[${j - 1}], is already filled in, so we can use those right away.`, `次は長さ ${j} です。それより短い r[0] から r[${j - 1}] まではもう埋まっているので、そのまま使えます。`),
      });
      let best = -Infinity, bestI = 0;
      for (let i = 1; i <= j; i++) {
        const rest = r[j - i], cand = p[i] + rest, better = cand > best;
        const first = best === -Infinity, prev = best;
        const what = i === j
          ? V.L(`整條不切、直接賣：p[${i}] + r[0] = ${p[i]} + 0 = ${cand}`, `Sell it whole without cutting: p[${i}] + r[0] = ${p[i]} + 0 = ${cand}`, `切らずにそのまま売る：p[${i}] + r[0] = ${p[i]} + 0 = ${cand}`)
          : V.L(`第一刀切下長度 ${i}（賣 ${p[i]} 元），剩下長度 ${j - i} 的最好賣法已經算好是 ${rest} 元，合起來 ${cand}`, `The first cut takes off length ${i} (selling for ${p[i]}), and the best for the remaining length ${j - i} is already known to be ${rest}, so together that's ${cand}`, `最初に長さ ${i} を切り取ると ${p[i]} 円、残りの長さ ${j - i} の最高値はもう ${rest} 円とわかっているので、合わせて ${cand}`);
        if (better) { best = cand; bestI = i; }
        snap({
          line: better ? 8 : 7,
          colStates: { [j]: 'current' },
          states: { [`0,${i}`]: 'compare', [`1,${j - i}`]: 'compare', [`1,${j}`]: 'current' },
          msg: first
            ? V.L(`${what}。這是第一個候選，先記下來。`, `${what}. This is the first candidate, so we note it down.`, `${what}。最初の候補なので、まず記録します。`)
            : V.L(
              `${what}。之前最好的是 ${prev}，${better ? `${cand} 更好，改記這一個。` : `${cand} 沒有比較好，維持原樣。`}`,
              `${what}. The best so far was ${prev}; ${better ? `${cand} is better, so we switch to this one.` : `${cand} is no better, so nothing changes.`}`,
              `${what}。これまでの最高は ${prev} でした。${better ? `${cand} のほうが良いので、こちらに更新します。` : `${cand} はそれより良くないので、そのままにします。`}`),
        });
      }
      r[j] = best;
      s[j] = bestI;
      snap({ line: 10, colStates: { [j]: 'current' }, states: { [`1,${j}`]: 'changed', [`2,${j}`]: 'changed' }, msg: V.L(`長度 ${j} 的答案確定了：r[${j}] = ${best}，最好的第一刀是切下長度 ${bestI}${bestI === j ? '（也就是整條不切）' : ''}。`, `The answer for length ${j} is settled: r[${j}] = ${best}, and the best first cut takes off length ${bestI}${bestI === j ? ' (in other words, no cut at all)' : ''}.`, `長さ ${j} の答えが決まりました。r[${j}] = ${best} で、いちばん良い最初の切り取りは長さ ${bestI} です${bestI === j ? '（つまり切らずにそのまま売ります）' : ''}。`) });
    }

    // 還原切法
    const path = {};
    const pieces = [];
    let k = n;
    snap({ line: 11, states: { [`1,${n}`]: 'path' }, msg: V.L(`表格填好了，長度 ${n} 最多可以賣 ${r[n]} 元。可是要怎麼切呢？從 s[${n}] 開始，沿著「第一刀」一路往回找。`, `The table is full: length ${n} can sell for at most ${r[n]}. But how should it be cut? Start from s[${n}] and follow the "first cuts" back.`, `表が埋まりました。長さ ${n} は最高で ${r[n]} 円で売れます。では、どう切ればよいのでしょう？ s[${n}] から始めて、「最初の切り取り」を順にたどっていきます。`) });
    while (k > 0) {
      const cut = s[k];
      pieces.push(cut);
      path[`2,${k}`] = 'path';
      path[`0,${cut}`] = 'path';
      const rest = k - cut;
      snap({ line: 13, states: { ...path }, msg: V.L(`s[${k}] = ${cut}：從長度 ${k} 切下一段 ${cut}（賣 ${p[cut]} 元）${rest > 0 ? `，剩下長度 ${rest}，再去看 s[${rest}]。` : '，剛好切完了。'}`, `s[${k}] = ${cut}: from length ${k}, cut off a piece of length ${cut} (selling for ${p[cut]})${rest > 0 ? `, leaving length ${rest}, so next we look at s[${rest}].` : ', and that uses up the whole rod.'}`, `s[${k}] = ${cut}：長さ ${k} から長さ ${cut} を切り取ります（${p[cut]} 円）${rest > 0 ? `。残りは長さ ${rest} なので、次は s[${rest}] を見ます。` : '。これでちょうど切り終わりました。'}`) });
      k = rest;
    }
    const money = pieces.map((c) => p[c]);
    const sumText = n <= 4 ? range(1, n).join(' + ') : `1 + 2 + … + ${n}`;
    const work = n === 1
      ? V.L('只做了 1 次比較', 'only 1 comparison was needed', '比較は 1 回だけでした')
      : V.L(`總共只做了 ${n <= 4 ? range(1, n).join(' + ') : `1 + 2 + … + ${n}`} = ${(n * (n + 1)) / 2} 次比較`, `only ${sumText} = ${(n * (n + 1)) / 2} comparisons were needed in total`, `比較は全部で ${sumText} = ${(n * (n + 1)) / 2} 回だけでした`);
    snap({
      line: 15,
      states: { ...path },
      msg: pieces.length === 1
        ? V.L(`完成了！長度 ${n} 的鋼條整條直接賣最划算，可以賣 ${r[n]} 元。每個 r[j] 都只算了一次，${work}。`, `Done! For a rod of length ${n}, selling it whole is the best deal, bringing in ${r[n]}. Each r[j] was computed only once, and ${work}.`, `完成です！長さ ${n} の棒は切らずにそのまま売るのがいちばん得で、${r[n]} 円になります。どの r[j] も 1 回しか計算しておらず、${work}。`)
        : V.L(`完成了！最好的切法是 ${pieces.join(' + ')}，賣 ${money.join(' + ')} = ${r[n]} 元。每個 r[j] 都只算了一次，${work}。`, `Done! The best way to cut is ${pieces.join(' + ')}, selling for ${money.join(' + ')} = ${r[n]}. Each r[j] was computed only once, and ${work}.`, `完成です！いちばん良い切り方は ${pieces.join(' + ')} で、${money.join(' + ')} = ${r[n]} 円で売れます。どの r[j] も 1 回しか計算しておらず、${work}。`),
    });
    return F;
  }

  function parsePrices(text, maxLen) {
    const nums = String(text).split(/[\s,，、]+/).filter(Boolean).map(Number);
    if (!nums.length || nums.some((x) => !Number.isInteger(x) || x < 0 || x > 999)) return null;
    return [0, ...nums.slice(0, maxLen)];
  }

  function setupRod(fig) {
    const maxLen = 8;
    const player = V.mount(fig, (stage) => V.matrix(stage, {
      rowLabels: [V.L('價格 p[j]', 'Price p[j]', '価格 p[j]'), V.L('最佳收益 r[j]', 'Best revenue r[j]', '最大収益 r[j]'), V.L('第一刀 s[j]', 'First cut s[j]', '最初の切り取り s[j]')],
      colLabels: range(0, maxLen).map(String),
      corner: V.L('長度 j', 'Length j', '長さ j'),
    }), [
      ['current', V.L('正在計算的長度', 'Length being computed', '計算中の長さ')],
      ['compare', V.L('這次用到的兩個數字', 'The two numbers used this step', '今回使う 2 つの数')],
      ['changed', V.L('剛剛填好', 'Just filled in', 'いま埋めたところ')],
      ['path', V.L('還原出來的切法', 'The rebuilt cuts', '復元した切り方')],
    ]);

    // 欄位標籤要跟著 n 改變：用 frame 裡的 colLabels。
    let prices = PRICES.slice();
    const priceBox = textBox(PRICES.slice(1).join(', '), 40);
    priceBox.size = 22;
    const nSel = selectBox(range(1, maxLen).map((k) => [k, String(k)]), V.narrow() ? 6 : 8);
    const run = () => {
      const parsed = parsePrices(priceBox.value, maxLen);
      if (parsed) prices = parsed;
      const most = prices.length - 1;
      const n = Math.min(+nSel.value, most);
      const frames = rodFrames(prices, n).map((f) => ({ ...f, colLabels: range(0, n).map(String) }));
      if (!parsed) {
        frames[0] = {
          ...frames[0],
          msg: V.L(`價格表要用逗號隔開的 0～999 整數，例如「2, 5, 9, 10」。這次先沿用上一組價格。${frames[0].msg}`, `The price table should be whole numbers from 0 to 999 separated by commas, such as "2, 5, 9, 10". For now we'll keep the previous prices. ${frames[0].msg}`, `価格表は 0～999 の整数をカンマで区切って入力してください（例：「2, 5, 9, 10」）。今回は前の価格をそのまま使います。${frames[0].msg}`),
        };
      }
      player.load(frames);
    };
    priceBox.addEventListener('change', run);
    nSel.addEventListener('change', run);
    player.extra.append(
      V.field(V.L('長度 1、2、3… 的價格', 'Prices for lengths 1, 2, 3…', '長さ 1、2、3… の価格'), priceBox),
      V.field(V.L('鋼條長度 n', 'Rod length n', '棒の長さ n'), nSel),
      V.button(V.L('隨機價格', 'Random prices', 'ランダムな価格'), () => {
        let v = 0;
        priceBox.value = range(1, maxLen).map(() => (v += V.rand(1, 5))).join(', ');
        run();
      }),
      V.button(V.L('恢復預設價格', 'Restore default prices', '元の価格に戻す'), () => { priceBox.value = PRICES.slice(1).join(', '); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. 最長共同子序列（LCS）                                             */
  /* ------------------------------------------------------------------ */
  const show = (ch) => (ch === ' ' ? '␣' : ch);

  function lcsFrames(xs, ys) {
    const X = Array.from(xs), Y = Array.from(ys), m = X.length, n = Y.length;
    const F = [];
    const rowLabels = ['∅', ...X.map(show)];
    const colLabels = ['∅', ...Y.map(show)];
    const c = range(0, m).map(() => Array(n + 1).fill(null));
    const arrow = range(0, m).map(() => Array(n + 1).fill(''));
    const grid = () => c.map((row, i) => row.map((v, j) => (v == null ? null : `${arrow[i][j]}${v}`)));
    const snap = (o) => F.push({ grid: grid(), rowLabels, colLabels, ...o });
    const word = (arr) => {
      const t = arr.map(show).join('');
      return arr.length ? V.L(`「${arr.map(show).join('')}」`, `"${t}"`, `「${t}」`) : V.L('空字串', 'the empty string', '空文字列');
    };

    if (!m || !n) {
      for (let i = 0; i <= m; i++) for (let j = 0; j <= n; j++) c[i][j] = 0;
      snap({
        line: 3,
        msg: V.L(
          `其中一個字串是空的，空字串和任何字串都沒有共同的字，所以最長共同子序列是空的，長度 0。在上面兩個輸入框各打幾個字再試一次吧。`,
          `One of the strings is empty. The empty string shares no characters with anything, so the longest common subsequence is empty, with length 0. Type a few characters into each of the two boxes and try again.`,
          `どちらかの文字列が空です。空文字列はどんな文字列とも共通の文字を持たないので、最長共通部分列は空で、長さは 0 です。2 つの入力欄にそれぞれ何文字か入力して、もう一度試してみてください。`),
      });
      return F;
    }

    snap({
      line: 1,
      msg: V.L(
        `格子 (i, j) 要記錄「X 的前 i 個字」和「Y 的前 j 個字」的最長共同子序列有多長。X = ${word(X)}寫在左邊，Y = ${word(Y)}寫在上面，∅ 代表一個字都還沒拿。`,
        `Cell (i, j) records the length of the longest common subsequence of "the first i characters of X" and "the first j characters of Y." X = ${word(X)} runs down the left side, Y = ${word(Y)} runs across the top, and ∅ means no characters taken yet.`,
        `マス (i, j) には「X の先頭 i 文字」と「Y の先頭 j 文字」の最長共通部分列の長さを記録します。X = ${word(X)}を左に、Y = ${word(Y)}を上に書きました。∅ はまだ 1 文字も取っていないことを表します。`),
    });
    for (let i = 0; i <= m; i++) c[i][0] = 0;
    for (let j = 0; j <= n; j++) c[0][j] = 0;
    snap({ line: 3, msg: V.L('先填第 0 列和第 0 行：只要其中一邊一個字都沒有，就不可能有共同的字，所以通通是 0。', 'First fill in row 0 and column 0: if either side has no characters at all, there can\'t be any shared characters, so they are all 0.', 'まず 0 行目と 0 列目を埋めます。どちらかが 1 文字もなければ共通の文字はありえないので、すべて 0 です。') });

    for (let i = 1; i <= m; i++) {
      for (let j = 1; j <= n; j++) {
        const a = X[i - 1], b = Y[j - 1];
        const pre = V.L(`看${word(X.slice(0, i))}和${word(Y.slice(0, j))}：`, `Compare ${word(X.slice(0, i))} with ${word(Y.slice(0, j))}: `, `${word(X.slice(0, i))}と${word(Y.slice(0, j))}を見ます。`);
        if (a === b) {
          c[i][j] = c[i - 1][j - 1] + 1;
          arrow[i][j] = '↖';
          snap({
            line: 7,
            rowStates: { [i]: 'compare' },
            colStates: { [j]: 'compare' },
            states: { [`${i - 1},${j - 1}`]: 'compare', [`${i},${j}`]: 'changed' },
            msg: V.L(
              `${pre}最後一個字都是「${show(a)}」，可以把它們配成一對！接在左上角那格（兩邊都先拿掉這個字）的 ${c[i - 1][j - 1]} 後面，所以填 ${c[i][j]}，箭頭指向左上 ↖。`,
              `${pre}both end in "${show(a)}", so we can pair them up! This extends the ${c[i - 1][j - 1]} in the upper-left cell (both sides without this character), so we fill in ${c[i][j]}, with the arrow pointing up-left ↖.`,
              `${pre}最後の文字はどちらも「${show(a)}」なので、ペアにできます！左上のマス（両方からこの文字を除いたもの）の ${c[i - 1][j - 1]} に続けられるので ${c[i][j]} を書き、矢印は左上 ↖ を指します。`),
          });
        } else {
          const up = c[i - 1][j], left = c[i][j - 1];
          const fromUp = up >= left;
          c[i][j] = fromUp ? up : left;
          arrow[i][j] = fromUp ? '↑' : '←';
          snap({
            line: 9,
            rowStates: { [i]: 'compare' },
            colStates: { [j]: 'compare' },
            states: { [`${i - 1},${j}`]: 'compare', [`${i},${j - 1}`]: 'compare', [`${i},${j}`]: 'changed' },
            msg: V.L(
              `${pre}最後一個字「${show(a)}」和「${show(b)}」不一樣，至少有一個用不到。上面那格（不要 X 的「${show(a)}」）是 ${up}，左邊那格（不要 Y 的「${show(b)}」）是 ${left}，取比較大的 ${c[i][j]}，箭頭指向${fromUp ? '上面 ↑' : '左邊 ←'}。`,
              `${pre}the last characters "${show(a)}" and "${show(b)}" differ, so at least one of them goes unused. The cell above (dropping X's "${show(a)}") is ${up} and the cell to the left (dropping Y's "${show(b)}") is ${left}. Take the larger, ${c[i][j]}, with the arrow pointing ${fromUp ? 'up ↑' : 'left ←'}.`,
              `${pre}最後の文字「${show(a)}」と「${show(b)}」は違うので、少なくとも一方は使えません。上のマス（X の「${show(a)}」を除く）は ${up}、左のマス（Y の「${show(b)}」を除く）は ${left} です。大きいほうの ${c[i][j]} を取り、矢印は${fromUp ? '上 ↑ ' : '左 ← '}を指します。`),
          });
        }
      }
    }

    // 沿著箭頭還原
    const path = { [`${m},${n}`]: 'path' };
    const got = [];
    let i = m, j = n;
    snap({
      line: 11,
      states: { ...path },
      msg: V.L(
        `表格填好了！右下角的 ${c[m][n]} 就是答案的長度。接下來從右下角出發，沿著箭頭走回去，把共同子序列本身找出來。`,
        `The table is full! The ${c[m][n]} in the bottom-right corner is the length of the answer. Now we start from the bottom-right corner and follow the arrows back to find the common subsequence itself.`,
        `表が埋まりました！右下の ${c[m][n]} が答えの長さです。ここからは右下から出発して矢印を逆にたどり、共通部分列そのものを見つけます。`),
    });
    while (i > 0 && j > 0) {
      const a = arrow[i][j];
      if (a === '↖') {
        got.unshift(X[i - 1]);
        const ch = X[i - 1];
        i--; j--;
        path[`${i},${j}`] = 'path';
        snap({ line: 13, rowStates: { [i + 1]: 'key' }, colStates: { [j + 1]: 'key' }, states: { ...path }, msg: V.L(`這格的箭頭是 ↖：「${show(ch)}」是兩邊共同的字，把它收下。目前收集到${word(got)}，往左上角走一格。`, `This cell's arrow is ↖: "${show(ch)}" is shared by both sides, so we keep it. So far we have ${word(got)}. Step one cell up-left.`, `このマスの矢印は ↖ です。「${show(ch)}」は両方に共通の文字なので、受け取ります。いま集まったのは${word(got)}です。左上に 1 マス進みます。`) });
      } else if (a === '↑') {
        i--;
        path[`${i},${j}`] = 'path';
        snap({ line: 16, states: { ...path }, msg: V.L(`這格的箭頭是 ↑：答案是從上面那格來的，代表 X 的「${show(X[i])}」沒有用到，往上走一格。`, `This cell's arrow is ↑: the answer came from the cell above, which means X's "${show(X[i])}" wasn't used. Step one cell up.`, `このマスの矢印は ↑ です。答えは上のマスから来たので、X の「${show(X[i])}」は使われていません。上に 1 マス進みます。`) });
      } else {
        j--;
        path[`${i},${j}`] = 'path';
        snap({ line: 18, states: { ...path }, msg: V.L(`這格的箭頭是 ←：答案是從左邊那格來的，代表 Y 的「${show(Y[j])}」沒有用到，往左走一格。`, `This cell's arrow is ←: the answer came from the cell to the left, which means Y's "${show(Y[j])}" wasn't used. Step one cell left.`, `このマスの矢印は ← です。答えは左のマスから来たので、Y の「${show(Y[j])}」は使われていません。左に 1 マス進みます。`) });
      }
    }
    snap({
      line: 19,
      states: { ...path },
      msg: got.length
        ? V.L(`走到邊界就結束了。最長共同子序列是${word(got)}，長度 ${got.length}。如果有好幾個一樣長的答案，箭頭的選法不同就會找到不同的那一個，它們都是正確的。`, `We've reached the edge, so we're done. The longest common subsequence is ${word(got)}, with length ${got.length}. If there are several answers of the same length, choosing the arrows differently finds a different one, and they are all correct.`, `境界に着いたら終わりです。最長共通部分列は${word(got)}で、長さは ${got.length} です。同じ長さの答えがいくつもある場合、矢印の選び方によって別の答えが見つかりますが、どれも正解です。`)
        : V.L('走到邊界就結束了。這兩個字串沒有任何共同的字，所以最長共同子序列是空的，長度 0。', "We've reached the edge, so we're done. These two strings share no characters at all, so the longest common subsequence is empty, with length 0.", '境界に着いたら終わりです。この 2 つの文字列には共通の文字がまったくないので、最長共通部分列は空で、長さは 0 です。'),
    });
    return F;
  }

  /** 「中文也可以」那個按鈕的兩個字串：中文版和英文版都用中文，日文版換成日文的例子。 */
  const lcsSample = () => [V.L('慢慢來比較快', '慢慢來比較快', 'ねこがすき'), V.L('快樂比較慢來', '快樂比較慢來', 'すきなねこ')];

  function setupLcs(fig) {
    const maxLen = V.narrow() ? 6 : 8;
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: V.L('X ＼ Y', 'X \\ Y', 'X ＼ Y') }), [
      ['compare', V.L('正在比較的字與用到的格子', 'Characters being compared and cells used', '比較中の文字と使うマス')],
      ['changed', V.L('剛剛填好的格子', 'Cell just filled in', 'いま埋めたマス')],
      ['path', V.L('還原時走過的路', 'Path taken while tracing back', '復元でたどった道')],
    ]);
    const xBox = textBox('STONE', maxLen);
    const yBox = textBox('LONGEST', maxLen);
    const run = () => player.load(lcsFrames(Array.from(xBox.value.trim()).slice(0, maxLen).join(''), Array.from(yBox.value.trim()).slice(0, maxLen).join('')));
    xBox.addEventListener('change', run);
    yBox.addEventListener('change', run);
    const set = (x, y) => { xBox.value = x; yBox.value = y; run(); };
    const dna = () => Array.from({ length: V.rand(maxLen - 2, maxLen) }, () => 'ACGT'[V.rand(0, 3)]).join('');
    player.extra.append(
      V.field('X', xBox),
      V.field('Y', yBox),
      V.button(V.L('隨機 DNA 片段', 'Random DNA snippets', 'ランダムな DNA 断片'), () => set(dna(), dna())),
      V.button(V.L('中文也可以', 'Chinese works too', '日本語でもできます'), () => set(...lcsSample())),
      V.button(V.L('回到 STONE／LONGEST', 'Back to STONE/LONGEST', 'STONE／LONGEST に戻す'), () => set('STONE', 'LONGEST')),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch14-call-tree', setupCallTree, () => [
    callTreeFrames('fib', 5, false), callTreeFrames('fib', 5, true),
    callTreeFrames('rod', 4, false), callTreeFrames('rod', 4, true), callTreeFrames('fib', 2, false),
  ]);
  V.register('ch14-rod-cutting', setupRod, () => [rodFrames(PRICES, 8), rodFrames(PRICES, 1), rodFrames([0, 1, 5, 6], 3)]);
  // 中文字串那一組的說明裡一定會出現中文（是讀者輸入的資料），英文版的離線檢查就略過它；日文版跑的是日文的例子。
  V.register('ch14-lcs', setupLcs, () => [
    lcsFrames('STONE', 'LONGEST'), lcsFrames('ABC', 'XYZ'), lcsFrames('', 'AB'),
    ...(V.lang === 'en' ? [] : [lcsFrames(...lcsSample())]),
  ]);
})();
