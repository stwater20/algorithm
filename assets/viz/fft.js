/*
 * 第 30 章　多項式與快速傅立葉轉換（FFT）的互動圖解
 *   ch30-roots-of-unity：單位圓上的 n 次單位根，打開「平方」看折半引理
 *   ch30-butterfly：n = 8 的迭代 FFT，一隻一隻蝴蝶慢慢算
 * 複數一律用 [實部, 虛部] 兩個數字表示，產生 frames 的函式都不碰 DOM。
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用：上下標、數字與複數的格式                                        */
  /* ------------------------------------------------------------------ */
  const SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹';
  const SUB = '₀₁₂₃₄₅₆₇₈₉';
  const MINUS = '−';
  const sup = (k) => String(k).split('').map((d) => SUP[+d]).join('');
  const sub = (k) => String(k).split('').map((d) => SUB[+d]).join('');

  /** 四捨五入到小數第 2 位；−0 顯示成 0；負號用 U+2212。 */
  function num(x) {
    let r = Math.round(x * 100) / 100;
    if (Math.abs(r) < 0.005) r = 0;
    return (r < 0 ? MINUS : '') + String(Math.abs(r));
  }

  /** 複數 [re, im] 的簡短寫法，例如 3、−2i、1−2i、0.71+0.71i。 */
  function cx(z) {
    let re = Math.round(z[0] * 100) / 100, im = Math.round(z[1] * 100) / 100;
    if (Math.abs(re) < 0.005) re = 0;
    if (Math.abs(im) < 0.005) im = 0;
    if (im === 0) return num(re);
    const imPart = Math.abs(im) === 1 ? 'i' : num(Math.abs(im)) + 'i';
    if (re === 0) return (im < 0 ? MINUS : '') + imPart;
    return num(re) + (im < 0 ? MINUS : '+') + imPart;
  }

  /** 兩位小數剛好就是精確值時用「=」，否則用「≈」。 */
  const eq = (z) => (z.every((x) => Math.abs(x * 100 - Math.round(x * 100)) < 1e-7) ? '=' : '≈');

  /** 放進算式裡時，負數或複數加上括號。 */
  const pz = (z) => {
    const s = cx(z);
    return s.startsWith(MINUS) || /[+−]/.test(s.slice(1)) ? `(${s})` : s;
  };

  const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
  const minus = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
  /** ω_n^k = cos(2πk/n) + i·sin(2πk/n) */
  const root = (n, k) => [Math.cos((2 * Math.PI * k) / n), Math.sin((2 * Math.PI * k) / n)];

  // 圖上用到的顏色（只用 CSS 變數，並附上備用色）
  const COLOR = {
    compare: 'var(--c-compare, #e9c46a)',
    current: 'var(--c-current, #f0a35e)',
    done: 'var(--c-sorted, #9cc5b3)',
    active: 'var(--c-key, #6b9bd1)',
    key: 'var(--c-key, #6b9bd1)',
    pivot: 'var(--c-pivot, #a59ad6)',
    swap: 'var(--c-swap, #e48f7a)',
  };
  const INK = 'fill:var(--text, #262823)';
  const MUTED = 'fill:var(--muted, #666a62)';

  /* ------------------------------------------------------------------ */
  /* 1. 單位根探索器                                                      */
  /* ------------------------------------------------------------------ */
  const RC = 190, RR = 118, RIN = 56;

  function rootPoint(n, k, radius) {
    const t = (2 * Math.PI * k) / n;
    return { x: RC + radius * Math.cos(t), y: RC - radius * Math.sin(t) };
  }

  /** 依照目前的 n、選到的 k、是否顯示平方，產生一段說明文字（純函式）。 */
  function describeRoots(n, k, squares) {
    const w = `ω${sub(n)}`;
    const half = n / 2;
    let s = `n = ${n}：這 ${n} 個點把單位圓平均分成 ${n} 等份，相鄰兩點的角度差 ${num(360 / n)}°，主根 ${w} ≈ ${cx(root(n, 1))}。`;
    if (k === 0) {
      s += `你選的是 ${w}⁰，它就是 1 本身，不管乘幾次都還是 1。`;
    } else {
      s += `你選的是 ${w}${sup(k)} ≈ ${cx(root(n, k))}，位在 ${num((360 * k) / n)}° 的地方；把它連乘 ${n} 次，角度會轉滿 ${k} 整圈，回到 1。`;
    }
    if (n % 2 === 0) {
      const opp = (k + half) % n;
      s += `它正對面的 ${w}${sup(opp)} ≈ ${cx(root(n, opp))}，剛好是它的相反數，因為多轉了半圈 180°。`;
    }
    if (!squares) {
      s += '勾選「顯示每個根的平方」，看看平方之後這些點會跑到哪裡。';
      return s;
    }
    const sq = (2 * k) % n;
    if (n % 2 === 0) {
      const opp = (k + half) % n;
      s += `平方會讓角度加倍，所以 ${w}${sup(k)} 的平方是 ${w}${sup(sq)}。全部 ${n} 個根平方之後，只剩下內圈的 ${half} 個不同的值，`;
      s += `它們正好是 ${half} 次單位根，而且每一個都被兩個根撞到：${w}${sup(k)} 和 ${w}${sup(opp)} 平方後都落在 ${w}${sup(sq)} = ω${sub(half)}${sup(k % half)}。`;
      s += `這就是折半引理，也是 FFT 能把 ${n} 個點的問題切成兩個 ${half} 個點的問題的原因。`;
    } else {
      s += `${w}${sup(k)} 的平方是 ${w}${sup(sq)}。不過 n 是奇數時，平方只是把這 ${n} 個根重新排列一次，內圈還是 ${n} 個點，沒有兩兩合併，問題並沒有變小。這就是 FFT 喜歡讓 n 是 2 的次方的原因。`;
    }
    return s;
  }

  function setupRoots(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    stage.setAttribute('aria-hidden', 'true');
    let msg = fig.querySelector('.viz-msg');
    if (!msg) {
      msg = V.el('p', 'viz-msg');
      msg.setAttribute('aria-live', 'polite');
      stage.after(msg);
    }
    const svg = V.svg('svg', { viewBox: '0 0 380 380', role: 'img', 'aria-label': '單位圓上平均分布的 n 次單位根' });
    svg.setAttribute('style', 'display:block;width:100%;height:auto;max-width:420px;margin:0 auto');
    stage.replaceChildren(svg);

    const state = { n: 8, k: 1, squares: false };

    const range = (lo, hi, value, label) => {
      const r = V.el('input');
      r.type = 'range';
      r.min = String(lo);
      r.max = String(hi);
      r.step = '1';
      r.value = String(value);
      r.setAttribute('aria-label', label);
      return r;
    };
    const nInput = range(2, 16, state.n, '單位根的個數 n');
    const nOut = V.el('output', null, '');
    const kInput = range(0, state.n - 1, state.k, '選一個根的編號 k');
    const kOut = V.el('output', null, '');
    const sq = V.el('input');
    sq.type = 'checkbox';

    const text = (x, y, s, style, size, anchor) => {
      const t = V.svg('text', { x, y, 'font-size': size || 13, 'text-anchor': anchor || 'middle', 'dominant-baseline': 'central' }, svg);
      t.setAttribute('style', style);
      t.textContent = s;
      return t;
    };
    const line = (x1, y1, x2, y2, style) => {
      const l = V.svg('line', { x1, y1, x2, y2 }, svg);
      l.setAttribute('style', style);
      return l;
    };
    const dot = (x, y, r, fill, stroke) => {
      const c = V.svg('circle', { cx: x, cy: y, r }, svg);
      c.setAttribute('style', `fill:${fill};stroke:${stroke || 'var(--surface, #fff)'};stroke-width:2`);
      return c;
    };

    const draw = () => {
      const { n, k, squares } = state;
      svg.replaceChildren();
      const axis = 'stroke:var(--line, #ebe8e1);stroke-width:1.5';
      line(RC - RR - 44, RC, RC + RR + 44, RC, axis);
      line(RC, RC - RR - 44, RC, RC + RR + 44, axis);
      text(RC + RR + 44, RC + 14, '實部', MUTED, 11, 'end');
      text(RC + 8, RC - RR - 38, '虛部', MUTED, 11, 'start');
      const ring = V.svg('circle', { cx: RC, cy: RC, r: RR }, svg);
      ring.setAttribute('style', 'fill:none;stroke:var(--line-strong, #d9d6cd);stroke-width:2');
      text(10, 16, `n = ${n}`, INK, 14, 'start');
      text(10, 36, `圖上的 ωᵏ 是 ω${sub(n)}ᵏ 的簡寫`, MUTED, 11, 'start');

      const opp = n % 2 === 0 ? (k + n / 2) % n : -1;
      if (squares) {
        const inner = V.svg('circle', { cx: RC, cy: RC, r: RIN }, svg);
        inner.setAttribute('style', 'fill:none;stroke:var(--line-strong, #d9d6cd);stroke-width:1.5;stroke-dasharray:4 4');
        for (let j = 0; j < n; j++) {
          const p = rootPoint(n, j, RR), q = rootPoint(n, (2 * j) % n, RIN);
          const hot = j === k || j === opp;
          line(p.x, p.y, q.x, q.y, hot
            ? `stroke:${COLOR.current};stroke-width:2.5`
            : 'stroke:var(--muted, #666a62);stroke-width:1.1;opacity:0.4');
        }
        const hits = {};
        for (let j = 0; j < n; j++) hits[(2 * j) % n] = (hits[(2 * j) % n] || 0) + 1;
        Object.keys(hits).forEach((key) => {
          const s = +key;
          const q = rootPoint(n, s, RIN), lab = rootPoint(n, s, RIN - 17);
          const hot = s === (2 * k) % n;
          dot(q.x, q.y, hot ? 7 : 5.5, hot ? COLOR.current : COLOR.done);
          if (hits[s] > 1) text(lab.x, lab.y, `×${hits[s]}`, MUTED, 10);
        });
      } else {
        const p = rootPoint(n, k, RR);
        line(RC, RC, p.x, p.y, `stroke:${COLOR.current};stroke-width:2;stroke-dasharray:5 4`);
        if (opp >= 0) {
          const o = rootPoint(n, opp, RR);
          line(RC, RC, o.x, o.y, `stroke:${COLOR.pivot};stroke-width:2;stroke-dasharray:5 4`);
        }
      }
      for (let j = 0; j < n; j++) {
        const p = rootPoint(n, j, RR), lab = rootPoint(n, j, RR + 22);
        const fill = j === k ? COLOR.current : j === opp ? COLOR.pivot : COLOR.key;
        const c = dot(p.x, p.y, j === k ? 9 : 7.5, fill);
        c.style.cursor = 'pointer';
        c.addEventListener('click', () => { state.k = j; sync(); });
        const t = text(lab.x, lab.y, `ω${sup(j)}`, INK + (j === k ? ';font-weight:700' : ''), 14);
        t.style.cursor = 'pointer';
        t.addEventListener('click', () => { state.k = j; sync(); });
      }
      msg.textContent = describeRoots(n, k, squares);
    };

    const sync = () => {
      if (state.k > state.n - 1) state.k = state.n - 1;
      nInput.value = String(state.n);
      kInput.max = String(state.n - 1);
      kInput.value = String(state.k);
      sq.checked = state.squares;
      nOut.textContent = `n = ${state.n}`;
      kOut.textContent = `k = ${state.k}`;
      draw();
    };

    nInput.addEventListener('input', () => { state.n = +nInput.value; sync(); });
    kInput.addEventListener('input', () => { state.k = +kInput.value; sync(); });
    sq.addEventListener('change', () => { state.squares = sq.checked; sync(); });

    const controls = V.el('div', 'viz-controls');
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.field('根的個數', nInput), nOut,
      V.field('選一個根', kInput), kOut,
      V.field('顯示每個根的平方', sq),
      V.button('n = 8 的平方', () => { Object.assign(state, { n: 8, k: 3, squares: true }); sync(); }),
      V.button('奇數的例子：n = 7', () => { Object.assign(state, { n: 7, k: 2, squares: true }); sync(); }),
      V.button('n = 16', () => { Object.assign(state, { n: 16, k: 5, squares: false }); sync(); }),
    );
    controls.append(extra);
    msg.after(controls);
    sync();
  }

  /* ------------------------------------------------------------------ */
  /* 2. n = 8 的蝴蝶網路（迭代 FFT）                                      */
  /* ------------------------------------------------------------------ */
  const N = 8, LEVELS = 3;
  const bitrev = (x, bits) => {
    let r = 0;
    for (let b = 0; b < bits; b++) r = (r << 1) | ((x >> b) & 1);
    return r;
  };
  const bin = (x) => x.toString(2).padStart(LEVELS, '0');

  // 版面：4 欄（輸入 + 3 層），每欄 8 個點
  const BX = [58, 204, 350, 496];
  const BY = (r) => 46 + r * 34;
  const BF_EDGES = [];
  const EDGE_AT = {};
  for (let s = 1; s <= LEVELS; s++) {
    const m = 1 << s, h = m / 2;
    for (let k = 0; k < N; k += m) {
      for (let j = 0; j < h; j++) {
        const top = k + j, bot = top + h;
        [[top, top], [bot, top], [top, bot], [bot, bot]].forEach(([from, to]) => {
          EDGE_AT[`${s}:${from}:${to}`] = BF_EDGES.length;
          BF_EDGES.push({ s, from, to });
        });
      }
    }
  }

  function polyText(a) {
    const terms = [];
    a.forEach((c, j) => {
      if (c === 0) return;
      const mag = Math.abs(c);
      const x = j === 0 ? '' : j === 1 ? 'x' : `x${sup(j)}`;
      const body = j === 0 ? String(mag) : (mag === 1 ? '' : String(mag)) + x;
      if (!terms.length) terms.push((c < 0 ? MINUS : '') + body);
      else terms.push(`${c < 0 ? MINUS : '+'} ${body}`);
    });
    return terms.length ? terms.join(' ') : '0';
  }

  function directDft(a) {
    return a.map((_, k) => a.reduce((acc, v, j) => add(acc, mul(v, root(N, j * k))), [0, 0]));
  }

  /** 迭代 FFT 的每一步（純函式）。input：最多 8 個整數係數。 */
  function butterflyFrames(input) {
    const coef = input.slice(0, N);
    while (coef.length < N) coef.push(0);
    const a = coef.map((v) => [v, 0]);
    const F = [];
    const grid = Array.from({ length: N }, () => [null, null, null, null]);
    const natural = coef.map((_, j) => `a${sub(j)}`);
    const reversed = coef.map((_, r) => `a${sub(bitrev(r, LEVELS))}`);
    const head0 = ['原本的係數', '第 1 層', '第 2 層', '第 3 層（答案）'];
    const head1 = ['位元反轉後', '第 1 層', '第 2 層', '第 3 層（答案）'];
    const nodeStates = () => {
      const st = {};
      for (let c = 0; c < 4; c++) for (let r = 0; r < N; r++) if (grid[r][c] != null) st[`${c},${r}`] = 'done';
      return st;
    };
    const snap = (o) => F.push({ grid: grid.map((row) => row.slice()), labels0: o.labels0 || reversed, colLabels: o.colLabels || head1, node: nodeStates(), ...o });

    coef.forEach((v, r) => { grid[r][0] = cx([v, 0]); });
    snap({
      line: 1, labels0: natural, colLabels: head0, node: {},
      msg: `我們要算出多項式 A(x) = ${polyText(coef)} 在 8 個 8 次單位根 ω₈⁰、ω₈¹、…、ω₈⁷ 上的值。左邊這一欄是 8 個係數，照原本的順序 a₀ 到 a₇ 由上往下排好。`,
    });

    const A = [];
    const swapped = {};
    for (let r = 0; r < N; r++) {
      const src = bitrev(r, LEVELS);
      A.push(a[src].slice());
      grid[r][0] = cx(a[src]);
      if (src !== r) swapped[`${r},0`] = 'swap';
    }
    const swapNodes = {};
    for (let r = 0; r < N; r++) swapNodes[`0,${r}`] = swapped[`${r},0`] || 'done';
    snap({
      line: 3, states: swapped, node: swapNodes,
      msg: `第一步，把係數依照「索引的位元反轉」重新排列。位置 1 的二進位是 001，反過來讀是 100，也就是 4，所以位置 1 改放 a₄ = ${cx(a[4])}；位置 3（011）和位置 6（110）也互相交換。0、2、5、7 反過來還是自己，留在原地。排好之後，每次要合併的兩個值都剛好在同一段裡。`,
    });

    let butterflies = 0;
    for (let s = 1; s <= LEVELS; s++) {
      const m = 1 << s, h = m / 2;
      snap({
        line: 6,
        msg: h === 1
          ? '第 1 層：只有一個係數的多項式，在任何點的值都是那個係數本身，所以每個位置一開始就是一個「長度 1 的 DFT」。現在把相鄰的兩個合併成長度 2 的 DFT，這一層的旋轉因子只有 ω₂⁰ = 1。'
          : `第 ${s} 層：每 ${m} 個相鄰的位置組成一段，把兩個長度 ${h} 的小 DFT 合併成一個長度 ${m} 的 DFT。這一層的旋轉因子是 ω${sub(m)} ≈ ${cx(root(m, 1))} 的 0 次到 ${h - 1} 次方。`,
      });
      for (let k = 0; k < N; k += m) {
        for (let j = 0; j < h; j++) {
          const top = k + j, bot = top + h;
          const w = root(m, j);
          const u = A[top], v = A[bot];
          const t = mul(w, v);
          A[top] = add(u, t);
          A[bot] = minus(u, t);
          grid[top][s] = cx(A[top]);
          grid[bot][s] = cx(A[bot]);
          butterflies++;
          const edge = {};
          [[top, top], [bot, top], [top, bot], [bot, bot]].forEach(([x, y]) => { edge[EDGE_AT[`${s}:${x}:${y}`]] = 'active'; });
          const node = nodeStates();
          node[`${s - 1},${top}`] = 'compare';
          node[`${s - 1},${bot}`] = 'compare';
          node[`${s},${top}`] = 'current';
          node[`${s},${bot}`] = 'current';
          const states = {};
          states[`${top},${s - 1}`] = 'compare';
          states[`${bot},${s - 1}`] = 'compare';
          states[`${top},${s}`] = 'changed';
          states[`${bot},${s}`] = 'changed';
          const wBase = `ω${sub(m)}${sup(j)}`;
          const alias = m !== N ? `（和 ω₈${sup((j * N) / m)} 是同一個數）` : '';
          const tText = j === 0
            ? `旋轉因子 w 是 ${wBase} = 1${alias}，所以 t 就是下面的值 ${cx(v)} 本身。`
            : `旋轉因子 w 是 ${wBase} ${eq(w)} ${cx(w)}${alias}，先算 t = w × 下面的值 = ${pz(w)} × ${pz(v)} ${eq(t)} ${cx(t)}。`;
          snap({
            line: 13, node, edge, states, bf: { s, top, bot, label: `×ω${sub(m)}${sup(j)}` },
            msg: `第 ${s} 層的第 ${butterflies - (s - 1) * 4} 隻蝴蝶連接位置 ${top} 和 ${bot}，上面的值 u = ${cx(u)}，下面的值是 ${cx(v)}。${tText}上面變成 u + t ${eq(A[top])} ${cx(A[top])}，下面變成 u − t ${eq(A[bot])} ${cx(A[bot])}。`,
          });
        }
      }
      snap({
        line: 14,
        msg: s < LEVELS
          ? `第 ${s} 層完成了。現在每 ${m} 個相鄰的位置，裝的都是一段長度 ${m} 的 DFT 結果。下一層會再把相鄰的兩段合併起來。`
          : '第 3 層也完成了。整個長度 8 的 DFT 已經算好，而且算的過程中，所有值都待在原本的 8 個位置裡，不需要額外的陣列。',
      });
    }

    const direct = directDft(a);
    const err = Math.max(...direct.map((z, k) => Math.hypot(z[0] - A[k][0], z[1] - A[k][1])));
    const list = A.map((z, k) => `A(ω₈${sup(k)}) = ${cx(z)}`).join('、');
    snap({
      line: 15,
      msg: `完成了！最右邊這一欄由上往下依序是 ${list}。用最直接、需要 8 × 8 = 64 次乘法的公式重新算一次，結果${err < 1e-9 ? '一致（差距小於十億分之一）' : `只差大約 ${err.toExponential(1)}`}。蝴蝶網路只用了 3 層、每層 4 隻蝴蝶，總共 12 次蝴蝶運算；n 越大，省下來的力氣就越驚人。`,
    });
    return F;
  }

  function butterflyRenderer(holder) {
    const svg = V.svg('svg', { viewBox: '0 0 556 318', role: 'img', 'aria-label': '八個輸入、三層蝴蝶運算的 FFT 網路' });
    svg.setAttribute('style', 'display:block;width:100%;height:auto;max-width:640px;margin:0 auto');
    holder.replaceChildren(svg);
    const heads = ['輸入', '第 1 層', '第 2 層', '第 3 層'];
    heads.forEach((h, c) => {
      const t = V.svg('text', { x: BX[c], y: 14, 'font-size': 12, 'text-anchor': 'middle', 'dominant-baseline': 'central' }, svg);
      t.setAttribute('style', MUTED);
      t.textContent = h;
    });
    const edges = BF_EDGES.map((e) => V.svg('line', { x1: BX[e.s - 1], y1: BY(e.from), x2: BX[e.s], y2: BY(e.to) }, svg));
    const label = V.svg('text', { 'font-size': 12, 'text-anchor': 'middle', 'dominant-baseline': 'central' }, svg);
    label.setAttribute('style', `${INK};font-weight:700;paint-order:stroke;stroke:var(--surface, #fff);stroke-width:5px;stroke-linejoin:round`);
    const nodes = [];
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < N; r++) {
        const circle = V.svg('circle', { cx: BX[c], cy: BY(r), r: 13 }, svg);
        const t = V.svg('text', { x: BX[c], y: BY(r), 'font-size': 13, 'text-anchor': 'middle', 'dominant-baseline': 'central' }, svg);
        t.setAttribute('style', INK);
        nodes.push({ c, r, circle, t });
      }
    }
    return (f) => {
      svg.append(label);
      edges.forEach((ln, k) => {
        const st = f.edge && f.edge[k];
        ln.setAttribute('style', st
          ? `stroke:${COLOR[st] || COLOR.active};stroke-width:3.5`
          : 'stroke:var(--line-strong, #d9d6cd);stroke-width:1.4');
        if (st) svg.insertBefore(ln, label);
      });
      nodes.forEach(({ c, r, circle, t }) => {
        const st = f.node && f.node[`${c},${r}`];
        circle.setAttribute('style', st
          ? `fill:${COLOR[st]};stroke:${COLOR[st]};stroke-width:2`
          : 'fill:var(--surface, #fff);stroke:var(--line-strong, #d9d6cd);stroke-width:2');
        t.textContent = c === 0 ? f.labels0[r] : c === 3 ? `y${sub(r)}` : '';
      });
      if (f.bf) {
        label.setAttribute('x', (BX[f.bf.s - 1] + BX[f.bf.s]) / 2);
        label.setAttribute('y', (BY(f.bf.top) + BY(f.bf.bot)) / 2);
        label.textContent = f.bf.label;
      } else {
        label.textContent = '';
      }
      // 節點畫在連線上面
      nodes.forEach(({ circle, t }) => { svg.append(circle, t); });
    };
  }

  const DEFAULT = [1, 2, 3, 4, 0, 0, 0, 0];

  function setupButterfly(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    bottom.style.marginTop = '0.8rem';
    stage.replaceChildren(top, bottom);
    V.legend(fig, [
      ['compare', '這一次蝴蝶的兩個輸入'],
      ['current', '這一次算出來的兩個輸出'],
      ['done', '已經算好的值'],
      ['swap', '位元反轉時換了位置'],
      ['changed', '表格裡剛剛更新的值'],
    ]);
    const drawNet = butterflyRenderer(top);
    const drawTable = V.matrix(bottom, {
      rowLabels: V.span(0, N - 1).map(String),
      corner: '位置',
      caption: '每一層算完之後，8 個位置上的值',
    });
    const player = new V.Player(fig, (f) => { drawNet(f); drawTable(f); });

    const input = V.el('input');
    input.type = 'text';
    input.size = 22;
    input.setAttribute('aria-label', '自訂係數，用逗號分開，最多 8 個整數');
    const run = (coef) => {
      input.value = coef.join(', ');
      player.load(butterflyFrames(coef));
    };
    const apply = () => {
      const vals = input.value.split(/[\s,，、]+/).filter(Boolean).map(Number)
        .filter((x) => Number.isInteger(x) && Math.abs(x) <= 99).slice(0, N);
      if (vals.length) run(vals);
    };
    input.addEventListener('change', apply);
    player.extra.append(
      V.field('係數 a₀…a₇', input),
      V.button('套用', apply),
      V.button('換一組隨機係數', () => run(Array.from({ length: N }, () => V.rand(-3, 6)))),
      V.button('只有 a₀ = 1', () => run([1, 0, 0, 0, 0, 0, 0, 0])),
      V.button('全部都是 1', () => run([1, 1, 1, 1, 1, 1, 1, 1])),
      V.button('回到 1 + 2x + 3x² + 4x³', () => run(DEFAULT)),
    );
    run(DEFAULT);
  }

  V.register('ch30-roots-of-unity', setupRoots, () => [
    [2, 4, 5, 7, 8, 12, 16].map((n) => ({ msg: describeRoots(n, Math.min(3, n - 1), true) }))
      .concat([4, 8, 16].map((n) => ({ msg: describeRoots(n, 0, false) })))
      .concat([{ msg: `ω₈¹ 在 (${num(rootPoint(8, 1, RR).x)}, ${num(rootPoint(8, 1, RR).y)})` }]),
  ]);
  V.register('ch30-butterfly', setupButterfly, () => [
    butterflyFrames(DEFAULT),
    butterflyFrames([1, 0, 0, 0, 0, 0, 0, 0]),
    butterflyFrames([1, 1, 1, 1, 1, 1, 1, 1]),
    butterflyFrames([-3, 5, 0, 2, -1, 4, 7, -6]),
    butterflyFrames([2]),
  ]);
})();
