/*
 * 第 21 章　最小生成樹：互動圖解
 *   ch21-kruskal   Kruskal：邊由短到長排好，用不相交集合判斷兩端是否已經相通，會形成環的邊就跳過
 *   ch21-prim      Prim：從一個城鎮開始長出一棵樹，每次接上「離樹最近」的城鎮（小字是 key）
 *   ch21-cut       切割性質探索：點選城鎮分成兩邊，看橫跨的邊與最輕的那一條，親手一條一條蓋出最小生成樹
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用：八個城鎮、十三條可以鋪光纖的路線                                 */
  /* ------------------------------------------------------------------ */
  const TOWN_NODES = [
    { id: 'A', x: 70, y: 90 }, { id: 'B', x: 220, y: 50 }, { id: 'C', x: 380, y: 60 }, { id: 'D', x: 530, y: 110 },
    { id: 'E', x: 90, y: 250 }, { id: 'F', x: 250, y: 180 }, { id: 'G', x: 410, y: 230 }, { id: 'H', x: 540, y: 270 },
  ];
  const IDS = TOWN_NODES.map((n) => n.id);
  const TOWN_EDGES = [
    ['A', 'B', 4], ['A', 'E', 7], ['A', 'F', 9], ['B', 'F', 3], ['B', 'C', 8], ['C', 'F', 6], ['C', 'D', 5],
    ['C', 'G', 10], ['D', 'G', 2], ['D', 'H', 12], ['E', 'F', 11], ['F', 'G', 1], ['G', 'H', 13],
  ];
  // 分量（組）的顏色：都是 GUIDE 允許的狀態名稱
  const COMP = ['found', 'pivot', 'key', 'compare', 'path'];
  const listText = (xs) => xs.join('、');
  const ename = (e) => `${e[0]}–${e[1]}`;

  const townSpec = (edges, label) => ({
    width: 610, height: 330, r: 20, label,
    nodes: TOWN_NODES,
    edges: edges.map(([u, v, w]) => ({ u, v, w })),
  });

  function seeded(seed) {
    let x = seed >>> 0;
    return (lo, hi) => {
      x = (x * 1664525 + 1013904223) >>> 0;
      return lo + (x % (hi - lo + 1));
    };
  }
  /** 換一組長度：distinct = true 時長度全部不同（1～20 裡挑），否則只用 1～4（會有很多一樣長的邊）。 */
  function reweight(rand, distinct) {
    const pool = [];
    for (let w = 1; w <= 20; w++) pool.push(w);
    for (let k = pool.length - 1; k > 0; k--) { const j = rand(0, k); [pool[k], pool[j]] = [pool[j], pool[k]]; }
    return TOWN_EDGES.map(([u, v], k) => [u, v, distinct ? pool[k] : rand(1, 4)]);
  }

  /** 不相交集合森林（依大小合併），另外記住每一組的顏色，讓合併前後的顏色盡量不變。 */
  function makeSets() {
    const parent = {}, size = {}, color = {};
    IDS.forEach((u) => { parent[u] = u; size[u] = 1; });
    const find = (x) => { while (parent[x] !== x) x = parent[x]; return x; };
    const union = (a, b) => {
      let ra = find(a), rb = find(b);
      if (ra === rb) return ra;
      if (size[ra] < size[rb]) [ra, rb] = [rb, ra];
      parent[rb] = ra;
      size[ra] += size[rb];
      if (color[ra] == null) color[ra] = color[rb] ?? COMP.find((c) => !Object.values(color).includes(c)) ?? COMP[0];
      delete color[rb];
      return ra;
    };
    const nodeColors = () => {
      const node = {};
      IDS.forEach((u) => { const r = find(u); if (size[r] > 1) node[u] = color[r]; });
      return node;
    };
    return { find, union, nodeColors, size };
  }

  /** 在已選的邊（森林）裡找 u 到 v 的路徑，回傳點的陣列。 */
  function forestPath(edges, chosen, u, v) {
    const adj = {};
    IDS.forEach((x) => { adj[x] = []; });
    chosen.forEach((k) => { const [a, b] = edges[k]; adj[a].push(b); adj[b].push(a); });
    const prev = { [u]: null }, queue = [u];
    while (queue.length) {
      const x = queue.shift();
      if (x === v) break;
      adj[x].forEach((y) => { if (!(y in prev)) { prev[y] = x; queue.push(y); } });
    }
    if (!(v in prev)) return [];
    const path = [];
    for (let x = v; x != null; x = prev[x]) path.unshift(x);
    return path;
  }

  /* ================================================================== */
  /* 1. Kruskal                                                          */
  /* ================================================================== */
  function kruskalFrames(edges) {
    const n = IDS.length, m = edges.length;
    const order = edges.map((_, k) => k).sort((a, b) => edges[a][2] - edges[b][2] || a - b);
    const sets = makeSets();
    const status = {};            // 邊的索引 → 'take' 或 'skip'
    const chosen = [];
    let total = 0;
    const F = [];
    const snap = (o) => {
      const node = sets.nodeColors(), nodeSub = {};
      IDS.forEach((u) => { nodeSub[u] = `組 ${sets.find(u)}`; });
      const edge = {};
      Object.keys(status).forEach((k) => { edge[k] = status[k] === 'take' ? 'tree' : 'dim'; });
      if (o.edge != null) edge[o.edge] = o.reject ? 'bad active' : (status[o.edge] === 'take' ? 'tree active' : 'active');
      const cells = order.map((k) => edges[k][2]);
      const marks = {}, states = {};
      order.forEach((k, i) => {
        marks[i] = ename(edges[k]);
        if (status[k] === 'take') states[i] = 'sorted';
        else if (status[k] === 'skip') states[i] = 'bad';
        else if (o.finished) states[i] = 'dim';
      });
      if (o.pos != null) states[o.pos] = 'compare';
      F.push({ node, nodeSub, edge, cells, marks, states, line: o.line, msg: o.msg });
    };

    snap({
      line: 4,
      msg: `有 ${n} 個城鎮、${m} 條可以鋪設光纖的路線，路線上的數字是鋪設的成本。一開始每個城鎮自成一組（小字是它所屬的組）。下方把 ${m} 條路線依成本由小到大排好，Kruskal 會從最便宜的開始，一條一條決定要不要。`,
    });
    let finishedEarly = false;
    for (let i = 0; i < order.length; i++) {
      const k = order[i];
      const [u, v, w] = edges[k];
      const ru = sets.find(u), rv = sets.find(v);
      snap({
        line: 5, edge: k, pos: i,
        msg: `接下來最便宜的是 ${u}–${v}（成本 ${w}）。查一查兩端屬於哪一組：${u} 在組 ${ru}，${v} 在組 ${rv}${ru === rv ? '，是同一組。' : '，是不同的組。'}`,
      });
      if (ru !== rv) {
        status[k] = 'take';
        chosen.push(k);
        total += w;
        const r = sets.union(u, v);
        snap({
          line: 8, edge: k, pos: i,
          msg: `${u} 和 ${v} 原本不相通，接上這條線不會形成環，所以選它！兩組合併成組 ${r}。目前選了 ${chosen.length} 條，總成本 ${total}。`,
        });
      } else {
        const path = forestPath(edges, chosen, u, v);
        status[k] = 'skip';
        snap({
          line: 12, edge: k, pos: i, reject: true,
          msg: `${u} 和 ${v} 早就相通了：沿著已經選好的 ${path.join('–')} 就走得到。再接 ${u}–${v} 只會繞出一個環、多花 ${w}，所以跳過它。`,
        });
      }
      if (chosen.length === n - 1) {
        const rest = order.length - i - 1;
        if (rest > 0) {
          finishedEarly = true;
          snap({
            line: 10, finished: true,
            msg: `已經選了 ${n - 1} 條線，${n} 個城鎮全都在同一組了。剩下的 ${rest} 條不用再看：不管是哪一條，兩端都一定已經相通，接了只會形成環。最小生成樹的總成本是 ${total}。`,
          });
        }
        break;
      }
    }
    if (!finishedEarly) {
      const groups = new Set(IDS.map((u) => sets.find(u))).size;
      snap({
        line: groups === 1 ? 15 : 14, finished: true,
        msg: groups === 1
          ? `每一條線都看過了。選出的 ${chosen.length} 條線把 ${n} 個城鎮連在一起，總成本 ${total}，這就是最小生成樹。`
          : `每一條線都看過了，城鎮還分成 ${groups} 組：這張圖本身就不連通，只能得到每一塊各自的最小生成樹（最小生成森林）。`,
      });
    }
    return F;
  }

  /* ================================================================== */
  /* 2. Prim                                                             */
  /* ================================================================== */
  function primFrames(edges, root) {
    const n = IDS.length;
    const rank = {};
    IDS.forEach((u, i) => { rank[u] = i; });
    const adj = {};
    IDS.forEach((u) => { adj[u] = []; });
    edges.forEach(([u, v, w], k) => { adj[u].push({ v, w, k }); adj[v].push({ v: u, w, k }); });
    IDS.forEach((u) => adj[u].sort((a, b) => rank[a.v] - rank[b.v]));
    const key = {}, via = {}, inTree = {};
    IDS.forEach((u) => { key[u] = Infinity; });
    key[root] = 0;
    let total = 0, count = 0;
    const show = (x) => (x === Infinity ? '∞' : String(x));
    const queue = () => IDS.filter((u) => !inTree[u]).sort((a, b) => key[a] - key[b] || rank[a] - rank[b]);
    const F = [];
    const snap = (o) => {
      const node = {}, nodeSub = {};
      IDS.forEach((u) => {
        nodeSub[u] = `key ${show(key[u])}`;
        if (inTree[u]) node[u] = 'done';
      });
      if (o.current) node[o.current] = 'current';
      if (o.look) node[o.look] = o.better ? 'changed compare' : 'compare';
      const edge = {};
      IDS.forEach((u) => {
        if (via[u] == null) return;
        edge[via[u]] = inTree[u] ? 'tree' : 'compare';
      });
      if (o.edge != null) edge[o.edge] = 'active';
      const q = queue();
      const cells = q.slice(), marks = {}, states = {};
      q.forEach((u, i) => {
        marks[i] = show(key[u]);
        if (u === o.look && o.better) states[i] = 'changed';
      });
      if (o.showMin && q.length) states[0] = 'compare';
      F.push({ node, nodeSub, edge, cells, marks, states, line: o.line, msg: o.msg });
    };

    snap({
      line: 5, showMin: true,
      msg: `從 ${root} 開始長出一棵樹。每個城鎮旁邊的 key 是「目前用一條線把它接到樹上，最便宜要多少」。一開始樹是空的，只有 ${root} 的 key 是 0，其他都是 ∞。下方是依 key 由小到大排隊的優先佇列。`,
    });
    while (count < n) {
      const q = queue();
      const u = q[0];
      if (key[u] === Infinity) {
        snap({ line: 10, msg: `佇列裡剩下的 ${listText(q)} 的 key 都是 ∞，沒有任何一條線能把它們接到樹上：這張圖不連通。` });
        break;
      }
      inTree[u] = true;
      count++;
      const p = via[u] != null ? edges[via[u]] : null;
      if (p) total += key[u];
      snap({
        line: 11, current: u,
        msg: `優先佇列裡 key 最小的是 ${u}（key = ${show(key[u])}）。${p ? `把它連同 ${ename(p)} 這條線（成本 ${p[2]}）一起接到樹上。` : '它是起點，直接放進樹裡。'}現在樹裡有 ${count} 個城鎮，總成本 ${total}。`,
      });
      for (const { v, w, k } of adj[u]) {
        if (inTree[v]) continue;
        const old = key[v];
        const better = w < old;
        if (better) { key[v] = w; via[v] = k; }
        snap({
          line: better ? 15 : 14, current: u, look: v, better, edge: k,
          msg: better
            ? `看 ${u} 的鄰居 ${v}：線 ${u}–${v} 的成本 ${w} 比 ${v} 原本的 key ${show(old)} 便宜，把 ${v} 的 key 改成 ${w}，並記下「從 ${u} 接過來最划算」。`
            : `看 ${u} 的鄰居 ${v}：線 ${u}–${v} 的成本 ${w} 沒有比 ${v} 原本的 key ${show(old)} 便宜，維持原樣。`,
        });
      }
    }
    if (count === n) {
      snap({
        line: 17,
        msg: `${n} 個城鎮全部接上了！標出來的 ${n - 1} 條線就是最小生成樹，總成本 ${total}。換一個起點試試看：長的順序會不一樣，但總成本會一模一樣。`,
      });
    }
    return F;
  }

  /* ================================================================== */
  /* 3. 切割性質探索                                                      */
  /* ================================================================== */
  /** 根據切割的一邊 S（Set）和籃子 A（已選的線，Set，存邊的索引），算出畫面與說明。 */
  function cutFrame(edges, S, A) {
    const n = IDS.length;
    const node = {}, edge = {};
    IDS.forEach((u) => { if (S.has(u)) node[u] = 'key'; });
    const crossing = [], cutA = [];
    edges.forEach(([u, v], k) => {
      if (S.has(u) === S.has(v)) return;
      if (A.has(k)) cutA.push(k); else crossing.push(k);
    });
    A.forEach((k) => { edge[k] = 'tree'; });
    crossing.forEach((k) => { edge[k] = 'compare'; });
    cutA.forEach((k) => { edge[k] = 'bad'; });
    let totalA = 0;
    A.forEach((k) => { totalA += edges[k][2]; });
    const side = IDS.filter((u) => S.has(u)), other = IDS.filter((u) => !S.has(u));
    const result = { node, edge, canAdd: false, light: null };

    if (A.size === n - 1) {
      result.msg = `籃子裡已經有 ${n - 1} 條線，把 ${n} 個城鎮全部連在一起了，這就是一棵最小生成樹，總成本 ${totalA}。每一條都是當時某個切割的輕邊，切割性質保證了每一步都安全。按「全部重來」可以再玩一次。`;
      return result;
    }
    if (!side.length || !other.length) {
      result.msg = A.size
        ? `籃子裡目前有 ${A.size} 條線（總成本 ${totalA}）。再點選一些城鎮，做出一個不會切斷籃子裡任何一條線的切割，找下一條輕邊。小提示：已經用籃子裡的線連在一起的城鎮，整群放在同一邊，就不會切斷它們。`
        : '點一下城鎮（或下面的按鈕），把它放進切割的 S 這一邊。切割會把城鎮分成兩群，橫跨兩群的線會亮起來，最輕的那一條會特別標出來。';
      return result;
    }
    if (cutA.length) {
      result.msg = `S 這一邊是 ${listText(side)}。這個切割把籃子裡的 ${listText(cutA.map((k) => ename(edges[k])))} 切斷了（特別標出來的那幾條），也就是沒有「尊重」籃子，這時候切割性質不保證什麼。換一種切法，讓籃子裡的線都不要橫跨兩邊。`;
      return result;
    }
    let best = Infinity;
    crossing.forEach((k) => { best = Math.min(best, edges[k][2]); });
    const lights = crossing.filter((k) => edges[k][2] === best);
    lights.forEach((k) => { edge[k] = 'good'; });
    const pick = lights[0];
    const crossText = crossing.map((k) => `${ename(edges[k])}（${edges[k][2]}）`);
    result.canAdd = true;
    result.light = pick;
    result.msg = `S 這一邊是 ${listText(side)}，另一邊是 ${listText(other)}。橫跨兩邊的線有 ${crossing.length} 條：${listText(crossText)}。其中最輕的是 ${ename(edges[pick])}（成本 ${best}）${lights.length > 1 ? `，和 ${listText(lights.slice(1).map((k) => ename(edges[k])))} 一樣輕，挑哪一條都可以` : ''}。${A.size ? '這個切割沒有切斷籃子裡的任何一條線，所以' : ''}切割性質保證：把這條輕邊放進籃子，籃子裡的線仍然全都屬於某一棵最小生成樹。`;
    return result;
  }

  /** 依目前籃子裡的線，把城鎮分成幾群（用來「幫我挑一個切割」）。 */
  function groupsOf(edges, A) {
    const sets = makeSets();
    A.forEach((k) => sets.union(edges[k][0], edges[k][1]));
    const groups = {};
    IDS.forEach((u) => { const r = sets.find(u); (groups[r] = groups[r] || []).push(u); });
    return Object.values(groups);
  }

  function setupCut(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const msg = fig.querySelector('.viz-msg');
    V.legend(fig, [['key', '切割的 S 這一邊'], ['compare', '橫跨切割的線'], ['good', '最輕的橫跨線（輕邊）'], ['tree', '已經放進籃子的線'], ['bad', '被切斷的籃子裡的線']]);
    const edges = TOWN_EDGES;
    const render = V.graph(stage, townSpec(edges, '八個城鎮與可以鋪設光纖的路線，可以點選城鎮來做切割'));
    const S = new Set(), A = new Set();
    let current = null;

    const controls = V.el('div', 'viz-controls');
    const row = V.el('div', 'viz-buttons');
    const extra = V.el('div', 'viz-extra');
    controls.append(row, extra);
    msg.after(controls);
    const toggles = IDS.map((u) => {
      const b = V.button(u, () => toggle(u));
      b.setAttribute('aria-pressed', 'false');
      b.setAttribute('aria-label', `把城鎮 ${u} 放進或移出 S 這一邊`);
      return b;
    });
    row.append(...toggles);
    const addBtn = V.button('把輕邊放進籃子', () => {
      if (!current || !current.canAdd) return;
      A.add(current.light);
      S.clear();
      update();
    }, 'primary');
    extra.append(
      addBtn,
      V.button('幫我挑一個切割', () => {
        const groups = groupsOf(edges, A);
        if (groups.length < 2) return;
        S.clear();
        groups[V.rand(0, groups.length - 1)].forEach((u) => S.add(u));
        update();
      }),
      V.button('清空切割', () => { S.clear(); update(); }),
      V.button('全部重來', () => { S.clear(); A.clear(); update(); }),
    );
    function toggle(u) {
      if (S.has(u)) S.delete(u); else S.add(u);
      update();
    }
    function update() {
      current = cutFrame(edges, S, A);
      render(current);
      msg.textContent = current.msg;
      addBtn.disabled = !current.canAdd;
      toggles.forEach((b, i) => {
        const on = S.has(IDS[i]);
        b.setAttribute('aria-pressed', String(on));
        b.classList.toggle('primary', on);
      });
    }
    stage.querySelectorAll('g.node').forEach((g, i) => {
      g.style.cursor = 'pointer';
      g.addEventListener('click', () => toggle(IDS[i]));
    });
    update();
  }

  /* ------------------------------------------------------------------ */
  /* Kruskal、Prim 的播放器                                               */
  /* ------------------------------------------------------------------ */
  function setupMst(fig, which) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), cDiv = V.el('div');
    stage.replaceChildren(gDiv, cDiv);
    V.legend(fig, which === 'kruskal'
      ? [['compare', '正在考慮的線'], ['tree', '選進最小生成樹'], ['bad', '會形成環，跳過'], ['found', '同一組的城鎮（每組一種顏色）']]
      : [['current', '剛接上樹的城鎮'], ['done', '已經在樹裡'], ['active', '正在檢查的線'], ['compare', '目前最划算的候選線'], ['tree', '樹上的線']]);
    let edges = TOWN_EDGES, root = 'A', gRender = null;
    const cRender = V.cells(cDiv, { index: false });
    const player = new V.Player(fig, (f) => { gRender(f); cRender(f); });
    const run = () => {
      gRender = V.graph(gDiv, townSpec(edges, which === 'kruskal' ? 'Kruskal 演算法的城鎮地圖' : 'Prim 演算法的城鎮地圖'));
      player.load(which === 'kruskal' ? kruskalFrames(edges) : primFrames(edges, root));
    };
    if (which === 'prim') {
      const s = V.el('select');
      IDS.forEach((u) => { const o = V.el('option', null, u); o.value = u; s.append(o); });
      s.addEventListener('change', () => { root = s.value; run(); });
      player.extra.append(V.field('從哪個城鎮開始', s));
    }
    player.extra.append(
      V.button('換一組隨機成本', () => { edges = reweight(V.rand, true); run(); }),
      V.button('很多一樣的成本', () => { edges = reweight(V.rand, false); run(); }),
      V.button('回到預設', () => { edges = TOWN_EDGES; run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  const variants = () => {
    const rand = seeded(21);
    return [TOWN_EDGES, reweight(rand, true), reweight(rand, false), reweight(rand, false)];
  };
  V.register('ch21-kruskal', (fig) => setupMst(fig, 'kruskal'), () => variants().map(kruskalFrames));
  V.register('ch21-prim', (fig) => setupMst(fig, 'prim'), () => {
    const out = [];
    variants().forEach((edges) => IDS.forEach((r) => out.push(primFrames(edges, r))));
    return out;
  });
  V.register('ch21-cut', setupCut, () => {
    // 模擬讀者：每次都挑「已選線分出的第一群」當切割，加進輕邊，直到蓋完
    const F = [];
    const S = new Set(), A = new Set();
    F.push(cutFrame(TOWN_EDGES, S, A));
    S.add('A'); S.add('B');
    F.push(cutFrame(TOWN_EDGES, S, A));
    for (let guard = 0; guard < 20; guard++) {
      const groups = groupsOf(TOWN_EDGES, A);
      if (groups.length < 2) break;
      S.clear();
      groups[guard % groups.length].forEach((u) => S.add(u));
      const f = cutFrame(TOWN_EDGES, S, A);
      F.push(f);
      if (!f.canAdd) throw new Error('尊重 A 的切割一定找得到輕邊');
      A.add(f.light);
    }
    S.clear();
    F.push(cutFrame(TOWN_EDGES, S, A));
    S.add('F');
    F.push(cutFrame(TOWN_EDGES, S, A));
    let total = 0;
    A.forEach((k) => { total += TOWN_EDGES[k][2]; });
    if (A.size !== IDS.length - 1 || total !== 34) throw new Error(`切割性質蓋出的樹不對：${total}`);
    // 切斷 A 的情況
    const A2 = new Set([11]);
    F.push(cutFrame(TOWN_EDGES, new Set(['F']), A2));
    return F;
  });
})();
