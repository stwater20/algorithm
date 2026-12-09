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
      const c = V.svg('circle', { r: 13, tabindex: '0', role: 'button', 'aria-label': `點 ${names[k]}，可以用方向鍵移動`, style: 'fill:transparent;cursor:grab' });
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
    if (ux === 0 && uy === 0) return { c, msg: 'p 和 q 疊在同一個位置，「從 p 往 q 看」的方向沒有定義，叉積自然是 0。把它們拉開一點吧。' };
    const head = `向量 p→q = (${neg(ux)}, ${neg(uy)})，向量 p→r = (${neg(vx)}, ${neg(vy)})。叉積 = ${paren(ux)} × ${paren(vy)} − ${paren(uy)} × ${paren(vx)} = ${neg(c)}`;
    if (c > 0) return { c, msg: `${head}，是正的：從 p 往 q 看，r 在左手邊（淡綠色那一側），p → q → r 是逆時針、向左轉。三角形 pqr 的面積是 ${c} ÷ 2 = ${c / 2}。` };
    if (c < 0) return { c, msg: `${head}，是負的：從 p 往 q 看，r 在右手邊，p → q → r 是順時針、向右轉。三角形 pqr 的面積是 ${-c} ÷ 2 = ${-c / 2}。` };
    return { c, msg: `${head}，剛好是 0：三個點在同一條直線上（共線），不左轉也不右轉，三角形被壓扁成一條線。` + (onSegment(p, q, r) ? '而且 r 落在線段 pq 上。' : '不過 r 不在線段 pq 上，而是在它的延長線上。') };
  }

  function setupOrientation(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = fig.querySelector('.viz-msg');
    V.legend(fig, [['good', '左轉（叉積 > 0）'], ['bad', '右轉（叉積 < 0）'], ['compare', '共線（叉積 = 0）'], ['key', '向量 p→q'], ['path', '向量 p→r']]);
    const pl = plane(stage, { w: 12, h: 8, unit: 40, drag: true, label: '方格紙上的三個點 p、q、r，以及從 p 出發的兩個向量' });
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
      V.button('左轉的例子', () => set([[2, 2], [8, 3], [5, 7]])),
      V.button('右轉的例子', () => set([[2, 6], [9, 5], [6, 1]])),
      V.button('共線的例子', () => set([[1, 1], [5, 3], [11, 6]])),
      V.button('換一組隨機的點', () => set([0, 1, 2].map(() => [V.rand(0, 12), V.rand(0, 8)]))),
    );
    msg.after(extra);
    draw();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 兩條線段相交嗎？                                                  */
  /* ------------------------------------------------------------------ */
  function segmentReport(a, b, c, d) {
    const d1 = cross(c, d, a), d2 = cross(c, d, b), d3 = cross(a, b, c), d4 = cross(a, b, d);
    const head = `以 CD 為準：A 的叉積是 ${neg(d1)}、B 的叉積是 ${neg(d2)}；以 AB 為準：C 的叉積是 ${neg(d3)}、D 的叉積是 ${neg(d4)}。`;
    const opp = (u, v) => (u > 0 && v < 0) || (u < 0 && v > 0);
    const same = (u, v) => (u > 0 && v > 0) || (u < 0 && v < 0);
    if (opp(d1, d2) && opp(d3, d4)) {
      const t = d1 / (d1 - d2);
      const ix = a.x + t * (b.x - a.x), iy = a.y + t * (b.y - a.y);
      const fmt = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(2));
      return { hit: true, at: { x: ix, y: iy }, msg: `${head}A、B 分在 CD 的兩側（叉積一正一負），C、D 也分在 AB 的兩側，兩條線段互相「跨過」對方，所以一定相交，交點大約在 (${fmt(ix)}, ${fmt(iy)})。` };
    }
    const checks = [[d1, c, d, a, 'A', 'CD'], [d2, c, d, b, 'B', 'CD'], [d3, a, b, c, 'C', 'AB'], [d4, a, b, d, 'D', 'AB']];
    for (const [v, s, e, p, name, seg] of checks) {
      if (v === 0 && onSegment(s, e, p)) {
        return { hit: true, at: p, msg: `${head}${name} 的叉積是 0，表示 ${name} 和線段 ${seg} 在同一條直線上；再檢查座標範圍，${name} ${pt(p)} 確實落在線段 ${seg} 上，所以兩條線段相交（至少碰在 ${name} 這一點）。這就是需要特別處理的共線情況。` };
      }
    }
    if (d1 === 0 && d2 === 0 && d3 === 0 && d4 === 0) {
      return { hit: false, msg: `${head}四個叉積全是 0，四個點都在同一條直線上。不過沿著這條直線看，兩段並沒有重疊的部分，所以不相交。只看叉積的正負號會被騙，一定要再檢查座標範圍。` };
    }
    if (same(d1, d2)) return { hit: false, msg: `${head}A、B 的叉積同號，代表 A、B 都在 CD 所在直線的同一側，AB 連那條直線都碰不到，所以不相交。` };
    if (same(d3, d4)) return { hit: false, msg: `${head}C、D 的叉積同號，代表 C、D 都在 AB 所在直線的同一側，CD 連那條直線都碰不到，所以不相交。` };
    return { hit: false, msg: `${head}有一個叉積是 0，代表某個端點和另一條線段共線，但它落在線段的延長線上，而不是線段上，所以不相交。` };
  }

  function setupSegments(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = fig.querySelector('.viz-msg');
    V.legend(fig, [['key', '線段 AB'], ['path', '線段 CD'], ['found', '相交的位置（不相交時線段畫成虛線）']]);
    const pl = plane(stage, { w: 12, h: 8, unit: 40, drag: true, label: '方格紙上的兩條線段 AB 和 CD' });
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
      msg.textContent = (rep.hit ? '相交。' : '不相交。') + rep.msg;
    };
    const place = draggable(pl, P, names, draw);
    const set = (pts) => { pts.forEach((p, k) => { P[k].x = p[0]; P[k].y = p[1]; }); draw(); };
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.button('互相跨過', () => set([[1, 1], [10, 6], [2, 7], [9, 2]])),
      V.button('在同一側', () => set([[1, 6], [5, 7], [3, 1], [10, 4]])),
      V.button('T 字形：端點落在線段上', () => set([[1, 2], [11, 2], [6, 7], [6, 2]])),
      V.button('共線而且重疊', () => set([[1, 1], [7, 4], [5, 3], [11, 6]])),
      V.button('共線但分開', () => set([[1, 1], [3, 2], [7, 4], [11, 6]])),
      V.button('延長線碰到，線段沒碰到', () => set([[1, 4], [4, 4], [7, 1], [7, 7]])),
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
        stackTitle: o.stackTitle || (phase === 'lower' ? '下凸殼的堆疊' : '上凸殼的堆疊'), line: o.line, msg: o.msg,
      });
    };
    if (n < 3) {
      snap({ line: 3, msg: `只有 ${n} 個不同的點，圍不出面積。點一下方格紙加幾個點，再試一次吧。` });
      return F;
    }
    snap({ line: 1, msg: `方格紙上有 ${n} 個點。想像用一條橡皮筋把它們全部圍起來，橡皮筋最後貼住的那些點，就是凸包（convex hull）的頂點。` });
    snap({ line: 2, msg: `先把點依照 x 座標由小到大排好（x 一樣就比 y），依序命名為 ${P.map((p) => p.label).join('、')}。最左邊的 A 和最右邊的 ${name(n - 1)} 一定在凸包上。` });
    const walk = (order, st, where) => {
      order.forEach((i) => {
        const p = P[i];
        while (st.length >= 2) {
          const a = st[st.length - 2], b = st[st.length - 1];
          const c = cross(P[a], P[b], p);
          const turn = [{ a: P[a], b: P[b], state: 'compare' }, { a: P[b], b: p, state: 'compare' }];
          if (c > 0) {
            st.push(i);
            snap({ line: 10, segs: [], ptState: { [i]: 'current' }, top: 'changed', msg: `看 ${name(a)} → ${name(b)} → ${p.label}：叉積 = ${c}，是正的，向左轉，沒問題。把 ${p.label} ${pt(p)} 推進堆疊。` });
            return;
          }
          snap({
            line: 9, segs: turn, ptState: { [b]: 'bad', [i]: 'current' }, top: 'bad',
            msg: `看 ${name(a)} → ${name(b)} → ${p.label}：叉積 = ${neg(c)}，` + (c < 0 ? `是負的，在 ${name(b)} 這裡向右轉了。` : '剛好是 0，三點共線。') +
              `沿著${where}前進時只能一直向左轉，所以 ${name(b)} 不可能是凸包的頂點，把它從堆疊彈出。`,
          });
          st.pop();
        }
        st.push(i);
        snap({ line: 10, ptState: { [i]: 'current' }, top: 'changed', msg: `堆疊裡${st.length === 1 ? '是空的' : '只有一個點'}，沒有轉彎可以檢查，直接把 ${p.label} ${pt(p)} 推進堆疊。` });
      });
    };
    snap({ line: 12, msg: '第一趟：從左往右，沿著下緣走，建立「下凸殼」。堆疊（畫面下方）裡放的是目前認為在下凸殼上的點。' });
    walk(P.map((_, i) => i), lower, '下凸殼從左往右');
    snap({ line: 13, msg: `下凸殼完成了：${lower.map(name).join(' → ')}（綠色）。第二趟從右往左，沿著上緣走，用一模一樣的規則建立「上凸殼」。` });
    phase = 'upper';
    walk(P.map((_, i) => n - 1 - i), upper, '上凸殼從右往左');
    const hull = lower.slice(0, -1).concat(upper.slice(0, -1));
    phase = 'done';
    const ptState = {};
    hull.forEach((i) => { ptState[i] = 'found'; });
    F.push({
      pts: P, ptState, segs: hull.map((v, k) => ({ a: P[v], b: P[hull[(k + 1) % hull.length]], state: 'found' })),
      polys: [{ pts: hull.map((i) => P[i]), state: 'found' }], stack: hull.map(name), stackStates: {}, stackTitle: '凸包（逆時針）', line: 14,
      msg: `完成了！把下凸殼和上凸殼接起來（頭尾重複的點只留一次），凸包依逆時針順序是 ${hull.map(name).join(' → ')}，一共 ${hull.length} 個頂點。每個點在每一趟最多被推進、彈出各一次，所以排序之後只要 O(n)，整體是 O(n log n)。`,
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
    const { pl, player } = stackView(fig, (box) => plane(box, { w: W, h: H, unit: 34, label: '方格紙上的點與正在建立的凸包' }),
      [['current', '正在處理的點'], ['key', '在堆疊裡的點'], ['compare', '正在檢查的轉彎'], ['bad', '被彈出的點'], ['good', '完成的下凸殼'], ['found', '凸包']]);
    let pts = [];
    const run = () => player.load(hullFrames(pts));
    clickToggle(pl, () => pts.map((p) => ({ x: p.x, y: p.y })), (next) => { pts = next; run(); }, 16);
    player.extra.append(
      V.button('換一組隨機的點', () => { pts = randomPoints(V.narrow() ? 8 : 11, W, H, 1.5); run(); }),
      V.button('很多點排成一直線', () => { pts = [[1, 1], [3, 2], [5, 3], [7, 4], [9, 5], [11, 6], [4, 6], [9, 1]].map(([x, y]) => ({ x, y })); run(); }),
      V.button('圍成一個圓', () => { pts = [[7, 1], [10, 2], [12, 5], [10, 8], [7, 9], [4, 8], [2, 5], [4, 2], [7, 5], [8, 4]].map(([x, y]) => ({ x, y })); run(); }),
    );
    const hint = V.el('span', null, '也可以點一下方格紙：空白處會加一個點，點在已有的點上會把它拿掉。');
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
      F.push({ pts: P, ptState, segs, band: o.band || null, vline: o.vline ?? null, stack, stackStates: o.stackStates || {}, stackTitle: o.strip ? '帶子裡的點（依 y 由小到大）' : '', line: o.line, msg: o.msg });
    };
    if (n < 2) {
      snap({ line: 1, msg: '至少要有兩個點，才談得上「最近的一對」。點一下方格紙加幾個點吧。' });
      return F;
    }
    snap({ line: 1, msg: `方格紙上有 ${n} 個點，我們要找出距離最近的兩個點。暴力法要檢查 ${n} × ${n - 1} ÷ 2 = ${(n * (n - 1)) / 2} 對；分治法會把點切成左右兩半，各自解決，再小心處理「一個在左、一個在右」的點對。` });
    snap({ line: 1, msg: `先把點依 x 座標排好，依序命名為 ${P.map((p) => p.label).join('、')}。` });
    const lbl = (i) => P[i].label;
    const rec = (lo, hi) => {
      const k = hi - lo;
      if (k <= 3) {
        snap({ line: 2, range: [lo, hi], msg: `${lbl(lo)} 到 ${lbl(hi - 1)} 這一段只有 ${k} 個點，切下去沒什麼好處，直接兩兩比較。` });
        let best = null, bd = Infinity;
        for (let i = lo; i < hi; i++) {
          for (let j = i + 1; j < hi; j++) {
            const d = dist2(P[i], P[j]);
            computed++;
            const better = d < bd;
            snap({ line: 3, range: [lo, hi], best: best && !better ? best : null, pair: [i, j], pairState: better ? 'compare' : 'bad', msg: `比較 ${lbl(i)} ${pt(P[i])} 和 ${lbl(j)} ${pt(P[j])}：距離 = ${rootText(d)}。${better ? (best ? '比目前最近的還要近，換成這一對。' : '這是這一段的第一對，先記下來。') : '沒有比較近。'}` });
            if (better) { bd = d; best = [i, j]; }
          }
        }
        return { d: bd, pair: best };
      }
      const mid = lo + Math.floor(k / 2), lx = P[mid].x;
      snap({ line: 5, range: [lo, hi], vline: lx, msg: `${lbl(lo)} 到 ${lbl(hi - 1)} 這一段有 ${k} 個點。從中間切開：左半是 ${lbl(lo)} 到 ${lbl(mid - 1)}，右半是 ${lbl(mid)} 到 ${lbl(hi - 1)}，分界線畫在 x = ${lx}。先分別處理左右兩半。` });
      const L = rec(lo, mid), R = rec(mid, hi);
      const half = L.d <= R.d ? L : R;
      let bd = half.d, bp = half.pair;
      const delta = Math.sqrt(bd);
      snap({ line: 6, range: [lo, hi], vline: lx, best: bp, msg: `回到 ${lbl(lo)} 到 ${lbl(hi - 1)} 這一段：左半最近的距離是 ${rootText(L.d)}，右半是 ${rootText(R.d)}，取比較小的當作 δ = ${rootText(bd)}。可是，最近的一對也可能一個在左、一個在右！` });
      const strip = [];
      for (let i = lo; i < hi; i++) if ((P[i].x - lx) ** 2 < bd) strip.push(i);
      strip.sort((a, b) => P[a].y - P[b].y || P[a].x - P[b].x);
      const band = [lx - delta, lx + delta];
      snap({
        line: 7, range: [lo, hi], vline: lx, band, best: bp, strip,
        msg: strip.length > 1
          ? `只有離分界線不到 δ 的點，才有機會和另一邊的點組成更近的一對，也就是黃色帶子裡的 ${strip.length} 個點：${strip.map(lbl).join('、')}。把它們依 y 座標排好，放在下方。`
          : `離分界線不到 δ 的點只有 ${strip.length} 個，湊不出跨過中線的一對，這一段的答案就是 δ。`,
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
            msg: `比較帶子裡的 ${lbl(i)} ${pt(P[i])} 和 ${lbl(j)} ${pt(P[j])}：y 只差 ${P[j].y - P[i].y}，距離 = ${rootText(d)}。` + (better ? `比 δ 還近！更新 δ = ${rootText(d)}。` : '沒有比 δ 近。'),
          });
          if (better) { bd = d; bp = [i, j]; }
        }
      }
      if (strip.length > 1) {
        snap({ line: 12, range: [lo, hi], vline: lx, band, best: bp, strip, msg: `帶子檢查完了。每個點只要和它後面「y 差不到 δ」的少數幾個點比較就好，再往後的點光是上下距離就已經超過 δ，不可能更近。` });
      }
      snap({ line: 15, range: [lo, hi], best: bp, msg: `${lbl(lo)} 到 ${lbl(hi - 1)} 這一段最近的一對是 ${lbl(bp[0])} 和 ${lbl(bp[1])}，距離 ${rootText(bd)}。` });
      return { d: bd, pair: bp };
    };
    const ans = rec(0, n);
    snap({ line: 0, best: ans.pair, msg: `完成了！最近的一對是 ${lbl(ans.pair[0])} ${pt(P[ans.pair[0]])} 和 ${lbl(ans.pair[1])} ${pt(P[ans.pair[1]])}，距離 ${rootText(ans.d)}。這次一共算了 ${computed} 次距離，暴力法要算 ${(n * (n - 1)) / 2} 次。點越多，差距越明顯：分治法是 O(n log n)。` });
    return F;
  }

  function setupClosest(fig) {
    const W = 16, H = 10;
    const { pl, player } = stackView(fig, (box) => plane(box, { w: W, h: H, unit: 30, label: '方格紙上的點、分界線，以及分界線兩側寬度為 δ 的帶子' }),
      [['compare', '正在比較的一對'], ['found', '目前最近的一對'], ['key', '帶子裡的點'], ['frontier', '分界線兩側的帶子'], ['dim', '不在這一段的點']]);
    let pts = [];
    const run = () => player.load(closestFrames(pts));
    clickToggle(pl, () => pts.map((p) => ({ x: p.x, y: p.y })), (next) => { pts = next; run(); }, 16);
    const CROSS = [[1, 2], [2, 8], [4, 5], [6, 1], [7, 7], [9, 6], [11, 2], [12, 9], [14, 4], [15, 8]];
    player.extra.append(
      V.button('換一組隨機的點', () => { pts = randomPoints(V.narrow() ? 8 : 10, W, H, 1.5); run(); }),
      V.button('最近的一對跨過中線', () => { pts = CROSS.map(([x, y]) => ({ x, y })); run(); }),
    );
    const hint = V.el('span', null, '也可以點一下方格紙，加上或拿掉一個點。');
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
