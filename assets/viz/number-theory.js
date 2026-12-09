/*
 * 第 31 章 數論演算法：互動圖解
 *   ch31-euclid   輾轉相除法與擴充版：一列一列的表格＋「長方形切正方形」的圖
 *   ch31-modpow   反覆平方求冪：把指數寫成二進位，一位一位讀
 *   ch31-rsa      小小的 RSA 遊樂場：自己選 p、q、e，加密再解密
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                         */
  /* ------------------------------------------------------------------ */
  const gcd = (a, b) => { while (b) { const t = a % b; a = b; b = t; } return a; };
  const mod = (a, n) => ((a % n) + n) % n;
  const neg = (x) => (x < 0 ? '−' + -x : String(x));            // 負號用 U+2212
  const paren = (x) => (x < 0 ? '(' + neg(x) + ')' : String(x));
  const clampInt = (text, lo, hi, fallback) => {
    const v = parseInt(text, 10);
    if (Number.isNaN(v)) return fallback;
    return Math.max(lo, Math.min(hi, v));
  };
  const numberInput = (value, min, max) => {
    const input = V.el('input');
    input.type = 'number';
    input.min = String(min);
    input.max = String(max);
    input.value = String(value);
    return input;
  };
  const select = (options, value) => {
    const s = V.el('select');
    options.forEach(([v, label]) => { const o = V.el('option', null, label); o.value = String(v); s.append(o); });
    s.value = String(value);
    return s;
  };
  // SVG 的顏色一律用 CSS 變數（附上備用色），深淺色主題都能自動配合。
  const C = {
    bar: 'var(--c-bar, #dfe5f0)', compare: 'var(--c-compare, #ffd65c)', found: 'var(--c-found, #2ec4b6)',
    visited: 'var(--c-visited, #d8e8ff)', frontier: 'var(--c-frontier, #fff1c2)', ink: 'var(--ink, #1d2233)',
    muted: 'var(--muted, #6b7285)',
  };

  /* ------------------------------------------------------------------ */
  /* 1. 輾轉相除法（擴充版）                                              */
  /* ------------------------------------------------------------------ */
  // 把 a × b 的長方形，依照輾轉相除法一輪一輪切下正方形。step 是第幾次除法（從 0 開始）。
  function tilesFor(a, b) {
    const tiles = [];
    let x = 0, y = 0, w = a, h = b, step = 0;
    while (w > 0 && h > 0) {
      if (w >= h) {
        const q = Math.floor(w / h);
        for (let k = 0; k < q; k++) tiles.push({ x: x + k * h, y, s: h, step });
        x += q * h;
        w -= q * h;
      } else {
        const q = Math.floor(h / w);
        for (let k = 0; k < q; k++) tiles.push({ x, y: y + k * w, s: w, step });
        y += q * w;
        h -= q * w;
      }
      step++;
    }
    return tiles;
  }

  // 程式碼行號（頁面上的 Python）：1 def extended_gcd、2 if b == 0、3 return a, 1, 0、4 q, r = 除法、5 遞迴、6 往回代
  function euclidFrames(x0, y0) {
    const swapped = x0 < y0;
    const a0 = Math.max(x0, y0), b0 = Math.min(x0, y0);
    const rows = [];
    for (let a = a0, b = b0; ;) {
      if (b === 0) { rows.push({ a, b, q: null, r: null }); break; }
      const q = Math.floor(a / b), r = a % b;
      rows.push({ a, b, q, r });
      a = b;
      b = r;
    }
    const last = rows.length - 1, steps = last, d = rows[last].a;
    const tiles = tilesFor(a0, b0);
    const xs = rows.map(() => null), ys = rows.map(() => null);
    const F = [];
    let rowsShown = 1, divDone = 0, shown = 0;
    const snap = (o) => {
      const grid = [];
      for (let k = 0; k < rowsShown; k++) {
        const r = rows[k], done = k < divDone;
        grid.push([r.a, r.b, done ? (r.q == null ? '—' : r.q) : null, done ? (r.r == null ? '—' : r.r) : null,
          xs[k] == null ? null : neg(xs[k]), ys[k] == null ? null : neg(ys[k])]);
      }
      F.push({
        a0, b0, tiles, shown, hi: o.hi ?? -1, lastStep: steps - 1, final: !!o.final,
        grid, rowLabels: grid.map((_, k) => `第 ${k + 1} 列`), states: o.states || {}, line: o.line, msg: o.msg,
      });
    };

    snap({
      line: 1,
      msg: `我們要求 gcd(${a0}, ${b0})，也就是同時整除 ${a0} 和 ${b0} 的最大整數。上面是一個 ${a0} × ${b0} 的長方形，下面的表格會一列一列記下每一次除法。` +
        (swapped ? `（你輸入的是 ${x0} 和 ${y0}，我們先把比較大的放在前面，答案不會變。）` : ''),
    });
    for (let k = 0; k < steps; k++) {
      const { a, b, q, r } = rows[k];
      rowsShown = k + 2;
      divDone = k + 1;
      shown = k + 1;
      const states = { [`${k},2`]: 'changed', [`${k},3`]: 'changed', [`${k + 1},0`]: 'compare', [`${k + 1},1`]: 'compare' };
      const piece = q === 1 ? `1 個邊長 ${b} 的正方形` : `${q} 個邊長 ${b} 的正方形`;
      snap({
        line: 4, hi: k, states,
        msg: r
          ? `第 ${k + 1} 次除法：${a} ÷ ${b} = ${q} 餘 ${r}，也就是 ${a} = ${q} × ${b} + ${r}。能同時整除 ${a} 和 ${b} 的數，也一定整除 ${r} = ${a} − ${q} × ${b}，反過來也一樣，所以 gcd(${a}, ${b}) = gcd(${b}, ${r})，問題變小了。圖上切下了 ${piece}，剩下 ${r} × ${b} 的長條。`
          : `第 ${k + 1} 次除法：${a} ÷ ${b} = ${q}，剛好整除，餘數是 0。圖上的 ${piece}把剩下的長條完整鋪滿，沒有留下任何空隙。下一列變成 (${b}, 0)。`,
      });
    }
    divDone = rows.length;
    xs[last] = 1;
    ys[last] = 0;
    snap({
      line: 3, hi: steps - 1, final: true,
      states: { [`${last},0`]: 'found', [`${last},4`]: 'changed', [`${last},5`]: 'changed' },
      msg: `第 ${last + 1} 列的 b 是 0，輾轉相除停下來了：gcd(${a0}, ${b0}) = ${d}。在圖上，最後那些邊長 ${d} 的正方形，就是能把整個長方形剛好鋪滿的最大正方形。這一列的等式最簡單：${d} × 1 + 0 × 0 = ${d}，所以 x = 1、y = 0。`,
    });
    for (let k = last - 1; k >= 0; k--) {
      const { a, b, q, r } = rows[k];
      const x1 = xs[k + 1], y1 = ys[k + 1];
      xs[k] = y1;
      ys[k] = x1 - q * y1;
      snap({
        line: 6, hi: steps - 1, final: true,
        states: { [`${k},4`]: 'changed', [`${k},5`]: 'changed', [`${k + 1},4`]: 'compare', [`${k + 1},5`]: 'compare' },
        msg: `回到第 ${k + 1} 列（a = ${a}、b = ${b}、q = ${q}）。下一列告訴我們 ${b} × ${paren(x1)} + ${r} × ${paren(y1)} = ${d}。把 ${r} 換成 ${a} − ${q} × ${b} 再整理，就得到 x = ${neg(xs[k])}、y = ${neg(x1)} − ${q} × ${paren(y1)} = ${neg(ys[k])}。驗算：${a} × ${paren(xs[k])} + ${b} × ${paren(ys[k])} = ${d}。`,
      });
    }
    const X = xs[0], Y = ys[0];
    let tail;
    if (d === 1 && b0 > 1) {
      tail = `因為 gcd 是 1，這個式子也告訴我們：${a0} × ${paren(X)} 除以 ${b0} 會餘 1，所以 ${a0} 在模 ${b0} 之下的乘法反元素是 ${neg(X)} mod ${b0} = ${mod(X, b0)}。`;
    } else if (d > 1) {
      tail = `因為 gcd 是 ${d} 而不是 1，${a0} 在模 ${b0} 之下沒有乘法反元素。想看反元素的話，換一組互質的數字試試看。`;
    } else {
      tail = '';
    }
    snap({
      line: 0, hi: steps - 1, final: true,
      states: { '0,4': 'found', '0,5': 'found' },
      msg: `完成了！${a0} × ${paren(X)} + ${b0} × ${paren(Y)} = ${d}。${tail}整個過程只做了 ${steps} 次除法。`,
    });
    return F;
  }

  function tilingRenderer(box) {
    const svg = V.svg('svg', { role: 'img', 'aria-label': '長方形依照輾轉相除法，一輪一輪切下最大的正方形' });
    svg.setAttribute('style', 'display:block;width:100%;height:auto;max-height:250px;margin:0 auto 0.6rem;overflow:visible');
    box.append(svg);
    return (f) => {
      const scale = Math.min(440 / f.a0, 210 / f.b0);
      const W = f.a0 * scale, H = f.b0 * scale;
      svg.setAttribute('viewBox', `-3 -3 ${W + 6} ${H + 6}`);
      const kids = [];
      kids.push(V.svg('rect', { x: 0, y: 0, width: W, height: H, rx: 3, style: `fill:${C.bar};stroke:${C.ink};stroke-width:1.5` }));
      f.tiles.forEach((t) => {
        if (t.step >= f.shown) return;
        let fill = t.step % 2 ? C.frontier : C.visited;
        if (f.final && t.step === f.lastStep) fill = C.found;
        else if (t.step === f.hi) fill = C.compare;
        const s = t.s * scale;
        kids.push(V.svg('rect', {
          x: t.x * scale, y: t.y * scale, width: s, height: s,
          style: `fill:${fill};stroke:${C.ink};stroke-width:1;stroke-opacity:0.55`,
        }));
        if (s >= 24) {
          const label = V.svg('text', {
            x: t.x * scale + s / 2, y: t.y * scale + s / 2, 'text-anchor': 'middle', 'dominant-baseline': 'central',
            style: `fill:${C.ink};font-size:${Math.min(15, s / 2.6)}px;font-weight:600`,
          });
          label.textContent = t.s;
          kids.push(label);
        }
      });
      svg.replaceChildren(...kids);
    };
  }

  function setupEuclid(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['compare', '這一次除法切下的正方形／下一列'], ['changed', '剛剛算出來的數字'], ['found', '最大公因數'], ['visited', '之前切下的正方形']]);
    const drawTiles = tilingRenderer(top);
    const drawTable = V.matrix(bottom, { colLabels: ['a', 'b', 'q = ⌊a / b⌋', 'r = a mod b', 'x', 'y'], corner: '' });
    const player = new V.Player(fig, (f) => { drawTiles(f); drawTable(f); });

    const ia = numberInput(240, 1, 300), ib = numberInput(52, 1, 300);
    const run = () => {
      const a = clampInt(ia.value, 1, 300, 240), b = clampInt(ib.value, 1, 300, 52);
      ia.value = a;
      ib.value = b;
      player.load(euclidFrames(a, b));
    };
    ia.addEventListener('change', run);
    ib.addEventListener('change', run);
    const set = (a, b) => { ia.value = a; ib.value = b; run(); };
    player.extra.append(
      V.field('a', ia), V.field('b', ib),
      V.button('換一組隨機數字', () => set(V.rand(40, 300), V.rand(10, 120))),
      V.button('最壞情況：相鄰的費氏數', () => set(89, 55)),
      V.button('互質的一對（可以求反元素）', () => set(V.rand(4, 9) * 23 + 1, 23)),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 反覆平方求冪                                                      */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（頁面上的 Python）：1 def mod_pow、2 r = 1 % n、3 for bit、4 平方、5 if bit == '1'、6 再乘 a、7 return r
  function modpowFrames(a0, e, n) {
    const a = a0 % n;
    const bin = e.toString(2);
    const bits = bin.split('').map(Number), L = bits.length;
    const weights = bits.map((_, i) => String(2 ** (L - 1 - i)));
    const rows = [];
    const F = [];
    let r = 1 % n, k = 0, squares = 0, mults = 0;
    const snap = (o) => {
      const states = {}, marks = {};
      bits.forEach((_, i) => { if (i < o.cur) states[i] = 'sorted'; });
      if (o.cur >= 0 && o.cur < L) { states[o.cur] = 'compare'; marks[o.cur] = '這一位'; }
      F.push({
        bits: bits.slice(), weights, bitStates: states, bitMarks: marks,
        grid: rows.map((row) => row.slice()), rowLabels: rows.map((_, i) => `第 ${i + 1} 位`),
        states: o.states || {}, line: o.line, msg: o.msg,
      });
    };

    snap({
      cur: -1, line: 1,
      msg: `我們要算 ${a0} 的 ${e} 次方除以 ${n} 的餘數。${e >= 3 ? `一個一個乘要做 ${e - 1} 次乘法，數字還會大得嚇人。` : ''}聰明的做法是先把指數寫成二進位：${e} = ${bin}（二進位），一共 ${L} 位，上面一排就是這些位元。` +
        (a !== a0 ? `另外，${a0} 除以 ${n} 餘 ${a}，先把底數換成 ${a}，答案不會改變。` : ''),
    });
    snap({
      cur: -1, line: 2,
      msg: `一開始 r = ${r}，也就是 ${a} 的 0 次方。接下來我們會一直守住一個約定：r 永遠等於「${a} 的 k 次方 mod ${n}」，k 是目前讀過的那些位元組成的二進位數字。`,
    });
    bits.forEach((bit, i) => {
      const prev = r;
      r = (prev * prev) % n;
      k *= 2;
      squares++;
      rows.push([String(bit), (k >>> 0).toString(2).padStart(i + 1, '0'), String(k), `${prev}² → ${r}`, String(r)]);
      const row = rows.length - 1;
      snap({
        cur: i, line: 4, states: { [`${row},3`]: 'changed', [`${row},4`]: 'changed' },
        msg: `讀到第 ${i + 1} 位（它代表 ${weights[i]}）。先把 r 平方：${prev} × ${prev} = ${prev * prev}，除以 ${n} 餘 ${r}。平方會讓指數變成兩倍，所以現在 r 是 ${a} 的 ${k} 次方 mod ${n}。` +
          (bit ? '' : '這一位是 0，不用再乘了。'),
      });
      if (bit) {
        const before = r;
        r = (before * a) % n;
        k += 1;
        mults++;
        rows[row] = [String(bit), k.toString(2).padStart(i + 1, '0'), String(k), `${prev}² → ${before}；× ${a} → ${r}`, String(r)];
        snap({
          cur: i, line: 6, states: { [`${row},1`]: 'changed', [`${row},2`]: 'changed', [`${row},4`]: 'changed' },
          msg: `這一位是 1，所以再乘一次 ${a}：${before} × ${a} = ${before * a}，除以 ${n} 餘 ${r}。指數加 1，變成 ${k}，在二進位裡就是在尾巴補上一個 1。`,
        });
      }
    });
    const saving = e > 2
      ? `如果一個一個乘，要做 ${e - 1} 次。指數有幾位數，就大約做兩倍那麼多次運算，這就是 O(log e)。`
      : '指數很小的時候看不出差別，試試看比較大的指數吧。';
    snap({
      cur: L, line: 7, states: rows.length ? { [`${rows.length - 1},4`]: 'found' } : {},
      msg: `讀完全部 ${L} 位了，k 剛好等於 ${e}，所以 ${a0} 的 ${e} 次方除以 ${n} 的餘數是 ${r}。整個過程只做了 ${squares} 次平方和 ${mults} 次乘法。${saving}`,
    });
    return F;
  }

  function setupModpow(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['compare', '正在讀的位元'], ['sorted', '已經讀過的位元'], ['changed', '剛剛算出來的數字'], ['found', '答案']]);
    const drawBits = V.cells(top);
    const drawTable = V.matrix(bottom, { colLabels: ['位元', 'k（二進位）', 'k', '計算（都取 mod n）', 'r'], corner: '' });
    const player = new V.Player(fig, (f) => {
      drawBits({ cells: f.bits, states: f.bitStates, marks: f.bitMarks, indexLabels: f.weights });
      drawTable(f);
    });
    const ia = numberInput(7, 0, 99999), ie = numberInput(45, 0, 9999), inn = numberInput(101, 2, 99999);
    const run = () => {
      const a = clampInt(ia.value, 0, 99999, 7), e = clampInt(ie.value, 0, 9999, 45), n = clampInt(inn.value, 2, 99999, 101);
      ia.value = a;
      ie.value = e;
      inn.value = n;
      player.load(modpowFrames(a, e, n));
    };
    [ia, ie, inn].forEach((x) => x.addEventListener('change', run));
    const set = (a, e, n) => { ia.value = a; ie.value = e; inn.value = n; run(); };
    player.extra.append(
      V.field('底數 a', ia), V.field('指數 e', ie), V.field('模數 n', inn),
      V.button('換一組隨機數字', () => set(V.rand(2, 50), V.rand(20, 300), V.rand(20, 500))),
      V.button('指數是 2 的次方', () => set(V.rand(2, 9), 64, 97)),
      V.button('費馬小定理：a 的 (p − 1) 次方', () => set(V.rand(2, 30), 100, 101)),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. RSA 遊樂場                                                       */
  /* ------------------------------------------------------------------ */
  const SMALL_PRIMES = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97];
  const modpow = (a, e, n) => {
    let r = 1 % n;
    a %= n;
    while (e > 0) {
      if (e & 1) r = (r * a) % n;
      a = (a * a) % n;
      e = Math.floor(e / 2);
    }
    return r;
  };
  const inverse = (a, n) => {
    // 擴充歐幾里得演算法（迴圈版）：回傳 a 在模 n 之下的反元素，沒有就回傳 null
    let [r0, r1, s0, s1] = [n, mod(a, n), 0, 1];
    while (r1) {
      const q = Math.floor(r0 / r1);
      [r0, r1] = [r1, r0 - q * r1];
      [s0, s1] = [s1, s0 - q * s1];
    }
    return r0 === 1 ? mod(s0, n) : null;
  };
  const validExponents = (phi) => {
    const out = [];
    for (let e = 3; e < phi && out.length < 14; e += 2) if (gcd(e, phi) === 1) out.push(e);
    return out;
  };

  const RSA_LABELS = ['p（質數）', 'q（質數）', 'n = p × q', 'φ(n) = (p − 1)(q − 1)', 'e（公開指數）', 'd（私密指數）', 'm（明文）', 'c = m 的 e 次方 mod n', 'c 的 d 次方 mod n'];
  const RSA_WHO = ['只有收件人', '只有收件人', '公開', '只有收件人', '公開', '只有收件人', '只有寄件人', '公開（在網路上傳）', '收件人解出來的'];

  // 程式碼行號（頁面上的 Python）：1 def toy_rsa（p、q）、2 n 與 phi、3 檢查 e、4 d = mod_inverse、5 加密、6 解密
  function rsaFrames(p, q, e, m0) {
    const F = [];
    const vals = RSA_LABELS.map(() => null);
    const snap = (o) => F.push({
      grid: vals.map((v, k) => [v, v == null ? null : RSA_WHO[k]]),
      rowLabels: RSA_LABELS, states: o.states || {}, rowStates: o.rowStates || {}, line: o.line, msg: o.msg,
    });
    if (p === q) {
      snap({ line: 1, msg: `p 和 q 都是 ${p}。RSA 需要兩個「不同」的質數，否則 n = p² 很容易被開根號拆穿。請換一個 q 再試一次。` });
      return F;
    }
    const n = p * q, phi = (p - 1) * (q - 1);
    snap({ line: 0, msg: `RSA 讓任何人都能把訊息鎖起來，但只有一個人打得開。右邊這一欄寫著每個數字誰可以知道。我們用很小的質數，把整個流程從頭走一遍。` });
    vals[0] = p;
    vals[1] = q;
    snap({ line: 1, rowStates: { 0: 'key', 1: 'key' }, states: { '0,0': 'changed', '1,0': 'changed' }, msg: `收件人先偷偷選兩個不同的質數 p = ${p}、q = ${q}。它們是整個系統的祕密來源，絕對不能公開。` });
    vals[2] = n;
    snap({ line: 2, rowStates: { 2: 'key' }, states: { '2,0': 'changed' }, msg: `n = p × q = ${p} × ${q} = ${n}。n 會公開給所有人；想從 n 反推回 p 和 q 就得做因數分解，數字有幾百位的時候，目前沒有人知道怎麼快速做到。` });
    vals[3] = phi;
    snap({ line: 2, rowStates: { 3: 'key' }, states: { '3,0': 'changed' }, msg: `φ(n) = (${p} − 1) × (${q} − 1) = ${p - 1} × ${q - 1} = ${phi}。它是 1 到 n 之間和 n 互質的數有幾個。知道 p 和 q 才算得出來，所以它也是祕密。` });
    const g = gcd(e, phi);
    vals[4] = e;
    if (g !== 1) {
      snap({ line: 3, rowStates: { 4: 'key' }, states: { '4,0': 'bad' }, msg: `公開指數 e = ${e} 不行：gcd(${e}, ${phi}) = ${g}，不是 1，這樣就找不到解密用的 d。請從選單裡換一個 e。` });
      return F;
    }
    snap({ line: 3, rowStates: { 4: 'key' }, states: { '4,0': 'changed' }, msg: `公開指數選 e = ${e}。它必須和 φ(n) 互質：gcd(${e}, ${phi}) = 1，檢查通過。` });
    const d = inverse(e, phi);
    const kk = (e * d - 1) / phi;
    vals[5] = d;
    snap({ line: 4, rowStates: { 5: 'key' }, states: { '5,0': 'changed' }, msg: `私密指數 d 是 e 在模 φ(n) 之下的反元素，用擴充歐幾里得演算法算出 d = ${d}。驗算：${e} × ${d} = ${e * d} = ${kk} × ${phi} + 1。` });
    snap({ line: 4, rowStates: { 2: 'key', 4: 'key' }, msg: `鑰匙做好了。公鑰是 (e, n) = (${e}, ${n})，可以大方地貼在網路上；私鑰是 (d, n) = (${d}, ${n})，只有收件人自己知道。` });
    let m = m0, note = '';
    if (m >= n) { m = m0 % n; note = `（訊息必須比 n 小，所以把 ${m0} 換成 ${m0} mod ${n} = ${m}。）`; }
    vals[6] = m;
    const c = modpow(m, e, n);
    snap({ line: 5, rowStates: { 6: 'key' }, states: { '6,0': 'changed' }, msg: `寄件人想傳的數字是 m = ${m}。${note}他只需要公鑰，就可以開始加密。` });
    vals[7] = c;
    snap({ line: 5, rowStates: { 7: 'key' }, states: { '7,0': 'changed' }, msg: `加密：c = ${m} 的 ${e} 次方 mod ${n} = ${c}。用上一個圖解的反覆平方，一下子就算完了。在網路上傳的只有 ${c}，偷看到的人只知道 c、e 和 n。` });
    const back = modpow(c, d, n);
    vals[8] = back;
    snap({ line: 6, rowStates: { 8: 'key' }, states: { '8,0': back === m ? 'found' : 'bad' }, msg: `解密：收件人計算 ${c} 的 ${d} 次方 mod ${n} = ${back}，${back === m ? '和原本的訊息一模一樣' : '咦，和原本的訊息不一樣'}！` });
    snap({
      line: 0, states: { '6,0': 'found', '8,0': 'found' },
      msg: `為什麼解得回來？因為 e × d 除以 φ(n) 餘 1，再配合歐拉定理，m 的 ed 次方除以 n 一定餘 m。提醒一下：這是教學用的「課本版 RSA」，真實的系統會用好幾百位數的質數，並在加密前加上隨機的填充（padding），否則同樣的訊息永遠得到同樣的密文，很容易被猜出來。`,
    });
    return F;
  }

  function setupRsa(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { colLabels: ['數值', '誰可以知道'], corner: '項目' }),
      [['key', '這一步的主角'], ['changed', '剛剛算出來的數字'], ['found', '解密成功'], ['bad', '條件不符合']]);
    const primeOptions = SMALL_PRIMES.map((p) => [p, String(p)]);
    const sp = select(primeOptions, 43), sq = select(primeOptions, 67);
    const se = V.el('select');
    const im = numberInput(1234, 0, 9408);
    const fillExponents = (keep) => {
      const p = +sp.value, q = +sq.value, phi = (p - 1) * (q - 1);
      const list = p === q ? [3] : validExponents(phi);
      se.replaceChildren(...list.map((e) => { const o = V.el('option', null, String(e)); o.value = String(e); return o; }));
      se.value = list.includes(keep) ? String(keep) : String(list[0]);
      im.max = String(Math.max(0, p * q - 1));
    };
    const run = () => {
      const m = clampInt(im.value, 0, 9408, 0);
      im.value = m;
      player.load(rsaFrames(+sp.value, +sq.value, +se.value, m));
    };
    sp.addEventListener('change', () => { fillExponents(+se.value); run(); });
    sq.addEventListener('change', () => { fillExponents(+se.value); run(); });
    se.addEventListener('change', run);
    im.addEventListener('change', run);
    player.extra.append(
      V.field('p', sp), V.field('q', sq), V.field('e', se), V.field('訊息 m', im),
      V.button('隨機選一組鑰匙', () => {
        const p = SMALL_PRIMES[V.rand(4, SMALL_PRIMES.length - 1)];
        let q;
        do { q = SMALL_PRIMES[V.rand(4, SMALL_PRIMES.length - 1)]; } while (q === p);
        sp.value = String(p);
        sq.value = String(q);
        fillExponents(0);
        const opts = Array.from(se.options).map((o) => +o.value);
        se.value = String(opts[V.rand(0, Math.min(5, opts.length - 1))]);
        im.value = V.rand(2, p * q - 1);
        run();
      }),
      V.button('加密另一個訊息', () => { im.value = V.rand(2, +sp.value * +sq.value - 1); run(); }),
    );
    fillExponents(5);
    run();
  }

  V.register('ch31-euclid', setupEuclid, () => [euclidFrames(240, 52), euclidFrames(52, 240), euclidFrames(233, 144), euclidFrames(7, 7), euclidFrames(9, 1), euclidFrames(185, 23)]);
  V.register('ch31-modpow', setupModpow, () => [modpowFrames(7, 45, 101), modpowFrames(3, 0, 7), modpowFrames(5, 1, 13), modpowFrames(99999, 9999, 99991), modpowFrames(2, 64, 97)]);
  V.register('ch31-rsa', setupRsa, () => [rsaFrames(43, 67, 5, 1234), rsaFrames(5, 7, 5, 40), rsaFrames(13, 13, 5, 2), rsaFrames(11, 13, 3, 7), rsaFrames(89, 97, 7, 8632)]);
})();
