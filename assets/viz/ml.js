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
  // 英文的清單寫成「A, B and C」，中文、日文用頓號
  const listJoin = (a) => (V.lang === 'en' && a.length > 1 ? `${a.slice(0, -1).join(', ')} and ${a[a.length - 1]}` : a.join(V.L('、', ', ', '、')));
  const option = (value, text) => { const o = V.el('option', null, text); o.value = String(value); return o; };

  /* ------------------------------------------------------------------ */
  /* 1. k-means                                                          */
  /* ------------------------------------------------------------------ */
  // 資料座標：x 在 0～10、y 在 0～6。畫面座標：每 1 單位 48 像素。
  const KW = 520, KH = 330, KS = 48, KX0 = 20, KY0 = 310;
  const kx = (x) => KX0 + x * KS, ky = (y) => KY0 - y * KS;
  const KM_COLORS = ['var(--c-key, #0a84ff)', 'var(--c-swap, #ff453a)', 'var(--c-sorted, #30c35a)', 'var(--c-pivot, #b05de0)'];
  const KM_NAMES = [V.L('藍', 'blue', '青'), V.L('紅', 'red', '赤'), V.L('綠', 'green', '緑'), V.L('紫', 'purple', '紫')];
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
    const sizes = () => listJoin(cents.map((_, j) => {
      const c = assign.filter((a) => a === j).length;
      return V.L(`${KM_NAMES[j]}群 ${c} 個`, `${c} in ${KM_NAMES[j]}`, `${KM_NAMES[j]}グループ ${c} 個`);
    }));
    const drop = (a, b) => (num(a) === num(b)
      ? V.L(`維持在 ${num(b)}`, `stays at ${num(b)}`, `${num(b)} のままです`)
      : V.L(`從 ${num(a)} 降到 ${num(b)}`, `drops from ${num(a)} to ${num(b)}`, `${num(a)} から ${num(b)} に下がりました`));
    if (points.length < k) {
      snap({ line: 0, msg: V.L(`現在只有 ${points.length} 個點，比要分的群數 k = ${k} 還少，沒辦法分。點一下畫面多加幾個點，再試一次吧。`,
        `There ${points.length === 1 ? 'is only 1 point' : `are only ${points.length} points`}, fewer than the number of groups k = ${k}, so they can't be split up. Click the picture to add a few more points, then try again.`,
        `いまは点が ${points.length} 個しかなく、分けたいグループ数 k = ${k} より少ないので分けられません。画面をクリックして点を何個か足してから、もう一度試してみましょう。`) });
      return F;
    }
    snap({ line: 1, msg: V.L(`畫面上有 ${points.length} 個點，還沒有分組（灰色）。我們想把它們分成 k = ${k} 群。有黑框的菱形是 ${k} 個起始中心，它們是隨便挑的，位置不一定好，不過沒關係，接下來會一輪一輪地修正。`,
      `There are ${points.length} points on the screen, not yet in any group (gray). We want to split them into k = ${k} groups. The diamonds with black outlines are the ${k} starting centers. They were picked at random, so their positions may not be great, but that's okay: we'll fix them round by round.`,
      `画面には ${points.length} 個の点があり、まだグループ分けされていません（灰色）。これを k = ${k} グループに分けます。黒い枠のひし形が ${k} 個の初期中心です。適当に選んだので位置はよくないかもしれませんが、大丈夫。これから 1 回ずつ直していきます。`) });
    let obj = 0, rounds = 0;
    for (let it = 1; it <= 60; it++) {
      const next = points.map((p) => nearest(p, cents));
      const moved = [];
      next.forEach((a, i) => { if (a !== assign[i]) moved.push(i); });
      if (!moved.length) {
        snap({ line: 9, spokes: true, msg: V.L(`第 ${it} 輪的「分配」：每個點重新找最近的中心，結果沒有任何一個點需要換組。組別不變，平均位置也不會變，所以中心不會再移動，演算法可以停下來了。`,
          `Round ${it}, "assignment": every point looks for its nearest center again, and not a single point needs to switch groups. The groups don't change, so the averages don't change either, which means the centers won't move anymore. The algorithm can stop.`,
          `${it} 回目の「割り当て」：どの点も最も近い中心を探し直しましたが、グループを変える点は 1 つもありませんでした。グループが変わらなければ平均の位置も変わらないので、中心はもう動きません。アルゴリズムはここで止まれます。`) });
        break;
      }
      rounds = it;
      assign = next;
      const nObj = objective(points, cents, assign);
      snap({
        line: 7, spokes: true, flash: moved,
        msg: it === 1
          ? V.L(`第 1 輪的「分配」：每個點都去找離自己最近的中心，染上那個中心的顏色（細線連到它選的中心）。現在${sizes()}。每個點到自己中心的「距離平方」加起來是 ${num(nObj)}，這就是 k-means 想要讓它變小的目標值。`,
            `Round 1, "assignment": every point finds its nearest center and takes on that center's color (a thin line connects it to the center it chose). Now there are ${sizes()}. Adding up each point's "squared distance" to its own center gives ${num(nObj)}; that's the objective k-means wants to make small.`,
            `1 回目の「割り当て」：どの点も自分に最も近い中心を探し、その中心の色に染まります（細い線が、選んだ中心につながっています）。いまは${sizes()}です。各点から自分の中心までの「距離の 2 乗」を合計すると ${num(nObj)} で、これが k-means が小さくしたい目標値です。`)
          : V.L(`第 ${it} 輪的「分配」：中心搬家之後，有 ${moved.length} 個點發現別的中心更近，換了組（外面多一圈黑框的點）。現在${sizes()}。每個點都換到更近的中心，距離平方只會變小，所以目標值${drop(obj, nObj)}。`,
            `Round ${it}, "assignment": after the centers moved, ${moved.length === 1 ? '1 point found' : `${moved.length} points found`} that another center is closer and switched groups (the points with an extra black ring). Now there are ${sizes()}. Every point moved to a closer center, so the squared distances can only shrink, and the objective ${drop(obj, nObj)}.`,
            `${it} 回目の「割り当て」：中心が引っ越したので、${moved.length} 個の点が別の中心のほうが近いことに気づき、グループを変えました（黒い輪が付いた点）。いまは${sizes()}です。どの点もより近い中心に移ったので、距離の 2 乗は小さくなるだけです。だから目標値は${drop(obj, nObj)}。`),
      });
      obj = nObj;
      const old = cents;
      cents = means(points, assign, cents);
      const empty = cents.map((_, j) => j).filter((j) => !assign.includes(j));
      let far = 0;
      cents.forEach((c, j) => { if (d2(c, old[j]) > d2(cents[far], old[far])) far = j; });
      const nObj2 = objective(points, cents, assign);
      const emptyNote = empty.length ? V.L(`${listJoin(empty.map((j) => KM_NAMES[j] + '群'))}這一輪沒有分到任何點，它的中心就先留在原地。`,
        empty.length === 1 ? ` The ${KM_NAMES[empty[0]]} group got no points this round, so its center stays where it is for now.`
          : ` The ${listJoin(empty.map((j) => KM_NAMES[j]))} groups got no points this round, so their centers stay where they are for now.`,
        `${listJoin(empty.map((j) => KM_NAMES[j] + 'グループ'))}にはこの回、点が 1 つも割り当てられなかったので、中心はひとまずその場に残します。`) : '';
      snap({
        line: 14, from: old,
        msg: V.L(`第 ${it} 輪的「更新」：把每個中心搬到自己這一群所有點的平均位置（虛線是搬家的路線），例如${KM_NAMES[far]}群的中心從 ${pt(old[far])} 搬到 ${pt(cents[far])}。對一群點來說，平均位置正是讓距離平方和最小的那一點，所以目標值${drop(obj, nObj2)}。${emptyNote}`,
          `Round ${it}, "update": move each center to the average position of all the points in its group (the dashed lines show the moves). For example, the ${KM_NAMES[far]} center moves from ${pt(old[far])} to ${pt(cents[far])}. For a group of points, the average position is exactly the spot that makes the sum of squared distances smallest, so the objective ${drop(obj, nObj2)}.${emptyNote}`,
          `${it} 回目の「更新」：各中心を、自分のグループの全点の平均位置へ移します（点線が引っ越しのルートです）。たとえば${KM_NAMES[far]}グループの中心は ${pt(old[far])} から ${pt(cents[far])} へ移りました。ひとまとまりの点にとって、平均位置こそが距離の 2 乗の和を最小にする点なので、目標値は${drop(obj, nObj2)}。${emptyNote}`),
      });
      obj = nObj2;
    }
    let end = V.L(`完成了！經過 ${rounds} 輪的分配與更新，最後${sizes()}，目標值是 ${num(obj)}。`,
      `Done! After ${rounds} round${rounds === 1 ? '' : 's'} of assignment and update, we end up with ${sizes()}, and the objective is ${num(obj)}.`,
      `完了です！ 割り当てと更新を ${rounds} 回くり返し、最後は${sizes()}、目標値は ${num(obj)} になりました。`);
    if (opts.best != null && Number.isFinite(opts.best)) {
      end += opts.best < obj - 0.005
        ? V.L(`不過這不一定是最好的分法：換 20 組隨機起點重跑，找到的最小目標值是 ${num(opts.best)}。k-means 只保證停在「局部最好」的地方，起點會影響結果，所以實務上常常多跑幾次、留下最好的那一次。`,
          ` But this isn't necessarily the best grouping: rerunning from 20 random starts, the smallest objective found is ${num(opts.best)}. k-means only promises to stop somewhere "locally best," and the starting centers affect the result, so in practice people often run it several times and keep the best run.`,
          `ただし、これが最善の分け方とは限りません。ランダムな初期中心 20 組でやり直すと、見つかった最小の目標値は ${num(opts.best)} でした。k-means が保証するのは「局所的に最善」な場所で止まることだけで、初期中心によって結果が変わります。だから実際には何回か実行して、いちばんよい結果を残すことがよくあります。`)
        : V.L(`換 20 組隨機起點重跑，也沒有找到更小的目標值，這一次的起點運氣不錯。`,
          ` Rerunning from 20 random starts didn't find a smaller objective either, so these starting centers were lucky.`,
          `ランダムな初期中心 20 組でやり直しても、これより小さい目標値は見つかりませんでした。今回の初期中心は運がよかったようです。`);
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
    const svg = V.svg('svg', { viewBox: `0 0 ${KW} ${KH}`, role: 'img', 'aria-label': V.L('平面上的點與 k 個中心，點一下畫面可以加入新的點', 'Points in the plane and k centers; click the picture to add a new point', '平面上の点と k 個の中心。画面をクリックすると新しい点を追加できます') });
    svg.style.cursor = 'crosshair';
    stage.replaceChildren(svg);
    const player = V.mount(fig, () => kmeansRenderer(svg), [
      ['key', V.L('藍群', 'Blue group', '青グループ')], ['swap', V.L('紅群', 'Red group', '赤グループ')], ['sorted', V.L('綠群', 'Green group', '緑グループ')],
      ['pivot', V.L('紫群', 'Purple group', '紫グループ')], ['dim', V.L('還沒分組', 'Not in a group yet', 'まだグループなし')],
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
      V.field(V.L('群數 k', 'Groups k', 'グループ数 k'), kSel),
      V.button(V.L('換一組點', 'New points', '別の点にする'), newPoints),
      V.button(V.L('重新隨機挑起點', 'New random starting centers', '初期中心を選び直す'), reseed),
      V.button(V.L('用 k-means++ 挑起點', 'Pick starts with k-means++', 'k-means++ で初期中心を選ぶ'), () => { init = points.length >= k ? kmeansPP(points, k, seeded(newSeed())) : []; run(); }),
      V.button(V.L('不好的起點（示範）', 'Bad starting centers (demo)', '悪い初期中心（デモ）'), () => {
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
    bowl: { label: V.L('寬寬的碗', 'A wide bowl', '広いお椀'), formula: 'f(x) = (x − 3)² + 1', f: (x) => (x - 3) ** 2 + 1, df: (x) => 2 * (x - 3), lo: -2, hi: 8, x0: -1, curv: 2 },
    steep: { label: V.L('又窄又陡的碗', 'A narrow, steep bowl', '狭くて急なお椀'), formula: 'f(x) = 4(x − 1)² + 0.5', f: (x) => 4 * (x - 1) ** 2 + 0.5, df: (x) => 8 * (x - 1), lo: -2, hi: 4, x0: -1.5, curv: 8 },
    wells: { label: V.L('兩個山谷（不是凸函數）', 'Two valleys (not convex)', '2 つの谷（凸関数ではない）'), formula: 'f(x) = (x² − 4)² ÷ 4 + x', f: (x) => (x * x - 4) ** 2 / 4 + x, df: (x) => x * (x * x - 4) + 1, lo: -3, hi: 3, x0: 0.5, curv: 6.4 },
  };

  function gdFrames(key, eta, x0, maxSteps = 30) {
    const fn = GD_FUNCS[key], F = [], xs = [x0];
    const snap = (o) => F.push({ fn: key, xs: xs.slice(), ...o });
    snap({ line: 1, msg: V.L(`我們想找 ${fn.formula} 的最低點。從 x = ${num(x0)} 出發，這裡的高度是 f(x) = ${big(fn.f(x0))}。學習率 η = ${num(eta, 3)}，意思是每一步要走「斜率 × η」這麼遠。灰色虛線是腳下的切線，它的傾斜程度就是斜率。`,
      `We want to find the lowest point of ${fn.formula}. We start at x = ${num(x0)}, where the height is f(x) = ${big(fn.f(x0))}. The learning rate η = ${num(eta, 3)} means each step travels "slope × η." The gray dashed line is the tangent right under your feet, and how much it tilts is the slope.`,
      `${fn.formula} の最低点を探します。x = ${num(x0)} から出発し、ここでの高さは f(x) = ${big(fn.f(x0))} です。学習率 η = ${num(eta, 3)} は、1 歩で「傾き × η」だけ進むという意味です。灰色の点線は足もとの接線で、その傾き具合が傾きです。`) });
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
          ? V.L('這一步跨過了谷底，而且落點的坡比剛才還陡：步伐太大了，再這樣下去會越跳越遠。',
            ' This step jumped over the bottom, and the slope where it landed is even steeper than before: the steps are too big, and at this rate they will fly farther and farther.',
            'この一歩は谷底を飛び越え、着地点の坂はさっきより急です。歩幅が大きすぎて、このままではどんどん遠くへ跳んでしまいます。')
          : ratio > 1 - 1e-9
            ? V.L('這一步跨過了谷底，落點的坡和剛才一樣陡：步伐剛好大到會在谷底兩邊來回跳。',
              ' This step jumped over the bottom, and the slope where it landed is just as steep as before: the steps are exactly big enough to bounce back and forth across the valley.',
              'この一歩は谷底を飛び越え、着地点の坂はさっきと同じ急さです。歩幅がちょうど、谷底の両側を行ったり来たりする大きさです。')
            : V.L('這一步跨過了谷底、跑到另一邊，不過離谷底更近了，接下來會左右擺盪著慢慢收斂。',
              " This step jumped over the bottom to the other side, but it's closer to the bottom now; from here it will zigzag back and forth and slowly converge.",
              'この一歩は谷底を飛び越えて反対側に出ましたが、谷底には近づきました。ここからは左右に振れながら、ゆっくり収束していきます。'));
      }
      if (fnx > fx) notes.push(V.L('高度反而變高了！', ' The height actually went up!', '高さがかえって上がってしまいました！'));
      if (nx < fn.lo || nx > fn.hi) notes.push(V.L('新的位置已經跑出畫面了。', ' The new position is already off the chart.', '新しい位置は画面の外に出てしまいました。'));
      snap({
        line: 6,
        msg: V.L(`第 ${s} 步：在 x = ${big(x)}，斜率 f′(x) = ${big(g)}，${g > 0 ? '是正的，代表往右會變高，所以往左走' : '是負的，代表往左會變高，所以往右走'}。新的 x = ${big(x)} − ${num(eta, 3)} × (${big(g)}) = ${big(nx)}，高度從 ${big(fx)} 變成 ${big(fnx)}。${notes.join('')}`,
          `Step ${s}: at x = ${big(x)}, the slope f′(x) = ${big(g)} is ${g > 0 ? 'positive, meaning the ground rises to the right, so we head left' : 'negative, meaning the ground rises to the left, so we head right'}. The new x = ${big(x)} − ${num(eta, 3)} × (${big(g)}) = ${big(nx)}, and the height goes from ${big(fx)} to ${big(fnx)}.${notes.join('')}`,
          `${s} 歩目：x = ${big(x)} での傾きは f′(x) = ${big(g)} で、${g > 0 ? '正なので右へ行くと高くなります。だから左へ進みます' : '負なので左へ行くと高くなります。だから右へ進みます'}。新しい x = ${big(x)} − ${num(eta, 3)} × (${big(g)}) = ${big(nx)} で、高さは ${big(fx)} から ${big(fnx)} になりました。${notes.join('')}`),
      });
      x = nx;
    }
    const steps = xs.length - 1, gEnd = Math.abs(fn.df(x)), fEnd = fn.f(x);
    const limit = V.L(`對「處處彎曲程度 f″ = ${fn.curv}」的碗來說，η 要小於 2 ÷ ${fn.curv} = ${num(2 / fn.curv, 3)} 才會收斂。`,
      ` For a bowl whose "curvature everywhere is f″ = ${fn.curv}," η must be smaller than 2 ÷ ${fn.curv} = ${num(2 / fn.curv, 3)} to converge.`,
      `「どこでも曲がり具合が f″ = ${fn.curv}」のお椀では、η が 2 ÷ ${fn.curv} = ${num(2 / fn.curv, 3)} より小さくないと収束しません。`);
    let end;
    if (status === 'done') {
      end = steps
        ? V.L(`斜率已經非常接近 0（|f′(x)| < 0.001），所以停在 x ≈ ${num(x, 3)}，高度 f(x) ≈ ${num(fEnd, 3)}，總共走了 ${steps} 步。`,
          `The slope is now extremely close to 0 (|f′(x)| < 0.001), so we stop at x ≈ ${num(x, 3)}, with height f(x) ≈ ${num(fEnd, 3)}, after ${steps} step${steps === 1 ? '' : 's'} in total.`,
          `傾きがほぼ 0 になった（|f′(x)| < 0.001）ので、x ≈ ${num(x, 3)}、高さ f(x) ≈ ${num(fEnd, 3)} で止まります。全部で ${steps} 歩でした。`)
        : V.L(`起點的斜率就已經是 0 了：x = ${num(x, 3)} 剛好站在谷底，一步都不用走。`,
          `The slope at the starting point is already 0: x = ${num(x, 3)} is standing right at the bottom, so no steps are needed.`,
          `出発点の傾きがすでに 0 です：x = ${num(x, 3)} はちょうど谷底に立っているので、1 歩も進む必要がありません。`);
      if (key === 'wells') {
        end += x > 0
          ? V.L('不過這是右邊比較淺的山谷（局部最低點），左邊 x ≈ −2.11 那裡還有更低的谷底，高度大約 −2.06。梯度下降只看得到腳下的坡度，在不是凸函數的地形上，可能停在不是最低的地方。試著把起點改成 −0.5 看看。',
            " But this is the shallower valley on the right (a local minimum); farther left, around x ≈ −2.11, there's a deeper bottom with height about −2.06. Gradient descent can only feel the slope under its feet, so on terrain that isn't convex it may stop somewhere that isn't the lowest. Try changing the starting point to −0.5.",
            'ただし、ここは右側の浅いほうの谷（局所最小点）です。左側の x ≈ −2.11 あたりには、高さ約 −2.06 のもっと低い谷底があります。勾配降下法には足もとの傾きしか見えないので、凸関数でない地形では、いちばん低くない場所で止まることがあります。出発点を −0.5 に変えて試してみましょう。')
          : V.L('這剛好是最低的那個谷底。不過這要歸功於起點：從 x = 0.5 出發的話，就會掉進右邊那個比較淺的山谷。',
            " This happens to be the lowest valley. But that's thanks to the starting point: starting from x = 0.5, it would fall into the shallower valley on the right.",
            'これはちょうどいちばん低い谷底です。でもそれは出発点のおかげです。x = 0.5 から出発すると、右側の浅いほうの谷に落ちてしまいます。');
      } else {
        end += V.L('這個函數是凸的（像一個碗），只有一個谷底，所以找到的就是全域最低點。',
          ' This function is convex (shaped like a bowl) and has only one bottom, so what we found is the global minimum.',
          'この関数は凸（お椀のような形）で谷底は 1 つだけなので、見つけたのが全体での最小点です。');
      }
    } else if (status === 'diverge' || gEnd > g0 * 1.5) {
      const where = status === 'diverge'
        ? V.L(`x 已經跑到 ${big(x)}，下一步更會跳到 ${big(nextX)}`, `x has already reached ${big(x)}, and the next step would jump to ${big(nextX)}`, `x はすでに ${big(x)} まで行ってしまい、次の一歩では ${big(nextX)} まで跳びます`)
        : V.L(`走了 ${steps} 步，x 已經跑到 ${big(x)}`, `After ${steps} steps, x has already reached ${big(x)}`, `${steps} 歩進んで、x はすでに ${big(x)} まで行ってしまいました`);
      end = V.L(`${where}：每一步都跨得比上一步更遠，越來越偏離谷底，這就叫做「發散」。學習率太大了，請把 η 調小一點再試試。${key === 'wells' ? '' : limit}`,
        `${where}: every step overshoots farther than the one before, drifting further and further from the bottom. This is called "diverging." The learning rate is too big, so try turning η down a little.${key === 'wells' ? '' : limit}`,
        `${where}。一歩ごとに前より遠くへ跳び、谷底からどんどん離れていきます。これを「発散」といいます。学習率が大きすぎるので、η を少し小さくして試してみてください。${key === 'wells' ? '' : limit}`);
    } else if (crosses >= maxSteps / 2 && gEnd >= g0 * 0.5) {
      end = V.L(`走了 ${steps} 步，x 一直在谷底的兩邊跳來跳去，沒有靠近、也沒有跑遠。這是步伐剛好大到「原地擺盪」的情況，把 η 調小一點，就能慢慢落進谷底。${key === 'wells' ? '' : limit}`,
        `After ${steps} steps, x keeps jumping back and forth across the bottom, getting neither closer nor farther away. The steps are exactly big enough to "swing in place"; turn η down a little and it will slowly settle into the bottom.${key === 'wells' ? '' : limit}`,
        `${steps} 歩進みましたが、x は谷底の両側を行ったり来たりするばかりで、近づきも遠ざかりもしません。歩幅がちょうど「その場で振れ続ける」大きさなのです。η を少し小さくすれば、だんだん谷底に落ち着きます。${key === 'wells' ? '' : limit}`);
    } else {
      end = V.L(`走了 ${steps} 步，還沒走到谷底：現在 x = ${num(x, 3)}，斜率還有 ${num(fn.df(x), 3)}。${crosses ? '它一邊在谷底兩邊擺盪、一邊慢慢靠近，只是來回跳浪費了不少步。把 η 稍微調小一點，反而能少一些擺盪、更快落進谷底。' : '每一步都朝著對的方向，只是步伐太小、走得太慢。把學習率調大一點，或是多走幾步，都能更接近最低點。'}`,
        `After ${steps} steps we haven't reached the bottom yet: now x = ${num(x, 3)}, and the slope is still ${num(fn.df(x), 3)}. ${crosses ? "It's zigzagging across the bottom while slowly getting closer, but all that bouncing wastes quite a few steps. Turning η down slightly actually means less zigzagging and a quicker arrival." : 'Every step heads in the right direction; the steps are just too small, so progress is slow. Turning the learning rate up a bit, or taking more steps, will get you closer to the lowest point.'}`,
        `${steps} 歩進みましたが、まだ谷底に着いていません：いまは x = ${num(x, 3)}、傾きはまだ ${num(fn.df(x), 3)} あります。${crosses ? '谷底の両側に振れながら少しずつ近づいていますが、行ったり来たりでかなりの歩数をむだにしています。η を少し小さくすると、かえって振れが減って早く谷底に着けます。' : 'どの一歩も正しい方向を向いていますが、歩幅が小さすぎて進みが遅いのです。学習率を少し大きくするか、もっと多く歩けば、最低点に近づけます。'}`);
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
        t.textContent = V.L(`${cur > fn.hi ? '' : '← '}x = ${big(cur)} 已經跑出畫面${cur > fn.hi ? ' →' : ''}`,
          `${cur > fn.hi ? '' : '← '}x = ${big(cur)} is off the chart${cur > fn.hi ? ' →' : ''}`,
          `${cur > fn.hi ? '' : '← '}x = ${big(cur)} は画面の外${cur > fn.hi ? ' →' : ''}`);
      }
    };
  }

  function setupGradient(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    const svg = V.svg('svg', { viewBox: `0 0 ${GW} ${GH}`, role: 'img', 'aria-label': V.L('函數曲線，以及梯度下降一步一步走過的位置', 'The function curve and the positions gradient descent visits, step by step', '関数の曲線と、勾配降下法が 1 歩ずつたどった位置') });
    stage.replaceChildren(svg);
    const player = V.mount(fig, () => gdRenderer(svg), [
      ['compare', V.L('走過的位置', 'Positions visited', 'たどった位置')], ['swap', V.L('目前的位置', 'Current position', '現在の位置')],
      ['current', V.L('每一步的移動', 'Each step', '各ステップの移動')],
    ]);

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
    slider.setAttribute('aria-label', V.L('學習率 η', 'Learning rate η', '学習率 η'));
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
    const etaField = V.field(V.L('學習率 η', 'Learning rate η', '学習率 η'), slider);
    etaField.append(out);
    const preset = (label, factor) => V.button(label, () => {
      setEta(Math.max(0.005, Math.round(((factor * 2) / GD_FUNCS[key].curv) * 200) / 200));
      run(false);
    });
    player.extra.append(
      V.field(V.L('函數', 'Function', '関数'), fnSel), etaField, V.field(V.L('起點 x₀', 'Start x₀', '出発点 x₀'), start),
      preset(V.L('步伐太小', 'Steps too small', '歩幅が小さすぎる'), 0.04), preset(V.L('步伐剛好', 'Steps just right', 'ちょうどよい歩幅'), 0.3),
      preset(V.L('左右擺盪', 'Zigzag', '左右に振れる'), 0.85), preset(V.L('步伐太大', 'Steps too big', '歩幅が大きすぎる'), 1.08),
    );
    run(false);
  }

  /* ------------------------------------------------------------------ */
  /* 3. 加權多數（向專家學習）                                            */
  /* ------------------------------------------------------------------ */
  const WM_NAMES = [V.L('天氣 App', 'Weather app', '天気アプリ'), V.L('氣象阿伯', 'Diner old-timer', '天気通のおじさん'), V.L('膝蓋痠痛', 'Achy knee', '膝の痛み'),
    V.L('擲硬幣', 'Coin flip', 'コイン投げ'), V.L('隔壁貓咪', "Neighbor's cat", '隣の猫')];
  const WM_RELIAB = [0.85, 0.75, 0.65, 0.5, 0.35];
  const WX = [V.L('晴', 'Sun', '晴れ'), V.L('雨', 'Rain', '雨')];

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
    const rowLabels = names.concat([V.L('我們（加權多數）', 'Us (weighted majority)', '私たち（重み付き多数決）'), V.L('實際天氣', 'Actual weather', '実際の天気')]);
    const colLabels = Array.from({ length: T }, (_, t) => V.L(`第${t + 1}天`, `Day ${t + 1}`, `${t + 1}日目`))
      .concat([V.L('錯幾次', 'Mistakes', 'ミス回数'), V.L('權重', 'Weight', '重み')]);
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
    const reliabText = listJoin(names.map((nm, i) => {
      const pct = Math.round(data.reliab[i] * 100);
      return V.L(`${nm}（大約 ${pct}% 的時候說對）`, `${nm} (right about ${pct}% of the time)`, `${nm}（だいたい ${pct}% の確率で当たる）`);
    }));
    snap(0, 0, null, { line: 2, msg: V.L(`${n} 位「專家」每天都會預測明天是晴天還是雨天：${reliabText}。這些準確率只有出題的我們知道，演算法並不知道誰比較準。所以一開始，每位專家的權重都是 1。`,
      `Every day, ${n} "experts" predict whether tomorrow will be sunny or rainy: ${reliabText}. Only we, who set up the puzzle, know these accuracy rates; the algorithm has no idea who is more reliable. So at the start, every expert has weight 1.`,
      `${n} 人の「専門家」が毎日、明日は晴れか雨かを予想します：${reliabText}。この的中率を知っているのは問題を作った私たちだけで、アルゴリズムはだれが正確なのか知りません。だから最初は、どの専門家の重みも 1 です。`) });
    for (let t = 0; t < T; t++) {
      let rain = 0, sun = 0;
      const rainers = [], suners = [];
      for (let i = 0; i < n; i++) {
        if (data.preds[i][t] === 1) { rain += w[i]; rainers.push(names[i]); } else { sun += w[i]; suners.push(names[i]); }
      }
      const guess = rain >= sun ? 1 : 0;
      guesses.push(guess);
      const side = (who, sum, word, wordEn, wordJa) => (who.length
        ? V.L(`說「${word}」的是${listJoin(who)}（權重${who.length > 1 ? '合計' : ''} ${fmtW(sum)}）`,
          `${listJoin(who)} said "${wordEn}" (${who.length > 1 ? 'total weight' : 'weight'} ${fmtW(sum)})`,
          `「${wordJa}」と言ったのは${listJoin(who)}（重み${who.length > 1 ? 'の合計' : ''} ${fmtW(sum)}）`)
        : V.L(`沒有人說「${word}」`, `nobody said "${wordEn}"`, `「${wordJa}」と言った人はいません`));
      const tie = rain === sun
        ? V.L('兩邊一樣重，我們約定這時候說「雨」', 'Both sides weigh the same, and in that case we agreed to say "rain"', '両側が同じ重さのときは「雨」と言う約束なので')
        : V.L(`「${WX[guess]}」那一邊比較重`, `The "${WX[guess].toLowerCase()}" side is heavier`, `「${WX[guess]}」の側のほうが重いので`);
      const sideR = side(rainers, rain, '雨', 'rain', '雨'), sideS = side(suners, sun, '晴', 'sun', '晴れ');
      snap(t + 1, t, null, { line: 8, msg: V.L(`第 ${t + 1} 天：${sideR}，${sideS}。${tie}，所以我們預測「${WX[guess]}」。`,
        `Day ${t + 1}: ${sideR}; ${sideS}. ${tie}, so we predict "${WX[guess].toLowerCase()}."`,
        `${t + 1} 日目：${sideR}、${sideS}。${tie}、「${WX[guess]}」と予想します。`) });
      const y = data.truth[t];
      if (guess !== y) ours++;
      const losers = [];
      let example = '', exName = '', exFrom = '', exTo = '';
      for (let i = 0; i < n; i++) {
        if (data.preds[i][t] !== y) {
          const before = w[i];
          w[i] *= beta;
          wrong[i]++;
          losers.push(i);
          if (!example) {
            // 中文的說明會從這段文字裡切出「從 … 變成 …」；英文、日文直接用 exName、exFrom、exTo
            example = `（例如${names[i]}${/[A-Za-z]$/.test(names[i]) ? ' ' : ''}從 ${fmtW(before)} 變成 ${fmtW(w[i])}）`;
            [exName, exFrom, exTo] = [names[i], fmtW(before), fmtW(w[i])];
          }
        }
      }
      const loserNames = listJoin(losers.map((i) => names[i]));
      snap(t + 1, t + 1, losers, {
        line: losers.length ? 13 : guess !== y ? 10 : 9,
        msg: V.L(`答案揭曉：第 ${t + 1} 天是「${WX[y]}」。我們${guess === y ? '猜對了' : '猜錯了'}，到目前為止總共錯 ${ours} 次。${losers.length ? `說錯的${listJoin(losers.map((i) => names[i]))}，權重${losers.length > 1 ? '都' : ''}乘上 β = ${beta}${losers.length > 1 ? example : `，從 ${example.slice(example.indexOf('從 ') + 2, -1)}`}。` : '所有專家都說對了，權重都不用變。'}`,
          `The answer is in: day ${t + 1} was "${WX[y].toLowerCase()}." We guessed ${guess === y ? 'right' : 'wrong'}, for ${ours} mistake${ours === 1 ? '' : 's'} so far. ${losers.length ? `${loserNames} ${losers.length > 1 ? 'were wrong, so each of their weights is' : 'was wrong, so its weight is'} multiplied by β = ${beta}${losers.length > 1 ? ` (for example, ${exName} goes from ${exFrom} to ${exTo})` : `, going from ${exFrom} to ${exTo}`}.` : "Every expert was right, so no weights change."}`,
          `答え合わせ：${t + 1} 日目は「${WX[y]}」でした。私たちの予想は${guess === y ? '当たり' : '外れ'}で、ここまでのミスは合計 ${ours} 回です。${losers.length ? `外れた${loserNames}は、重みに β = ${beta} を掛けます${losers.length > 1 ? `（たとえば${exName}は ${exFrom} から ${exTo} に）` : `（${exFrom} から ${exTo} に）`}。` : '専門家は全員当たったので、重みは変わりません。'}`),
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
      msg: V.L(`${T} 天結束了！我們總共猜錯 ${ours} 次；事後看來最準的是「${names[best]}」，錯了 ${wrong[best]} 次。理論保證：不管天氣怎麼變、專家怎麼亂說，加權多數的錯誤次數都不會超過（m* × ln(1/β) + ln n）÷ ln(2/(1+β)) ≈ ${num(bound, 1)} 次（m* 是最準專家的錯誤次數 ${wrong[best]}，n = ${n}）。現在權重最大的是「${names[top]}」：演算法事先不知道誰準，卻靠著「說錯就打折」自己學會了該相信誰。`,
        `${T === 1 ? 'The day is' : `All ${T} days are`} over! We made ${ours} mistake${ours === 1 ? '' : 's'} in total; looking back, the most accurate expert was "${names[best]}," with ${wrong[best]} mistake${wrong[best] === 1 ? '' : 's'}. The theory guarantees that no matter how the weather turns out or what nonsense the experts say, weighted majority makes at most (m* × ln(1/β) + ln n) ÷ ln(2/(1+β)) ≈ ${num(bound, 1)} mistakes (m* is the best expert's mistake count, ${wrong[best]}, and n = ${n}). Right now the biggest weight belongs to "${names[top]}." The algorithm never knew in advance who was accurate, yet just by "discounting whoever is wrong," it learned on its own whom to trust.`,
        `${T} 日間が終わりました！ 私たちのミスは全部で ${ours} 回。あとから見ていちばん正確だったのは「${names[best]}」で、ミスは ${wrong[best]} 回でした。理論的な保証：天気がどう変わっても、専門家がどんなでたらめを言っても、重み付き多数決のミスは（m* × ln(1/β) + ln n）÷ ln(2/(1+β)) ≈ ${num(bound, 1)} 回を超えません（m* は最も正確な専門家のミス回数 ${wrong[best]}、n = ${n}）。いま重みがいちばん大きいのは「${names[top]}」です。アルゴリズムはだれが正確かを前もって知らなかったのに、「外れたら割り引く」だけで、だれを信じればよいかを自分で学んだのです。`),
    });
    return F;
  }

  function setupWeighted(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: V.L('專家＼日子', 'Expert \\ Day', '専門家＼日') }), [
      ['compare', V.L('今天的預測', "Today's predictions", '今日の予想')], ['key', V.L('我們的預測', 'Our prediction', '私たちの予想')],
      ['good', V.L('說對', 'Right', '当たり')], ['bad', V.L('說錯', 'Wrong', '外れ')], ['found', V.L('實際天氣', 'Actual weather', '実際の天気')],
      ['changed', V.L('剛剛打折的權重', 'Weight just discounted', 'いま割り引いた重み')],
    ]);
    let beta = 0.5, reliab = WM_RELIAB.slice(), data = null;
    const T = () => (V.narrow() ? 7 : 10);
    const run = () => player.load(wmFrames(data, beta, WM_NAMES));
    const fresh = () => { data = wmData(T(), reliab, seeded(newSeed())); run(); };
    const bSel = V.el('select');
    [[0.5, V.L('0.5（說錯就砍半）', '0.5 (halve on a mistake)', '0.5（外れたら半分）')], [0.75, '0.75'],
      [0.9, V.L('0.9（溫和地打折）', '0.9 (gentle discount)', '0.9（ゆるやかに割り引く）')]].forEach(([v, t]) => bSel.append(option(v, t)));
    bSel.value = '0.5';
    bSel.style.width = 'auto';
    bSel.addEventListener('change', () => { beta = +bSel.value; run(); });
    player.extra.append(
      V.field(V.L('打折比例 β', 'Discount factor β', '割引率 β'), bSel),
      V.button(V.L('換一批天氣', 'New weather', '別の天気にする'), fresh),
      V.button(V.L('有一位幾乎不會錯的專家', 'One expert is almost never wrong', 'ほぼ外さない専門家がいる'), () => { reliab = [0.97, 0.55, 0.5, 0.5, 0.45]; fresh(); }),
      V.button(V.L('大家都普普通通', 'Everyone is so-so', 'みんなそこそこ'), () => { reliab = [0.62, 0.6, 0.6, 0.58, 0.55]; fresh(); }),
      V.button(V.L('恢復預設的專家', 'Default experts', '最初の専門家に戻す'), () => { reliab = WM_RELIAB.slice(); fresh(); }),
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
