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
      msg: V.L(
        `我們來畫 ${recurrenceText(a, b, F)} 的遞迴樹，取 n = ${n}。每個圓圈是一個子問題，圓圈裡的數字是它的大小；每個子問題會分成 ${a} 個大小為原本 1/${b} 的小問題，自己另外要花 f(大小) = ${F.label} 的工作來「分」和「合」。`,
        `Let's draw the recursion tree for ${recurrenceText(a, b, F)}, taking n = ${n}. Each circle is a subproblem, and the number inside it is its size. Every subproblem splits into ${a} smaller problem${a === 1 ? '' : 's'} of 1/${b} its size, and on top of that it spends f(size) = ${F.label} work of its own to "divide" and "combine."`,
        `${recurrenceText(a, b, F)} の再帰木を描いてみましょう。n = ${n} とします。丸の一つひとつが部分問題で、丸の中の数字はその大きさです。どの部分問題も、大きさが元の 1/${b} の小さな問題 ${a} 個に分かれ、さらに自分自身でも「分ける」と「まとめる」ために f(大きさ) = ${F.label} の仕事をします。`),
    });
    levels.forEach((L) => {
      let msg;
      if (L.leaf) {
        msg = V.L(
          `第 ${L.i} 層是最底下的葉子：一共 ${fmt(L.count)} 個大小為 1 的子問題，每個只要花 1 的工作就能直接解決，這一層合計 ${fmt(L.total)}。`,
          `Level ${L.i} is the bottom row of leaves: ${fmt(L.count)} subproblem${L.count === 1 ? '' : 's'} of size 1. Each is solved directly with just 1 unit of work, so this level adds up to ${fmt(L.total)}.`,
          `第 ${L.i} 層はいちばん下の葉です。大きさ 1 の部分問題が全部で ${fmt(L.count)} 個あり、どれも 1 の仕事でそのまま解けるので、この層の合計は ${fmt(L.total)} です。`);
      } else if (L.i === 0) {
        msg = V.L(
          `第 0 層只有樹根一個子問題，大小就是 n = ${n}。它自己要做 f(${n}) = ${fmt(L.per)} 的工作，所以這一層合計 ${fmt(L.total)}。`,
          `Level 0 holds just one subproblem, the root, and its size is n = ${n}. It does f(${n}) = ${fmt(L.per)} work itself, so this level adds up to ${fmt(L.total)}.`,
          `第 0 層は根の部分問題が一つだけで、大きさはちょうど n = ${n} です。自分で f(${n}) = ${fmt(L.per)} の仕事をするので、この層の合計は ${fmt(L.total)} です。`);
      } else {
        const prev = levels[L.i - 1].total;
        msg = V.L(
          `第 ${L.i} 層有 ${fmt(L.count)} 個子問題，每個大小是 ${fmt(L.size)}，各自要做 f(${fmt(L.size)}) = ${fmt(L.per)} 的工作，這一層合計 ${fmt(L.total)}，是上一層 ${fmt(prev)} 的 ${fmt2(L.total / prev)} 倍。`,
          `Level ${L.i} has ${fmt(L.count)} subproblem${L.count === 1 ? '' : 's'} of size ${fmt(L.size)}, ${L.count === 1 ? 'doing' : 'each doing'} f(${fmt(L.size)}) = ${fmt(L.per)} work. This level adds up to ${fmt(L.total)}, which is ${fmt2(L.total / prev)} times the ${fmt(prev)} of the level above.`,
          `第 ${L.i} 層には大きさ ${fmt(L.size)} の部分問題が ${fmt(L.count)} 個あり、それぞれ f(${fmt(L.size)}) = ${fmt(L.per)} の仕事をします。この層の合計は ${fmt(L.total)} で、一つ上の層の ${fmt(prev)} の ${fmt2(L.total / prev)} 倍です。`);
      }
      snap({ shown: L.i + 1, hi: L.i, msg });
    });

    // 誰最重？
    let dominant, story;
    if (mc.kase === 1) {
      dominant = [DEPTH];
      story = V.L(
        `每往下一層，工作量大約變成上一層的 ${ratioText} 倍，比 1 大，所以越往下越重，最底下的葉子層是最重的一層。各層加起來是一個越來越大的等比數列，總和只是最後一項的常數倍；而葉子一共有 ${a} 的 log${sub(b)} n 次方，也就是 ${mc.crit} 片，所以 T(n) = ${mc.theta}。這是主定理的第一種情況：葉子主導。`,
        `With each level down, the work becomes about ${ratioText} times the level above. That is more than 1, so the levels get heavier as you go down, and the leaves at the bottom form the heaviest level. Adding the levels gives a growing geometric series, whose sum is just a constant times its last term. There are ${a} to the power log${sub(b)} n leaves, which is ${mc.crit}, so T(n) = ${mc.theta}. This is the first case of the master theorem: the leaves dominate.`,
        `一つ下の層へ進むたびに、仕事量は上の層のおよそ ${ratioText} 倍になります。1 より大きいので、下へ行くほど重くなり、いちばん下の葉の層がいちばん重い層です。各層を足し合わせると、どんどん大きくなる等比数列になり、その和は最後の項の定数倍にすぎません。葉は全部で ${a} の log${sub(b)} n 乗、つまり ${mc.crit} 個あるので、T(n) = ${mc.theta} です。これがマスター定理の第 1 のケース、「葉が支配する」場合です。`);
    } else if (mc.kase === 2) {
      dominant = levels.map((l) => l.i);
      story = F.log
        ? V.L(
          `每一層的工作量都差不多（只有那個 log 慢慢變小），而且總共有大約 log${sub(b)} n + 1 層，所以要在 f(n) 上再乘一個 log n：T(n) = ${mc.theta}。這是主定理第二種情況的延伸版。`,
          `Every level does about the same amount of work (only that log factor shrinks slowly), and there are about log${sub(b)} n + 1 levels, so f(n) gets multiplied by one more log n: T(n) = ${mc.theta}. This is an extended version of the master theorem's second case.`,
          `どの層の仕事量もほとんど同じで（log の部分が少しずつ小さくなるだけ）、層は全部でおよそ log${sub(b)} n + 1 層あるので、f(n) にもう一つ log n を掛けることになります：T(n) = ${mc.theta}。これはマスター定理の第 2 のケースを少し広げた形です。`)
        : V.L(
          `每往下一層，工作量變成上一層的 ${ratioText} 倍，剛好是 1：每一層一樣重。總共有 log${sub(b)} n + 1 層，所以總和是「一層的工作量 × 層數」，T(n) = ${mc.theta}。這是主定理的第二種情況：上下一樣重。`,
          `With each level down, the work becomes ${ratioText} times the level above, exactly 1: every level weighs the same. There are log${sub(b)} n + 1 levels, so the total is "work per level × number of levels," and T(n) = ${mc.theta}. This is the second case of the master theorem: top and bottom weigh the same.`,
          `一つ下の層へ進むたびに、仕事量は上の層の ${ratioText} 倍、ちょうど 1 倍です。つまり、どの層も同じ重さです。層は全部で log${sub(b)} n + 1 層あるので、合計は「一層ぶんの仕事量 × 層の数」となり、T(n) = ${mc.theta} です。これがマスター定理の第 2 のケース、「上も下も同じ重さ」の場合です。`);
    } else {
      dominant = [0];
      story = V.L(
        `每往下一層，工作量大約變成上一層的 ${ratioText} 倍，比 1 小，所以越往下越輕，最上面的樹根是最重的一層。各層加起來是一個越來越小的等比數列，總和只是第一項 f(n) 的常數倍，所以 T(n) = ${mc.theta}。這是主定理的第三種情況：樹根主導。`,
        `With each level down, the work becomes about ${ratioText} times the level above. That is less than 1, so the levels get lighter as you go down, and the root at the top is the heaviest level. Adding the levels gives a shrinking geometric series, whose sum is just a constant times its first term f(n), so T(n) = ${mc.theta}. This is the third case of the master theorem: the root dominates.`,
        `一つ下の層へ進むたびに、仕事量は上の層のおよそ ${ratioText} 倍になります。1 より小さいので、下へ行くほど軽くなり、いちばん上の根がいちばん重い層です。各層を足し合わせると、どんどん小さくなる等比数列になり、その和は最初の項 f(n) の定数倍にすぎないので、T(n) = ${mc.theta} です。これがマスター定理の第 3 のケース、「根が支配する」場合です。`);
    }
    if (mc.kase !== 2 && Math.max(levels[0].total, levels[DEPTH].total) / sum < 0.5) {
      story += V.L(
        '（這裡的 n 只取到 b⁴，層數不多，所以最重的那一層還沒有佔到一半；n 越大，差距會越明顯。）',
        ' (Here n only goes up to b⁴, so there are few levels and the heaviest one does not yet make up half the total. The larger n gets, the clearer the gap becomes.)',
        '（ここでは n を b⁴ までしかとっていないので層が少なく、いちばん重い層でもまだ全体の半分に届いていません。n が大きくなるほど、差ははっきりしてきます。）');
    }
    const share = (x) => { const pct = (x / sum) * 100; return pct < 1 ? V.L('不到 1%', 'less than 1%', '1% 未満') : `${Math.round(pct)}%`; };
    const rootShare = share(levels[0].total), leafShare = share(levels[DEPTH].total);
    snap({
      shown: DEPTH + 1, hi: -1, dominant, total: sum,
      msg: V.L(
        `把 ${DEPTH + 1} 層加起來，總工作量是 ${fmt(sum)}（樹根佔 ${rootShare}，葉子佔 ${leafShare}）。${story}`,
        `Adding up all ${DEPTH + 1} levels, the total work is ${fmt(sum)} (the root accounts for ${rootShare}, the leaves for ${leafShare}). ${story}`,
        `${DEPTH + 1} 層をすべて足すと、仕事量の合計は ${fmt(sum)} です（根が ${rootShare}、葉が ${leafShare} を占めます）。${story}`),
    });
    return frames;
  }

  function treeRenderer(stage) {
    stage.classList.add('rt-stage');
    const svg = V.svg('svg', { role: 'img', 'aria-label': V.L('遞迴樹：每一層的子問題數量與工作量', 'Recursion tree: the number of subproblems and the work on each level', '再帰木：各層の部分問題の数と仕事量') });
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
        if (!full) text(labelW + treeW * 0.75, y, V.L(`… 共 ${fmt(L.count)} 個`, `… ${fmt(L.count)} in all`, `… 全部で ${fmt(L.count)} 個`), { size: 11.5, color: css('muted', '#666') });
        text(4, y, V.L(`第 ${k} 層`, `Level ${k}`, `第 ${k} 層`), { size: 11.5, color: css('muted', '#666') });
        // 這一層的工作量
        const formula = `${fmt(L.count)} × ${fmt(L.per)} = ${fmt(L.total)}`;
        text(barX, y - 10, formula, { size: 11.5, bold: isHi || isDom });
        const w = Math.max(2, (L.total / f.maxTotal) * barW);
        const bar = V.svg('rect', { x: barX, y: y + 1, width: w, height: 12, rx: 4 }, svg);
        bar.setAttribute('style', `fill: ${isHi ? css('c-compare', '#ffc21a') : isDom ? css('c-sorted', '#30c35a') : css('c-bar', '#c9d6ee')}`);
      });
      if (f.total != null) {
        const y = top + f.levels.length * rowH + 6;
        text(barX, y, V.L(`合計 ${fmt(f.total)}`, `Total ${fmt(f.total)}`, `合計 ${fmt(f.total)}`), { size: 13, bold: true });
        text(4, y, `n = ${f.n}`, { size: 12, color: css('muted', '#666') });
      }
    };
  }

  function setupRecursionTree(fig) {
    const player = V.mount(fig, treeRenderer, [
      ['compare', V.L('剛剛加上的一層', 'The level just added', 'いま加えた層')],
      ['sorted', V.L('工作量最重的地方', 'Where the work is heaviest', '仕事量がいちばん重いところ')],
      ['visited', V.L('葉子（大小為 1）', 'Leaves (size 1)', '葉（大きさ 1）')],
    ]);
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
      V.field(V.L('a（分成幾份）', 'a (how many parts)', 'a（いくつに分けるか）'), selA),
      V.field(V.L('b（每份縮小幾倍）', 'b (how many times smaller)', 'b（何分の 1 にするか）'), selB),
      V.field('f(n)', selF),
      preset(V.L('合併排序', 'Merge sort', 'マージソート'), 2, 2, 2), preset(V.L('二分搜尋', 'Binary search', '二分探索'), 1, 2, 0),
      preset(V.L('樸素的矩陣乘法', 'Plain matrix multiplication', '素朴な行列の積'), 8, 2, 4),
      preset('Strassen', 7, 2, 4), preset(V.L('樹根最重的例子', 'A root-heavy example', '根がいちばん重い例'), 2, 2, 4),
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

    snap({
      line: 0,
      msg: V.L(
        `這是一排有正有負的 ${n} 個數字。我們想挑出「連續的一段」，讓總和最大。分治法的想法是：最好的那一段，要嘛完全在左半，要嘛完全在右半，要嘛跨過中間。上面的樹會記錄每一個子問題算出來的答案。`,
        `Here is a row of ${n} numbers, some positive and some negative. We want to pick one contiguous stretch whose sum is as large as possible. The divide-and-conquer idea: the best stretch lies entirely in the left half, entirely in the right half, or across the middle. The tree above records the answer found for each subproblem.`,
        `正の数と負の数がまじった ${n} 個の数が並んでいます。この中から「連続した一区間」を選んで、合計をできるだけ大きくしたいのです。分割統治法の考え方はこうです：いちばんよい区間は、左半分にすっぽり入っているか、右半分にすっぽり入っているか、真ん中をまたいでいるかのどれかです。上の木には、部分問題ごとに求めた答えが記録されていきます。`),
    });

    const solve = (lo, hi) => {
      const k = key(lo, hi);
      status[k] = 'current';
      if (lo === hi) {
        best[k] = { lo, hi, sum: arr[lo] };
        snap({ line: 3, range: [lo, hi], states: { [lo]: 'compare' }, msg: V.L(
          `這一段只剩一個數字 A[${lo}] = ${fmt(arr[lo])}。能選的連續段只有它自己，所以這個子問題的答案就是 ${fmt(arr[lo])}，直接回傳。`,
          `This piece has only one number left, A[${lo}] = ${fmt(arr[lo])}. The only stretch you can pick is the number itself, so the answer to this subproblem is ${fmt(arr[lo])}, and we return it right away.`,
          `この部分には数が一つ、A[${lo}] = ${fmt(arr[lo])} しか残っていません。選べる連続区間はそれ自身だけなので、この部分問題の答えは ${fmt(arr[lo])} です。そのまま返します。`) });
        status[k] = 'done';
        return best[k];
      }
      const mid = (lo + hi) >> 1;
      snap({ line: 4, range: [lo, hi], marks: { [mid]: 'mid' }, msg: V.L(
        `處理 ${rng(lo, hi)}。中間位置是 ${mid}，把它切成左半 ${rng(lo, mid)} 和右半 ${rng(mid + 1, hi)}，先把兩半分別交給遞迴去解決。`,
        `Working on ${rng(lo, hi)}. The middle position is ${mid}, so we cut it into a left half ${rng(lo, mid)} and a right half ${rng(mid + 1, hi)}, and first hand each half to a recursive call.`,
        `${rng(lo, hi)} を処理します。真ん中の位置は ${mid} なので、左半分 ${rng(lo, mid)} と右半分 ${rng(mid + 1, hi)} に切り分け、まずそれぞれを再帰呼び出しにまかせます。`) });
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
        msg: V.L(
          `兩半都有答案了：左半最好是 ${fmt(L.sum)}，右半最好是 ${fmt(R.sum)}。還差「跨過中間」的候選人：它一定同時包含 A[${mid}] 和 A[${mid + 1}]，所以先從 A[${mid}] 往左一個一個累加，得到 ${sums.join('、')}（寫在格子下方）。最大的是 ${fmt(bestL)}，從 A[${bi}] 開始。`,
          `Both halves have answers now: the best on the left is ${fmt(L.sum)}, and the best on the right is ${fmt(R.sum)}. We still need the candidate that crosses the middle. It must contain both A[${mid}] and A[${mid + 1}], so we start at A[${mid}] and add numbers one at a time going left, getting ${sums.join(', ')} (written under the cells). The largest is ${fmt(bestL)}, starting at A[${bi}].`,
          `両方の半分の答えが出ました。左半分のベストは ${fmt(L.sum)}、右半分のベストは ${fmt(R.sum)} です。残るは「真ん中をまたぐ」候補です。この区間は必ず A[${mid}] と A[${mid + 1}] の両方を含むので、まず A[${mid}] から左へ一つずつ足していくと、${sums.join('、')} になります（マスの下に書いてあります）。最大は ${fmt(bestL)} で、A[${bi}] から始まります。`),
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
        msg: V.L(
          `再從 A[${mid + 1}] 往右累加，得到 ${sums2.join('、')}，最大的是 ${fmt(bestR)}，到 A[${bj}] 為止。把左右兩邊接起來，跨過中間最好的一段是 ${rng(bi, bj)}，總和 ${plus(bestL, bestR)} = ${fmt(C.sum)}。`,
          `Next we add numbers going right from A[${mid + 1}], getting ${sums2.join(', ')}. The largest is ${fmt(bestR)}, ending at A[${bj}]. Joining the two sides, the best stretch across the middle is ${rng(bi, bj)}, with sum ${plus(bestL, bestR)} = ${fmt(C.sum)}.`,
          `次に A[${mid + 1}] から右へ足していくと、${sums2.join('、')} になり、最大は ${fmt(bestR)} で、A[${bj}] までです。左右をつなげると、真ん中をまたぐいちばんよい区間は ${rng(bi, bj)} で、合計は ${plus(bestL, bestR)} = ${fmt(C.sum)} です。`),
      });
      let W = L, from = V.L('完全在左半', 'lies entirely in the left half', '左半分にすっぽり入っています');
      if (R.sum > W.sum) { W = R; from = V.L('完全在右半', 'lies entirely in the right half', '右半分にすっぽり入っています'); }
      if (C.sum > W.sum) { W = C; from = V.L('跨過中間', 'crosses the middle', '真ん中をまたいでいます'); }
      best[k] = W;
      snap({
        line: 8, range: [lo, hi], states: paint(W.lo, W.hi, 'found'),
        msg: V.L(
          `三位候選人比一比：左半 ${fmt(L.sum)}（${rng(L.lo, L.hi)}）、右半 ${fmt(R.sum)}（${rng(R.lo, R.hi)}）、跨過中間 ${fmt(C.sum)}（${rng(C.lo, C.hi)}）。最大的是 ${fmt(W.sum)}，這一段的答案${from}。`,
          `Let the three candidates compete: left half ${fmt(L.sum)} (${rng(L.lo, L.hi)}), right half ${fmt(R.sum)} (${rng(R.lo, R.hi)}), across the middle ${fmt(C.sum)} (${rng(C.lo, C.hi)}). The largest is ${fmt(W.sum)}, so the answer for this piece ${from}.`,
          `三つの候補を比べます。左半分 ${fmt(L.sum)}（${rng(L.lo, L.hi)}）、右半分 ${fmt(R.sum)}（${rng(R.lo, R.hi)}）、真ん中をまたぐ区間 ${fmt(C.sum)}（${rng(C.lo, C.hi)}）。最大は ${fmt(W.sum)} で、この部分の答えは${from}。`),
      });
      status[k] = 'done';
      return W;
    };
    const ans = solve(0, n - 1);
    status[key(0, n - 1)] = 'found';
    snap({
      line: 0, states: paint(ans.lo, ans.hi, 'found'),
      msg: V.L(
        `完成！整排數字的最大子陣列是 ${rng(ans.lo, ans.hi)}，總和 ${fmt(ans.sum)}。遞迴樹大約有 log₂ ${n} + 1 層，每一層「跨過中間」的累加加起來剛好把每個數字看過一次，所以總共是 Θ(n log n)。`,
        `Done! The maximum subarray of the whole row is ${rng(ans.lo, ans.hi)}, with sum ${fmt(ans.sum)}. The recursion tree has about log₂ ${n} + 1 levels, and on each level the "across the middle" sums together look at every number exactly once, so the total is Θ(n log n).`,
        `完成です！ 全体の最大部分配列は ${rng(ans.lo, ans.hi)} で、合計は ${fmt(ans.sum)} です。再帰木はおよそ log₂ ${n} + 1 層あり、各層の「真ん中をまたぐ」足し算を合わせると、ちょうどすべての数を一度ずつ見ることになるので、全体で Θ(n log n) です。`),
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
    input.setAttribute('aria-label', V.L('自己輸入數字，用逗號分開', 'Type your own numbers, separated by commas', '自分で数を入力（カンマ区切り）'));
    const note = V.el('span', 'viz-note', '');
    input.addEventListener('change', () => {
      const vals = parseNumbers(input.value);
      if (!vals) { note.textContent = V.L('請輸入 1～10 個介於 −99 和 99 之間的整數，用逗號分開。', 'Please enter 1 to 10 whole numbers between −99 and 99, separated by commas.', '−99 から 99 までの整数を 1〜10 個、カンマで区切って入力してください。'); return; }
      note.textContent = '';
      run(vals);
    });
    const size = () => (V.narrow() ? 6 : 8);
    player.extra.append(
      V.button(V.L('換一組隨機數字', 'New random numbers', '別の乱数にする'), () => run(randomArray(size()))),
      V.button(V.L('全部都是負數', 'All negative', 'すべて負の数'), () => run(allNegative(size()))),
      V.field(V.L('自己輸入', 'Your own', '自分で入力'), input), note,
    );
    return { run, get current() { return current; }, size };
  }

  function setupMaxSub(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    bottom.style.marginTop = '0.6rem';
    stage.replaceChildren(top, bottom);
    V.legend(fig, [
      ['current', V.L('正在處理的子問題', 'Subproblem being worked on', '処理中の部分問題')],
      ['frontier', V.L('等兩半回來的子問題', 'Waiting for its two halves', '二つの半分を待っている部分問題')],
      ['done', V.L('已經有答案（下方小字是最大和）', 'Solved (small number: its best sum)', '答えが出た（下の小さな数字が最大の和）')],
      ['key', V.L('跨過中間的候選段', 'Candidate across the middle', '真ん中をまたぐ候補区間')],
      ['found', V.L('這一段的答案', 'Answer for this piece', 'この部分の答え')],
      ['dim', V.L('目前不處理的部分', 'Not being worked on now', 'いまは扱っていない部分')],
    ]);
    const rt = V.tree(top, { binary: true, gapY: 58, r: 17, label: V.L('最大子陣列的遞迴樹', 'Recursion tree for the maximum subarray', '最大部分配列の再帰木') });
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
    F.push({
      cells, line: 0,
      msg: V.L(
        `同樣的問題，換一個想法：從左到右只走一趟。每個格子下方的小字，是「一定要以這一格結尾」的最好總和（叫它 cur）；另外再記住一路上看過最好的紀錄 best。`,
        `Same problem, different idea: walk from left to right just once. The small number under each cell is the best sum of a stretch that must end at that cell (we call it cur). Separately, we remember the best record seen along the way, best.`,
        `同じ問題を、別の考え方で解きます。左から右へ一度だけ歩くのです。各マスの下の小さな数字は、「必ずそのマスで終わる」区間の中でいちばんよい合計です（cur と呼びます）。それとは別に、ここまでに見た最高記録 best も覚えておきます。`),
    });
    F.push({
      cells, line: 2, marks: { ...marks }, states: states(0),
      msg: V.L(
        `第一個數字是 ${fmt(arr[0])}。以它結尾的段落只有它自己，所以 cur = ${fmt(cur)}，目前的最佳紀錄 best 也是 ${fmt(best)}。`,
        `The first number is ${fmt(arr[0])}. The only stretch ending here is the number itself, so cur = ${fmt(cur)}, and the best record so far, best, is also ${fmt(best)}.`,
        `最初の数は ${fmt(arr[0])} です。ここで終わる区間はそれ自身だけなので cur = ${fmt(cur)}、いまの最高記録 best も ${fmt(best)} です。`),
    });
    for (let i = 1; i < n; i++) {
      const extend = cur + arr[i];
      let why;
      if (arr[i] > extend) {
        why = V.L(
          `把前面的 ${fmt(cur)} 接上來，只會得到 ${fmt(extend)}，比 A[${i}] 自己的 ${fmt(arr[i])} 還差（前面累積的是負的，背著它只會拖累），所以從 A[${i}] 重新開始，cur = ${fmt(arr[i])}。`,
          `Attaching the earlier ${fmt(cur)} would only give ${fmt(extend)}, which is worse than A[${i}] on its own at ${fmt(arr[i])} (what came before is negative, and carrying it only drags you down). So we start fresh at A[${i}]: cur = ${fmt(arr[i])}.`,
          `前の ${fmt(cur)} をつなげても ${fmt(extend)} にしかならず、A[${i}] 単独の ${fmt(arr[i])} より悪くなります（前に積み上げた分がマイナスなので、背負っても足を引っぱるだけです）。そこで A[${i}] からやり直して、cur = ${fmt(arr[i])} とします。`);
        cur = arr[i];
        start = i;
      } else {
        why = V.L(
          `把前面累積的 ${fmt(cur)} 接上 A[${i}] = ${fmt(arr[i])}，得到 ${fmt(extend)}，不比從 A[${i}] 重新開始的 ${fmt(arr[i])} 差，所以接下去，cur = ${fmt(extend)}。`,
          `Attaching the running ${fmt(cur)} to A[${i}] = ${fmt(arr[i])} gives ${fmt(extend)}, which is no worse than starting fresh at A[${i}] with ${fmt(arr[i])}. So we keep going: cur = ${fmt(extend)}.`,
          `ここまでの ${fmt(cur)} に A[${i}] = ${fmt(arr[i])} をつなげると ${fmt(extend)} で、A[${i}] からやり直した場合の ${fmt(arr[i])} より悪くないので、そのまま続けます。cur = ${fmt(extend)} です。`);
        cur = extend;
      }
      marks[i] = fmt(cur);
      let rec = V.L(`最佳紀錄還是 ${fmt(best)}。`, `The best record is still ${fmt(best)}.`, `最高記録は ${fmt(best)} のままです。`), line = 4;
      if (cur > best) {
        line = 5;
        best = cur; bLo = start; bHi = i;
        rec = V.L(
          `這比原本的紀錄好，最佳紀錄更新成 ${fmt(best)}（${rng(bLo, bHi)}）。`,
          `That beats the old record, so best becomes ${fmt(best)} (${rng(bLo, bHi)}).`,
          `これまでの記録よりよいので、最高記録を ${fmt(best)}（${rng(bLo, bHi)}）に更新します。`);
      }
      F.push({ cells, line, marks: { ...marks }, states: states(i), msg: V.L(`看到 A[${i}] = ${fmt(arr[i])}。${why}${rec}`, `Next up: A[${i}] = ${fmt(arr[i])}. ${why} ${rec}`, `A[${i}] = ${fmt(arr[i])} を見ます。${why}${rec}`) });
    }
    const st = {};
    for (let k = bLo; k <= bHi; k++) st[k] = 'found';
    F.push({
      cells, line: 6, marks: { ...marks }, states: st,
      msg: V.L(
        `走完了！最大子陣列是 ${rng(bLo, bHi)}，總和 ${fmt(best)}。把同一組數字交給上面的分治法，也會得到一樣的總和。這次每個數字只看了一次，所以是 Θ(n)：分治法很好學，但它不一定是最快的方法。`,
        `All the way through! The maximum subarray is ${rng(bLo, bHi)}, with sum ${fmt(best)}. Give the same numbers to the divide-and-conquer version above and you get the same sum. This time each number was looked at only once, so it takes Θ(n): divide and conquer is a great idea to learn, but it is not always the fastest way.`,
        `歩き終わりました！ 最大部分配列は ${rng(bLo, bHi)} で、合計は ${fmt(best)} です。同じ数を上の分割統治法に渡しても、同じ合計になります。今回はどの数も一度しか見ていないので Θ(n) です。分割統治法は学びやすい考え方ですが、いつもいちばん速いとはかぎりません。`),
    });
    return F;
  }

  function setupKadane(fig) {
    const player = V.mount(fig, (stage) => V.cells(stage), [
      ['compare', V.L('正在看的數字', 'The number being looked at', 'いま見ている数')],
      ['key', V.L('目前以這一格結尾的最好段落', 'Best stretch ending at this cell', 'このマスで終わるいちばんよい区間')],
      ['found', V.L('到目前為止最好的段落', 'Best stretch so far', 'ここまでで最もよい区間')],
    ]);
    const ctl = arrayControls(player, kadaneFrames);
    ctl.run(V.narrow() ? [3, -5, 4, -1, 2, -6] : [2, -4, 3, -1, 2, -3, 4, -6]);
  }

  V.register('ch04-kadane', setupKadane, () => {
    const r = seeded(53);
    return [kadaneFrames([2, -4, 3, -1, 2, -3, 4, -6]), kadaneFrames([-3, -1, -2]), kadaneFrames([7]), kadaneFrames(randomArray(9, r))];
  });
})();
