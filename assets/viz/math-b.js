/*
 * 附錄 B 集合、關係、函數、圖與樹 — 互動圖解
 *
 *   appB-relation     關係的四個性質：自反、對稱、反對稱、遞移（可以自己點格子）
 *   appB-graph        無向圖探索：度數、連通元件、環，判斷是不是樹或森林（可以自己加邊、拿掉邊）
 *   appB-rooted-tree  自由樹選一個根，一層一層變成有根樹：深度、高度、葉子
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  const subStage = (stage, caption) => {
    if (caption) stage.append(V.el('p', 'fine', caption));
    const d = V.el('div', 'viz-stage');
    stage.append(d);
    return d;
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
  const letter = (k) => String.fromCharCode(65 + k);
  const listText = (arr) => arr.join('、');

  /* ------------------------------------------------------------------ */
  /* appB-relation：關係的性質                                            */
  /* ------------------------------------------------------------------ */
  const RELATIONS = [
    ['mod3', 'a 和 b 除以 3 的餘數相同', (a, b) => a % 3 === b % 3],
    ['parity', 'a + b 是偶數', (a, b) => (a + b) % 2 === 0],
    ['divides', 'a 整除 b', (a, b) => b % a === 0],
    ['le', 'a ≤ b', (a, b) => a <= b],
    ['lt', 'a < b', (a, b) => a < b],
    ['near', '|a − b| ≤ 1', (a, b) => Math.abs(a - b) <= 1],
    ['custom', '自己點格子決定', null],
  ];
  const CLASS_COLORS = ['good', 'key', 'pivot', 'found', 'current', 'path'];

  function relationFrames(R, name) {
    const n = R.length, F = [];
    const grid = R.map((row) => row.map((x) => (x ? '✓' : '')));
    const cell = (a, b) => `(${a + 1},${b + 1})`;
    const snap = (line, states, msg) => F.push({ line, grid, states, msg });
    const checked = (cls, skipDiag) => {
      const s = {};
      R.forEach((row, a) => row.forEach((x, b) => { if (x && !(skipDiag && a === b)) s[`${a},${b}`] = cls; }));
      return s;
    };
    let count = 0;
    R.forEach((row) => row.forEach((x) => { if (x) count++; }));
    snap(2, {}, `這是集合 {${V.span(1, n).join(', ')}} 上的一個關係 R：「${name}」。第 a 列、第 b 行打勾，代表 a R b 成立，一共有 ${count} 對。接下來一項一項檢查它有哪些性質。`);

    // 自反
    const diag = {};
    for (let a = 0; a < n; a++) diag[`${a},${a}`] = 'compare';
    snap(3, diag, `自反性（reflexive）：每個元素都要和自己有關係，也就是對角線上的 (1,1)、(2,2)、…、(${n},${n}) 要全部打勾。`);
    const missing = V.span(0, n - 1).filter((a) => !R[a][a]);
    const refl = missing.length === 0, irrefl = missing.length === n;
    const dres = {};
    for (let a = 0; a < n; a++) dres[`${a},${a}`] = R[a][a] ? 'good' : 'bad';
    snap(3, dres, refl ? '對角線全部打勾，所以 R 是自反的。' : `對角線上的 ${listText(missing.map((a) => cell(a, a)))} 沒有打勾，所以 R 不是自反的。${irrefl ? '而且對角線一格都沒有勾：沒有任何元素和自己有關係，這叫做反自反（irreflexive）。' : ''}`);

    // 對稱
    let symBad = null;
    for (let a = 0; a < n && !symBad; a++) for (let b = 0; b < n; b++) if (R[a][b] && !R[b][a]) { symBad = [a, b]; break; }
    snap(4, checked('compare'), '對稱性（symmetric）：只要 a R b，就要有 b R a。在表格上的意思是：把對角線當成一面鏡子，每一個打勾的格子，鏡子另一邊的格子也要打勾。');
    const sym = !symBad;
    if (symBad) {
      const [a, b] = symBad;
      snap(4, { [`${a},${b}`]: 'compare', [`${b},${a}`]: 'bad' }, `${cell(a, b)} 打勾了，但鏡子另一邊的 ${cell(b, a)} 沒有：${a + 1} R ${b + 1} 成立，${b + 1} R ${a + 1} 卻不成立，所以 R 不是對稱的。`);
    } else {
      snap(4, checked('good'), count ? '每一個打勾的格子，鏡子另一邊也都打勾了，所以 R 是對稱的。' : 'R 一對都沒有，所以找不到任何反例，R 是對稱的。這種「因為沒有反例而成立」的情況，叫做空虛地成立（vacuously true）。');
    }

    // 反對稱
    let antiBad = null;
    for (let a = 0; a < n && !antiBad; a++) for (let b = a + 1; b < n; b++) if (R[a][b] && R[b][a]) { antiBad = [a, b]; break; }
    snap(5, checked('compare', true), '反對稱性（antisymmetric）：兩個「不同」的元素，不能互相都有關係。在表格上，鏡子兩邊的格子（對角線不算）不能同時打勾。');
    const anti = !antiBad;
    if (antiBad) {
      const [a, b] = antiBad;
      snap(5, { [`${a},${b}`]: 'bad', [`${b},${a}`]: 'bad' }, `${cell(a, b)} 和 ${cell(b, a)} 都打勾了，但 ${a + 1} ≠ ${b + 1}，所以 R 不是反對稱的。`);
    } else {
      snap(5, checked('good', true), '沒有任何兩個不同的元素互相都有關係，所以 R 是反對稱的。注意「對稱」和「反對稱」並不是相反詞：一個關係可以兩個都是，也可以兩個都不是。');
    }

    // 遞移
    let trBad = null;
    for (let a = 0; a < n && !trBad; a++) {
      for (let b = 0; b < n && !trBad; b++) {
        if (!R[a][b]) continue;
        for (let c = 0; c < n; c++) if (R[b][c] && !R[a][c]) { trBad = [a, b, c]; break; }
      }
    }
    snap(9, checked('compare'), '遞移性（transitive）：只要 a R b 而且 b R c，就要有 a R c。像接力一樣：從 a 能到 b、從 b 能到 c，那 a 也要能直接到 c。程式先把每個元素「能直接到的點」收集成 after，再檢查：對每一個 a R b，b 能到的點，a 也都要能到，也就是 after[b] <= after[a]（子集合）。');
    const trans = !trBad;
    if (trBad) {
      const [a, b, c] = trBad;
      snap(9, { [`${a},${b}`]: 'compare', [`${b},${c}`]: 'compare', [`${a},${c}`]: 'bad' }, `${cell(a, b)} 和 ${cell(b, c)} 都打勾了，照理說 ${cell(a, c)} 也要打勾，但它沒有：${c + 1} 在 after[${b + 1}] 裡，卻不在 after[${a + 1}] 裡，所以 R 不是遞移的。`);
    } else {
      snap(9, checked('good'), '把所有「a R b 而且 b R c」的組合都檢查過了，(a, c) 也都有打勾，所以 R 是遞移的。');
    }

    // 總結
    if (refl && sym && trans) {
      const seen = Array(n).fill(false), classes = [], states = {};
      for (let a = 0; a < n; a++) {
        if (seen[a]) continue;
        const cls = V.span(0, n - 1).filter((b) => R[a][b]);
        cls.forEach((b) => { seen[b] = true; });
        classes.push(cls);
      }
      classes.forEach((cls, k) => cls.forEach((a) => cls.forEach((b) => { states[`${a},${b}`] = CLASS_COLORS[k % CLASS_COLORS.length]; })));
      snap(10, states, `R 同時是自反、對稱、遞移的，所以它是等價關係（equivalence relation）。它把這 ${n} 個元素分成 ${classes.length} 個等價類：${listText(classes.map((c) => `{${c.map((a) => a + 1).join(', ')}}`))}（表格上用不同顏色標出）。同一類裡的元素兩兩都有關係，不同類之間完全沒有關係，而且每個元素剛好屬於一類。`);
    } else if (refl && anti && trans) {
      let inc = null;
      for (let a = 0; a < n && !inc; a++) for (let b = a + 1; b < n; b++) if (!R[a][b] && !R[b][a]) { inc = [a, b]; break; }
      const states = checked('good');
      if (inc) { states[`${inc[0]},${inc[1]}`] = 'compare'; states[`${inc[1]},${inc[0]}`] = 'compare'; }
      snap(10, states, `R 是自反、反對稱、遞移的，所以它是偏序（partial order）。${inc ? `不過 ${inc[0] + 1} 和 ${inc[1] + 1} 互相都沒有關係（黃色的兩格都沒勾），這兩個元素「無法比較」，所以它不是全序。` : '而且任意兩個元素都能比較（不是 a R b 就是 b R a），所以它還是全序（total order），可以把所有元素排成一直線。'}`);
    } else if (irrefl && trans) {
      snap(10, checked('good'), 'R 是反自反、遞移的（這兩個性質加起來，自動保證了反對稱）。這種關係叫做嚴格偏序（strict partial order），「小於」就是最典型的例子：它和「小於或等於」只差在對角線。');
    } else {
      const props = [refl && '自反', sym && '對稱', anti && '反對稱', trans && '遞移'].filter(Boolean);
      snap(10, {}, `R ${props.length ? `有${listText(props)}這${props.length === 1 ? '個' : '幾個'}性質` : '這四個性質一個都沒有'}，但是湊不成等價關係（需要自反＋對稱＋遞移），也湊不成偏序（需要自反＋反對稱＋遞移）。試著在表格上點幾下，把它修成等價關係或偏序看看。`);
    }
    return F;
  }

  const relationMatrix = (n, rule) => V.span(1, n).map((a) => V.span(1, n).map((b) => rule(a, b)));

  function setupRelation(fig) {
    const n = 6;
    const player = V.mount(fig, (stage) => V.matrix(stage, {
      rowLabels: V.span(1, n).map(String), colLabels: V.span(1, n).map(String), corner: 'a ＼ b',
    }), [['compare', '正在檢查的格子'], ['good', '符合規則'], ['bad', '反例：違反規則的格子'], ['key', '等價類（不同顏色是不同的類）']]);
    const sel = selectBox(RELATIONS.map(([k, label]) => [k, label]), 'mod3');
    let R = relationMatrix(n, RELATIONS[0][2]);
    const nameOf = () => (sel.value === 'custom' ? '自己點出來的關係' : RELATIONS.find((r) => r[0] === sel.value)[1]);
    const run = (toEnd) => {
      const F = relationFrames(R, nameOf());
      player.load(F);
      if (toEnd) player.go(F.length - 1);
    };
    sel.addEventListener('change', () => {
      const rule = RELATIONS.find((r) => r[0] === sel.value)[2];
      if (rule) R = relationMatrix(n, rule);
      run(false);
    });
    const stage = fig.querySelector('.viz-stage');
    stage.addEventListener('click', (e) => {
      const td = e.target && e.target.closest ? e.target.closest('td') : null;
      if (!td) return;
      const tr = td.parentNode;
      const r = Array.from(tr.parentNode.children).indexOf(tr);
      const c = Array.from(tr.children).indexOf(td) - 1;
      if (r < 0 || c < 0 || r >= n || c >= n) return;
      R = R.map((row) => row.slice());
      R[r][c] = !R[r][c];
      sel.value = 'custom';
      run(true);
    });
    player.extra.append(
      V.field('關係', sel),
      V.button('全部清掉', () => { R = relationMatrix(n, () => false); sel.value = 'custom'; run(true); }),
    );
    run(false);
  }

  /* ------------------------------------------------------------------ */
  /* appB-graph：無向圖探索                                               */
  /* ------------------------------------------------------------------ */
  const G_N = 7;
  const G_POS = V.span(0, G_N - 1).map((k) => {
    const ang = ((-90 + (360 * k) / G_N) * Math.PI) / 180;
    return { x: Math.round(250 + 175 * Math.cos(ang)), y: Math.round(150 + 112 * Math.sin(ang)) };
  });
  const G_PRESETS = {
    tree: [[0, 1], [0, 6], [1, 2], [1, 3], [6, 5], [6, 4]],
    cycle: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 0]],
    forest: [[0, 1], [1, 2], [3, 4], [4, 5]],
    mixed: [[0, 1], [1, 2], [2, 0], [2, 3], [4, 5], [5, 6]],
  };

  function graphSpec(edges) {
    return {
      width: 500, height: 300, r: 21,
      nodes: G_POS.map((p, k) => ({ id: letter(k), x: p.x, y: p.y, sub: p.y < 150 ? 'above' : 'below' })),
      edges: edges.map(([u, v]) => ({ u: letter(u), v: letter(v) })),
      label: `一張有 ${G_N} 個點、${edges.length} 條邊的無向圖`,
    };
  }

  function graphFrames(edges) {
    const n = G_N, m = edges.length, F = [], spec = graphSpec(edges);
    const adj = V.span(0, n - 1).map(() => []);
    edges.forEach(([u, v], e) => { adj[u].push([v, e]); adj[v].push([u, e]); });
    const deg = adj.map((a) => a.length);
    const degSub = {};
    deg.forEach((d, k) => { degSub[letter(k)] = `度數 ${d}`; });
    const snap = (line, o, msg) => F.push({ line, spec, node: o.node || {}, edge: o.edge || {}, nodeSub: o.sub || {}, msg });

    snap(1, {}, `這張無向圖（undirected graph）有 ${n} 個點、${m} 條邊。點一下一個點、再點另一個點，就可以在它們之間加上或拿掉一條邊。`);
    const sum = deg.reduce((s, d) => s + d, 0);
    const odd = V.span(0, n - 1).filter((k) => deg[k] % 2);
    snap(3, { sub: degSub }, `for 迴圈跑過每一條邊，讓兩個端點的 deg 各加 1。每個點旁邊的小字就是它的度數（degree），也就是有幾條邊連著它。全部加起來：${deg.join(' + ')} = ${sum}，剛好是邊數 ${m} 的 2 倍，因為每條邊都會被它的兩個端點各算一次。${odd.length ? `度數是奇數的點有 ${odd.length} 個（${listText(odd.map(letter))}），奇數度的點一定是偶數個。` : '這張圖每個點的度數都是偶數。'}`);

    // 連通元件：一個一個用 BFS 找
    const comp = Array(n).fill(-1);
    let comps = 0;
    for (let s = 0; s < n; s++) {
      if (comp[s] >= 0) continue;
      const members = [s], treeEdges = [];
      comp[s] = comps;
      for (let h = 0; h < members.length; h++) {
        adj[members[h]].forEach(([v, e]) => {
          if (comp[v] < 0) { comp[v] = comps; members.push(v); treeEdges.push(e); }
        });
      }
      const node = {}, edge = {};
      for (let k = 0; k < n; k++) if (comp[k] >= 0 && comp[k] < comps) node[letter(k)] = 'done';
      members.forEach((k) => { node[letter(k)] = 'current'; });
      treeEdges.forEach((e) => { edge[e] = 'tree'; });
      comps++;
      const names = members.map(letter).sort();
      snap(6, { node, edge, sub: degSub }, members.length === 1
        ? `count_components 繼續數：${letter(s)} 沒有連著任何邊，自己一個點就是第 ${comps} 個連通元件（connected component）。`
        : `count_components 從還沒見過的 ${letter(s)} 出發，沿著邊能走到的點是 ${listText(names)}，它們是第 ${comps} 個連通元件（connected component）。綠色的邊是我們一路走過來用到的邊。`);
    }

    // 找環：DFS，遇到「不是父親的已拜訪鄰居」就找到一個環
    const parent = Array(n).fill(-2), parentEdge = Array(n).fill(-1), depth = Array(n).fill(0);
    let cycle = null;
    const dfs = (u) => {
      for (const [v, e] of adj[u]) {
        if (cycle) return;
        if (e === parentEdge[u]) continue;
        if (parent[v] !== -2) {
          if (depth[v] < depth[u]) {
            const nodes = [u], es = [e];
            let x = u;
            while (x !== v) { es.push(parentEdge[x]); x = parent[x]; nodes.push(x); }
            cycle = { nodes: nodes.reverse(), edges: es };
          }
          continue;
        }
        parent[v] = u;
        parentEdge[v] = e;
        depth[v] = depth[u] + 1;
        dfs(v);
      }
    };
    for (let s = 0; s < n && !cycle; s++) {
      if (parent[s] !== -2) continue;
      parent[s] = -1;
      dfs(s);
    }
    if (cycle) {
      const node = {}, edge = {};
      cycle.nodes.forEach((k) => { node[letter(k)] = 'path'; });
      cycle.edges.forEach((e) => { edge[e] = 'path'; });
      const walk = [...cycle.nodes, cycle.nodes[0]].map(letter).join(' – ');
      snap(7, { node, edge, sub: degSub }, `邊數 ${m} 比 n − c = ${n} − ${comps} = ${n - comps} 還多，所以 has_cycle 是 True：圖裡一定有環（cycle）。例如 ${walk}：從 ${letter(cycle.nodes[0])} 出發，每條邊只走一次，最後又回到了 ${letter(cycle.nodes[0])}。`);
    } else {
      snap(7, { sub: degSub }, `邊數 ${m} 剛好等於 n − c = ${n} − ${comps}，所以 has_cycle 是 False：這張圖裡沒有環。沒有環的時候，同一個連通元件裡的任兩個點之間，剛好只有一條不重複經過點的路。`);
    }

    // 判斷
    const node = {};
    for (let k = 0; k < n; k++) node[letter(k)] = 'done';
    const complete = m === (n * (n - 1)) / 2 ? `每兩個點之間都有邊，它是完全圖 K${n}。` : '';
    let msg;
    if (!cycle && comps === 1) msg = `連通而且沒有環：這是一棵（自由）樹！數數看，${m} 條邊剛好比 ${n} 個點少 1。在樹裡，拿掉任何一條邊都會讓它斷成兩塊；加上任何一條新的邊，都會產生一個環。`;
    else if (!cycle) msg = m ? `沒有環，但是不連通：這是一座森林（forest），由 ${comps} 棵樹組成。邊數 ${m} = 點數 ${n} − 樹的數量 ${comps}。在兩棵樹之間加一條邊，就能把它們接成一棵。` : `一條邊都沒有：每個點自己就是一棵只有一個點的樹，整張圖是由 ${n} 棵小樹組成的森林。`;
    else if (comps === 1) msg = `連通，但是有環，所以不是樹。邊數 ${m} 比 ${n - 1} 多了 ${m - n + 1}；每次從某個環上拿掉一條邊，圖還是連通的，拿掉 ${m - n + 1} 條之後就會剩下一棵樹，這叫做生成樹（spanning tree）。${complete}`;
    else msg = `這張圖不連通（有 ${comps} 個連通元件），而且有環，所以它既不是樹，也不是森林。`;
    snap(cycle ? 9 : 10, { node, sub: degSub }, msg);
    return F;
  }

  function setupGraph(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['current', '正在找的連通元件'], ['done', '已經找完'], ['tree', '找元件時走過的邊'], ['path', '找到的環'], ['key', '你剛點選的點']]);
    const sub = subStage(stage);
    let draw = null, lastSpec = '', pending = -1;
    const player = new V.Player(fig, (f) => {
      const spec = JSON.stringify(f.spec);
      if (spec !== lastSpec) {
        lastSpec = spec;
        draw = V.graph(sub, f.spec);
        const svg = sub.querySelector('svg');
        if (svg) svg.style.maxWidth = '560px';
      }
      if (pending >= 0) draw({ ...f, node: { ...f.node, [letter(pending)]: 'key' } });
      else draw(f);
    });
    let edges = G_PRESETS.tree.slice();
    const run = (toEnd) => {
      pending = -1;
      const F = graphFrames(edges);
      player.load(F);
      if (toEnd) player.go(F.length - 1);
    };
    sub.addEventListener('click', (e) => {
      const g = e.target && e.target.closest ? e.target.closest('g.node') : null;
      if (!g) return;
      const k = Array.from(sub.querySelectorAll('g.node')).indexOf(g);
      if (k < 0) return;
      if (pending < 0) {
        pending = k;
        player.go(player.i);
        player.msg.textContent = `選好了 ${letter(k)}。再點另一個點，就會在它們之間加上一條邊（如果已經有邊，就會拿掉它）；再點一次 ${letter(k)} 可以取消。`;
        return;
      }
      if (pending === k) {
        pending = -1;
        player.go(player.i);
        return;
      }
      const u = Math.min(pending, k), v = Math.max(pending, k);
      const idx = edges.findIndex(([a, b]) => a === u && b === v);
      if (idx >= 0) edges.splice(idx, 1);
      else edges.push([u, v]);
      run(true);
    });
    const preset = (name) => () => { edges = G_PRESETS[name].map((e) => e.slice()); run(false); };
    player.extra.append(
      V.button('一棵樹', preset('tree')),
      V.button('一個環', preset('cycle')),
      V.button('森林', preset('forest')),
      V.button('有環也不連通', preset('mixed')),
      V.button('隨機一張圖', () => {
        edges = [];
        for (let u = 0; u < G_N; u++) for (let v = u + 1; v < G_N; v++) if (Math.random() < 0.28) edges.push([u, v]);
        run(false);
      }),
      V.button('拿掉所有邊', () => { edges = []; run(false); }),
    );
    run(false);
  }

  /* ------------------------------------------------------------------ */
  /* appB-rooted-tree：自由樹變成有根樹                                   */
  /* ------------------------------------------------------------------ */
  const FREE_TREES = [
    {
      width: 560, height: 280,
      pos: [[60, 70], [60, 210], [170, 140], [290, 140], [400, 70], [400, 210], [500, 70], [500, 210]],
      edges: [[0, 2], [1, 2], [2, 3], [3, 4], [3, 5], [4, 6], [5, 7]],
      root: 2,
    },
    {
      width: 560, height: 300,
      pos: [[60, 150], [170, 150], [290, 40], [290, 150], [410, 80], [410, 220], [520, 80], [190, 255]],
      edges: [[0, 1], [1, 3], [2, 3], [3, 4], [3, 5], [3, 7], [4, 6]],
      root: 3,
    },
    {
      width: 560, height: 290,
      pos: [[60, 70], [170, 70], [280, 70], [390, 70], [500, 70], [280, 180], [180, 250], [380, 250]],
      edges: [[0, 1], [1, 2], [2, 3], [3, 4], [2, 5], [5, 6], [5, 7]],
      root: 0,
    },
  ];

  function freeSpec(T) {
    return {
      width: T.width, height: T.height, r: 21,
      nodes: T.pos.map(([x, y], k) => ({ id: letter(k), x, y, sub: y < T.height / 2 ? 'above' : 'below' })),
      edges: T.edges.map(([u, v]) => ({ u: letter(u), v: letter(v) })),
      label: `一棵有 ${T.pos.length} 個點的自由樹`,
    };
  }

  function rootFrames(T, root) {
    const n = T.pos.length, F = [];
    const adj = V.span(0, n - 1).map(() => []);
    T.edges.forEach(([u, v], e) => { adj[u].push([v, e]); adj[v].push([u, e]); });
    const depth = Array(n).fill(-1), parent = Array(n).fill(-1), parentEdge = Array(n).fill(-1);
    const kids = V.span(0, n - 1).map(() => []);
    const levels = [[root]];
    depth[root] = 0;
    while (true) {
      const next = [];
      levels[levels.length - 1].forEach((u) => {
        adj[u].slice().sort((a, b) => a[0] - b[0]).forEach(([v, e]) => {
          if (depth[v] >= 0) return;
          depth[v] = depth[u] + 1;
          parent[v] = u;
          parentEdge[v] = e;
          kids[u].push(v);
          next.push(v);
        });
      });
      if (!next.length) break;
      levels.push(next);
    }
    const build = (u, maxD, hl) => ({
      label: letter(u),
      cls: hl[u] || '',
      children: kids[u].filter((v) => depth[v] <= maxD).map((v) => build(v, maxD, hl)),
    });
    const snap = (line, d, msg) => {
      const node = {}, edge = {}, nodeSub = {}, hl = {};
      for (let k = 0; k < n; k++) {
        if (depth[k] > d) continue;
        const cls = k === root ? 'pivot' : depth[k] === d ? 'current' : 'visited';
        node[letter(k)] = cls;
        hl[k] = cls;
        nodeSub[letter(k)] = `深度 ${depth[k]}`;
        if (parentEdge[k] >= 0) edge[parentEdge[k]] = depth[k] === d ? 'active' : 'tree';
      }
      F.push({ line, node, edge, nodeSub, tree: d >= 0 ? build(root, d, hl) : null, msg });
    };
    const R = letter(root);
    snap(1, -1, `這是一棵自由樹（free tree）：${n} 個點、${n - 1} 條邊，連通而且沒有環。它沒有上下之分；只要挑一個點當根（root），把它「提起來」，就變成一棵有根樹（rooted tree）。這次選 ${R} 當根，點一下其他的點可以換根。`);
    snap(3, 0, `${R} 是根，depth[${R}] = 0，第一層 level 只有 ${R} 自己。下面的樹會一層一層長出來。`);
    for (let d = 1; d < levels.length; d++) {
      const groups = levels[d - 1].filter((u) => kids[u].length).map((u) => `${letter(u)} 的孩子是 ${listText(kids[u].map(letter))}`);
      snap(9, d, `和深度 ${d - 1} 的點相鄰、而且還不在 depth 裡的是 ${listText(levels[d].map(letter))}，它們的深度都是 ${d - 1} + 1 = ${d}：${listText(groups)}。`);
    }
    const h = levels.length - 1;
    const leaves = V.span(0, n - 1).filter((k) => !kids[k].length).map(letter);
    const internal = V.span(0, n - 1).filter((k) => kids[k].length).map(letter);
    snap(12, h, `下一層是空的，迴圈結束，回傳 depth。這棵有根樹的高度就是最大的深度 ${h}（最深的是 ${listText(levels[h].map(letter))}，深度 ${h}）。葉子（沒有孩子的點）有 ${leaves.length} 個：${listText(leaves)}；內部節點有 ${internal.length} 個：${listText(internal)}。邊還是那 ${n - 1} 條，但換一個點當根，父子關係、深度和高度都可能不一樣。`);
    return F;
  }

  function setupRootedTree(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['pivot', '根'], ['current', '這一層剛加進來的點'], ['visited', '已經放進樹裡的點'], ['active', '這一層用到的邊']]);
    const top = subStage(stage, '自由樹（點一下任何一個點，就選它當根）');
    const bottom = subStage(stage, '提起來之後的有根樹');
    let which = 0, draw = null;
    const drawTree = V.tree(bottom, { gapX: 50, gapY: 60, label: '有根樹', empty: '（還沒選根）' });
    const player = new V.Player(fig, (f) => {
      draw(f);
      drawTree({ tree: f.tree });
    });
    const sel = V.el('select');
    const mount = () => {
      const T = FREE_TREES[which];
      draw = V.graph(top, freeSpec(T));
      const svg = top.querySelector('svg');
      if (svg) svg.style.maxWidth = '560px';
      sel.replaceChildren(...T.pos.map((_, k) => {
        const o = V.el('option', null, letter(k));
        o.value = String(k);
        return o;
      }));
    };
    const run = (root) => {
      sel.value = String(root);
      player.load(rootFrames(FREE_TREES[which], root));
    };
    sel.addEventListener('change', () => run(+sel.value));
    top.addEventListener('click', (e) => {
      const g = e.target && e.target.closest ? e.target.closest('g.node') : null;
      if (!g) return;
      const k = Array.from(top.querySelectorAll('g.node')).indexOf(g);
      if (k >= 0) run(k);
    });
    player.extra.append(
      V.field('根', sel),
      V.button('換一棵樹', () => {
        which = (which + 1) % FREE_TREES.length;
        mount();
        run(FREE_TREES[which].root);
      }),
    );
    mount();
    run(FREE_TREES[0].root);
  }

  /* ------------------------------------------------------------------ */
  V.register('appB-relation', setupRelation, () => RELATIONS.filter((r) => r[2]).map(([, label, rule]) => relationFrames(relationMatrix(6, rule), label))
    .concat([relationFrames(relationMatrix(4, () => false), '空關係'), relationFrames(relationMatrix(3, (a, b) => a === 1 && b === 2), '只有一對')]));
  V.register('appB-graph', setupGraph, () => Object.keys(G_PRESETS).map((k) => graphFrames(G_PRESETS[k]))
    .concat([graphFrames([]), graphFrames(V.span(0, G_N - 1).flatMap((u) => V.span(u + 1, G_N - 1).map((v) => [u, v])))]));
  V.register('appB-rooted-tree', setupRootedTree, () => FREE_TREES.flatMap((T) => T.pos.map((_, k) => rootFrames(T, k))));
})();
