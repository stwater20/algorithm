/*
 * 第 4 章：分治法
 *   ch04-recursion-tree  遞迴樹探索器：選 a、b、f(n)，一層一層看工作量，判斷主定理的哪一種情況
 *   ch04-max-subarray    最大子陣列的分治法：左半、右半、跨過中間
 *   ch04-kadane          最大子陣列的線性做法（Kadane）
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ---------------- 共用的小工具 ---------------- */
  /** 把數字排成好讀的樣子：負號用 −、千分位、最多一位小數。 */
  const fmt = (x) => {
    if (x === Infinity) return '∞';
    if (x === -Infinity) return '−∞';
    const r = Math.round(x * 10) / 10;
    const s = Math.abs(r);
    const str = Number.isInteger(s) ? String(s) : s.toFixed(1);
    const parts = str.split('.');
    const ip = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return (r < 0 ? '−' : '') + ip + (parts[1] ? '.' + parts[1] : '');
  };
  /** 比例用：最多兩位小數。 */
  const fmt2 = (x) => {
    return String(Math.round(x * 100) / 100);
  };
  /** a + b，b 是負數時加上括號。 */
  const plus = (x, y) => `${fmt(x)} + ${y < 0 ? '(' + fmt(y) + ')' : fmt(y)}`;
  const SUP = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
  const SUB = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };
  const sup = (k) => String(k).split('').map((c) => SUP[c] || c).join('');
  const sub = (k) => String(k).split('').map((c) => SUB[c] || c).join('');
  const css = (name, fallback) => `var(--${name}, ${fallback})`;

  /** 可重現的亂數（selftest 用）。 */
  const seeded = (seed) => () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  /* ================================================================== */
  /* 1. 遞迴樹探索器                                                     */
  /* ================================================================== */
  const FUNCS = [
    { label: '1', d: 0, log: false, f: () => 1 },
    { label: '√n', d: 0.5, log: false, f: (m) => Math.sqrt(m) },
    { label: 'n', d: 1, log: false, f: (m) => m },
    { label: 'n log n', d: 1, log: true, f: (m) => m * Math.log2(m) },
    { label: 'n²', d: 2, log: false, f: (m) => m * m },
    { label: 'n³', d: 3, log: false, f: (m) => m * m * m },
  ];
  const DEPTH = 4; // 取 n = b⁴，一共 5 層（第 0～4 層）

  const near = (x, y) => Math.abs(x - y) < 1e-9;
  const npow = (e) => {
    if (near(e, 0)) return '1';
    if (near(e, 1)) return 'n';
    if (near(e, 0.5)) return '√n';
    if (near(e, Math.round(e))) return 'n' + sup(Math.round(e));
    return 'n^' + e.toFixed(2);
  };
  const recurrenceText = (a, b, F) => `T(n) = ${a === 1 ? '' : a}T(n/${b}) + ${F.label}`;

  /** 主定理的判斷：回傳 { kase, theta, why }。 */
  function masterCase(a, b, F) {
    const c = Math.log(a) / Math.log(b);
    const crit = near(c, Math.round(c)) || near(c, 0.5) ? npow(near(c, 0.5) ? 0.5 : Math.round(c)) : `n^(log${sub(b)}${a}) ≈ n^${c.toFixed(2)}`;
    if (near(c, F.d)) {
      let theta;
      if (F.log) theta = `${npow(F.d)} log² n`;
      else theta = near(F.d, 0) ? 'log n' : `${npow(F.d)} log n`;
      return { kase: 2, c, crit, theta: `Θ(${theta})` };
    }
    if (c > F.d) return { kase: 1, c, crit, theta: `Θ(${crit.replace(/ ≈ .*/, '')})` };
    return { kase: 3, c, crit, theta: `Θ(${F.label})` };
  }

  function treeFrames(a, b, fi) {
    const F = FUNCS[fi], n = b ** DEPTH, frames = [];
    const levels = [];
    for (let i = 0; i <= DEPTH; i++) {
      const count = a ** i, size = n / b ** i;
      const per = i < DEPTH ? F.f(size) : 1;
      levels.push({ i, count, size, per, total: count * per, leaf: i === DEPTH });
    }
    const maxTotal = Math.max(...levels.map((l) => l.total));
    const sum = levels.reduce((s, l) => s + l.total, 0);
    const mc = masterCase(a, b, F);
    const ratio = a / b ** F.d;
    const divisor = near(F.d, 0.5) ? `√${b}` : near(F.d, 1) ? `${b}` : `${b}${sup(F.d)}`;
    const approx = near(ratio, Math.round(ratio * 100) / 100) ? `= ${fmt2(ratio)}` : `≈ ${fmt2(ratio)}`;
    const ratioText = near(F.d, 0) ? `${a}` : `${a} ÷ ${divisor} ${approx}`;
    const base = { levels, maxTotal, n, a, b, flabel: F.label };
    const snap = (o) => frames.push({ ...base, ...o });

    snap({
      shown: 0, hi: -1, line: 0,
      msg: `我們來畫 ${recurrenceText(a, b, F)} 的遞迴樹，取 n = ${n}。每個圓圈是一個子問題，圓圈裡的數字是它的大小；每個子問題會分成 ${a} 個大小為原本 1/${b} 的小問題，自己另外要花 f(大小) = ${F.label} 的工作來「分」和「合」。`,
    });
    levels.forEach((L) => {
      let msg;
      if (L.leaf) {
        msg = `第 ${L.i} 層是最底下的葉子：一共 ${fmt(L.count)} 個大小為 1 的子問題，每個只要花 1 的工作就能直接解決，這一層合計 ${fmt(L.total)}。`;
      } else if (L.i === 0) {
        msg = `第 0 層只有樹根一個子問題，大小就是 n = ${n}。它自己要做 f(${n}) = ${fmt(L.per)} 的工作，所以這一層合計 ${fmt(L.total)}。`;
      } else {
        const prev = levels[L.i - 1].total;
        msg = `第 ${L.i} 層有 ${fmt(L.count)} 個子問題，每個大小是 ${fmt(L.size)}，各自要做 f(${fmt(L.size)}) = ${fmt(L.per)} 的工作，這一層合計 ${fmt(L.total)}，是上一層 ${fmt(prev)} 的 ${fmt2(L.total / prev)} 倍。`;
      }
      snap({ shown: L.i + 1, hi: L.i, msg });
    });

    // 誰最重？
    let dominant, story;
    if (mc.kase === 1) {
      dominant = [DEPTH];
      story = `每往下一層，工作量大約變成上一層的 ${ratioText} 倍，比 1 大，所以越往下越重，最底下的葉子層是最重的一層。各層加起來是一個越來越大的等比數列，總和只是最後一項的常數倍；而葉子一共有 ${a} 的 log${sub(b)} n 次方，也就是 ${mc.crit} 片，所以 T(n) = ${mc.theta}。這是主定理的第一種情況：葉子主導。`;
    } else if (mc.kase === 2) {
      dominant = levels.map((l) => l.i);
      story = F.log
        ? `每一層的工作量都差不多（只有那個 log 慢慢變小），而且總共有大約 log${sub(b)} n + 1 層，所以要在 f(n) 上再乘一個 log n：T(n) = ${mc.theta}。這是主定理第二種情況的延伸版。`
        : `每往下一層，工作量變成上一層的 ${ratioText} 倍，剛好是 1：每一層一樣重。總共有 log${sub(b)} n + 1 層，所以總和是「一層的工作量 × 層數」，T(n) = ${mc.theta}。這是主定理的第二種情況：上下一樣重。`;
    } else {
      dominant = [0];
      story = `每往下一層，工作量大約變成上一層的 ${ratioText} 倍，比 1 小，所以越往下越輕，最上面的樹根是最重的一層。各層加起來是一個越來越小的等比數列，總和只是第一項 f(n) 的常數倍，所以 T(n) = ${mc.theta}。這是主定理的第三種情況：樹根主導。`;
    }
    if (mc.kase !== 2 && Math.max(levels[0].total, levels[DEPTH].total) / sum < 0.5) {
      story += '（這裡的 n 只取到 b⁴，層數不多，所以最重的那一層還沒有佔到一半；n 越大，差距會越明顯。）';
    }
    const share = (x) => { const pct = (x / sum) * 100; return pct < 1 ? '不到 1%' : `${Math.round(pct)}%`; };
    const rootShare = share(levels[0].total), leafShare = share(levels[DEPTH].total);
    snap({
      shown: DEPTH + 1, hi: -1, dominant, total: sum,
      msg: `把 ${DEPTH + 1} 層加起來，總工作量是 ${fmt(sum)}（樹根佔 ${rootShare}，葉子佔 ${leafShare}）。${story}`,
    });
    return frames;
  }

  function treeRenderer(stage) {
    stage.classList.add('rt-stage');
    const svg = V.svg('svg', { role: 'img', 'aria-label': '遞迴樹：每一層的子問題數量與工作量' });
    svg.style.display = 'block';
    svg.style.width = '100%';
    svg.style.height = 'auto';
    stage.replaceChildren(svg);
    return (f) => {
      const narrow = V.narrow();
      const W = narrow ? 420 : 660, rowH = 58, top = 24;
      const labelW = 44, treeW = narrow ? 200 : 330, barX = labelW + treeW + 22, barW = W - barX - 8;
      const H = top + f.levels.length * rowH + (f.total != null ? 26 : 6);
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      const maxDraw = narrow ? 9 : 16;
      const pos = []; // 每一層畫出來的圓圈位置
      const text = (x, y, s, o = {}) => {
        const t = V.svg('text', { x, y, 'font-size': o.size || 12, 'text-anchor': o.anchor || 'start', 'dominant-baseline': 'middle' }, svg);
        t.setAttribute('style', `fill: ${o.color || 'currentColor'}; font-weight: ${o.bold ? 600 : 400}`);
        t.textContent = s;
        return t;
      };
      f.levels.forEach((L, k) => {
        if (k >= f.shown) return;
        const y = top + k * rowH + 16;
        const full = L.count <= maxDraw;
        const drawn = Math.min(L.count, maxDraw);
        const span = full ? treeW : treeW * 0.72;
        const gap = span / drawn;
        const r = Math.max(3, Math.min(15, gap * 0.4));
        const xs = [];
        for (let j = 0; j < drawn; j++) xs.push(labelW + gap * (j + 0.5));
        pos.push({ xs, y, full, r });
        // 和上一層的連線（兩層都完整畫出來時才畫）
        const up = pos[k - 1];
        if (k > 0 && up && up.full && full) {
          xs.forEach((x, j) => {
            const px = up.xs[Math.floor(j / f.a)];
            const ln = V.svg('line', { x1: px, y1: up.y + up.r, x2: x, y2: y - r }, svg);
            ln.setAttribute('style', `stroke: ${css('line-strong', '#ccd')}; stroke-width: 1.4`);
          });
        }
        const isHi = k === f.hi;
        const isDom = f.dominant && f.dominant.includes(k);
        const fill = isHi ? css('c-compare', '#ffc21a') : isDom ? css('c-sorted', '#30c35a') : L.leaf ? css('c-visited', '#cfe3ff') : css('c-bar', '#c9d6ee');
        xs.forEach((x) => {
          const c = V.svg('circle', { cx: x, cy: y, r }, svg);
          c.setAttribute('style', `fill: ${fill}; stroke: ${css('line-strong', '#99a')}; stroke-width: 1`);
          if (r >= 10) text(x, y + 0.5, fmt(L.size), { size: r >= 13 ? 10.5 : 9, anchor: 'middle' });
        });
        if (!full) text(labelW + treeW * 0.75, y, `… 共 ${fmt(L.count)} 個`, { size: 11.5, color: css('muted', '#666') });
        text(4, y, `第 ${k} 層`, { size: 11.5, color: css('muted', '#666') });
        // 這一層的工作量
        const formula = `${fmt(L.count)} × ${fmt(L.per)} = ${fmt(L.total)}`;
        text(barX, y - 10, formula, { size: 11.5, bold: isHi || isDom });
        const w = Math.max(2, (L.total / f.maxTotal) * barW);
        const bar = V.svg('rect', { x: barX, y: y + 1, width: w, height: 12, rx: 4 }, svg);
        bar.setAttribute('style', `fill: ${isHi ? css('c-compare', '#ffc21a') : isDom ? css('c-sorted', '#30c35a') : css('c-bar', '#c9d6ee')}`);
      });
      if (f.total != null) {
        const y = top + f.levels.length * rowH + 6;
        text(barX, y, `合計 ${fmt(f.total)}`, { size: 13, bold: true });
        text(4, y, `n = ${f.n}`, { size: 12, color: css('muted', '#666') });
      }
    };
  }

  function setupRecursionTree(fig) {
    const player = V.mount(fig, treeRenderer, [['compare', '剛剛加上的一層'], ['sorted', '工作量最重的地方'], ['visited', '葉子（大小為 1）']]);
    const mk = (opts, val) => {
      const s = V.el('select');
      opts.forEach(([v, label]) => { const o = V.el('option', null, label); o.value = v; s.append(o); });
      s.value = String(val);
      return s;
    };
    const selA = mk(V.span(1, 8).map((k) => [k, String(k)]), 2);
    const selB = mk([[2, '2'], [3, '3'], [4, '4']], 2);
    const selF = mk(FUNCS.map((F, k) => [k, F.label]), 2);
    const run = () => player.load(treeFrames(+selA.value, +selB.value, +selF.value));
    [selA, selB, selF].forEach((s) => s.addEventListener('change', run));
    const preset = (label, a, b, fi) => V.button(label, () => { selA.value = a; selB.value = b; selF.value = fi; run(); });
    player.extra.append(
      V.field('a（分成幾份）', selA), V.field('b（每份縮小幾倍）', selB), V.field('f(n)', selF),
      preset('合併排序', 2, 2, 2), preset('二分搜尋', 1, 2, 0), preset('樸素的矩陣乘法', 8, 2, 4),
      preset('Strassen', 7, 2, 4), preset('樹根最重的例子', 2, 2, 4),
    );
    run();
  }

  V.register('ch04-recursion-tree', setupRecursionTree, () => {
    const out = [];
    for (let a = 1; a <= 8; a++) for (const b of [2, 3, 4]) for (let fi = 0; fi < FUNCS.length; fi++) out.push(treeFrames(a, b, fi));
    return out;
  });

  /* ================================================================== */
  /* 2. 最大子陣列：分治法                                               */
  /* ================================================================== */
  const rng = (lo, hi) => (lo === hi ? `A[${lo}]` : `A[${lo}..${hi}]`);

  function maxSubFrames(arr) {
    const n = arr.length, F = [];
    const status = {}, best = {};
    const key = (lo, hi) => `${lo},${hi}`;
    const build = (lo, hi) => {
      const k = key(lo, hi);
      const node = { label: lo === hi ? String(lo) : `${lo}–${hi}`, cls: status[k] || 'dim', sub: best[k] ? fmt(best[k].sum) : '' };
      if (lo < hi) {
        const mid = (lo + hi) >> 1;
        node.children = [build(lo, mid), build(mid + 1, hi)];
      }
      return node;
    };
    const cells = arr.map(fmt);
    const snap = (o) => F.push({ tree: build(0, n - 1), cells, ...o });
    const paint = (lo, hi, cls, into = {}) => { for (let k = lo; k <= hi; k++) into[k] = cls; return into; };

    snap({ line: 0, msg: `這是一排有正有負的 ${n} 個數字。我們想挑出「連續的一段」，讓總和最大。分治法的想法是：最好的那一段，要嘛完全在左半，要嘛完全在右半，要嘛跨過中間。上面的樹會記錄每一個子問題算出來的答案。` });

    const solve = (lo, hi) => {
      const k = key(lo, hi);
      status[k] = 'current';
      if (lo === hi) {
        best[k] = { lo, hi, sum: arr[lo] };
        snap({ line: 3, range: [lo, hi], states: { [lo]: 'compare' }, msg: `這一段只剩一個數字 A[${lo}] = ${fmt(arr[lo])}。能選的連續段只有它自己，所以這個子問題的答案就是 ${fmt(arr[lo])}，直接回傳。` });
        status[k] = 'done';
        return best[k];
      }
      const mid = (lo + hi) >> 1;
      snap({ line: 4, range: [lo, hi], marks: { [mid]: 'mid' }, msg: `處理 ${rng(lo, hi)}。中間位置是 ${mid}，把它切成左半 ${rng(lo, mid)} 和右半 ${rng(mid + 1, hi)}，先把兩半分別交給遞迴去解決。` });
      status[k] = 'frontier';
      const L = solve(lo, mid);
      const R = solve(mid + 1, hi);
      status[k] = 'current';

      // 跨過中間：從 mid 往左
      let s = 0, bestL = -Infinity, bi = mid;
      const marks = {}, sums = [];
      for (let i = mid; i >= lo; i--) {
        s += arr[i];
        marks[i] = fmt(s);
        sums.push(fmt(s));
        if (s > bestL) { bestL = s; bi = i; }
      }
      const st1 = paint(lo, mid, 'compare');
      paint(bi, mid, 'key', st1);
      snap({
        line: 11, range: [lo, hi], states: st1, marks: { ...marks },
        msg: `兩半都有答案了：左半最好是 ${fmt(L.sum)}，右半最好是 ${fmt(R.sum)}。還差「跨過中間」的候選人：它一定同時包含 A[${mid}] 和 A[${mid + 1}]，所以先從 A[${mid}] 往左一個一個累加，得到 ${sums.join('、')}（寫在格子下方）。最大的是 ${fmt(bestL)}，從 A[${bi}] 開始。`,
      });
      // 從 mid + 1 往右
      let t = 0, bestR = -Infinity, bj = mid + 1;
      const sums2 = [];
      for (let j = mid + 1; j <= hi; j++) {
        t += arr[j];
        marks[j] = fmt(t);
        sums2.push(fmt(t));
        if (t > bestR) { bestR = t; bj = j; }
      }
      const st2 = paint(lo, hi, 'compare');
      paint(bi, bj, 'key', st2);
      const C = { lo: bi, hi: bj, sum: bestL + bestR };
      snap({
        line: 15, range: [lo, hi], states: st2, marks: { ...marks },
        msg: `再從 A[${mid + 1}] 往右累加，得到 ${sums2.join('、')}，最大的是 ${fmt(bestR)}，到 A[${bj}] 為止。把左右兩邊接起來，跨過中間最好的一段是 ${rng(bi, bj)}，總和 ${plus(bestL, bestR)} = ${fmt(C.sum)}。`,
      });
      let W = L, from = '完全在左半';
      if (R.sum > W.sum) { W = R; from = '完全在右半'; }
      if (C.sum > W.sum) { W = C; from = '跨過中間'; }
      best[k] = W;
      snap({
        line: 8, range: [lo, hi], states: paint(W.lo, W.hi, 'found'),
        msg: `三位候選人比一比：左半 ${fmt(L.sum)}（${rng(L.lo, L.hi)}）、右半 ${fmt(R.sum)}（${rng(R.lo, R.hi)}）、跨過中間 ${fmt(C.sum)}（${rng(C.lo, C.hi)}）。最大的是 ${fmt(W.sum)}，這一段的答案${from}。`,
      });
      status[k] = 'done';
      return W;
    };
    const ans = solve(0, n - 1);
    status[key(0, n - 1)] = 'found';
    snap({
      line: 0, states: paint(ans.lo, ans.hi, 'found'),
      msg: `完成！整排數字的最大子陣列是 ${rng(ans.lo, ans.hi)}，總和 ${fmt(ans.sum)}。遞迴樹大約有 log₂ ${n} + 1 層，每一層「跨過中間」的累加加起來剛好把每個數字看過一次，所以總共是 Θ(n log n)。`,
    });
    return F;
  }

  const randomArray = (n, rnd = Math.random) => {
    const a = [];
    for (let k = 0; k < n; k++) a.push(Math.floor(rnd() * 19) - 9);
    if (!a.some((x) => x > 0)) a[Math.floor(rnd() * n)] = 5;
    return a;
  };
  const allNegative = (n) => randomArray(n).map((x) => -Math.abs(x) - 1);

  /** 讓讀者自己輸入數字：用逗號或空白分開，最多 10 個，每個介於 −99 到 99。 */
  function parseNumbers(text) {
    const vals = String(text).split(/[\s,，、]+/).filter(Boolean).map((s) => parseInt(s.replace('−', '-'), 10));
    if (!vals.length || vals.length > 10 || vals.some((v) => Number.isNaN(v) || v < -99 || v > 99)) return null;
    return vals;
  }

  function arrayControls(player, frames) {
    let current = [];
    const run = (arr) => { current = arr; input.value = arr.join(', '); player.load(frames(arr)); };
    const input = V.el('input');
    input.type = 'text';
    input.size = 22;
    input.setAttribute('aria-label', '自己輸入數字，用逗號分開');
    const note = V.el('span', 'viz-note', '');
    input.addEventListener('change', () => {
      const vals = parseNumbers(input.value);
      if (!vals) { note.textContent = '請輸入 1～10 個介於 −99 和 99 之間的整數，用逗號分開。'; return; }
      note.textContent = '';
      run(vals);
    });
    const size = () => (V.narrow() ? 6 : 8);
    player.extra.append(
      V.button('換一組隨機數字', () => run(randomArray(size()))),
      V.button('全部都是負數', () => run(allNegative(size()))),
      V.field('自己輸入', input), note,
    );
    return { run, get current() { return current; }, size };
  }

  function setupMaxSub(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    bottom.style.marginTop = '0.6rem';
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['current', '正在處理的子問題'], ['frontier', '等兩半回來的子問題'], ['done', '已經有答案（下方小字是最大和）'], ['key', '跨過中間的候選段'], ['found', '這一段的答案'], ['dim', '目前不處理的部分']]);
    const rt = V.tree(top, { binary: true, gapY: 58, r: 17, label: '最大子陣列的遞迴樹' });
    const rc = V.cells(bottom);
    const player = new V.Player(fig, (f) => { rt(f); rc(f); });
    const ctl = arrayControls(player, maxSubFrames);
    ctl.run(V.narrow() ? [3, -5, 4, -1, 2, -6] : [2, -4, 3, -1, 2, -3, 4, -6]);
  }

  V.register('ch04-max-subarray', setupMaxSub, () => {
    const r = seeded(4);
    return [maxSubFrames([2, -4, 3, -1, 2, -3, 4, -6]), maxSubFrames([-3, -1, -2]), maxSubFrames([5]), maxSubFrames(randomArray(7, r)), maxSubFrames(randomArray(10, r))];
  });

  /* ================================================================== */
  /* 3. Kadane：一次掃過去                                               */
  /* ================================================================== */
  function kadaneFrames(arr) {
    const n = arr.length, F = [], cells = arr.map(fmt);
    let cur = arr[0], start = 0, best = arr[0], bLo = 0, bHi = 0;
    const marks = { 0: fmt(cur) };
    const states = (i) => {
      const st = {};
      for (let k = start; k <= i; k++) st[k] = 'key';
      for (let k = bLo; k <= bHi; k++) st[k] = 'found';
      st[i] = 'compare';
      return st;
    };
    F.push({ cells, line: 0, msg: `同樣的問題，換一個想法：從左到右只走一趟。每個格子下方的小字，是「一定要以這一格結尾」的最好總和（叫它 cur）；另外再記住一路上看過最好的紀錄 best。` });
    F.push({ cells, line: 2, marks: { ...marks }, states: states(0), msg: `第一個數字是 ${fmt(arr[0])}。以它結尾的段落只有它自己，所以 cur = ${fmt(cur)}，目前的最佳紀錄 best 也是 ${fmt(best)}。` });
    for (let i = 1; i < n; i++) {
      const extend = cur + arr[i];
      let why;
      if (arr[i] > extend) {
        why = `把前面的 ${fmt(cur)} 接上來，只會得到 ${fmt(extend)}，比 A[${i}] 自己的 ${fmt(arr[i])} 還差（前面累積的是負的，背著它只會拖累），所以從 A[${i}] 重新開始，cur = ${fmt(arr[i])}。`;
        cur = arr[i];
        start = i;
      } else {
        why = `把前面累積的 ${fmt(cur)} 接上 A[${i}] = ${fmt(arr[i])}，得到 ${fmt(extend)}，不比從 A[${i}] 重新開始的 ${fmt(arr[i])} 差，所以接下去，cur = ${fmt(extend)}。`;
        cur = extend;
      }
      marks[i] = fmt(cur);
      let rec = `最佳紀錄還是 ${fmt(best)}。`, line = 4;
      if (cur > best) {
        line = 5;
        best = cur; bLo = start; bHi = i;
        rec = `這比原本的紀錄好，最佳紀錄更新成 ${fmt(best)}（${rng(bLo, bHi)}）。`;
      }
      F.push({ cells, line, marks: { ...marks }, states: states(i), msg: `看到 A[${i}] = ${fmt(arr[i])}。${why}${rec}` });
    }
    const st = {};
    for (let k = bLo; k <= bHi; k++) st[k] = 'found';
    F.push({ cells, line: 6, marks: { ...marks }, states: st, msg: `走完了！最大子陣列是 ${rng(bLo, bHi)}，總和 ${fmt(best)}。把同一組數字交給上面的分治法，也會得到一樣的總和。這次每個數字只看了一次，所以是 Θ(n)：分治法很好學，但它不一定是最快的方法。` });
    return F;
  }

  function setupKadane(fig) {
    const player = V.mount(fig, (stage) => V.cells(stage), [['compare', '正在看的數字'], ['key', '目前以這一格結尾的最好段落'], ['found', '到目前為止最好的段落']]);
    const ctl = arrayControls(player, kadaneFrames);
    ctl.run(V.narrow() ? [3, -5, 4, -1, 2, -6] : [2, -4, 3, -1, 2, -3, 4, -6]);
  }

  V.register('ch04-kadane', setupKadane, () => {
    const r = seeded(53);
    return [kadaneFrames([2, -4, 3, -1, 2, -3, 4, -6]), kadaneFrames([-3, -1, -2]), kadaneFrames([7]), kadaneFrames(randomArray(9, r))];
  });
})();
