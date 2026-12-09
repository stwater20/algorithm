/*
 * 第 15 章 貪婪演算法的互動圖解
 *   ch15-activity  活動選擇：時間軸上一個一個考慮，可以換成不同的貪婪規則比較看看
 *   ch15-huffman   霍夫曼編碼：輸入一句話 → 數次數 → 每次合併最少的兩棵樹 → 得到編碼表
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  const range = (lo, hi) => { const r = []; for (let k = lo; k <= hi; k++) r.push(k); return r; };
  const cmpList = (a, b) => { for (let k = 0; k < a.length; k++) if (a[k] !== b[k]) return a[k] - b[k]; return 0; };

  function selectBox(options, value) {
    const s = V.el('select');
    options.forEach(([v, label]) => { const o = V.el('option', null, label); o.value = String(v); s.append(o); });
    s.value = String(value);
    return s;
  }

  /* ------------------------------------------------------------------ */
  /* 1. 活動選擇                                                          */
  /* ------------------------------------------------------------------ */
  // 我們自己設計的一組活動：[開始, 結束)，結束的那一刻教室就空出來了。
  const DEFAULT_ACTS = [[0, 2], [1, 5], [2, 7], [3, 4], [4, 6], [5, 11], [6, 9], [8, 10], [9, 14], [10, 13]];
  const START_FAILS = [[0, 10], [1, 3], [3, 5], [5, 7], [7, 9], [10, 12]];
  const SHORT_FAILS = [[0, 5], [4, 7], [6, 11], [11, 14], [12, 13]];
  const LETTERS = 'ABCDEFGHIJKL';

  /** 把 [開始, 結束] 的清單變成活動物件，名字依照開始時間排成 A、B、C…… */
  function makeActs(pairs) {
    return pairs
      .map(([s, f]) => ({ s, f }))
      .sort((a, b) => a.s - b.s || a.f - b.f)
      .map((a, k) => ({ name: LETTERS[k], s: a.s, f: a.f }));
  }

  const RULES = {
    finish: { key: (a) => [a.f, a.s], label: '最早結束' },
    start: { key: (a) => [a.s, a.f], label: '最早開始' },
    short: { key: (a) => [a.f - a.s, a.f], label: '最短的活動' },
  };

  function greedyPick(acts, rule) {
    const order = range(0, acts.length - 1).sort((x, y) => cmpList(RULES[rule].key(acts[x]), RULES[rule].key(acts[y])) || x - y);
    const chosen = [];
    order.forEach((k) => {
      if (chosen.every((c) => acts[c].f <= acts[k].s || acts[k].f <= acts[c].s)) chosen.push(k);
    });
    return { order, chosen };
  }

  function activityFrames(acts, rule) {
    const n = acts.length;
    const T = Math.max(...acts.map((a) => a.f));
    const { order } = greedyPick(acts, rule);
    const natural = range(0, n - 1);
    const state = Array(n).fill('');
    const chosen = [];
    const useLast = rule !== 'short';   // 依照開始或結束時間排序時，「最晚的結束時間」就足以判斷衝突
    let last = null;
    const F = [];
    const snap = (o) => F.push({ acts, T, order, state: state.slice(), last, ...o });
    const t = (a) => `${a.name}（${a.s} 到 ${a.f}）`;

    snap({
      line: 1,
      order: natural,
      msg: `這裡有 ${n} 個活動想借同一間教室，每一條橫槓是一個活動從開始到結束的時間（結束的那一刻教室就空出來）。同一時間只能辦一個活動，我們想讓辦成的活動越多越好。`,
    });
    const why = {
      finish: '先把活動依照「結束時間」由早到晚排好。直覺是：越早結束的活動，留給後面的時間越多。',
      start: '這次試試另一個規則：依照「開始時間」由早到晚排好，誰先開始就先考慮誰。',
      short: '這次試試「越短的活動越先考慮」：依照活動的長度由短到長排好，短的活動看起來比較不佔位置。',
    }[rule];
    snap({ line: 2, msg: why });
    if (useLast) {
      last = 0;
      snap({ line: 4, msg: '一開始還沒有選任何活動，所以「已選活動中最晚的結束時間」先當作 0，紫色虛線標出了它的位置。' });
    }

    order.forEach((k) => {
      const a = acts[k];
      state[k] = 'compare';
      snap({ line: 5, msg: `接著考慮活動 ${t(a)}。${useLast ? `已選的活動最晚在 ${last} 結束。` : '看看它有沒有和已經選的活動撞期。'}` });
      const clash = chosen.find((c) => !(acts[c].f <= a.s || a.f <= acts[c].s));
      if (clash == null) {
        const before = last;
        chosen.push(k);
        state[k] = 'sorted';
        if (useLast) last = Math.max(last, a.f);
        const reason = useLast
          ? (chosen.length === 1 ? `${a.name} 從 ${a.s} 開始，目前還沒有任何活動，當然不會衝突` : `${a.name} 從 ${a.s} 開始，不早於 ${before}，不會和已選的活動衝突`)
          : `${a.name} 和已經選的活動都沒有重疊`;
        snap({ line: 7, msg: `${reason}，選它！${useLast ? `最晚的結束時間更新成 ${last}。` : ''}目前一共選了 ${chosen.length} 個活動。` });
      } else {
        const c = acts[clash];
        state[k] = 'bad';
        snap({ line: 10, msg: `${a.name} 的時間是 ${a.s} 到 ${a.f}，和已經選的 ${t(c)}重疊了。教室同一時間只能給一個活動，只好跳過 ${a.name}。` });
        state[k] = 'dim';
      }
    });

    const names = chosen.slice().sort((x, y) => acts[x].s - acts[y].s).map((k) => acts[k].name).join('、');
    const best = greedyPick(acts, 'finish').chosen.length;
    let msg;
    if (rule === 'finish') {
      msg = `完成了！一共選到 ${chosen.length} 個活動：${names}。這就是最多能辦的數量。下面的文章會用「交換」的想法，說明這個貪婪的選法為什麼一定不吃虧。`;
    } else if (chosen.length < best) {
      msg = `這個規則只選到 ${chosen.length} 個活動（${names}），可是改用「最早結束」的規則可以選到 ${best} 個。看起來很合理的貪婪規則，不一定就是對的。`;
    } else {
      msg = `這次「${RULES[rule].label}」的規則也選到了 ${chosen.length} 個（${names}），和最多的數量一樣。不過這只是這組資料剛好運氣好，按下面的按鈕看看讓它失敗的例子。`;
    }
    snap({ line: 11, msg });
    return F;
  }

  const FILL = {
    '': 'var(--c-bar, #c9d6ee)',
    compare: 'var(--c-compare, #ffc21a)',
    sorted: 'var(--c-sorted, #30c35a)',
    bad: 'var(--c-swap, #ff453a)',
    dim: 'var(--c-bar, #c9d6ee)',
  };

  /** 自己畫的時間軸：每個活動一列，橫槓從開始畫到結束。 */
  function timelineRenderer(stage) {
    const svg = V.svg('svg', { role: 'img', 'aria-label': '活動的時間軸' });
    svg.style.display = 'block';
    svg.style.width = '100%';
    svg.style.height = 'auto';
    stage.replaceChildren(svg);
    const text = (attrs, style, value, parent) => {
      const e = V.svg('text', { ...attrs, style }, parent);
      e.textContent = value;
      return e;
    };
    return (f) => {
      const W = 620, left = 34, right = 16, top = 34, rowH = 30;
      const rows = f.order.length, bottom = top + rows * rowH;
      svg.setAttribute('viewBox', `0 0 ${W} ${bottom + 28}`);
      svg.replaceChildren();
      const x = (v) => left + (v * (W - left - right)) / f.T;
      for (let v = 0; v <= f.T; v++) {
        V.svg('line', { x1: x(v), y1: top - 4, x2: x(v), y2: bottom, style: 'stroke: var(--line, rgba(60, 60, 90, 0.12)); stroke-width: 1' }, svg);
        if (f.T <= 12 || v % 2 === 0) text({ x: x(v), y: bottom + 18 }, 'font-size: 12px; fill: var(--muted, #6b6b73); text-anchor: middle', String(v), svg);
      }
      f.order.forEach((k, row) => {
        const a = f.acts[k], st = f.state[k] || '';
        const y = top + row * rowH + 4, h = rowH - 8;
        const g = V.svg('g', st === 'dim' ? { style: 'opacity: 0.35' } : {}, svg);
        text({ x: left - 10, y: y + h / 2 }, 'font-size: 13px; font-weight: 700; fill: var(--ink, #1d1d1f); text-anchor: end; dominant-baseline: central', a.name, g);
        V.svg('rect', {
          x: x(a.s), y, width: Math.max(3, x(a.f) - x(a.s)), height: h, rx: 7,
          style: `fill: ${FILL[st]}; stroke: ${st === 'compare' ? '#e0a400' : 'none'}; stroke-width: 2`,
        }, g);
        const light = st === 'sorted' || st === 'bad';
        text({ x: (x(a.s) + x(a.f)) / 2, y: y + h / 2 }, `font-size: 12px; font-weight: 600; fill: ${light ? '#fff' : 'var(--ink, #1d1d1f)'}; text-anchor: middle; dominant-baseline: central`, `${a.s}–${a.f}`, g);
      });
      if (f.last != null) {
        const lx = x(f.last);
        V.svg('line', { x1: lx, y1: top - 12, x2: lx, y2: bottom, style: 'stroke: var(--c-path, #5e5ce6); stroke-width: 2.5; stroke-dasharray: 5 4' }, svg);
        const anchor = lx < 90 ? 'start' : lx > W - 90 ? 'end' : 'middle';
        text({ x: lx, y: top - 18 }, `font-size: 12px; font-weight: 700; fill: var(--c-path, #5e5ce6); text-anchor: ${anchor}`, `已選活動最晚結束：${f.last}`, svg);
      }
    };
  }

  function randomActs() {
    const n = V.narrow() ? 7 : 9;
    const pairs = [];
    for (let k = 0; k < n; k++) {
      const s = V.rand(0, 11), len = V.rand(1, 5);
      pairs.push([s, Math.min(14, s + len)]);
    }
    return pairs;
  }

  function setupActivity(fig) {
    const player = V.mount(fig, timelineRenderer, [
      ['compare', '正在考慮的活動'], ['sorted', '選進來的活動'], ['bad', '和已選的活動衝突'], ['dim', '跳過的活動'],
    ]);
    let pairs = DEFAULT_ACTS;
    const ruleSel = selectBox(Object.keys(RULES).map((k) => [k, RULES[k].label + (k === 'finish' ? '（正確的規則）' : '')]), 'finish');
    const run = () => player.load(activityFrames(makeActs(pairs), ruleSel.value));
    ruleSel.addEventListener('change', run);
    player.extra.append(
      V.field('貪婪規則', ruleSel),
      V.button('換一組隨機活動', () => { pairs = randomActs(); run(); }),
      V.button('讓「最早開始」失敗的例子', () => { pairs = START_FAILS; ruleSel.value = 'start'; run(); }),
      V.button('讓「最短優先」失敗的例子', () => { pairs = SHORT_FAILS; ruleSel.value = 'short'; run(); }),
      V.button('恢復預設活動', () => { pairs = DEFAULT_ACTS; run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 霍夫曼編碼                                                        */
  /* ------------------------------------------------------------------ */
  const MAX_SYMBOLS = 10;
  const show = (ch) => (ch === ' ' ? '␣' : ch);

  function huffmanFrames(text) {
    const chars = Array.from(text);
    const F = [];
    const counts = new Map();
    chars.forEach((ch, k) => {
      if (!counts.has(ch)) counts.set(ch, { sym: ch, w: 0, first: k });
      counts.get(ch).w++;
    });
    let syms = [...counts.values()];
    if (!syms.length) {
      return [{ forest: [], grid: [], rowLabels: [], colLabels: [], line: 0, msg: '輸入框是空的。打一句話進去（中文、英文、符號都可以），再看看它會被編成什麼樣的 0 和 1。' }];
    }
    let note = '';
    if (syms.length > MAX_SYMBOLS) {
      syms.sort((a, b) => b.w - a.w || a.first - b.first);
      note = `這句話有 ${syms.length} 種不同的字元，畫面放不下，我們先只用出現最多次的 ${MAX_SYMBOLS} 種。`;
      syms = syms.slice(0, MAX_SYMBOLS);
    }
    // 次數少的排前面；一樣多的話，先出現的排前面。這個順序也是優先佇列裡的先後。
    syms.sort((a, b) => a.w - b.w || a.first - b.first);
    const table = syms.slice().sort((a, b) => b.w - a.w || a.first - b.first);   // 編碼表：常用的放上面
    const code = new Map(syms.map((s) => [s.sym, '']));
    let nextId = 0;
    let forest = syms.map((s) => ({ id: nextId++, w: s.w, sym: s.sym, kids: null }));
    const order = (a, b) => a.w - b.w || a.id - b.id;
    const leavesOf = (nd) => (nd.kids ? [...leavesOf(nd.kids[0]), ...leavesOf(nd.kids[1])] : [nd.sym]);
    const desc = (nd) => (nd.kids ? `裝著${leavesOf(nd).map((c) => `「${show(c)}」`).join('')}的那棵樹` : `「${show(nd.sym)}」`);
    let cost = 0;

    const view = (nd, cls, edge) => ({
      label: nd.kids ? String(nd.w) : show(nd.sym),
      sub: nd.kids ? '' : (cls && cls.final ? code.get(nd.sym) || '0' : `${nd.w} 次`),
      cls: (cls && cls[nd.id]) || (nd.kids ? '' : (cls && cls.final ? 'sorted' : 'visited')),
      edgeLabel: edge,
      children: nd.kids ? [view(nd.kids[0], cls, '0'), view(nd.kids[1], cls, '1')] : [],
    });
    const rowLabels = [...table.map((s) => show(s.sym)), '合計'];
    const colLabels = ['次數', '編碼', '次數 × 長度'];
    const grid = () => {
      const rows = table.map((s) => {
        const c = code.get(s.sym);
        return [s.w, c || null, c ? s.w * c.length : null];
      });
      rows.push([syms.reduce((t, s) => t + s.w, 0), null, cost]);
      return rows;
    };
    const snap = (o, cls) => F.push({ forest: forest.map((nd) => view(nd, cls, null)), grid: grid(), rowLabels, colLabels, ...o });
    const rowOf = (sym) => table.findIndex((s) => s.sym === sym);

    const listing = table.map((s) => `「${show(s.sym)}」${s.w} 次`).join('、');
    snap({ line: 8, msg: `${note}先數一數每個字元出現幾次：${listing}。每個字元先自己當成一棵只有一個節點的小樹，依照次數由少到多排好，就像放進一個優先佇列。` });

    if (forest.length === 1) {
      code.set(forest[0].sym, '0');
      cost = forest[0].w;
      snap({ line: 5, states: { '0,1': 'changed', '1,2': 'changed' }, msg: `只有「${show(forest[0].sym)}」一種字元，不需要合併。習慣上直接給它一個位元的編碼 0，整句話一共需要 ${cost} 個位元。` }, { final: true });
      return F;
    }

    while (forest.length > 1) {
      forest.sort(order);
      const [a, b] = forest;
      snap({
        line: 11,
        rowStates: Object.fromEntries([...leavesOf(a), ...leavesOf(b)].map((c) => [rowOf(c), 'compare'])),
        msg: `佇列裡次數最少的兩棵樹是${desc(a)}（${a.w} 次）和${desc(b)}（${b.w} 次），把它們拿出來。`,
      }, { [a.id]: 'compare', [b.id]: 'compare' });
      const z = { id: nextId++, w: a.w + b.w, sym: null, kids: [a, b] };
      leavesOf(a).forEach((c) => code.set(c, '0' + code.get(c)));
      leavesOf(b).forEach((c) => code.set(c, '1' + code.get(c)));
      cost += z.w;
      forest = [z, ...forest.slice(2)];
      const touched = {};
      [...leavesOf(a), ...leavesOf(b)].forEach((c) => { touched[`${rowOf(c)},1`] = 'changed'; touched[`${rowOf(c)},2`] = 'changed'; });
      touched[`${table.length},2`] = 'changed';
      snap({
        line: 14,
        states: touched,
        msg: `把它們接在一個新節點底下：左邊的邊標 0、右邊的邊標 1，新節點的次數是 ${a.w} + ${b.w} = ${z.w}。被合併的每個字元，編碼前面都多了一個位元，所以總位元數增加了 ${z.w}，現在是 ${cost}。佇列裡還剩 ${forest.length} 棵樹。`,
      }, { [z.id]: 'key' });
    }

    const k = syms.length;
    const fixedBits = Math.ceil(Math.log2(k));
    const total = syms.reduce((t, s) => t + s.w, 0);
    const codes = table.map((s) => `「${show(s.sym)}」= ${code.get(s.sym)}`).join('、');
    snap({
      line: 23,
      states: { [`${table.length},2`]: 'found' },
      msg: `只剩一棵樹，霍夫曼樹完成了！從樹根走到每個字元，沿路經過的 0 和 1 就是它的編碼：${codes}。整句話一共需要 ${cost} 個位元；如果每個字元都用固定的 ${fixedBits} 個位元，需要 ${fixedBits} × ${total} = ${fixedBits * total} 個位元。`,
    }, { final: true });
    return F;
  }

  function setupHuffman(fig) {
    const top = fig.querySelector('.viz-stage');
    top.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['visited', '還沒合併的字元'], ['compare', '次數最少的兩棵樹'], ['key', '剛合併出來的新節點'], ['changed', '編碼剛多了一個位元'], ['sorted', '完成的編碼']]);
    const bottom = V.el('div', 'viz-stage');
    bottom.setAttribute('aria-hidden', 'true');
    top.after(bottom);
    const drawTree = V.tree(top, { gapX: 44, gapY: 64, label: '霍夫曼樹', empty: '（還沒有輸入任何字）' });
    const drawTable = V.matrix(bottom, { corner: '字元' });
    const player = new V.Player(fig, (f) => { drawTree(f); drawTable(f); });

    const box = V.el('input');
    box.type = 'text';
    box.maxLength = 40;
    box.spellcheck = false;
    box.setAttribute('autocomplete', 'off');
    box.value = 'she sells sea shells';
    const run = () => player.load(huffmanFrames(box.value));
    box.addEventListener('change', run);
    const set = (s) => { box.value = s; run(); };
    player.extra.append(
      V.field('一句話', box),
      V.button('一步一步慢慢來', () => set('一步一步慢慢來')),
      V.button('abracadabra', () => set('abracadabra')),
      V.button('每個字一樣多', () => set('abcdefgh')),
      V.button('很不平均的情況', () => set('a'.repeat(16) + 'b'.repeat(8) + 'cccc' + 'dd' + 'e')),
      V.button('回到預設句子', () => set('she sells sea shells')),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch15-activity', setupActivity, () => [
    activityFrames(makeActs(DEFAULT_ACTS), 'finish'), activityFrames(makeActs(DEFAULT_ACTS), 'start'),
    activityFrames(makeActs(START_FAILS), 'start'), activityFrames(makeActs(SHORT_FAILS), 'short'),
    activityFrames(makeActs([[2, 3]]), 'finish'),
  ]);
  V.register('ch15-huffman', setupHuffman, () => [
    huffmanFrames('she sells sea shells'), huffmanFrames('一步一步慢慢來'), huffmanFrames('aaaa'), huffmanFrames(''),
    huffmanFrames('the quick brown fox jumps over the lazy dog'),
  ]);
})();
