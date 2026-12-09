/*
 * 演算法，慢慢來 — 互動視覺化核心
 * 不依賴任何外部函式庫。每個 <figure class="viz" data-viz="名稱"> 會在這裡被接上動畫。
 *
 * 做法：先把演算法完整跑一次，把每一步的狀態（frame）記錄下來，
 * 再由播放器依序把這些狀態畫出來。所以可以自由地往前、往後、拖曳進度。
 *
 * 各章的圖解放在 assets/viz/*.js，用 AlgoViz.register(名稱, setup, selftest) 註冊。
 * 使用方式與規範請看 content/GUIDE.md 的「互動圖解」一節。
 */
(() => {
  'use strict';

  const SPEEDS = [1600, 1050, 650, 360, 160];
  const SPEED_NAMES = ['很慢', '慢', '適中', '快', '很快'];

  const REGISTRY = {};
  const V = (window.AlgoViz = window.AlgoViz || {});
  V._registry = REGISTRY;
  V.players = [];
  /** 註冊一個圖解。setup(fig, V) 負責把 figure 接上動畫；selftest() 回傳一串 frames（或多串），供離線檢查。 */
  V.register = (name, setup, selftest) => {
    if (REGISTRY[name]) console.warn(`[AlgoViz] 圖解名稱重複：${name}`);
    REGISTRY[name] = { setup, selftest };
  };

  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };
  const button = (label, onClick, cls) => {
    const b = el('button', 'btn' + (cls ? ' ' + cls : ''), label);
    b.type = 'button';
    b.addEventListener('click', onClick);
    return b;
  };
  const rand = (lo, hi) => lo + Math.floor(Math.random() * (hi - lo + 1));
  const span = (lo, hi) => { const r = []; for (let k = lo; k <= hi; k++) r.push(k); return r; };
  const narrow = () => window.matchMedia('(max-width: 560px)').matches;
  const shuffle = (a) => { for (let k = a.length - 1; k > 0; k--) { const j = rand(0, k); [a[k], a[j]] = [a[j], a[k]]; } return a; };
  const field = (label, control) => { const f = el('label', 'viz-field'); f.append(el('span', null, label), control); return f; };
  const NS = 'http://www.w3.org/2000/svg';
  const svgEl = (tag, attrs = {}, parent) => {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v));
    if (parent) parent.append(e);
    return e;
  };
  const pick = (map, k) => (map && map[k] != null ? map[k] : '');
  const join = (...parts) => parts.filter(Boolean).join(' ');
  Object.assign(V, { el, button, rand, span, narrow, shuffle, field, svg: svgEl });

  /* ------------------------------------------------------------------ */
  /* 播放器                                                              */
  /* ------------------------------------------------------------------ */
  class Player {
    constructor(fig, render, opts = {}) {
      this.fig = fig;
      this.render = render;
      this.frames = [];
      this.i = 0;
      this.timer = null;
      this.speed = opts.speed ?? 2;
      this.lines = Array.from(fig.querySelectorAll('ol.code li'));
      this.msg = fig.querySelector('.viz-msg');
      if (!this.msg) {
        this.msg = el('p', 'viz-msg');
        this.msg.setAttribute('aria-live', 'polite');
        (fig.querySelector('.viz-legend') || fig.querySelector('.viz-stage') || fig.firstChild).after(this.msg);
      }
      V.players.push(this);

      const controls = el('div', 'viz-controls');
      const buttons = el('div', 'viz-buttons');
      this.bReset = button('重新開始', () => { this.pause(); this.go(0); });
      this.bPrev = button('上一步', () => { this.pause(); this.go(this.i - 1); });
      this.bPlay = button('播放', () => this.toggle(), 'primary');
      this.bNext = button('下一步', () => { this.pause(); this.go(this.i + 1); });
      buttons.append(this.bReset, this.bPrev, this.bPlay, this.bNext);

      const timeline = el('div', 'viz-timeline');
      this.scrub = el('input');
      this.scrub.type = 'range';
      this.scrub.min = '0';
      this.scrub.step = '1';
      this.scrub.setAttribute('aria-label', '播放進度');
      this.scrub.addEventListener('input', () => { this.pause(); this.go(+this.scrub.value); });
      this.count = el('span', 'viz-count');
      timeline.append(this.scrub, this.count);

      const speed = el('label', 'viz-speed');
      const sp = el('input');
      sp.type = 'range';
      sp.min = '0';
      sp.max = String(SPEEDS.length - 1);
      sp.value = String(this.speed);
      const spName = el('span', null, SPEED_NAMES[this.speed]);
      sp.addEventListener('input', () => {
        this.speed = +sp.value;
        spName.textContent = SPEED_NAMES[this.speed];
        if (this.timer) { clearInterval(this.timer); this.timer = setInterval(() => this.tick(), SPEEDS[this.speed]); }
      });
      speed.append(el('span', null, '速度'), sp, spName);

      this.extra = el('div', 'viz-extra');
      controls.append(buttons, timeline, speed, this.extra);
      this.msg.after(controls);

      // 鍵盤：焦點在圖解裡的按鈕上時，左右方向鍵可以前後移動一步。
      fig.addEventListener('keydown', (e) => {
        if (e.target.matches('input, select, textarea')) return;
        if (e.key === 'ArrowRight') { e.preventDefault(); this.pause(); this.go(this.i + 1); }
        if (e.key === 'ArrowLeft') { e.preventDefault(); this.pause(); this.go(this.i - 1); }
      });
      // 捲出畫面時自動暫停，避免在看不到的地方默默播放。
      if ('IntersectionObserver' in window) {
        new IntersectionObserver((entries) => {
          entries.forEach((en) => { if (!en.isIntersecting) this.pause(); });
        }).observe(fig);
      }
    }

    load(frames) {
      this.pause();
      this.frames = frames;
      this.scrub.max = String(Math.max(0, frames.length - 1));
      this.go(0);
    }

    go(k) {
      if (!this.frames.length) return;
      this.i = Math.max(0, Math.min(this.frames.length - 1, k));
      const f = this.frames[this.i];
      this.render(f);
      this.msg.textContent = f.msg || '';
      this.lines.forEach((li, n) => li.classList.toggle('active', n + 1 === f.line));
      this.scrub.value = String(this.i);
      this.count.textContent = `${this.i + 1} / ${this.frames.length}`;
      this.bPrev.disabled = this.i === 0;
      this.bNext.disabled = this.i === this.frames.length - 1;
    }

    tick() {
      if (this.i >= this.frames.length - 1) this.pause();
      else this.go(this.i + 1);
    }

    toggle() { this.timer ? this.pause() : this.play(); }

    play() {
      if (this.i >= this.frames.length - 1) this.go(0);
      this.bPlay.textContent = '暫停';
      this.msg.setAttribute('aria-live', 'off');
      this.timer = setInterval(() => this.tick(), SPEEDS[this.speed]);
    }

    pause() {
      if (this.timer) clearInterval(this.timer);
      this.timer = null;
      this.bPlay.textContent = '播放';
      this.msg.setAttribute('aria-live', 'polite');
    }
  }

  function legend(fig, items) {
    const ul = el('ul', 'viz-legend');
    ul.setAttribute('aria-label', '顏色說明');
    items.forEach(([cls, label]) => {
      const li = el('li');
      li.append(el('span', 'swatch ' + cls), document.createTextNode(label));
      ul.append(li);
    });
    fig.querySelector('.viz-stage').after(ul);
  }

  /* ------------------------------------------------------------------ */
  /* 通用的畫法（renderer）：給 stage，回傳 render(frame)                 */
  /* 狀態名稱（class）共用一套顏色：compare swap sorted pivot key found     */
  /* path tree visited done frontier current active changed dim red black */
  /* good bad                                                             */
  /* ------------------------------------------------------------------ */

  /** 一排格子。frame：{ cells 或 arr: 值的陣列, states: {索引: 'class'}, marks: {索引: '小字'}, range: [lo, hi] } */
  function cellsRenderer(stage, opts = {}) {
    stage.classList.add('cells');
    const base = opts.indexBase ?? 0;
    return (f) => {
      const vals = f.cells || f.arr || [];
      if (stage.children.length !== vals.length) {
        stage.replaceChildren(...vals.map(() => {
          const c = el('div', 'cellbox');
          c.append(el('span', 'v'), el('span', 'i'), el('span', 'm'));
          return c;
        }));
      }
      vals.forEach((v, k) => {
        const c = stage.children[k];
        c.children[0].textContent = v == null ? '' : v;
        c.children[1].textContent = opts.index === false ? '' : (f.indexLabels ? f.indexLabels[k] : base + k);
        const dim = f.range && (k < f.range[0] || k > f.range[1]) ? 'dim' : '';
        c.className = join('cellbox', pick(f.states, k), dim);
        c.children[2].textContent = pick(f.marks, k);
      });
    };
  }

  /** 表格（動態規劃表、距離矩陣……）。frame：{ grid: 二維陣列, states: {'列,行': 'class'}, rowLabels, colLabels, rowStates, colStates } */
  function matrixRenderer(stage, opts = {}) {
    stage.classList.add('matrix');
    const wrap = el('div', 'table-wrap');
    const table = el('table', 'matrix-table');
    if (opts.caption) table.append(el('caption', null, opts.caption));
    wrap.append(table);
    stage.replaceChildren(wrap);
    let shape = '';
    let cells = [];
    let rowHeads = [];
    let colHeads = [];
    return (f) => {
      const grid = f.grid || [];
      const rows = grid.length;
      const cols = rows ? Math.max(...grid.map((r) => r.length)) : 0;
      const colL = f.colLabels || opts.colLabels;
      const rowL = f.rowLabels || opts.rowLabels;
      const key = `${rows}x${cols}:${colL ? colL.length : 0}:${rowL ? rowL.length : 0}`;
      if (key !== shape) {
        shape = key;
        table.querySelectorAll('thead, tbody').forEach((n) => n.remove());
        cells = [];
        rowHeads = [];
        colHeads = [];
        if (colL) {
          const thead = el('thead');
          const tr = el('tr');
          if (rowL) tr.append(el('th', 'corner', opts.corner || ''));
          for (let c = 0; c < cols; c++) colHeads.push(tr.appendChild(el('th')));
          thead.append(tr);
          table.append(thead);
        }
        const tbody = el('tbody');
        for (let r = 0; r < rows; r++) {
          const tr = el('tr');
          if (rowL) rowHeads.push(tr.appendChild(el('th')));
          const row = [];
          for (let c = 0; c < cols; c++) row.push(tr.appendChild(el('td')));
          cells.push(row);
          tbody.append(tr);
        }
        table.append(tbody);
      }
      colHeads.forEach((th, c) => { th.textContent = colL[c] ?? ''; th.className = pick(f.colStates, c); });
      rowHeads.forEach((th, r) => { th.textContent = rowL[r] ?? ''; th.className = pick(f.rowStates, r); });
      cells.forEach((row, r) => row.forEach((td, c) => {
        const v = grid[r][c];
        td.textContent = v == null ? '' : v === Infinity ? '∞' : v === -Infinity ? '−∞' : v;
        td.className = join(pick(f.rowStates, r) && 'in-row', pick(f.states, `${r},${c}`));
      }));
    };
  }

  /** 箭頭：從 (x1, y1) 指向 (x2, y2)，尖端停在 (x2, y2)。 */
  const arrowHead = (x1, y1, x2, y2, size = 9) => {
    const len = Math.hypot(x2 - x1, y2 - y1) || 1;
    const ux = (x2 - x1) / len, uy = (y2 - y1) / len;
    const bx = x2 - ux * size, by = y2 - uy * size;
    const px = -uy * size * 0.55, py = ux * size * 0.55;
    return `${x2},${y2} ${bx + px},${by + py} ${bx - px},${by - py}`;
  };

  /**
   * 節點與邊的圖。spec：{ width, height, nodes: [{ id, x, y, label? }], edges: [{ u, v, w?, directed?, bend? }], r?, label? }
   * frame：{ node: {id: 'class'}, nodeSub: {id: '小字'}, nodeLabel: {id: '文字'}, edge: {邊的索引: 'class'}, edgeLabel: {邊的索引: '文字'} }
   */
  function graphRenderer(stage, spec) {
    stage.classList.add('graph');
    const R = spec.r || 20;
    const svg = svgEl('svg', { viewBox: `0 0 ${spec.width} ${spec.height}`, role: 'img', 'aria-label': spec.label || '一張由節點和邊組成的圖' });
    const pos = new Map(spec.nodes.map((n) => [n.id, n]));
    const edges = spec.edges.map((e) => {
      const a = pos.get(e.u), b = pos.get(e.v);
      if (!a || !b) throw new Error(`邊 ${e.u} → ${e.v} 的端點不存在`);
      const directed = e.directed ?? spec.directed ?? false;
      const g = svgEl('g', { class: directed ? 'edge directed' : 'edge' }, svg);
      const bend = e.bend || 0;
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      const len = Math.hypot(b.x - a.x, b.y - a.y) || 1;
      const nx = -(b.y - a.y) / len, ny = (b.x - a.x) / len;
      const cx = mx + nx * bend, cy = my + ny * bend;
      // 讓線停在圓圈邊緣
      const tx = b.x - cx, ty = b.y - cy, tl = Math.hypot(tx, ty) || 1;
      const ex = b.x - (tx / tl) * (R + 2), ey = b.y - (ty / tl) * (R + 2);
      const sx0 = cx - a.x, sy0 = cy - a.y, sl = Math.hypot(sx0, sy0) || 1;
      const sx = a.x + (sx0 / sl) * R, sy = a.y + (sy0 / sl) * R;
      svgEl('path', { d: bend ? `M${sx},${sy} Q${cx},${cy} ${ex},${ey}` : `M${sx},${sy} L${ex},${ey}` }, g);
      if (directed) svgEl('polygon', { points: arrowHead(cx, cy, ex, ey) }, g);
      const lx = bend ? (a.x + 2 * cx + b.x) / 4 : mx, ly = bend ? (a.y + 2 * cy + b.y) / 4 : my;
      const label = svgEl('text', { x: lx + nx * (bend ? 10 : 0), y: ly + ny * (bend ? 10 : 0) }, g);
      label.textContent = e.w ?? '';
      return { g, label, base: directed ? 'edge directed' : 'edge', w: e.w ?? '' };
    });
    const nodes = spec.nodes.map((n) => {
      const g = svgEl('g', { class: 'node' }, svg);
      svgEl('circle', { cx: n.x, cy: n.y, r: R }, g);
      const name = svgEl('text', { class: 'name', x: n.x, y: n.y }, g);
      name.textContent = n.label ?? n.id;
      const below = n.sub ? n.sub === 'below' : n.y >= spec.height / 2;
      const sub = svgEl('text', { class: 'dist', x: n.x, y: below ? n.y + R + 20 : n.y - R - 10 }, g);
      return { id: n.id, g, name, sub, label: n.label ?? n.id };
    });
    stage.replaceChildren(svg);
    return (f) => {
      edges.forEach((e, k) => {
        e.g.setAttribute('class', join(e.base, pick(f.edge, k)));
        const t = f.edgeLabel && f.edgeLabel[k] != null ? f.edgeLabel[k] : e.w;
        if (e.label.textContent !== String(t)) e.label.textContent = t;
      });
      nodes.forEach((n) => {
        n.g.setAttribute('class', join('node', pick(f.node, n.id)));
        n.sub.textContent = pick(f.nodeSub, n.id) === Infinity ? '∞' : pick(f.nodeSub, n.id);
        const label = f.nodeLabel && f.nodeLabel[n.id] != null ? f.nodeLabel[n.id] : n.label;
        if (n.name.textContent !== String(label)) n.name.textContent = label;
      });
    };
  }

  /**
   * 樹（堆積、二元搜尋樹、紅黑樹、B 樹、霍夫曼樹、不相交集合森林、遞迴樹……）。
   * frame：{ tree: 節點 } 或 { forest: [節點, ...] }
   * 節點：{ id?, label, cls?, sub?, edgeCls?, edgeLabel?, children?: [節點或 null, ...] }
   * opts.binary = true 時，children 固定是 [左, 右]（可以是 null），會依中序排列，左右位置不會跑掉。
   */
  function treeRenderer(stage, opts = {}) {
    stage.classList.add('tree');
    const svg = svgEl('svg', { role: 'img', 'aria-label': opts.label || '樹狀圖' });
    stage.replaceChildren(svg);
    const GX = opts.gapX || 46, GY = opts.gapY || 66, R = opts.r || 19;
    const textWidth = (s) => [...String(s)].reduce((w, ch) => w + (ch.charCodeAt(0) > 0x2e80 ? 14 : 8.6), 0);
    return (f) => {
      const roots = (f.forest || (f.tree ? [f.tree] : [])).filter(Boolean);
      const placed = [];
      let cursor = 0;
      const width = (n) => Math.max(2 * R, textWidth(n.label ?? '') + 18);
      const layBinary = (n, d, parent) => {
        if (!n) return;
        const [l, r] = n.children || [];
        layBinary(l, d + 1, n);
        const p = { n, d, x: cursor, w: width(n), parent };
        cursor += Math.max(GX, p.w + 8);
        placed.push(p);
        n.__p = p;
        layBinary(r, d + 1, n);
      };
      const layGeneral = (n, d, parent) => {
        const kids = (n.children || []).filter(Boolean);
        const p = { n, d, w: width(n), parent };
        n.__p = p;
        placed.push(p);
        if (!kids.length) {
          p.x = cursor + p.w / 2;
          cursor += Math.max(GX, p.w + 12);
        } else {
          kids.forEach((k) => layGeneral(k, d + 1, n));
          p.x = (kids[0].__p.x + kids[kids.length - 1].__p.x) / 2;
        }
      };
      roots.forEach((root, k) => {
        if (k) cursor += GX * 0.6;
        opts.binary ? layBinary(root, 0, null) : layGeneral(root, 0, null);
      });
      const pad = 26;
      const minX = Math.min(...placed.map((p) => p.x - p.w / 2), 0);
      const maxX = Math.max(...placed.map((p) => p.x + p.w / 2), 1);
      const maxD = Math.max(0, ...placed.map((p) => p.d));
      const W = maxX - minX + pad * 2, H = maxD * GY + 2 * R + pad * 2 + 14;
      svg.setAttribute('viewBox', `${minX - pad} ${-R - pad} ${W} ${H}`);
      svg.style.maxWidth = `${Math.max(W, 220)}px`;
      const edgeLayer = svgEl('g', {});
      const nodeLayer = svgEl('g', {});
      placed.forEach((p) => {
        const y = p.d * GY;
        if (p.parent) {
          const q = p.parent.__p;
          const g = svgEl('g', { class: join('tedge', p.n.edgeCls) }, edgeLayer);
          svgEl('line', { x1: q.x, y1: q.d * GY, x2: p.x, y2: y }, g);
          if (p.n.edgeLabel != null) {
            const t = svgEl('text', { x: (q.x + p.x) / 2 + (p.x < q.x ? -8 : 8), y: (q.d * GY + y) / 2 }, g);
            t.textContent = p.n.edgeLabel;
          }
        }
        const g = svgEl('g', { class: join('tnode', p.n.cls) }, nodeLayer);
        if (p.w > 2 * R + 2) svgEl('rect', { x: p.x - p.w / 2, y: y - 17, width: p.w, height: 34, rx: 11 }, g);
        else svgEl('circle', { cx: p.x, cy: y, r: R }, g);
        const t = svgEl('text', { class: 'name', x: p.x, y }, g);
        t.textContent = p.n.label ?? '';
        if (p.n.sub != null && p.n.sub !== '') {
          const s = svgEl('text', { class: 'sub', x: p.x, y: y + R + 15 }, g);
          s.textContent = p.n.sub;
        }
      });
      placed.forEach((p) => { delete p.n.__p; });
      svg.replaceChildren(edgeLayer, nodeLayer);
      if (!placed.length) {
        const t = svgEl('text', { class: 'empty', x: 0, y: 0 }, svg);
        t.textContent = opts.empty || '（空的）';
        svg.setAttribute('viewBox', '-110 -30 220 60');
      }
    };
  }

  /** 方便的組合：把 renderer 接到 figure 上，加上圖例，回傳播放器。 */
  function mount(fig, makeRenderer, legendItems, opts) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    if (legendItems && legendItems.length) legend(fig, legendItems);
    return new Player(fig, makeRenderer(stage), opts);
  }

  Object.assign(V, {
    Player, legend, mount,
    cells: cellsRenderer, matrix: matrixRenderer, graph: graphRenderer, tree: treeRenderer,
  });

  /* ------------------------------------------------------------------ */
  /* 排序：產生每一步的狀態                                              */
  /* ------------------------------------------------------------------ */
  const SORTS = {};

  SORTS['bubble-sort'] = (input) => {
    const a = input.slice(), n = a.length, F = [], sorted = [];
    const snap = (o) => F.push({ arr: a.slice(), sorted: sorted.slice(), ...o });
    snap({ line: 1, msg: '這是一排還沒整理過的數字。泡沫排序會一輪一輪地，從左到右比較相鄰的兩個數字。' });
    for (let i = 0; i < n - 1; i++) {
      let swapped = false;
      snap({ line: 3, msg: `第 ${i + 1} 輪開始。這一輪結束時，還沒排好的數字裡最大的那一個，會像泡泡一樣浮到右邊。` });
      for (let j = 0; j < n - 1 - i; j++) {
        const big = a[j] > a[j + 1];
        snap({ line: 6, compare: [j, j + 1], msg: `比較 ${a[j]} 和 ${a[j + 1]}：${big ? '左邊比較大，順序反了，需要交換。' : '左邊沒有比較大，順序是對的，不用動。'}` });
        if (big) {
          [a[j], a[j + 1]] = [a[j + 1], a[j]];
          swapped = true;
          snap({ line: 7, swap: [j, j + 1], msg: `交換好了，${a[j + 1]} 往右前進了一格。` });
        }
      }
      sorted.push(n - 1 - i);
      if (!swapped) {
        for (let k = 0; k < n; k++) if (!sorted.includes(k)) sorted.push(k);
        snap({ line: 10, msg: '這一輪一次交換都沒有發生，代表所有數字早就排好了。可以提早結束，好好休息一下。' });
        break;
      }
      snap({ line: 9, msg: `第 ${i + 1} 輪結束，${a[n - 1 - i]} 已經安穩地待在它最終的位置上了。` });
    }
    for (let k = 0; k < n; k++) if (!sorted.includes(k)) sorted.push(k);
    snap({ line: 11, msg: '排序完成！每一個數字都找到了屬於自己的位置。' });
    return F;
  };

  SORTS['insertion-sort'] = (input) => {
    const a = input.slice(), n = a.length, F = [];
    const snap = (o) => F.push({ arr: a.slice(), ...o });
    snap({ line: 1, sorted: [0], msg: '最左邊的第一個數字，自己一個人就算是「排好的」了。所以我們從第二個數字開始，一個一個把它們插進左邊。' });
    for (let i = 1; i < n; i++) {
      const key = a[i];
      let pos = i;
      snap({ line: 3, key: pos, sorted: span(0, i - 1), msg: `拿起第 ${i + 1} 個數字 ${key}，準備在左邊已經排好的區域裡，幫它找一個剛剛好的位置。` });
      let j = i - 1;
      while (j >= 0) {
        const bigger = a[j] > key;
        snap({ line: 5, key: pos, compare: [j], sorted: span(0, i), msg: `${a[j]} 和 ${key} 比比看：${bigger ? `${a[j]} 比較大，請它往右邊讓一格。` : `${a[j]} 沒有比 ${key} 大，那 ${key} 就停在它的右邊吧。`}` });
        if (!bigger) break;
        a[j + 1] = a[j];
        a[j] = key;
        pos = j;
        snap({ line: 6, key: pos, swap: [j + 1], sorted: span(0, i), msg: `${a[j + 1]} 往右挪了一格，${key} 也跟著往左靠近了一步。` });
        j--;
      }
      snap({ line: 8, key: pos, sorted: span(0, i), msg: j < 0 ? `${key} 一路走到了最前面，它是目前最小的數字。現在左邊前 ${i + 1} 個數字都排好了。` : `${key} 找到它的位置了。現在左邊前 ${i + 1} 個數字都排好了。` });
    }
    snap({ line: 9, sorted: span(0, n - 1), msg: '完成了！就像整理好手上的撲克牌一樣，每一張都在它該在的地方。' });
    return F;
  };

  SORTS['merge-sort'] = (input) => {
    const a = input.slice(), n = a.length, F = [];
    const snap = (o) => F.push({ arr: a.slice(), ...o });
    snap({ line: 1, msg: '合併排序的想法是「先拆開，再合起來」。我們會把陣列一直對半切，直到每一段只剩一個數字，再兩兩合併回去。' });

    const merge = (lo, mid, hi) => {
      snap({ line: 7, range: [lo, hi], msg: `第 ${lo + 1} 到第 ${mid + 1} 個、第 ${mid + 2} 到第 ${hi + 1} 個數字，兩邊都已經各自排好了。現在把它們合併成一段，每次只要比較兩邊「最前面」的數字就好。` });
      let i = lo, j = mid + 1, m = mid;
      while (i <= m && j <= hi) {
        const takeLeft = a[i] <= a[j];
        snap({ line: 12, range: [lo, hi], compare: [i, j], msg: `比較左邊最前面的 ${a[i]} 和右邊最前面的 ${a[j]}：${takeLeft ? `${a[i]} 比較小（或一樣大），它可以直接留在原位。` : `右邊的 ${a[j]} 比較小，讓它先排進來。`}` });
        if (takeLeft) {
          i++;
        } else {
          const v = a[j];
          for (let t = j; t > i; t--) a[t] = a[t - 1];
          a[i] = v;
          snap({ line: 16, range: [lo, hi], swap: [i], msg: `${v} 排進來了，左邊剩下的數字們一起往右挪一格。` });
          i++; m++; j++;
        }
      }
      snap({ line: 18, range: [lo, hi], sorted: span(lo, hi), msg: `第 ${lo + 1} 到第 ${hi + 1} 個數字合併完成，這一段現在是排好的了。` });
    };

    const sort = (lo, hi) => {
      if (hi <= lo) {
        snap({ line: 3, range: [lo, hi], sorted: [lo], msg: `這一段只剩下 ${a[lo]} 一個數字。一個數字本來就是排好的，直接回去就可以了。` });
        return;
      }
      const mid = (lo + hi) >> 1;
      snap({ line: 4, range: [lo, hi], marks: { [mid]: 'mid' }, msg: `看著第 ${lo + 1} 到第 ${hi + 1} 個數字，從中間切成兩半：左半邊到第 ${mid + 1} 個，右半邊從第 ${mid + 2} 個開始。` });
      snap({ line: 5, range: [lo, mid], msg: '先專心處理左半邊。' });
      sort(lo, mid);
      snap({ line: 6, range: [mid + 1, hi], msg: '左半邊排好了，接著處理右半邊。' });
      sort(mid + 1, hi);
      merge(lo, mid, hi);
    };

    sort(0, n - 1);
    snap({ line: 0, sorted: span(0, n - 1), msg: '全部合併完成！從一個一個的小數字開始，一步一步合成了一整排排好的數字。' });
    return F;
  };

  SORTS['quick-sort'] = (input) => {
    const a = input.slice(), n = a.length, F = [], fixed = new Set();
    const snap = (o) => F.push({ arr: a.slice(), sorted: [...fixed], ...o });
    const ij = (i, j) => (i === j ? { [i]: 'i j' } : { [i]: 'i', [j]: 'j' });
    snap({ line: 1, msg: '快速排序會先選一個「基準點」，讓比它小的數字站到左邊、其他的站到右邊，然後再分別處理左右兩邊。' });

    const qs = (lo, hi) => {
      if (lo >= hi) {
        if (lo === hi) {
          fixed.add(lo);
          snap({ line: 2, range: [lo, hi], msg: `這一段只有 ${a[lo]} 一個數字，它已經在正確的位置上，不用再整理了。` });
        }
        return;
      }
      const p = a[hi];
      snap({ line: 4, range: [lo, hi], pivot: hi, msg: `在第 ${lo + 1} 到第 ${hi + 1} 個數字裡，選最右邊的 ${p} 當作基準點。` });
      let i = lo;
      snap({ line: 5, range: [lo, hi], pivot: hi, marks: { [i]: 'i' }, msg: 'i 標記著「下一個比基準點小的數字該放的位置」，一開始在這一段的最左邊。' });
      for (let j = lo; j < hi; j++) {
        const small = a[j] < p;
        snap({ line: 7, range: [lo, hi], pivot: hi, compare: [j], marks: ij(i, j), msg: `${a[j]} ${small ? '比' : '沒有比'}基準點 ${p} 小${small ? '，它應該站到左邊去。' : '，那就先留在原地。'}` });
        if (small) {
          [a[i], a[j]] = [a[j], a[i]];
          snap({ line: 8, range: [lo, hi], pivot: hi, swap: i === j ? [i] : [i, j], marks: ij(i, j), msg: i === j ? `${a[i]} 剛好已經在 i 的位置上，不用移動，i 往右前進一格。` : `把 ${a[i]} 換到 i 的位置，i 往右前進一格。` });
          i++;
        }
      }
      [a[i], a[hi]] = [a[hi], a[i]];
      fixed.add(i);
      snap({ line: 10, range: [lo, hi], pivot: i, marks: { [i]: 'pivot' }, msg: `把基準點 ${p} 放到第 ${i + 1} 個位置。它左邊的數字都比它小，右邊的都不比它小，所以 ${p} 已經站在它最終的位置上了。` });
      if (lo < i - 1) snap({ line: 11, range: [lo, i - 1], msg: `接著用一樣的方法，處理 ${p} 左邊的這一段。` });
      qs(lo, i - 1);
      if (i + 1 < hi) snap({ line: 12, range: [i + 1, hi], msg: `再來處理 ${p} 右邊的這一段。` });
      qs(i + 1, hi);
    };

    qs(0, n - 1);
    snap({ line: 0, sorted: span(0, n - 1), msg: '排序完成！每一個數字都曾經當過基準點、或是被基準點分到正確的那一邊。' });
    return F;
  };

  const SORT_LEGENDS = {
    'bubble-sort': [['compare', '正在比較'], ['swap', '剛剛交換'], ['sorted', '已經就位']],
    'insertion-sort': [['key', '正在插入的數字'], ['compare', '正在比較'], ['swap', '往右挪的數字'], ['sorted', '左邊已排好的區域']],
    'merge-sort': [['compare', '正在比較'], ['swap', '剛排進來的數字'], ['sorted', '已合併好的一段'], ['dim', '目前不處理的部分']],
    'quick-sort': [['pivot', '基準點'], ['compare', '正在比較'], ['swap', '剛剛交換'], ['sorted', '已經就位'], ['dim', '目前不處理的部分']],
  };

  function barsRenderer(stage) {
    stage.classList.add('bars');
    return (f) => {
      const n = f.arr.length, max = Math.max(...f.arr);
      while (stage.children.length < n) { const b = el('div', 'bar'); b.append(el('span', 'val')); stage.append(b); }
      while (stage.children.length > n) stage.lastChild.remove();
      const sorted = new Set(f.sorted || []), compare = new Set(f.compare || []), swap = new Set(f.swap || []);
      f.arr.forEach((v, k) => {
        const b = stage.children[k];
        b.style.height = `${10 + (90 * v) / max}%`;
        b.firstChild.textContent = v;
        let cls = 'bar';
        if (k === f.key) cls += ' key';
        else if (swap.has(k)) cls += ' swap';
        else if (compare.has(k)) cls += ' compare';
        else if (k === f.pivot) cls += ' pivot';
        else if (sorted.has(k)) cls += ' sorted';
        if (f.states && f.states[k]) cls = 'bar ' + f.states[k];
        if (f.range && (k < f.range[0] || k > f.range[1])) cls += ' dim';
        b.className = cls;
        const mark = f.marks && f.marks[k];
        if (mark) b.dataset.mark = mark; else delete b.dataset.mark;
      });
    };
  }

  function setupSort(fig, name) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    legend(fig, SORT_LEGENDS[name]);
    const player = new Player(fig, barsRenderer(stage));
    const size = () => (narrow() ? 8 : 12);
    const randomData = () => Array.from({ length: size() }, () => rand(6, 60));
    const run = (data) => player.load(SORTS[name](data));
    player.extra.append(
      button('換一組隨機數字', () => run(randomData())),
      button('幾乎排好的情況', () => {
        const d = randomData().sort((x, y) => x - y);
        const k = rand(0, d.length - 2);
        [d[k], d[k + 1]] = [d[k + 1], d[k]];
        run(d);
      }),
      button('完全反過來的情況', () => run(randomData().sort((x, y) => y - x))),
    );
    run(randomData());
  }

  /* ------------------------------------------------------------------ */
  /* 二分搜尋                                                            */
  /* ------------------------------------------------------------------ */
  function binaryFrames(arr, target) {
    const F = [];
    let lo = 0, hi = arr.length - 1, round = 0;
    const snap = (o) => F.push({ arr, lo, hi, ...o });
    snap({ line: 2, msg: `我們要在這排「已經排好」的數字裡找 ${target}。一開始每個位置都有可能，所以 lo 在最左邊，hi 在最右邊。` });
    while (lo <= hi) {
      round++;
      const mid = (lo + hi) >> 1;
      snap({ line: 4, mid, msg: `第 ${round} 次猜測：看看範圍正中間的位置，那裡放的是 ${arr[mid]}。` });
      if (arr[mid] === target) {
        snap({ line: 6, mid, found: mid, msg: `找到了！${target} 就在 ${mid} 號位置（從 0 開始數）。全部 ${arr.length} 個數字裡，我們只看了 ${round} 個。` });
        return F;
      }
      if (arr[mid] < target) {
        lo = mid + 1;
        snap({ line: 8, msg: `${arr[mid]} 比 ${target} 小。因為數字是由小到大排好的，${target} 只可能在右半邊，左半邊（包含中間）可以放心地不用再看了。` });
      } else {
        hi = mid - 1;
        snap({ line: 10, msg: `${arr[mid]} 比 ${target} 大，所以 ${target} 只可能在左半邊。右半邊（包含中間）就先放下吧。` });
      }
    }
    snap({ line: 11, msg: `範圍已經縮小到什麼都不剩，代表 ${target} 不在這排數字裡。就算找不到，我們也只花了 ${round} 次就能確定這件事。` });
    return F;
  }

  function setupBinary(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('cells');
    stage.setAttribute('aria-hidden', 'true');
    legend(fig, [['compare', '正在看的中間位置'], ['found', '找到了'], ['dim', '已經排除的範圍']]);
    const player = new Player(fig, (f) => {
      const n = f.arr.length;
      if (stage.children.length !== n) {
        stage.replaceChildren(...f.arr.map(() => {
          const c = el('div', 'cellbox');
          c.append(el('span', 'v'), el('span', 'i'), el('span', 'm'));
          return c;
        }));
      }
      f.arr.forEach((v, k) => {
        const c = stage.children[k];
        c.children[0].textContent = v;
        c.children[1].textContent = k;
        let cls = 'cellbox';
        if (k === f.found) cls += ' found';
        else if (k === f.mid) cls += ' mid';
        if (k < f.lo || k > f.hi) cls += ' dim';
        c.className = cls;
        const marks = [];
        if (f.lo <= f.hi) {
          if (k === f.lo) marks.push('lo');
          if (k === f.mid) marks.push('mid');
          if (k === f.hi) marks.push('hi');
        }
        c.children[2].textContent = marks.join(' ');
      });
    });

    let arr = [];
    const input = el('input');
    input.type = 'number';
    input.min = '1';
    input.max = '99';
    const field = el('label', 'viz-field');
    field.append(el('span', null, '想找的數字'), input);
    const run = () => {
      const t = parseInt(input.value, 10);
      if (Number.isNaN(t)) return;
      player.load(binaryFrames(arr, t));
    };
    const newArray = () => {
      const n = narrow() ? 8 : 15, set = new Set();
      while (set.size < n) set.add(rand(1, 99));
      arr = [...set].sort((x, y) => x - y);
    };
    input.addEventListener('change', run);
    player.extra.append(
      field,
      button('換一組數字', () => { newArray(); input.value = arr[rand(0, arr.length - 1)]; run(); }),
      button('找一個不存在的數字', () => {
        let t;
        do { t = rand(1, 99); } while (arr.includes(t));
        input.value = t;
        run();
      }),
    );
    newArray();
    input.value = arr[rand(0, arr.length - 1)];
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 廣度優先搜尋（迷宮）                                                */
  /* ------------------------------------------------------------------ */
  // 格子狀態：0 空地、1 牆、2 已拜訪、3 在佇列中、4 正在處理、5 路徑
  const CLS = ['cell', 'cell wall', 'cell visited', 'cell frontier', 'cell current', 'cell path'];

  function bfsFrames(g) {
    const { cols, rows, walls, start, end } = g;
    const N = cols * rows, st = new Uint8Array(N), F = [];
    const parent = new Int32Array(N).fill(-1), dist = new Int32Array(N).fill(-1);
    walls.forEach((k) => { st[k] = 1; });
    const snap = (o) => F.push({ state: st.slice(), ...o });
    const neighbors = (k) => {
      const r = Math.floor(k / cols), c = k % cols, out = [];
      if (r > 0) out.push(k - cols);
      if (c < cols - 1) out.push(k + 1);
      if (r < rows - 1) out.push(k + cols);
      if (c > 0) out.push(k - 1);
      return out;
    };

    snap({ line: 3, msg: '「起」是出發點，「終」是目的地，深色的格子是牆壁。BFS 會像丟進水裡的小石頭一樣，一圈一圈地往外擴散。' });
    const q = [start];
    let head = 0;
    st[start] = 3;
    dist[start] = 0;
    snap({ line: 4, msg: '先把起點放進佇列（queue），並標記成「已經發現」。佇列就像排隊：先進來的，先被處理。' });
    while (head < q.length) {
      const u = q[head++];
      st[u] = 4;
      if (u === end) {
        snap({ line: 8, msg: `從佇列裡取出的這一格，就是終點！它離起點 ${dist[u]} 步。` });
        for (let k = u; k !== -1; k = parent[k]) st[k] = 5;
        snap({ line: 9, msg: `沿著每一格記住的「我是從哪一格來的」，從終點一路走回起點，就得到一條最短路徑，總共 ${dist[u]} 步。因為 BFS 是一圈一圈往外找的，第一次碰到終點時，走的一定是最少的步數。` });
        return F;
      }
      let added = 0;
      for (const v of neighbors(u)) {
        if (st[v] === 0) {
          st[v] = 3;
          parent[v] = u;
          dist[v] = dist[u] + 1;
          q.push(v);
          added++;
        }
      }
      snap({
        line: 10,
        msg: added
          ? `從佇列最前面取出一格（離起點 ${dist[u]} 步），把它旁邊 ${added} 個還沒去過的格子排到佇列最後面。它們離起點都是 ${dist[u] + 1} 步。`
          : `從佇列最前面取出一格（離起點 ${dist[u]} 步）。它旁邊的格子不是牆壁、就是已經發現過了，沒有新朋友可以加入。`,
      });
      st[u] = 2;
    }
    snap({ line: 14, msg: '佇列空了，卻還是沒有碰到終點，代表終點被牆壁完全圍住了。試著點掉幾面牆，再播放一次看看吧。' });
    return F;
  }

  function setupBfs(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('grid');
    legend(fig, [['frontier', '在佇列中等待'], ['current', '正在處理'], ['visited', '已經拜訪'], ['path', '最短路徑'], ['wall', '牆壁（點一下可以切換）']]);
    const cols = narrow() ? 11 : 17, rows = 9;
    const start = 4 * cols + 1, end = 4 * cols + cols - 2;
    stage.style.setProperty('--cols', cols);
    let walls = new Set();
    const defaultWalls = () => {
      const s = new Set(), c1 = Math.floor(cols / 3), c2 = Math.floor((2 * cols) / 3);
      for (let r = 0; r < rows; r++) {
        if (r !== 7) s.add(r * cols + c1);
        if (r !== 1) s.add(r * cols + c2);
      }
      return s;
    };

    const cells = [];
    for (let k = 0; k < cols * rows; k++) {
      const c = el('div', 'cell');
      c.addEventListener('click', () => {
        if (k === start || k === end) return;
        walls.has(k) ? walls.delete(k) : walls.add(k);
        run();
      });
      cells.push(c);
    }
    stage.replaceChildren(...cells);
    stage.setAttribute('aria-label', '迷宮格子：點一下格子可以放上或移除牆壁');

    const player = new Player(fig, (f) => {
      for (let k = 0; k < cells.length; k++) {
        let cls = CLS[f.state[k]];
        if (k === start) cls += ' start';
        if (k === end) cls += ' end';
        if (cells[k].className !== cls) cells[k].className = cls;
      }
    }, { speed: 3 });

    const run = () => player.load(bfsFrames({ cols, rows, walls, start, end }));
    player.extra.append(
      button('隨機產生牆壁', () => {
        walls = new Set();
        for (let k = 0; k < cols * rows; k++) if (k !== start && k !== end && Math.random() < 0.27) walls.add(k);
        run();
      }),
      button('清空牆壁', () => { walls = new Set(); run(); }),
      button('恢復預設迷宮', () => { walls = defaultWalls(); run(); }),
    );
    walls = defaultWalls();
    run();
  }

  /* ------------------------------------------------------------------ */
  /* Dijkstra                                                            */
  /* ------------------------------------------------------------------ */
  const DJ_NODES = [
    { id: 'A', x: 60, y: 140 },
    { id: 'B', x: 200, y: 60 },
    { id: 'C', x: 350, y: 60 },
    { id: 'D', x: 200, y: 220 },
    { id: 'E', x: 350, y: 220 },
    { id: 'F', x: 470, y: 140 },
  ];
  const DJ_EDGES = [[0, 1, 4], [0, 3, 1], [3, 1, 2], [3, 4, 7], [1, 4, 3], [1, 2, 6], [4, 2, 1], [2, 5, 2], [4, 5, 5]];
  const name = (k) => DJ_NODES[k].id;

  function dijkstraFrames(s) {
    const n = DJ_NODES.length, F = [];
    const dist = Array(n).fill(Infinity), prev = Array(n).fill(-1), done = Array(n).fill(false);
    const adj = DJ_NODES.map(() => []);
    DJ_EDGES.forEach(([u, v, w], e) => { adj[u].push([v, w, e]); adj[v].push([u, w, e]); });
    const snap = (o) => F.push({ dist: dist.slice(), prev: prev.slice(), done: done.slice(), ...o });
    const show = (d) => (d === Infinity ? '∞' : d);

    dist[s] = 0;
    snap({ line: 3, msg: `一開始，我們只確定起點 ${name(s)} 到自己的距離是 0。其他地方都還不知道怎麼去，所以先寫成 ∞。` });
    for (;;) {
      let u = -1;
      for (let k = 0; k < n; k++) if (!done[k] && (u === -1 || dist[k] < dist[u])) u = k;
      if (u === -1) break;
      if (dist[u] === Infinity) { snap({ line: 8, msg: '剩下的地方都沒有路可以到達，那就停在這裡吧。' }); break; }
      snap({ line: 6, current: u, msg: `在還沒確定的地方裡，${name(u)} 目前記錄的距離 ${dist[u]} 最小，所以選它。` });
      done[u] = true;
      snap({ line: 9, current: u, msg: `${name(u)} 的最短距離就確定是 ${dist[u]} 了。因為每條路的長度都不是負的，之後繞得再遠，也不可能找到更短的路。` });
      for (const [v, w, e] of adj[u]) {
        if (done[v]) continue;
        const cand = dist[u] + w, better = cand < dist[v];
        const before = show(dist[v]);
        if (better) { dist[v] = cand; prev[v] = u; }
        snap({
          line: better ? 12 : 11,
          current: u,
          edge: e,
          changed: better ? v : -1,
          msg: `經過 ${name(u)} 走到 ${name(v)}：${dist[u]} + ${w} = ${cand}，原本記錄的是 ${before}。${better ? `找到更短的路了，把 ${name(v)} 更新成 ${cand}。` : '沒有比較短，就維持原樣。'}`,
        });
      }
    }
    const summary = DJ_NODES.map((_, k) => `${name(k)}：${show(dist[k])}`).join('、');
    snap({ line: 13, msg: `完成了！從 ${name(s)} 出發到每個地方的最短距離是 ${summary}。綠色的路連起來，就是通往每個地方最短的走法。` });
    return F;
  }

  function setupDijkstra(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    legend(fig, [['current', '正在處理的地方'], ['done', '距離已經確定'], ['compare', '正在檢查的路'], ['tree', '目前最短路徑用到的路']]);
    const NS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 530 270');
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', '一張有六個地點、九條道路的地圖，每條路上標示著距離');
    const mk = (tag, attrs, parent) => {
      const e = document.createElementNS(NS, tag);
      Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v));
      parent.append(e);
      return e;
    };
    const edgeEls = DJ_EDGES.map(([u, v, w]) => {
      const g = mk('g', { class: 'edge' }, svg);
      const a = DJ_NODES[u], b = DJ_NODES[v];
      mk('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y }, g);
      mk('text', { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }, g).textContent = w;
      return g;
    });
    const nodeEls = DJ_NODES.map((p) => {
      const g = mk('g', { class: 'node' }, svg);
      mk('circle', { cx: p.x, cy: p.y, r: 21 }, g);
      mk('text', { class: 'name', x: p.x, y: p.y }, g).textContent = p.id;
      const d = mk('text', { class: 'dist', x: p.x, y: p.y < 100 ? p.y - 31 : p.y + 41 }, g);
      return { g, d };
    });
    const tableWrap = el('div', 'table-wrap');
    const table = el('table', 'dist-table');
    const thead = el('tr'), rowD = el('tr'), rowP = el('tr');
    thead.append(el('th', null, '地點'));
    rowD.append(el('td', null, '目前最短距離'));
    rowP.append(el('td', null, '從哪裡過來'));
    const dCells = [], pCells = [];
    DJ_NODES.forEach((p) => {
      thead.append(el('th', null, p.id));
      dCells.push(rowD.appendChild(el('td')));
      pCells.push(rowP.appendChild(el('td')));
    });
    table.append(thead, rowD, rowP);
    tableWrap.append(table);
    stage.replaceChildren(svg, tableWrap);

    const player = new Player(fig, (f) => {
      const tree = new Set();
      f.prev.forEach((p, v) => {
        if (p < 0) return;
        const e = DJ_EDGES.findIndex(([a, b]) => (a === p && b === v) || (a === v && b === p));
        tree.add(e);
      });
      edgeEls.forEach((g, e) => g.setAttribute('class', 'edge' + (tree.has(e) ? ' tree' : '') + (e === f.edge ? ' active' : '')));
      nodeEls.forEach(({ g, d }, k) => {
        g.setAttribute('class', 'node' + (k === f.current ? ' current' : f.done[k] ? ' done' : ''));
        d.textContent = f.dist[k] === Infinity ? '∞' : f.dist[k];
        dCells[k].textContent = f.dist[k] === Infinity ? '∞' : f.dist[k];
        dCells[k].className = k === f.changed ? 'changed' : '';
        pCells[k].textContent = f.prev[k] >= 0 ? name(f.prev[k]) : '—';
      });
    });

    const select = el('select');
    DJ_NODES.forEach((p, k) => { const o = el('option', null, p.id); o.value = k; select.append(o); });
    const field = el('label', 'viz-field');
    field.append(el('span', null, '出發點'), select);
    select.addEventListener('change', () => player.load(dijkstraFrames(+select.value)));
    player.extra.append(field);
    player.load(dijkstraFrames(0));
  }

  /* ------------------------------------------------------------------ */
  /* 成長速度比較（Big-O）                                               */
  /* ------------------------------------------------------------------ */
  const LOG2_10 = Math.log10(2);
  const GROWTH = [
    ['O(1)', () => 0],
    ['O(log n)', (n) => Math.log10(Math.log2(n))],
    ['O(n)', (n) => Math.log10(n)],
    ['O(n log n)', (n) => Math.log10(n * Math.log2(n))],
    ['O(n²)', (n) => 2 * Math.log10(n)],
    ['O(2ⁿ)', (n) => n * LOG2_10],
  ];

  function formatOps(lg) {
    if (lg < 15) return `約 ${Math.round(10 ** lg).toLocaleString('zh-TW')} 步`;
    return `約 10 的 ${Math.floor(lg).toLocaleString('zh-TW')} 次方步`;
  }

  function formatTime(t) {
    // t：以 10 為底的「秒數」對數。假設每秒可以做一億（10⁸）個基本動作。
    if (t < -6) return '一眨眼都不到';
    if (t < -3) return '不到 1 毫秒';
    if (t < 0) return `約 ${Math.max(1, Math.round(10 ** t * 1000))} 毫秒`;
    if (t > 17.64) return '比宇宙目前的年齡還要久';
    const s = 10 ** t;
    if (s < 60) return `約 ${s < 10 ? s.toFixed(1) : Math.round(s)} 秒`;
    if (s < 3600) return `約 ${Math.round(s / 60)} 分鐘`;
    if (s < 86400) return `約 ${Math.round(s / 3600)} 小時`;
    if (s < 31557600) return `約 ${Math.round(s / 86400)} 天`;
    const y = s / 31557600;
    if (y < 1e4) return `約 ${Math.round(y).toLocaleString('zh-TW')} 年`;
    if (y < 1e8) return `約 ${Math.round(y / 1e4).toLocaleString('zh-TW')} 萬年`;
    return `約 ${(y / 1e8).toFixed(1)} 億年`;
  }

  function setupGrowth(fig) {
    const stage = fig.querySelector('.viz-stage');
    const STEPS = [10, 100, 1000, 10000, 100000, 1000000];
    const control = el('label', 'growth-control');
    const slider = el('input');
    slider.type = 'range';
    slider.min = '0';
    slider.max = String(STEPS.length - 1);
    slider.value = '2';
    slider.setAttribute('aria-label', '資料量 n');
    const out = el('output');
    control.append(el('span', null, '資料量'), slider, out);

    const rows = GROWTH.map(([label]) => {
      const row = el('div', 'growth-row');
      const track = el('div', 'growth-track'), fill = el('div', 'growth-fill');
      track.append(fill);
      const meta = el('div', 'growth-meta'), ops = el('span'), time = el('span');
      meta.append(ops, time);
      row.append(el('span', 'growth-name', label), track, meta);
      return { row, fill, ops, time };
    });
    stage.replaceChildren(control, ...rows.map((r) => r.row));

    const update = () => {
      const n = STEPS[+slider.value];
      out.textContent = `n = ${n.toLocaleString('zh-TW')}`;
      GROWTH.forEach(([, fn], k) => {
        const lg = fn(n), r = rows[k];
        const pct = (lg / 12) * 100;
        r.fill.style.width = `${Math.max(1.5, Math.min(100, pct))}%`;
        r.row.classList.toggle('overflow', pct > 100);
        r.ops.textContent = formatOps(lg);
        r.time.textContent = formatTime(lg - 8);
      });
    };
    slider.addEventListener('input', update);
    update();
  }

  /* ------------------------------------------------------------------ */
  V.bars = barsRenderer;

  const SAMPLE = [5, 1, 4, 2, 8, 7, 3, 6];
  Object.keys(SORTS).forEach((name) => {
    V.register(name, (f) => setupSort(f, name), () => [SORTS[name](SAMPLE), SORTS[name]([3, 3, 1]), SORTS[name]([1])]);
  });
  V.register('binary-search', setupBinary, () => [binaryFrames([1, 3, 5, 7, 9, 11], 7), binaryFrames([1, 3, 5], 4)]);
  V.register('bfs', setupBfs, () => bfsFrames({ cols: 5, rows: 3, walls: new Set([2, 7]), start: 0, end: 14 }));
  V.register('dijkstra', setupDijkstra, () => DJ_NODES.map((_, k) => dijkstraFrames(k)));
  V.register('growth', setupGrowth, () => [[{ msg: formatTime(3) + formatOps(5) }]]);

  /* 所有 script（包含 assets/viz/*.js）都載入之後，才把圖解接上去。 */
  const init = () => {
    document.querySelectorAll('figure.viz[data-viz]').forEach((fig) => {
      const entry = REGISTRY[fig.dataset.viz];
      if (!entry) { console.warn(`[AlgoViz] 找不到圖解：${fig.dataset.viz}`); return; }
      try {
        entry.setup(fig, V);
        fig.classList.add('viz-ready');
      } catch (error) {
        console.error(`[AlgoViz] ${fig.dataset.viz} 初始化失敗`, error);
        fig.classList.add('viz-error');
      }
    });
  };
  if (document.readyState === 'complete') init();
  else document.addEventListener('DOMContentLoaded', init);
})();
