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
        grid, rowLabels: grid.map((_, k) => V.L(`第 ${k + 1} 列`, `Row ${k + 1}`, `${k + 1} 行目`)), states: o.states || {}, line: o.line, msg: o.msg,
      });
    };

    snap({
      line: 1,
      msg: V.L(`我們要求 gcd(${a0}, ${b0})，也就是同時整除 ${a0} 和 ${b0} 的最大整數。上面是一個 ${a0} × ${b0} 的長方形，下面的表格會一列一列記下每一次除法。`,
        `We want gcd(${a0}, ${b0}): the largest whole number that divides both ${a0} and ${b0}. Above is a rectangle measuring ${a0} × ${b0}, and the table below records each division, one row at a time.`,
        `gcd(${a0}, ${b0})、つまり ${a0} と ${b0} の両方を割り切る最大の整数を求めます。上は ${a0} × ${b0} の長方形で、下の表には割り算を 1 回ごとに 1 行ずつ記録していきます。`) +
        (swapped ? V.L(`（你輸入的是 ${x0} 和 ${y0}，我們先把比較大的放在前面，答案不會變。）`,
          ` (You entered ${x0} and ${y0}. We put the larger one first; that doesn't change the answer.)`,
          `（入力されたのは ${x0} と ${y0} なので、大きいほうを先に置きます。答えは変わりません。）`) : ''),
    });
    for (let k = 0; k < steps; k++) {
      const { a, b, q, r } = rows[k];
      rowsShown = k + 2;
      divDone = k + 1;
      shown = k + 1;
      const states = { [`${k},2`]: 'changed', [`${k},3`]: 'changed', [`${k + 1},0`]: 'compare', [`${k + 1},1`]: 'compare' };
      const piece = q === 1 ? V.L(`1 個邊長 ${b} 的正方形`, `one square of side ${b}`, `一辺 ${b} の正方形 1 個`)
        : V.L(`${q} 個邊長 ${b} 的正方形`, `${q} squares of side ${b}`, `一辺 ${b} の正方形 ${q} 個`);
      snap({
        line: 4, hi: k, states,
        msg: r
          ? V.L(`第 ${k + 1} 次除法：${a} ÷ ${b} = ${q} 餘 ${r}，也就是 ${a} = ${q} × ${b} + ${r}。能同時整除 ${a} 和 ${b} 的數，也一定整除 ${r} = ${a} − ${q} × ${b}，反過來也一樣，所以 gcd(${a}, ${b}) = gcd(${b}, ${r})，問題變小了。圖上切下了 ${piece}，剩下 ${r} × ${b} 的長條。`,
            `Division ${k + 1}: ${a} ÷ ${b} = ${q} remainder ${r}, so ${a} = ${q} × ${b} + ${r}. Any number that divides both ${a} and ${b} also divides ${r} = ${a} − ${q} × ${b}, and the other way around too, so gcd(${a}, ${b}) = gcd(${b}, ${r}). The problem just got smaller. In the picture we cut off ${piece}, leaving a strip that measures ${r} × ${b}.`,
            `${k + 1} 回目の割り算：${a} ÷ ${b} = ${q} 余り ${r}、つまり ${a} = ${q} × ${b} + ${r} です。${a} と ${b} の両方を割り切る数は ${r} = ${a} − ${q} × ${b} も割り切り、その逆も成り立つので、gcd(${a}, ${b}) = gcd(${b}, ${r}) となって問題が小さくなりました。図では ${piece}を切り取り、${r} × ${b} の細長い部分が残っています。`)
          : V.L(`第 ${k + 1} 次除法：${a} ÷ ${b} = ${q}，剛好整除，餘數是 0。圖上的 ${piece}把剩下的長條完整鋪滿，沒有留下任何空隙。下一列變成 (${b}, 0)。`,
            `Division ${k + 1}: ${a} ÷ ${b} = ${q} exactly, with remainder 0. In the picture, the leftover strip is covered by ${piece} with no gap at all. The next row becomes (${b}, 0).`,
            `${k + 1} 回目の割り算：${a} ÷ ${b} = ${q} で、ちょうど割り切れて余りは 0 です。図では ${piece}が残りの細長い部分をすき間なくぴったり埋めています。次の行は (${b}, 0) になります。`),
      });
    }
    divDone = rows.length;
    xs[last] = 1;
    ys[last] = 0;
    snap({
      line: 3, hi: steps - 1, final: true,
      states: { [`${last},0`]: 'found', [`${last},4`]: 'changed', [`${last},5`]: 'changed' },
      msg: V.L(`第 ${last + 1} 列的 b 是 0，輾轉相除停下來了：gcd(${a0}, ${b0}) = ${d}。在圖上，最後那些邊長 ${d} 的正方形，就是能把整個長方形剛好鋪滿的最大正方形。這一列的等式最簡單：${d} × 1 + 0 × 0 = ${d}，所以 x = 1、y = 0。`,
        `In row ${last + 1}, b is 0, so the Euclidean algorithm stops: gcd(${a0}, ${b0}) = ${d}. In the picture, those last squares of side ${d} are the largest squares that tile the whole rectangle exactly. This row has the simplest equation of all: ${d} × 1 + 0 × 0 = ${d}, so x = 1 and y = 0.`,
        `${last + 1} 行目の b が 0 になったので、ユークリッドの互除法はここで止まります：gcd(${a0}, ${b0}) = ${d}。図の最後に残った一辺 ${d} の正方形が、長方形全体をすき間なく敷きつめられる最大の正方形です。この行の式はいちばん簡単で、${d} × 1 + 0 × 0 = ${d}、つまり x = 1、y = 0 です。`),
    });
    for (let k = last - 1; k >= 0; k--) {
      const { a, b, q, r } = rows[k];
      const x1 = xs[k + 1], y1 = ys[k + 1];
      xs[k] = y1;
      ys[k] = x1 - q * y1;
      snap({
        line: 6, hi: steps - 1, final: true,
        states: { [`${k},4`]: 'changed', [`${k},5`]: 'changed', [`${k + 1},4`]: 'compare', [`${k + 1},5`]: 'compare' },
        msg: V.L(`回到第 ${k + 1} 列（a = ${a}、b = ${b}、q = ${q}）。下一列告訴我們 ${b} × ${paren(x1)} + ${r} × ${paren(y1)} = ${d}。把 ${r} 換成 ${a} − ${q} × ${b} 再整理，就得到 x = ${neg(xs[k])}、y = ${neg(x1)} − ${q} × ${paren(y1)} = ${neg(ys[k])}。驗算：${a} × ${paren(xs[k])} + ${b} × ${paren(ys[k])} = ${d}。`,
          `Back to row ${k + 1} (a = ${a}, b = ${b}, q = ${q}). The row below tells us ${b} × ${paren(x1)} + ${r} × ${paren(y1)} = ${d}. Replace ${r} with ${a} − ${q} × ${b} and tidy up, and you get x = ${neg(xs[k])}, y = ${neg(x1)} − ${q} × ${paren(y1)} = ${neg(ys[k])}. Check: ${a} × ${paren(xs[k])} + ${b} × ${paren(ys[k])} = ${d}.`,
          `${k + 1} 行目に戻ります（a = ${a}、b = ${b}、q = ${q}）。下の行から ${b} × ${paren(x1)} + ${r} × ${paren(y1)} = ${d} がわかっています。${r} を ${a} − ${q} × ${b} に置き換えて整理すると、x = ${neg(xs[k])}、y = ${neg(x1)} − ${q} × ${paren(y1)} = ${neg(ys[k])} が得られます。検算：${a} × ${paren(xs[k])} + ${b} × ${paren(ys[k])} = ${d}。`),
      });
    }
    const X = xs[0], Y = ys[0];
    let tail;
    if (d === 1 && b0 > 1) {
      tail = V.L(`因為 gcd 是 1，這個式子也告訴我們：${a0} × ${paren(X)} 除以 ${b0} 會餘 1，所以 ${a0} 在模 ${b0} 之下的乘法反元素是 ${neg(X)} mod ${b0} = ${mod(X, b0)}。`,
        `Because the gcd is 1, this equation also tells us that ${a0} × ${paren(X)} leaves remainder 1 when divided by ${b0}, so the multiplicative inverse of ${a0} modulo ${b0} is ${neg(X)} mod ${b0} = ${mod(X, b0)}. `,
        `gcd が 1 なので、この式から ${a0} × ${paren(X)} を ${b0} で割ると 1 余ることもわかります。つまり、法 ${b0} における ${a0} の乗法逆元は ${neg(X)} mod ${b0} = ${mod(X, b0)} です。`);
    } else if (d > 1) {
      tail = V.L(`因為 gcd 是 ${d} 而不是 1，${a0} 在模 ${b0} 之下沒有乘法反元素。想看反元素的話，換一組互質的數字試試看。`,
        `Because the gcd is ${d} rather than 1, ${a0} has no multiplicative inverse modulo ${b0}. To see an inverse, try a pair of numbers that are relatively prime. `,
        `gcd が 1 ではなく ${d} なので、法 ${b0} において ${a0} の乗法逆元はありません。逆元を見てみたいときは、互いに素な数の組で試してみてください。`);
    } else {
      tail = '';
    }
    snap({
      line: 0, hi: steps - 1, final: true,
      states: { '0,4': 'found', '0,5': 'found' },
      msg: V.L(`完成了！${a0} × ${paren(X)} + ${b0} × ${paren(Y)} = ${d}。${tail}整個過程只做了 ${steps} 次除法。`,
        `Done! ${a0} × ${paren(X)} + ${b0} × ${paren(Y)} = ${d}. ${tail}The whole process took only ${steps} division${steps === 1 ? '' : 's'}.`,
        `完了です！${a0} × ${paren(X)} + ${b0} × ${paren(Y)} = ${d}。${tail}割り算は全部で ${steps} 回だけでした。`),
    });
    return F;
  }

  function tilingRenderer(box) {
    const svg = V.svg('svg', { role: 'img', 'aria-label': V.L('長方形依照輾轉相除法，一輪一輪切下最大的正方形', 'Following the Euclidean algorithm, the largest possible squares are cut from the rectangle, round by round', 'ユークリッドの互除法にしたがって、長方形から最大の正方形を 1 回ずつ切り取っていく図') });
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
    V.legend(fig, [
      ['compare', V.L('這一次除法切下的正方形／下一列', 'Squares cut in this division / next row', 'この割り算で切り取った正方形／次の行')],
      ['changed', V.L('剛剛算出來的數字', 'Number just computed', 'いま計算した数')],
      ['found', V.L('最大公因數', 'Greatest common divisor', '最大公約数')],
      ['visited', V.L('之前切下的正方形', 'Squares cut earlier', 'これまでに切り取った正方形')],
    ]);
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
      V.button(V.L('換一組隨機數字', 'Random numbers', 'ランダムな数にする'), () => set(V.rand(40, 300), V.rand(10, 120))),
      V.button(V.L('最壞情況：相鄰的費氏數', 'Worst case: consecutive Fibonacci numbers', '最悪の場合：隣り合うフィボナッチ数'), () => set(89, 55)),
      V.button(V.L('互質的一對（可以求反元素）', 'A relatively prime pair (has an inverse)', '互いに素な組（逆元が求まる）'), () => set(V.rand(4, 9) * 23 + 1, 23)),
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
      if (o.cur >= 0 && o.cur < L) { states[o.cur] = 'compare'; marks[o.cur] = V.L('這一位', 'this bit', 'この桁'); }
      F.push({
        bits: bits.slice(), weights, bitStates: states, bitMarks: marks,
        grid: rows.map((row) => row.slice()), rowLabels: rows.map((_, i) => V.L(`第 ${i + 1} 位`, `Bit ${i + 1}`, `${i + 1} 桁目`)),
        states: o.states || {}, line: o.line, msg: o.msg,
      });
    };

    snap({
      cur: -1, line: 1,
      msg: V.L(`我們要算 ${a0} 的 ${e} 次方除以 ${n} 的餘數。${e >= 3 ? `一個一個乘要做 ${e - 1} 次乘法，數字還會大得嚇人。` : ''}聰明的做法是先把指數寫成二進位：${e} = ${bin}（二進位），一共 ${L} 位，上面一排就是這些位元。`,
        `We want the remainder of ${a0} to the power ${e} when divided by ${n}. ${e >= 3 ? `Multiplying one factor at a time would take ${e - 1} multiplications, and the numbers would get frighteningly large. ` : ''}A smarter way is to write the exponent in binary first: ${e} = ${bin} in binary, ${L} bit${L === 1 ? '' : 's'} in all. The row above shows those bits.`,
        `${a0} の ${e} 乗を ${n} で割った余りを求めます。${e >= 3 ? `1 つずつ掛けていくと ${e - 1} 回の掛け算が必要で、数もびっくりするほど大きくなります。` : ''}うまいやり方は、まず指数を 2 進数で書くことです：${e} = ${bin}（2 進数）で全部で ${L} 桁、上の列がそのビットです。`) +
        (a !== a0 ? V.L(`另外，${a0} 除以 ${n} 餘 ${a}，先把底數換成 ${a}，答案不會改變。`,
          ` Also, ${a0} divided by ${n} leaves ${a}, so we can use ${a} as the base instead; the answer stays the same.`,
          `また、${a0} を ${n} で割ると ${a} 余るので、底を ${a} に置き換えておきます。答えは変わりません。`) : ''),
    });
    snap({
      cur: -1, line: 2,
      msg: V.L(`一開始 r = ${r}，也就是 ${a} 的 0 次方。接下來我們會一直守住一個約定：r 永遠等於「${a} 的 k 次方 mod ${n}」，k 是目前讀過的那些位元組成的二進位數字。`,
        `We start with r = ${r}, which is ${a} to the power 0. From here on we keep one promise: r always equals "${a} to the power k, mod ${n}", where k is the binary number formed by the bits read so far.`,
        `最初は r = ${r}、つまり ${a} の 0 乗です。ここからはひとつの約束をずっと守ります：r はいつも「${a} の k 乗 mod ${n}」に等しく、k はこれまでに読んだビットが表す 2 進数です。`),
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
        msg: V.L(`讀到第 ${i + 1} 位（它代表 ${weights[i]}）。先把 r 平方：${prev} × ${prev} = ${prev * prev}，除以 ${n} 餘 ${r}。平方會讓指數變成兩倍，所以現在 r 是 ${a} 的 ${k} 次方 mod ${n}。`,
          `Reading bit ${i + 1} (it stands for ${weights[i]}). First square r: ${prev} × ${prev} = ${prev * prev}, which leaves ${r} when divided by ${n}. Squaring doubles the exponent, so r is now ${a} to the power ${k}, mod ${n}.`,
          `${i + 1} 桁目（${weights[i]} を表します）を読みます。まず r を 2 乗します：${prev} × ${prev} = ${prev * prev}、${n} で割ると ${r} 余ります。2 乗すると指数が 2 倍になるので、いまの r は ${a} の ${k} 乗 mod ${n} です。`) +
          (bit ? '' : V.L('這一位是 0，不用再乘了。', ' This bit is 0, so there is nothing more to multiply.', 'このビットは 0 なので、これ以上掛ける必要はありません。')),
      });
      if (bit) {
        const before = r;
        r = (before * a) % n;
        k += 1;
        mults++;
        rows[row] = [String(bit), k.toString(2).padStart(i + 1, '0'), String(k), V.L(`${prev}² → ${before}；× ${a} → ${r}`, `${prev}² → ${before}; × ${a} → ${r}`, `${prev}² → ${before}；× ${a} → ${r}`), String(r)];
        snap({
          cur: i, line: 6, states: { [`${row},1`]: 'changed', [`${row},2`]: 'changed', [`${row},4`]: 'changed' },
          msg: V.L(`這一位是 1，所以再乘一次 ${a}：${before} × ${a} = ${before * a}，除以 ${n} 餘 ${r}。指數加 1，變成 ${k}，在二進位裡就是在尾巴補上一個 1。`,
            `This bit is 1, so we multiply by ${a} once more: ${before} × ${a} = ${before * a}, which leaves ${r} when divided by ${n}. The exponent goes up by 1 to ${k}; in binary, that means putting a 1 on the end.`,
            `このビットは 1 なので、もう一度 ${a} を掛けます：${before} × ${a} = ${before * a}、${n} で割ると ${r} 余ります。指数が 1 増えて ${k} になりました。2 進数でいえば、末尾に 1 を付け足したことになります。`),
        });
      }
    });
    const saving = e > 2
      ? V.L(`如果一個一個乘，要做 ${e - 1} 次。指數有幾位數，就大約做兩倍那麼多次運算，這就是 O(log e)。`,
        `Multiplying one factor at a time would have taken ${e - 1}. The number of operations is about twice the number of bits in the exponent, and that is O(log e).`,
        `1 つずつ掛けていたら ${e - 1} 回必要でした。演算の回数は指数のビット数のおよそ 2 倍で、これが O(log e) です。`)
      : V.L('指數很小的時候看不出差別，試試看比較大的指數吧。', "With an exponent this small you can't see the difference yet, so try a bigger one!", '指数が小さいと違いがわかりにくいので、大きめの指数で試してみましょう。');
    snap({
      cur: L, line: 7, states: rows.length ? { [`${rows.length - 1},4`]: 'found' } : {},
      msg: V.L(`讀完全部 ${L} 位了，k 剛好等於 ${e}，所以 ${a0} 的 ${e} 次方除以 ${n} 的餘數是 ${r}。整個過程只做了 ${squares} 次平方和 ${mults} 次乘法。${saving}`,
        `${L === 1 ? 'The only bit has' : `All ${L} bits have`} been read, and k is exactly ${e}. So ${a0} to the power ${e} leaves remainder ${r} when divided by ${n}. The whole process used only ${squares} squaring${squares === 1 ? '' : 's'} and ${mults} multiplication${mults === 1 ? '' : 's'}. ${saving}`,
        `${L} 桁すべて読み終わり、k はちょうど ${e} になりました。したがって ${a0} の ${e} 乗を ${n} で割った余りは ${r} です。2 乗は ${squares} 回、掛け算は ${mults} 回だけでした。${saving}`),
    });
    return F;
  }

  function setupModpow(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [
      ['compare', V.L('正在讀的位元', 'Bit being read', '読んでいるビット')],
      ['sorted', V.L('已經讀過的位元', 'Bits already read', '読み終わったビット')],
      ['changed', V.L('剛剛算出來的數字', 'Number just computed', 'いま計算した数')],
      ['found', V.L('答案', 'Answer', '答え')],
    ]);
    const drawBits = V.cells(top);
    const drawTable = V.matrix(bottom, { colLabels: [V.L('位元', 'Bit', 'ビット'), V.L('k（二進位）', 'k (binary)', 'k（2 進数）'), 'k', V.L('計算（都取 mod n）', 'Work (all mod n)', '計算（すべて mod n）'), 'r'], corner: '' });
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
      V.field(V.L('底數 a', 'Base a', '底 a'), ia), V.field(V.L('指數 e', 'Exponent e', '指数 e'), ie), V.field(V.L('模數 n', 'Modulus n', '法 n'), inn),
      V.button(V.L('換一組隨機數字', 'Random numbers', 'ランダムな数にする'), () => set(V.rand(2, 50), V.rand(20, 300), V.rand(20, 500))),
      V.button(V.L('指數是 2 的次方', 'Exponent is a power of 2', '指数が 2 のべき乗'), () => set(V.rand(2, 9), 64, 97)),
      V.button(V.L('費馬小定理：a 的 (p − 1) 次方', "Fermat's little theorem: a to the power p − 1", 'フェルマーの小定理：a の (p − 1) 乗'), () => set(V.rand(2, 30), 100, 101)),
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

  const RSA_LABELS = [V.L('p（質數）', 'p (prime)', 'p（素数）'), V.L('q（質數）', 'q (prime)', 'q（素数）'), 'n = p × q', 'φ(n) = (p − 1)(q − 1)',
    V.L('e（公開指數）', 'e (public exponent)', 'e（公開指数）'), V.L('d（私密指數）', 'd (private exponent)', 'd（秘密指数）'),
    V.L('m（明文）', 'm (plaintext)', 'm（平文）'), V.L('c = m 的 e 次方 mod n', 'c = m^e mod n', 'c = m の e 乗 mod n'), V.L('c 的 d 次方 mod n', 'c^d mod n', 'c の d 乗 mod n')];
  const RSA_WHO = [V.L('只有收件人', 'Receiver only', '受信者だけ'), V.L('只有收件人', 'Receiver only', '受信者だけ'), V.L('公開', 'Public', '公開'),
    V.L('只有收件人', 'Receiver only', '受信者だけ'), V.L('公開', 'Public', '公開'), V.L('只有收件人', 'Receiver only', '受信者だけ'),
    V.L('只有寄件人', 'Sender only', '送信者だけ'), V.L('公開（在網路上傳）', 'Public (sent over the network)', '公開（ネットワークを流れる）'),
    V.L('收件人解出來的', 'What the receiver decrypts', '受信者が復号したもの')];

  // 程式碼行號（頁面上的 Python）：1 def toy_rsa（p、q）、2 n 與 phi、3 檢查 e、4 d = mod_inverse、5 加密、6 解密
  function rsaFrames(p, q, e, m0) {
    const F = [];
    const vals = RSA_LABELS.map(() => null);
    const snap = (o) => F.push({
      grid: vals.map((v, k) => [v, v == null ? null : RSA_WHO[k]]),
      rowLabels: RSA_LABELS, states: o.states || {}, rowStates: o.rowStates || {}, line: o.line, msg: o.msg,
    });
    if (p === q) {
      snap({ line: 1, msg: V.L(`p 和 q 都是 ${p}。RSA 需要兩個「不同」的質數，否則 n = p² 很容易被開根號拆穿。請換一個 q 再試一次。`,
        `p and q are both ${p}. RSA needs two different primes; otherwise n = p² can be cracked just by taking a square root. Please pick another q and try again.`,
        `p と q がどちらも ${p} です。RSA には「異なる」2 つの素数が必要です。そうでないと、n = p² は平方根をとるだけで見破られてしまいます。q を別の数に変えて、もう一度試してください。`) });
      return F;
    }
    const n = p * q, phi = (p - 1) * (q - 1);
    snap({ line: 0, msg: V.L(`RSA 讓任何人都能把訊息鎖起來，但只有一個人打得開。右邊這一欄寫著每個數字誰可以知道。我們用很小的質數，把整個流程從頭走一遍。`,
      `RSA lets anyone lock up a message, but only one person can open it. The right-hand column shows who is allowed to know each number. Let's walk through the whole process from start to finish with very small primes.`,
      `RSA を使うと、だれでもメッセージに鍵をかけられますが、開けられるのはひとりだけです。右の列には、それぞれの数をだれが知ってよいかが書いてあります。とても小さな素数を使って、流れを最初から最後までたどってみましょう。`) });
    vals[0] = p;
    vals[1] = q;
    snap({ line: 1, rowStates: { 0: 'key', 1: 'key' }, states: { '0,0': 'changed', '1,0': 'changed' }, msg: V.L(`收件人先偷偷選兩個不同的質數 p = ${p}、q = ${q}。它們是整個系統的祕密來源，絕對不能公開。`,
      `First, the receiver secretly picks two different primes, p = ${p} and q = ${q}. Every secret in the system comes from them, so they must never be made public.`,
      `まず受信者が、異なる 2 つの素数 p = ${p}、q = ${q} をこっそり選びます。これがシステム全体の秘密のもとなので、決して公開してはいけません。`) });
    vals[2] = n;
    snap({ line: 2, rowStates: { 2: 'key' }, states: { '2,0': 'changed' }, msg: V.L(`n = p × q = ${p} × ${q} = ${n}。n 會公開給所有人；想從 n 反推回 p 和 q 就得做因數分解，數字有幾百位的時候，目前沒有人知道怎麼快速做到。`,
      `n = p × q = ${p} × ${q} = ${n}. Everyone gets to see n. Working back from n to p and q means factoring it, and when the number has hundreds of digits, nobody currently knows how to do that quickly.`,
      `n = p × q = ${p} × ${q} = ${n}。n は全員に公開されます。n から p と q を逆算するには素因数分解が必要ですが、数が数百桁になると、それを速く行う方法はいまのところ知られていません。`) });
    vals[3] = phi;
    snap({ line: 2, rowStates: { 3: 'key' }, states: { '3,0': 'changed' }, msg: V.L(`φ(n) = (${p} − 1) × (${q} − 1) = ${p - 1} × ${q - 1} = ${phi}。它是 1 到 n 之間和 n 互質的數有幾個。知道 p 和 q 才算得出來，所以它也是祕密。`,
      `φ(n) = (${p} − 1) × (${q} − 1) = ${p - 1} × ${q - 1} = ${phi}. It counts how many numbers from 1 to n are relatively prime to n. You can only compute it if you know p and q, so it is a secret too.`,
      `φ(n) = (${p} − 1) × (${q} − 1) = ${p - 1} × ${q - 1} = ${phi}。これは 1 から n までのうち n と互いに素な数の個数です。p と q を知らないと計算できないので、これも秘密です。`) });
    const g = gcd(e, phi);
    vals[4] = e;
    if (g !== 1) {
      snap({ line: 3, rowStates: { 4: 'key' }, states: { '4,0': 'bad' }, msg: V.L(`公開指數 e = ${e} 不行：gcd(${e}, ${phi}) = ${g}，不是 1，這樣就找不到解密用的 d。請從選單裡換一個 e。`,
        `The public exponent e = ${e} won't work: gcd(${e}, ${phi}) = ${g}, not 1, so there is no d to decrypt with. Please choose another e from the menu.`,
        `公開指数 e = ${e} は使えません：gcd(${e}, ${phi}) = ${g} で 1 ではないので、復号に使う d が見つかりません。メニューから別の e を選んでください。`) });
      return F;
    }
    snap({ line: 3, rowStates: { 4: 'key' }, states: { '4,0': 'changed' }, msg: V.L(`公開指數選 e = ${e}。它必須和 φ(n) 互質：gcd(${e}, ${phi}) = 1，檢查通過。`,
      `We choose the public exponent e = ${e}. It must be relatively prime to φ(n): gcd(${e}, ${phi}) = 1, so the check passes.`,
      `公開指数として e = ${e} を選びます。これは φ(n) と互いに素でなければなりません：gcd(${e}, ${phi}) = 1 なので、チェックは合格です。`) });
    const d = inverse(e, phi);
    const kk = (e * d - 1) / phi;
    vals[5] = d;
    snap({ line: 4, rowStates: { 5: 'key' }, states: { '5,0': 'changed' }, msg: V.L(`私密指數 d 是 e 在模 φ(n) 之下的反元素，用擴充歐幾里得演算法算出 d = ${d}。驗算：${e} × ${d} = ${e * d} = ${kk} × ${phi} + 1。`,
      `The private exponent d is the inverse of e modulo φ(n). The extended Euclidean algorithm gives d = ${d}. Check: ${e} × ${d} = ${e * d} = ${kk} × ${phi} + 1.`,
      `秘密指数 d は、法 φ(n) における e の逆元です。拡張ユークリッドの互除法で d = ${d} が求まります。検算：${e} × ${d} = ${e * d} = ${kk} × ${phi} + 1。`) });
    snap({ line: 4, rowStates: { 2: 'key', 4: 'key' }, msg: V.L(`鑰匙做好了。公鑰是 (e, n) = (${e}, ${n})，可以大方地貼在網路上；私鑰是 (d, n) = (${d}, ${n})，只有收件人自己知道。`,
      `The keys are ready. The public key is (e, n) = (${e}, ${n}), and it's fine to post it anywhere online. The private key is (d, n) = (${d}, ${n}), and only the receiver knows it.`,
      `鍵ができました。公開鍵は (e, n) = (${e}, ${n}) で、ネット上に堂々と載せてかまいません。秘密鍵は (d, n) = (${d}, ${n}) で、受信者本人しか知りません。`) });
    let m = m0, note = '';
    if (m >= n) {
      m = m0 % n;
      note = V.L(`（訊息必須比 n 小，所以把 ${m0} 換成 ${m0} mod ${n} = ${m}。）`,
        ` (The message has to be smaller than n, so ${m0} becomes ${m0} mod ${n} = ${m}.)`,
        `（メッセージは n より小さくなければならないので、${m0} を ${m0} mod ${n} = ${m} に置き換えます。）`);
    }
    vals[6] = m;
    const c = modpow(m, e, n);
    snap({ line: 5, rowStates: { 6: 'key' }, states: { '6,0': 'changed' }, msg: V.L(`寄件人想傳的數字是 m = ${m}。${note}他只需要公鑰，就可以開始加密。`,
      `The sender wants to send the number m = ${m}.${note} The public key is all they need to start encrypting.`,
      `送信者が送りたい数は m = ${m} です。${note}公開鍵さえあれば、すぐに暗号化を始められます。`) });
    vals[7] = c;
    snap({ line: 5, rowStates: { 7: 'key' }, states: { '7,0': 'changed' }, msg: V.L(`加密：c = ${m} 的 ${e} 次方 mod ${n} = ${c}。用上一個圖解的反覆平方，一下子就算完了。在網路上傳的只有 ${c}，偷看到的人只知道 c、e 和 n。`,
      `Encrypt: c = ${m}^${e} mod ${n} = ${c}. With repeated squaring from the previous visualization, that takes no time at all. Only ${c} travels over the network, so an eavesdropper learns nothing but c, e and n.`,
      `暗号化：c = ${m} の ${e} 乗 mod ${n} = ${c}。前の図解の繰り返し二乗法を使えば、あっという間に計算できます。ネットワークを流れるのは ${c} だけで、盗み見た人にわかるのは c、e、n だけです。`) });
    const back = modpow(c, d, n);
    vals[8] = back;
    snap({ line: 6, rowStates: { 8: 'key' }, states: { '8,0': back === m ? 'found' : 'bad' }, msg: V.L(`解密：收件人計算 ${c} 的 ${d} 次方 mod ${n} = ${back}，${back === m ? '和原本的訊息一模一樣' : '咦，和原本的訊息不一樣'}！`,
      `Decrypt: the receiver computes ${c}^${d} mod ${n} = ${back}${back === m ? ', exactly the original message' : '. Hmm, that is not the original message'}!`,
      `復号：受信者が ${c} の ${d} 乗 mod ${n} を計算すると ${back}、${back === m ? '元のメッセージとぴったり同じです' : 'あれ、元のメッセージと違います'}！`) });
    snap({
      line: 0, states: { '6,0': 'found', '8,0': 'found' },
      msg: V.L(`為什麼解得回來？因為 e × d 除以 φ(n) 餘 1，再配合歐拉定理，m 的 ed 次方除以 n 一定餘 m。提醒一下：這是教學用的「課本版 RSA」，真實的系統會用好幾百位數的質數，並在加密前加上隨機的填充（padding），否則同樣的訊息永遠得到同樣的密文，很容易被猜出來。`,
        `Why does it come back? Because e × d leaves remainder 1 when divided by φ(n), and together with Euler's theorem, that means m^(ed) always leaves remainder m when divided by n. A quick reminder: this is the classroom "textbook RSA". Real systems use primes with hundreds of digits and add random padding before encrypting; otherwise the same message always turns into the same ciphertext, which is easy to guess.`,
        `なぜ元に戻るのでしょうか？ e × d を φ(n) で割ると 1 余ることとオイラーの定理を合わせると、m の ed 乗を n で割った余りは必ず m になるからです。ひとつ注意：これは学習用の「教科書版 RSA」です。実際のシステムでは数百桁の素数を使い、暗号化の前にランダムなパディング（padding）を加えます。そうしないと、同じメッセージがいつも同じ暗号文になり、簡単に推測されてしまいます。`),
    });
    return F;
  }

  function setupRsa(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { colLabels: [V.L('數值', 'Value', '値'), V.L('誰可以知道', 'Who may know it', 'だれが知ってよいか')], corner: V.L('項目', 'Item', '項目') }),
      [['key', V.L('這一步的主角', 'Focus of this step', 'このステップの主役')], ['changed', V.L('剛剛算出來的數字', 'Number just computed', 'いま計算した数')],
        ['found', V.L('解密成功', 'Decrypted correctly', '復号に成功')], ['bad', V.L('條件不符合', 'Condition not met', '条件を満たさない')]]);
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
      V.field('p', sp), V.field('q', sq), V.field('e', se), V.field(V.L('訊息 m', 'Message m', 'メッセージ m'), im),
      V.button(V.L('隨機選一組鑰匙', 'Random key pair', 'ランダムに鍵を選ぶ'), () => {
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
      V.button(V.L('加密另一個訊息', 'Encrypt another message', '別のメッセージを暗号化'), () => { im.value = V.rand(2, +sp.value * +sq.value - 1); run(); }),
    );
    fillExponents(5);
    run();
  }

  V.register('ch31-euclid', setupEuclid, () => [euclidFrames(240, 52), euclidFrames(52, 240), euclidFrames(233, 144), euclidFrames(7, 7), euclidFrames(9, 1), euclidFrames(185, 23)]);
  V.register('ch31-modpow', setupModpow, () => [modpowFrames(7, 45, 101), modpowFrames(3, 0, 7), modpowFrames(5, 1, 13), modpowFrames(99999, 9999, 99991), modpowFrames(2, 64, 97)]);
  V.register('ch31-rsa', setupRsa, () => [rsaFrames(43, 67, 5, 1234), rsaFrames(5, 7, 5, 40), rsaFrames(13, 13, 5, 2), rsaFrames(11, 13, 3, 7), rsaFrames(89, 97, 7, 8632)]);
})();
