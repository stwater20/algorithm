/*
 * 第 29 章 線性規劃：互動圖解
 *   ch29-feasible-region  可行區域探索：轉動目標方向，看最佳解落在哪一個頂點
 *   ch29-simplex          單形表一步一步：進入變數、比值測試、離開變數與換基（pivot）
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const MINUS = '−';
  const neg = (s) => String(s).replace(/-/g, MINUS);

  /* ------------------------------------------------------------------ */
  /* 共用：精確的分數運算（數字都很小，用一般的整數就夠了）               */
  /* ------------------------------------------------------------------ */
  const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) { const t = a % b; a = b; b = t; } return a || 1; };
  const Q = (n, d = 1) => {
    if (d < 0) { n = -n; d = -d; }
    const g = gcd(n, d);
    return { n: n / g + 0, d: d / g };
  };
  const parse = (v) => {
    if (typeof v === 'number') return Q(v);
    const [p, q] = String(v).split('/');
    return Q(+p, q ? +q : 1);
  };
  const qsub = (x, y) => Q(x.n * y.d - y.n * x.d, x.d * y.d);
  const qmul = (x, y) => Q(x.n * y.n, x.d * y.d);
  const qdiv = (x, y) => Q(x.n * y.d, x.d * y.n);
  const qcmp = (x, y) => x.n * y.d - y.n * x.d;
  const qstr = (x) => (x.n < 0 ? MINUS : '') + Math.abs(x.n) + (x.d === 1 ? '' : '/' + x.d);
  const ZERO = Q(0), ONE = Q(1);

  /* ------------------------------------------------------------------ */
  /* 1. 可行區域探索                                                     */
  /* ------------------------------------------------------------------ */
  const BASE_CONS = [
    { a: [1, 1], b: 8, name: V.L('烤箱', 'Oven', 'オーブン'), text: 'x + y ≤ 8' },
    { a: [2, 1], b: 14, name: V.L('麵粉', 'Flour', '小麦粉'), text: '2x + y ≤ 14' },
    { a: [1, 3], b: 18, name: V.L('雞蛋', 'Eggs', '卵'), text: 'x + 3y ≤ 18' },
  ];
  const ORDER_CON = { a: [0, 1], b: 4, name: V.L('訂單', 'Orders', '注文'), text: 'y ≤ 4' };
  const AXES = [
    { a: [-1, 0], b: 0, name: V.L('非負', 'Nonnegative', '非負'), text: 'x ≥ 0' },
    { a: [0, -1], b: 0, name: V.L('非負', 'Nonnegative', '非負'), text: 'y ≥ 0' },
  ];
  // 拖曳時，方向靠近這些「漂亮的整數方向」就自動吸附，方便看到平手的情況
  const NICE = [[2, 3], [1, 0], [1, 1], [2, 1], [1, 3], [0, 1], [-1, 0], [0, -1], [-1, -1], [1, -1]];
  const EPS = 1e-9;

  const fmt = (v) => {
    const r = Math.round(v);
    const s = Math.abs(v - r) < 1e-7 ? String(r) : v.toFixed(2);
    return neg(s === '-0' ? '0' : s === '-0.00' ? '0.00' : s);
  };
  const pt = (p) => `(${fmt(p.x)}, ${fmt(p.y)})`;
  const angleOf = (c) => ((Math.atan2(c[1], c[0]) * 180) / Math.PI + 360) % 360;

  /** 角度（度）→ 目標係數；靠近漂亮的整數方向時直接用整數，平手才算得精確。 */
  function directionFrom(deg) {
    for (const c of NICE) {
      let diff = Math.abs(angleOf(c) - deg) % 360;
      if (diff > 180) diff = 360 - diff;
      if (diff < 1.6) return { c, nice: true };
    }
    const r = (deg * Math.PI) / 180;
    return { c: [Math.round(Math.cos(r) * 100) / 100, Math.round(Math.sin(r) * 100) / 100], nice: false };
  }

  function objText(c) {
    const term = (k, v, first) => {
      if (Math.abs(k) < EPS) return '';
      const mag = Math.abs(k);
      const coef = Math.abs(mag - 1) < EPS ? '' : fmt(mag);
      const sign = k < 0 ? (first ? MINUS : ` ${MINUS} `) : (first ? '' : ' + ');
      return sign + coef + v;
    };
    const a = term(c[0], 'x', true);
    const b = term(c[1], 'y', !a);
    return a + b || '0';
  }

  /** 所有限制兩兩相交，留下可行的交點，依逆時針排好。 */
  function vertices(cons) {
    const all = cons.concat(AXES), pts = [];
    for (let i = 0; i < all.length; i++) {
      for (let j = i + 1; j < all.length; j++) {
        const [a1, b1] = all[i].a, [a2, b2] = all[j].a;
        const det = a1 * b2 - b1 * a2;
        if (Math.abs(det) < EPS) continue;
        const x = (all[i].b * b2 - b1 * all[j].b) / det;
        const y = (a1 * all[j].b - a2 * all[i].b) / det;
        if (!all.every((c) => c.a[0] * x + c.a[1] * y <= c.b + 1e-7)) continue;
        const old = pts.find((p) => Math.abs(p.x - x) < 1e-7 && Math.abs(p.y - y) < 1e-7);
        if (old) { [i, j].forEach((k) => { if (!old.tight.includes(k)) old.tight.push(k); }); continue; }
        pts.push({ x: Math.round(x * 1e9) / 1e9 + 0, y: Math.round(y * 1e9) / 1e9 + 0, tight: [i, j] });
      }
    }
    const cx = pts.reduce((s, p) => s + p.x, 0) / pts.length;
    const cy = pts.reduce((s, p) => s + p.y, 0) / pts.length;
    pts.sort((p, q) => Math.atan2(p.y - cy, p.x - cx) - Math.atan2(q.y - cy, q.x - cx));
    return { pts, all };
  }

  /** 整個畫面需要的資料：頂點、各頂點的值、最佳頂點、從原點往上爬的路線、說明文字。 */
  function regionState(withOrder, deg) {
    const cons = withOrder ? BASE_CONS.concat([ORDER_CON]) : BASE_CONS.slice();
    const { pts, all } = vertices(cons);
    const { c, nice } = directionFrom(deg);
    const values = pts.map((p) => c[0] * p.x + c[1] * p.y);
    const top = Math.max(...values);
    const best = values.map((v, k) => (Math.abs(v - top) < 1e-7 ? k : -1)).filter((k) => k >= 0);
    // 從原點出發，每次走到比較好的相鄰頂點（單形法的幾何樣子）
    let at = pts.findIndex((p) => Math.abs(p.x) < EPS && Math.abs(p.y) < EPS);
    const path = [at];
    for (let guard = 0; guard < pts.length; guard++) {
      const nb = [(at + 1) % pts.length, (at + pts.length - 1) % pts.length];
      const nxt = nb.reduce((u, v) => (values[v] > values[u] ? v : u));
      if (values[nxt] <= values[at] + 1e-7) break;
      at = nxt;
      path.push(at);
    }
    const obj = objText(c);
    const head = V.L(`目標是讓 ${obj} 越大越好${nice ? '' : '（係數四捨五入到小數點後兩位）'}。`,
      `The goal is to make ${obj} as large as possible${nice ? '' : ' (coefficients rounded to two decimal places)'}. `,
      `目標は ${obj} をできるだけ大きくすることです${nice ? '' : '（係数は小数第 2 位に丸めています）'}。`);
    let msg;
    if (best.length > 1) {
      const [p, q] = best.map((k) => pts[k]);
      const shared = p.tight.find((k) => q.tight.includes(k));
      const edge = shared != null
        ? V.L(`「${all[shared].name}：${all[shared].text}」`, `the "${all[shared].name}: ${all[shared].text}"`, `「${all[shared].name}：${all[shared].text}」の`)
        : V.L('某一條', 'one', 'ある');
      msg = V.L(`${head}這個方向剛好和${edge}那條邊垂直，所以黃色的等值線推到最後，會整條貼在這條邊上：` +
        `從 ${pt(p)} 到 ${pt(q)} 的每一個點，值都是 ${fmt(top)}。最佳解有無限多個，但兩個端點都是頂點，所以「只檢查頂點」依然找得到最佳值。`,
      `${head}This direction is exactly perpendicular to ${edge} edge, so when the yellow level line is pushed as far as it will go, it ends up lying along that whole edge: ` +
        `every point from ${pt(p)} to ${pt(q)} has the value ${fmt(top)}. There are infinitely many optimal solutions, but both endpoints are vertices, so "only check the vertices" still finds the best value.`,
      `${head}この方向は${edge}辺とちょうど垂直なので、黄色の等値線を押し進めると、最後はこの辺全体にぴったり重なります。` +
        `${pt(p)} から ${pt(q)} までのどの点も値は ${fmt(top)} です。最適解は無限にありますが、両端はどちらも頂点なので、「頂点だけを調べる」方法でも最適値は見つかります。`);
    } else {
      const b = pts[best[0]];
      msg = V.L(`${head}黃色的等值線和藍色箭頭垂直，把它往箭頭的方向推，最後一刻還碰得到可行區域的地方是頂點 ${pt(b)}，` +
        `那裡的值是 ${fmt(top)}，比其他頂點都大。`,
      `${head}The yellow level line is perpendicular to the blue arrow. Push it in the direction of the arrow, and the last place it still touches the feasible region is the vertex ${pt(b)}, ` +
        `where the value is ${fmt(top)}, larger than at any other vertex.`,
      `${head}黄色の等値線は青い矢印と垂直です。矢印の方向へ押していくと、最後まで実行可能領域に触れているのは頂点 ${pt(b)} で、` +
        `そこでの値は ${fmt(top)}、ほかのどの頂点よりも大きくなります。`);
      msg += path.length > 1
        ? V.L(`如果從原點出發、每次走到值比較大的相鄰頂點，會經過 ${path.map((k) => pt(pts[k])).join(' → ')}，這正是單形法在做的事。`,
          ` If you start at the origin and keep stepping to a neighboring vertex with a larger value, you pass through ${path.map((k) => pt(pts[k])).join(' → ')}. That is exactly what the simplex method does.`,
          `原点から出発して、値が大きくなる隣の頂点へ移っていくと、${path.map((k) => pt(pts[k])).join(' → ')} を通ります。これがまさにシンプレックス法のしていることです。`)
        : V.L('原點本身就是最好的頂點：這個方向上，什麼都不生產反而最好。',
          ' The origin itself is the best vertex: in this direction, producing nothing at all is the best choice.',
          '原点そのものが最良の頂点です。この方向では、何も作らないのがいちばん良いのです。');
    }
    const unused = cons.filter((con, k) => !pts.some((p) => p.tight.includes(k)));
    if (unused.length) {
      msg += V.L(`另外，${unused.map((u) => `「${u.name}：${u.text}」`).join('、')}現在完全碰不到可行區域的邊界，這條限制變成多餘的了。`,
        ` Also, ${unused.map((u) => `"${u.name}: ${u.text}"`).join(', ')} no longer touches the boundary of the feasible region at all, so that constraint has become redundant.`,
        `また、${unused.map((u) => `「${u.name}：${u.text}」`).join('、')}はもう実行可能領域の境界にまったく触れていないので、この制約は余分になりました。`);
    }
    return { cons, pts, values, best, path, c, nice, obj, top, msg };
  }

  function setupRegion(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['sorted', V.L('可行區域', 'Feasible region', '実行可能領域')],
      ['compare', V.L('等值線（同一條線上的值都一樣）', 'Level lines (the value is the same all along each line)', '等値線（同じ線の上では値が等しい）')],
      ['pivot', V.L('最佳的頂點', 'Best vertex', '最良の頂点')],
      ['path', V.L('從原點沿著邊往上爬', 'Climbing along the edges from the origin', '原点から辺に沿って登る道')],
      ['key', V.L('目標方向（可以拖曳）', 'Objective direction (draggable)', '目的の方向（ドラッグできます）')],
    ]);

    const W = 540, H = 420, OX = 52, OY = 382, U = 42;
    const X = (x) => OX + U * x, Y = (y) => OY - U * y;
    const BOX = { x0: 0, x1: 9.2, y0: 0, y1: 8.4 };
    const svg = V.svg('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': V.L('麵包店問題的可行區域與目標方向', 'Feasible region and objective direction for the bakery problem', 'ベーカリーの問題の実行可能領域と目的の方向') });
    svg.setAttribute('style', 'display:block;width:100%;height:auto;max-width:600px;margin:0 auto');
    const S = (tag, attrs, style, parent) => {
      const e = V.svg(tag, attrs, parent);
      if (style) e.setAttribute('style', style);
      return e;
    };
    const INK = 'var(--text, #262823)', MUTED = 'var(--muted, #666a62)', LINE = 'var(--line-strong, #d9d6cd)';

    // 格線與座標軸
    const gridG = S('g', {}, null, svg);
    for (let k = 0; k <= 9; k++) S('line', { x1: X(k), y1: Y(0), x2: X(k), y2: Y(8.4) }, `stroke:${LINE};stroke-width:1;opacity:.45`, gridG);
    for (let k = 0; k <= 8; k++) S('line', { x1: X(0), y1: Y(k), x2: X(9.2), y2: Y(k) }, `stroke:${LINE};stroke-width:1;opacity:.45`, gridG);
    S('line', { x1: X(0), y1: Y(0), x2: X(9.4), y2: Y(0) }, `stroke:${MUTED};stroke-width:1.6`, gridG);
    S('line', { x1: X(0), y1: Y(0), x2: X(0), y2: Y(8.6) }, `stroke:${MUTED};stroke-width:1.6`, gridG);
    for (let k = 2; k <= 8; k += 2) {
      S('text', { x: X(k), y: Y(0) + 18, 'text-anchor': 'middle' }, `fill:${MUTED};font-size:12px`, gridG).textContent = k;
      S('text', { x: X(0) - 10, y: Y(k) + 4, 'text-anchor': 'end' }, `fill:${MUTED};font-size:12px`, gridG).textContent = k;
    }
    S('text', { x: X(9.4) + 4, y: Y(0) + 4 }, `fill:${INK};font-size:13px;font-weight:600`, gridG).textContent = V.L('x 餅乾', 'x cookies', 'x クッキー');
    S('text', { x: X(0) + 6, y: Y(8.6) + 4 }, `fill:${INK};font-size:13px;font-weight:600`, gridG).textContent = V.L('y 蛋糕', 'y cakes', 'y ケーキ');

    const regionG = S('g', {}, null, svg);
    const dial = { x: 484, y: 72, r: 44 };
    const dialG = S('g', {}, 'cursor:grab;touch-action:none', svg);
    S('circle', { cx: dial.x, cy: dial.y, r: dial.r }, `fill:var(--surface, #fff);stroke:${LINE};stroke-width:1.5`, dialG);
    S('circle', { cx: dial.x, cy: dial.y, r: 3 }, `fill:${MUTED}`, dialG);
    const dialLine = S('line', { x1: dial.x, y1: dial.y }, 'stroke:var(--c-key, #0a84ff);stroke-width:3;stroke-linecap:round', dialG);
    const dialHead = S('polygon', {}, 'fill:var(--c-key, #0a84ff)', dialG);
    const dialKnob = S('circle', { r: 9 }, 'fill:var(--c-key, #0a84ff);stroke:var(--surface, #fff);stroke-width:2', dialG);
    S('text', { x: dial.x, y: dial.y + dial.r + 18, 'text-anchor': 'middle' }, `fill:${MUTED};font-size:12px`, svg).textContent = V.L('拖曳箭頭', 'Drag the arrow', '矢印をドラッグ');

    const cellsDiv = V.el('div');
    stage.replaceChildren(svg, cellsDiv);
    const drawCells = V.cells(cellsDiv);

    // 一條直線 a·p = b 在方框裡的那一段
    const clip = (a, b) => {
      const out = [];
      if (Math.abs(a[1]) > EPS) {
        [BOX.x0, BOX.x1].forEach((x) => { const y = (b - a[0] * x) / a[1]; if (y >= BOX.y0 - EPS && y <= BOX.y1 + EPS) out.push([x, y]); });
      }
      if (Math.abs(a[0]) > EPS) {
        [BOX.y0, BOX.y1].forEach((y) => { const x = (b - a[1] * y) / a[0]; if (x >= BOX.x0 - EPS && x <= BOX.x1 + EPS) out.push([x, y]); });
      }
      if (out.length < 2) return null;
      out.sort((p, q) => p[0] - q[0] || p[1] - q[1]);
      return [out[0], out[out.length - 1]];
    };
    const arrowPts = (x1, y1, x2, y2, size) => {
      const len = Math.hypot(x2 - x1, y2 - y1) || 1, ux = (x2 - x1) / len, uy = (y2 - y1) / len;
      const bx = x2 - ux * size, by = y2 - uy * size, px = -uy * size * 0.55, py = ux * size * 0.55;
      return `${x2},${y2} ${bx + px},${by + py} ${bx - px},${by - py}`;
    };

    let deg = 56, withOrder = false;
    const msgEl = fig.querySelector('.viz-msg');

    const draw = () => {
      const st = regionState(withOrder, deg);
      const g = regionG;
      while (g.firstChild) g.removeChild(g.firstChild);
      // 限制線
      st.cons.forEach((con) => {
        const seg = clip(con.a, con.b);
        if (!seg) return;
        S('line', { x1: X(seg[0][0]), y1: Y(seg[0][1]), x2: X(seg[1][0]), y2: Y(seg[1][1]) }, `stroke:${MUTED};stroke-width:1.4;stroke-dasharray:5 4`, g);
        const end = seg[0][1] > seg[1][1] ? seg[0] : seg[1];
        const lx = Math.min(X(end[0]) + 6, W - 120), ly = Math.max(Y(end[1]) + (end[1] > 8 ? 14 : -6), 14);
        S('text', { x: lx, y: ly }, `fill:${MUTED};font-size:12px`, g).textContent = `${con.name} ${con.text}`;
      });
      // 可行區域
      S('polygon', { points: st.pts.map((p) => `${X(p.x)},${Y(p.y)}`).join(' ') },
        'fill:var(--c-sorted, #30c35a);fill-opacity:.2;stroke:var(--c-sorted, #30c35a);stroke-width:2.5;stroke-linejoin:round', g);
      // 等值線：幾條淡淡的，加上碰到最佳頂點的那一條
      const lo = Math.min(...st.values);
      for (let k = 0; k < 4; k++) {
        const seg = clip(st.c, lo + ((st.top - lo) * k) / 4);
        if (seg) S('line', { x1: X(seg[0][0]), y1: Y(seg[0][1]), x2: X(seg[1][0]), y2: Y(seg[1][1]) }, 'stroke:var(--c-compare, #ffc21a);stroke-width:1.5;opacity:.45', g);
      }
      const segTop = clip(st.c, st.top);
      if (segTop) S('line', { x1: X(segTop[0][0]), y1: Y(segTop[0][1]), x2: X(segTop[1][0]), y2: Y(segTop[1][1]) }, 'stroke:var(--c-compare, #ffc21a);stroke-width:4;stroke-linecap:round', g);
      // 從原點往上爬的路線
      if (st.path.length > 1) {
        S('polyline', { points: st.path.map((k) => `${X(st.pts[k].x)},${Y(st.pts[k].y)}`).join(' ') },
          'fill:none;stroke:var(--c-path, #5e5ce6);stroke-width:3.5;stroke-dasharray:9 5;stroke-linejoin:round', g);
      }
      // 頂點
      const cx = st.pts.reduce((s, p) => s + p.x, 0) / st.pts.length, cy = st.pts.reduce((s, p) => s + p.y, 0) / st.pts.length;
      st.pts.forEach((p, k) => {
        const isBest = st.best.includes(k);
        S('circle', { cx: X(p.x), cy: Y(p.y), r: isBest ? 8.5 : 5.5 },
          isBest ? 'fill:var(--c-pivot, #b05de0);stroke:var(--surface, #fff);stroke-width:2' : `fill:var(--surface, #fff);stroke:${INK};stroke-width:2`, g);
        const dx = p.x - cx, dy = p.y - cy, len = Math.hypot(dx, dy) || 1;
        const tx = X(p.x) + (dx / len) * 22, ty = Y(p.y) - (dy / len) * 20 + 4;
        S('text', { x: tx, y: ty, 'text-anchor': 'middle' }, `fill:${INK};font-size:12.5px;font-weight:${isBest ? 700 : 500}`, g).textContent = pt(p);
      });
      // 最佳頂點上的小箭頭：再往這個方向走就出界了
      const len = Math.hypot(st.c[0], st.c[1]) || 1;
      st.best.forEach((k) => {
        const p = st.pts[k], x1 = X(p.x), y1 = Y(p.y), x2 = x1 + (st.c[0] / len) * 34, y2 = y1 - (st.c[1] / len) * 34;
        S('line', { x1, y1, x2, y2 }, 'stroke:var(--c-key, #0a84ff);stroke-width:2.5', g);
        S('polygon', { points: arrowPts(x1, y1, x2, y2, 9) }, 'fill:var(--c-key, #0a84ff)', g);
      });
      // 轉盤
      const r = (deg * Math.PI) / 180, kx = dial.x + Math.cos(r) * (dial.r - 8), ky = dial.y - Math.sin(r) * (dial.r - 8);
      dialLine.setAttribute('x2', kx);
      dialLine.setAttribute('y2', ky);
      dialHead.setAttribute('points', arrowPts(dial.x, dial.y, kx, ky, 11));
      dialKnob.setAttribute('cx', kx);
      dialKnob.setAttribute('cy', ky);
      // 下方的頂點列表
      const states = {}, marks = {};
      st.best.forEach((k) => { states[k] = 'pivot'; marks[k] = V.L('最佳', 'best', '最良'); });
      drawCells({ cells: st.values.map(fmt), indexLabels: st.pts.map(pt), states, marks });
      out.textContent = st.obj;
      slider.value = String(Math.round(deg) % 360);
      msgEl.textContent = st.msg;
    };

    // 控制列
    const controls = V.el('div', 'viz-controls');
    const extra = V.el('div', 'viz-extra');
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '0';
    slider.max = '359';
    slider.step = '1';
    slider.setAttribute('aria-label', V.L('目標方向的角度', 'Angle of the objective direction', '目的の方向の角度'));
    const out = V.el('output');
    const sliderField = V.field(V.L('目標方向', 'Objective direction', '目的の方向'), slider);
    sliderField.append(out);
    slider.addEventListener('input', () => { deg = +slider.value; draw(); });
    const box = V.el('input');
    box.type = 'checkbox';
    box.addEventListener('change', () => { withOrder = box.checked; draw(); });
    const preset = (label, c) => V.button(label, () => { deg = angleOf(c); draw(); });
    extra.append(
      sliderField,
      preset(V.L('原本的利潤 2x + 3y', 'Original profit 2x + 3y', 'もとの利益 2x + 3y'), [2, 3]),
      preset(V.L('只在乎餅乾 x', 'Cookies only: x', 'クッキーだけ x'), [1, 0]),
      preset(V.L('平手的情況 x + y', 'A tie: x + y', '同点の場合 x + y'), [1, 1]),
      V.field(V.L('加上「蛋糕最多 4 批」', 'Add "at most 4 batches of cake"', '「ケーキは最大 4 回分」を追加'), box),
    );
    controls.append(extra);
    msgEl.after(controls);

    // 拖曳轉盤
    const toSvg = (e) => {
      const m = svg.getScreenCTM();
      if (!m) return null;
      const p = svg.createSVGPoint();
      p.x = e.clientX;
      p.y = e.clientY;
      return p.matrixTransform(m.inverse());
    };
    let dragging = false;
    const turn = (e) => {
      const p = toSvg(e);
      if (!p) return;
      const a = (Math.atan2(-(p.y - dial.y), p.x - dial.x) * 180) / Math.PI;
      deg = (a + 360) % 360;
      draw();
    };
    dialG.addEventListener('pointerdown', (e) => { dragging = true; dialG.setPointerCapture(e.pointerId); turn(e); e.preventDefault(); });
    dialG.addEventListener('pointermove', (e) => { if (dragging) turn(e); });
    // 只有在轉盤上拖曳時才擋住捲動，其他地方仍然可以正常捲動頁面
    dialG.addEventListener('touchstart', (e) => e.preventDefault(), { passive: false });
    const stop = () => { dragging = false; };
    dialG.addEventListener('pointerup', stop);
    dialG.addEventListener('pointercancel', stop);

    draw();
  }

  function regionSelftest() {
    const degs = [0, 27, 45, 56, 72, 90, 120, 180, 225, 270, 315, 10, 200];
    return [false, true].map((order) => degs.map((d) => {
      const st = regionState(order, d);
      return { msg: st.msg, best: st.best.slice(), path: st.path.slice() };
    }));
  }

  /* ------------------------------------------------------------------ */
  /* 2. 單形表                                                           */
  /* ------------------------------------------------------------------ */
  const PROBLEMS = {
    bakery: {
      c: [2, 3], A: [[1, 1], [2, 1], [1, 3]], b: [8, 14, 18], vars: ['x', 'y'],
      rows: [V.L('烤箱', 'oven', 'オーブン'), V.L('麵粉', 'flour', '小麦粉'), V.L('雞蛋', 'eggs', '卵')],
      intro: V.L('這是麵包店的問題：最大化利潤 z = 2x + 3y，限制是 x + y ≤ 8（烤箱）、2x + y ≤ 14（麵粉）、x + 3y ≤ 18（雞蛋）。',
        'This is the bakery problem: maximize the profit z = 2x + 3y subject to x + y ≤ 8 (oven), 2x + y ≤ 14 (flour) and x + 3y ≤ 18 (eggs). ',
        'ベーカリーの問題です。利益 z = 2x + 3y を最大にします。制約は x + y ≤ 8（オーブン）、2x + y ≤ 14（小麦粉）、x + 3y ≤ 18（卵）です。'),
    },
    three: {
      c: [5, 4, 6], A: [[3, 1, 3], [0, 1, 1], [0, 2, 0]], b: [18, 8, 9], vars: ['x1', 'x2', 'x3'],
      intro: V.L('三種商品的問題：最大化 z = 5x1 + 4x2 + 6x3，限制是 3x1 + x2 + 3x3 ≤ 18、x2 + x3 ≤ 8、2x2 ≤ 9。這一題會出現分數，正好看看精確計算的樣子。',
        'A problem with three products: maximize z = 5x1 + 4x2 + 6x3 subject to 3x1 + x2 + 3x3 ≤ 18, x2 + x3 ≤ 8 and 2x2 ≤ 9. Fractions show up in this one, which is a nice chance to see exact arithmetic at work. ',
        '三種類の商品の問題です。z = 5x1 + 4x2 + 6x3 を最大にし、制約は 3x1 + x2 + 3x3 ≤ 18、x2 + x3 ≤ 8、2x2 ≤ 9 です。この問題では分数が出てくるので、正確な計算の様子がよくわかります。'),
    },
    cycle: {
      c: ['3/4', -20, '1/2', -6],
      A: [['1/4', -8, -1, 9], ['1/2', -12, '-1/2', 3], [0, 0, 1, 0]],
      b: [0, 0, 1], vars: ['x1', 'x2', 'x3', 'x4'],
      intro: V.L('這組數字改寫自 Beale 在 1955 年提出的經典例子，是特別設計來示範「繞圈圈」的：右邊的 b 有兩個 0，很多次換基底都會原地踏步。先用「係數最負」的規則播放，再換成 Bland 規則比較看看。',
        'These numbers are adapted from a classic example that Beale published in 1955, designed on purpose to show the simplex method going in circles: two of the right-hand values b are 0, so many pivots leave you standing in place. Play it first with the "most negative coefficient" rule, then switch to Bland\'s rule and compare. ',
        'この数値は Beale が 1955 年に発表した有名な例を書き直したもので、「堂々巡り」を見せるためにわざと作られています。右辺の b に 0 が二つあるので、何度基底を入れ替えてもその場で足踏みしてしまいます。まず「係数がいちばん負」のルールで再生し、次に Bland のルールに切り替えて比べてみましょう。'),
    },
    unbounded: {
      c: [1, 1], A: [[1, -1], [-1, 1]], b: [2, 3], vars: ['x', 'y'],
      intro: V.L('最大化 z = x + y，限制是 x − y ≤ 2、−x + y ≤ 3。這兩條限制只管 x 和 y 差多少，卻沒有管它們加起來有多大，看看單形法會怎麼發現這件事。',
        'Maximize z = x + y subject to x − y ≤ 2 and −x + y ≤ 3. These two constraints only limit how far apart x and y can be, not how large their sum gets. Watch how the simplex method discovers this. ',
        'z = x + y を最大にします。制約は x − y ≤ 2、−x + y ≤ 3 です。この二つの制約は x と y の差しか縛っておらず、和がどれだけ大きくなるかは縛っていません。シンプレックス法がこれにどう気づくか見てみましょう。'),
    },
  };

  function simplexFrames(prob, rule) {
    const n = prob.c.length, m = prob.A.length, W = n + m;
    const names = prob.vars.concat(prob.A.map((_, i) => 's' + (i + 1)));
    let T = prob.A.map((row, i) => row.map(parse).concat(prob.A.map((_, k) => Q(i === k ? 1 : 0)), [parse(prob.b[i])]));
    T.push(prob.c.map((v) => qsub(ZERO, parse(v))).concat(prob.A.map(() => ZERO), [ZERO]));
    const basis = V.span(n, W - 1);
    const colLabels = names.concat(['b', V.L('比值', 'ratio', '比')]);
    const F = [];
    const snap = (o) => {
      const grid = T.map((row, i) => row.map(qstr).concat([i < m && o.ratios ? o.ratios[i] : null]));
      F.push({
        grid, colLabels, rowLabels: basis.map((k) => names[k]).concat(['z']),
        states: o.states || {}, rowStates: o.rowStates || {}, colStates: o.colStates || {},
        line: o.line, msg: o.msg,
      });
    };
    const solution = () => {
      const val = names.slice(0, n).map((nm, j) => {
        const i = basis.indexOf(j);
        return `${nm} = ${i >= 0 ? qstr(T[i][W]) : '0'}`;
      });
      return val.join(V.L('、', ', ', '、'));
    };
    const colCells = (e, cls, upto = m) => {
      const s = {};
      for (let i = 0; i <= upto; i++) s[`${i},${e}`] = cls;
      return s;
    };
    const ruleName = rule === 'bland'
      ? V.L('Bland 規則', 'Bland\'s rule', 'Bland のルール')
      : V.L('「係數最負」的規則', 'the "most negative coefficient" rule', '「係数がいちばん負」のルール');
    // 列的稱呼：鬆弛變數在基底時，順便說出它代表哪一種資源，例如「s3（雞蛋）」
    const rowName = (i) => names[basis[i]] + (prob.rows && basis[i] >= n
      ? V.L(`（${prob.rows[basis[i] - n]}）`, ` (${prob.rows[basis[i] - n]})`, `（${prob.rows[basis[i] - n]}）`)
      : V.L(' ', '', ' '));

    snap({
      line: 1,
      msg: V.L(`${prob.intro}每一條限制都加上一個鬆弛變數（s1、s2…，代表那一條限制還剩多少空間），它們組成第一個基底。` +
        `z 列放的是目標係數的相反數。一開始所有決策變數都是 0，利潤 z = 0。`,
      `${prob.intro}Each constraint gets a slack variable (s1, s2, …, telling how much room that constraint has left), and together they form the first basis. ` +
        `The z row holds the objective coefficients with their signs flipped. At the start every decision variable is 0, so the profit is z = 0.`,
      `${prob.intro}制約ごとにスラック変数（s1、s2…。その制約にあとどれだけ余裕があるかを表します）を加え、それらが最初の基底になります。` +
        `z 行には目的関数の係数の符号を反転したものが入ります。最初はすべての決定変数が 0 なので、利益は z = 0 です。`),
    });

    const seen = new Map([[basis.slice().sort((p, q) => p - q).join(','), 0]]);
    let pivots = 0;
    for (let guard = 0; guard < 14; guard++) {
      const z = T[m];
      const negCols = V.span(0, W - 1).filter((j) => z[j].n < 0);
      if (!negCols.length) {
        const duals = V.span(0, m - 1).map((i) => V.L(`${names[n + i]} 底下的 ${qstr(z[n + i])}`, `${qstr(z[n + i])} under ${names[n + i]}`, `${names[n + i]} の下の ${qstr(z[n + i])}`))
          .join(V.L('、', ', ', '、'));
        const st = {};
        for (let j = 0; j <= W; j++) st[`${m},${j}`] = 'sorted';
        snap({
          line: 17, states: st, rowStates: { [m]: 'done' },
          msg: V.L(`z 列已經沒有負的數字了：不管讓哪一個非基底變數增加，利潤都不會再變大，所以這就是最佳解。${solution()}，最大的 z = ${qstr(z[W])}` +
            `（總共換了 ${pivots} 次基底）。順帶一提，z 列在鬆弛變數底下的數字（${duals}）就是每條限制的「對偶價格」，後面講對偶時會再見到它們。`,
          `The z row has no negative numbers left: increasing any nonbasic variable would not raise the profit any further, so this is the optimal solution. ${solution()}, and the maximum is z = ${qstr(z[W])}` +
            ` (after ${pivots} pivot${pivots === 1 ? '' : 's'} in all). By the way, the numbers in the z row under the slack variables (${duals}) are the "dual prices" of the constraints; you will meet them again in the section on duality.`,
          `z 行にはもう負の数がありません。どの非基底変数を増やしても利益はこれ以上大きくならないので、これが最適解です。${solution()}、最大値は z = ${qstr(z[W])} です` +
            `（基底の入れ替えは全部で ${pivots} 回）。ちなみに、z 行のスラック変数の下にある数（${duals}）は各制約の「双対価格」で、あとの双対の節でまた登場します。`),
        });
        return F;
      }
      // 1. 進入變數
      let e;
      if (rule === 'bland') e = negCols[0];
      else e = negCols.reduce((u, v) => (qcmp(z[v], z[u]) < 0 ? v : u));
      const listed = negCols.map((j) => V.L(`${names[j]} 欄的 ${qstr(z[j])}`, `${qstr(z[j])} in the ${names[j]} column`, `${names[j]} 列の ${qstr(z[j])}`))
        .join(V.L('、', ', ', '、'));
      const why = rule === 'bland'
        ? V.L(`照 Bland 規則，在這些欄位裡挑編號最小（最左邊）的 ${names[e]}`,
          `Following Bland's rule, we pick the one with the smallest index (the leftmost), ${names[e]}`,
          `Bland のルールに従い、これらの列の中から番号がいちばん小さい（いちばん左の）${names[e]} を選び`)
        : V.L(`照「係數最負」的規則，挑看起來最划算的 ${names[e]}（每增加 1，z 就多 ${qstr(qsub(ZERO, z[e]))}）`,
          `Following the "most negative coefficient" rule, we pick the one that looks most profitable, ${names[e]} (each unit of increase adds ${qstr(qsub(ZERO, z[e]))} to z)`,
          `「係数がいちばん負」のルールに従い、いちばん得に見える ${names[e]} を選び（1 増えるごとに z が ${qstr(qsub(ZERO, z[e]))} 増えます）`);
      snap({
        line: 5, states: Object.assign(colCells(e, 'compare'), { [`${m},${e}`]: 'key' }), colStates: { [e]: 'compare' },
        msg: V.L(`z 列裡還有負的數字：${listed}。負的數字代表「這個變數增加的話，利潤還會變大」。${why}，讓它進入基底。`,
          `The z row still has negative numbers: ${listed}. A negative number means "if this variable increases, the profit can still grow." ${why}, and let it enter the basis.`,
          `z 行にはまだ負の数があります：${listed}。負の数は「この変数を増やせば、利益はまだ大きくなる」という意味です。${why}、基底に入れます。`),
      });
      // 2. 比值測試
      const ratios = [], ratioText = [], ok = [];
      for (let i = 0; i < m; i++) {
        const a = T[i][e];
        if (a.n > 0) {
          const r = qdiv(T[i][W], a);
          ratios.push(qstr(r));
          ok.push(i);
          ratioText.push(V.L(`${rowName(i)}那一列 ${qstr(T[i][W])} ÷ ${qstr(a)} = ${qstr(r)}`,
            `the ${rowName(i)} row gives ${qstr(T[i][W])} ÷ ${qstr(a)} = ${qstr(r)}`,
            `${rowName(i)}の行は ${qstr(T[i][W])} ÷ ${qstr(a)} = ${qstr(r)}`));
        } else {
          ratios.push('—');
          ratioText.push(V.L(`${rowName(i)}那一列的係數是 ${qstr(a)}，${names[e]} 變大不會讓它變緊，不用算`,
            `the ${rowName(i)} row has coefficient ${qstr(a)}, so a larger ${names[e]} won't tighten it and we skip it`,
            `${rowName(i)}の行は係数が ${qstr(a)} で、${names[e]} が増えても厳しくならないので計算しません`));
        }
      }
      if (!ok.length) {
        snap({
          line: 8, ratios, states: colCells(e, 'bad', m - 1), colStates: { [e]: 'compare' },
          msg: V.L(`${names[e]} 這一欄沒有任何正的數字（${ratioText.join('；')}）。也就是說，${names[e]} 不管增加多少，都不會碰到任何一條限制，` +
            `利潤可以無限制地變大。這個線性規劃是「無界的（unbounded）」，沒有最佳解，單形法在這裡停下來回報。`,
          `The ${names[e]} column has no positive numbers at all (${ratioText.join('; ')}). In other words, no matter how much ${names[e]} grows, it never runs into any constraint, ` +
            `so the profit can grow without limit. This linear program is unbounded: it has no optimal solution, and the simplex method stops here to report that.`,
          `${names[e]} の列には正の数が一つもありません（${ratioText.join('、')}）。つまり ${names[e]} をどれだけ増やしても、どの制約にもぶつからず、` +
            `利益はいくらでも大きくなります。この線形計画は「非有界（unbounded）」で最適解がなく、シンプレックス法はここで止まってそれを知らせます。`),
        });
        return F;
      }
      const rst = colCells(e, 'compare', m - 1);
      ok.forEach((i) => { rst[`${i},${W + 1}`] = 'compare'; });
      snap({ line: 9, ratios, states: rst, colStates: { [e]: 'compare' }, msg: V.L(
        `${names[e]} 最多能增加多少，要看每一條限制還剩多少空間：${ratioText.join('；')}。`,
        `How far can ${names[e]} increase? That depends on how much room each constraint has left: ${ratioText.join('; ')}.`,
        `${names[e]} をどこまで増やせるかは、各制約にあとどれだけ余裕があるかで決まります：${ratioText.join('、')}。`) });
      // 3. 離開變數
      const theta = ok.reduce((best, i) => { const r = qdiv(T[i][W], T[i][e]); return qcmp(r, best) < 0 ? r : best; }, qdiv(T[ok[0]][W], T[ok[0]][e]));
      const ties = ok.filter((i) => qcmp(qdiv(T[i][W], T[i][e]), theta) === 0);
      const r = ties.reduce((u, v) => (basis[v] < basis[u] ? v : u));
      const leaving = names[basis[r]], leavingRow = rowName(r), a = T[r][e];
      const tieNote = ties.length > 1
        ? V.L(`（有 ${ties.length} 列的比值一樣小，挑基底變數編號最小的 ${leaving}，這也是 Bland 規則的一部分）`,
          ` (${ties.length} rows tie for the smallest ratio, so we pick the one whose basic variable has the smallest index, ${leaving}; this is also part of Bland's rule)`,
          `（${ties.length} 行の比が同じように最小なので、基底変数の番号がいちばん小さい ${leaving} を選びます。これも Bland のルールの一部です）`)
        : '';
      const degNote = theta.n === 0
        ? V.L('比值是 0，代表這一次換基底之後，頂點其實不會移動，利潤也不會增加。這種原地踏步的情況叫做「退化（degenerate）」。',
          ' The ratio is 0, which means that after this pivot the vertex will not actually move and the profit will not increase. A pivot that just marks time in place like this is called degenerate.',
          '比が 0 なので、この入れ替えの後も頂点は実際には動かず、利益も増えません。このような足踏みを「退化（degenerate）」といいます。')
        : '';
      const lst = colCells(e, 'compare', m - 1);
      ok.forEach((i) => { lst[`${i},${W + 1}`] = 'compare'; });
      lst[`${r},${W + 1}`] = 'good';
      lst[`${r},${e}`] = 'pivot';
      snap({
        line: 10, ratios, states: lst, rowStates: { [r]: 'key' }, colStates: { [e]: 'compare' },
        msg: V.L(`最小的比值是 ${qstr(theta)}，出現在 ${leavingRow}那一列${tieNote}。也就是說，${names[e]} 最多只能增加到 ${qstr(theta)}，再多就會違反這條限制。` +
          `所以 ${leaving} 離開基底，紫色的 ${qstr(a)} 就是這一次的主元（pivot）。${degNote}`,
        `The smallest ratio is ${qstr(theta)}, in the ${leavingRow} row${tieNote}. In other words, ${names[e]} can increase to at most ${qstr(theta)}; any more would break that constraint. ` +
          `So ${leaving} leaves the basis, and the purple ${qstr(a)} is the pivot for this step.${degNote}`,
        `最小の比は ${qstr(theta)} で、${leavingRow}の行に出てきます${tieNote}。つまり ${names[e]} は最大でも ${qstr(theta)} までしか増やせず、それ以上はこの制約を破ってしまいます。` +
          `そこで ${leaving} が基底から出ていき、紫の ${qstr(a)} が今回のピボット（pivot）になります。${degNote}`),
      });
      // 4. 主元列除以主元
      const before = T.map((row) => row.slice());
      T[r] = T[r].map((v) => qdiv(v, a));
      const dst = {};
      for (let j = 0; j <= W; j++) if (qcmp(T[r][j], before[r][j]) !== 0) dst[`${r},${j}`] = 'changed';
      dst[`${r},${e}`] = 'pivot';
      snap({
        line: 11, states: dst, rowStates: { [r]: 'key' }, colStates: { [e]: 'compare' },
        msg: qcmp(a, ONE) === 0
          ? V.L(`主元剛好是 1，${leavingRow}那一列除以 1 之後不會改變，可以直接進到下一步。`,
            `The pivot is exactly 1, so dividing the ${leavingRow} row by 1 leaves it unchanged, and we can go straight on to the next step.`,
            `ピボットはちょうど 1 なので、${leavingRow}の行を 1 で割っても変わりません。そのまま次のステップへ進めます。`)
          : V.L(`把 ${leavingRow}那一列整列除以主元 ${qstr(a)}，主元的位置就變成 1 了。`,
            `Divide the whole ${leavingRow} row by the pivot ${qstr(a)}, and the pivot's position becomes 1.`,
            `${leavingRow}の行全体をピボット ${qstr(a)} で割ると、ピボットの位置が 1 になります。`),
      });
      // 5. 消去其他列
      const ops = [];
      const est = {};
      for (let i = 0; i <= m; i++) {
        if (i === r || T[i][e].n === 0) continue;
        const k = T[i][e];
        const label = i === m ? V.L('z 列', 'the z row', 'z 行') : V.L(`${rowName(i)}那一列`, `the ${rowName(i)} row`, `${rowName(i)}の行`);
        ops.push(k.n > 0
          ? V.L(`${label}減去 ${qstr(k)} 倍`, `subtract ${qstr(k)} times it from ${label}`, `${label}から ${qstr(k)} 倍を引く`)
          : V.L(`${label}加上 ${qstr(qsub(ZERO, k))} 倍`, `add ${qstr(qsub(ZERO, k))} times it to ${label}`, `${label}に ${qstr(qsub(ZERO, k))} 倍を足す`));
        T[i] = T[i].map((v, j) => qsub(v, qmul(k, T[r][j])));
        for (let j = 0; j <= W; j++) if (qcmp(T[i][j], before[i][j]) !== 0) est[`${i},${j}`] = 'changed';
      }
      est[`${r},${e}`] = 'pivot';
      snap({
        line: 15, states: est, rowStates: { [r]: 'key' }, colStates: { [e]: 'compare' },
        msg: V.L(`接著用這一列，把 ${names[e]} 欄其他位置的數字都消成 0：${ops.length ? ops.join('、') : '其他列在這一欄本來就是 0，不用動'}。` +
          '這些列運算不會改變方程式的解，只是換了一種寫法。',
        `Next, use this row to clear every other entry in the ${names[e]} column to 0: ${ops.length ? ops.join('; ') : 'the other rows already have 0 in this column, so nothing needs to change'}. ` +
          'These row operations don\'t change the solutions of the equations; they just write them in a different form.',
        `次にこの行を使って、${names[e]} 列のほかの位置の数をすべて 0 に消します：${ops.length ? ops.join('、') : 'ほかの行はこの列がもともと 0 なので、何もしなくてよい'}。` +
          'これらの行基本変形は方程式の解を変えず、書き方を変えているだけです。'),
      });
      // 6. 換基底
      const prevZ = before[m][W];
      basis[r] = e;
      pivots++;
      const better = qcmp(T[m][W], prevZ) > 0
        ? V.L(`，比剛才的 ${qstr(prevZ)} 更好`, `, better than the ${qstr(prevZ)} we had before`, ` で、さっきの ${qstr(prevZ)} より良くなりました`)
        : V.L(`，和剛才一樣（這一步是退化的，只換了基底的寫法）`, `, the same as before (this step was degenerate: only the way the basis is written changed)`, ` で、さっきと同じです（このステップは退化していて、基底の書き方が変わっただけです）`);
      snap({
        line: 16, states: { [`${r},${e}`]: 'pivot' }, rowStates: { [r]: 'key' },
        msg: V.L(`${names[e]} 取代 ${leaving} 成為基底變數。現在的基底解是 ${solution()}，利潤 z = ${qstr(T[m][W])}${better}。`,
          `${names[e]} replaces ${leaving} as a basic variable. The basic solution is now ${solution()}, with profit z = ${qstr(T[m][W])}${better}.`,
          `${names[e]} が ${leaving} に代わって基底変数になります。いまの基底解は ${solution()}、利益は z = ${qstr(T[m][W])}${better}。`),
      });
      const key = basis.slice().sort((p, q) => p - q).join(',');
      if (seen.has(key)) {
        const when = seen.get(key);
        const set = basis.map((k) => names[k]).sort().join(V.L('、', ', ', '、'));
        snap({
          line: 3,
          msg: V.L(`咦？基底又變回 {${set}}，和${when === 0 ? '一開始' : `第 ${when} 次換基底之後`}一模一樣，表格也完全相同。` +
            `如果繼續照${ruleName}走，就會在這 ${pivots - when} 個基底之間永遠繞圈圈，這就是「循環（cycling）」。把上面的規則換成「Bland 規則」，再播放一次看看。`,
          `Huh? The basis is back to {${set}}, exactly the same as ${when === 0 ? 'at the very start' : `after pivot number ${when}`}, and the tableau is identical too. ` +
            `If we keep following ${ruleName}, we will go around these ${pivots - when} bases forever. This is called cycling. Switch the rule above to "Bland's rule" and play it again.`,
          `あれ？基底が {${set}} に戻り、${when === 0 ? '最初' : `${when} 回目の基底の入れ替えの後`}とまったく同じになりました。表も完全に同じです。` +
            `このまま${ruleName}で進むと、この ${pivots - when} 個の基底の間を永遠にぐるぐる回り続けます。これが「巡回（cycling）」です。上のルールを「Bland のルール」に切り替えて、もう一度再生してみましょう。`),
        });
        return F;
      }
      seen.set(key, pivots);
    }
    snap({ line: 3, msg: V.L('換基底的次數已經超過這個圖解準備的上限，先停在這裡。',
      'We have pivoted more times than this animation is prepared for, so we stop here.',
      '基底の入れ替え回数がこの図解で用意した上限を超えたので、ここでいったん止めます。') });
    return F;
  }

  function setupSimplex(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: V.L('基底', 'Basis', '基底') }), [
      ['compare', V.L('進入變數的那一欄、可以比較的比值', 'Entering column and the ratios being compared', '入る変数の列と、比べる比')],
      ['pivot', V.L('主元', 'Pivot', 'ピボット')],
      ['good', V.L('最小的比值', 'Smallest ratio', '最小の比')],
      ['changed', V.L('剛剛更新的數字', 'Number just updated', '更新したばかりの数')],
    ]);
    let current = 'bakery';
    const rule = V.el('select');
    [['dantzig', V.L('係數最負', 'Most negative coefficient', '係数がいちばん負')], ['bland', V.L('Bland 規則（編號最小）', 'Bland\'s rule (smallest index)', 'Bland のルール（番号が最小）')]].forEach(([v, t]) => {
      const o = V.el('option', null, t);
      o.value = v;
      rule.append(o);
    });
    const run = () => player.load(simplexFrames(PROBLEMS[current], rule.value));
    rule.addEventListener('change', run);
    const pick = (label, key) => V.button(label, () => { current = key; run(); });
    player.extra.append(
      V.field(V.L('選進入變數的規則', 'Rule for the entering variable', '入る変数を選ぶルール'), rule),
      pick(V.L('麵包店', 'Bakery', 'ベーカリー'), 'bakery'),
      pick(V.L('三種商品（有分數）', 'Three products (fractions)', '三種類の商品（分数あり）'), 'three'),
      pick(V.L('會繞圈圈的例子', 'An example that cycles', '巡回する例'), 'cycle'),
      pick(V.L('沒有上限的例子', 'An unbounded example', '上限のない例'), 'unbounded'),
    );
    run();
  }

  function simplexSelftest() {
    const out = [];
    Object.keys(PROBLEMS).forEach((k) => {
      out.push(simplexFrames(PROBLEMS[k], 'dantzig'));
      out.push(simplexFrames(PROBLEMS[k], 'bland'));
    });
    // 結果檢查：麵包店最佳值 21、三種商品 44、Beale 用 Bland 規則是 5/4、繞圈圈與無界要被偵測出來
    const lastMsg = (F) => F[F.length - 1].msg;
    const expect = (cond, what) => { if (!cond) throw new Error('單形表的結果不對：' + what); };
    expect(lastMsg(out[0]).includes('z = 21'), '麵包店');
    expect(lastMsg(out[2]).includes('z = 44') && lastMsg(out[3]).includes('z = 44'), '三種商品');
    expect(lastMsg(out[4]).includes(V.L('繞圈圈', 'cycling', '巡回')), 'Beale 應該繞圈圈');
    expect(lastMsg(out[5]).includes('z = 5/4'), 'Beale 用 Bland 規則');
    expect(lastMsg(out[6]).includes(V.L('無界', 'unbounded', '非有界')), '無界');
    return out;
  }

  V.register('ch29-feasible-region', setupRegion, regionSelftest);
  V.register('ch29-simplex', setupSimplex, simplexSelftest);
})();
