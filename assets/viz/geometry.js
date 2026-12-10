/*
 * 補充章節 計算幾何：互動圖解
 *   ext-geo-orientation   拖拉三個點，看叉積的正負號（左轉、右轉、共線）
 *   ext-geo-segments      拖拉兩條線段的端點，看四個叉積怎麼判斷相交（含共線的特殊情況）
 *   ext-geo-hull          凸包：Andrew 單調鏈，搭配堆疊一步一步看
 *   ext-geo-closest       最近點對：分治法與中線兩側的「帶子」
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用：整數座標的計算                                                 */
  /* ------------------------------------------------------------------ */
  const cross = (o, a, b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const dist2 = (a, b) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2;
  const neg = (x) => (x < 0 ? '−' + -x : String(x));
  const paren = (x) => (x < 0 ? '(' + neg(x) + ')' : String(x));
  const pt = (p) => `(${p.x}, ${p.y})`;
  const onSegment = (a, b, p) => Math.min(a.x, b.x) <= p.x && p.x <= Math.max(a.x, b.x) && Math.min(a.y, b.y) <= p.y && p.y <= Math.max(a.y, b.y);
  const rootText = (d2) => {
    const r = Math.sqrt(d2);
    return Number.isInteger(r) ? String(r) : `√${d2} ≈ ${r.toFixed(2)}`;
  };
  const letters = (k) => String.fromCharCode(65 + k);
  const listJoin = (a) => a.join(V.L('、', ', ', '、'));

  // 顏色一律用 CSS 變數（附上備用色）
  const C = {
    ink: 'var(--ink, #1d1d1f)', muted: 'var(--muted, #6b6b73)', line: 'var(--line-strong, rgba(60,60,90,0.24))',
    grid: 'var(--line, rgba(60,60,90,0.12))', surface: 'var(--surface, #fff)',
    compare: 'var(--c-compare, #ffc21a)', good: 'var(--c-good, #30c35a)', bad: 'var(--c-bad, #ff453a)',
    key: 'var(--c-key, #0a84ff)', path: 'var(--c-path, #5e5ce6)', found: 'var(--c-found, #00bfb3)',
    current: 'var(--c-current, #ff9500)', frontier: 'var(--c-frontier, #ffe79a)', visited: 'var(--c-visited, #cfe3ff)',
  };
  const STROKE = { compare: C.compare, good: C.good, bad: C.bad, key: C.key, path: C.path, found: C.found, current: C.current, dim: C.line };

  /* ------------------------------------------------------------------ */
  /* 共用：畫在方格紙上（y 軸朝上）                                       */
  /* ------------------------------------------------------------------ */
  function plane(box, opts) {
    const W = opts.w, H = opts.h, U = opts.unit || 34, pad = 24;
    const VW = W * U + 2 * pad, VH = H * U + 2 * pad;
    const svg = V.svg('svg', { viewBox: `0 0 ${VW} ${VH}`, role: 'img', 'aria-label': opts.label });
    svg.setAttribute('style', `display:block;width:100%;height:auto;max-width:${opts.maxWidth || 620}px;margin:0 auto;user-select:none;-webkit-user-select:none;overflow:visible${opts.drag ? ';touch-action:none' : ''}`);
    const X = (x) => pad + x * U, Y = (y) => pad + (H - y) * U;
    const grid = V.svg('g', {}, svg);
    for (let x = 0; x <= W; x++) {
      V.svg('line', { x1: X(x), y1: Y(0), x2: X(x), y2: Y(H), style: `stroke:${C.grid};stroke-width:${x % 5 ? 0.8 : 1.6}` }, grid);
      if (x % 5 === 0) V.svg('text', { x: X(x), y: Y(0) + 16, 'text-anchor': 'middle', style: `fill:${C.muted};font-size:11px` }, grid).textContent = x;
    }
    for (let y = 0; y <= H; y++) {
      V.svg('line', { x1: X(0), y1: Y(y), x2: X(W), y2: Y(y), style: `stroke:${C.grid};stroke-width:${y % 5 ? 0.8 : 1.6}` }, grid);
      if (y % 5 === 0 && y) V.svg('text', { x: X(0) - 8, y: Y(y) + 4, 'text-anchor': 'end', style: `fill:${C.muted};font-size:11px` }, grid).textContent = y;
    }
    const layer = V.svg('g', {}, svg);
    box.append(svg);
    // 把滑鼠／手指的位置換成最近的格子點
    const toPlane = (evt) => {
      const r = svg.getBoundingClientRect();
      const sx = ((evt.clientX - r.left) / r.width) * VW, sy = ((evt.clientY - r.top) / r.height) * VH;
      return {
        x: Math.max(0, Math.min(W, Math.round((sx - pad) / U))),
        y: Math.max(0, Math.min(H, Math.round(H - (sy - pad) / U))),
      };
    };
    return { svg, layer, X, Y, U, W, H, toPlane };
  }

  const line = (pl, a, b, color, width, dash) => V.svg('line', {
    x1: pl.X(a.x), y1: pl.Y(a.y), x2: pl.X(b.x), y2: pl.Y(b.y),
    style: `stroke:${color};stroke-width:${width};stroke-linecap:round${dash ? ';stroke-dasharray:6 6' : ''}`,
  });
  function arrow(pl, a, b, color) {
    const g = V.svg('g', {});
    const x1 = pl.X(a.x), y1 = pl.Y(a.y), x2 = pl.X(b.x), y2 = pl.Y(b.y);
    const len = Math.hypot(x2 - x1, y2 - y1);
    if (len < 1) return g;
    const ux = (x2 - x1) / len, uy = (y2 - y1) / len, s = 12;
    const ex = x2 - ux * 9, ey = y2 - uy * 9;
    V.svg('line', { x1, y1, x2: ex - ux * 4, y2: ey - uy * 4, style: `stroke:${color};stroke-width:3.5;stroke-linecap:round` }, g);
    const bx = ex - ux * s, by = ey - uy * s;
    V.svg('polygon', { points: `${ex},${ey} ${bx - uy * s * 0.5},${by + ux * s * 0.5} ${bx + uy * s * 0.5},${by - ux * s * 0.5}`, style: `fill:${color}` }, g);
    return g;
  }
  function dot(pl, p, fill, label, r = 7) {
    const g = V.svg('g', {});
    V.svg('circle', { cx: pl.X(p.x), cy: pl.Y(p.y), r, style: `fill:${fill};stroke:${C.surface};stroke-width:2` }, g);
    if (label) {
      // 靠近右邊或上緣的點，把名字放到左邊或下面，免得超出方格紙
      const right = p.x > pl.W - 3, high = p.y > pl.H - 1;
      const t = V.svg('text', {
        x: pl.X(p.x) + (right ? -10 : 10), y: pl.Y(p.y) + (high ? 22 : -10), 'text-anchor': right ? 'end' : 'start',
        style: `fill:${C.ink};font-size:14px;font-weight:700;paint-order:stroke;stroke:${C.surface};stroke-width:4px;stroke-linejoin:round`,
      }, g);
      t.textContent = label;
    }
    return g;
  }

  /** 播放器用的畫法：frame 有 pts、ptState、segs、polys、band、vline。 */
  function drawScene(pl, f) {
    const kids = [];
    if (f.band) {
      const x0 = Math.max(0, f.band[0]), x1 = Math.min(pl.W, f.band[1]);
      if (x1 > x0) kids.push(V.svg('rect', { x: pl.X(x0), y: pl.Y(pl.H), width: (x1 - x0) * pl.U, height: pl.H * pl.U, style: `fill:${C.frontier};opacity:0.55` }));
    }
    (f.polys || []).forEach((poly) => {
      kids.push(V.svg('polygon', { points: poly.pts.map((p) => `${pl.X(p.x)},${pl.Y(p.y)}`).join(' '), style: `fill:${STROKE[poly.state] || C.visited};opacity:0.16` }));
    });
    if (f.vline != null) kids.push(line(pl, { x: f.vline, y: 0 }, { x: f.vline, y: pl.H }, C.path, 2, true));
    (f.segs || []).forEach((s) => kids.push(line(pl, s.a, s.b, STROKE[s.state] || C.muted, s.state === 'dim' ? 2 : 3.5, s.dash)));
    (f.pts || []).forEach((p, i) => {
      const st = f.ptState && f.ptState[i];
      const g = dot(pl, p, st && st !== 'dim' ? STROKE[st] : C.ink, p.label, st && st !== 'dim' ? 8 : 6);
      if (st === 'dim') g.setAttribute('style', 'opacity:0.25');
      kids.push(g);
    });
    pl.layer.replaceChildren(...kids);
  }

  /** 讓 SVG 上的點可以用滑鼠、手指或鍵盤（Tab 選取後按方向鍵）移動。 */
  function draggable(pl, points, names, onMove) {
    const handles = points.map((p, k) => {
      const c = V.svg('circle', { r: 13, tabindex: '0', role: 'button', 'aria-label': V.L(`點 ${names[k]}，可以用方向鍵移動`, `Point ${names[k]}; move it with the arrow keys`, `点 ${names[k]}（矢印キーで動かせます）`), style: 'fill:transparent;cursor:grab' });
      let dragging = false;
      c.addEventListener('pointerdown', (e) => { dragging = true; c.setPointerCapture(e.pointerId); e.preventDefault(); });
      c.addEventListener('pointermove', (e) => {
        if (!dragging) return;
        const q = pl.toPlane(e);
        if (q.x !== p.x || q.y !== p.y) { p.x = q.x; p.y = q.y; onMove(); }
      });
      const stop = () => { dragging = false; };
      c.addEventListener('pointerup', stop);
      c.addEventListener('pointercancel', stop);
      c.addEventListener('keydown', (e) => {
        const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
        if (!d) return;
        e.preventDefault();
        p.x = Math.max(0, Math.min(pl.W, p.x + d[0]));
        p.y = Math.max(0, Math.min(pl.H, p.y + d[1]));
        onMove();
      });
      return c;
    });
    const top = V.svg('g', {}, pl.svg);
    handles.forEach((h) => top.append(h));
    return () => handles.forEach((h, k) => { h.setAttribute('cx', pl.X(points[k].x)); h.setAttribute('cy', pl.Y(points[k].y)); });
  }

  /** 通過 p、q 的整條直線，只留下方格紙裡面的那一段（Liang–Barsky 裁切）。 */
  function clipLine(pl, p, q) {
    const dx = q.x - p.x, dy = q.y - p.y;
    let t0 = -Infinity, t1 = Infinity;
    for (const [a, b] of [[-dx, p.x], [dx, pl.W - p.x], [-dy, p.y], [dy, pl.H - p.y]]) {
      if (a === 0) { if (b < 0) return null; continue; }
      const t = b / a;
      if (a < 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t);
    }
    if (t0 > t1) return null;
    return [{ x: p.x + t0 * dx, y: p.y + t0 * dy }, { x: p.x + t1 * dx, y: p.y + t1 * dy }];
  }

  /** 把整張方格紙用「p→q 的左邊」切出一塊多邊形（用來塗上左側的淡色）。 */
  function leftHalf(pl, p, q) {
    const box = [{ x: 0, y: 0 }, { x: pl.W, y: 0 }, { x: pl.W, y: pl.H }, { x: 0, y: pl.H }];
    const out = [];
    for (let i = 0; i < box.length; i++) {
      const a = box[i], b = box[(i + 1) % box.length];
      const fa = cross(p, q, a), fb = cross(p, q, b);
      if (fa >= 0) out.push(a);
      if ((fa >= 0) !== (fb >= 0)) {
        const t = fa / (fa - fb);
        out.push({ x: a.x + t * (b.x - a.x), y: a.y + t * (b.y - a.y) });
      }
    }
    return out;
  }

  /* ------------------------------------------------------------------ */
  /* 1. 叉積與方向                                                        */
  /* ------------------------------------------------------------------ */
  function orientationReport(p, q, r) {
    const ux = q.x - p.x, uy = q.y - p.y, vx = r.x - p.x, vy = r.y - p.y;
    const c = ux * vy - uy * vx;
    if (ux === 0 && uy === 0) {
      return { c, msg: V.L('p 和 q 疊在同一個位置，「從 p 往 q 看」的方向沒有定義，叉積自然是 0。把它們拉開一點吧。',
        'p and q are sitting on top of each other, so "looking from p toward q" has no direction, and the cross product is naturally 0. Pull them apart a little.',
        'p と q が同じ位置に重なっているので、「p から q を見る」向きが決まらず、外積は当然 0 です。少し離してみましょう。') };
    }
    const head = V.L(`向量 p→q = (${neg(ux)}, ${neg(uy)})，向量 p→r = (${neg(vx)}, ${neg(vy)})。叉積 = ${paren(ux)} × ${paren(vy)} − ${paren(uy)} × ${paren(vx)} = ${neg(c)}`,
      `Vector p→q = (${neg(ux)}, ${neg(uy)}) and vector p→r = (${neg(vx)}, ${neg(vy)}). Cross product = ${paren(ux)} × ${paren(vy)} − ${paren(uy)} × ${paren(vx)} = ${neg(c)}`,
      `ベクトル p→q = (${neg(ux)}, ${neg(uy)})、ベクトル p→r = (${neg(vx)}, ${neg(vy)})。外積 = ${paren(ux)} × ${paren(vy)} − ${paren(uy)} × ${paren(vx)} = ${neg(c)}`);
    if (c > 0) {
      return { c, msg: V.L(`${head}，是正的：從 p 往 q 看，r 在左手邊（淡綠色那一側），p → q → r 是逆時針、向左轉。三角形 pqr 的面積是 ${c} ÷ 2 = ${c / 2}。`,
        `${head}, which is positive: looking from p toward q, r is on your left (the light green side), so p → q → r goes counterclockwise and turns left. Triangle pqr has area ${c} ÷ 2 = ${c / 2}.`,
        `${head} で、正です。p から q を見ると r は左手側（薄い緑の側）にあり、p → q → r は反時計回り、つまり左に曲がっています。三角形 pqr の面積は ${c} ÷ 2 = ${c / 2} です。`) };
    }
    if (c < 0) {
      return { c, msg: V.L(`${head}，是負的：從 p 往 q 看，r 在右手邊，p → q → r 是順時針、向右轉。三角形 pqr 的面積是 ${-c} ÷ 2 = ${-c / 2}。`,
        `${head}, which is negative: looking from p toward q, r is on your right, so p → q → r goes clockwise and turns right. Triangle pqr has area ${-c} ÷ 2 = ${-c / 2}.`,
        `${head} で、負です。p から q を見ると r は右手側にあり、p → q → r は時計回り、つまり右に曲がっています。三角形 pqr の面積は ${-c} ÷ 2 = ${-c / 2} です。`) };
    }
    const onSeg = onSegment(p, q, r);
    return { c, msg: V.L(`${head}，剛好是 0：三個點在同一條直線上（共線），不左轉也不右轉，三角形被壓扁成一條線。` + (onSeg ? '而且 r 落在線段 pq 上。' : '不過 r 不在線段 pq 上，而是在它的延長線上。'),
      `${head}. It's exactly 0: the three points lie on one straight line (they're collinear), turning neither left nor right, and the triangle is squashed flat into a line.` + (onSeg ? ' What\'s more, r lies on segment pq.' : " But r isn't on segment pq itself; it's out on the line that extends it."),
      `${head} で、ちょうど 0 です。3 点は同じ直線上にあり（共線）、左にも右にも曲がらず、三角形はつぶれて線になっています。` + (onSeg ? 'しかも r は線分 pq の上にあります。' : 'ただし r は線分 pq の上ではなく、その延長線上にあります。')) };
  }

  function setupOrientation(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = fig.querySelector('.viz-msg');
    V.legend(fig, [
      ['good', V.L('左轉（叉積 > 0）', 'Left turn (cross product > 0)', '左に曲がる（外積 > 0）')],
      ['bad', V.L('右轉（叉積 < 0）', 'Right turn (cross product < 0)', '右に曲がる（外積 < 0）')],
      ['compare', V.L('共線（叉積 = 0）', 'Collinear (cross product = 0)', '共線（外積 = 0）')],
      ['key', V.L('向量 p→q', 'Vector p→q', 'ベクトル p→q')], ['path', V.L('向量 p→r', 'Vector p→r', 'ベクトル p→r')],
    ]);
    const pl = plane(stage, { w: 12, h: 8, unit: 40, drag: true,
      label: V.L('方格紙上的三個點 p、q、r，以及從 p 出發的兩個向量', 'Three points p, q and r on grid paper, and the two vectors starting from p', '方眼紙上の 3 点 p、q、r と、p から出る 2 本のベクトル') });
    const P = [{ x: 2, y: 2 }, { x: 8, y: 3 }, { x: 5, y: 7 }];
    const names = ['p', 'q', 'r'];
    const draw = () => {
      const [p, q, r] = P;
      const rep = orientationReport(p, q, r);
      const kids = [];
      const same = p.x === q.x && p.y === q.y;
      if (!same) {
        kids.push(V.svg('polygon', { points: leftHalf(pl, p, q).map((a) => `${pl.X(a.x)},${pl.Y(a.y)}`).join(' '), style: `fill:${C.good};opacity:0.07` }));
        // 通過 p、q 的整條直線（虛線），讓「左邊、右邊」更清楚
        const ends = clipLine(pl, p, q);
        if (ends) kids.push(line(pl, ends[0], ends[1], C.line, 1.5, true));
      }
      const fill = rep.c > 0 ? C.good : rep.c < 0 ? C.bad : C.compare;
      kids.push(V.svg('polygon', { points: P.map((a) => `${pl.X(a.x)},${pl.Y(a.y)}`).join(' '), style: `fill:${fill};opacity:0.25;stroke:${fill};stroke-width:2` }));
      kids.push(arrow(pl, p, r, C.path), arrow(pl, p, q, C.key));
      P.forEach((a, k) => kids.push(dot(pl, a, C.ink, `${names[k]} ${pt(a)}`)));
      pl.layer.replaceChildren(...kids);
      place();
      msg.textContent = rep.msg;
    };
    const place = draggable(pl, P, names, draw);
    const set = (pts) => { pts.forEach((a, k) => { P[k].x = a[0]; P[k].y = a[1]; }); draw(); };
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.button(V.L('左轉的例子', 'Left-turn example', '左に曲がる例'), () => set([[2, 2], [8, 3], [5, 7]])),
      V.button(V.L('右轉的例子', 'Right-turn example', '右に曲がる例'), () => set([[2, 6], [9, 5], [6, 1]])),
      V.button(V.L('共線的例子', 'Collinear example', '共線の例'), () => set([[1, 1], [5, 3], [11, 6]])),
      V.button(V.L('換一組隨機的點', 'New random points', '別のランダムな点にする'), () => set([0, 1, 2].map(() => [V.rand(0, 12), V.rand(0, 8)]))),
    );
    msg.after(extra);
    draw();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 兩條線段相交嗎？                                                  */
  /* ------------------------------------------------------------------ */
  function segmentReport(a, b, c, d) {
    const d1 = cross(c, d, a), d2 = cross(c, d, b), d3 = cross(a, b, c), d4 = cross(a, b, d);
    const head = V.L(`以 CD 為準：A 的叉積是 ${neg(d1)}、B 的叉積是 ${neg(d2)}；以 AB 為準：C 的叉積是 ${neg(d3)}、D 的叉積是 ${neg(d4)}。`,
      `Relative to CD, A's cross product is ${neg(d1)} and B's is ${neg(d2)}; relative to AB, C's is ${neg(d3)} and D's is ${neg(d4)}. `,
      `CD を基準にすると A の外積は ${neg(d1)}、B の外積は ${neg(d2)}。AB を基準にすると C の外積は ${neg(d3)}、D の外積は ${neg(d4)}。`);
    const opp = (u, v) => (u > 0 && v < 0) || (u < 0 && v > 0);
    const same = (u, v) => (u > 0 && v > 0) || (u < 0 && v < 0);
    if (opp(d1, d2) && opp(d3, d4)) {
      const t = d1 / (d1 - d2);
      const ix = a.x + t * (b.x - a.x), iy = a.y + t * (b.y - a.y);
      const fmt = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(2));
      return { hit: true, at: { x: ix, y: iy }, msg: V.L(`${head}A、B 分在 CD 的兩側（叉積一正一負），C、D 也分在 AB 的兩側，兩條線段互相「跨過」對方，所以一定相交，交點大約在 (${fmt(ix)}, ${fmt(iy)})。`,
        `${head}A and B lie on opposite sides of CD (one cross product is positive, the other negative), and C and D lie on opposite sides of AB, so each segment "crosses over" the other and they must intersect, at about (${fmt(ix)}, ${fmt(iy)}).`,
        `${head}A と B は CD の両側に分かれ（外積の一方が正、もう一方が負）、C と D も AB の両側に分かれています。2 本の線分がお互いを「またいで」いるので必ず交わり、交点はおよそ (${fmt(ix)}, ${fmt(iy)}) です。`) };
    }
    const checks = [[d1, c, d, a, 'A', 'CD'], [d2, c, d, b, 'B', 'CD'], [d3, a, b, c, 'C', 'AB'], [d4, a, b, d, 'D', 'AB']];
    for (const [v, s, e, p, name, seg] of checks) {
      if (v === 0 && onSegment(s, e, p)) {
        return { hit: true, at: p, msg: V.L(`${head}${name} 的叉積是 0，表示 ${name} 和線段 ${seg} 在同一條直線上；再檢查座標範圍，${name} ${pt(p)} 確實落在線段 ${seg} 上，所以兩條線段相交（至少碰在 ${name} 這一點）。這就是需要特別處理的共線情況。`,
          `${head}${name}'s cross product is 0, meaning ${name} lies on the same straight line as segment ${seg}. Checking the coordinate ranges too, ${name} ${pt(p)} really does lie on segment ${seg}, so the two segments intersect (they touch at least at point ${name}). This is the collinear case that needs special handling.`,
          `${head}${name} の外積が 0 なので、${name} は線分 ${seg} と同じ直線上にあります。さらに座標の範囲を調べると、${name} ${pt(p)} はたしかに線分 ${seg} の上にあるので、2 本の線分は交わります（少なくとも ${name} の 1 点で接しています）。これが特別に扱う必要のある共線の場合です。`) };
      }
    }
    if (d1 === 0 && d2 === 0 && d3 === 0 && d4 === 0) {
      return { hit: false, msg: V.L(`${head}四個叉積全是 0，四個點都在同一條直線上。不過沿著這條直線看，兩段並沒有重疊的部分，所以不相交。只看叉積的正負號會被騙，一定要再檢查座標範圍。`,
        `${head}All four cross products are 0, so all four points lie on one straight line. But looking along that line, the two segments don't overlap anywhere, so they don't intersect. The signs of the cross products alone would fool you here; always check the coordinate ranges as well.`,
        `${head}4 つの外積がすべて 0 なので、4 点はすべて同じ直線上にあります。でもその直線に沿って見ると 2 本は重なっていないので、交わりません。外積の符号だけを見るとだまされるので、必ず座標の範囲も調べましょう。`) };
    }
    if (same(d1, d2)) {
      return { hit: false, msg: V.L(`${head}A、B 的叉積同號，代表 A、B 都在 CD 所在直線的同一側，AB 連那條直線都碰不到，所以不相交。`,
        `${head}A's and B's cross products have the same sign, meaning A and B are both on the same side of the line through CD. AB doesn't even reach that line, so the segments don't intersect.`,
        `${head}A と B の外積が同じ符号なので、A と B はどちらも CD を通る直線の同じ側にあります。AB はその直線にすら届かないので、交わりません。`) };
    }
    if (same(d3, d4)) {
      return { hit: false, msg: V.L(`${head}C、D 的叉積同號，代表 C、D 都在 AB 所在直線的同一側，CD 連那條直線都碰不到，所以不相交。`,
        `${head}C's and D's cross products have the same sign, meaning C and D are both on the same side of the line through AB. CD doesn't even reach that line, so the segments don't intersect.`,
        `${head}C と D の外積が同じ符号なので、C と D はどちらも AB を通る直線の同じ側にあります。CD はその直線にすら届かないので、交わりません。`) };
    }
    return { hit: false, msg: V.L(`${head}有一個叉積是 0，代表某個端點和另一條線段共線，但它落在線段的延長線上，而不是線段上，所以不相交。`,
      `${head}One cross product is 0, meaning an endpoint is collinear with the other segment, but it lies out on that segment's extension rather than on the segment itself, so they don't intersect.`,
      `${head}外積の 1 つが 0 なので、ある端点がもう一方の線分と同じ直線上にあります。でもそれは線分の上ではなく延長線上にあるので、交わりません。`) };
  }

  function setupSegments(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = fig.querySelector('.viz-msg');
    V.legend(fig, [
      ['key', V.L('線段 AB', 'Segment AB', '線分 AB')], ['path', V.L('線段 CD', 'Segment CD', '線分 CD')],
      ['found', V.L('相交的位置（不相交時線段畫成虛線）', 'Where they meet (segments are dashed when they don\'t intersect)', '交わる位置（交わらないときは線分を点線で描きます）')],
    ]);
    const pl = plane(stage, { w: 12, h: 8, unit: 40, drag: true, label: V.L('方格紙上的兩條線段 AB 和 CD', 'Two segments AB and CD on grid paper', '方眼紙上の 2 本の線分 AB と CD') });
    const P = [{ x: 1, y: 1 }, { x: 10, y: 6 }, { x: 2, y: 7 }, { x: 9, y: 2 }];
    const names = ['A', 'B', 'C', 'D'];
    const draw = () => {
      const [a, b, c, d] = P;
      const rep = segmentReport(a, b, c, d);
      // 不相交時改用虛線，一眼就看得出結果
      const kids = [line(pl, a, b, C.key, 4, !rep.hit), line(pl, c, d, C.path, 4, !rep.hit)];
      P.forEach((p, k) => kids.push(dot(pl, p, k < 2 ? C.key : C.path, `${names[k]} ${pt(p)}`)));
      if (rep.hit) {
        const g = V.svg('circle', { cx: pl.X(rep.at.x), cy: pl.Y(rep.at.y), r: 11, style: `fill:none;stroke:${C.found};stroke-width:4` });
        kids.push(g);
      }
      pl.layer.replaceChildren(...kids);
      place();
      msg.textContent = (rep.hit ? V.L('相交。', 'They intersect. ', '交わります。') : V.L('不相交。', "They don't intersect. ", '交わりません。')) + rep.msg;
    };
    const place = draggable(pl, P, names, draw);
    const set = (pts) => { pts.forEach((p, k) => { P[k].x = p[0]; P[k].y = p[1]; }); draw(); };
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.button(V.L('互相跨過', 'Crossing each other', 'お互いをまたぐ'), () => set([[1, 1], [10, 6], [2, 7], [9, 2]])),
      V.button(V.L('在同一側', 'On the same side', '同じ側にある'), () => set([[1, 6], [5, 7], [3, 1], [10, 4]])),
      V.button(V.L('T 字形：端點落在線段上', 'T shape: an endpoint on a segment', 'T 字形：端点が線分の上'), () => set([[1, 2], [11, 2], [6, 7], [6, 2]])),
      V.button(V.L('共線而且重疊', 'Collinear and overlapping', '共線で重なる'), () => set([[1, 1], [7, 4], [5, 3], [11, 6]])),
      V.button(V.L('共線但分開', 'Collinear but apart', '共線だが離れている'), () => set([[1, 1], [3, 2], [7, 4], [11, 6]])),
      V.button(V.L('延長線碰到，線段沒碰到', 'The extension touches, the segment doesn\'t', '延長線は届くが線分は届かない'), () => set([[1, 4], [4, 4], [7, 1], [7, 7]])),
    );
    msg.after(extra);
    draw();
  }

  /* ------------------------------------------------------------------ */
  /* 3. 凸包：Andrew 單調鏈                                               */
  /* ------------------------------------------------------------------ */
  function prepare(input) {
    const seen = new Set(), pts = [];
    input.forEach((p) => { const k = p.x + ',' + p.y; if (!seen.has(k)) { seen.add(k); pts.push({ x: p.x, y: p.y }); } });
    pts.sort((a, b) => a.x - b.x || a.y - b.y);
    pts.forEach((p, k) => { p.label = letters(k); });
    return pts;
  }

  // 程式碼行號（頁面上的 Python）：1 def convex_hull、2 排序、3 點太少、7 for p、8 while 不是左轉、9 彈出、10 推進、12 下凸殼、13 上凸殼、14 合併
  function hullFrames(input) {
    const P = prepare(input), n = P.length, F = [];
    const name = (i) => P[i].label;
    let phase = 'lower';
    const lower = [], upper = [];
    const chain = (st, state) => st.slice(1).map((v, k) => ({ a: P[st[k]], b: P[v], state }));
    const snap = (o) => {
      const st = phase === 'lower' ? lower : upper;
      const ptState = {}, segs = [];
      if (phase === 'upper') { lower.forEach((i) => { ptState[i] = 'good'; }); segs.push(...chain(lower, 'good')); }
      st.forEach((i) => { ptState[i] = 'key'; });
      segs.push(...chain(st, 'key'));
      (o.segs || []).forEach((s) => segs.push(s));
      Object.assign(ptState, o.ptState || {});
      const stackStates = {};
      if (o.top) stackStates[st.length - 1] = o.top;
      F.push({
        pts: P, ptState, segs, polys: o.polys || [], stack: (o.stack || st).map(name), stackStates: o.stackStates || stackStates,
        stackTitle: o.stackTitle || (phase === 'lower' ? V.L('下凸殼的堆疊', 'Lower hull stack', '下側凸包のスタック') : V.L('上凸殼的堆疊', 'Upper hull stack', '上側凸包のスタック')), line: o.line, msg: o.msg,
      });
    };
    if (n < 3) {
      snap({ line: 3, msg: V.L(`只有 ${n} 個不同的點，圍不出面積。點一下方格紙加幾個點，再試一次吧。`,
        `${n === 0 ? 'There are no points yet' : n === 1 ? 'There is only 1 distinct point' : `There are only ${n} distinct points`}, which can't enclose any area. Click the grid paper to add a few points, then try again.`,
        `異なる点が ${n} 個しかなく、面積を囲めません。方眼紙をクリックして点を何個か足してから、もう一度試してみましょう。`) });
      return F;
    }
    snap({ line: 1, msg: V.L(`方格紙上有 ${n} 個點。想像用一條橡皮筋把它們全部圍起來，橡皮筋最後貼住的那些點，就是凸包（convex hull）的頂點。`,
      `There are ${n} points on the grid paper. Imagine stretching a rubber band around all of them: the points the band ends up pressing against are the vertices of the convex hull.`,
      `方眼紙に ${n} 個の点があります。輪ゴムで全部を囲むところを想像してください。最後に輪ゴムが触れている点が、凸包（convex hull）の頂点です。`) });
    snap({ line: 2, msg: V.L(`先把點依照 x 座標由小到大排好（x 一樣就比 y），依序命名為 ${P.map((p) => p.label).join('、')}。最左邊的 A 和最右邊的 ${name(n - 1)} 一定在凸包上。`,
      `First sort the points by x from smallest to largest (breaking ties by y), and name them ${listJoin(P.map((p) => p.label))} in that order. The leftmost point A and the rightmost point ${name(n - 1)} are always on the hull.`,
      `まず点を x 座標の小さい順に並べ（x が同じなら y で比べます）、順に ${listJoin(P.map((p) => p.label))} と名前を付けます。いちばん左の A といちばん右の ${name(n - 1)} は必ず凸包の上にあります。`) });
    const walk = (order, st, where) => {
      order.forEach((i) => {
        const p = P[i];
        while (st.length >= 2) {
          const a = st[st.length - 2], b = st[st.length - 1];
          const c = cross(P[a], P[b], p);
          const turn = [{ a: P[a], b: P[b], state: 'compare' }, { a: P[b], b: p, state: 'compare' }];
          if (c > 0) {
            st.push(i);
            snap({ line: 10, segs: [], ptState: { [i]: 'current' }, top: 'changed', msg: V.L(`看 ${name(a)} → ${name(b)} → ${p.label}：叉積 = ${c}，是正的，向左轉，沒問題。把 ${p.label} ${pt(p)} 推進堆疊。`,
              `Look at ${name(a)} → ${name(b)} → ${p.label}: the cross product is ${c}, which is positive, a left turn, so all is well. Push ${p.label} ${pt(p)} onto the stack.`,
              `${name(a)} → ${name(b)} → ${p.label} を見ます：外積 = ${c} で正、左に曲がっているので問題ありません。${p.label} ${pt(p)} をスタックに積みます。`) });
            return;
          }
          snap({
            line: 9, segs: turn, ptState: { [b]: 'bad', [i]: 'current' }, top: 'bad',
            msg: V.L(`看 ${name(a)} → ${name(b)} → ${p.label}：叉積 = ${neg(c)}，` + (c < 0 ? `是負的，在 ${name(b)} 這裡向右轉了。` : '剛好是 0，三點共線。') +
              `沿著${where}前進時只能一直向左轉，所以 ${name(b)} 不可能是凸包的頂點，把它從堆疊彈出。`,
            `Look at ${name(a)} → ${name(b)} → ${p.label}: the cross product is ${neg(c)}` + (c < 0 ? `, which is negative, so the path turns right at ${name(b)}. ` : ', so the three points are collinear. ') +
              `Moving along ${where}, we may only ever turn left, so ${name(b)} can't be a vertex of the hull. Pop it off the stack.`,
            `${name(a)} → ${name(b)} → ${p.label} を見ます：外積 = ${neg(c)} で、` + (c < 0 ? `負なので ${name(b)} で右に曲がっています。` : 'ちょうど 0 なので 3 点は同じ直線上にあります。') +
              `${where}進むときは左に曲がり続けるしかないので、${name(b)} は凸包の頂点にはなれません。スタックから取り出します。`),
          });
          st.pop();
        }
        st.push(i);
        snap({ line: 10, ptState: { [i]: 'current' }, top: 'changed', msg: V.L(`堆疊裡${st.length === 1 ? '是空的' : '只有一個點'}，沒有轉彎可以檢查，直接把 ${p.label} ${pt(p)} 推進堆疊。`,
          `The stack ${st.length === 1 ? 'was empty' : 'held only one point'}, so there's no turn to check. Push ${p.label} ${pt(p)} straight onto the stack.`,
          `スタックが${st.length === 1 ? '空' : '1 点だけ'}なので、調べる曲がり方がありません。${p.label} ${pt(p)} をそのままスタックに積みます。`) });
      });
    };
    snap({ line: 12, msg: V.L('第一趟：從左往右，沿著下緣走，建立「下凸殼」。堆疊（畫面下方）裡放的是目前認為在下凸殼上的點。',
      'First pass: walk from left to right along the bottom edge to build the "lower hull." The stack (below the picture) holds the points we currently believe are on the lower hull.',
      '1 回目：左から右へ、下の縁に沿って進み、「下側凸包」を作ります。スタック（画面の下）には、いま下側凸包の上にあると考えている点が入っています。') });
    walk(P.map((_, i) => i), lower, V.L('下凸殼從左往右', 'the lower hull from left to right', '下側凸包を左から右へ'));
    snap({ line: 13, msg: V.L(`下凸殼完成了：${lower.map(name).join(' → ')}（綠色）。第二趟從右往左，沿著上緣走，用一模一樣的規則建立「上凸殼」。`,
      `The lower hull is finished: ${lower.map(name).join(' → ')} (green). The second pass walks from right to left along the top edge and uses exactly the same rule to build the "upper hull."`,
      `下側凸包ができました：${lower.map(name).join(' → ')}（緑）。2 回目は右から左へ、上の縁に沿って進み、まったく同じ規則で「上側凸包」を作ります。`) });
    phase = 'upper';
    walk(P.map((_, i) => n - 1 - i), upper, V.L('上凸殼從右往左', 'the upper hull from right to left', '上側凸包を右から左へ'));
    const hull = lower.slice(0, -1).concat(upper.slice(0, -1));
    phase = 'done';
    const ptState = {};
    hull.forEach((i) => { ptState[i] = 'found'; });
    F.push({
      pts: P, ptState, segs: hull.map((v, k) => ({ a: P[v], b: P[hull[(k + 1) % hull.length]], state: 'found' })),
      polys: [{ pts: hull.map((i) => P[i]), state: 'found' }], stack: hull.map(name), stackStates: {}, stackTitle: V.L('凸包（逆時針）', 'Convex hull (counterclockwise)', '凸包（反時計回り）'), line: 14,
      msg: V.L(`完成了！把下凸殼和上凸殼接起來（頭尾重複的點只留一次），凸包依逆時針順序是 ${hull.map(name).join(' → ')}，一共 ${hull.length} 個頂點。每個點在每一趟最多被推進、彈出各一次，所以排序之後只要 O(n)，整體是 O(n log n)。`,
        `Done! Join the lower and upper hulls (keeping each shared endpoint just once), and the hull in counterclockwise order is ${hull.map(name).join(' → ')}, with ${hull.length} vertices in all. In each pass every point is pushed and popped at most once, so after sorting it takes only O(n), and the whole thing is O(n log n).`,
        `完成です！ 下側凸包と上側凸包をつなぐと（両端で重なる点は 1 回だけ残します）、凸包は反時計回りに ${hull.map(name).join(' → ')} で、頂点は全部で ${hull.length} 個です。各回で、どの点も積まれるのも取り出されるのも高々 1 回なので、ソートの後は O(n) で済み、全体では O(n log n) です。`),
    });
    return F;
  }

  function stackView(fig, makeScene, legend) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), title = V.el('p'), bottom = V.el('div');
    title.setAttribute('style', 'margin:0.6rem 0 0.2rem;font-size:0.85rem;color:var(--muted, #6b6b73)');
    stage.replaceChildren(top, title, bottom);
    V.legend(fig, legend);
    const pl = makeScene(top);
    const drawStack = V.cells(bottom);
    const player = new V.Player(fig, (f) => {
      drawScene(pl, f);
      title.textContent = f.stackTitle || '';
      drawStack({ cells: f.stack, states: f.stackStates });
    });
    return { pl, player };
  }

  // 點一下方格紙：空白處加一個點，已經有點的地方把它拿掉
  function clickToggle(pl, getPoints, setPoints, limit) {
    pl.svg.style.cursor = 'crosshair';
    pl.svg.addEventListener('click', (e) => {
      const q = pl.toPlane(e);
      const pts = getPoints();
      const k = pts.findIndex((p) => p.x === q.x && p.y === q.y);
      if (k >= 0) pts.splice(k, 1);
      else if (pts.length < limit) pts.push(q);
      setPoints(pts);
    });
  }

  function randomPoints(count, w, h, minGap) {
    const pts = [];
    let guard = 0;
    while (pts.length < count && guard++ < 2000) {
      const p = { x: V.rand(0, w), y: V.rand(0, h) };
      if (pts.every((q) => dist2(p, q) >= minGap * minGap)) pts.push(p);
    }
    return pts;
  }

  function setupHull(fig) {
    const W = 14, H = 9;
    const { pl, player } = stackView(fig, (box) => plane(box, { w: W, h: H, unit: 34, label: V.L('方格紙上的點與正在建立的凸包', 'Points on grid paper and the convex hull being built', '方眼紙上の点と、作成中の凸包') }),
      [['current', V.L('正在處理的點', 'Point being handled', '処理中の点')], ['key', V.L('在堆疊裡的點', 'Points on the stack', 'スタック内の点')],
        ['compare', V.L('正在檢查的轉彎', 'Turn being checked', '調べている曲がり方')], ['bad', V.L('被彈出的點', 'Popped point', '取り出された点')],
        ['good', V.L('完成的下凸殼', 'Finished lower hull', '完成した下側凸包')], ['found', V.L('凸包', 'Convex hull', '凸包')]]);
    let pts = [];
    const run = () => player.load(hullFrames(pts));
    clickToggle(pl, () => pts.map((p) => ({ x: p.x, y: p.y })), (next) => { pts = next; run(); }, 16);
    player.extra.append(
      V.button(V.L('換一組隨機的點', 'New random points', '別のランダムな点にする'), () => { pts = randomPoints(V.narrow() ? 8 : 11, W, H, 1.5); run(); }),
      V.button(V.L('很多點排成一直線', 'Many points in a line', '多くの点が一直線に並ぶ'), () => { pts = [[1, 1], [3, 2], [5, 3], [7, 4], [9, 5], [11, 6], [4, 6], [9, 1]].map(([x, y]) => ({ x, y })); run(); }),
      V.button(V.L('圍成一個圓', 'Points in a circle', '円形に並ぶ'), () => { pts = [[7, 1], [10, 2], [12, 5], [10, 8], [7, 9], [4, 8], [2, 5], [4, 2], [7, 5], [8, 4]].map(([x, y]) => ({ x, y })); run(); }),
    );
    const hint = V.el('span', null, V.L('也可以點一下方格紙：空白處會加一個點，點在已有的點上會把它拿掉。',
      'You can also click the grid paper: clicking an empty spot adds a point, and clicking an existing point removes it.',
      '方眼紙をクリックすることもできます。空いている所をクリックすると点が増え、既存の点をクリックするとその点が消えます。'));
    hint.setAttribute('style', 'font-size:0.82rem;color:var(--muted, #6b6b73)');
    player.extra.append(hint);
    pts = [[1, 3], [3, 7], [4, 1], [5, 4], [7, 8], [8, 2], [9, 5], [11, 7], [12, 3], [6, 6]].map(([x, y]) => ({ x, y }));
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 4. 最近點對：分治法                                                  */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（頁面上的 Python）：1 def closest、2–3 點很少就兩兩比較、5 切開、6 δ² = min、7 帶子、11–12 y 差太多就停、13 比較、14 更新、15 return
  function closestFrames(input) {
    const P = prepare(input), n = P.length, F = [];
    let computed = 0;
    const snap = (o) => {
      const ptState = {};
      if (o.range) P.forEach((_, i) => { if (i < o.range[0] || i >= o.range[1]) ptState[i] = 'dim'; });
      (o.strip || []).forEach((i) => { ptState[i] = 'key'; });
      if (o.best) o.best.forEach((i) => { ptState[i] = 'found'; });
      if (o.pair) o.pair.forEach((i) => { ptState[i] = 'compare'; });
      const segs = [];
      if (o.best) segs.push({ a: P[o.best[0]], b: P[o.best[1]], state: 'found' });
      if (o.pair) segs.push({ a: P[o.pair[0]], b: P[o.pair[1]], state: o.pairState || 'compare' });
      const stack = o.strip ? o.strip.map((i) => P[i].label) : [];
      F.push({ pts: P, ptState, segs, band: o.band || null, vline: o.vline ?? null, stack, stackStates: o.stackStates || {}, stackTitle: o.strip ? V.L('帶子裡的點（依 y 由小到大）', 'Points in the strip (by y, smallest first)', '帯の中の点（y の小さい順）') : '', line: o.line, msg: o.msg });
    };
    if (n < 2) {
      snap({ line: 1, msg: V.L('至少要有兩個點，才談得上「最近的一對」。點一下方格紙加幾個點吧。',
        'You need at least two points before there can be a "closest pair." Click the grid paper to add a few points.',
        '「いちばん近い 2 点」を考えるには、少なくとも 2 点必要です。方眼紙をクリックして点を何個か足しましょう。') });
      return F;
    }
    snap({ line: 1, msg: V.L(`方格紙上有 ${n} 個點，我們要找出距離最近的兩個點。暴力法要檢查 ${n} × ${n - 1} ÷ 2 = ${(n * (n - 1)) / 2} 對；分治法會把點切成左右兩半，各自解決，再小心處理「一個在左、一個在右」的點對。`,
      `There are ${n} points on the grid paper, and we want the two that are closest together. Brute force checks ${n} × ${n - 1} ÷ 2 = ${(n * (n - 1)) / 2} pair${n === 2 ? '' : 's'}; divide and conquer splits the points into left and right halves, solves each half, and then carefully handles the pairs with "one point on the left and one on the right."`,
      `方眼紙に ${n} 個の点があり、いちばん近い 2 点を探します。総当たりでは ${n} × ${n - 1} ÷ 2 = ${(n * (n - 1)) / 2} 組を調べます。分割統治法では点を左右半分に分けてそれぞれ解き、そのあと「片方が左、片方が右」の組を注意深く扱います。`) });
    snap({ line: 1, msg: V.L(`先把點依 x 座標排好，依序命名為 ${P.map((p) => p.label).join('、')}。`,
      `First sort the points by x and name them ${listJoin(P.map((p) => p.label))} in that order.`,
      `まず点を x 座標の順に並べ、順に ${listJoin(P.map((p) => p.label))} と名前を付けます。`) });
    const lbl = (i) => P[i].label;
    const rec = (lo, hi) => {
      const k = hi - lo;
      if (k <= 3) {
        snap({ line: 2, range: [lo, hi], msg: V.L(`${lbl(lo)} 到 ${lbl(hi - 1)} 這一段只有 ${k} 個點，切下去沒什麼好處，直接兩兩比較。`,
          `The stretch from ${lbl(lo)} to ${lbl(hi - 1)} has only ${k} points. Splitting it further wouldn't help, so just compare every pair directly.`,
          `${lbl(lo)} から ${lbl(hi - 1)} までの区間には点が ${k} 個しかないので、これ以上分けても得がありません。すべての組を直接比べます。`) });
        let best = null, bd = Infinity;
        for (let i = lo; i < hi; i++) {
          for (let j = i + 1; j < hi; j++) {
            const d = dist2(P[i], P[j]);
            computed++;
            const better = d < bd;
            snap({ line: 3, range: [lo, hi], best: best && !better ? best : null, pair: [i, j], pairState: better ? 'compare' : 'bad',
              msg: V.L(`比較 ${lbl(i)} ${pt(P[i])} 和 ${lbl(j)} ${pt(P[j])}：距離 = ${rootText(d)}。${better ? (best ? '比目前最近的還要近，換成這一對。' : '這是這一段的第一對，先記下來。') : '沒有比較近。'}`,
                `Compare ${lbl(i)} ${pt(P[i])} and ${lbl(j)} ${pt(P[j])}: distance = ${rootText(d)}. ${better ? (best ? "That's closer than the closest pair so far, so this pair takes over." : "This is the first pair in this stretch, so jot it down.") : "It isn't any closer."}`,
                `${lbl(i)} ${pt(P[i])} と ${lbl(j)} ${pt(P[j])} を比べます：距離 = ${rootText(d)}。${better ? (best ? 'これまででいちばん近い組よりも近いので、この組に入れ替えます。' : 'この区間で最初の組なので、まず記録します。') : '近くはなりませんでした。'}`) });
            if (better) { bd = d; best = [i, j]; }
          }
        }
        return { d: bd, pair: best };
      }
      const mid = lo + Math.floor(k / 2), lx = P[mid].x;
      snap({ line: 5, range: [lo, hi], vline: lx, msg: V.L(`${lbl(lo)} 到 ${lbl(hi - 1)} 這一段有 ${k} 個點。從中間切開：左半是 ${lbl(lo)} 到 ${lbl(mid - 1)}，右半是 ${lbl(mid)} 到 ${lbl(hi - 1)}，分界線畫在 x = ${lx}。先分別處理左右兩半。`,
        `The stretch from ${lbl(lo)} to ${lbl(hi - 1)} has ${k} points. Split it down the middle: the left half is ${lbl(lo)} to ${lbl(mid - 1)}, the right half is ${lbl(mid)} to ${lbl(hi - 1)}, and the dividing line is drawn at x = ${lx}. First handle the two halves separately.`,
        `${lbl(lo)} から ${lbl(hi - 1)} までの区間には点が ${k} 個あります。真ん中で分けます：左半分は ${lbl(lo)} から ${lbl(mid - 1)}、右半分は ${lbl(mid)} から ${lbl(hi - 1)} で、境界線は x = ${lx} に引きます。まず左右の半分をそれぞれ処理します。`) });
      const L = rec(lo, mid), R = rec(mid, hi);
      const half = L.d <= R.d ? L : R;
      let bd = half.d, bp = half.pair;
      const delta = Math.sqrt(bd);
      snap({ line: 6, range: [lo, hi], vline: lx, best: bp, msg: V.L(`回到 ${lbl(lo)} 到 ${lbl(hi - 1)} 這一段：左半最近的距離是 ${rootText(L.d)}，右半是 ${rootText(R.d)}，取比較小的當作 δ = ${rootText(bd)}。可是，最近的一對也可能一個在左、一個在右！`,
        `Back to the stretch from ${lbl(lo)} to ${lbl(hi - 1)}: the closest distance in the left half is ${rootText(L.d)} and in the right half ${rootText(R.d)}; take the smaller one as δ = ${rootText(bd)}. But the closest pair might have one point on the left and one on the right!`,
        `${lbl(lo)} から ${lbl(hi - 1)} までの区間に戻ります：左半分の最短距離は ${rootText(L.d)}、右半分は ${rootText(R.d)} で、小さいほうを δ = ${rootText(bd)} とします。でも、いちばん近い組は片方が左、片方が右にあるかもしれません！`) });
      const strip = [];
      for (let i = lo; i < hi; i++) if ((P[i].x - lx) ** 2 < bd) strip.push(i);
      strip.sort((a, b) => P[a].y - P[b].y || P[a].x - P[b].x);
      const band = [lx - delta, lx + delta];
      snap({
        line: 7, range: [lo, hi], vline: lx, band, best: bp, strip,
        msg: strip.length > 1
          ? V.L(`只有離分界線不到 δ 的點，才有機會和另一邊的點組成更近的一對，也就是黃色帶子裡的 ${strip.length} 個點：${strip.map(lbl).join('、')}。把它們依 y 座標排好，放在下方。`,
            `Only points less than δ from the dividing line have any chance of forming a closer pair with a point on the other side. Those are the ${strip.length} points in the yellow strip: ${listJoin(strip.map(lbl))}. Sort them by y and line them up below.`,
            `境界線からの距離が δ 未満の点だけが、反対側の点ともっと近い組を作れる可能性があります。それが黄色い帯の中の ${strip.length} 個の点：${listJoin(strip.map(lbl))} です。y 座標の順に並べて、下に置きます。`)
          : V.L(`離分界線不到 δ 的點只有 ${strip.length} 個，湊不出跨過中線的一對，這一段的答案就是 δ。`,
            `${strip.length === 0 ? 'No points are' : 'Only 1 point is'} less than δ from the dividing line, so no pair can cross the middle, and the answer for this stretch is δ.`,
            `境界線からの距離が δ 未満の点は ${strip.length} 個しかなく、真ん中をまたぐ組が作れません。この区間の答えは δ です。`),
      });
      for (let a = 0; a < strip.length; a++) {
        for (let b = a + 1; b < strip.length && (P[strip[b]].y - P[strip[a]].y) ** 2 < bd; b++) {
          const i = strip[a], j = strip[b];
          const d = dist2(P[i], P[j]);
          computed++;
          const better = d < bd;
          snap({
            line: better ? 14 : 13, range: [lo, hi], vline: lx, band, best: better ? null : bp, strip, pair: [i, j], pairState: better ? 'compare' : 'bad',
            stackStates: { [a]: 'current', [b]: 'compare' },
            msg: V.L(`比較帶子裡的 ${lbl(i)} ${pt(P[i])} 和 ${lbl(j)} ${pt(P[j])}：y 只差 ${P[j].y - P[i].y}，距離 = ${rootText(d)}。` + (better ? `比 δ 還近！更新 δ = ${rootText(d)}。` : '沒有比 δ 近。'),
              `Compare ${lbl(i)} ${pt(P[i])} and ${lbl(j)} ${pt(P[j])} in the strip: their y values differ by only ${P[j].y - P[i].y}, and the distance is ${rootText(d)}. ` + (better ? `That's closer than δ! Update δ = ${rootText(d)}.` : "It isn't closer than δ."),
              `帯の中の ${lbl(i)} ${pt(P[i])} と ${lbl(j)} ${pt(P[j])} を比べます：y の差は ${P[j].y - P[i].y} だけで、距離 = ${rootText(d)}。` + (better ? `δ より近い！ δ = ${rootText(d)} に更新します。` : 'δ より近くはありません。')),
          });
          if (better) { bd = d; bp = [i, j]; }
        }
      }
      if (strip.length > 1) {
        snap({ line: 12, range: [lo, hi], vline: lx, band, best: bp, strip, msg: V.L(`帶子檢查完了。每個點只要和它後面「y 差不到 δ」的少數幾個點比較就好，再往後的點光是上下距離就已經超過 δ，不可能更近。`,
          'The strip has been checked. Each point only needs to be compared with the few points after it whose y differs by less than δ; any point farther along is already more than δ away vertically alone, so it can\'t be closer.',
          '帯のチェックが終わりました。各点は、後ろにある「y の差が δ 未満」の数個の点と比べるだけで十分です。それより後ろの点は上下の距離だけですでに δ を超えているので、もっと近くなることはありません。') });
      }
      snap({ line: 15, range: [lo, hi], best: bp, msg: V.L(`${lbl(lo)} 到 ${lbl(hi - 1)} 這一段最近的一對是 ${lbl(bp[0])} 和 ${lbl(bp[1])}，距離 ${rootText(bd)}。`,
        `The closest pair in the stretch from ${lbl(lo)} to ${lbl(hi - 1)} is ${lbl(bp[0])} and ${lbl(bp[1])}, at distance ${rootText(bd)}.`,
        `${lbl(lo)} から ${lbl(hi - 1)} までの区間でいちばん近い組は ${lbl(bp[0])} と ${lbl(bp[1])} で、距離は ${rootText(bd)} です。`) });
      return { d: bd, pair: bp };
    };
    const ans = rec(0, n);
    snap({ line: 0, best: ans.pair, msg: V.L(`完成了！最近的一對是 ${lbl(ans.pair[0])} ${pt(P[ans.pair[0]])} 和 ${lbl(ans.pair[1])} ${pt(P[ans.pair[1]])}，距離 ${rootText(ans.d)}。這次一共算了 ${computed} 次距離，暴力法要算 ${(n * (n - 1)) / 2} 次。點越多，差距越明顯：分治法是 O(n log n)。`,
      `Done! The closest pair is ${lbl(ans.pair[0])} ${pt(P[ans.pair[0]])} and ${lbl(ans.pair[1])} ${pt(P[ans.pair[1]])}, at distance ${rootText(ans.d)}. This run computed ${computed} distance${computed === 1 ? '' : 's'}, while brute force would compute ${(n * (n - 1)) / 2}. The more points there are, the bigger the gap: divide and conquer is O(n log n).`,
      `完成です！ いちばん近い組は ${lbl(ans.pair[0])} ${pt(P[ans.pair[0]])} と ${lbl(ans.pair[1])} ${pt(P[ans.pair[1]])} で、距離は ${rootText(ans.d)} です。今回は距離を ${computed} 回計算しました。総当たりなら ${(n * (n - 1)) / 2} 回です。点が多いほど差ははっきりします：分割統治法は O(n log n) です。`) });
    return F;
  }

  function setupClosest(fig) {
    const W = 16, H = 10;
    const { pl, player } = stackView(fig, (box) => plane(box, { w: W, h: H, unit: 30,
      label: V.L('方格紙上的點、分界線，以及分界線兩側寬度為 δ 的帶子', 'Points on grid paper, the dividing line, and the strip of width δ on each side of it', '方眼紙上の点、境界線、そして境界線の両側にある幅 δ の帯') }),
      [['compare', V.L('正在比較的一對', 'Pair being compared', '比べている組')], ['found', V.L('目前最近的一對', 'Closest pair so far', 'いまいちばん近い組')],
        ['key', V.L('帶子裡的點', 'Points in the strip', '帯の中の点')], ['frontier', V.L('分界線兩側的帶子', 'Strip around the dividing line', '境界線の両側の帯')],
        ['dim', V.L('不在這一段的點', 'Points outside this stretch', 'この区間の外の点')]]);
    let pts = [];
    const run = () => player.load(closestFrames(pts));
    clickToggle(pl, () => pts.map((p) => ({ x: p.x, y: p.y })), (next) => { pts = next; run(); }, 16);
    const CROSS = [[1, 2], [2, 8], [4, 5], [6, 1], [7, 7], [9, 6], [11, 2], [12, 9], [14, 4], [15, 8]];
    player.extra.append(
      V.button(V.L('換一組隨機的點', 'New random points', '別のランダムな点にする'), () => { pts = randomPoints(V.narrow() ? 8 : 10, W, H, 1.5); run(); }),
      V.button(V.L('最近的一對跨過中線', 'Closest pair crosses the middle', 'いちばん近い組が真ん中をまたぐ'), () => { pts = CROSS.map(([x, y]) => ({ x, y })); run(); }),
    );
    const hint = V.el('span', null, V.L('也可以點一下方格紙，加上或拿掉一個點。', 'You can also click the grid paper to add or remove a point.', '方眼紙をクリックして、点を足したり消したりすることもできます。'));
    hint.setAttribute('style', 'font-size:0.82rem;color:var(--muted, #6b6b73)');
    player.extra.append(hint);
    pts = CROSS.map(([x, y]) => ({ x, y }));
    run();
  }

  const toPts = (arr) => arr.map(([x, y]) => ({ x, y }));
  V.register('ext-geo-orientation', setupOrientation, () => [[
    { msg: orientationReport({ x: 2, y: 2 }, { x: 8, y: 3 }, { x: 5, y: 7 }).msg },
    { msg: orientationReport({ x: 2, y: 6 }, { x: 9, y: 5 }, { x: 6, y: 1 }).msg },
    { msg: orientationReport({ x: 1, y: 1 }, { x: 5, y: 3 }, { x: 11, y: 6 }).msg },
    { msg: orientationReport({ x: 1, y: 1 }, { x: 5, y: 3 }, { x: 3, y: 2 }).msg },
    { msg: orientationReport({ x: 4, y: 4 }, { x: 4, y: 4 }, { x: 3, y: 2 }).msg },
  ]]);
  V.register('ext-geo-segments', setupSegments, () => [[
    [[1, 1], [10, 6], [2, 7], [9, 2]], [[1, 6], [5, 7], [3, 1], [10, 4]], [[1, 2], [11, 2], [6, 7], [6, 2]],
    [[1, 1], [7, 4], [5, 3], [11, 6]], [[1, 1], [3, 2], [7, 4], [11, 6]], [[1, 4], [4, 4], [7, 1], [7, 7]], [[2, 2], [2, 2], [2, 2], [5, 5]],
  ].map((s) => ({ msg: segmentReport(...toPts(s)).msg }))]);
  V.register('ext-geo-hull', setupHull, () => [
    hullFrames(toPts([[1, 3], [3, 7], [4, 1], [5, 4], [7, 8], [8, 2], [9, 5], [11, 7], [12, 3], [6, 6]])),
    hullFrames(toPts([[1, 1], [3, 2], [5, 3], [7, 4], [9, 5], [11, 6], [4, 6], [9, 1]])),
    hullFrames(toPts([[1, 1], [2, 2], [3, 3]])), hullFrames(toPts([[1, 1], [1, 1]])), hullFrames(toPts([[0, 0], [4, 0], [4, 4], [0, 4], [2, 2], [2, 0]])),
  ]);
  V.register('ext-geo-closest', setupClosest, () => [
    closestFrames(toPts([[1, 2], [2, 8], [4, 5], [6, 1], [7, 7], [9, 6], [11, 2], [12, 9], [14, 4], [15, 8]])),
    closestFrames(toPts([[0, 0], [3, 4]])), closestFrames(toPts([[5, 5]])), closestFrames(toPts([[1, 1], [1, 5], [1, 2], [1, 9], [2, 1], [2, 7], [3, 3]])),
  ]);
})();
