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
  /** 英文序數：1st、2nd、3rd、4th…（只用在 1 到 8） */
  const ordEn = (k) => `${k}${k === 1 ? 'st' : k === 2 ? 'nd' : k === 3 ? 'rd' : 'th'}`;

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
    let s = V.L(`n = ${n}：這 ${n} 個點把單位圓平均分成 ${n} 等份，相鄰兩點的角度差 ${num(360 / n)}°，主根 ${w} ≈ ${cx(root(n, 1))}。`,
      `n = ${n}: these ${n} points split the unit circle into ${n} equal slices, so neighboring points are ${num(360 / n)}° apart, and the principal root is ${w} ≈ ${cx(root(n, 1))}.`,
      `n = ${n}：この ${n} 個の点は単位円を ${n} 等分していて、隣り合う 2 点の角度の差は ${num(360 / n)}°、原始 ${n} 乗根は ${w} ≈ ${cx(root(n, 1))} です。`);
    if (k === 0) {
      s += V.L(`你選的是 ${w}⁰，它就是 1 本身，不管乘幾次都還是 1。`,
        ` You picked ${w}⁰, which is just 1 itself; no matter how many times you multiply it, it stays 1.`,
        `選んだのは ${w}⁰ で、これは 1 そのものです。何回掛けても 1 のままです。`);
    } else {
      s += V.L(`你選的是 ${w}${sup(k)} ≈ ${cx(root(n, k))}，位在 ${num((360 * k) / n)}° 的地方；把它連乘 ${n} 次，角度會轉滿 ${k} 整圈，回到 1。`,
        ` You picked ${w}${sup(k)} ≈ ${cx(root(n, k))}, which sits at ${num((360 * k) / n)}°. Raise it to the power ${n}, and the angle sweeps through ${k === 1 ? 'one full turn' : `${k} full turns`}, landing back on 1.`,
        `選んだのは ${w}${sup(k)} ≈ ${cx(root(n, k))} で、${num((360 * k) / n)}° の位置にあります。これを ${n} 乗すると、角度はちょうど ${k} 周回って 1 に戻ります。`);
    }
    if (n % 2 === 0) {
      const opp = (k + half) % n;
      s += V.L(`它正對面的 ${w}${sup(opp)} ≈ ${cx(root(n, opp))}，剛好是它的相反數，因為多轉了半圈 180°。`,
        ` Directly opposite it is ${w}${sup(opp)} ≈ ${cx(root(n, opp))}, which is exactly its negative, because it has turned an extra half circle (180°).`,
        `その真向かいにある ${w}${sup(opp)} ≈ ${cx(root(n, opp))} は、ちょうど符号を反転した数です。半周（180°）余分に回っているからです。`);
    }
    if (!squares) {
      s += V.L('勾選「顯示每個根的平方」，看看平方之後這些點會跑到哪裡。',
        ' Check "Show each root squared" to see where these points go once they are squared.',
        '「各根の 2 乗を表示」にチェックを入れて、2 乗するとこれらの点がどこへ移るか見てみましょう。');
      return s;
    }
    const sq = (2 * k) % n;
    if (n % 2 === 0) {
      const opp = (k + half) % n;
      s += V.L(`平方會讓角度加倍，所以 ${w}${sup(k)} 的平方是 ${w}${sup(sq)}。全部 ${n} 個根平方之後，只剩下內圈的 ${half} 個不同的值，`,
        ` Squaring doubles the angle, so ${w}${sup(k)} squared is ${w}${sup(sq)}. Once all ${n} roots are squared, the inner circle holds only ${half} distinct value${half === 1 ? '' : 's'}:`,
        `2 乗すると角度が 2 倍になるので、${w}${sup(k)} の 2 乗は ${w}${sup(sq)} です。${n} 個の根をすべて 2 乗すると、内側の円には異なる値が ${half} 個しか残りません。`);
      s += V.L(`它們正好是 ${half} 次單位根，而且每一個都被兩個根撞到：${w}${sup(k)} 和 ${w}${sup(opp)} 平方後都落在 ${w}${sup(sq)} = ω${sub(half)}${sup(k % half)}。`,
        ` ${half === 1 ? 'the number 1, the only 1st root of unity' : `exactly the ${ordEn(half)} roots of unity`}, and each one is hit by two of the original roots. For instance, ${w}${sup(k)} and ${w}${sup(opp)} both land on ${w}${sup(sq)} = ω${sub(half)}${sup(k % half)} when squared.`,
        `それらはちょうど 1 の ${half} 乗根で、どの値にも二つの根が重なります。${w}${sup(k)} と ${w}${sup(opp)} は、2 乗するとどちらも ${w}${sup(sq)} = ω${sub(half)}${sup(k % half)} に落ちます。`);
      s += V.L(`這就是折半引理，也是 FFT 能把 ${n} 個點的問題切成兩個 ${half} 個點的問題的原因。`,
        ` This is the halving lemma, and it is the reason the FFT can split a problem on ${n} points into two problems on ${half} point${half === 1 ? '' : 's'}.`,
        `これが折半補題（halving lemma）で、FFT が ${n} 点の問題を ${half} 点の問題二つに分けられる理由です。`);
    } else {
      s += V.L(`${w}${sup(k)} 的平方是 ${w}${sup(sq)}。不過 n 是奇數時，平方只是把這 ${n} 個根重新排列一次，內圈還是 ${n} 個點，沒有兩兩合併，問題並沒有變小。這就是 FFT 喜歡讓 n 是 2 的次方的原因。`,
        ` ${w}${sup(k)} squared is ${w}${sup(sq)}. But when n is odd, squaring only shuffles these ${n} roots into a new order: the inner circle still has ${n} points, nothing pairs up, and the problem gets no smaller. That is why the FFT likes n to be a power of 2.`,
        `${w}${sup(k)} の 2 乗は ${w}${sup(sq)} です。ただし n が奇数のときは、2 乗しても ${n} 個の根の並び順が変わるだけで、内側の円にはやはり ${n} 個の点が残り、二つずつまとまることはなく、問題は小さくなりません。FFT が n を 2 のべき乗にしたがるのはこのためです。`);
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
    const svg = V.svg('svg', { viewBox: '0 0 380 380', role: 'img', 'aria-label': V.L('單位圓上平均分布的 n 次單位根', 'The n-th roots of unity, evenly spaced around the unit circle', '単位円上に等間隔に並ぶ 1 の n 乗根') });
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
    const nInput = range(2, 16, state.n, V.L('單位根的個數 n', 'Number of roots n', '根の個数 n'));
    const nOut = V.el('output', null, '');
    const kInput = range(0, state.n - 1, state.k, V.L('選一個根的編號 k', 'Index k of the chosen root', '選ぶ根の番号 k'));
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
      text(RC + RR + 44, RC + 14, V.L('實部', 'real', '実部'), MUTED, 11, 'end');
      text(RC + 8, RC - RR - 38, V.L('虛部', 'imaginary', '虚部'), MUTED, 11, 'start');
      const ring = V.svg('circle', { cx: RC, cy: RC, r: RR }, svg);
      ring.setAttribute('style', 'fill:none;stroke:var(--line-strong, #d9d6cd);stroke-width:2');
      text(10, 16, `n = ${n}`, INK, 14, 'start');
      text(10, 36, V.L(`圖上的 ωᵏ 是 ω${sub(n)}ᵏ 的簡寫`, `ωᵏ in the picture is short for ω${sub(n)}ᵏ`, `図の ωᵏ は ω${sub(n)}ᵏ の略です`), MUTED, 11, 'start');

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
      V.field(V.L('根的個數', 'Number of roots', '根の個数'), nInput), nOut,
      V.field(V.L('選一個根', 'Pick a root', '根を選ぶ'), kInput), kOut,
      V.field(V.L('顯示每個根的平方', 'Show each root squared', '各根の 2 乗を表示'), sq),
      V.button(V.L('n = 8 的平方', 'Squares for n = 8', 'n = 8 の 2 乗'), () => { Object.assign(state, { n: 8, k: 3, squares: true }); sync(); }),
      V.button(V.L('奇數的例子：n = 7', 'An odd example: n = 7', '奇数の例：n = 7'), () => { Object.assign(state, { n: 7, k: 2, squares: true }); sync(); }),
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
    const head0 = [V.L('原本的係數', 'Original coefficients', 'もとの係数'), V.L('第 1 層', 'Level 1', '第 1 段'), V.L('第 2 層', 'Level 2', '第 2 段'), V.L('第 3 層（答案）', 'Level 3 (answer)', '第 3 段（答え）')];
    const head1 = [V.L('位元反轉後', 'After bit reversal', 'ビット反転後'), V.L('第 1 層', 'Level 1', '第 1 段'), V.L('第 2 層', 'Level 2', '第 2 段'), V.L('第 3 層（答案）', 'Level 3 (answer)', '第 3 段（答え）')];
    const nodeStates = () => {
      const st = {};
      for (let c = 0; c < 4; c++) for (let r = 0; r < N; r++) if (grid[r][c] != null) st[`${c},${r}`] = 'done';
      return st;
    };
    const snap = (o) => F.push({ grid: grid.map((row) => row.slice()), labels0: o.labels0 || reversed, colLabels: o.colLabels || head1, node: nodeStates(), ...o });

    coef.forEach((v, r) => { grid[r][0] = cx([v, 0]); });
    snap({
      line: 1, labels0: natural, colLabels: head0, node: {},
      msg: V.L(`我們要算出多項式 A(x) = ${polyText(coef)} 在 8 個 8 次單位根 ω₈⁰、ω₈¹、…、ω₈⁷ 上的值。左邊這一欄是 8 個係數，照原本的順序 a₀ 到 a₇ 由上往下排好。`,
        `We want the values of the polynomial A(x) = ${polyText(coef)} at the eight 8th roots of unity ω₈⁰, ω₈¹, …, ω₈⁷. The left column holds the 8 coefficients, listed top to bottom in their original order, a₀ through a₇.`,
        `多項式 A(x) = ${polyText(coef)} の、8 個の 1 の 8 乗根 ω₈⁰、ω₈¹、…、ω₈⁷ での値を求めます。左の列には 8 個の係数が、もとの順番どおり a₀ から a₇ まで上から下へ並んでいます。`),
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
      msg: V.L(`第一步，把係數依照「索引的位元反轉」重新排列。位置 1 的二進位是 001，反過來讀是 100，也就是 4，所以位置 1 改放 a₄ = ${cx(a[4])}；位置 3（011）和位置 6（110）也互相交換。0、2、5、7 反過來還是自己，留在原地。排好之後，每次要合併的兩個值都剛好在同一段裡。`,
        `First, rearrange the coefficients by reversing the bits of each index. Position 1 is 001 in binary; read backward, that is 100, which is 4, so position 1 now holds a₄ = ${cx(a[4])}. Positions 3 (011) and 6 (110) also trade places. Positions 0, 2, 5 and 7 read the same backward, so they stay put. Once everything is rearranged, the two values we need to combine each time always sit inside the same block.`,
        `まず、係数を「添字のビット反転」の順に並べ替えます。位置 1 は 2 進数で 001、逆から読むと 100、つまり 4 なので、位置 1 には a₄ = ${cx(a[4])} が入ります。位置 3（011）と位置 6（110）も入れ替わります。0、2、5、7 は逆から読んでも同じなので、その場に残ります。並べ終わると、毎回まとめる二つの値がちょうど同じブロックの中に入ります。`),
    });

    let butterflies = 0;
    for (let s = 1; s <= LEVELS; s++) {
      const m = 1 << s, h = m / 2;
      snap({
        line: 6,
        msg: h === 1
          ? V.L('第 1 層：只有一個係數的多項式，在任何點的值都是那個係數本身，所以每個位置一開始就是一個「長度 1 的 DFT」。現在把相鄰的兩個合併成長度 2 的 DFT，這一層的旋轉因子只有 ω₂⁰ = 1。',
            'Level 1: a polynomial with just one coefficient takes that coefficient as its value at every point, so each position already starts out as a "DFT of length 1." Now we merge neighbors in pairs into DFTs of length 2. The only twiddle factor on this level is ω₂⁰ = 1.',
            '第 1 段：係数が一つだけの多項式は、どの点での値もその係数そのものなので、各位置ははじめから「長さ 1 の DFT」になっています。ここでは隣り合う二つをまとめて長さ 2 の DFT にします。この段の回転因子は ω₂⁰ = 1 だけです。')
          : V.L(`第 ${s} 層：每 ${m} 個相鄰的位置組成一段，把兩個長度 ${h} 的小 DFT 合併成一個長度 ${m} 的 DFT。這一層的旋轉因子是 ω${sub(m)} ≈ ${cx(root(m, 1))} 的 0 次到 ${h - 1} 次方。`,
            `Level ${s}: every ${m} neighboring positions form a block, and we merge two small DFTs of length ${h} into one DFT of length ${m}. The twiddle factors on this level are ω${sub(m)} ≈ ${cx(root(m, 1))} raised to the powers 0 through ${h - 1}.`,
            `第 ${s} 段：隣り合う ${m} 個の位置で一つのブロックを作り、長さ ${h} の小さな DFT 二つを長さ ${m} の DFT 一つにまとめます。この段の回転因子は ω${sub(m)} ≈ ${cx(root(m, 1))} の 0 乗から ${h - 1} 乗までです。`),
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
          const alias = m !== N
            ? V.L(`（和 ω₈${sup((j * N) / m)} 是同一個數）`, ` (the same number as ω₈${sup((j * N) / m)})`, `（ω₈${sup((j * N) / m)} と同じ数）`)
            : '';
          const tText = j === 0
            ? V.L(`旋轉因子 w 是 ${wBase} = 1${alias}，所以 t 就是下面的值 ${cx(v)} 本身。`,
              `The twiddle factor w is ${wBase} = 1${alias}, so t is simply the bottom value ${cx(v)}.`,
              `回転因子 w は ${wBase} = 1${alias || ' '}なので、t は下の値 ${cx(v)} そのものです。`)
            : V.L(`旋轉因子 w 是 ${wBase} ${eq(w)} ${cx(w)}${alias}，先算 t = w × 下面的值 = ${pz(w)} × ${pz(v)} ${eq(t)} ${cx(t)}。`,
              `The twiddle factor w is ${wBase} ${eq(w)} ${cx(w)}${alias}. First compute t = w × bottom value = ${pz(w)} × ${pz(v)} ${eq(t)} ${cx(t)}.`,
              `回転因子 w は ${wBase} ${eq(w)} ${cx(w)}${alias || ' '}です。まず t = w × 下の値 = ${pz(w)} × ${pz(v)} ${eq(t)} ${cx(t)} を計算します。`);
          snap({
            line: 13, node, edge, states, bf: { s, top, bot, label: `×ω${sub(m)}${sup(j)}` },
            msg: V.L(`第 ${s} 層的第 ${butterflies - (s - 1) * 4} 隻蝴蝶連接位置 ${top} 和 ${bot}，上面的值 u = ${cx(u)}，下面的值是 ${cx(v)}。${tText}上面變成 u + t ${eq(A[top])} ${cx(A[top])}，下面變成 u − t ${eq(A[bot])} ${cx(A[bot])}。`,
              `Butterfly ${butterflies - (s - 1) * 4} on level ${s} connects positions ${top} and ${bot}. The top value is u = ${cx(u)} and the bottom value is ${cx(v)}. ${tText} The top becomes u + t ${eq(A[top])} ${cx(A[top])}, and the bottom becomes u − t ${eq(A[bot])} ${cx(A[bot])}.`,
              `第 ${s} 段の ${butterflies - (s - 1) * 4} 番目のバタフライは位置 ${top} と ${bot} を結びます。上の値は u = ${cx(u)}、下の値は ${cx(v)} です。${tText}上は u + t ${eq(A[top])} ${cx(A[top])}、下は u − t ${eq(A[bot])} ${cx(A[bot])} になります。`),
          });
        }
      }
      snap({
        line: 14,
        msg: s < LEVELS
          ? V.L(`第 ${s} 層完成了。現在每 ${m} 個相鄰的位置，裝的都是一段長度 ${m} 的 DFT 結果。下一層會再把相鄰的兩段合併起來。`,
            `Level ${s} is done. Every block of ${m} neighboring positions now holds the result of a DFT of length ${m}. The next level will merge neighboring blocks in pairs.`,
            `第 ${s} 段が終わりました。いまは隣り合う ${m} 個の位置ごとに、長さ ${m} の DFT の結果が入っています。次の段では、隣り合う二つのブロックをさらにまとめます。`)
          : V.L('第 3 層也完成了。整個長度 8 的 DFT 已經算好，而且算的過程中，所有值都待在原本的 8 個位置裡，不需要額外的陣列。',
            'Level 3 is done too. The whole DFT of length 8 is finished, and throughout the computation every value stayed in the original 8 positions, so no extra array was needed.',
            '第 3 段も終わりました。長さ 8 の DFT 全体が計算できました。しかも計算の間、すべての値はもとの 8 個の位置にとどまっていて、追加の配列は必要ありませんでした。'),
      });
    }

    const direct = directDft(a);
    const err = Math.max(...direct.map((z, k) => Math.hypot(z[0] - A[k][0], z[1] - A[k][1])));
    const list = A.map((z, k) => `A(ω₈${sup(k)}) = ${cx(z)}`).join(V.L('、', ', ', '、'));
    snap({
      line: 15,
      msg: V.L(`完成了！最右邊這一欄由上往下依序是 ${list}。用最直接、需要 8 × 8 = 64 次乘法的公式重新算一次，結果${err < 1e-9 ? '一致（差距小於十億分之一）' : `只差大約 ${err.toExponential(1)}`}。蝴蝶網路只用了 3 層、每層 4 隻蝴蝶，總共 12 次蝴蝶運算；n 越大，省下來的力氣就越驚人。`,
        `Done! From top to bottom, the rightmost column reads ${list}. Recomputing with the most direct formula, which needs 8 × 8 = 64 multiplications, ${err < 1e-9 ? 'gives the same results (they differ by less than one billionth)' : `gives results that differ by only about ${err.toExponential(1)}`}. The butterfly network used just 3 levels of 4 butterflies each, 12 butterfly operations in all; the larger n gets, the more dramatic the savings.`,
        `完成です！いちばん右の列は上から順に ${list} です。いちばん素朴な、8 × 8 = 64 回の掛け算が必要な公式で計算し直すと、${err < 1e-9 ? '結果は一致します（差は 10 億分の 1 未満）' : `差はおよそ ${err.toExponential(1)} だけです`}。バタフライ網は 3 段、各段 4 個のバタフライ、合計 12 回のバタフライ演算しか使っていません。n が大きくなるほど、節約できる手間は驚くほど大きくなります。`),
    });
    return F;
  }

  function butterflyRenderer(holder) {
    const svg = V.svg('svg', { viewBox: '0 0 556 318', role: 'img', 'aria-label': V.L('八個輸入、三層蝴蝶運算的 FFT 網路', 'FFT network with eight inputs and three levels of butterflies', '入力 8 個、バタフライ 3 段の FFT ネットワーク') });
    svg.setAttribute('style', 'display:block;width:100%;height:auto;max-width:640px;margin:0 auto');
    holder.replaceChildren(svg);
    const heads = [V.L('輸入', 'Input', '入力'), V.L('第 1 層', 'Level 1', '第 1 段'), V.L('第 2 層', 'Level 2', '第 2 段'), V.L('第 3 層', 'Level 3', '第 3 段')];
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
      ['compare', V.L('這一次蝴蝶的兩個輸入', 'The two inputs of this butterfly', 'このバタフライの二つの入力')],
      ['current', V.L('這一次算出來的兩個輸出', 'The two outputs just computed', '今回計算した二つの出力')],
      ['done', V.L('已經算好的值', 'Values already computed', '計算済みの値')],
      ['swap', V.L('位元反轉時換了位置', 'Moved during bit reversal', 'ビット反転で位置が変わった')],
      ['changed', V.L('表格裡剛剛更新的值', 'Value just updated in the table', '表で更新したばかりの値')],
    ]);
    const drawNet = butterflyRenderer(top);
    const drawTable = V.matrix(bottom, {
      rowLabels: V.span(0, N - 1).map(String),
      corner: V.L('位置', 'Position', '位置'),
      caption: V.L('每一層算完之後，8 個位置上的值', 'The values in the 8 positions after each level', '各段を計算し終えた後の、8 個の位置の値'),
    });
    const player = new V.Player(fig, (f) => { drawNet(f); drawTable(f); });

    const input = V.el('input');
    input.type = 'text';
    input.size = 22;
    input.setAttribute('aria-label', V.L('自訂係數，用逗號分開，最多 8 個整數', 'Your own coefficients, separated by commas, up to 8 integers', '自分で決める係数（カンマ区切り、整数 8 個まで）'));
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
      V.field(V.L('係數 a₀…a₇', 'Coefficients a₀…a₇', '係数 a₀…a₇'), input),
      V.button(V.L('套用', 'Apply', '適用'), apply),
      V.button(V.L('換一組隨機係數', 'Random coefficients', 'ランダムな係数'), () => run(Array.from({ length: N }, () => V.rand(-3, 6)))),
      V.button(V.L('只有 a₀ = 1', 'Only a₀ = 1', 'a₀ = 1 だけ'), () => run([1, 0, 0, 0, 0, 0, 0, 0])),
      V.button(V.L('全部都是 1', 'All 1s', 'すべて 1'), () => run([1, 1, 1, 1, 1, 1, 1, 1])),
      V.button(V.L('回到 1 + 2x + 3x² + 4x³', 'Back to 1 + 2x + 3x² + 4x³', '1 + 2x + 3x² + 4x³ に戻す'), () => run(DEFAULT)),
    );
    run(DEFAULT);
  }

  V.register('ch30-roots-of-unity', setupRoots, () => [
    [2, 4, 5, 7, 8, 12, 16].map((n) => ({ msg: describeRoots(n, Math.min(3, n - 1), true) }))
      .concat([4, 8, 16].map((n) => ({ msg: describeRoots(n, 0, false) })))
      .concat([{ msg: V.L(`ω₈¹ 在 (${num(rootPoint(8, 1, RR).x)}, ${num(rootPoint(8, 1, RR).y)})`,
        `ω₈¹ is at (${num(rootPoint(8, 1, RR).x)}, ${num(rootPoint(8, 1, RR).y)})`,
        `ω₈¹ は (${num(rootPoint(8, 1, RR).x)}, ${num(rootPoint(8, 1, RR).y)}) にあります`) }]),
  ]);
  V.register('ch30-butterfly', setupButterfly, () => [
    butterflyFrames(DEFAULT),
    butterflyFrames([1, 0, 0, 0, 0, 0, 0, 0]),
    butterflyFrames([1, 1, 1, 1, 1, 1, 1, 1]),
    butterflyFrames([-3, 5, 0, 2, -1, 4, 7, -6]),
    butterflyFrames([2]),
  ]);
})();
