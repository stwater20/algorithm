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
    if (x > 0 && x < 0.0001) return V.L('不到 0.01%', 'under 0.01%', '0.01% 未満');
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
  const oddsEn = (k) => (k <= 3 ? V.span(1, k).map((j) => 2 * j - 1).join(', ') : `1, 3, 5, …, ${2 * k - 1}`);
  /** 英文的序數：1st、2nd、3rd、4th…… */
  const ord = (k) => {
    const t = k % 100, d = k % 10;
    return k + (t >= 11 && t <= 13 ? 'th' : d === 1 ? 'st' : d === 2 ? 'nd' : d === 3 ? 'rd' : 'th');
  };

  function stairFrames(n, mode) {
    const F = [];
    const rows = mode === 'odd' ? n : n + 1;
    const g = Array.from({ length: n }, () => new Array(rows).fill(''));
    const snap = (msg, o = {}) => F.push({ cols: n, rows, mode, g: g.map((c) => c.slice()), msg, ...o });
    const settle = () => g.forEach((c) => c.forEach((v, r) => { if (v === 'key') c[r] = 'sorted'; }));
    if (mode === 'odd') {
      snap(V.L(`這次我們把前 ${n} 個奇數 ${odds(n)} 畫成 L 形的方塊，一層一層包起來，看看會拼出什麼。`,
        `This time we draw the first ${n} odd numbers, ${oddsEn(n)}, as L-shaped layers of blocks and wrap them around one another, layer by layer. Let's see what shape they make.`,
        `今度は、最初の ${n} 個の奇数 ${odds(n)} を L 字形のブロックにして、一層ずつ包むように重ねていきます。どんな形ができるでしょうか。`));
      for (let k = 1; k <= n; k++) {
        settle();
        for (let c = 0; c < n; c++) for (let r = 0; r < n; r++) if (Math.max(c, r) === k - 1) g[c][r] = 'key';
        snap(k === 1
          ? V.L('第 1 個奇數是 1，就是左下角的一個方塊，它本身是一個 1 × 1 的正方形。',
            'The 1st odd number is 1: a single block in the lower-left corner, which is already a 1 × 1 square all by itself.',
            '1 番目の奇数は 1 で、左下のブロック 1 個です。これだけで 1 × 1 の正方形になっています。')
          : V.L(`第 ${k} 個奇數是 ${2 * k - 1}。把這 ${2 * k - 1} 個方塊排成 L 形，包在原本 ${k - 1} × ${k - 1} 的正方形外面（右邊 ${k - 1} 個、上面 ${k - 1} 個、轉角 1 個），剛好變成 ${k} × ${k} 的正方形，所以 ${odds(k).replace(/、/g, ' + ')} = ${k * k}。`,
            `The ${ord(k)} odd number is ${2 * k - 1}. Arrange these ${2 * k - 1} blocks in an L and wrap them around the ${k - 1} × ${k - 1} square (${k - 1} on the right, ${k - 1} on top, 1 in the corner). That makes exactly a ${k} × ${k} square, so ${odds(k).replace(/、/g, ' + ')} = ${k * k}.`,
            `${k} 番目の奇数は ${2 * k - 1} です。この ${2 * k - 1} 個のブロックを L 字形に並べて、${k - 1} × ${k - 1} の正方形の外側を包むと（右に ${k - 1} 個、上に ${k - 1} 個、角に 1 個）、ちょうど ${k} × ${k} の正方形になります。なので ${odds(k).replace(/、/g, ' + ')} = ${k * k} です。`));
      }
      settle();
      snap(V.L(`${n} 層 L 形疊起來，剛好是一個 ${n} × ${n} 的正方形：前 ${n} 個奇數的和是 ${n}² = ${n * n}。不用任何代數，圖形自己就說出了答案。`,
        `Stack the ${n} L-shaped layers and you get a square that is exactly ${n} × ${n}: the sum of the first ${n} odd numbers is ${n}² = ${n * n}. No algebra needed; the picture tells you the answer all by itself.`,
        `${n} 層の L 字を重ねると、ちょうど ${n} × ${n} の正方形になります。最初の ${n} 個の奇数の和は ${n}² = ${n * n} です。代数を使わなくても、図がそのまま答えを教えてくれました。`));
      return F;
    }
    const S = n * (n + 1) / 2;
    snap(V.L(`我們想知道 ${series(n)} 是多少。把每個數字畫成一根由小方塊疊成的柱子：第 k 根柱子有 k 個方塊。虛線框是等一下會用到的 ${n} × ${n + 1} 長方形。`,
      `We want to know what ${series(n)} adds up to. Draw each number as a column of small stacked blocks: column k has k blocks. The dashed frame is the ${n} × ${n + 1} rectangle we'll use in a moment.`,
      `${series(n)} がいくつになるかを知りたいとします。それぞれの数を、小さなブロックを積んだ柱で表します。k 本目の柱にはブロックが k 個あります。点線の枠は、あとで使う ${n} × ${n + 1} の長方形です。`));
    let run = 0;
    for (let k = 1; k <= n; k++) {
      settle();
      for (let r = 0; r < k; r++) g[k - 1][r] = 'key';
      run += k;
      snap(k === 1
        ? V.L('第 1 根柱子只有 1 個方塊。', 'Column 1 has just 1 block.', '1 本目の柱は、ブロックが 1 個だけです。')
        : V.L(`第 ${k} 根柱子有 ${k} 個方塊。到目前為止一共 ${series(k)} = ${run} 個，整體的形狀像一座往右上爬的樓梯。`,
          `Column ${k} has ${k} blocks. So far that makes ${series(k)} = ${run} blocks in all, and the whole shape looks like a staircase climbing up to the right.`,
          `${k} 本目の柱にはブロックが ${k} 個あります。ここまでで合計 ${series(k)} = ${run} 個で、全体は右上へ上っていく階段のような形です。`));
    }
    settle();
    for (let c = 0; c < n; c++) for (let r = c + 1; r <= n; r++) g[c][r] = 'compare';
    snap(V.L(`現在把同樣的樓梯複製一份，轉半圈（180 度）之後從上面蓋下來。第 k 根柱子上面會補上 ${n + 1} − k 個黃色方塊，於是每一根柱子都變成 ${n + 1} 個方塊高。`,
      `Now make a copy of the same staircase, turn it halfway around (180 degrees), and lower it on from above. Column k gets ${n + 1} − k yellow blocks on top, so every column becomes ${n + 1} blocks tall.`,
      `今度は同じ階段をもう 1 つ複製し、半回転（180 度）させて上からかぶせます。k 本目の柱の上には黄色のブロックが ${n + 1} − k 個加わるので、どの柱も高さがブロック ${n + 1} 個分になります。`), { copy: true });
    snap(V.L(`兩份樓梯拼成了一個 ${n} × ${n + 1} 的長方形，一共 ${n * (n + 1)} 個方塊。一份樓梯剛好是它的一半，所以 ${series(n)} = ${n} × ${n + 1} ÷ 2 = ${S}。`,
      `The two staircases fit together into a rectangle measuring ${n} × ${n + 1}, with ${n * (n + 1)} blocks in all. One staircase is exactly half of it, so ${series(n)} = ${n} × ${n + 1} ÷ 2 = ${S}.`,
      `2 つの階段が組み合わさって、${n} × ${n + 1} の長方形になりました。ブロックは全部で ${n * (n + 1)} 個です。階段 1 つ分はちょうどその半分なので、${series(n)} = ${n} × ${n + 1} ÷ 2 = ${S} です。`), { copy: true, done: true });
    return F;
  }

  function stairRenderer(stage) {
    const svg = newSvg(stage, V.L('用小方塊拼出的求和圖', 'A sum built out of small blocks', '小さなブロックで組み立てた和の図'));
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
    const player = V.mount(fig, stairRenderer, [
      ['key', V.L('剛加上去的方塊', 'Blocks just added', '加えたばかりのブロック')],
      ['sorted', V.L('已經有的方塊', 'Blocks already there', 'すでにあるブロック')],
      ['compare', V.L('複製後轉半圈的那一份', 'The copy, turned halfway around', '複製して半回転させたもの')],
    ]);
    const maxN = V.narrow() ? 8 : 10;
    const selN = select(V.span(3, maxN).map((k) => [k, String(k)]), 6);
    const selM = select([['stairs', '1 + 2 + … + n'], ['odd', '1 + 3 + … + (2n − 1)']], 'stairs');
    const run = () => player.load(stairFrames(+selN.value, selM.value));
    selN.addEventListener('change', run);
    selM.addEventListener('change', run);
    player.extra.append(V.field('n', selN), V.field(V.L('要拼的和', 'Sum to build', '組み立てる和'), selM));
    run();
  }

  V.register('appA-staircase', setupStaircase, () => [stairFrames(6, 'stairs'), stairFrames(3, 'stairs'), stairFrames(5, 'odd'), stairFrames(3, 'odd'), stairFrames(10, 'odd')]);

  /* ================================================================== */
  /* A-2. 積分夾住和                                                      */
  /* ================================================================== */
  const FUNCS = [
    { label: '1/x', f: (x) => 1 / x, F: (x) => Math.log(x), dec: true, L: 1, termName: '1/k', term: (k) => (k === 1 ? '1' : `1/${k}`),
      note: () => V.L('上下界只差 1 左右，所以 Hₙ = ln n + O(1)，也就是 Θ(log n)。', ' The two bounds differ by only about 1, so Hₙ = ln n + O(1), which is Θ(log n).', '上界と下界の差は 1 くらいしかないので、Hₙ = ln n + O(1)、つまり Θ(log n) です。') },
    { label: '√x', f: (x) => Math.sqrt(x), F: (x) => (2 / 3) * x ** 1.5, dec: false, L: 0, termName: '√k', term: (k) => `√${k}`,
      note: () => V.L('上下界都是 (2/3)n^1.5 再加上比較小的項，所以這個和是 Θ(n^1.5)。', ' Both bounds are (2/3)n^1.5 plus smaller terms, so this sum is Θ(n^1.5).', '上界も下界も (2/3)n^1.5 に小さな項を足したものなので、この和は Θ(n^1.5) です。') },
    { label: 'x²', f: (x) => x * x, F: (x) => (x ** 3) / 3, dec: false, L: 0, termName: 'k²', term: (k) => `${k}²`,
      note: (n) => V.L(`精確的公式是 n(n + 1)(2n + 1)/6 = ${num(n * (n + 1) * (2 * n + 1) / 6)}，確實被夾在上下界中間，而且都是 n³/3 加上比較小的項。`,
        ` The exact formula is n(n + 1)(2n + 1)/6 = ${num(n * (n + 1) * (2 * n + 1) / 6)}, which really is squeezed between the two bounds, and all three are n³/3 plus smaller terms.`,
        `正確な公式は n(n + 1)(2n + 1)/6 = ${num(n * (n + 1) * (2 * n + 1) / 6)} で、確かに上界と下界の間に挟まれています。どれも n³/3 に小さな項を足したものです。`) },
    { label: 'ln x', f: (x) => Math.log(x), F: (x) => x * Math.log(x) - x, dec: false, L: 1, termName: 'ln k', term: (k) => `ln ${k}`,
      note: () => V.L('上下界都是 n ln n − n 再加上比較小的項，所以 log n! = Θ(n log n)，這個結果在排序的下界會再見到。', " Both bounds are n ln n − n plus smaller terms, so log n! = Θ(n log n). You'll meet this result again in the lower bound for sorting.", '上界も下界も n ln n − n に小さな項を足したものなので、log n! = Θ(n log n) です。この結果には、ソートの下界の話でまた出会います。') },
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
        msg = V.L(`每個長條寬 1、高 1/k，放在 k 到 k + 1 之間。因為曲線往右越來越低，長條完整地蓋住了底下那一段曲線，所以長條的總面積（也就是 ${sumName} = ${num(S)}）一定不小於曲線下從 1 到 ${n + 1} 的面積 ln ${n + 1} ≈ ${num(I(a, b))}。這給了我們下界：Hₙ ≥ ln(n + 1)。`,
          `Each bar is 1 wide and 1/k tall, placed between k and k + 1. Because the curve keeps getting lower to the right, each bar completely covers the piece of curve beneath it, so the bars' total area (that is, ${sumName} = ${num(S)}) can't be smaller than the area under the curve from 1 to ${n + 1}, which is ln ${n + 1} ≈ ${num(I(a, b))}. That gives us a lower bound: Hₙ ≥ ln(n + 1).`,
          `各棒は幅 1、高さ 1/k で、k から k + 1 の間に置きます。曲線は右へ行くほど低くなるので、棒はその下の曲線をすっぽり覆います。だから棒の面積の合計（つまり ${sumName} = ${num(S)}）は、1 から ${n + 1} までの曲線の下の面積 ln ${n + 1} ≈ ${num(I(a, b))} より小さくなりません。これで下界 Hₙ ≥ ln(n + 1) が得られます。`);
      } else {
        rects.push({ x0: 0, x1: 1, h: fn.f(1), first: true });
        for (let k = 2; k <= n; k++) rects.push({ x0: k - 1, x1: k, h: fn.f(k) });
        a = 1; b = n; extra = fn.f(1);
        msg = V.L(`把長條往左挪一格：第 k 個長條放在 k − 1 到 k 之間（k 從 2 開始），現在每個長條都躲在曲線底下，所以 ${seriesOf(fn.term, 2, n)} ≤ ln ${n} ≈ ${num(I(a, b))}。第一項 1（紫色）另外算，就得到上界：${sumName} = ${num(S)} ≤ 1 + ln ${n} ≈ ${num(1 + I(a, b))}。`,
          `Shift the bars one step to the left: bar k now sits between k − 1 and k (starting from k = 2). Every bar now hides beneath the curve, so ${seriesOf(fn.term, 2, n)} ≤ ln ${n} ≈ ${num(I(a, b))}. Count the first term, 1 (purple), separately, and you get an upper bound: ${sumName} = ${num(S)} ≤ 1 + ln ${n} ≈ ${num(1 + I(a, b))}.`,
          `棒を左に 1 つずらします。k 番目の棒を k − 1 から k の間に置くと（k は 2 から）、どの棒も曲線の下に隠れるので、${seriesOf(fn.term, 2, n)} ≤ ln ${n} ≈ ${num(I(a, b))} です。最初の項 1（紫）を別に数えると、上界が得られます：${sumName} = ${num(S)} ≤ 1 + ln ${n} ≈ ${num(1 + I(a, b))}。`);
      }
    } else if (side === 'lower') {
      const start = fn.L === 0 ? 1 : 2;
      for (let k = start; k <= n; k++) rects.push({ x0: k - 1, x1: k, h: fn.f(k) });
      a = fn.L; b = n;
      msg = V.L(`曲線往右越來越高。讓第 k 個長條放在 k − 1 到 k 之間、高度 ${fn.termName}（右端點的高度），它就會整個蓋住底下那段曲線，所以 ${sumName} = ${num(S)} 不小於曲線下從 ${a} 到 ${n} 的面積 ≈ ${num(I(a, b))}，這就是下界。`,
        `This curve keeps rising to the right. Put bar k between k − 1 and k with height ${fn.termName} (the height at its right end), and it completely covers the piece of curve beneath it. So ${sumName} = ${num(S)} is at least the area under the curve from ${a} to ${n}, about ${num(I(a, b))}. That is the lower bound.`,
        `この曲線は右へ行くほど高くなります。k 番目の棒を k − 1 から k の間に、高さ ${fn.termName}（右端の高さ）で置くと、その下の曲線をすっぽり覆います。だから ${sumName} = ${num(S)} は、${a} から ${n} までの曲線の下の面積 ≈ ${num(I(a, b))} 以上です。これが下界です。`);
    } else {
      for (let k = 1; k <= n; k++) rects.push({ x0: k, x1: k + 1, h: fn.f(k) });
      a = 1; b = n + 1;
      msg = V.L(`把長條放在 k 到 k + 1 之間、高度 ${fn.termName}（左端點的高度），因為曲線往右越來越高，長條整個躲在曲線底下，所以 ${sumName} = ${num(S)} 不超過曲線下從 1 到 ${n + 1} 的面積 ≈ ${num(I(a, b))}，這就是上界。`,
        `Put each bar between k and k + 1 with height ${fn.termName} (the height at its left end). Because the curve keeps rising to the right, every bar hides completely beneath it, so ${sumName} = ${num(S)} is at most the area under the curve from 1 to ${n + 1}, about ${num(I(a, b))}. That is the upper bound.`,
        `棒を k から k + 1 の間に、高さ ${fn.termName}（左端の高さ）で置きます。曲線は右へ行くほど高くなるので、棒は曲線の下にすっぽり隠れます。だから ${sumName} = ${num(S)} は、1 から ${n + 1} までの曲線の下の面積 ≈ ${num(I(a, b))} を超えません。これが上界です。`);
    }
    msg += fn.note(n);
    return { fi, n, side, rects, a, b, S, integral: I(a, b), extra, msg };
  }

  function setupIntegral(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const svg = newSvg(stage, V.L('曲線、曲線下的面積，以及代表每一項的長條', 'A curve, the area under it, and one bar for each term', '曲線、曲線の下の面積、そして各項を表す棒'));
    V.legend(fig, [
      ['compare', V.L('每一項的長條（寬 1）', 'One bar per term (width 1)', '各項の棒（幅 1）')],
      ['sorted', V.L('曲線下的面積（積分）', 'Area under the curve (integral)', '曲線の下の面積（積分）')],
      ['pivot', V.L('另外算的第一項', 'First term, counted separately', '別に数える最初の項')],
    ]);
    const msg = msgOf(fig);
    const row = controlsRow(fig);
    const selF = select(FUNCS.map((fn, k) => [k, fn.label]), 0);
    const selS = select([
      ['lower', V.L('下界：長條蓋住曲線', 'Lower bound: bars cover the curve', '下界：棒が曲線を覆う')],
      ['upper', V.L('上界：長條躲在曲線下', 'Upper bound: bars hide under the curve', '上界：棒が曲線の下に隠れる')],
    ], 'lower');
    const range = slider(2, V.narrow() ? 10 : 16, 6, V.L('項數 n', 'Number of terms n', '項の数 n'));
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
    row.append(V.field(V.L('函數', 'Function', '関数'), selF), V.field(V.L('看哪一邊', 'Which bound', 'どちらの側'), selS), V.field(V.L('項數', 'Terms', '項の数'), range), out);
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
    snap(V.L('巴斯卡三角形（Pascal\'s triangle）第 n 列的第 k 個數，就是「從 n 個不同的東西裡挑出 k 個」的方法數，寫成 C(n, k)。最上面的 C(0, 0) = 1：從 0 個東西裡什麼都不挑，只有一種方法。',
      'In Pascal\'s triangle, entry k of row n is the number of ways to "choose k things out of n different things," written C(n, k). The top entry is C(0, 0) = 1: there is exactly one way to choose nothing out of 0 things.',
      'パスカルの三角形（Pascal\'s triangle）の第 n 行の k 番目の数は、「n 個の異なるものから k 個を選ぶ」方法の数で、C(n, k) と書きます。いちばん上は C(0, 0) = 1 です。0 個のものから何も選ばない方法は、1 通りだけです。'), { '0,0': 'changed' });
    for (let r = 1; r <= N; r++) {
      g[r][0] = 1;
      g[r][r] = 1;
      snap(V.L(`第 ${r} 列的兩端都是 1：從 ${r} 個東西裡一個都不挑，或是全部都挑，都只有一種方法。`,
        `Both ends of row ${r} are 1: out of ${r} ${r === 1 ? 'thing' : 'things'}, there is only one way to choose nothing and only one way to choose everything.`,
        `第 ${r} 行の両端は 1 です。${r} 個のものから 1 つも選ばない方法も、全部選ぶ方法も、どちらも 1 通りしかありません。`), { [`${r},0`]: 'changed', [`${r},${r}`]: 'changed' });
      for (let c = 1; c < r; c++) {
        const a = g[r - 1][c - 1], b = g[r - 1][c];
        g[r][c] = a + b;
        snap(V.L(`C(${r}, ${c}) = 左上的 ${a} + 正上方的 ${b} = ${a + b}。想像第 ${r} 個東西：挑它的話，剩下要從前 ${r - 1} 個裡挑 ${c - 1} 個，有 ${a} 種；不挑它，就要從前 ${r - 1} 個裡挑 ${c} 個，有 ${b} 種。`,
          `C(${r}, ${c}) = ${a} (upper left) + ${b} (directly above) = ${a + b}. Think about the ${ord(r)} thing: if you choose it, you still need ${c - 1} from the first ${r - 1}, which can be done in ${a} ${a === 1 ? 'way' : 'ways'}; if you don't, you need ${c} from the first ${r - 1}, which can be done in ${b} ${b === 1 ? 'way' : 'ways'}.`,
          `C(${r}, ${c}) = 左上の ${a} + 真上の ${b} = ${a + b}。${r} 番目のものに注目しましょう。それを選ぶなら、残りは最初の ${r - 1} 個から ${c - 1} 個を選ぶことになり、${a} 通りです。選ばないなら、最初の ${r - 1} 個から ${c} 個を選ぶことになり、${b} 通りです。`),
          { [`${r - 1},${c - 1}`]: 'compare', [`${r - 1},${c}`]: 'compare', [`${r},${c}`]: 'changed' });
      }
    }
    const row = g[N].slice();
    const st = {};
    row.forEach((_, c) => { st[`${N},${c}`] = 'found'; });
    snap(V.L(`最後一列是 ${row.join('、')}。它們正好是 (x + y)^${N} 展開後各項的係數（二項式定理），加起來是 ${row.reduce((s, v) => s + v, 0)} = 2^${N}：${N} 個東西每一個都有「挑」或「不挑」兩種選擇。`,
      `The last row is ${row.join(', ')}. These are exactly the coefficients of (x + y)^${N} when it is multiplied out (the binomial theorem), and they add up to ${row.reduce((s, v) => s + v, 0)} = 2^${N}: ${N === 1 ? 'the single thing has' : `each of the ${N} things has`} two options, "chosen" or "not chosen."`,
      `最後の行は ${row.join('、')} です。これはちょうど (x + y)^${N} を展開したときの各項の係数（二項定理）で、合計は ${row.reduce((s, v) => s + v, 0)} = 2^${N} です。${N} 個のものそれぞれに「選ぶ」か「選ばない」かの 2 通りがあるからです。`), st);
    if (N >= 4) {
      snap(V.L(`C(${N}, 2) = C(${N}, ${N - 2}) = ${g[N][2]}：挑出 2 個要的，就等於挑出 ${N - 2} 個不要的，所以每一列都左右對稱。`,
        `C(${N}, 2) = C(${N}, ${N - 2}) = ${g[N][2]}: choosing the 2 you want is the same as choosing the ${N - 2} you don't, which is why every row is symmetric.`,
        `C(${N}, 2) = C(${N}, ${N - 2}) = ${g[N][2]}。欲しい 2 個を選ぶことは、いらない ${N - 2} 個を選ぶことと同じです。だからどの行も左右対称になっています。`), { [`${N},2`]: 'pivot', [`${N},${N - 2}`]: 'pivot' });
    }
    return F;
  }

  function setupPascal(fig) {
    let N = V.narrow() ? 5 : 6;
    const labels = (m) => ({ rowLabels: V.span(0, m).map((k) => `n = ${k}`), colLabels: V.span(0, m).map((k) => `k = ${k}`) });
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: 'C(n, k)' }), [
      ['changed', V.L('剛算出來的數', 'Just computed', '計算したばかりの数')],
      ['compare', V.L('用來相加的兩個數', 'The two numbers being added', '足し合わせる 2 つの数')],
      ['found', V.L('最後一列', 'Last row', '最後の行')],
      ['pivot', V.L('對稱的兩個數', 'A symmetric pair', '対称な 2 つの数')],
    ]);
    const sel = select(V.span(4, V.narrow() ? 6 : 7).map((k) => [k, `${k}`]), N);
    const run = () => {
      N = +sel.value;
      const L = labels(N);
      player.load(pascalFrames(N).map((f) => ({ ...f, ...L })));
    };
    sel.addEventListener('change', run);
    player.extra.append(V.field(V.L('蓋到第幾列', 'Build up to row', '何行目まで作るか'), sel));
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
    let s = V.L(`在 ${c.total} 則簡訊裡，大約有 ${c.bad} 則是詐騙（${pct(prior, prior < 0.01 ? 1 : 0)}）。偵測器抓到了其中 ${c.tp} 則（偵測率 ${pct(sens, 0)}），但也把 ${c.good} 則正常簡訊裡的 ${c.fp} 則誤判成詐騙（誤判率 ${pct(fpr, 0)}）。`,
      `Out of ${num(c.total)} text messages, about ${c.bad} are scams (${pct(prior, prior < 0.01 ? 1 : 0)}). The detector catches ${c.tp} of them (a detection rate of ${pct(sens, 0)}), but it also wrongly flags ${c.fp} of the ${c.good} normal messages as scams (a false-alarm rate of ${pct(fpr, 0)}). `,
      `${c.total} 通のメッセージのうち、約 ${c.bad} 通が詐欺です（${pct(prior, prior < 0.01 ? 1 : 0)}）。検出器はそのうち ${c.tp} 通を見つけます（検出率 ${pct(sens, 0)}）が、${c.good} 通の普通のメッセージのうち ${c.fp} 通も、詐欺だと誤判定してしまいます（誤判定率 ${pct(fpr, 0)}）。`);
    s += V.L(`所以被標記的 ${flagged} 則裡，真的是詐騙的有 ${c.tp} 則：P(詐騙 | 被標記) ≈ ${c.tp}/${flagged}，用貝氏定理精確算是 ${pct(c.exact)}。`,
      `So of the ${flagged} flagged messages, ${c.tp} are really scams: P(scam | flagged) ≈ ${c.tp}/${flagged}, or ${pct(c.exact)} when computed exactly with Bayes' theorem. `,
      `つまり、フラグが付いた ${flagged} 通のうち、本当に詐欺なのは ${c.tp} 通です。P(詐欺 | フラグ付き) ≈ ${c.tp}/${flagged} で、ベイズの定理で正確に計算すると ${pct(c.exact)} です。`);
    if (c.exact < 0.5) {
      s += V.L('雖然偵測器看起來很準，但正常的簡訊實在太多了，就算只有一小部分被誤判，數量也會超過真正的詐騙。',
        'The detector looks very accurate, but there are so many normal messages that even a small share of false alarms outnumbers the real scams.',
        '検出器はとても正確に見えますが、普通のメッセージがあまりにも多いので、ほんの一部が誤判定されるだけでも、その数は本物の詐欺を上回ってしまいます。');
    } else {
      s += V.L('這次詐騙本身就不少見，誤判的數量相對較少，所以被標記的簡訊大多真的是詐騙。',
        'This time scams are fairly common to begin with and false alarms are relatively few, so most flagged messages really are scams.',
        '今回は詐欺そのものが珍しくなく、誤判定の数は比較的少ないので、フラグが付いたメッセージの多くは本当に詐欺です。');
    }
    return s;
  }

  function setupBayes(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const svg = newSvg(stage, V.L('1000 個小方塊，每一個代表一則簡訊', '1,000 small squares, each standing for one text message', '1000 個の小さな四角（1 つが 1 通のメッセージ）'));
    V.legend(fig, [
      ['swap', V.L('詐騙，而且被標記', 'Scam, flagged', '詐欺で、フラグあり')],
      ['compare', V.L('正常，卻被標記（誤判）', 'Normal, but flagged (false alarm)', '普通なのにフラグあり（誤判定）')],
      ['pivot', V.L('詐騙，卻沒被抓到', 'Scam, but missed', '詐欺なのに見逃し')],
      ['dim', V.L('正常，也沒被標記', 'Normal, not flagged', '普通で、フラグなし')],
    ]);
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
    row.append(V.field(V.L('詐騙佔多少', 'Share of scams', '詐欺の割合'), selP), V.field(V.L('偵測率', 'Detection rate', '検出率'), selS), V.field(V.L('誤判率', 'False-alarm rate', '誤判定率'), selF));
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
    let s = V.L(`X 是丟 ${n} 次、每次成功機率 ${num(p, 2)} 時成功的次數。期望值 E[X] = np = ${num(mu, 2)}，變異數 Var[X] = np(1 − p) = ${num(v, 2)}，標準差大約 ${num(Math.sqrt(v), 2)}。`,
      `X is the number of successes in ${n} ${n === 1 ? 'try, which succeeds' : 'tries, each succeeding'} with probability ${num(p, 2)}. The expectation is E[X] = np = ${num(mu, 2)}, the variance is Var[X] = np(1 − p) = ${num(v, 2)}, and the standard deviation is about ${num(Math.sqrt(v), 2)}. `,
      `X は、成功確率 ${num(p, 2)} の試行を ${n} 回行ったときの成功回数です。期待値は E[X] = np = ${num(mu, 2)}、分散は Var[X] = np(1 − p) = ${num(v, 2)}、標準偏差は約 ${num(Math.sqrt(v), 2)} です。`);
    if (t === 0) {
      return s + V.L('門檻是 0 時，P(X ≥ 0) 當然是 1：成功次數不會是負的。把門檻往右拉，看看尾巴有多小。',
        "With a threshold of 0, P(X ≥ 0) is of course 1: the number of successes can't be negative. Drag the threshold to the right and see how small the tail gets.",
        'しきい値が 0 のとき、P(X ≥ 0) はもちろん 1 です。成功回数が負になることはないからです。しきい値を右へ動かして、裾がどれだけ小さくなるか見てみましょう。');
    }
    s += V.L(`紅色的長條是尾巴 P(X ≥ ${t}) = ${pct(tail, 2)}。`, `The red bars are the tail, P(X ≥ ${t}) = ${pct(tail, 2)}. `, `赤い棒が裾の部分で、P(X ≥ ${t}) = ${pct(tail, 2)} です。`);
    if (t > mu) {
      const markov = Math.min(1, mu / t), cheb = Math.min(1, v / ((t - mu) ** 2));
      s += V.L(`馬可夫不等式保證它不超過 E[X]/${t} = ${pct(markov)}；`, `Markov's inequality guarantees it is at most E[X]/${t} = ${pct(markov)}. `, `マルコフの不等式により、これは E[X]/${t} = ${pct(markov)} 以下です。`);
      s += cheb < 1
        ? V.L(`柴比雪夫不等式保證它不超過 Var[X]/(${t} − ${num(mu, 2)})² = ${pct(cheb)}。`, `Chebyshev's inequality guarantees it is at most Var[X]/(${t} − ${num(mu, 2)})² = ${pct(cheb)}. `, `チェビシェフの不等式により、Var[X]/(${t} − ${num(mu, 2)})² = ${pct(cheb)} 以下です。`)
        : V.L('柴比雪夫不等式在這裡幫不上忙：門檻離平均值太近，它算出來的上界超過 100%。', "Chebyshev's inequality doesn't help here: the threshold is too close to the mean, so its bound comes out above 100%. ", 'チェビシェフの不等式はここでは役に立ちません。しきい値が平均に近すぎて、上界が 100% を超えてしまうからです。');
      s += V.L('真正的機率確實落在上界之內。上界只保證「最糟也不過如此」；用到的資訊越多（只知道平均 → 還知道變異數），上界通常就越緊。',
        'The true probability does fall within the bounds. A bound only promises "it can\'t be worse than this"; the more information it uses (just the mean → the variance too), the tighter it usually is.',
        '本当の確率は、確かに上界の内側に収まっています。上界が保証するのは「最悪でもこの程度」ということだけです。使う情報が多いほど（平均だけ → 分散も）、上界はふつう厳しくなります。');
    } else {
      s += V.L(`門檻 ${t} 沒有超過平均值 ${num(mu, 2)}，「至少 ${t} 次成功」本來就很常見，這時候尾巴的不等式派不上用場。`,
        `The threshold ${t} is not above the mean ${num(mu, 2)}, so "at least ${t} ${t === 1 ? 'success' : 'successes'}" is quite common anyway. Tail inequalities have nothing to offer here.`,
        `しきい値 ${t} は平均 ${num(mu, 2)} を超えていないので、「少なくとも ${t} 回成功」はもともとよくあることです。このようなときは、裾の不等式の出番はありません。`);
    }
    return s;
  }

  function setupBinomial(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const svg = newSvg(stage, V.L('二項分布每一個值的機率', 'The probability of each value of a binomial distribution', '二項分布の各値の確率'));
    V.legend(fig, [
      ['key', 'P(X = k)'],
      ['swap', V.L('尾巴：X ≥ 門檻', 'Tail: X ≥ threshold', '裾：X ≥ しきい値')],
      ['compare', V.L('期望值的位置', 'Where the expectation is', '期待値の位置')],
    ]);
    const msg = msgOf(fig);
    const row = controlsRow(fig);
    const sn = slider(1, 40, 20, V.L('試驗次數 n', 'Number of trials n', '試行回数 n'));
    const sp = slider(1, 19, 10, V.L('成功機率 p', 'Success probability p', '成功確率 p'));
    const st = slider(0, 20, 15, V.L('門檻', 'Threshold', 'しきい値'));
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
    row.append(V.field('n', sn), on, V.field('p', sp), op, V.field(V.L('門檻', 'Threshold', 'しきい値'), st), ot);
    draw();
  }

  V.register('appC-binomial', setupBinomial, () => [[
    { msg: binomialText(20, 0.5, 15) }, { msg: binomialText(20, 0.5, 0) }, { msg: binomialText(10, 0.3, 2) },
    { msg: binomialText(40, 0.05, 40) }, { msg: binomialText(1, 0.95, 1) },
  ]]);
})();
