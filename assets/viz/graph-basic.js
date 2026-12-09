/*
 * 第 20 章　基本圖論演算法：互動圖解
 *   ch20-graph-repr   圖的兩種表示法：一條邊一條邊記進鄰接串列或鄰接矩陣，再比較兩種查詢的速度
 *   ch20-dfs          深度優先搜尋：發現／結束時間、括號結構（下方時間軸）與四種邊的分類
 *   ch20-topo-dfs     拓撲排序（一）：DFS 結束時把點放到清單最前面
 *   ch20-topo-kahn    拓撲排序（二）：Kahn 的方法，不斷拿走入度為 0 的點
 *   ch20-scc          強連通分量（Kosaraju）：DFS → 轉置圖 → 依結束時間由大到小再做 DFS
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用小工具                                                          */
  /* ------------------------------------------------------------------ */
  // 分量、群組用的顏色（都是 GUIDE 允許的狀態名稱）
  const COMP = ['found', 'pivot', 'compare', 'key', 'sorted', 'path'];
  const join = (...xs) => xs.filter(Boolean).join(' ');
  const listText = (xs) => xs.join('、');

  /** 依 spec 建出鄰接串列：adj[id] = [{ v, k }]（k 是邊在 spec.edges 裡的索引）。reverse = true 時把每條邊反過來。 */
  function adjacency(spec, reverse) {
    const rank = {};
    spec.nodes.forEach((n, i) => { rank[n.id] = i; });
    const adj = {};
    spec.nodes.forEach((n) => { adj[n.id] = []; });
    spec.edges.forEach((e, k) => {
      const directed = e.directed ?? spec.directed ?? false;
      const a = reverse ? e.v : e.u, b = reverse ? e.u : e.v;
      adj[a].push({ v: b, k });
      if (!directed) adj[b].push({ v: a, k });
    });
    // 鄰居一律依「點在圖上的順序」排好，讓每一次的走法都固定、可以重現
    Object.keys(adj).forEach((u) => adj[u].sort((x, y) => rank[x.v] - rank[y.v] || x.k - y.k));
    return adj;
  }

  /** 可以重現的亂數（離線檢查用）。 */
  function seeded(seed) {
    let x = seed >>> 0;
    return (lo, hi) => {
      x = (x * 1664525 + 1013904223) >>> 0;
      return lo + (x % (hi - lo + 1));
    };
  }

  /** 建一個「圖在上、其他東西在下」的舞台，回傳兩個 div。 */
  function twoPanels(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    return [top, bottom];
  }

  /** 下拉選單。options：[[值, 文字], ...] */
  function select(options, onChange) {
    const s = V.el('select');
    options.forEach(([value, text]) => {
      const o = V.el('option', null, text);
      o.value = value;
      s.append(o);
    });
    s.addEventListener('change', () => onChange(s.value));
    return s;
  }
  function setOptions(s, options) {
    s.replaceChildren(...options.map(([value, text]) => {
      const o = V.el('option', null, text);
      o.value = value;
      return o;
    }));
  }

  /* ================================================================== */
  /* 1. 圖的表示法：鄰接串列 vs. 鄰接矩陣                                 */
  /* ================================================================== */
  const REPR_NODES = [
    { id: 'A', x: 60, y: 60 }, { id: 'B', x: 190, y: 40 }, { id: 'C', x: 320, y: 70 },
    { id: 'D', x: 80, y: 190 }, { id: 'E', x: 210, y: 170 }, { id: 'F', x: 340, y: 200 },
  ];
  // 畫起來不會穿過其他點的候選邊（有向圖時方向是 u → v）
  const REPR_PAIRS = [['A', 'B'], ['A', 'D'], ['A', 'E'], ['B', 'C'], ['B', 'D'], ['B', 'E'], ['C', 'E'], ['C', 'F'], ['D', 'E'], ['E', 'F'], ['B', 'F']];
  const REPR_DEFAULT = [['A', 'B'], ['A', 'D'], ['B', 'C'], ['B', 'E'], ['D', 'E'], ['C', 'F'], ['E', 'F']];

  function reprSpec(pairs, directed) {
    return {
      width: 400, height: 240, directed, r: 19,
      nodes: REPR_NODES,
      edges: pairs.map(([u, v]) => ({ u, v })),
      label: `一張有 ${REPR_NODES.length} 個點、${pairs.length} 條${directed ? '有向' : '無向'}邊的小圖`,
    };
  }

  function randomReprPairs(rand) {
    const pool = REPR_PAIRS.slice();
    for (let k = pool.length - 1; k > 0; k--) { const j = rand(0, k); [pool[k], pool[j]] = [pool[j], pool[k]]; }
    const m = rand(5, 8);
    return pool.slice(0, m).map(([u, v]) => (rand(0, 1) ? [u, v] : [v, u]));
  }

  /** 一條邊一條邊地把圖記進表格，最後示範兩種常見的查詢。mode：'list' 或 'matrix'。 */
  function reprFrames(pairs, directed, mode) {
    const ids = REPR_NODES.map((n) => n.id), n = ids.length, m = pairs.length;
    const at = {};
    ids.forEach((u, i) => { at[u] = i; });
    const lists = ids.map(() => []);
    const mat = ids.map(() => ids.map(() => 0));
    const recorded = [];
    const F = [];
    const dash = directed ? ' → ' : '—';
    const isList = mode === 'list';
    const snap = (o) => {
      const edge = {};
      recorded.forEach((k) => { edge[k] = 'tree'; });
      if (o.edge != null) edge[o.edge] = 'active';
      F.push({
        edge, node: o.node || {},
        grid: isList ? lists.map((r) => r.slice()) : mat.map((r) => r.slice()),
        states: o.states || {}, rowStates: o.rowStates || {},
        msg: o.msg,
      });
    };

    snap({
      msg: isList
        ? `這張${directed ? '有向' : '無向'}圖有 ${n} 個點、${m} 條邊。鄰接串列替每個點準備一張清單，專門寫下「${directed ? '從它出發的箭頭指向誰' : '和它相連的點'}」。現在清單都還是空的，我們一條邊一條邊地記進去。`
        : `這張${directed ? '有向' : '無向'}圖有 ${n} 個點、${m} 條邊。鄰接矩陣是一張 ${n} × ${n} 的表格：第 u 列、第 v 行寫 1，代表有一條從 u 到 v 的邊；寫 0 就是沒有。現在先全部填 0，再一條邊一條邊地記進去。`,
    });

    pairs.forEach(([u, v], k) => {
      const a = at[u], b = at[v];
      const states = {};
      if (isList) {
        lists[a].push(v);
        states[`${a},${lists[a].length - 1}`] = 'changed';
        if (!directed) { lists[b].push(u); states[`${b},${lists[b].length - 1}`] = 'changed'; }
      } else {
        mat[a][b] = 1;
        states[`${a},${b}`] = 'changed';
        if (!directed) { mat[b][a] = 1; states[`${b},${a}`] = 'changed'; }
      }
      recorded.push(k);
      let msg;
      if (isList && directed) msg = `記下第 ${k + 1} 條邊 ${u} → ${v}：在 ${u} 的清單最後面加上 ${v} 就好。箭頭只從 ${u} 出發，所以 ${v} 的清單不用動。`;
      else if (isList) msg = `記下第 ${k + 1} 條邊 ${u}—${v}：無向的邊兩頭都能走，所以 ${u} 的清單要加上 ${v}，${v} 的清單也要加上 ${u}。`;
      else if (directed) msg = `記下第 ${k + 1} 條邊 ${u} → ${v}：把第 ${u} 列、第 ${v} 行改成 1。反方向（第 ${v} 列、第 ${u} 行）不動，所以有向圖的矩陣不一定左右對稱。`;
      else msg = `記下第 ${k + 1} 條邊 ${u}—${v}：第 ${u} 列第 ${v} 行、第 ${v} 列第 ${u} 行都改成 1。無向圖的矩陣，沿著對角線看會是左右對稱的。`;
      snap({ edge: k, states, node: { [u]: 'current', [v]: 'current' }, msg });
    });

    const entries = lists.reduce((s, r) => s + r.length, 0) || (directed ? m : 2 * m);
    snap({
      msg: isList
        ? `${m} 條邊都記好了。清單裡一共寫了 ${entries} 個名字（${directed ? '有向圖每條邊寫一次' : `無向圖每條邊會寫兩次，2 × ${m} = ${2 * m}`}），再加上 ${n} 張清單本身，需要的空間和 V + E 成正比。邊很少的時候，非常省空間。`
        : `${m} 條邊都記好了。不管有幾條邊，矩陣永遠是 ${n} × ${n} = ${n * n} 格，這次只有 ${directed ? m : 2 * m} 格是 1，其他 ${n * n - (directed ? m : 2 * m)} 格都在記「沒有邊」。空間永遠是 V² 這麼多。`,
    });

    // 查詢一：x 和 y 之間有沒有邊？挑出度數最大的點 x，以及一個和它不相鄰的點 y（讓串列必須整張看完）
    const out = (u) => (isList ? lists[at[u]].slice() : ids.filter((w) => mat[at[u]][at[w]]));
    let x = ids[0];
    ids.forEach((u) => { if (out(u).length > out(x).length) x = u; });
    const nx = out(x);
    const others = ids.filter((w) => w !== x && !nx.includes(w));
    const y = others.length ? others[others.length - 1] : nx[nx.length - 1];
    const has = nx.includes(y);
    const rel = directed ? `${x} 有沒有指向 ${y} 的邊` : `${x} 和 ${y} 之間有沒有邊`;
    if (isList) {
      const states = {};
      const row = lists[at[x]];
      let looked = 0;
      for (let c = 0; c < row.length; c++) {
        looked++;
        if (row[c] === y) { states[`${at[x]},${c}`] = 'found'; break; }
        states[`${at[x]},${c}`] = 'compare';
      }
      snap({
        node: { [x]: 'current', [y]: 'compare' }, states, rowStates: { [at[x]]: 'compare' },
        msg: `查詢一：${rel}？在鄰接串列裡，只能把 ${x} 的清單從頭一個一個看：看了 ${looked} 個名字，${has ? `才找到 ${y}，答案是「有」。` : `都不是 ${y}，答案是「沒有」。`}清單越長，要看得越久，最多要看 ${x} 的鄰居數量那麼多次。`,
      });
    } else {
      snap({
        node: { [x]: 'current', [y]: 'compare' }, states: { [`${at[x]},${at[y]}`]: has ? 'found' : 'compare' },
        msg: `查詢一：${rel}？在鄰接矩陣裡，直接看第 ${x} 列、第 ${y} 行那一格就好，上面寫著 ${has ? 1 : 0}，所以答案是「${has ? '有' : '沒有'}」。不管圖有多大，都只要看一格，這是 O(1)。`,
      });
    }

    // 查詢二：列出 z 的所有鄰居
    const z = x;
    const nz = out(z);
    if (isList) {
      const states = {};
      lists[at[z]].forEach((_, c) => { states[`${at[z]},${c}`] = 'found'; });
      const node = { [z]: 'current' };
      nz.forEach((w) => { node[w] = 'compare'; });
      snap({
        node, states, rowStates: { [at[z]]: 'compare' },
        msg: `查詢二：${directed ? `${z} 指向哪些點` : `${z} 有哪些鄰居`}？鄰接串列直接把 ${z} 的清單拿出來就是答案：${listText(nz)}，一共 ${nz.length} 個，花的時間和鄰居的數量成正比。BFS 和 DFS 最常做的就是這件事。`,
      });
    } else {
      const states = {};
      ids.forEach((w, c) => { states[`${at[z]},${c}`] = mat[at[z]][c] ? 'found' : 'compare'; });
      const node = { [z]: 'current' };
      nz.forEach((w) => { node[w] = 'compare'; });
      snap({
        node, states, rowStates: { [at[z]]: 'compare' },
        msg: `查詢二：${directed ? `${z} 指向哪些點` : `${z} 有哪些鄰居`}？鄰接矩陣得把第 ${z} 列的 ${n} 格全部看過，才能挑出寫著 1 的 ${nz.length} 格：${listText(nz)}。就算鄰居很少，也一定要看滿 ${n} 格。`,
      });
    }
    snap({
      msg: `這就是兩種表示法最重要的取捨：鄰接串列省空間、列出鄰居很快；鄰接矩陣用 V² 的空間，換來「兩點之間有沒有邊」只要 O(1)。切換上面的選單，看看另一種表示法怎麼記同一張圖。`,
    });
    return F;
  }

  function setupRepr(fig) {
    const [gDiv, rDiv] = twoPanels(fig);
    V.legend(fig, [['active', '正在記錄的邊'], ['tree', '已經記好的邊'], ['changed', '剛剛寫進去的格子'], ['found', '查詢時找到的答案'], ['compare', '查詢時看過的格子']]);
    let pairs = REPR_DEFAULT.slice(), directed = false, mode = 'list';
    let gRender = null, rRender = null;
    const player = new V.Player(fig, (f) => { gRender(f); rRender(f); });
    const ids = REPR_NODES.map((n) => n.id);
    const run = () => {
      gRender = V.graph(gDiv, reprSpec(pairs, directed));
      rRender = V.matrix(rDiv, mode === 'list'
        ? { rowLabels: ids.map((u) => `${u} →`), caption: '鄰接串列：每一列是一個點的清單' }
        : { rowLabels: ids, colLabels: ids, corner: '', caption: '鄰接矩陣：第 u 列第 v 行是 1，代表有 u 到 v 的邊' });
      player.load(reprFrames(pairs, directed, mode));
    };
    player.extra.append(
      V.field('表示法', select([['list', '鄰接串列'], ['matrix', '鄰接矩陣']], (v) => { mode = v; run(); })),
      V.field('邊', select([['0', '無向圖'], ['1', '有向圖']], (v) => { directed = v === '1'; run(); })),
      V.button('換一張隨機的圖', () => { pairs = randomReprPairs(V.rand); run(); }),
      V.button('回到預設的圖', () => { pairs = REPR_DEFAULT.slice(); run(); }),
    );
    run();
  }

  /* ================================================================== */
  /* 2. 深度優先搜尋                                                      */
  /* ================================================================== */
  const DFS_PRESETS = {
    mixed: {
      title: '有向圖（四種邊都會出現）',
      spec: {
        width: 580, height: 325, directed: true,
        nodes: [
          { id: 'A', x: 80, y: 70 }, { id: 'B', x: 240, y: 70 }, { id: 'C', x: 160, y: 180 }, { id: 'D', x: 80, y: 270 },
          { id: 'E', x: 320, y: 180 }, { id: 'F', x: 240, y: 270 }, { id: 'G', x: 400, y: 270 }, { id: 'H', x: 480, y: 170 },
        ],
        edges: [
          { u: 'A', v: 'B' }, { u: 'A', v: 'C' }, { u: 'A', v: 'D' }, { u: 'B', v: 'C' }, { u: 'B', v: 'E' },
          { u: 'C', v: 'A', bend: 22 }, { u: 'D', v: 'C' }, { u: 'D', v: 'F' }, { u: 'E', v: 'C' },
          { u: 'F', v: 'D', bend: 22 }, { u: 'F', v: 'G' }, { u: 'H', v: 'E' }, { u: 'H', v: 'G' },
        ],
      },
    },
    dag: {
      title: '有向無環圖（沒有回邊）',
      spec: {
        width: 580, height: 320, directed: true,
        nodes: [
          { id: 'A', x: 70, y: 150 }, { id: 'B', x: 200, y: 60 }, { id: 'C', x: 200, y: 240 }, { id: 'D', x: 330, y: 150 },
          { id: 'E', x: 460, y: 60 }, { id: 'F', x: 460, y: 240 }, { id: 'G', x: 330, y: 265 },
        ],
        edges: [
          { u: 'A', v: 'B' }, { u: 'A', v: 'C' }, { u: 'B', v: 'D' }, { u: 'B', v: 'E' }, { u: 'C', v: 'D' },
          { u: 'C', v: 'G' }, { u: 'D', v: 'E' }, { u: 'D', v: 'F' }, { u: 'G', v: 'F' },
        ],
      },
    },
    undirected: {
      title: '無向圖（只有樹邊和回邊）',
      spec: {
        width: 580, height: 300, directed: false,
        nodes: [
          { id: 'A', x: 80, y: 80 }, { id: 'B', x: 230, y: 60 }, { id: 'C', x: 380, y: 80 }, { id: 'D', x: 80, y: 230 },
          { id: 'E', x: 230, y: 200 }, { id: 'F', x: 380, y: 230 }, { id: 'G', x: 500, y: 150 },
        ],
        edges: [
          { u: 'A', v: 'B' }, { u: 'A', v: 'D' }, { u: 'A', v: 'E' }, { u: 'B', v: 'C' }, { u: 'B', v: 'E' },
          { u: 'D', v: 'E' }, { u: 'C', v: 'F' }, { u: 'E', v: 'F' }, { u: 'C', v: 'G' }, { u: 'F', v: 'G' },
        ],
      },
    },
  };
  const EDGE_STATE = { tree: 'tree', back: 'bad', forward: 'key', cross: 'pivot' };
  const EDGE_TAG = { tree: '樹', back: '回', forward: '前', cross: '交' };
  const EDGE_NAME = { tree: '樹邊', back: '回邊', forward: '前向邊', cross: '交叉邊' };

  /** 從 start 開始（之後依字母順序）對整張圖做 DFS，記錄每一步。 */
  function dfsFrames(spec, start) {
    const ids = spec.nodes.map((n) => n.id);
    const order = [start].concat(ids.filter((u) => u !== start));
    const adj = adjacency(spec);
    const directed = !!spec.directed;
    const dash = directed ? ' → ' : '—';
    const color = {}, d = {}, f = {};
    ids.forEach((u) => { color[u] = 'white'; });
    const cls = {};                                   // 邊的索引 → tree / back / forward / cross
    const timeline = ids.concat(ids).map(() => '');   // 時間 1..2V 各發生了什麼
    const owner = [];                                 // 時間軸每一格屬於哪個點
    const stack = [];
    const F = [];
    let time = 0;
    const snap = (o) => {
      const node = {}, nodeSub = {};
      ids.forEach((u) => {
        if (color[u] === 'gray') { node[u] = 'frontier'; nodeSub[u] = `${d[u]}/?`; }
        if (color[u] === 'black') { node[u] = 'done'; nodeSub[u] = `${d[u]}/${f[u]}`; }
      });
      if (stack.length) node[stack[stack.length - 1]] = 'current';
      const edge = {}, edgeLabel = {};
      Object.keys(cls).forEach((k) => { edge[k] = EDGE_STATE[cls[k]]; edgeLabel[k] = EDGE_TAG[cls[k]]; });
      if (o.edge != null) edge[o.edge] = join(edge[o.edge], 'active');
      const states = {};
      owner.forEach((u, t) => { states[t] = color[u] === 'black' ? 'done' : 'frontier'; });
      if (o.fresh) states[time - 1] = 'current';
      F.push({ node, nodeSub, edge, edgeLabel, cells: timeline.slice(), states, line: o.line, msg: o.msg });
    };

    snap({
      line: 2,
      msg: `這是一張有 ${ids.length} 個點、${spec.edges.length} 條${directed ? '有向' : '無向'}邊的圖，所有的點一開始都是白色（還沒去過）。DFS 會一路往深處走；每個點旁邊會寫下「發現時間 / 結束時間」，下方的時間軸記錄每一個時刻發生的事。`,
    });

    const visit = (u, from) => {
      time++;
      d[u] = time;
      color[u] = 'gray';
      stack.push(u);
      timeline[time - 1] = `(${u}`;
      owner[time - 1] = u;
      snap({
        line: 7, fresh: true,
        msg: from == null
          ? `時間 ${time}：從 ${u} 出發，把它塗成灰色，記下發現時間 d = ${time}。灰色的意思是「已經發現，但還沒探索完」。`
          : `時間 ${time}：沿著樹邊 ${from}${dash}${u} 第一次來到 ${u}，把它塗成灰色，記下 d = ${time}。現在的探索路徑是 ${stack.join(dash)}。`,
      });
      for (const { v, k } of adj[u]) {
        if (!directed && cls[k]) {
          snap({ line: 8, edge: k, msg: `${u}${dash}${v} 這條邊，剛剛從 ${v} 那一頭已經看過、分類成${EDGE_NAME[cls[k]]}了。無向圖的每條邊會被兩端各看一次，這次直接跳過。` });
          continue;
        }
        if (color[v] === 'white') {
          cls[k] = 'tree';
          snap({ line: 10, edge: k, msg: `看 ${u}${dash}${v}：${v} 還是白色，表示還沒去過，所以這是一條樹邊。先把 ${u} 放著，深入 ${v} 去探索。` });
          visit(v, u);
          continue;
        }
        if (color[v] === 'gray') {
          cls[k] = 'back';
          snap({
            line: 13, edge: k,
            msg: directed
              ? `看 ${u}${dash}${v}：${v} 是灰色，代表它還在目前的探索路徑上，是 ${u} 的祖先。這條邊指回祖先，所以是回邊（back edge）。有回邊，就代表圖裡有一個環：${v} 走得到 ${u}，${u} 又走回 ${v}。`
              : `看 ${u}${dash}${v}：${v} 是灰色，而且這條邊不是剛剛走下來的那條樹邊，所以它是回邊（back edge），代表 ${v} 和 ${u} 之間繞成了一個環。`,
          });
        } else if (d[u] < d[v]) {
          cls[k] = 'forward';
          snap({ line: 15, edge: k, msg: `看 ${u}${dash}${v}：${v} 已經結束（黑色），而且 ${v} 的發現時間 ${d[v]} 比 ${u} 的 ${d[u]} 晚，表示 ${v} 是 ${u} 的子孫，只是不是直接從這條邊走到的。這種跳過好幾代、指向子孫的邊，叫做前向邊（forward edge）。` });
        } else {
          cls[k] = 'cross';
          snap({ line: 17, edge: k, msg: `看 ${u}${dash}${v}：${v} 已經結束（黑色），而且它的發現時間 ${d[v]} 比 ${u} 的 ${d[u]} 還早，兩個點誰也不是誰的祖先。這種橫跨到另一個分枝（或另一棵樹）的邊，叫做交叉邊（cross edge）。` });
        }
      }
      time++;
      f[u] = time;
      color[u] = 'black';
      timeline[time - 1] = `${u})`;
      owner[time - 1] = u;
      stack.pop();
      snap({
        line: 19, fresh: true,
        msg: `時間 ${time}：${u} 的每一條邊都看過了，把它塗成黑色，記下結束時間 f = ${time}。${from == null ? '這棵深度優先樹長完了，回到主迴圈。' : `退回到 ${from}，繼續看 ${from} 還沒看過的邊。`}`,
      });
    };

    let trees = 0, skipped = [];
    order.forEach((u) => {
      if (color[u] !== 'white') { skipped.push(u); return; }
      trees++;
      snap({
        line: 22,
        msg: trees === 1
          ? `主迴圈先看 ${u}：它還是白色，所以呼叫 visit(${u})，開始長出第一棵深度優先樹。`
          : `回到主迴圈。${skipped.length ? `${listText(skipped)} 都已經是黑色了，直接跳過；` : ''}下一個白色的點是 ${u}，從它開始長出第 ${trees} 棵深度優先樹。`,
      });
      skipped = [];
      visit(u, null);
    });

    const count = { tree: 0, back: 0, forward: 0, cross: 0 };
    Object.keys(cls).forEach((k) => { count[cls[k]]++; });
    const kinds = directed
      ? `樹邊 ${count.tree} 條、回邊 ${count.back} 條、前向邊 ${count.forward} 條、交叉邊 ${count.cross} 條`
      : `樹邊 ${count.tree} 條、回邊 ${count.back} 條（無向圖只會有這兩種）`;
    snap({
      line: 23,
      msg: `全部完成！時間軸是 ${timeline.join(' ')}：每個點的「(」和「)」都成對出現，而且彼此只會包住或分開，不會交錯，這就是括號結構。這次一共有 ${kinds}${count.back ? '；出現了回邊，所以這張圖有環。' : '；沒有任何回邊，所以這張圖沒有環。'}`,
    });
    return F;
  }

  function setupDfs(fig) {
    const [gDiv, tDiv] = twoPanels(fig);
    V.legend(fig, [
      ['current', '正在探索的點'], ['frontier', '灰色：已發現、還沒結束'], ['done', '黑色：已經結束'],
      ['tree', '樹邊（樹）'], ['bad', '回邊（回）'], ['key', '前向邊（前）'], ['pivot', '交叉邊（交）'],
    ]);
    let preset = 'mixed', start = 'A', gRender = null;
    const tRender = V.cells(tDiv, { indexBase: 1 });
    const player = new V.Player(fig, (f) => { gRender(f); tRender(f); });
    const startSel = select([], (v) => { start = v; run(); });
    const fillStarts = () => setOptions(startSel, DFS_PRESETS[preset].spec.nodes.map((n) => [n.id, n.id]));
    const run = () => player.load(dfsFrames(DFS_PRESETS[preset].spec, start));
    const rebuild = () => {
      gRender = V.graph(gDiv, Object.assign({ label: `深度優先搜尋的範例：${DFS_PRESETS[preset].title}` }, DFS_PRESETS[preset].spec));
      fillStarts();
      start = 'A';
      startSel.value = 'A';
      run();
    };
    player.extra.append(
      V.field('圖', select(Object.keys(DFS_PRESETS).map((k) => [k, DFS_PRESETS[k].title]), (v) => { preset = v; rebuild(); })),
      V.field('從哪個點開始', startSel),
    );
    rebuild();
  }

  /* ================================================================== */
  /* 3. 拓撲排序：兩種做法                                                */
  /* ================================================================== */
  const COURSE_NODES = [
    { id: '計概', x: 60, y: 70 }, { id: '程設', x: 180, y: 70 }, { id: '資結', x: 300, y: 70 }, { id: '離散', x: 300, y: 160 },
    { id: '演算', x: 420, y: 160 }, { id: '專題', x: 540, y: 110 }, { id: '微積', x: 180, y: 240 }, { id: '機率', x: 300, y: 240 },
  ];
  const COURSE_EDGES = [
    ['計概', '程設'], ['程設', '資結'], ['資結', '演算'], ['資結', '專題'], ['離散', '演算'],
    ['微積', '機率'], ['機率', '演算'], ['演算', '專題'],
  ];
  const TOPO_PRESETS = {
    course: {
      title: '選課（先修關係）', what: '課',
      spec: { width: 600, height: 300, directed: true, r: 22, nodes: COURSE_NODES, edges: COURSE_EDGES.map(([u, v]) => ({ u, v })) },
    },
    boba: {
      title: '做一杯珍珠奶茶', what: '步驟',
      spec: {
        width: 620, height: 290, directed: true, r: 22,
        nodes: [
          { id: '泡茶', x: 60, y: 70 }, { id: '加糖', x: 190, y: 70 }, { id: '冰塊', x: 190, y: 215 }, { id: '搖勻', x: 310, y: 140 },
          { id: '珍珠', x: 450, y: 45 }, { id: '選杯', x: 450, y: 240 }, { id: '裝杯', x: 450, y: 140 }, { id: '封膜', x: 570, y: 140, sub: 'above' },
        ],
        edges: [['泡茶', '加糖'], ['加糖', '搖勻'], ['冰塊', '搖勻'], ['搖勻', '裝杯'], ['珍珠', '裝杯'], ['選杯', '裝杯'], ['裝杯', '封膜']].map(([u, v]) => ({ u, v })),
      },
    },
    cycle: {
      title: '選課，但多了一條會形成環的邊', what: '課',
      spec: {
        width: 600, height: 300, directed: true, r: 22, nodes: COURSE_NODES,
        edges: COURSE_EDGES.concat([['演算', '程設']]).map(([u, v]) => ({ u, v })),
      },
    },
  };
  const Q = (u) => `「${u}」`;
  const topoIntro = (key) => (key === 'boba'
    ? '每一個點是做珍珠奶茶的一個步驟，箭頭 X → Y 代表「X 要在 Y 之前完成」。'
    : '每一個點是一門課，箭頭 X → Y 代表「要先修過 X，才能修 Y」。');

  /** 拓撲排序（DFS 版）：每個點結束時，放到清單的最前面。 */
  function topoDfsFrames(key) {
    const { spec } = TOPO_PRESETS[key];
    const ids = spec.nodes.map((n) => n.id), n = ids.length;
    const adj = adjacency(spec);
    const color = {}, d = {}, f = {};
    ids.forEach((u) => { color[u] = 'white'; });
    const slots = ids.map(() => '');      // 從右邊開始往左填
    const marks = {};
    let filled = 0, time = 0, cycle = null;
    const stack = [], used = {};
    const F = [];
    const snap = (o) => {
      const node = {}, nodeSub = {};
      ids.forEach((u) => {
        if (color[u] === 'gray') { node[u] = 'frontier'; nodeSub[u] = `${d[u]}/?`; }
        if (color[u] === 'black') { node[u] = 'done'; nodeSub[u] = `${d[u]}/${f[u]}`; }
      });
      if (stack.length) node[stack[stack.length - 1]] = 'current';
      const edge = {};
      Object.keys(used).forEach((k) => { edge[k] = used[k]; });
      if (o.edge != null) edge[o.edge] = join(edge[o.edge], 'active');
      const states = {};
      for (let i = n - filled; i < n; i++) states[i] = 'done';
      if (o.fresh) states[n - filled] = 'changed';
      F.push({ node, nodeSub, edge, cells: slots.slice(), marks: Object.assign({}, marks), states, line: o.line, msg: o.msg });
    };
    snap({
      line: 4,
      msg: `${topoIntro(key)}我們要排出一個順序，讓每一條箭頭都從前面指向後面。DFS 的做法很短：每個點「結束」的時候記進 finished，最後把 finished 整個反過來。下方的格子直接畫出反過來的樣子，所以會從右邊往左填。`,
    });
    const visit = (u) => {
      time++;
      d[u] = time;
      color[u] = 'gray';
      stack.push(u);
      snap({ line: 6, msg: `發現${Q(u)}（d = ${time}），把它塗成灰色，接著沿著它的箭頭往下走。` });
      for (const { v, k } of adj[u]) {
        if (cycle) return;
        if (color[v] === 'gray') {
          used[k] = 'bad';
          cycle = [v, u];
          snap({ line: 8, edge: k, msg: `看箭頭${Q(u + ' → ' + v)}：${Q(v)}是灰色，它還在目前的探索路徑「${stack.join(' → ')}」上！這是一條回邊，表示從${Q(v)}出發可以繞回${Q(v)}，圖裡有環，所以根本不存在拓撲順序。` });
          return;
        }
        if (color[v] === 'white') {
          used[k] = 'tree';
          snap({ line: 10, edge: k, msg: `看箭頭${Q(u + ' → ' + v)}：${Q(v)}還沒去過，先放下${Q(u)}，深入${Q(v)}。` });
          visit(v);
          if (cycle) return;
        } else {
          used[k] = 'dim';
          snap({ line: 10, edge: k, msg: `看箭頭${Q(u + ' → ' + v)}：${Q(v)}已經結束，也已經記進 finished 了。${Q(u)}會比它晚記進去，反過來之後一定排在它前面，所以不用再管它。` });
        }
      }
      time++;
      f[u] = time;
      color[u] = 'black';
      stack.pop();
      filled++;
      slots[n - filled] = u;
      marks[n - filled] = `f=${time}`;
      snap({
        line: 13, fresh: true,
        msg: `${Q(u)}的箭頭都看完了（f = ${time}），把它記進 finished。所有必須排在${Q(u)}後面的點都已經記過了，反過來之後${Q(u)}就會排在它們前面，所以下方的清單把它填在最左邊：${slots.slice(n - filled).join(' → ')}。`,
      });
    };
    for (const u of ids) {
      if (cycle) break;
      if (color[u] !== 'white') continue;
      snap({ line: 16, msg: `主迴圈找到下一個白色的點${Q(u)}，從它開始做 DFS。` });
      visit(u);
    }
    if (cycle) {
      snap({ line: 17, msg: `因為${Q(cycle[0])}和${Q(cycle[1])}在同一個環上，誰都沒辦法排在誰的前面。拓撲排序只適用於有向無環圖（DAG）；DFS 只要遇到一條回邊，就能確定圖裡有環，可以立刻停下來回報。` });
    } else {
      snap({
        line: 18,
        msg: `完成！把 finished 反過來，拓撲順序就是 ${slots.join(' → ')}。你可以檢查看看：每一條箭頭都從左邊的點指向右邊的點。下方的 f 值由左到右越來越小，這正是「依結束時間由大到小」排列。`,
      });
    }
    return F;
  }

  /** 拓撲排序（Kahn 版）：不斷拿走入度為 0 的點。 */
  function topoKahnFrames(key) {
    const { spec } = TOPO_PRESETS[key];
    const ids = spec.nodes.map((n) => n.id), n = ids.length;
    const adj = adjacency(spec);
    const indeg = {};
    ids.forEach((u) => { indeg[u] = 0; });
    spec.edges.forEach((e) => { indeg[e.v]++; });
    const queue = [], order = [], removed = {}, done = {};
    const F = [];
    const snap = (o) => {
      const node = {}, nodeSub = {};
      ids.forEach((u) => {
        nodeSub[u] = done[u] ? '' : `入度 ${indeg[u]}`;
        if (done[u]) node[u] = 'done';
        else if (queue.includes(u)) node[u] = 'frontier';
      });
      if (o.current) node[o.current] = 'current';
      if (o.changed && !o.changedTo0) node[o.changed] = 'compare';
      const edge = {};
      Object.keys(removed).forEach((k) => { edge[k] = 'dim'; });
      if (o.edge != null) edge[o.edge] = 'active';
      const cells = ids.map((_, i) => order[i] ?? '');
      const states = {};
      order.forEach((_, i) => { states[i] = 'done'; });
      if (o.fresh) states[order.length - 1] = 'changed';
      F.push({ node, nodeSub, edge, cells, states, line: o.line, msg: o.msg });
    };
    snap({ line: 5, msg: `${topoIntro(key)}先數一數每個點有幾條箭頭指進來，也就是它的入度（小字）。入度是 0，代表它不需要等任何人，現在就可以開始。` });
    ids.forEach((u) => { if (indeg[u] === 0) queue.push(u); });
    snap({ line: 6, msg: `入度是 0 的點有${listText(queue.map(Q))}，依序把它們放進佇列。` });
    while (queue.length) {
      const u = queue.shift();
      done[u] = true;
      order.push(u);
      snap({ line: 10, current: u, fresh: true, msg: `從佇列最前面取出${Q(u)}，把它接到順序的最後面：${order.join(' → ')}。${queue.length ? `佇列裡還有${listText(queue.map(Q))}。` : '佇列現在是空的。'}` });
      for (const { v, k } of adj[u]) {
        const before = indeg[v];
        indeg[v]--;
        removed[k] = true;
        const zero = indeg[v] === 0;
        if (zero) queue.push(v);
        snap({
          line: zero ? 14 : 12, current: u, edge: k, changed: v, changedTo0: zero,
          msg: `拿掉箭頭${Q(u + ' → ' + v)}，${Q(v)}的入度從 ${before} 變成 ${indeg[v]}。${zero ? `${Q(v)}要等的都完成了，放進佇列。` : `${Q(v)}還有 ${indeg[v]} 個前置條件沒完成，再等等。`}`,
        });
      }
    }
    if (order.length === n) {
      snap({ line: 17, msg: `佇列空了，${n} 個點全部排進去了：${order.join(' → ')}。每一個點都是在「指向它的點全部排好之後」才放進來的，所以每條箭頭一定由前指向後。` });
    } else {
      const rest = ids.filter((u) => !done[u]);
      snap({ line: 16, msg: `佇列空了，可是${listText(rest.map(Q))}還沒排進去：它們的入度一直降不到 0，因為其中有幾個點繞成了一個環，互相等待對方。只排出 ${order.length} 個點、少於 ${n} 個，就表示圖裡有環，沒有拓撲順序。` });
    }
    return F;
  }

  function setupTopo(fig, which) {
    const [gDiv, cDiv] = twoPanels(fig);
    V.legend(fig, which === 'dfs'
      ? [['current', '正在探索'], ['frontier', '灰色：還沒結束'], ['done', '已經結束、放進清單'], ['tree', '走下去的邊'], ['bad', '回邊（有環）']]
      : [['current', '剛取出的點'], ['frontier', '在佇列裡等待'], ['done', '已經排進順序'], ['active', '正在拿掉的箭頭'], ['dim', '已經拿掉的箭頭']]);
    let key = 'course', gRender = null;
    const cRender = V.cells(cDiv, { indexBase: 1 });
    const player = new V.Player(fig, (f) => { gRender(f); cRender(f); });
    const run = () => {
      const p = TOPO_PRESETS[key];
      gRender = V.graph(gDiv, Object.assign({ label: `拓撲排序的範例：${p.title}` }, p.spec));
      player.load(which === 'dfs' ? topoDfsFrames(key) : topoKahnFrames(key));
    };
    player.extra.append(V.field('例子', select(Object.keys(TOPO_PRESETS).map((k) => [k, TOPO_PRESETS[k].title]), (v) => { key = v; run(); })));
    run();
  }

  /* ================================================================== */
  /* 4. 強連通分量（Kosaraju）                                            */
  /* ================================================================== */
  const SCC_SPEC = {
    width: 600, height: 300, directed: true,
    nodes: [
      { id: 'A', x: 70, y: 80 }, { id: 'B', x: 190, y: 80 }, { id: 'C', x: 130, y: 200 }, { id: 'D', x: 310, y: 80 },
      { id: 'E', x: 310, y: 210 }, { id: 'F', x: 430, y: 210 }, { id: 'G', x: 430, y: 80 }, { id: 'H', x: 540, y: 145 },
    ],
    edges: [
      { u: 'A', v: 'B' }, { u: 'B', v: 'C' }, { u: 'C', v: 'A' }, { u: 'B', v: 'D' }, { u: 'C', v: 'E' },
      { u: 'D', v: 'E' }, { u: 'E', v: 'D', bend: 20 }, { u: 'D', v: 'G' }, { u: 'E', v: 'F' },
      { u: 'F', v: 'G' }, { u: 'G', v: 'H' }, { u: 'H', v: 'F' },
    ],
  };
  const transpose = (spec) => Object.assign({}, spec, { edges: spec.edges.map((e) => Object.assign({}, e, { u: e.v, v: e.u })) });

  function sccFrames(spec, start) {
    const ids = spec.nodes.map((n) => n.id), n = ids.length;
    const order = [start].concat(ids.filter((u) => u !== start));
    const adj = adjacency(spec), radj = adjacency(spec, true);
    const color = {}, d = {}, f = {}, comp = {};
    ids.forEach((u) => { color[u] = 'white'; });
    const finish = [], tree1 = {}, tree2 = {}, comps = [];
    const stack = [];
    const F = [];
    let time = 0;

    // 第一階段：在原圖 G 上做 DFS，記下結束時間
    const snap1 = (o) => {
      const node = {}, nodeSub = {};
      ids.forEach((u) => {
        if (color[u] === 'gray') { node[u] = 'frontier'; nodeSub[u] = `${d[u]}/?`; }
        if (color[u] === 'black') { node[u] = 'done'; nodeSub[u] = `${d[u]}/${f[u]}`; }
      });
      if (stack.length) node[stack[stack.length - 1]] = 'current';
      const edge = {};
      Object.keys(tree1).forEach((k) => { edge[k] = 'tree'; });
      if (o.edge != null) edge[o.edge] = 'active';
      const cells = ids.map((_, i) => finish[i] ?? '');
      const marks = {}, states = {};
      finish.forEach((u, i) => { marks[i] = `f=${f[u]}`; states[i] = 'done'; });
      if (o.fresh) states[finish.length - 1] = 'changed';
      F.push({ phase: 1, node, nodeSub, edge, cells, marks, states, line: o.line, msg: o.msg });
    };
    snap1({ line: 9, msg: `第一步：在原來的圖 G 上做一次完整的 DFS（從 ${start} 開始），目的只有一個：記下每個點的結束時間 f。下方會依結束的先後，把點一個一個排起來。` });
    const visit1 = (u, from, k0) => {
      time++;
      d[u] = time;
      color[u] = 'gray';
      stack.push(u);
      snap1({ line: 4, edge: k0, msg: from == null ? `時間 ${time}：從 ${u} 出發，記下 d = ${time}。` : `時間 ${time}：沿著 ${from} → ${u} 走到 ${u}，記下 d = ${time}。` });
      for (const { v, k } of adj[u]) {
        if (color[v] !== 'white') continue;
        tree1[k] = true;
        visit1(v, u, k);
      }
      time++;
      f[u] = time;
      color[u] = 'black';
      stack.pop();
      finish.push(u);
      snap1({ line: 8, fresh: true, msg: `時間 ${time}：${u} 能走的路都走完了，結束時間 f = ${time}，排到下方清單的第 ${finish.length} 個。` });
    };
    order.forEach((u) => { if (color[u] === 'white') visit1(u, null, null); });

    // 第二階段：在轉置圖 Gᵀ 上，依結束時間由大到小做 DFS
    const seq = finish.slice().reverse();
    const visiting = {};
    let blockedCount = 0;
    const snap2 = (o) => {
      const node = {}, nodeSub = {};
      ids.forEach((u) => {
        nodeSub[u] = `f=${f[u]}`;
        if (comp[u] != null) node[u] = COMP[comp[u] % COMP.length];
      });
      if (o.current) node[o.current] = 'current';
      const edge = {};
      Object.keys(tree2).forEach((k) => { edge[k] = 'tree'; });
      if (o.edge != null) edge[o.edge] = o.blocked ? 'bad active' : 'active';
      const marks = {}, states = {};
      seq.forEach((u, i) => {
        marks[i] = `f=${f[u]}`;
        if (comp[u] != null) states[i] = COMP[comp[u] % COMP.length];
        if (u === o.pick) states[i] = 'current';
      });
      F.push({ phase: 2, node, nodeSub, edge, cells: seq.slice(), marks, states, line: o.line, msg: o.msg });
    };
    snap2({ line: 12, msg: `第二步：把每一條邊都反過來，得到轉置圖 Gᵀ。同一個強連通分量裡的點，反過來之後還是可以互相到達；但是分量和分量之間的箭頭，全部都換了方向。下方的清單也改成依結束時間由大到小排列。` });
    const visit2 = (u, c, members) => {
      comp[u] = c;
      members.push(u);
      visiting[u] = true;
      snap2({ line: 19, current: u, msg: `在 Gᵀ 上走到 ${u}，把它收進第 ${c + 1} 個分量。目前收到：${listText(members)}。` });
      for (const { v, k } of radj[u]) {
        if (comp[v] == null) {
          tree2[k] = true;
          snap2({ line: 22, current: u, edge: k, msg: `Gᵀ 上有箭頭 ${u} → ${v}（原圖裡是 ${v} → ${u}），${v} 還沒有分量，走過去。` });
          visit2(v, c, members);
        } else if (comp[v] !== c) {
          blockedCount++;
          snap2({
            line: 21, current: u, edge: k, blocked: true,
            msg: blockedCount === 1
              ? `Gᵀ 上有箭頭 ${u} → ${v}，但 ${v} 已經屬於第 ${comp[v] + 1} 個分量了，不能走過去。這就是整個方法的關鍵：因為依 f 由大到小處理，往外的箭頭只會碰到已經收好的分量，DFS 才不會跑出自己的分量。`
              : `Gᵀ 上的箭頭 ${u} → ${v} 通往已經收好的第 ${comp[v] + 1} 個分量，一樣不走過去。`,
          });
        }
      }
    };
    let skippedNote = [];
    seq.forEach((u) => {
      if (comp[u] != null) { skippedNote.push(u); return; }
      const c = comps.length;
      const members = [];
      snap2({
        line: 25, pick: u,
        msg: `${skippedNote.length ? `${listText(skippedNote)} 已經有分量了，跳過。` : ''}依結束時間由大到小，下一個還沒有分量的點是 ${u}（f = ${f[u]}）。在 Gᵀ 上從 ${u} 出發做 DFS，走得到的點就是 ${u} 所在的強連通分量。`,
      });
      skippedNote = [];
      visit2(u, c, members);
      comps.push(members);
      snap2({ line: 28, pick: u, msg: `從 ${u} 出發，在 Gᵀ 上一共走到了 ${listText(members)}，它們就是第 ${c + 1} 個強連通分量：彼此都可以互相到達。` });
    });

    // 最後：回到原圖，標出分量之間的邊
    const between = [], seen = {};
    const name = (c) => `{${comps[c].slice().sort().join(', ')}}`;
    const edge = {};
    spec.edges.forEach((e, k) => {
      if (comp[e.u] === comp[e.v]) return;
      edge[k] = 'active';
      const key = `${comp[e.u]}>${comp[e.v]}`;
      if (!seen[key]) { seen[key] = true; between.push(`${name(comp[e.u])} → ${name(comp[e.v])}`); }
    });
    const node = {}, nodeSub = {};
    ids.forEach((u) => { node[u] = COMP[comp[u] % COMP.length]; nodeSub[u] = `${d[u]}/${f[u]}`; });
    const marks = {}, states = {};
    seq.forEach((u, i) => { marks[i] = `f=${f[u]}`; states[i] = COMP[comp[u] % COMP.length]; });
    F.push({
      phase: 1, node, nodeSub, edge, cells: seq.slice(), marks, states, line: 29,
      msg: `完成！回到原圖 G 來看，一共有 ${comps.length} 個強連通分量：${listText(comps.map((_, c) => name(c)))}。${between.length ? `亮起來的是分量之間的邊：${listText(between)}。` : ''}把每個分量縮成一個點，得到的「分量圖」一定沒有環。`,
    });
    return F;
  }

  function setupScc(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), tDiv = V.el('div'), cDiv = V.el('div');
    stage.replaceChildren(gDiv, tDiv, cDiv);
    V.legend(fig, [['current', '正在處理的點'], ['frontier', '灰色：還沒結束'], ['done', '第一步：已經結束'], ['tree', 'DFS 走過的邊'], ['bad', '碰到別的分量'], ['found', '分量（每個分量一種顏色）']]);
    const gRender = V.graph(gDiv, Object.assign({ label: '原來的有向圖 G' }, SCC_SPEC));
    const tRender = V.graph(tDiv, Object.assign({ label: '轉置圖：每一條邊都反過來' }, transpose(SCC_SPEC)));
    const cRender = V.cells(cDiv, { index: false });
    const player = new V.Player(fig, (f) => {
      gDiv.hidden = f.phase !== 1;
      tDiv.hidden = f.phase === 1;
      (f.phase === 1 ? gRender : tRender)(f);
      cRender(f);
    });
    const startSel = select(SCC_SPEC.nodes.map((n) => [n.id, n.id]), (v) => player.load(sccFrames(SCC_SPEC, v)));
    player.extra.append(V.field('第一次 DFS 從哪裡開始', startSel));
    player.load(sccFrames(SCC_SPEC, 'A'));
  }

  /* ------------------------------------------------------------------ */
  V.register('ch20-graph-repr', setupRepr, () => {
    const rand = seeded(20);
    const out = [];
    [REPR_DEFAULT, randomReprPairs(rand), randomReprPairs(rand), randomReprPairs(rand)].forEach((pairs) => {
      ['list', 'matrix'].forEach((mode) => [false, true].forEach((dir) => out.push(reprFrames(pairs, dir, mode))));
    });
    return out;
  });
  V.register('ch20-dfs', setupDfs, () => {
    const out = [];
    Object.keys(DFS_PRESETS).forEach((k) => DFS_PRESETS[k].spec.nodes.forEach((nd) => out.push(dfsFrames(DFS_PRESETS[k].spec, nd.id))));
    return out;
  });
  V.register('ch20-topo-dfs', (fig) => setupTopo(fig, 'dfs'), () => Object.keys(TOPO_PRESETS).map(topoDfsFrames));
  V.register('ch20-topo-kahn', (fig) => setupTopo(fig, 'kahn'), () => Object.keys(TOPO_PRESETS).map(topoKahnFrames));
  V.register('ch20-scc', setupScc, () => SCC_SPEC.nodes.map((nd) => sccFrames(SCC_SPEC, nd.id)));
})();
