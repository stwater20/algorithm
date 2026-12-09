/*
 * 第 33 章　機器學習演算法：互動圖解
 *   ch33-kmeans            k-means（Lloyd 演算法）的分配與更新，一步一步看目標值怎麼變小
 *   ch33-gradient-descent  梯度下降：調整學習率與起點，看它收斂、擺盪或發散
 *   ch33-weighted-majority 向專家學習：加權多數演算法一天一天地調整權重
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用小工具                                                          */
  /* ------------------------------------------------------------------ */
  // 可以指定種子的亂數（mulberry32），讓 selftest 每次都產生一樣的資料。
  function seeded(seed) {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const newSeed = () => Math.floor(Math.random() * 1e9);
  const num = (v, d = 2) => {
    const s = String(parseFloat(v.toFixed(d)));
    return s === '-0' ? '0' : s.replace('-', '−');
  };
  const SUP = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
  const big = (v) => {
    if (!Number.isFinite(v)) return v > 0 ? '∞' : '−∞';
    if (Math.abs(v) < 1e4) return num(v, 3);
    const e = Math.floor(Math.log10(Math.abs(v)));
    return `${num(v / 10 ** e, 2)} × 10${String(e).split('').map((ch) => SUP[ch]).join('')}`;
  };
  const listJoin = (a) => a.join('、');
  const option = (value, text) => { const o = V.el('option', null, text); o.value = String(value); return o; };

  /* ------------------------------------------------------------------ */
  /* 1. k-means                                                          */
  /* ------------------------------------------------------------------ */
  // 資料座標：x 在 0～10、y 在 0～6。畫面座標：每 1 單位 48 像素。
  const KW = 520, KH = 330, KS = 48, KX0 = 20, KY0 = 310;
  const kx = (x) => KX0 + x * KS, ky = (y) => KY0 - y * KS;
  const KM_COLORS = ['var(--c-key, #0a84ff)', 'var(--c-swap, #ff453a)', 'var(--c-sorted, #30c35a)', 'var(--c-pivot, #b05de0)'];
  const KM_NAMES = ['藍', '紅', '綠', '紫'];
  const d2 = (p, q) => (p.x - q.x) ** 2 + (p.y - q.y) ** 2;
  const pt = (p) => `(${num(p.x, 1)}, ${num(p.y, 1)})`;
  const copyPts = (a) => a.map((p) => ({ x: p.x, y: p.y }));

  function nearest(p, cents) {
    let best = 0;
    for (let j = 1; j < cents.length; j++) if (d2(p, cents[j]) < d2(p, cents[best])) best = j;
    return best;
  }
  function objective(points, cents, assign) {
    let s = 0;
    points.forEach((p, i) => { if (assign[i] >= 0) s += d2(p, cents[assign[i]]); });
    return s;
  }
  function means(points, assign, cents) {
    return cents.map((c, j) => {
      let sx = 0, sy = 0, m = 0;
      points.forEach((p, i) => { if (assign[i] === j) { sx += p.x; sy += p.y; m++; } });
      return m ? { x: sx / m, y: sy / m } : { x: c.x, y: c.y };
    });
  }
  /** 不記錄過程的 Lloyd 演算法，只回傳最後的目標值（用來和「多試幾組起點」比較）。 */
  function lloyd(points, init) {
    let cents = copyPts(init), assign = points.map(() => -1);
    for (let it = 0; it < 100; it++) {
      const next = points.map((p) => nearest(p, cents));
      if (next.every((a, i) => a === assign[i])) break;
      assign = next;
      cents = means(points, assign, cents);
    }
    return objective(points, cents, assign);
  }
  /** 隨機挑 k 個不同的資料點當起始中心。 */
  function forgy(points, k, rng) {
    const idx = points.map((_, i) => i);
    for (let i = idx.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      [idx[i], idx[j]] = [idx[j], idx[i]];
    }
    return copyPts(idx.slice(0, k).map((i) => points[i]));
  }
  /** k-means++：離已選中心越遠的點，越有機會被選成下一個中心（機率和距離平方成正比）。 */
  function kmeansPP(points, k, rng) {
    const cents = [points[Math.floor(rng() * points.length)]];
    while (cents.length < k) {
      const w = points.map((p) => Math.min(...cents.map((c) => d2(p, c))));
      const total = w.reduce((s, v) => s + v, 0);
      let pick = Math.floor(rng() * points.length);
      if (total > 0) {
        let r = rng() * total;
        pick = points.length - 1;
        for (let i = 0; i < points.length; i++) { r -= w[i]; if (r < 0) { pick = i; break; } }
      }
      cents.push(points[pick]);
    }
    return copyPts(cents);
  }
  function bestOfRestarts(points, k, seed, times = 20) {
    if (points.length < k) return Infinity;
    const rng = seeded(seed);
    let best = Infinity;
    for (let t = 0; t < times; t++) best = Math.min(best, lloyd(points, forgy(points, k, rng)));
    return best;
  }
  /** 產生幾團聚在一起的點。centers 可以指定每一團的中心。 */
  function blobs(groups, n, rng, centers) {
    const C = centers ? copyPts(centers) : [];
    let tries = 0;
    while (C.length < groups) {
      const c = { x: 1.3 + rng() * 7.4, y: 1.1 + rng() * 3.8 };
      if (C.every((q) => d2(q, c) > 7) || ++tries > 300) C.push(c);
    }
    const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
    const pts = [];
    for (let i = 0; i < n; i++) {
      const c = C[i % C.length];
      const gx = (rng() + rng() + rng() - 1.5) * 1.0, gy = (rng() + rng() + rng() - 1.5) * 0.8;
      pts.push({ x: clamp(Math.round((c.x + gx) * 10) / 10, 0.2, 9.8), y: clamp(Math.round((c.y + gy) * 10) / 10, 0.2, 5.8) });
    }
    return pts;
  }
  /** 示範「起點不好」：三團點，卻有兩個中心擠在同一團裡。 */
  function badScenario() {
    const points = blobs(3, 18, seeded(7), [{ x: 2, y: 4.3 }, { x: 6.4, y: 1.3 }, { x: 8.6, y: 4.1 }]);
    return { points, init: [{ x: 1.5, y: 4.7 }, { x: 2.5, y: 3.9 }, { x: 7.5, y: 2.7 }] };
  }

  function kmeansFrames(points, init, opts = {}) {
    const k = init.length, F = [];
    let cents = copyPts(init), assign = points.map(() => -1);
    const snap = (o) => F.push({ pts: points, cents: copyPts(cents), assign: assign.slice(), ...o });
    const sizes = () => listJoin(cents.map((_, j) => `${KM_NAMES[j]}群 ${assign.filter((a) => a === j).length} 個`));
    const drop = (a, b) => (num(a) === num(b) ? `維持在 ${num(b)}` : `從 ${num(a)} 降到 ${num(b)}`);
    if (points.length < k) {
      snap({ line: 0, msg: `現在只有 ${points.length} 個點，比要分的群數 k = ${k} 還少，沒辦法分。點一下畫面多加幾個點，再試一次吧。` });
      return F;
    }
    snap({ line: 1, msg: `畫面上有 ${points.length} 個點，還沒有分組（灰色）。我們想把它們分成 k = ${k} 群。有黑框的菱形是 ${k} 個起始中心，它們是隨便挑的，位置不一定好，不過沒關係，接下來會一輪一輪地修正。` });
    let obj = 0, rounds = 0;
    for (let it = 1; it <= 60; it++) {
      const next = points.map((p) => nearest(p, cents));
      const moved = [];
      next.forEach((a, i) => { if (a !== assign[i]) moved.push(i); });
      if (!moved.length) {
        snap({ line: 9, spokes: true, msg: `第 ${it} 輪的「分配」：每個點重新找最近的中心，結果沒有任何一個點需要換組。組別不變，平均位置也不會變，所以中心不會再移動，演算法可以停下來了。` });
        break;
      }
      rounds = it;
      assign = next;
      const nObj = objective(points, cents, assign);
      snap({
        line: 7, spokes: true, flash: moved,
        msg: it === 1
          ? `第 1 輪的「分配」：每個點都去找離自己最近的中心，染上那個中心的顏色（細線連到它選的中心）。現在${sizes()}。每個點到自己中心的「距離平方」加起來是 ${num(nObj)}，這就是 k-means 想要讓它變小的目標值。`
          : `第 ${it} 輪的「分配」：中心搬家之後，有 ${moved.length} 個點發現別的中心更近，換了組（外面多一圈黑框的點）。現在${sizes()}。每個點都換到更近的中心，距離平方只會變小，所以目標值${drop(obj, nObj)}。`,
      });
      obj = nObj;
      const old = cents;
      cents = means(points, assign, cents);
      const empty = cents.map((_, j) => j).filter((j) => !assign.includes(j));
      let far = 0;
      cents.forEach((c, j) => { if (d2(c, old[j]) > d2(cents[far], old[far])) far = j; });
      const nObj2 = objective(points, cents, assign);
      const emptyNote = empty.length ? `${listJoin(empty.map((j) => KM_NAMES[j] + '群'))}這一輪沒有分到任何點，它的中心就先留在原地。` : '';
      snap({
        line: 14, from: old,
        msg: `第 ${it} 輪的「更新」：把每個中心搬到自己這一群所有點的平均位置（虛線是搬家的路線），例如${KM_NAMES[far]}群的中心從 ${pt(old[far])} 搬到 ${pt(cents[far])}。對一群點來說，平均位置正是讓距離平方和最小的那一點，所以目標值${drop(obj, nObj2)}。${emptyNote}`,
      });
      obj = nObj2;
    }
    let end = `完成了！經過 ${rounds} 輪的分配與更新，最後${sizes()}，目標值是 ${num(obj)}。`;
    if (opts.best != null && Number.isFinite(opts.best)) {
      end += opts.best < obj - 0.005
        ? `不過這不一定是最好的分法：換 20 組隨機起點重跑，找到的最小目標值是 ${num(opts.best)}。k-means 只保證停在「局部最好」的地方，起點會影響結果，所以實務上常常多跑幾次、留下最好的那一次。`
        : `換 20 組隨機起點重跑，也沒有找到更小的目標值，這一次的起點運氣不錯。`;
    }
    snap({ line: 0, msg: end });
    return F;
  }

  function kmeansRenderer(svg) {
    const layer = V.svg('g', {}, svg);
    return (f) => {
      layer.replaceChildren();
      V.svg('rect', { x: 4, y: 4, width: KW - 8, height: KH - 8, rx: 14, style: 'fill: none; stroke: var(--line, #ddd); stroke-width: 1.5' }, layer);
      const color = (j) => (j >= 0 ? KM_COLORS[j] : 'var(--muted, #888)');
      if (f.from) {
        f.cents.forEach((c, j) => {
          V.svg('line', { x1: kx(f.from[j].x), y1: ky(f.from[j].y), x2: kx(c.x), y2: ky(c.y), style: 'stroke: var(--ink, #333); stroke-width: 2; stroke-dasharray: 5 4; opacity: 0.55' }, layer);
          V.svg('polygon', { points: diamond(kx(f.from[j].x), ky(f.from[j].y), 8), style: `fill: none; stroke: ${color(j)}; stroke-width: 2; stroke-dasharray: 3 3` }, layer);
        });
      }
      if (f.spokes) {
        f.pts.forEach((p, i) => {
          const j = f.assign[i];
          if (j < 0) return;
          V.svg('line', { x1: kx(p.x), y1: ky(p.y), x2: kx(f.cents[j].x), y2: ky(f.cents[j].y), style: `stroke: ${color(j)}; stroke-width: 1.2; opacity: 0.4` }, layer);
        });
      }
      const flash = new Set(f.flash || []);
      f.pts.forEach((p, i) => {
        const j = f.assign[i];
        const hot = flash.has(i);
        V.svg('circle', {
          cx: kx(p.x), cy: ky(p.y), r: hot ? 8 : 6.5,
          style: `fill: ${color(j)}; opacity: ${j < 0 ? 0.45 : 0.9}; stroke: ${hot ? 'var(--ink, #222)' : 'var(--surface, #fff)'}; stroke-width: ${hot ? 2.5 : 1.5}`,
        }, layer);
      });
      f.cents.forEach((c, j) => {
        V.svg('polygon', { points: diamond(kx(c.x), ky(c.y), 13), style: `fill: ${color(j)}; stroke: var(--ink, #222); stroke-width: 2.5` }, layer);
      });
    };
  }
  const diamond = (x, y, s) => `${x},${y - s} ${x + s},${y} ${x},${y + s} ${x - s},${y}`;

  function setupKmeans(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    const svg = V.svg('svg', { viewBox: `0 0 ${KW} ${KH}`, role: 'img', 'aria-label': '平面上的點與 k 個中心，點一下畫面可以加入新的點' });
    svg.style.cursor = 'crosshair';
    stage.replaceChildren(svg);
    const player = V.mount(fig, () => kmeansRenderer(svg), [
      ['key', '藍群'], ['swap', '紅群'], ['sorted', '綠群'], ['pivot', '紫群'], ['dim', '還沒分組'],
    ]);
    let k = 3, points = [], init = [];
    const run = () => player.load(kmeansFrames(points, init, { best: bestOfRestarts(points, k, 2026) }));
    const reseed = () => { init = points.length >= k ? forgy(points, k, seeded(newSeed())) : []; run(); };
    const newPoints = () => { points = blobs(k, V.narrow() ? 4 * k + 3 : 6 * k + 3, seeded(newSeed())); reseed(); };

    const kSel = V.el('select');
    [2, 3, 4].forEach((v) => kSel.append(option(v, String(v))));
    kSel.value = '3';
    kSel.addEventListener('change', () => { k = +kSel.value; reseed(); });

    svg.addEventListener('click', (e) => {
      const r = svg.getBoundingClientRect();
      if (!r.width || points.length >= 45) return;
      const vx = ((e.clientX - r.left) * KW) / r.width, vy = ((e.clientY - r.top) * KH) / r.height;
      const x = Math.round(((vx - KX0) / KS) * 10) / 10, y = Math.round(((KY0 - vy) / KS) * 10) / 10;
      if (x < 0 || x > 10 || y < 0 || y > 6) return;
      points = points.concat([{ x, y }]);
      if (init.length !== k) init = points.length >= k ? forgy(points, k, seeded(newSeed())) : [];
      run();
    });

    player.extra.append(
      V.field('群數 k', kSel),
      V.button('換一組點', newPoints),
      V.button('重新隨機挑起點', reseed),
      V.button('用 k-means++ 挑起點', () => { init = points.length >= k ? kmeansPP(points, k, seeded(newSeed())) : []; run(); }),
      V.button('不好的起點（示範）', () => {
        const s = badScenario();
        k = 3;
        kSel.value = '3';
        points = s.points;
        init = s.init;
        run();
      }),
    );
    newPoints();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 梯度下降                                                         */
  /* ------------------------------------------------------------------ */
  const GD_FUNCS = {
    bowl: { label: '寬寬的碗', formula: 'f(x) = (x − 3)² + 1', f: (x) => (x - 3) ** 2 + 1, df: (x) => 2 * (x - 3), lo: -2, hi: 8, x0: -1, curv: 2 },
    steep: { label: '又窄又陡的碗', formula: 'f(x) = 4(x − 1)² + 0.5', f: (x) => 4 * (x - 1) ** 2 + 0.5, df: (x) => 8 * (x - 1), lo: -2, hi: 4, x0: -1.5, curv: 8 },
    wells: { label: '兩個山谷（不是凸函數）', formula: 'f(x) = (x² − 4)² ÷ 4 + x', f: (x) => (x * x - 4) ** 2 / 4 + x, df: (x) => x * (x * x - 4) + 1, lo: -3, hi: 3, x0: 0.5, curv: 6.4 },
  };

  function gdFrames(key, eta, x0, maxSteps = 30) {
    const fn = GD_FUNCS[key], F = [], xs = [x0];
    const snap = (o) => F.push({ fn: key, xs: xs.slice(), ...o });
    snap({ line: 1, msg: `我們想找 ${fn.formula} 的最低點。從 x = ${num(x0)} 出發，這裡的高度是 f(x) = ${big(fn.f(x0))}。學習率 η = ${num(eta, 3)}，意思是每一步要走「斜率 × η」這麼遠。灰色虛線是腳下的切線，它的傾斜程度就是斜率。` });
    let x = x0, status = 'max', crosses = 0, nextX = 0;
    const g0 = Math.abs(fn.df(x0));
    for (let s = 1; s <= maxSteps; s++) {
      const g = fn.df(x);
      if (Math.abs(g) < 1e-3) { status = 'done'; break; }
      const nx = x - eta * g;
      if (!Number.isFinite(nx) || Math.abs(nx) > 1e6 || !Number.isFinite(fn.f(nx))) { status = 'diverge'; nextX = nx; break; }
      xs.push(nx);
      const g2 = fn.df(nx), fx = fn.f(x), fnx = fn.f(nx);
      const notes = [];
      if (g2 !== 0 && Math.sign(g2) !== Math.sign(g)) {
        crosses++;
        const ratio = Math.abs(g2) / Math.abs(g);
        notes.push(ratio > 1 + 1e-9
          ? '這一步跨過了谷底，而且落點的坡比剛才還陡：步伐太大了，再這樣下去會越跳越遠。'
          : ratio > 1 - 1e-9
            ? '這一步跨過了谷底，落點的坡和剛才一樣陡：步伐剛好大到會在谷底兩邊來回跳。'
            : '這一步跨過了谷底、跑到另一邊，不過離谷底更近了，接下來會左右擺盪著慢慢收斂。');
      }
      if (fnx > fx) notes.push('高度反而變高了！');
      if (nx < fn.lo || nx > fn.hi) notes.push('新的位置已經跑出畫面了。');
      snap({
        line: 6,
        msg: `第 ${s} 步：在 x = ${big(x)}，斜率 f′(x) = ${big(g)}，${g > 0 ? '是正的，代表往右會變高，所以往左走' : '是負的，代表往左會變高，所以往右走'}。新的 x = ${big(x)} − ${num(eta, 3)} × (${big(g)}) = ${big(nx)}，高度從 ${big(fx)} 變成 ${big(fnx)}。${notes.join('')}`,
      });
      x = nx;
    }
    const steps = xs.length - 1, gEnd = Math.abs(fn.df(x)), fEnd = fn.f(x);
    const limit = `對「處處彎曲程度 f″ = ${fn.curv}」的碗來說，η 要小於 2 ÷ ${fn.curv} = ${num(2 / fn.curv, 3)} 才會收斂。`;
    let end;
    if (status === 'done') {
      end = steps
        ? `斜率已經非常接近 0（|f′(x)| < 0.001），所以停在 x ≈ ${num(x, 3)}，高度 f(x) ≈ ${num(fEnd, 3)}，總共走了 ${steps} 步。`
        : `起點的斜率就已經是 0 了：x = ${num(x, 3)} 剛好站在谷底，一步都不用走。`;
      if (key === 'wells') {
        end += x > 0
          ? '不過這是右邊比較淺的山谷（局部最低點），左邊 x ≈ −2.11 那裡還有更低的谷底，高度大約 −2.06。梯度下降只看得到腳下的坡度，在不是凸函數的地形上，可能停在不是最低的地方。試著把起點改成 −0.5 看看。'
          : '這剛好是最低的那個谷底。不過這要歸功於起點：從 x = 0.5 出發的話，就會掉進右邊那個比較淺的山谷。';
      } else {
        end += '這個函數是凸的（像一個碗），只有一個谷底，所以找到的就是全域最低點。';
      }
    } else if (status === 'diverge' || gEnd > g0 * 1.5) {
      const where = status === 'diverge' ? `x 已經跑到 ${big(x)}，下一步更會跳到 ${big(nextX)}` : `走了 ${steps} 步，x 已經跑到 ${big(x)}`;
      end = `${where}：每一步都跨得比上一步更遠，越來越偏離谷底，這就叫做「發散」。學習率太大了，請把 η 調小一點再試試。${key === 'wells' ? '' : limit}`;
    } else if (crosses >= maxSteps / 2 && gEnd >= g0 * 0.5) {
      end = `走了 ${steps} 步，x 一直在谷底的兩邊跳來跳去，沒有靠近、也沒有跑遠。這是步伐剛好大到「原地擺盪」的情況，把 η 調小一點，就能慢慢落進谷底。${key === 'wells' ? '' : limit}`;
    } else {
      end = `走了 ${steps} 步，還沒走到谷底：現在 x = ${num(x, 3)}，斜率還有 ${num(fn.df(x), 3)}。${crosses ? '它一邊在谷底兩邊擺盪、一邊慢慢靠近，只是來回跳浪費了不少步。把 η 稍微調小一點，反而能少一些擺盪、更快落進谷底。' : '每一步都朝著對的方向，只是步伐太小、走得太慢。把學習率調大一點，或是多走幾步，都能更接近最低點。'}`;
    }
    snap({ line: status === 'done' ? 4 : status === 'max' ? 7 : 0, msg: end });
    return F;
  }

  // 畫面：x 軸在下方，曲線、走過的點、目前位置與切線。
  const GW = 520, GH = 300, GL = 42, GR = 505, GT = 18, GB = 262;
  function gdRenderer(svg) {
    const layer = V.svg('g', {}, svg);
    const cache = {};
    const geom = (key) => {
      if (cache[key]) return cache[key];
      const fn = GD_FUNCS[key];
      let ymin = Infinity, ymax = -Infinity;
      const samples = [];
      for (let i = 0; i <= 200; i++) {
        const x = fn.lo + ((fn.hi - fn.lo) * i) / 200, y = fn.f(x);
        samples.push([x, y]);
        ymin = Math.min(ymin, y);
        ymax = Math.max(ymax, y);
      }
      const pad = (ymax - ymin) * 0.08;
      ymin -= pad;
      ymax += pad;
      const X = (x) => GL + ((x - fn.lo) * (GR - GL)) / (fn.hi - fn.lo);
      const Y = (y) => GB - ((y - ymin) * (GB - GT)) / (ymax - ymin);
      cache[key] = { fn, X, Y, ymin, ymax, curve: samples.map(([x, y]) => `${X(x).toFixed(1)},${Y(y).toFixed(1)}`).join(' ') };
      return cache[key];
    };
    return (f) => {
      const { fn, X, Y, ymin, ymax, curve } = geom(f.fn);
      layer.replaceChildren();
      const cx = (x) => Math.max(GL, Math.min(GR, X(x)));
      const cy = (y) => Math.max(GT, Math.min(GB, Y(Math.max(ymin, Math.min(ymax, y)))));
      V.svg('line', { x1: GL, y1: GB, x2: GR, y2: GB, style: 'stroke: var(--line-strong, #bbb); stroke-width: 1.5' }, layer);
      for (let t = Math.ceil(fn.lo); t <= fn.hi; t++) {
        V.svg('line', { x1: X(t), y1: GB, x2: X(t), y2: GB + 5, style: 'stroke: var(--line-strong, #bbb)' }, layer);
        const lab = V.svg('text', { x: X(t), y: GB + 20, 'text-anchor': 'middle', style: 'fill: var(--muted, #777); font-size: 12px' }, layer);
        lab.textContent = String(t).replace('-', '−');
      }
      const name = V.svg('text', { x: GL + 6, y: GT + 12, style: 'fill: var(--muted, #777); font-size: 13px' }, layer);
      name.textContent = fn.formula;
      V.svg('polyline', { points: curve, style: 'fill: none; stroke: var(--accent, #0a6cff); stroke-width: 3; stroke-linejoin: round' }, layer);
      const xs = f.xs, cur = xs[xs.length - 1];
      // 切線：顯示「腳下的斜率」
      const g = fn.df(cur);
      let half = (fn.hi - fn.lo) * 0.09;
      // 切線太陡時縮短一點，讓它留在圖的範圍裡
      while (half > 0.01 && Math.abs(g * half) > (ymax - ymin) * 0.3) half /= 2;
      if (cur >= fn.lo && cur <= fn.hi && Number.isFinite(g)) {
        const ya = fn.f(cur) - g * half, yb = fn.f(cur) + g * half;
        V.svg('line', { x1: X(cur - half), y1: Y(ya), x2: X(cur + half), y2: Y(yb), style: 'stroke: var(--muted, #777); stroke-width: 2; stroke-dasharray: 6 4' }, layer);
      }
      for (let i = 1; i < xs.length; i++) {
        V.svg('line', { x1: cx(xs[i - 1]), y1: cy(fn.f(xs[i - 1])), x2: cx(xs[i]), y2: cy(fn.f(xs[i])), style: 'stroke: var(--c-current, #ff9500); stroke-width: 2; opacity: 0.8' }, layer);
      }
      xs.forEach((x, i) => {
        const last = i === xs.length - 1;
        V.svg('circle', {
          cx: cx(x), cy: cy(fn.f(x)), r: last ? 8 : 4.5,
          style: last ? 'fill: var(--c-swap, #ff453a); stroke: var(--surface, #fff); stroke-width: 2' : 'fill: var(--c-compare, #ffc21a); stroke: var(--surface, #fff); stroke-width: 1',
        }, layer);
      });
      if (cur < fn.lo || cur > fn.hi || fn.f(cur) > ymax) {
        const t = V.svg('text', { x: cx(cur) + (cur > fn.hi ? -8 : 8), y: GT + 30, 'text-anchor': cur > fn.hi ? 'end' : 'start', style: 'fill: var(--c-swap, #ff453a); font-size: 13px; font-weight: 600' }, layer);
        t.textContent = `${cur > fn.hi ? '' : '← '}x = ${big(cur)} 已經跑出畫面${cur > fn.hi ? ' →' : ''}`;
      }
    };
  }

  function setupGradient(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    const svg = V.svg('svg', { viewBox: `0 0 ${GW} ${GH}`, role: 'img', 'aria-label': '函數曲線，以及梯度下降一步一步走過的位置' });
    stage.replaceChildren(svg);
    const player = V.mount(fig, () => gdRenderer(svg), [['compare', '走過的位置'], ['swap', '目前的位置'], ['current', '每一步的移動']]);

    let key = 'bowl', eta = 0.3, x0 = GD_FUNCS.bowl.x0;
    const fnSel = V.el('select');
    Object.keys(GD_FUNCS).forEach((k) => fnSel.append(option(k, GD_FUNCS[k].label)));
    fnSel.style.width = 'auto';
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '0.005';
    slider.max = '1.2';
    slider.step = '0.005';
    slider.value = String(eta);
    slider.style.cssText = 'width: 9rem; padding: 0; border: 0; background: none;';
    slider.setAttribute('aria-label', '學習率 η');
    const out = V.el('output', null, num(eta, 3));
    const start = V.el('input');
    start.type = 'number';
    start.step = '0.5';
    start.value = String(x0);

    const run = (toEnd) => {
      const frames = gdFrames(key, eta, x0);
      player.load(frames);
      if (toEnd) player.go(frames.length - 1);
    };
    const setEta = (v) => { eta = v; slider.value = String(v); out.textContent = num(v, 3); };
    fnSel.addEventListener('change', () => {
      key = fnSel.value;
      x0 = GD_FUNCS[key].x0;
      start.value = String(x0);
      setEta(Math.round((0.6 / GD_FUNCS[key].curv) * 200) / 200);
      run(false);
    });
    slider.addEventListener('input', () => { setEta(+slider.value); run(true); });
    start.addEventListener('change', () => {
      const v = parseFloat(start.value);
      if (Number.isNaN(v)) return;
      const fn = GD_FUNCS[key];
      x0 = Math.max(fn.lo, Math.min(fn.hi, v));
      start.value = String(x0);
      run(false);
    });
    const etaField = V.field('學習率 η', slider);
    etaField.append(out);
    const preset = (label, factor) => V.button(label, () => {
      setEta(Math.max(0.005, Math.round(((factor * 2) / GD_FUNCS[key].curv) * 200) / 200));
      run(false);
    });
    player.extra.append(
      V.field('函數', fnSel), etaField, V.field('起點 x₀', start),
      preset('步伐太小', 0.04), preset('步伐剛好', 0.3), preset('左右擺盪', 0.85), preset('步伐太大', 1.08),
    );
    run(false);
  }

  /* ------------------------------------------------------------------ */
  /* 3. 加權多數（向專家學習）                                            */
  /* ------------------------------------------------------------------ */
  const WM_NAMES = ['天氣 App', '氣象阿伯', '膝蓋痠痛', '擲硬幣', '隔壁貓咪'];
  const WM_RELIAB = [0.85, 0.75, 0.65, 0.5, 0.35];
  const WX = ['晴', '雨'];

  function wmData(T, reliab, rng) {
    const truth = [], preds = reliab.map(() => []);
    for (let t = 0; t < T; t++) {
      const y = rng() < 0.5 ? 1 : 0;
      truth.push(y);
      reliab.forEach((p, i) => preds[i].push(rng() < p ? y : 1 - y));
    }
    return { truth, preds, reliab: reliab.slice() };
  }
  const fmtW = (w) => (w === 0 ? '0' : w >= 0.0001 ? num(w, 4) : '≈ 0');

  function wmFrames(data, beta, names) {
    const n = names.length, T = data.truth.length, F = [];
    const w = names.map(() => 1), wrong = names.map(() => 0), guesses = [];
    let ours = 0;
    const rowLabels = names.concat(['我們（加權多數）', '實際天氣']);
    const colLabels = Array.from({ length: T }, (_, t) => `第${t + 1}天`).concat(['錯幾次', '權重']);
    // shown：已經顯示預測的天數；revealed：已經揭曉答案的天數
    const snap = (shown, revealed, extra, o) => {
      const grid = [], states = {};
      for (let i = 0; i < n; i++) {
        const row = [];
        for (let t = 0; t < T; t++) {
          row.push(t < shown ? WX[data.preds[i][t]] : null);
          if (t < revealed) states[`${i},${t}`] = data.preds[i][t] === data.truth[t] ? 'good' : 'bad';
          else if (t < shown) states[`${i},${t}`] = 'compare';
        }
        row.push(wrong[i], fmtW(w[i]));
        grid.push(row);
      }
      const us = [], truthRow = [];
      for (let t = 0; t < T; t++) {
        us.push(t < shown ? WX[guesses[t]] : null);
        truthRow.push(t < revealed ? WX[data.truth[t]] : null);
        if (t < revealed) {
          states[`${n},${t}`] = guesses[t] === data.truth[t] ? 'good' : 'bad';
          states[`${n + 1},${t}`] = 'found';
        } else if (t < shown) states[`${n},${t}`] = 'key';
      }
      us.push(ours, `W = ${fmtW(w.reduce((s, v) => s + v, 0))}`);
      truthRow.push(null, null);
      grid.push(us, truthRow);
      (extra || []).forEach((i) => { states[`${i},${T + 1}`] = 'changed'; });
      F.push({ grid, states, rowLabels, colLabels, colStates: shown > revealed ? { [shown - 1]: 'compare' } : {}, ...o });
    };
    const reliabText = listJoin(names.map((nm, i) => `${nm}（大約 ${Math.round(data.reliab[i] * 100)}% 的時候說對）`));
    snap(0, 0, null, { line: 2, msg: `${n} 位「專家」每天都會預測明天是晴天還是雨天：${reliabText}。這些準確率只有出題的我們知道，演算法並不知道誰比較準。所以一開始，每位專家的權重都是 1。` });
    for (let t = 0; t < T; t++) {
      let rain = 0, sun = 0;
      const rainers = [], suners = [];
      for (let i = 0; i < n; i++) {
        if (data.preds[i][t] === 1) { rain += w[i]; rainers.push(names[i]); } else { sun += w[i]; suners.push(names[i]); }
      }
      const guess = rain >= sun ? 1 : 0;
      guesses.push(guess);
      const side = (who, sum, word) => (who.length ? `說「${word}」的是${listJoin(who)}（權重${who.length > 1 ? '合計' : ''} ${fmtW(sum)}）` : `沒有人說「${word}」`);
      const tie = rain === sun ? '兩邊一樣重，我們約定這時候說「雨」' : `「${WX[guess]}」那一邊比較重`;
      snap(t + 1, t, null, { line: 8, msg: `第 ${t + 1} 天：${side(rainers, rain, '雨')}，${side(suners, sun, '晴')}。${tie}，所以我們預測「${WX[guess]}」。` });
      const y = data.truth[t];
      if (guess !== y) ours++;
      const losers = [];
      let example = '';
      for (let i = 0; i < n; i++) {
        if (data.preds[i][t] !== y) {
          const before = w[i];
          w[i] *= beta;
          wrong[i]++;
          losers.push(i);
          if (!example) example = `（例如${names[i]}${/[A-Za-z]$/.test(names[i]) ? ' ' : ''}從 ${fmtW(before)} 變成 ${fmtW(w[i])}）`;
        }
      }
      snap(t + 1, t + 1, losers, {
        line: losers.length ? 13 : guess !== y ? 10 : 9,
        msg: `答案揭曉：第 ${t + 1} 天是「${WX[y]}」。我們${guess === y ? '猜對了' : '猜錯了'}，到目前為止總共錯 ${ours} 次。${losers.length ? `說錯的${listJoin(losers.map((i) => names[i]))}，權重${losers.length > 1 ? '都' : ''}乘上 β = ${beta}${losers.length > 1 ? example : `，從 ${example.slice(example.indexOf('從 ') + 2, -1)}`}。` : '所有專家都說對了，權重都不用變。'}`,
      });
    }
    let best = 0, top = 0;
    for (let i = 1; i < n; i++) {
      if (wrong[i] < wrong[best]) best = i;
      if (w[i] > w[top]) top = i;
    }
    const bound = (wrong[best] * Math.log(1 / beta) + Math.log(n)) / Math.log(2 / (1 + beta));
    snap(T, T, null, {
      line: 0,
      msg: `${T} 天結束了！我們總共猜錯 ${ours} 次；事後看來最準的是「${names[best]}」，錯了 ${wrong[best]} 次。理論保證：不管天氣怎麼變、專家怎麼亂說，加權多數的錯誤次數都不會超過（m* × ln(1/β) + ln n）÷ ln(2/(1+β)) ≈ ${num(bound, 1)} 次（m* 是最準專家的錯誤次數 ${wrong[best]}，n = ${n}）。現在權重最大的是「${names[top]}」：演算法事先不知道誰準，卻靠著「說錯就打折」自己學會了該相信誰。`,
    });
    return F;
  }

  function setupWeighted(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: '專家＼日子' }), [
      ['compare', '今天的預測'], ['key', '我們的預測'], ['good', '說對'], ['bad', '說錯'], ['found', '實際天氣'], ['changed', '剛剛打折的權重'],
    ]);
    let beta = 0.5, reliab = WM_RELIAB.slice(), data = null;
    const T = () => (V.narrow() ? 7 : 10);
    const run = () => player.load(wmFrames(data, beta, WM_NAMES));
    const fresh = () => { data = wmData(T(), reliab, seeded(newSeed())); run(); };
    const bSel = V.el('select');
    [[0.5, '0.5（說錯就砍半）'], [0.75, '0.75'], [0.9, '0.9（溫和地打折）']].forEach(([v, t]) => bSel.append(option(v, t)));
    bSel.value = '0.5';
    bSel.style.width = 'auto';
    bSel.addEventListener('change', () => { beta = +bSel.value; run(); });
    player.extra.append(
      V.field('打折比例 β', bSel),
      V.button('換一批天氣', fresh),
      V.button('有一位幾乎不會錯的專家', () => { reliab = [0.97, 0.55, 0.5, 0.5, 0.45]; fresh(); }),
      V.button('大家都普普通通', () => { reliab = [0.62, 0.6, 0.6, 0.58, 0.55]; fresh(); }),
      V.button('恢復預設的專家', () => { reliab = WM_RELIAB.slice(); fresh(); }),
    );
    fresh();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch33-kmeans', setupKmeans, () => {
    const pts = blobs(3, 18, seeded(1));
    const bad = badScenario();
    const dup = [{ x: 1, y: 1 }, { x: 1, y: 1 }, { x: 5, y: 5 }, { x: 5.2, y: 4.8 }];
    return [
      kmeansFrames(pts, forgy(pts, 3, seeded(2)), { best: bestOfRestarts(pts, 3, 2026) }),
      kmeansFrames(pts, kmeansPP(pts, 2, seeded(3)), { best: bestOfRestarts(pts, 2, 2026) }),
      kmeansFrames(bad.points, bad.init, { best: bestOfRestarts(bad.points, 3, 2026) }),
      kmeansFrames(dup, [{ x: 1, y: 1 }, { x: 1, y: 1 }]),
      kmeansFrames(dup.slice(0, 1), [{ x: 1, y: 1 }, { x: 2, y: 2 }]),
    ];
  });
  V.register('ch33-gradient-descent', setupGradient, () => [
    gdFrames('bowl', 0.3, -1), gdFrames('bowl', 0.02, -1), gdFrames('bowl', 0.85, -1),
    gdFrames('bowl', 1, -1), gdFrames('bowl', 1.2, -1), gdFrames('steep', 0.3, -1.5),
    gdFrames('wells', 0.1, 0.5), gdFrames('wells', 0.1, -0.5), gdFrames('wells', 0.6, 2.5), gdFrames('bowl', 0.5, 3),
  ]);
  V.register('ch33-weighted-majority', setupWeighted, () => [
    wmFrames(wmData(10, WM_RELIAB, seeded(3)), 0.5, WM_NAMES),
    wmFrames(wmData(7, [0.97, 0.55, 0.5, 0.5, 0.45], seeded(4)), 0.9, WM_NAMES),
    wmFrames(wmData(1, WM_RELIAB, seeded(5)), 0.75, WM_NAMES),
  ]);
})();
