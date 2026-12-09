/*
 * 第 10 章 基本資料結構 — 互動圖解
 *
 *   ch10-matrix-layout  矩陣在記憶體裡怎麼排：列優先與行優先
 *   ch10-stack          用陣列做的堆疊：push、pop、上溢與下溢
 *   ch10-queue          用環狀陣列做的佇列：head、tail 繞回開頭
 *   ch10-linked-list    有哨兵的雙向鏈結串列：插入、搜尋、刪除時每個指標怎麼改
 *   ch10-lcrs           左孩子右兄弟：把孩子數量不固定的樹，改成每個節點只有兩個指標
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                        */
  /* ------------------------------------------------------------------ */
  // 在 .viz-stage 裡再放一個子舞台（同一個圖解放兩種畫法時使用）
  const subStage = (stage, caption) => {
    if (caption) stage.append(V.el('p', 'fine', caption));
    const d = V.el('div', 'viz-stage');
    stage.append(d);
    return d;
  };
  const numberBox = (value) => {
    const box = V.el('input');
    box.type = 'number';
    box.min = '0';
    box.max = '99';
    box.value = String(value);
    return box;
  };
  const readNumber = (box) => {
    const v = parseInt(box.value, 10);
    return Number.isNaN(v) ? V.rand(1, 99) : Math.max(0, Math.min(99, v));
  };
  const selectBox = (pairs, value) => {
    const s = V.el('select');
    pairs.forEach(([v, label]) => {
      const o = V.el('option', null, label);
      o.value = v;
      s.append(o);
    });
    s.value = value;
    return s;
  };
  // 載入整段操作紀錄，跳到「這一次操作」的第一步，然後自動播放
  const playFrom = (player, frames, start) => {
    player.load(frames);
    if (start > 0) player.go(start);
    if (start >= 0 && start < frames.length - 1) player.play();
  };

  /* ------------------------------------------------------------------ */
  /* ch10-matrix-layout：列優先與行優先                                   */
  /* ------------------------------------------------------------------ */
  function layoutFrames(grid, mode) {
    const R = grid.length, C = grid[0].length, N = R * C, F = [];
    const rowMajor = mode === 'row';
    const line = rowMajor ? 2 : 4;
    const where = (k) => (rowMajor ? [Math.floor(k / C), k % C] : [k % R, Math.floor(k / R)]);
    const mem = Array(N).fill(null);
    const snap = (upto, hot, msg) => {
      const states = {}, memStates = {}, memMarks = {};
      for (let t = 0; t <= upto; t++) {
        const [r, c] = where(t);
        const s = t === upto && hot ? 'key' : 'visited';
        states[`${r},${c}`] = s;
        memStates[t] = s;
        memMarks[t] = `${r},${c}`;
      }
      F.push({ line, grid, mem: mem.slice(), states, memStates, memMarks, msg });
    };

    snap(-1, false, rowMajor
      ? `上面是一個 ${R} 列 × ${C} 行的矩陣 A，下面是一整排連續的記憶體。記憶體只有「一排」，所以要先決定二維的格子用什麼順序排進去。這裡用列優先（row-major）：先把第 0 列從左到右放完，再放第 1 列，依此類推。`
      : `上面是一個 ${R} 列 × ${C} 行的矩陣 A，下面是一整排連續的記憶體。這次改用行優先（column-major）：先把第 0 行由上到下放完，再放第 1 行，依此類推。`);
    for (let k = 0; k < N; k++) {
      const [r, c] = where(k);
      const v = grid[r][c];
      mem[k] = v;
      let msg;
      if (k === 0) {
        msg = `A[0][0] = ${v} 是第一個元素，放在記憶體的最開頭，也就是第 0 格。`;
      } else if (rowMajor) {
        const turn = c === 0 ? `第 ${r - 1} 列放完了，換第 ${r} 列。` : '';
        msg = `${turn}A[${r}][${c}] = ${v} 放進記憶體的第 ${k} 格：它前面有 ${r} 整列（每列 ${C} 個），再加上同一列左邊的 ${c} 個，所以位置是 ${r} × ${C} + ${c} = ${k}。`;
      } else {
        const turn = r === 0 ? `第 ${c - 1} 行放完了，換第 ${c} 行。` : '';
        msg = `${turn}A[${r}][${c}] = ${v} 放進記憶體的第 ${k} 格：它前面有 ${c} 整行（每行 ${R} 個），再加上同一行上面的 ${r} 個，所以位置是 ${c} × ${R} + ${r} = ${k}。`;
      }
      snap(k, true, msg);
    }
    // 最後示範反過來「用公式直接找到位置」
    const tr = R - 1, tc = Math.min(1, C - 1);
    const pos = rowMajor ? tr * C + tc : tc * R + tr;
    const states = {}, memStates = {}, memMarks = {};
    for (let t = 0; t < N; t++) {
      const [r, c] = where(t);
      states[`${r},${c}`] = 'visited';
      memStates[t] = 'visited';
      memMarks[t] = `${r},${c}`;
    }
    states[`${tr},${tc}`] = 'found';
    memStates[pos] = 'found';
    const formula = rowMajor ? `${tr} × ${C} + ${tc} = ${pos}` : `${tc} × ${R} + ${tr} = ${pos}`;
    F.push({
      line, grid, mem: mem.slice(), states, memStates, memMarks,
      msg: `全部 ${N} 個數字都排好了。反過來，想讀 A[${tr}][${tc}] 的時候不需要一格一格找，只要算 ${formula}，就能直接跳到第 ${pos} 格拿到 ${grid[tr][tc]}。這就是陣列能在 O(1) 時間讀取任何位置的原因。`,
    });
    return F;
  }

  function setupLayout(fig) {
    const R = 3, C = 4;
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['key', '正在搬進記憶體的元素'], ['visited', '已經搬好的元素'], ['found', '用公式直接找到的位置']]);
    const top = subStage(stage, `矩陣 A（${R} 列 × ${C} 行）`);
    const bottom = subStage(stage, '記憶體（一整排連續的格子；格子下方的小字，是它來自矩陣的第幾列、第幾行）');
    const drawGrid = V.matrix(top, {
      rowLabels: V.span(0, R - 1).map((r) => `第 ${r} 列`),
      colLabels: V.span(0, C - 1).map((c) => `第 ${c} 行`),
      corner: 'A',
    });
    const drawMem = V.cells(bottom);
    const player = new V.Player(fig, (f) => {
      drawGrid(f);
      drawMem({ cells: f.mem, states: f.memStates, marks: f.memMarks });
    });
    let grid = [];
    const mode = selectBox([['row', '列優先（row-major）'], ['col', '行優先（column-major）']], 'row');
    const newGrid = () => { grid = V.span(1, R).map(() => V.span(1, C).map(() => V.rand(10, 99))); };
    const run = () => player.load(layoutFrames(grid, mode.value));
    mode.addEventListener('change', run);
    player.extra.append(V.field('排法', mode), V.button('換一組數字', () => { newGrid(); run(); }));
    newGrid();
    run();
  }

  /* ------------------------------------------------------------------ */
  /* ch10-stack：用陣列做的堆疊                                           */
  /* ------------------------------------------------------------------ */
  // ops：[['push', x], ['pop'], ...]。top 是最上面那個元素的位置，空的時候是 −1。
  function stackFrames(cap, ops) {
    const data = Array(cap).fill(null), F = [];
    let top = -1;
    const snap = (o) => {
      const states = {}, marks = {};
      for (let k = top + 1; k < cap; k++) if (data[k] != null) states[k] = 'dim';
      if (top >= 0) marks[top] = 'top';
      F.push({ op: o.op, line: o.line, msg: o.msg, cells: data.slice(), states: Object.assign(states, o.states), marks });
    };
    snap({ op: -1, line: 0, msg: `這是一個最多可以放 ${cap} 個數字的堆疊（stack），底下用一個長度 ${cap} 的陣列來存。top 記錄「最上面那個元素」在第幾格；現在堆疊是空的，所以 top = −1，還沒有指著任何一格。試著放幾個數字進去吧。` });
    ops.forEach(([kind, x], op) => {
      if (kind === 'push') {
        if (top === cap - 1) {
          snap({ op, line: 3, states: { [cap - 1]: 'bad' }, msg: `想放進 ${x}，但 top = ${top}，已經是陣列的最後一格 len(self.data) − 1 了。堆疊滿了，這種情況叫做上溢（overflow），程式丟出 OverflowError，堆疊本身什麼都沒變。實際的程式也可以改成換一個更大的陣列再繼續。` });
          return;
        }
        snap({ op, line: 2, msg: `準備放進 ${x}。先檢查還有沒有空位：top = ${top}，還不等於最後一格的位置 ${cap - 1}，可以放。` });
        top++;
        const old = data[top];
        snap({ op, line: 4, states: { [top]: 'compare' }, msg: `top 加一，變成 ${top}，指著下一個空位。${old != null ? `這一格裡還留著之前被拿出去的 ${old}，等一下會直接被蓋掉，不需要先清乾淨。` : ''}` });
        data[top] = x;
        snap({ op, line: 5, states: { [top]: 'key' }, msg: `把 ${x} 寫進第 ${top} 格。現在堆疊裡有 ${top + 1} 個數字，最上面的是 ${x}。整個過程只動了 top 和一格陣列，不管堆疊裡有多少東西，都是 O(1)。` });
      } else {
        if (top === -1) {
          snap({ op, line: 8, states: { 0: 'bad' }, msg: '想拿出一個數字，但 top = −1，堆疊是空的。這種情況叫做下溢（underflow）。沒有東西可以拿，所以程式丟出 IndexError，而不是把陣列裡殘留的舊值當成答案。' });
          return;
        }
        snap({ op, line: 7, msg: `準備拿出最上面的數字。top = ${top}，不是 −1，堆疊裡有東西。` });
        const y = data[top];
        top--;
        snap({ op, line: 9, states: { [top + 1]: 'found' }, msg: `top 減一，變成 ${top}。原本最上面的 ${y} 在第 ${top + 1} 格，也就是現在的 top + 1，它就是這次要拿出去的數字。` });
        snap({ op, line: 10, msg: `回傳 self.data[${top} + 1]，也就是 ${y}。最後放進去的最先出來，這就是「後進先出（LIFO）」。${y} 其實還留在陣列裡（淡淡的那一格），但它已經不屬於堆疊，下一次 push 會直接把它蓋掉。${top >= 0 ? `現在最上面的是 ${data[top]}。` : '堆疊又變成空的了。'}` });
      }
    });
    return F;
  }

  function setupStack(fig) {
    const cap = V.narrow() ? 5 : 6;
    const player = V.mount(fig, (stage) => V.cells(stage), [
      ['key', '剛放進去的數字'], ['found', '正要被拿出來的數字'], ['bad', '上溢或下溢'], ['dim', '已經拿出去、只是還沒被蓋掉的舊值'],
    ]);
    let ops = [];
    const box = numberBox(V.rand(1, 99));
    const run = (fromStart) => {
      const F = stackFrames(cap, ops);
      playFrom(player, F, fromStart ? 0 : F.findIndex((f) => f.op === ops.length - 1));
    };
    const demo = () => {
      ops = [];
      for (let k = 0; k <= cap; k++) ops.push(['push', V.rand(1, 99)]);
      for (let k = 0; k <= cap; k++) ops.push(['pop']);
      run(true);
    };
    player.extra.append(
      V.field('數字', box),
      V.button('放進（push）', () => { ops.push(['push', readNumber(box)]); box.value = String(V.rand(1, 99)); run(false); }),
      V.button('拿出（pop）', () => { ops.push(['pop']); run(false); }),
      V.button('清空重來', () => { ops = []; run(true); }),
      V.button('示範：上溢與下溢', demo),
    );
    run(true);
  }

  /* ------------------------------------------------------------------ */
  /* ch10-queue：環狀陣列做的佇列                                         */
  /* ------------------------------------------------------------------ */
  // ops：[['enq', x], ['deq'], ...]。head 是最前面的元素，tail 是下一個空位，size 是目前的個數。
  function queueFrames(cap, ops) {
    const data = Array(cap).fill(null), F = [];
    let head = 0, tail = 0, size = 0;
    const list = () => V.span(0, size - 1).map((k) => data[(head + k) % cap]);
    const snap = (o) => {
      const states = {}, marks = {};
      for (let k = 0; k < cap; k++) {
        if ((k - head + cap) % cap < size) states[k] = 'visited';
        else if (data[k] != null) states[k] = 'dim';
      }
      marks[head] = 'head';
      marks[tail] = tail === head ? 'head tail' : 'tail';
      F.push({ op: o.op, line: o.line, msg: o.msg, cells: data.slice(), states: Object.assign(states, o.states), marks, edge: o.edge || {} });
    };
    snap({ op: -1, line: 0, msg: `這是一個用環狀陣列（circular array）做成的佇列（queue），一共有 ${cap} 格，最後一格的下一格就是第 0 格。head 指著排在最前面、下一個要離開的元素；tail 指著下一個新元素要放進去的空位。現在佇列是空的，head 和 tail 都在第 0 格。` });
    ops.forEach(([kind, x], op) => {
      if (kind === 'enq') {
        if (size === cap) {
          snap({ op, line: 3, states: { [tail]: 'bad' }, msg: `想放進 ${x}，但 size = ${cap}，每一格都滿了（tail 繞了一圈，追上了 head）。這是上溢（overflow），程式丟出 OverflowError，佇列本身什麼都沒變。` });
          return;
        }
        snap({ op, line: 2, msg: `準備把 ${x} 排進佇列。先檢查：size = ${size}，還沒到陣列長度 ${cap}，可以放。` });
        const old = data[tail];
        data[tail] = x;
        snap({ op, line: 4, states: { [tail]: 'key' }, msg: `把 ${x} 放進 tail 指著的第 ${tail} 格。${old != null ? `這格原本留著已經離開佇列的 ${old}，直接蓋掉就好。` : ''}` });
        const from = tail;
        tail = (tail + 1) % cap;
        snap({
          op, line: 5, states: { [from]: 'key' }, edge: { [from]: 'active' },
          msg: tail === 0
            ? `tail 往前走一格：(${from} + 1) % ${cap} = 0。tail 從最後一格繞回了第 0 格，陣列的頭和尾就這樣接成一個圈，這正是 % 的用處。`
            : `tail 往前走一格，變成 (${from} + 1) % ${cap} = ${tail}，指著下一個新元素要放的空位。`,
        });
        size++;
        snap({ op, line: 6, states: { [from]: 'key' }, msg: `size 加一，變成 ${size}。佇列裡從前到後是 ${list().join('、')}。整個 enqueue 只動了一格陣列和兩個數字，是 O(1)。` });
      } else {
        if (size === 0) {
          snap({ op, line: 9, states: { [head]: 'bad' }, msg: '想從佇列拿出一個元素，但 size = 0，佇列是空的。這是下溢（underflow），沒有東西可以拿，程式丟出 IndexError。' });
          return;
        }
        snap({ op, line: 8, msg: `準備從佇列的最前面拿出一個元素。先檢查：size = ${size}，不是 0，可以拿。` });
        const y = data[head];
        snap({ op, line: 10, states: { [head]: 'found' }, msg: `排在最前面的是 head 指著的第 ${head} 格：${y}。先把它記在 x 裡。` });
        const from = head;
        head = (head + 1) % cap;
        snap({
          op, line: 11, states: { [from]: 'found' }, edge: { [from]: 'active' },
          msg: head === 0
            ? `head 往前走一格：(${from} + 1) % ${cap} = 0，也從最後一格繞回了第 0 格。`
            : `head 往前走一格，變成 (${from} + 1) % ${cap} = ${head}，指著新的排頭。`,
        });
        size--;
        snap({ op, line: 12, states: { [from]: 'found' }, msg: `size 減一，變成 ${size}。` });
        snap({ op, line: 13, msg: `回傳 x = ${y}。最早進來的最先離開，這就是「先進先出（FIFO）」。${size ? `佇列裡還有 ${size} 個：${list().join('、')}。` : '佇列又變成空的了，head 和 tail 指著同一格。'}注意我們完全沒有搬動其他元素，只是讓 head 往前走，所以是 O(1)。` });
      }
    });
    return F;
  }

  function ringSpec(cap) {
    const cx = 180, cy = 150, rad = 108, nodes = [];
    for (let k = 0; k < cap; k++) {
      const ang = ((-90 - 180 / cap + (360 * k) / cap) * Math.PI) / 180;
      const x = Math.round(cx + rad * Math.cos(ang)), y = Math.round(cy + rad * Math.sin(ang));
      nodes.push({ id: 's' + k, x, y, label: '', sub: y < cy ? 'above' : 'below' });
    }
    const edges = nodes.map((_, k) => ({ u: 's' + k, v: 's' + ((k + 1) % cap), directed: true }));
    return { width: 360, height: 300, nodes, edges, r: 21, label: `由 ${cap} 格排成一圈的陣列，每一格的箭頭指向下一格，最後一格指回第 0 格` };
  }

  function setupQueue(fig) {
    const cap = 8;
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['visited', '在佇列裡的元素'], ['key', '剛放進來的元素'], ['found', '正要離開的元素'],
      ['bad', '上溢或下溢'], ['active', 'head 或 tail 剛剛走過的箭頭'], ['dim', '已經離開、只是還沒被蓋掉的舊值'],
    ]);
    const ringStage = subStage(stage, '把陣列的頭尾接起來，看成一個圈：');
    const cellStage = subStage(stage, '實際在記憶體裡，它還是一排普通的陣列：');
    const drawRing = V.graph(ringStage, ringSpec(cap));
    const svg = ringStage.querySelector('svg');
    if (svg) svg.style.maxWidth = '360px';
    const drawCells = V.cells(cellStage);
    const player = new V.Player(fig, (f) => {
      const node = {}, nodeLabel = {}, nodeSub = {};
      for (let k = 0; k < cap; k++) {
        node['s' + k] = f.states[k] || '';
        nodeLabel['s' + k] = f.cells[k] == null ? '' : String(f.cells[k]);
        nodeSub['s' + k] = f.marks[k] ? `${k}・${f.marks[k]}` : String(k);
      }
      drawRing({ node, nodeLabel, nodeSub, edge: f.edge });
      drawCells(f);
    });
    let ops = [];
    const box = numberBox(V.rand(1, 99));
    const run = (fromStart) => {
      const F = queueFrames(cap, ops);
      playFrom(player, F, fromStart ? 0 : F.findIndex((f) => f.op === ops.length - 1));
    };
    const demo = () => {
      ops = [];
      for (let k = 0; k < 5; k++) ops.push(['enq', V.rand(1, 99)]);
      for (let k = 0; k < 3; k++) ops.push(['deq']);
      for (let k = 0; k < 7; k++) ops.push(['enq', V.rand(1, 99)]);
      run(true);
    };
    player.extra.append(
      V.field('數字', box),
      V.button('排進佇列（enqueue）', () => { ops.push(['enq', readNumber(box)]); box.value = String(V.rand(1, 99)); run(false); }),
      V.button('離開佇列（dequeue）', () => { ops.push(['deq']); run(false); }),
      V.button('清空重來', () => { ops = []; run(true); }),
      V.button('示範：繞一圈直到上溢', demo),
    );
    run(true);
  }

  /* ------------------------------------------------------------------ */
  /* ch10-linked-list：有哨兵的雙向鏈結串列                               */
  /* ------------------------------------------------------------------ */
  const LL = { gap: 88, y: 112, x0: 44, floatY: 210, h: 262 };

  // 把串列（不含哨兵）變成「指標表」：row 是畫在同一排的節點，float 是暫時懸空的節點
  function llState(list) {
    const row = ['S', ...list.map((e) => e.id)];
    const label = { S: 'S' }, next = {}, prev = {};
    list.forEach((e) => { label[e.id] = String(e.key); });
    row.forEach((id, k) => {
      next[id] = row[(k + 1) % row.length];
      prev[id] = row[(k - 1 + row.length) % row.length];
    });
    return { row, label, next, prev, float: {} };
  }

  // 依照目前的指標產生一個 frame（包含圖的形狀 spec）
  function llView(st, o) {
    const pos = {};
    st.row.forEach((id, k) => { pos[id] = { x: LL.x0 + LL.gap * k, y: LL.y }; });
    Object.keys(st.float).forEach((id) => { pos[id] = st.float[id]; });
    const ids = Object.keys(pos);
    const width = Math.max(420, Math.max(...ids.map((id) => pos[id].x)) + 56);
    const nodes = ids.map((id) => ({ id, x: pos[id].x, y: pos[id].y, label: st.label[id], sub: pos[id].y > LL.y ? 'below' : 'above' }));
    const edges = [], edge = {};
    ids.forEach((u) => {
      ['next', 'prev'].forEach((kind) => {
        const v = st[kind][u];
        if (v == null || v === u || !pos[v]) return;
        const a = pos[u], b = pos[v];
        const dx = b.x - a.x, dy = b.y - a.y;
        const steps = Math.round(Math.abs(dx) / LL.gap);
        const forward = kind === 'next' ? dx > 0 : dx < 0;
        let mag;
        if (dy !== 0) mag = 14;
        else if (steps >= 2) mag = Math.min(124, (14 * steps * steps) / (steps - 1));
        else mag = forward ? 16 : 44;
        // next 一律畫在上方、prev 一律畫在下方
        const sgn = dx < 0 ? -1 : 1;
        const bend = Math.round(kind === 'next' ? -sgn * mag : sgn * mag);
        const key = `${u}>${v}:${kind}`;
        if (o.edge && o.edge[key]) edge[edges.length] = o.edge[key];
        else if (o.dimNode === u) edge[edges.length] = 'dim';
        edges.push({ u, v, directed: true, bend });
      });
    });
    const nodeSub = { S: '哨兵' };
    if (st.next.S === 'S') nodeSub.S = '哨兵（指向自己）';
    return {
      line: o.line,
      msg: o.msg,
      spec: { width, height: LL.h, nodes, edges, r: 20, label: '雙向鏈結串列：上方的弧線是 next 指標，下方的弧線是 prev 指標' },
      node: o.node || {},
      edge,
      nodeSub,
    };
  }

  const llKeys = (st) => st.row.slice(1).map((id) => st.label[id]);
  const llName = (st, id) => (id === 'S' ? '哨兵 S' : `節點 ${st.label[id]}`);

  function llIntro(list) {
    const st = llState(list);
    const keys = llKeys(st);
    return [llView(st, {
      line: 0,
      msg: `S 是哨兵（sentinel）：一個不放資料、永遠都在的節點。它的 next 指向第一個節點、prev 指向最後一個節點，讓整個串列接成一個圈。上方的弧線是 next，下方的弧線是 prev。${keys.length ? `現在串列從頭到尾是 ${keys.join(' → ')}。` : '現在串列是空的。'}`,
    })];
  }

  function llInsertFrames(list, key, atFront, x) {
    const F = [], st = llState(list), n = list.length;
    const nm = (id) => llName(st, id);
    const p = atFront ? 'S' : st.prev.S, s = st.next[p];
    st.label[x] = String(key);
    // 接在最後面時，新節點直接放在它最後的位置；否則先懸空放在 p 和 s 的中間下方
    st.float[x] = s === 'S' ? { x: LL.x0 + LL.gap * (n + 1), y: LL.y } : { x: LL.x0 + LL.gap * (st.row.indexOf(p) + 0.5), y: LL.floatY };
    const hot = { [x]: 'key' };
    F.push(llView(st, { line: 2, node: hot, msg: `x = Node(${key})：準備一個新的節點，裡面放 ${key}，要把它接在 ${nm(p)} 的後面，也就是串列的${atFront ? '最前面' : '最後面'}。${n === 0 ? '現在串列是空的，只有哨兵 S，它的 next 和 prev 都指向自己。' : ''}新節點的 next 和 prev 都還沒有指向任何地方。` }));
    st.next[x] = s;
    F.push(llView(st, { line: 3, node: hot, edge: { [`${x}>${s}:next`]: 'active' }, msg: `第一步：新節點的 next 指向 ${nm(p)} 原本的下一個，也就是 ${nm(s)}。到目前為止，原本的串列一個指標都還沒改，就算在這裡停下來，串列也還是完好的。` }));
    st.prev[x] = p;
    F.push(llView(st, { line: 4, node: hot, edge: { [`${x}>${p}:prev`]: 'active' }, msg: `第二步：新節點的 prev 指向 ${nm(p)}。新節點已經知道自己的前後鄰居是誰了，接下來換鄰居們認識它。` }));
    const before = st.prev[s];
    st.prev[s] = x;
    F.push(llView(st, { line: 5, node: hot, edge: { [`${s}>${x}:prev`]: 'active' }, msg: `第三步：p.next 是 ${nm(s)}，它的 prev 原本指著 ${nm(before)}${s === before ? '（也就是自己）' : ''}，現在改成指向新節點 ${key}。` }));
    st.next[p] = x;
    F.push(llView(st, { line: 6, node: hot, edge: { [`${p}>${x}:next`]: 'active' }, msg: `第四步：${nm(p)} 的 next 改成指向新節點 ${key}。從哨兵出發往後走的人，現在會${atFront ? '第一個就' : '在最後'}遇到 ${key}。` }));
    st.row.splice(st.row.indexOf(p) + 1, 0, x);
    delete st.float[x];
    F.push(llView(st, { line: 7, node: hot, msg: `完成，回傳新節點！不管串列原本有多長，插入都只改了 4 個指標，所以是 O(1)。現在從頭到尾是 ${llKeys(st).join(' → ')}。因為有哨兵，插在最前面、最後面，或是插進空的串列，用的都是同一段程式碼，不必另外處理「串列是空的」這種邊界情況。` }));
    return F;
  }

  // 搜尋：把每一步加進 F，回傳找到的節點 id（找不到回傳 null）
  function llSearch(st, key, F) {
    const nm = (id) => llName(st, id);
    let x = st.next.S;
    if (x === 'S') {
      F.push(llView(st, { line: 10, node: { S: 'bad' }, msg: `要找 ${key}。串列是空的，x = self.nil.next 一開始就是哨兵自己，while 的條件不成立，馬上就知道 ${key} 不在串列裡。` }));
      return null;
    }
    F.push(llView(st, { line: 9, node: { [x]: 'compare' }, msg: `要找 ${key}。x = self.nil.next：從哨兵的下一個，也就是 ${nm(x)} 開始，沿著 next 一個一個往後看。` }));
    const seen = [];
    let count = 0;
    while (x !== 'S') {
      count++;
      const node = {};
      seen.forEach((id) => { node[id] = 'visited'; });
      if (st.label[x] === String(key)) {
        node[x] = 'found';
        F.push(llView(st, { line: 12, node, msg: `${nm(x)} 的 key 就是 ${key}，while 停下來，回傳這個節點：找到了！從前面數過來，一共看了 ${count} 個節點。最壞的情況要把整個串列看完，所以搜尋是 O(n)。` }));
        return x;
      }
      node[x] = 'compare';
      const nx = st.next[x];
      F.push(llView(st, { line: 11, node, msg: `${nm(x)} 的 key 是 ${st.label[x]}，不是 ${key}，執行 x = x.next 走到下一個${nx === 'S' ? '，下一個已經是哨兵 S 了' : `：${nm(nx)}`}。` }));
      seen.push(x);
      x = nx;
    }
    const node = { S: 'bad' };
    seen.forEach((id) => { node[id] = 'visited'; });
    F.push(llView(st, { line: 12, node, msg: `x 又回到了哨兵 S，代表 ${count} 個節點全部看過了，${key} 不在串列裡，所以 search 回傳 self.nil（也就是 S），意思就是「找不到」。有了哨兵，迴圈只要檢查「是不是回到 S」，不必另外擔心走到空指標。` }));
    return null;
  }

  function llSearchFrames(list, key) {
    const F = [];
    llSearch(llState(list), key, F);
    return F;
  }

  function llDeleteFrames(list, key) {
    const F = [], st = llState(list);
    const nm = (id) => llName(st, id);
    const x = llSearch(st, key, F);
    if (!x) return F;
    const p = st.prev[x], s = st.next[x];
    st.next[p] = s;
    F.push(llView(st, { line: 14, node: { [x]: 'current' }, edge: { [`${p}>${s}:next`]: 'active' }, msg: `要刪掉 ${key}。第一步 x.prev.next = x.next：讓它前面的 ${nm(p)} 的 next 跳過它，直接指向後面的 ${nm(s)}${p === s ? '，也就是指回自己' : ''}。` }));
    st.prev[s] = p;
    F.push(llView(st, { line: 15, node: { [x]: 'current' }, edge: { [`${s}>${p}:prev`]: 'active' }, msg: `第二步 x.next.prev = x.prev：讓後面的 ${nm(s)} 的 prev 指回 ${nm(p)}。現在不論從前面還是從後面走，都不會再經過 ${key} 了。` }));
    const idx = st.row.indexOf(x);
    st.row.splice(idx, 1);
    st.float[x] = { x: LL.x0 + LL.gap * (idx - 0.5), y: LL.floatY };
    const keys = llKeys(st);
    F.push(llView(st, { line: 0, node: { [x]: 'dim' }, dimNode: x, msg: `${key} 已經離開串列了。它自己的 next、prev 其實還指著舊鄰居，但已經沒有任何節點指向它；在 Python 這種會自動回收記憶體的語言裡，它很快就會被清掉。刪除本身只改了 2 個指標，是 O(1)，真正花時間的是前面的搜尋。現在串列是 ${keys.length ? keys.join(' → ') : '空的'}。` }));
    return F;
  }

  function setupLinkedList(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['key', '新的節點'], ['compare', '搜尋時正在看的節點'], ['visited', '已經看過的節點'], ['found', '找到了'], ['current', '正要被刪除的節點'], ['active', '剛剛改過的指標']]);
    const sub = subStage(stage);
    let draw = null, lastSpec = '';
    const player = new V.Player(fig, (f) => {
      const spec = JSON.stringify(f.spec);
      if (spec !== lastSpec) {
        lastSpec = spec;
        draw = V.graph(sub, f.spec);
        const svg = sub.querySelector('svg');
        if (svg) svg.style.maxWidth = '660px';
      }
      draw(f);
    });
    const maxLen = V.narrow() ? 5 : 7;
    let list = [], uid = 0;
    const box = numberBox(V.rand(1, 99));
    const fresh = () => {
      list = [];
      const used = new Set();
      while (list.length < 4) {
        const k = V.rand(1, 99);
        if (!used.has(k)) { used.add(k); list.push({ id: 'n' + ++uid, key: k }); }
      }
      player.load(llIntro(list));
    };
    const insert = (front) => {
      if (list.length >= maxLen) {
        player.load([llView(llState(list), { line: 0, msg: `畫面已經放不下更多節點了（最多 ${maxLen} 個）。先刪除幾個，再來插入吧。` })]);
        return;
      }
      const e = { id: 'n' + ++uid, key: readNumber(box) };
      const F = llInsertFrames(list, e.key, front, e.id);
      list = front ? [e, ...list] : [...list, e];
      box.value = String(V.rand(1, 99));
      playFrom(player, F, 0);
    };
    const pickKey = () => {
      const k = readNumber(box);
      box.value = String(k);
      return k;
    };
    player.extra.append(
      V.field('數字', box),
      V.button('從前面插入', () => insert(true)),
      V.button('從後面插入', () => insert(false)),
      V.button('搜尋', () => playFrom(player, llSearchFrames(list, pickKey()), 0)),
      V.button('刪除', () => {
        const k = pickKey();
        const F = llDeleteFrames(list, k);
        const idx = list.findIndex((e) => e.key === k);
        if (idx >= 0) list.splice(idx, 1);
        playFrom(player, F, 0);
      }),
      V.button('換一串新的', fresh),
    );
    fresh();
    box.value = String(list[2].key);
  }

  /* ------------------------------------------------------------------ */
  /* ch10-lcrs：左孩子右兄弟                                              */
  /* ------------------------------------------------------------------ */
  const LCRS_SAMPLE = {
    label: 'A',
    children: [
      { label: 'B', children: [{ label: 'E' }, { label: 'F' }] },
      { label: 'C' },
      { label: 'D', children: [{ label: 'G' }, { label: 'H' }, { label: 'I' }] },
    ],
  };

  function lcrsFrames(root) {
    const nodes = [];
    const flat = (t, parent) => {
      const id = nodes.length;
      nodes.push({ label: t.label, kids: [], parent });
      (t.children || []).forEach((c) => { nodes[id].kids.push(flat(c, id)); });
      return id;
    };
    flat(root, -1);
    const n = nodes.length, left = Array(n).fill(-1), right = Array(n).fill(-1), F = [];
    const L = (id) => nodes[id].label;

    const general = (hl) => {
      const linkedBySibling = Array(n).fill(false);
      right.forEach((r) => { if (r >= 0) linkedBySibling[r] = true; });
      const build = (id) => {
        const v = nodes[id];
        const t = { label: v.label, cls: hl[id] || '', children: v.kids.map(build) };
        if (v.parent >= 0) {
          if (left[v.parent] === id) t.edgeCls = 'tree';
          else if (linkedBySibling[id]) t.edgeCls = 'dim';
        }
        return t;
      };
      return build(0);
    };
    const forest = (hl) => {
      const incoming = Array(n).fill(false);
      for (let k = 0; k < n; k++) {
        if (left[k] >= 0) incoming[left[k]] = true;
        if (right[k] >= 0) incoming[right[k]] = true;
      }
      const build = (id, cls) => (id < 0 ? null : {
        label: L(id), cls: hl[id] || '', edgeCls: cls,
        children: [build(left[id], 'tree'), build(right[id], 'path')],
      });
      const roots = [];
      for (let k = 0; k < n; k++) if (!incoming[k]) roots.push(build(k, ''));
      return roots;
    };
    const snap = (line, hl, msg) => F.push({ line, msg, gen: general(hl), bin: forest(hl) });

    const parents = nodes.map((v, id) => id).filter((id) => nodes[id].kids.length);
    const leaves = n - parents.length;
    const summary = parents.length
      ? `${parents.map((id) => `${L(id)} 有 ${nodes[id].kids.length} 個孩子`).join('、')}，其他 ${leaves} 個節點沒有孩子`
      : `只有一個節點 ${L(0)}，它沒有孩子`;
    snap(3, {}, `上面是一棵一般的有根樹，每個節點的孩子數量都不一樣：${summary}。如果每個節點都準備一個「孩子陣列」，就得先猜要開多大。下面要把它改寫成每個節點只有兩個指標：left 指向第一個孩子，right 指向下一個兄弟。一開始只把樹根 ${L(0)} 放進堆疊（樹根沒有兄弟，right[${L(0)}] = None），下面的節點都還沒有連起來。`);

    // 和 Python 的 to_lcrs 一樣，用一個堆疊記住「還沒處理孩子的節點」
    const stack = [0];
    const done = new Set();
    const names = (arr) => (arr.length ? `[${arr.map(L).join(', ')}]` : '[]');
    while (stack.length) {
      const before = stack.slice();
      const u = stack.pop();
      const ks = nodes[u].kids;
      left[u] = ks.length ? ks[0] : -1;
      const hl = {};
      done.forEach((id) => { hl[id] = 'visited'; });
      hl[u] = 'current';
      if (ks.length) hl[ks[0]] = 'key';
      const head = `堆疊裡是 ${names(before)}，拿出最上面的 ${L(u)}。`;
      snap(8, hl, ks.length
        ? `${head}${L(u)} 有 ${ks.length} 個孩子（${ks.map(L).join('、')}），但它只需要記住第一個：left[${L(u)}] = ${L(ks[0])}。${ks.length > 1 ? `其他孩子等一下會從 ${L(ks[0])} 開始，用 right 一個接一個串起來。` : ''}`
        : `${head}${L(u)} 沒有孩子，所以 left[${L(u)}] = None，也沒有孩子要放進堆疊。`);
      for (let i = 0; i < ks.length; i++) {
        const c = ks[i], nx = i + 1 < ks.length ? ks[i + 1] : -1;
        right[c] = nx;
        stack.push(c);
        const h2 = {};
        done.forEach((id) => { h2[id] = 'visited'; });
        h2[u] = 'current';
        h2[c] = 'key';
        if (nx >= 0) h2[nx] = 'compare';
        snap(10, h2, nx >= 0
          ? `${L(c)} 的下一個兄弟是 ${L(nx)}，所以 right[${L(c)}] = ${L(nx)}，然後把 ${L(c)} 放進堆疊，等一下再處理它自己的孩子。`
          : `${L(c)} 是 ${L(u)} 的最後一個孩子，right[${L(c)}] = None。${L(c)} 也放進堆疊，現在堆疊是 ${names(stack)}。`);
      }
      done.add(u);
    }

    if (parents.length) {
      const best = parents.reduce((a, b) => (nodes[b].kids.length > nodes[a].kids.length ? b : a));
      const chain = nodes[best].kids.map(L).join(' → ');
      snap(12, { [best]: 'current' }, `堆疊空了，回傳 left 和 right，全部連好了！下面這棵二元樹裡，往左下的邊是 left（第一個孩子），往右下的邊是 right（下一個兄弟）。想列出 ${L(best)} 的所有孩子，就先走一次 left，再沿著 right 一路走到底：${chain}。每個節點固定只用兩個指標，${n} 個節點只需要 O(n) 的空間，不管孩子有多少個。`);
    } else {
      snap(12, {}, `只有一個節點時，left 和 right 都是 None，轉換之後還是同一個節點。`);
    }
    return F;
  }

  function randomTree(n) {
    const kids = [[]];
    for (let i = 1; i < n; i++) {
      let p;
      do { p = V.rand(0, i - 1); } while (kids[p].length >= 3);
      kids.push([]);
      kids[p].push(i);
    }
    // 依照「一層一層」的順序重新命名，讓兄弟由左到右按字母排列
    const order = [], q = [0];
    while (q.length) {
      const u = q.shift();
      order.push(u);
      kids[u].forEach((c) => q.push(c));
    }
    const name = {};
    order.forEach((u, k) => { name[u] = String.fromCharCode(65 + k); });
    const build = (u) => ({ label: name[u], children: kids[u].map(build) });
    return build(0);
  }

  function setupLcrs(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['current', '正在處理的節點'], ['key', '剛被連上的節點'], ['tree', 'left：第一個孩子'], ['path', 'right：下一個兄弟'], ['dim', '改由兄弟串起來的邊']]);
    const top = subStage(stage, '原本的有根樹（孩子數量不固定）');
    const bottom = subStage(stage, '左孩子右兄弟（left-child, right-sibling）：每個節點只有兩個指標');
    const drawGen = V.tree(top, { gapX: 46, gapY: 62, label: '原本的有根樹' });
    const drawBin = V.tree(bottom, { binary: true, gapX: 40, gapY: 54, label: '轉換後的二元樹' });
    const player = new V.Player(fig, (f) => {
      drawGen({ tree: f.gen });
      drawBin({ forest: f.bin });
    });
    player.extra.append(
      V.button('換一棵隨機的樹', () => player.load(lcrsFrames(randomTree(V.rand(7, V.narrow() ? 8 : 10))))),
      V.button('回到範例樹', () => player.load(lcrsFrames(LCRS_SAMPLE))),
    );
    player.load(lcrsFrames(LCRS_SAMPLE));
  }

  /* ------------------------------------------------------------------ */
  V.register('ch10-matrix-layout', setupLayout, () => [
    layoutFrames([[11, 12, 13, 14], [21, 22, 23, 24], [31, 32, 33, 34]], 'row'),
    layoutFrames([[11, 12, 13, 14], [21, 22, 23, 24], [31, 32, 33, 34]], 'col'),
    layoutFrames([[5]], 'row'),
  ]);
  V.register('ch10-stack', setupStack, () => [
    stackFrames(3, [['push', 4], ['push', 9], ['push', 2], ['push', 7], ['pop'], ['push', 5], ['pop'], ['pop'], ['pop'], ['pop']]),
    stackFrames(2, []),
  ]);
  V.register('ch10-queue', setupQueue, () => [
    queueFrames(4, [['enq', 1], ['enq', 2], ['enq', 3], ['deq'], ['deq'], ['enq', 4], ['enq', 5], ['enq', 6], ['enq', 7], ['deq'], ['deq'], ['deq'], ['deq'], ['deq']]),
  ]);
  V.register('ch10-linked-list', setupLinkedList, () => {
    const list = [{ id: 'n1', key: 12 }, { id: 'n2', key: 47 }, { id: 'n3', key: 8 }];
    return [
      llIntro(list),
      llInsertFrames(list, 30, true, 'n9'),
      llInsertFrames(list, 30, false, 'n9'),
      llInsertFrames([], 5, true, 'n9'),
      llInsertFrames([], 5, false, 'n9'),
      llSearchFrames(list, 8),
      llSearchFrames(list, 99),
      llSearchFrames([], 3),
      llDeleteFrames(list, 47),
      llDeleteFrames(list, 12),
      llDeleteFrames(list, 8),
      llDeleteFrames([{ id: 'n1', key: 6 }], 6),
      llDeleteFrames(list, 50),
    ];
  });
  V.register('ch10-lcrs', setupLcrs, () => [
    lcrsFrames(LCRS_SAMPLE),
    lcrsFrames({ label: 'A' }),
    lcrsFrames({ label: 'A', children: [{ label: 'B', children: [{ label: 'C' }] }] }),
  ]);
})();
