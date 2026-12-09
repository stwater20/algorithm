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
      rowLabels: [useMemo ? '備忘錄' : '算出的值', '被呼叫幾次'],
      colLabels: cols,
      ...o,
    });

    snap({
      line: L.intro,
      msg: isFib
        ? `我們要算費氏數列的 F(${n})：F(0) = 0、F(1) = 1，之後每一項都是前兩項的和。${useMemo ? '這一次我們準備了一本「備忘錄」，每算出一個答案就記下來，下次遇到同一個問題直接翻來看。' : '先用最直接的遞迴：需要 F(n − 1) 和 F(n − 2)，就分別再呼叫一次。下方表格會記錄每個子問題被呼叫了幾次。'}`
        : `我們要算長度 ${n} 的鋼條最多能賣多少錢，記作 r(${n})。第一刀可以切下長度 1 到 ${n}，剩下的部分再交給 r(…) 去想。${useMemo ? '這一次我們準備了一本「備忘錄」，算過的 r(k) 都記下來。' : '先用最直接的遞迴：每一種第一刀都試試看，剩下的部分再遞迴。'}`,
    });

    const solve = (k, parent) => {
      const node = { label: nameOf(k), cls: 'current', sub: '', children: [] };
      if (parent) { parent.children.push(node); parent.cls = 'frontier'; } else root = node;
      calls[k]++;
      total++;
      const head = `第 ${total} 次呼叫：${nameOf(k)}。`;
      const again = !useMemo && calls[k] > 1 ? `這已經是第 ${calls[k]} 次遇到 ${nameOf(k)} 了，可是單純遞迴不記得，只好從頭再算一次。` : '';
      const back = () => { if (parent) parent.cls = 'current'; };

      if (useMemo && memo[k] != null) {
        hits++;
        node.cls = 'found';
        node.sub = String(memo[k]);
        snap({ line: L.hit, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'found', [`1,${k}`]: 'changed' }, msg: `${head}備忘錄裡已經有 ${nameOf(k)} = ${memo[k]} 了，直接拿來用，不必再往下展開。` });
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
        const why = isFib ? `${nameOf(k)} 是最小的情況，答案直接就是 ${v}。` : '長度 0 的鋼條什麼也賣不了，答案是 0。';
        snap({ line: L.base, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'changed', [`1,${k}`]: 'changed' }, msg: `${head}${why}${useMemo ? '順手把它記進備忘錄。' : (calls[k] > 1 ? `（這已經是第 ${calls[k]} 次遇到 ${nameOf(k)} 了。）` : '')}` });
        back();
        return v;
      }

      snap({ line: L.expand, colStates: { [k]: 'current' }, states: { [`1,${k}`]: 'changed' }, msg: `${head}${again || `${nameOf(k)} 還沒算過，`}${isFib ? `需要先知道 F(${k - 1}) 和 F(${k - 2})。` : (k === 1 ? '第一刀只能切下長度 1，剩下的 r(0) 還要再問一次。' : `要試遍第一刀切下 1 到 ${k} 的每一種可能。`)}` });

      let best, detail;
      if (isFib) {
        const a = solve(k - 1, node);
        const b = solve(k - 2, node);
        best = a + b;
        detail = `${nameOf(k)} = F(${k - 1}) + F(${k - 2}) = ${a} + ${b} = ${best}。`;
      } else {
        best = -Infinity;
        const tries = [];
        for (let i = 1; i <= k; i++) {
          const rest = solve(k - i, node);
          const cand = p[i] + rest;
          tries.push(`切 ${i}：${p[i]} + ${rest} = ${cand}`);
          if (cand > best) best = cand;
        }
        detail = `${nameOf(k)} 試過了所有的第一刀（${tries.join('、')}），最好的是 ${best}。`;
      }
      node.cls = 'sorted';
      node.sub = String(best);
      if (seen[k] == null) seen[k] = best;
      if (useMemo) {
        snap({ line: L.expand, colStates: { [k]: 'current' }, msg: detail });
        memo[k] = best;
        snap({ line: L.store, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'changed' }, msg: `把 ${nameOf(k)} = ${best} 記進備忘錄，以後誰再問起，翻一下就知道。` });
      } else {
        snap({ line: L.ret, colStates: { [k]: 'current' }, states: { [`0,${k}`]: 'changed' }, msg: `${detail}把答案交回給呼叫它的人。` });
      }
      back();
      return best;
    };

    const answer = solve(n, null);

    if (useMemo) {
      const naive = naiveCalls(kind, n);
      snap({
        line: 0,
        msg: `完成了，${nameOf(n)} = ${answer}。總共呼叫了 ${total} 次，其中 ${hits} 次是直接翻備忘錄（青綠色的節點），每個子問題都只真正算了一次。單純遞迴則需要呼叫 ${naive} 次。`,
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
        ? `完成了，${nameOf(n)} = ${answer}。總共呼叫了 ${total} 次，可是不同的子問題只有 ${n + 1} 個。黃色的 ${label} 就被從頭算了 ${calls[worst]} 次，這些重複的工作，正是動態規劃要省下來的。`
        : `完成了，${nameOf(n)} = ${answer}，總共呼叫了 ${total} 次。這個例子還很小，看不太出重複；把 n 調大一點，重複的子問題就會冒出來了。`;
    }
    return F;
  }

  function setupCallTree(fig) {
    const [top, bottom] = twoStages(fig, [
      ['current', '正在計算'], ['frontier', '等待孩子回傳答案'], ['sorted', '已經算完'], ['found', '直接查備忘錄'], ['compare', '被重複計算的子問題'],
    ]);
    const drawTree = V.tree(top, { gapX: 44, gapY: 62, label: '遞迴呼叫樹', empty: '按「下一步」開始呼叫' });
    const drawTable = V.matrix(bottom, { corner: '子問題' });
    const player = new V.Player(fig, (f) => { drawTree(f); drawTable(f); });

    const maxN = (kind) => (kind === 'fib' ? (V.narrow() ? 5 : 6) : (V.narrow() ? 4 : 5));
    const kindSel = selectBox([['fib', '費氏數列 F(n)'], ['rod', '切鋼條 r(n)']], 'fib');
    const modeSel = selectBox([['naive', '單純遞迴'], ['memo', '加上備忘錄']], 'naive');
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
    player.extra.append(V.field('問題', kindSel), V.field('n', nSel), V.field('做法', modeSel));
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

    snap({ line: 1, msg: `第一列是價格表：長度 i 的鋼條可以賣 p[i] 元。我們要從短到長，一格一格填出第二列「長度 j 最多能賣多少錢」r[j]，第三列 s[j] 則記下最好的第一刀切多長。` });
    r[0] = 0;
    s[0] = '—';
    snap({ line: 2, states: { '1,0': 'changed' }, msg: '長度 0 的鋼條什麼都賣不了，所以 r[0] = 0。這是所有計算的起點。' });

    for (let j = 1; j <= n; j++) {
      snap({ line: 4, colStates: { [j]: 'current' }, states: { [`1,${j}`]: 'current' }, msg: j === 1 ? '接著算長度 1。r[0] 已經填好了，等一下可以直接拿來用。' : `接著算長度 ${j}。比它短的 r[0] 到 r[${j - 1}] 都已經填好了，等一下可以直接拿來用。` });
      let best = -Infinity, bestI = 0;
      for (let i = 1; i <= j; i++) {
        const rest = r[j - i], cand = p[i] + rest, better = cand > best;
        const first = best === -Infinity, prev = best;
        const what = i === j
          ? `整條不切、直接賣：p[${i}] + r[0] = ${p[i]} + 0 = ${cand}`
          : `第一刀切下長度 ${i}（賣 ${p[i]} 元），剩下長度 ${j - i} 的最好賣法已經算好是 ${rest} 元，合起來 ${cand}`;
        if (better) { best = cand; bestI = i; }
        snap({
          line: better ? 8 : 7,
          colStates: { [j]: 'current' },
          states: { [`0,${i}`]: 'compare', [`1,${j - i}`]: 'compare', [`1,${j}`]: 'current' },
          msg: first ? `${what}。這是第一個候選，先記下來。` : `${what}。之前最好的是 ${prev}，${better ? `${cand} 更好，改記這一個。` : `${cand} 沒有比較好，維持原樣。`}`,
        });
      }
      r[j] = best;
      s[j] = bestI;
      snap({ line: 10, colStates: { [j]: 'current' }, states: { [`1,${j}`]: 'changed', [`2,${j}`]: 'changed' }, msg: `長度 ${j} 的答案確定了：r[${j}] = ${best}，最好的第一刀是切下長度 ${bestI}${bestI === j ? '（也就是整條不切）' : ''}。` });
    }

    // 還原切法
    const path = {};
    const pieces = [];
    let k = n;
    snap({ line: 11, states: { [`1,${n}`]: 'path' }, msg: `表格填好了，長度 ${n} 最多可以賣 ${r[n]} 元。可是要怎麼切呢？從 s[${n}] 開始，沿著「第一刀」一路往回找。` });
    while (k > 0) {
      const cut = s[k];
      pieces.push(cut);
      path[`2,${k}`] = 'path';
      path[`0,${cut}`] = 'path';
      const rest = k - cut;
      snap({ line: 13, states: { ...path }, msg: `s[${k}] = ${cut}：從長度 ${k} 切下一段 ${cut}（賣 ${p[cut]} 元）${rest > 0 ? `，剩下長度 ${rest}，再去看 s[${rest}]。` : '，剛好切完了。'}` });
      k = rest;
    }
    const money = pieces.map((c) => p[c]);
    const work = n === 1 ? '只做了 1 次比較' : `總共只做了 ${n <= 4 ? range(1, n).join(' + ') : `1 + 2 + … + ${n}`} = ${(n * (n + 1)) / 2} 次比較`;
    snap({
      line: 15,
      states: { ...path },
      msg: pieces.length === 1
        ? `完成了！長度 ${n} 的鋼條整條直接賣最划算，可以賣 ${r[n]} 元。每個 r[j] 都只算了一次，${work}。`
        : `完成了！最好的切法是 ${pieces.join(' + ')}，賣 ${money.join(' + ')} = ${r[n]} 元。每個 r[j] 都只算了一次，${work}。`,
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
      rowLabels: ['價格 p[j]', '最佳收益 r[j]', '第一刀 s[j]'],
      colLabels: range(0, maxLen).map(String),
      corner: '長度 j',
    }), [['current', '正在計算的長度'], ['compare', '這次用到的兩個數字'], ['changed', '剛剛填好'], ['path', '還原出來的切法']]);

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
      if (!parsed) frames[0] = { ...frames[0], msg: `價格表要用逗號隔開的 0～999 整數，例如「2, 5, 9, 10」。這次先沿用上一組價格。${frames[0].msg}` };
      player.load(frames);
    };
    priceBox.addEventListener('change', run);
    nSel.addEventListener('change', run);
    player.extra.append(
      V.field('長度 1、2、3… 的價格', priceBox),
      V.field('鋼條長度 n', nSel),
      V.button('隨機價格', () => {
        let v = 0;
        priceBox.value = range(1, maxLen).map(() => (v += V.rand(1, 5))).join(', ');
        run();
      }),
      V.button('恢復預設價格', () => { priceBox.value = PRICES.slice(1).join(', '); run(); }),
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
    const word = (arr) => (arr.length ? `「${arr.map(show).join('')}」` : '空字串');

    if (!m || !n) {
      for (let i = 0; i <= m; i++) for (let j = 0; j <= n; j++) c[i][j] = 0;
      snap({ line: 3, msg: `其中一個字串是空的，空字串和任何字串都沒有共同的字，所以最長共同子序列是空的，長度 0。在上面兩個輸入框各打幾個字再試一次吧。` });
      return F;
    }

    snap({ line: 1, msg: `格子 (i, j) 要記錄「X 的前 i 個字」和「Y 的前 j 個字」的最長共同子序列有多長。X = ${word(X)}寫在左邊，Y = ${word(Y)}寫在上面，∅ 代表一個字都還沒拿。` });
    for (let i = 0; i <= m; i++) c[i][0] = 0;
    for (let j = 0; j <= n; j++) c[0][j] = 0;
    snap({ line: 3, msg: '先填第 0 列和第 0 行：只要其中一邊一個字都沒有，就不可能有共同的字，所以通通是 0。' });

    for (let i = 1; i <= m; i++) {
      for (let j = 1; j <= n; j++) {
        const a = X[i - 1], b = Y[j - 1];
        const pre = `看${word(X.slice(0, i))}和${word(Y.slice(0, j))}：`;
        if (a === b) {
          c[i][j] = c[i - 1][j - 1] + 1;
          arrow[i][j] = '↖';
          snap({
            line: 7,
            rowStates: { [i]: 'compare' },
            colStates: { [j]: 'compare' },
            states: { [`${i - 1},${j - 1}`]: 'compare', [`${i},${j}`]: 'changed' },
            msg: `${pre}最後一個字都是「${show(a)}」，可以把它們配成一對！接在左上角那格（兩邊都先拿掉這個字）的 ${c[i - 1][j - 1]} 後面，所以填 ${c[i][j]}，箭頭指向左上 ↖。`,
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
            msg: `${pre}最後一個字「${show(a)}」和「${show(b)}」不一樣，至少有一個用不到。上面那格（不要 X 的「${show(a)}」）是 ${up}，左邊那格（不要 Y 的「${show(b)}」）是 ${left}，取比較大的 ${c[i][j]}，箭頭指向${fromUp ? '上面 ↑' : '左邊 ←'}。`,
          });
        }
      }
    }

    // 沿著箭頭還原
    const path = { [`${m},${n}`]: 'path' };
    const got = [];
    let i = m, j = n;
    snap({ line: 11, states: { ...path }, msg: `表格填好了！右下角的 ${c[m][n]} 就是答案的長度。接下來從右下角出發，沿著箭頭走回去，把共同子序列本身找出來。` });
    while (i > 0 && j > 0) {
      const a = arrow[i][j];
      if (a === '↖') {
        got.unshift(X[i - 1]);
        const ch = X[i - 1];
        i--; j--;
        path[`${i},${j}`] = 'path';
        snap({ line: 13, rowStates: { [i + 1]: 'key' }, colStates: { [j + 1]: 'key' }, states: { ...path }, msg: `這格的箭頭是 ↖：「${show(ch)}」是兩邊共同的字，把它收下。目前收集到${word(got)}，往左上角走一格。` });
      } else if (a === '↑') {
        i--;
        path[`${i},${j}`] = 'path';
        snap({ line: 16, states: { ...path }, msg: `這格的箭頭是 ↑：答案是從上面那格來的，代表 X 的「${show(X[i])}」沒有用到，往上走一格。` });
      } else {
        j--;
        path[`${i},${j}`] = 'path';
        snap({ line: 18, states: { ...path }, msg: `這格的箭頭是 ←：答案是從左邊那格來的，代表 Y 的「${show(Y[j])}」沒有用到，往左走一格。` });
      }
    }
    snap({
      line: 19,
      states: { ...path },
      msg: got.length
        ? `走到邊界就結束了。最長共同子序列是${word(got)}，長度 ${got.length}。如果有好幾個一樣長的答案，箭頭的選法不同就會找到不同的那一個，它們都是正確的。`
        : '走到邊界就結束了。這兩個字串沒有任何共同的字，所以最長共同子序列是空的，長度 0。',
    });
    return F;
  }

  function setupLcs(fig) {
    const maxLen = V.narrow() ? 6 : 8;
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: 'X ＼ Y' }), [
      ['compare', '正在比較的字與用到的格子'], ['changed', '剛剛填好的格子'], ['path', '還原時走過的路'],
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
      V.button('隨機 DNA 片段', () => set(dna(), dna())),
      V.button('中文也可以', () => set('慢慢來比較快', '快樂比較慢來')),
      V.button('回到 STONE／LONGEST', () => set('STONE', 'LONGEST')),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch14-call-tree', setupCallTree, () => [
    callTreeFrames('fib', 5, false), callTreeFrames('fib', 5, true),
    callTreeFrames('rod', 4, false), callTreeFrames('rod', 4, true), callTreeFrames('fib', 2, false),
  ]);
  V.register('ch14-rod-cutting', setupRod, () => [rodFrames(PRICES, 8), rodFrames(PRICES, 1), rodFrames([0, 1, 5, 6], 3)]);
  V.register('ch14-lcs', setupLcs, () => [lcsFrames('STONE', 'LONGEST'), lcsFrames('ABC', 'XYZ'), lcsFrames('', 'AB'), lcsFrames('慢慢來比較快', '快樂比較慢來')]);
})();
