/*
 * 附錄 A：求和；附錄 C：計數與機率
 *   appA-staircase  用方塊拼出 1 + 2 + … + n 與 1 + 3 + … + (2n − 1)
 *   appA-integral   用長條和曲線下的面積，替一個和找上界與下界
 *   appC-pascal     一列一列蓋出巴斯卡三角形
 *   appC-bayes      1000 則簡訊的貝氏定理：被標記成詐騙的，真的是詐騙嗎？
 *   appC-binomial   二項分布、期望值、變異數與尾巴的上界
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ---------------- 共用的小工具 ---------------- */
  const css = (name, fallback) => `var(--${name}, ${fallback})`;
  const COLORS = {
    key: css('c-key', '#0a84ff'), sorted: css('c-sorted', '#30c35a'), compare: css('c-compare', '#ffc21a'),
    swap: css('c-swap', '#ff453a'), pivot: css('c-pivot', '#b05de0'), bar: css('c-bar', '#c9d6ee'),
    found: css('c-found', '#00bfb3'), cell: css('cell', '#eef'),
  };
  const num = (x, d = 3) => {
    if (Number.isInteger(x)) return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    const s = x.toFixed(d).replace(/0+$/, '').replace(/\.$/, '');
    const [ip, fp] = s.split('.');
    return ip.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (fp ? '.' + fp : '');
  };
  const pct = (x, d = 1) => {
    if (x > 0 && x < 0.0001) return '不到 0.01%';
    return `${(x * 100).toFixed(d)}%`;
  };
  const label = (svg, x, y, s, o = {}) => {
    const t = V.svg('text', { x, y, 'font-size': o.size || 12, 'text-anchor': o.anchor || 'middle', 'dominant-baseline': 'middle' }, svg);
    t.setAttribute('style', `fill: ${o.color || 'currentColor'}; font-weight: ${o.bold ? 600 : 400}`);
    t.textContent = s;
    return t;
  };
  const shape = (svg, tag, attrs, style) => {
    const e = V.svg(tag, attrs, svg);
    e.setAttribute('style', style);
    return e;
  };
  const newSvg = (parent, aria) => {
    const svg = V.svg('svg', { role: 'img', 'aria-label': aria });
    svg.style.display = 'block';
    svg.style.width = '100%';
    svg.style.height = 'auto';
    parent.append(svg);
    return svg;
  };
  const msgOf = (fig) => {
    let m = fig.querySelector('.viz-msg');
    if (!m) {
      m = V.el('p', 'viz-msg');
      m.setAttribute('aria-live', 'polite');
      fig.querySelector('.viz-stage').after(m);
    }
    return m;
  };
  const controlsRow = (fig) => {
    const row = V.el('div', 'viz-extra');
    msgOf(fig).after(row);
    return row;
  };
  const select = (opts, val) => {
    const s = V.el('select');
    opts.forEach(([v, t]) => { const o = V.el('option', null, t); o.value = String(v); s.append(o); });
    s.value = String(val);
    return s;
  };
  const slider = (min, max, val, aria) => {
    const s = V.el('input');
    s.type = 'range';
    s.min = String(min);
    s.max = String(max);
    s.value = String(val);
    s.style.width = '9rem';
    s.setAttribute('aria-label', aria);
    return s;
  };

  /* ================================================================== */
  /* A-1. 方塊拼圖：1 + 2 + … + n 與奇數的和                             */
  /* ================================================================== */
  const series = (k) => (k <= 3 ? V.span(1, k).join(' + ') : `1 + 2 + … + ${k}`);
  const odds = (k) => (k <= 3 ? V.span(1, k).map((j) => 2 * j - 1).join('、') : `1、3、5、…、${2 * k - 1}`);

  function stairFrames(n, mode) {
    const F = [];
    const rows = mode === 'odd' ? n : n + 1;
    const g = Array.from({ length: n }, () => new Array(rows).fill(''));
    const snap = (msg, o = {}) => F.push({ cols: n, rows, mode, g: g.map((c) => c.slice()), msg, ...o });
    const settle = () => g.forEach((c) => c.forEach((v, r) => { if (v === 'key') c[r] = 'sorted'; }));
    if (mode === 'odd') {
      snap(`這次我們把前 ${n} 個奇數 ${odds(n)} 畫成 L 形的方塊，一層一層包起來，看看會拼出什麼。`);
      for (let k = 1; k <= n; k++) {
        settle();
        for (let c = 0; c < n; c++) for (let r = 0; r < n; r++) if (Math.max(c, r) === k - 1) g[c][r] = 'key';
        snap(k === 1
          ? '第 1 個奇數是 1，就是左下角的一個方塊，它本身是一個 1 × 1 的正方形。'
          : `第 ${k} 個奇數是 ${2 * k - 1}。把這 ${2 * k - 1} 個方塊排成 L 形，包在原本 ${k - 1} × ${k - 1} 的正方形外面（右邊 ${k - 1} 個、上面 ${k - 1} 個、轉角 1 個），剛好變成 ${k} × ${k} 的正方形，所以 ${odds(k).replace(/、/g, ' + ')} = ${k * k}。`);
      }
      settle();
      snap(`${n} 層 L 形疊起來，剛好是一個 ${n} × ${n} 的正方形：前 ${n} 個奇數的和是 ${n}² = ${n * n}。不用任何代數，圖形自己就說出了答案。`);
      return F;
    }
    const S = n * (n + 1) / 2;
    snap(`我們想知道 ${series(n)} 是多少。把每個數字畫成一根由小方塊疊成的柱子：第 k 根柱子有 k 個方塊。虛線框是等一下會用到的 ${n} × ${n + 1} 長方形。`);
    let run = 0;
    for (let k = 1; k <= n; k++) {
      settle();
      for (let r = 0; r < k; r++) g[k - 1][r] = 'key';
      run += k;
      snap(k === 1 ? '第 1 根柱子只有 1 個方塊。' : `第 ${k} 根柱子有 ${k} 個方塊。到目前為止一共 ${series(k)} = ${run} 個，整體的形狀像一座往右上爬的樓梯。`);
    }
    settle();
    for (let c = 0; c < n; c++) for (let r = c + 1; r <= n; r++) g[c][r] = 'compare';
    snap(`現在把同樣的樓梯複製一份，轉半圈（180 度）之後從上面蓋下來。第 k 根柱子上面會補上 ${n + 1} − k 個黃色方塊，於是每一根柱子都變成 ${n + 1} 個方塊高。`, { copy: true });
    snap(`兩份樓梯拼成了一個 ${n} × ${n + 1} 的長方形，一共 ${n * (n + 1)} 個方塊。一份樓梯剛好是它的一半，所以 ${series(n)} = ${n} × ${n + 1} ÷ 2 = ${S}。`, { copy: true, done: true });
    return F;
  }

  function stairRenderer(stage) {
    const svg = newSvg(stage, '用小方塊拼出的求和圖');
    return (f) => {
      const s = Math.min(30, 300 / Math.max(f.cols, f.rows)), pad = 22;
      const W = f.cols * s + pad * 2, H = f.rows * s + pad * 2;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.style.maxWidth = `${Math.max(240, W * 1.4)}px`;
      svg.style.margin = '0 auto';
      svg.replaceChildren();
      shape(svg, 'rect', { x: pad, y: pad, width: f.cols * s, height: f.rows * s }, `fill: none; stroke: ${css('line-strong', '#99a')}; stroke-dasharray: 4 4`);
      f.g.forEach((col, c) => col.forEach((st, r) => {
        if (!st) return;
        shape(svg, 'rect', { x: pad + c * s + 1, y: pad + (f.rows - 1 - r) * s + 1, width: s - 2, height: s - 2, rx: 3 },
          `fill: ${COLORS[st]}; stroke: ${css('ink', '#222')}; stroke-opacity: 0.25`);
      }));
      if (f.mode === 'stairs') {
        for (let c = 0; c < f.cols; c++) label(svg, pad + c * s + s / 2, H - pad / 2 + 2, String(c + 1), { size: 10.5, color: css('muted', '#666') });
      }
    };
  }

  function setupStaircase(fig) {
    const player = V.mount(fig, stairRenderer, [['key', '剛加上去的方塊'], ['sorted', '已經有的方塊'], ['compare', '複製後轉半圈的那一份']]);
    const maxN = V.narrow() ? 8 : 10;
    const selN = select(V.span(3, maxN).map((k) => [k, String(k)]), 6);
    const selM = select([['stairs', '1 + 2 + … + n'], ['odd', '1 + 3 + … + (2n − 1)']], 'stairs');
    const run = () => player.load(stairFrames(+selN.value, selM.value));
    selN.addEventListener('change', run);
    selM.addEventListener('change', run);
    player.extra.append(V.field('n', selN), V.field('要拼的和', selM));
    run();
  }

  V.register('appA-staircase', setupStaircase, () => [stairFrames(6, 'stairs'), stairFrames(3, 'stairs'), stairFrames(5, 'odd'), stairFrames(3, 'odd'), stairFrames(10, 'odd')]);

  /* ================================================================== */
  /* A-2. 積分夾住和                                                      */
  /* ================================================================== */
  const FUNCS = [
    { label: '1/x', f: (x) => 1 / x, F: (x) => Math.log(x), dec: true, L: 1, termName: '1/k', term: (k) => (k === 1 ? '1' : `1/${k}`),
      note: () => '上下界只差 1 左右，所以 Hₙ = ln n + O(1)，也就是 Θ(log n)。' },
    { label: '√x', f: (x) => Math.sqrt(x), F: (x) => (2 / 3) * x ** 1.5, dec: false, L: 0, termName: '√k', term: (k) => `√${k}`,
      note: () => '上下界都是 (2/3)n^1.5 再加上比較小的項，所以這個和是 Θ(n^1.5)。' },
    { label: 'x²', f: (x) => x * x, F: (x) => (x ** 3) / 3, dec: false, L: 0, termName: 'k²', term: (k) => `${k}²`,
      note: (n) => `精確的公式是 n(n + 1)(2n + 1)/6 = ${num(n * (n + 1) * (2 * n + 1) / 6)}，確實被夾在上下界中間，而且都是 n³/3 加上比較小的項。` },
    { label: 'ln x', f: (x) => Math.log(x), F: (x) => x * Math.log(x) - x, dec: false, L: 1, termName: 'ln k', term: (k) => `ln ${k}`,
      note: () => '上下界都是 n ln n − n 再加上比較小的項，所以 log n! = Θ(n log n)，這個結果在排序的下界會再見到。' },
  ];

  /** 純函式：算出長條的位置、積分範圍與說明文字。 */
  const seriesOf = (term, from, to) => (to - from <= 2 ? V.span(from, to).map(term).join(' + ') : `${term(from)} + ${term(from + 1)} + … + ${term(to)}`);

  function integralInfo(fi, n, side) {
    const fn = FUNCS[fi];
    const sumName = seriesOf(fn.term, 1, n);
    let S = 0;
    for (let k = 1; k <= n; k++) S += fn.f(k);
    const rects = [];
    let a, b, msg, extra = 0;
    const I = (x, y) => fn.F(y) - fn.F(x);
    if (fn.dec) {
      if (side === 'lower') {
        for (let k = 1; k <= n; k++) rects.push({ x0: k, x1: k + 1, h: fn.f(k) });
        a = 1; b = n + 1;
        msg = `每個長條寬 1、高 1/k，放在 k 到 k + 1 之間。因為曲線往右越來越低，長條完整地蓋住了底下那一段曲線，所以長條的總面積（也就是 ${sumName} = ${num(S)}）一定不小於曲線下從 1 到 ${n + 1} 的面積 ln ${n + 1} ≈ ${num(I(a, b))}。這給了我們下界：Hₙ ≥ ln(n + 1)。`;
      } else {
        rects.push({ x0: 0, x1: 1, h: fn.f(1), first: true });
        for (let k = 2; k <= n; k++) rects.push({ x0: k - 1, x1: k, h: fn.f(k) });
        a = 1; b = n; extra = fn.f(1);
        msg = `把長條往左挪一格：第 k 個長條放在 k − 1 到 k 之間（k 從 2 開始），現在每個長條都躲在曲線底下，所以 ${seriesOf(fn.term, 2, n)} ≤ ln ${n} ≈ ${num(I(a, b))}。第一項 1（紫色）另外算，就得到上界：${sumName} = ${num(S)} ≤ 1 + ln ${n} ≈ ${num(1 + I(a, b))}。`;
      }
    } else if (side === 'lower') {
      const start = fn.L === 0 ? 1 : 2;
      for (let k = start; k <= n; k++) rects.push({ x0: k - 1, x1: k, h: fn.f(k) });
      a = fn.L; b = n;
      msg = `曲線往右越來越高。讓第 k 個長條放在 k − 1 到 k 之間、高度 ${fn.termName}（右端點的高度），它就會整個蓋住底下那段曲線，所以 ${sumName} = ${num(S)} 不小於曲線下從 ${a} 到 ${n} 的面積 ≈ ${num(I(a, b))}，這就是下界。`;
    } else {
      for (let k = 1; k <= n; k++) rects.push({ x0: k, x1: k + 1, h: fn.f(k) });
      a = 1; b = n + 1;
      msg = `把長條放在 k 到 k + 1 之間、高度 ${fn.termName}（左端點的高度），因為曲線往右越來越高，長條整個躲在曲線底下，所以 ${sumName} = ${num(S)} 不超過曲線下從 1 到 ${n + 1} 的面積 ≈ ${num(I(a, b))}，這就是上界。`;
    }
    msg += fn.note(n);
    return { fi, n, side, rects, a, b, S, integral: I(a, b), extra, msg };
  }

  function setupIntegral(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const svg = newSvg(stage, '曲線、曲線下的面積，以及代表每一項的長條');
    V.legend(fig, [['compare', '每一項的長條（寬 1）'], ['sorted', '曲線下的面積（積分）'], ['pivot', '另外算的第一項']]);
    const msg = msgOf(fig);
    const row = controlsRow(fig);
    const selF = select(FUNCS.map((fn, k) => [k, fn.label]), 0);
    const selS = select([['lower', '下界：長條蓋住曲線'], ['upper', '上界：長條躲在曲線下']], 'lower');
    const range = slider(2, V.narrow() ? 10 : 16, 6, '項數 n');
    const out = V.el('output', null, '');
    const draw = () => {
      const info = integralInfo(+selF.value, +range.value, selS.value);
      const fn = FUNCS[info.fi], n = info.n;
      out.textContent = `n = ${n}`;
      const W = 660, H = 260, L = 42, R = 14, T = 14, B = 26;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      const x0 = fn.dec ? 0 : 0, x1 = n + 1;
      const cStart = fn.L === 0 ? 0 : 1;
      let ymax = 0;
      for (let x = Math.max(cStart, 0.001); x <= x1; x += 0.05) ymax = Math.max(ymax, fn.f(x));
      info.rects.forEach((r) => { ymax = Math.max(ymax, r.h); });
      ymax *= 1.08;
      const X = (x) => L + ((x - x0) / (x1 - x0)) * (W - L - R);
      const Y = (y) => H - B - (Math.max(0, y) / ymax) * (H - B - T);
      // 積分的區域
      let d = `M${X(info.a)},${Y(0)} `;
      for (let x = info.a; x <= info.b + 1e-9; x += (info.b - info.a) / 120) d += `L${X(x).toFixed(1)},${Y(fn.f(Math.max(x, 1e-6))).toFixed(1)} `;
      d += `L${X(info.b)},${Y(0)} Z`;
      shape(svg, 'path', { d }, `fill: ${COLORS.sorted}; fill-opacity: 0.35; stroke: none`);
      // 長條
      info.rects.forEach((r) => {
        shape(svg, 'rect', { x: X(r.x0), y: Y(r.h), width: X(r.x1) - X(r.x0), height: Y(0) - Y(r.h) },
          `fill: ${r.first ? COLORS.pivot : COLORS.compare}; fill-opacity: 0.45; stroke: ${r.first ? COLORS.pivot : COLORS.compare}; stroke-width: 1.2`);
      });
      // 曲線
      let c = '';
      for (let x = Math.max(cStart, fn.dec ? 1 : 0); x <= x1 + 1e-9; x += 0.04) c += `${c ? 'L' : 'M'}${X(x).toFixed(1)},${Y(fn.f(Math.max(x, 1e-6))).toFixed(1)} `;
      shape(svg, 'path', { d: c }, `fill: none; stroke: ${css('ink', '#222')}; stroke-width: 2.2`);
      // 座標軸
      shape(svg, 'line', { x1: L, y1: Y(0), x2: W - R, y2: Y(0) }, `stroke: ${css('ink', '#222')}; stroke-width: 1`);
      shape(svg, 'line', { x1: L, y1: T, x2: L, y2: Y(0) }, `stroke: ${css('ink', '#222')}; stroke-width: 1`);
      const step = n <= 10 ? 1 : 2;
      for (let k = 0; k <= x1; k += step) label(svg, X(k), H - B + 13, String(k), { size: 10.5, color: css('muted', '#666') });
      label(svg, L - 6, Y(ymax / 1.08), num(ymax / 1.08, 2), { size: 10, anchor: 'end', color: css('muted', '#666') });
      label(svg, L - 6, Y(0), '0', { size: 10, anchor: 'end', color: css('muted', '#666') });
      label(svg, W - R - 4, T + 8, `y = ${fn.label}`, { size: 13, anchor: 'end', bold: true });
      msg.textContent = info.msg;
    };
    [selF, selS].forEach((s) => s.addEventListener('change', draw));
    range.addEventListener('input', draw);
    row.append(V.field('函數', selF), V.field('看哪一邊', selS), V.field('項數', range), out);
    draw();
  }

  V.register('appA-integral', setupIntegral, () => {
    const out = [];
    FUNCS.forEach((_, fi) => [2, 6, 16].forEach((n) => ['lower', 'upper'].forEach((side) => {
      const info = integralInfo(fi, n, side);
      out.push({ msg: info.msg, rects: info.rects.length });
    })));
    return [out];
  });

  /* ================================================================== */
  /* C-1. 巴斯卡三角形                                                    */
  /* ================================================================== */
  function pascalFrames(N) {
    const F = [];
    const g = Array.from({ length: N + 1 }, () => new Array(N + 1).fill(null));
    const snap = (msg, states = {}) => F.push({ grid: g.map((r) => r.slice()), states, msg });
    g[0][0] = 1;
    snap('巴斯卡三角形（Pascal\'s triangle）第 n 列的第 k 個數，就是「從 n 個不同的東西裡挑出 k 個」的方法數，寫成 C(n, k)。最上面的 C(0, 0) = 1：從 0 個東西裡什麼都不挑，只有一種方法。', { '0,0': 'changed' });
    for (let r = 1; r <= N; r++) {
      g[r][0] = 1;
      g[r][r] = 1;
      snap(`第 ${r} 列的兩端都是 1：從 ${r} 個東西裡一個都不挑，或是全部都挑，都只有一種方法。`, { [`${r},0`]: 'changed', [`${r},${r}`]: 'changed' });
      for (let c = 1; c < r; c++) {
        const a = g[r - 1][c - 1], b = g[r - 1][c];
        g[r][c] = a + b;
        snap(`C(${r}, ${c}) = 左上的 ${a} + 正上方的 ${b} = ${a + b}。想像第 ${r} 個東西：挑它的話，剩下要從前 ${r - 1} 個裡挑 ${c - 1} 個，有 ${a} 種；不挑它，就要從前 ${r - 1} 個裡挑 ${c} 個，有 ${b} 種。`,
          { [`${r - 1},${c - 1}`]: 'compare', [`${r - 1},${c}`]: 'compare', [`${r},${c}`]: 'changed' });
      }
    }
    const row = g[N].slice();
    const st = {};
    row.forEach((_, c) => { st[`${N},${c}`] = 'found'; });
    snap(`最後一列是 ${row.join('、')}。它們正好是 (x + y)^${N} 展開後各項的係數（二項式定理），加起來是 ${row.reduce((s, v) => s + v, 0)} = 2^${N}：${N} 個東西每一個都有「挑」或「不挑」兩種選擇。`, st);
    if (N >= 4) {
      snap(`C(${N}, 2) = C(${N}, ${N - 2}) = ${g[N][2]}：挑出 2 個要的，就等於挑出 ${N - 2} 個不要的，所以每一列都左右對稱。`, { [`${N},2`]: 'pivot', [`${N},${N - 2}`]: 'pivot' });
    }
    return F;
  }

  function setupPascal(fig) {
    let N = V.narrow() ? 5 : 6;
    const labels = (m) => ({ rowLabels: V.span(0, m).map((k) => `n = ${k}`), colLabels: V.span(0, m).map((k) => `k = ${k}`) });
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: 'C(n, k)' }), [['changed', '剛算出來的數'], ['compare', '用來相加的兩個數'], ['found', '最後一列'], ['pivot', '對稱的兩個數']]);
    const sel = select(V.span(4, V.narrow() ? 6 : 7).map((k) => [k, `${k}`]), N);
    const run = () => {
      N = +sel.value;
      const L = labels(N);
      player.load(pascalFrames(N).map((f) => ({ ...f, ...L })));
    };
    sel.addEventListener('change', run);
    player.extra.append(V.field('蓋到第幾列', sel));
    run();
  }

  V.register('appC-pascal', setupPascal, () => [pascalFrames(6), pascalFrames(4), pascalFrames(1)]);

  /* ================================================================== */
  /* C-2. 貝氏定理：1000 則簡訊                                           */
  /* ================================================================== */
  function bayesCounts(prior, sens, fpr, total = 1000) {
    const bad = Math.round(total * prior), good = total - bad;
    const tp = Math.round(bad * sens), fn = bad - tp;
    const fp = Math.round(good * fpr), tn = good - fp;
    const exact = (prior * sens) / (prior * sens + (1 - prior) * fpr);
    return { total, bad, good, tp, fn, fp, tn, exact };
  }

  function bayesText(c, prior, sens, fpr) {
    const flagged = c.tp + c.fp;
    let s = `在 ${c.total} 則簡訊裡，大約有 ${c.bad} 則是詐騙（${pct(prior, prior < 0.01 ? 1 : 0)}）。偵測器抓到了其中 ${c.tp} 則（偵測率 ${pct(sens, 0)}），但也把 ${c.good} 則正常簡訊裡的 ${c.fp} 則誤判成詐騙（誤判率 ${pct(fpr, 0)}）。`;
    s += `所以被標記的 ${flagged} 則裡，真的是詐騙的有 ${c.tp} 則：P(詐騙 | 被標記) ≈ ${c.tp}/${flagged}，用貝氏定理精確算是 ${pct(c.exact)}。`;
    if (c.exact < 0.5) s += '雖然偵測器看起來很準，但正常的簡訊實在太多了，就算只有一小部分被誤判，數量也會超過真正的詐騙。';
    else s += '這次詐騙本身就不少見，誤判的數量相對較少，所以被標記的簡訊大多真的是詐騙。';
    return s;
  }

  function setupBayes(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const svg = newSvg(stage, '1000 個小方塊，每一個代表一則簡訊');
    V.legend(fig, [['swap', '詐騙，而且被標記'], ['compare', '正常，卻被標記（誤判）'], ['pivot', '詐騙，卻沒被抓到'], ['dim', '正常，也沒被標記']]);
    const msg = msgOf(fig);
    const row = controlsRow(fig);
    const selP = select([[0.005, '0.5%'], [0.01, '1%'], [0.02, '2%'], [0.05, '5%'], [0.1, '10%'], [0.3, '30%']], 0.02);
    const selS = select([[0.8, '80%'], [0.9, '90%'], [0.95, '95%'], [0.99, '99%']], 0.95);
    const selF = select([[0.01, '1%'], [0.02, '2%'], [0.05, '5%'], [0.1, '10%']], 0.05);
    const cols = V.narrow() ? 25 : 40, rows = 1000 / cols, s = 14;
    svg.setAttribute('viewBox', `0 0 ${cols * s} ${rows * s}`);
    const boxes = [];
    for (let k = 0; k < 1000; k++) {
      const r = Math.floor(k / cols), c = k % cols;
      boxes.push(shape(svg, 'rect', { x: c * s + 1, y: r * s + 1, width: s - 2, height: s - 2, rx: 2 }, ''));
    }
    const draw = () => {
      const prior = +selP.value, sens = +selS.value, fpr = +selF.value;
      const c = bayesCounts(prior, sens, fpr);
      const order = [[c.tp, COLORS.swap], [c.fp, COLORS.compare], [c.fn, COLORS.pivot], [c.tn, COLORS.bar]];
      let k = 0;
      order.forEach(([cnt, color]) => {
        for (let t = 0; t < cnt; t++, k++) boxes[k].setAttribute('style', `fill: ${color}; opacity: ${color === COLORS.bar ? 0.55 : 1}`);
      });
      msg.textContent = bayesText(c, prior, sens, fpr);
    };
    [selP, selS, selF].forEach((x) => x.addEventListener('change', draw));
    row.append(V.field('詐騙佔多少', selP), V.field('偵測率', selS), V.field('誤判率', selF));
    draw();
  }

  V.register('appC-bayes', setupBayes, () => {
    const out = [];
    [0.005, 0.02, 0.3].forEach((p) => [0.8, 0.99].forEach((se) => [0.01, 0.1].forEach((fp) => out.push({ msg: bayesText(bayesCounts(p, se, fp), p, se, fp) }))));
    return [out];
  });

  /* ================================================================== */
  /* C-3. 二項分布與尾巴                                                  */
  /* ================================================================== */
  function binomialPmf(n, p) {
    const out = [];
    let c = 1;
    for (let k = 0; k <= n; k++) {
      out.push(c * p ** k * (1 - p) ** (n - k));
      c = (c * (n - k)) / (k + 1);
    }
    return out;
  }

  function binomialText(n, p, t) {
    const pmf = binomialPmf(n, p);
    const mu = n * p, v = n * p * (1 - p);
    let tail = 0;
    for (let k = t; k <= n; k++) tail += pmf[k];
    let s = `X 是丟 ${n} 次、每次成功機率 ${num(p, 2)} 時成功的次數。期望值 E[X] = np = ${num(mu, 2)}，變異數 Var[X] = np(1 − p) = ${num(v, 2)}，標準差大約 ${num(Math.sqrt(v), 2)}。`;
    if (t === 0) return s + '門檻是 0 時，P(X ≥ 0) 當然是 1：成功次數不會是負的。把門檻往右拉，看看尾巴有多小。';
    s += `紅色的長條是尾巴 P(X ≥ ${t}) = ${pct(tail, 2)}。`;
    if (t > mu) {
      const markov = Math.min(1, mu / t), cheb = Math.min(1, v / ((t - mu) ** 2));
      s += `馬可夫不等式保證它不超過 E[X]/${t} = ${pct(markov)}；`;
      s += cheb < 1
        ? `柴比雪夫不等式保證它不超過 Var[X]/(${t} − ${num(mu, 2)})² = ${pct(cheb)}。`
        : '柴比雪夫不等式在這裡幫不上忙：門檻離平均值太近，它算出來的上界超過 100%。';
      s += '真正的機率確實落在上界之內。上界只保證「最糟也不過如此」；用到的資訊越多（只知道平均 → 還知道變異數），上界通常就越緊。';
    } else {
      s += `門檻 ${t} 沒有超過平均值 ${num(mu, 2)}，「至少 ${t} 次成功」本來就很常見，這時候尾巴的不等式派不上用場。`;
    }
    return s;
  }

  function setupBinomial(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const svg = newSvg(stage, '二項分布每一個值的機率');
    V.legend(fig, [['key', 'P(X = k)'], ['swap', '尾巴：X ≥ 門檻'], ['compare', '期望值的位置']]);
    const msg = msgOf(fig);
    const row = controlsRow(fig);
    const sn = slider(1, 40, 20, '試驗次數 n'), sp = slider(1, 19, 10, '成功機率 p'), st = slider(0, 20, 15, '門檻');
    const on = V.el('output'), op = V.el('output'), ot = V.el('output');
    const draw = () => {
      const n = +sn.value, p = +sp.value / 20;
      st.max = String(n);
      if (+st.value > n) st.value = String(n);
      const t = +st.value;
      on.textContent = String(n);
      op.textContent = num(p, 2);
      ot.textContent = String(t);
      const pmf = binomialPmf(n, p);
      const W = 660, H = 220, L = 10, R = 10, T = 16, B = 26;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      const max = Math.max(...pmf) * 1.1;
      const gw = (W - L - R) / (n + 1), bw = Math.max(2, gw * 0.72);
      pmf.forEach((q, k) => {
        const h = ((H - B - T) * q) / max;
        shape(svg, 'rect', { x: L + k * gw + (gw - bw) / 2, y: H - B - h, width: bw, height: h, rx: Math.min(3, bw / 3) }, `fill: ${k >= t ? COLORS.swap : COLORS.key}`);
        if (n <= 20 || k % 5 === 0) label(svg, L + k * gw + gw / 2, H - B + 13, String(k), { size: 10, color: css('muted', '#666') });
      });
      const xm = L + (n * p + 0.5) * gw;
      shape(svg, 'line', { x1: xm, y1: T - 6, x2: xm, y2: H - B }, `stroke: ${COLORS.compare}; stroke-width: 3; stroke-dasharray: 6 4`);
      label(svg, Math.min(xm + 6, W - 80), T, `E[X] = ${num(n * p, 2)}`, { size: 11.5, anchor: 'start', bold: true });
      msg.textContent = binomialText(n, p, t);
    };
    [sn, sp, st].forEach((x) => x.addEventListener('input', draw));
    row.append(V.field('n', sn), on, V.field('p', sp), op, V.field('門檻', st), ot);
    draw();
  }

  V.register('appC-binomial', setupBinomial, () => [[
    { msg: binomialText(20, 0.5, 15) }, { msg: binomialText(20, 0.5, 0) }, { msg: binomialText(10, 0.3, 2) },
    { msg: binomialText(40, 0.05, 40) }, { msg: binomialText(1, 0.95, 1) },
  ]]);
})();
