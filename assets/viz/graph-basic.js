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
  const listText = (xs) => xs.join(V.L('、', ', ', '、'));
  const edgeCount = (k, what) => `${k} ${what}${k === 1 ? '' : 's'}`;   // 英文的單複數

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
      label: V.L(`一張有 ${REPR_NODES.length} 個點、${pairs.length} 條${directed ? '有向' : '無向'}邊的小圖`, `A small graph with ${REPR_NODES.length} vertices and ${pairs.length} ${directed ? 'directed' : 'undirected'} edges`, `${REPR_NODES.length} 個の頂点と ${pairs.length} 本の${directed ? '有向' : '無向'}辺をもつ小さなグラフ`),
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
        ? V.L(`這張${directed ? '有向' : '無向'}圖有 ${n} 個點、${m} 條邊。鄰接串列替每個點準備一張清單，專門寫下「${directed ? '從它出發的箭頭指向誰' : '和它相連的點'}」。現在清單都還是空的，我們一條邊一條邊地記進去。`, `This ${directed ? 'directed' : 'undirected'} graph has ${n} vertices and ${m} edges. An adjacency list gives every vertex its own list for writing down ${directed ? 'where its outgoing arrows point' : 'which vertices it is connected to'}. All the lists are empty right now, so let's record the edges one at a time.`, `この${directed ? '有向' : '無向'}グラフには頂点が ${n} 個、辺が ${m} 本あります。隣接リストでは頂点ごとに 1 枚のリストを用意して、${directed ? '「その頂点から出る矢印がどこを指しているか」' : '「その頂点とつながっている頂点」'}を書きとめます。今はまだどのリストも空なので、辺を 1 本ずつ記録していきましょう。`)
        : V.L(`這張${directed ? '有向' : '無向'}圖有 ${n} 個點、${m} 條邊。鄰接矩陣是一張 ${n} × ${n} 的表格：第 u 列、第 v 行寫 1，代表有一條從 u 到 v 的邊；寫 0 就是沒有。現在先全部填 0，再一條邊一條邊地記進去。`, `This ${directed ? 'directed' : 'undirected'} graph has ${n} vertices and ${m} edges. An adjacency matrix is a ${n} × ${n} table: a 1 in row u, column v means there is an edge from u to v, and a 0 means there isn't. We start with every cell set to 0, then record the edges one at a time.`, `この${directed ? '有向' : '無向'}グラフには頂点が ${n} 個、辺が ${m} 本あります。隣接行列は ${n} × ${n} の表で、u 行 v 列が 1 なら u から v への辺があり、0 なら辺がないという意味です。まずすべてのマスを 0 にしてから、辺を 1 本ずつ記録していきます。`),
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
      if (isList && directed) msg = V.L(`記下第 ${k + 1} 條邊 ${u} → ${v}：在 ${u} 的清單最後面加上 ${v} 就好。箭頭只從 ${u} 出發，所以 ${v} 的清單不用動。`, `Recording edge ${k + 1}, ${u} → ${v}: just add ${v} to the end of ${u}'s list. The arrow only leaves from ${u}, so ${v}'s list stays the same.`, `${k + 1} 本目の辺 ${u} → ${v} を記録します。${u} のリストの末尾に ${v} を加えるだけです。矢印は ${u} から出ているだけなので、${v} のリストはそのままです。`);
      else if (isList) msg = V.L(`記下第 ${k + 1} 條邊 ${u}—${v}：無向的邊兩頭都能走，所以 ${u} 的清單要加上 ${v}，${v} 的清單也要加上 ${u}。`, `Recording edge ${k + 1}, ${u}—${v}: an undirected edge can be walked in both directions, so ${v} goes into ${u}'s list and ${u} goes into ${v}'s list.`, `${k + 1} 本目の辺 ${u}—${v} を記録します。無向の辺はどちら向きにも通れるので、${u} のリストに ${v} を、${v} のリストにも ${u} を加えます。`);
      else if (directed) msg = V.L(`記下第 ${k + 1} 條邊 ${u} → ${v}：把第 ${u} 列、第 ${v} 行改成 1。反方向（第 ${v} 列、第 ${u} 行）不動，所以有向圖的矩陣不一定左右對稱。`, `Recording edge ${k + 1}, ${u} → ${v}: set row ${u}, column ${v} to 1. The opposite cell (row ${v}, column ${u}) stays as it is, so the matrix of a directed graph is not necessarily symmetric.`, `${k + 1} 本目の辺 ${u} → ${v} を記録します。${u} 行 ${v} 列を 1 にします。逆向き（${v} 行 ${u} 列）はそのままなので、有向グラフの行列は左右対称になるとは限りません。`);
      else msg = V.L(`記下第 ${k + 1} 條邊 ${u}—${v}：第 ${u} 列第 ${v} 行、第 ${v} 列第 ${u} 行都改成 1。無向圖的矩陣，沿著對角線看會是左右對稱的。`, `Recording edge ${k + 1}, ${u}—${v}: set both row ${u}, column ${v} and row ${v}, column ${u} to 1. The matrix of an undirected graph is symmetric across its diagonal.`, `${k + 1} 本目の辺 ${u}—${v} を記録します。${u} 行 ${v} 列と ${v} 行 ${u} 列の両方を 1 にします。無向グラフの行列は、対角線をはさんで左右対称になります。`);
      snap({ edge: k, states, node: { [u]: 'current', [v]: 'current' }, msg });
    });

    const entries = lists.reduce((s, r) => s + r.length, 0) || (directed ? m : 2 * m);
    snap({
      msg: isList
        ? V.L(`${m} 條邊都記好了。清單裡一共寫了 ${entries} 個名字（${directed ? '有向圖每條邊寫一次' : `無向圖每條邊會寫兩次，2 × ${m} = ${2 * m}`}），再加上 ${n} 張清單本身，需要的空間和 V + E 成正比。邊很少的時候，非常省空間。`, `All ${m} edges are recorded. The lists hold ${entries} names in total (${directed ? 'a directed graph writes each edge once' : `an undirected graph writes each edge twice: 2 × ${m} = ${2 * m}`}). Add the ${n} lists themselves, and the space needed grows in proportion to V + E. When there are only a few edges, that saves a lot of space.`, `${m} 本の辺をすべて記録しました。リストに書いた名前は全部で ${entries} 個です（${directed ? '有向グラフでは辺 1 本につき 1 回' : `無向グラフでは辺 1 本につき 2 回、2 × ${m} = ${2 * m}`}）。これに ${n} 枚のリストそのものを加えると、必要な領域は V + E に比例します。辺が少ないときは、とても省スペースです。`)
        : V.L(`${m} 條邊都記好了。不管有幾條邊，矩陣永遠是 ${n} × ${n} = ${n * n} 格，這次只有 ${directed ? m : 2 * m} 格是 1，其他 ${n * n - (directed ? m : 2 * m)} 格都在記「沒有邊」。空間永遠是 V² 這麼多。`, `All ${m} edges are recorded. No matter how many edges there are, the matrix always has ${n} × ${n} = ${n * n} cells. This time only ${directed ? m : 2 * m} of them are 1, and the other ${n * n - (directed ? m : 2 * m)} cells are all saying "no edge." The space is always V².`, `${m} 本の辺をすべて記録しました。辺が何本あっても、行列はいつも ${n} × ${n} = ${n * n} マスです。今回 1 になっているのは ${directed ? m : 2 * m} マスだけで、残りの ${n * n - (directed ? m : 2 * m)} マスはすべて「辺がない」ことを記録しています。領域はいつも V² だけ必要です。`),
    });

    // 查詢一：x 和 y 之間有沒有邊？挑出度數最大的點 x，以及一個和它不相鄰的點 y（讓串列必須整張看完）
    const out = (u) => (isList ? lists[at[u]].slice() : ids.filter((w) => mat[at[u]][at[w]]));
    let x = ids[0];
    ids.forEach((u) => { if (out(u).length > out(x).length) x = u; });
    const nx = out(x);
    const others = ids.filter((w) => w !== x && !nx.includes(w));
    const y = others.length ? others[others.length - 1] : nx[nx.length - 1];
    const has = nx.includes(y);
    const rel = directed ? V.L(`${x} 有沒有指向 ${y} 的邊`, `Does ${x} have an edge to ${y}`, `${x} から ${y} への辺はあるか`) : V.L(`${x} 和 ${y} 之間有沒有邊`, `Is there an edge between ${x} and ${y}`, `${x} と ${y} の間に辺はあるか`);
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
        msg: V.L(`查詢一：${rel}？在鄰接串列裡，只能把 ${x} 的清單從頭一個一個看：看了 ${looked} 個名字，${has ? `才找到 ${y}，答案是「有」。` : `都不是 ${y}，答案是「沒有」。`}清單越長，要看得越久，最多要看 ${x} 的鄰居數量那麼多次。`, `Query 1: ${rel}? With an adjacency list, the only way is to read ${x}'s list from the start, one name at a time. After checking ${looked} ${looked === 1 ? 'name' : 'names'}, ${has ? `we find ${y}, so the answer is "yes."` : `none of them is ${y}, so the answer is "no."`} The longer the list, the longer this takes: up to as many checks as ${x} has neighbors.`, `問い 1：${rel}？隣接リストでは、${x} のリストを先頭から 1 つずつ見ていくしかありません。${looked} 個の名前を見て、${has ? `ようやく ${y} が見つかったので、答えは「ある」です。` : `どれも ${y} ではなかったので、答えは「ない」です。`}リストが長いほど時間がかかり、最大で ${x} の隣接頂点の数だけ見ることになります。`),
      });
    } else {
      snap({
        node: { [x]: 'current', [y]: 'compare' }, states: { [`${at[x]},${at[y]}`]: has ? 'found' : 'compare' },
        msg: V.L(`查詢一：${rel}？在鄰接矩陣裡，直接看第 ${x} 列、第 ${y} 行那一格就好，上面寫著 ${has ? 1 : 0}，所以答案是「${has ? '有' : '沒有'}」。不管圖有多大，都只要看一格，這是 O(1)。`, `Query 1: ${rel}? With an adjacency matrix, you just look at the one cell in row ${x}, column ${y}. It says ${has ? 1 : 0}, so the answer is "${has ? 'yes' : 'no'}." No matter how big the graph is, you only look at one cell: that's O(1).`, `問い 1：${rel}？隣接行列なら、${x} 行 ${y} 列のマスを 1 つ見るだけです。そこには ${has ? 1 : 0} と書いてあるので、答えは「${has ? 'ある' : 'ない'}」です。グラフがどれだけ大きくても見るのは 1 マスだけ、つまり O(1) です。`),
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
        msg: V.L(`查詢二：${directed ? `${z} 指向哪些點` : `${z} 有哪些鄰居`}？鄰接串列直接把 ${z} 的清單拿出來就是答案：${listText(nz)}，一共 ${nz.length} 個，花的時間和鄰居的數量成正比。BFS 和 DFS 最常做的就是這件事。`, `Query 2: ${directed ? `Which vertices does ${z} point to` : `What are the neighbors of ${z}`}? With an adjacency list, ${z}'s list already is the answer: ${listText(nz)} (${nz.length} in all). The time is proportional to the number of neighbors. This is exactly what BFS and DFS do most often.`, `問い 2：${directed ? `${z} はどの頂点を指しているか` : `${z} の隣接頂点はどれか`}？隣接リストなら、${z} のリストを取り出せばそれがそのまま答えです：${listText(nz)} の ${nz.length} 個。かかる時間は隣接頂点の数に比例します。BFS や DFS がいちばんよく行うのが、まさにこの操作です。`),
      });
    } else {
      const states = {};
      ids.forEach((w, c) => { states[`${at[z]},${c}`] = mat[at[z]][c] ? 'found' : 'compare'; });
      const node = { [z]: 'current' };
      nz.forEach((w) => { node[w] = 'compare'; });
      snap({
        node, states, rowStates: { [at[z]]: 'compare' },
        msg: V.L(`查詢二：${directed ? `${z} 指向哪些點` : `${z} 有哪些鄰居`}？鄰接矩陣得把第 ${z} 列的 ${n} 格全部看過，才能挑出寫著 1 的 ${nz.length} 格：${listText(nz)}。就算鄰居很少，也一定要看滿 ${n} 格。`, `Query 2: ${directed ? `Which vertices does ${z} point to` : `What are the neighbors of ${z}`}? With an adjacency matrix, you have to look at all ${n} cells of row ${z} to pick out the ${nz.length} ${nz.length === 1 ? 'cell' : 'cells'} that say 1: ${listText(nz)}. Even when there are only a few neighbors, you still have to check all ${n} cells.`, `問い 2：${directed ? `${z} はどの頂点を指しているか` : `${z} の隣接頂点はどれか`}？隣接行列では、${z} 行の ${n} マスを全部見て、はじめて 1 が書かれた ${nz.length} マス（${listText(nz)}）を選び出せます。隣接頂点が少なくても、必ず ${n} マス全部を見なければなりません。`),
      });
    }
    snap({
      msg: V.L(`這就是兩種表示法最重要的取捨：鄰接串列省空間、列出鄰居很快；鄰接矩陣用 V² 的空間，換來「兩點之間有沒有邊」只要 O(1)。切換上面的選單，看看另一種表示法怎麼記同一張圖。`, `That's the most important trade-off between the two: an adjacency list saves space and lists neighbors quickly, while an adjacency matrix spends V² space so that "is there an edge between these two vertices?" takes only O(1). Switch the Representation menu to see how the other one records the same graph.`, `これが 2 つの表し方のいちばん大事なトレードオフです。隣接リストは省スペースで、隣接頂点の列挙も速い。隣接行列は V² の領域を使う代わりに、「2 頂点の間に辺があるか」を O(1) で答えられます。「表し方」のメニューを切り替えて、もう一方の表し方で同じグラフがどう記録されるか見てみましょう。`),
    });
    return F;
  }

  function setupRepr(fig) {
    const [gDiv, rDiv] = twoPanels(fig);
    V.legend(fig, [['active', V.L('正在記錄的邊', 'Edge being recorded', '記録中の辺')], ['tree', V.L('已經記好的邊', 'Edge already recorded', '記録済みの辺')], ['changed', V.L('剛剛寫進去的格子', 'Cell just written', '書き込んだばかりのマス')], ['found', V.L('查詢時找到的答案', 'Answer found by a query', '問い合わせで見つかった答え')], ['compare', V.L('查詢時看過的格子', 'Cell checked by a query', '問い合わせで見たマス')]]);
    let pairs = REPR_DEFAULT.slice(), directed = false, mode = 'list';
    let gRender = null, rRender = null;
    const player = new V.Player(fig, (f) => { gRender(f); rRender(f); });
    const ids = REPR_NODES.map((n) => n.id);
    const run = () => {
      gRender = V.graph(gDiv, reprSpec(pairs, directed));
      rRender = V.matrix(rDiv, mode === 'list'
        ? { rowLabels: ids.map((u) => `${u} →`), caption: V.L('鄰接串列：每一列是一個點的清單', `Adjacency list: each row is one vertex's list`, '隣接リスト：各行が 1 つの頂点のリスト') }
        : { rowLabels: ids, colLabels: ids, corner: '', caption: V.L('鄰接矩陣：第 u 列第 v 行是 1，代表有 u 到 v 的邊', 'Adjacency matrix: a 1 in row u, column v means an edge from u to v', '隣接行列：u 行 v 列が 1 なら u から v への辺がある') });
      player.load(reprFrames(pairs, directed, mode));
    };
    player.extra.append(
      V.field(V.L('表示法', 'Representation', '表し方'), select([['list', V.L('鄰接串列', 'Adjacency list', '隣接リスト')], ['matrix', V.L('鄰接矩陣', 'Adjacency matrix', '隣接行列')]], (v) => { mode = v; run(); })),
      V.field(V.L('邊', 'Edges', '辺'), select([['0', V.L('無向圖', 'Undirected graph', '無向グラフ')], ['1', V.L('有向圖', 'Directed graph', '有向グラフ')]], (v) => { directed = v === '1'; run(); })),
      V.button(V.L('換一張隨機的圖', 'Random graph', 'ランダムなグラフ'), () => { pairs = randomReprPairs(V.rand); run(); }),
      V.button(V.L('回到預設的圖', 'Default graph', '最初のグラフに戻す'), () => { pairs = REPR_DEFAULT.slice(); run(); }),
    );
    run();
  }

  /* ================================================================== */
  /* 2. 深度優先搜尋                                                      */
  /* ================================================================== */
  const DFS_PRESETS = {
    mixed: {
      title: V.L('有向圖（四種邊都會出現）', 'Directed graph (all four edge types)', '有向グラフ（4 種類の辺がすべて現れる）'),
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
      title: V.L('有向無環圖（沒有回邊）', 'DAG (no back edges)', '有向非巡回グラフ（後退辺なし）'),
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
      title: V.L('無向圖（只有樹邊和回邊）', 'Undirected graph (only tree and back edges)', '無向グラフ（木辺と後退辺だけ）'),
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
  const EDGE_TAG = { tree: V.L('樹', 'T', '木'), back: V.L('回', 'B', '後'), forward: V.L('前', 'F', '前'), cross: V.L('交', 'C', '横') };
  const EDGE_NAME = { tree: V.L('樹邊', 'tree edge', '木辺'), back: V.L('回邊', 'back edge', '後退辺'), forward: V.L('前向邊', 'forward edge', '前進辺'), cross: V.L('交叉邊', 'cross edge', '横断辺') };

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
      msg: V.L(`這是一張有 ${ids.length} 個點、${spec.edges.length} 條${directed ? '有向' : '無向'}邊的圖，所有的點一開始都是白色（還沒去過）。DFS 會一路往深處走；每個點旁邊會寫下「發現時間 / 結束時間」，下方的時間軸記錄每一個時刻發生的事。`, `This graph has ${ids.length} vertices and ${spec.edges.length} ${directed ? 'directed' : 'undirected'} edges. Every vertex starts out white (not visited yet). DFS keeps heading deeper whenever it can. Next to each vertex we'll write "discovery time / finish time," and the timeline below records what happens at each moment.`, `頂点が ${ids.length} 個、${directed ? '有向' : '無向'}辺が ${spec.edges.length} 本のグラフです。最初はすべての頂点が白（まだ訪れていない）です。DFS は行けるところまで深く進んでいきます。各頂点のそばには「発見時刻 / 終了時刻」を書き、下のタイムラインには各時刻に起きたことを記録します。`),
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
          ? V.L(`時間 ${time}：從 ${u} 出發，把它塗成灰色，記下發現時間 d = ${time}。灰色的意思是「已經發現，但還沒探索完」。`, `Time ${time}: start from ${u}. Color it gray and record its discovery time d = ${time}. Gray means "discovered, but not fully explored yet."`, `時刻 ${time}：${u} から出発します。灰色に塗って、発見時刻 d = ${time} を記録します。灰色は「発見済みだが、まだ探索し終えていない」という意味です。`)
          : V.L(`時間 ${time}：沿著樹邊 ${from}${dash}${u} 第一次來到 ${u}，把它塗成灰色，記下 d = ${time}。現在的探索路徑是 ${stack.join(dash)}。`, `Time ${time}: following the tree edge ${from}${dash}${u}, we reach ${u} for the first time. Color it gray and record d = ${time}. The current exploration path is ${stack.join(dash)}.`, `時刻 ${time}：木辺 ${from}${dash}${u} をたどって、はじめて ${u} に来ました。灰色に塗り、d = ${time} を記録します。現在の探索経路は ${stack.join(dash)} です。`),
      });
      for (const { v, k } of adj[u]) {
        if (!directed && cls[k]) {
          snap({ line: 8, edge: k, msg: V.L(`${u}${dash}${v} 這條邊，剛剛從 ${v} 那一頭已經看過、分類成${EDGE_NAME[cls[k]]}了。無向圖的每條邊會被兩端各看一次，這次直接跳過。`, `The edge ${u}${dash}${v} was already looked at from the ${v} end and classified as a ${EDGE_NAME[cls[k]]}. In an undirected graph every edge is seen once from each end, so this time we simply skip it.`, `辺 ${u}${dash}${v} は、さっき ${v} の側からすでに見て${EDGE_NAME[cls[k]]}に分類しました。無向グラフの辺は両端から 1 回ずつ見られるので、今回はそのまま飛ばします。`) });
          continue;
        }
        if (color[v] === 'white') {
          cls[k] = 'tree';
          snap({ line: 10, edge: k, msg: V.L(`看 ${u}${dash}${v}：${v} 還是白色，表示還沒去過，所以這是一條樹邊。先把 ${u} 放著，深入 ${v} 去探索。`, `Look at ${u}${dash}${v}: ${v} is still white, so it hasn't been visited yet, and this is a tree edge. We leave ${u} for now and go deeper into ${v}.`, `${u}${dash}${v} を見ます。${v} はまだ白、つまり未訪問なので、これは木辺です。${u} はいったん置いておき、${v} へ深く進みます。`) });
          visit(v, u);
          continue;
        }
        if (color[v] === 'gray') {
          cls[k] = 'back';
          snap({
            line: 13, edge: k,
            msg: directed
              ? V.L(`看 ${u}${dash}${v}：${v} 是灰色，代表它還在目前的探索路徑上，是 ${u} 的祖先。這條邊指回祖先，所以是回邊（back edge）。有回邊，就代表圖裡有一個環：${v} 走得到 ${u}，${u} 又走回 ${v}。`, `Look at ${u}${dash}${v}: ${v} is gray, which means it is still on the current exploration path: it is an ancestor of ${u}. This edge points back to an ancestor, so it is a back edge. A back edge means the graph has a cycle: ${v} can reach ${u}, and ${u} leads right back to ${v}.`, `${u}${dash}${v} を見ます。${v} は灰色なので、まだ現在の探索経路の上にあり、${u} の祖先です。祖先へ戻る辺なので後退辺（back edge）です。後退辺があるということは、グラフに閉路があるということです。${v} から ${u} へ行けて、${u} からまた ${v} に戻れます。`)
              : V.L(`看 ${u}${dash}${v}：${v} 是灰色，而且這條邊不是剛剛走下來的那條樹邊，所以它是回邊（back edge），代表 ${v} 和 ${u} 之間繞成了一個環。`, `Look at ${u}${dash}${v}: ${v} is gray, and this isn't the tree edge we just came down, so it is a back edge. It means ${v} and ${u} lie on a cycle.`, `${u}${dash}${v} を見ます。${v} は灰色で、しかもこれはさっき降りてきた木辺ではないので、後退辺（back edge）です。${v} と ${u} の間で閉路ができていることを表します。`),
          });
        } else if (d[u] < d[v]) {
          cls[k] = 'forward';
          snap({ line: 15, edge: k, msg: V.L(`看 ${u}${dash}${v}：${v} 已經結束（黑色），而且 ${v} 的發現時間 ${d[v]} 比 ${u} 的 ${d[u]} 晚，表示 ${v} 是 ${u} 的子孫，只是不是直接從這條邊走到的。這種跳過好幾代、指向子孫的邊，叫做前向邊（forward edge）。`, `Look at ${u}${dash}${v}: ${v} is already finished (black), and its discovery time ${d[v]} is later than ${u}'s ${d[u]}. So ${v} is a descendant of ${u}, just not one we reached through this edge. An edge like this, skipping generations to point at a descendant, is called a forward edge.`, `${u}${dash}${v} を見ます。${v} はすでに終了（黒）していて、${v} の発見時刻 ${d[v]} は ${u} の ${d[u]} より後です。つまり ${v} は ${u} の子孫ですが、この辺を通って行ったわけではありません。このように何世代か飛ばして子孫を指す辺を、前進辺（forward edge）といいます。`) });
        } else {
          cls[k] = 'cross';
          snap({ line: 17, edge: k, msg: V.L(`看 ${u}${dash}${v}：${v} 已經結束（黑色），而且它的發現時間 ${d[v]} 比 ${u} 的 ${d[u]} 還早，兩個點誰也不是誰的祖先。這種橫跨到另一個分枝（或另一棵樹）的邊，叫做交叉邊（cross edge）。`, `Look at ${u}${dash}${v}: ${v} is already finished (black), and its discovery time ${d[v]} is earlier than ${u}'s ${d[u]}. Neither vertex is an ancestor of the other. An edge like this, reaching across to another branch (or another tree), is called a cross edge.`, `${u}${dash}${v} を見ます。${v} はすでに終了（黒）していて、発見時刻 ${d[v]} は ${u} の ${d[u]} より前です。どちらも相手の祖先ではありません。このように別の枝（または別の木）へ横切る辺を、横断辺（cross edge）といいます。`) });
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
        msg: V.L(`時間 ${time}：${u} 的每一條邊都看過了，把它塗成黑色，記下結束時間 f = ${time}。${from == null ? '這棵深度優先樹長完了，回到主迴圈。' : `退回到 ${from}，繼續看 ${from} 還沒看過的邊。`}`, `Time ${time}: every edge of ${u} has been checked. Color it black and record its finish time f = ${time}. ${from == null ? 'This depth-first tree is complete, so we return to the main loop.' : `Back up to ${from} and carry on with the edges of ${from} we haven't checked yet.`}`, `時刻 ${time}：${u} の辺をすべて見終わりました。黒に塗って、終了時刻 f = ${time} を記録します。${from == null ? 'この深さ優先木はでき上がったので、メインループに戻ります。' : `${from} に戻って、${from} のまだ見ていない辺の続きを見ます。`}`),
      });
    };

    let trees = 0, skipped = [];
    order.forEach((u) => {
      if (color[u] !== 'white') { skipped.push(u); return; }
      trees++;
      snap({
        line: 22,
        msg: trees === 1
          ? V.L(`主迴圈先看 ${u}：它還是白色，所以呼叫 visit(${u})，開始長出第一棵深度優先樹。`, `The main loop looks at ${u} first. It is still white, so we call visit(${u}) and start growing the first depth-first tree.`, `メインループはまず ${u} を見ます。まだ白なので visit(${u}) を呼び出し、1 本目の深さ優先木を育て始めます。`)
          : V.L(`回到主迴圈。${skipped.length ? `${listText(skipped)} 都已經是黑色了，直接跳過；` : ''}下一個白色的點是 ${u}，從它開始長出第 ${trees} 棵深度優先樹。`, `Back in the main loop. ${skipped.length ? `${listText(skipped)} ${skipped.length === 1 ? 'is' : 'are'} already black, so we skip ${skipped.length === 1 ? 'it' : 'them'}. ` : ''}The next white vertex is ${u}, so we grow depth-first tree number ${trees} from it.`, `メインループに戻ります。${skipped.length ? `${listText(skipped)} はすでに黒なので飛ばします。` : ''}次の白い頂点は ${u} なので、ここから ${trees} 本目の深さ優先木を育てます。`),
      });
      skipped = [];
      visit(u, null);
    });

    const count = { tree: 0, back: 0, forward: 0, cross: 0 };
    Object.keys(cls).forEach((k) => { count[cls[k]]++; });
    const kinds = directed
      ? V.L(`樹邊 ${count.tree} 條、回邊 ${count.back} 條、前向邊 ${count.forward} 條、交叉邊 ${count.cross} 條`, `${edgeCount(count.tree, 'tree edge')}, ${edgeCount(count.back, 'back edge')}, ${edgeCount(count.forward, 'forward edge')}, and ${edgeCount(count.cross, 'cross edge')}`, `木辺 ${count.tree} 本、後退辺 ${count.back} 本、前進辺 ${count.forward} 本、横断辺 ${count.cross} 本`)
      : V.L(`樹邊 ${count.tree} 條、回邊 ${count.back} 條（無向圖只會有這兩種）`, `${edgeCount(count.tree, 'tree edge')} and ${edgeCount(count.back, 'back edge')} (an undirected graph only ever has these two kinds)`, `木辺 ${count.tree} 本、後退辺 ${count.back} 本（無向グラフにはこの 2 種類しかありません）`);
    snap({
      line: 23,
      msg: V.L(`全部完成！時間軸是 ${timeline.join(' ')}：每個點的「(」和「)」都成對出現，而且彼此只會包住或分開，不會交錯，這就是括號結構。這次一共有 ${kinds}${count.back ? '；出現了回邊，所以這張圖有環。' : '；沒有任何回邊，所以這張圖沒有環。'}`, `All done! The timeline reads ${timeline.join(' ')}. Each vertex's "(" and ")" come as a pair, and any two pairs either nest one inside the other or sit side by side; they never partly overlap. That's the parenthesis structure. This run found ${kinds}. ${count.back ? 'Since there is at least one back edge, this graph has a cycle.' : 'There are no back edges at all, so this graph has no cycle.'}`, `すべて完了です！タイムラインは ${timeline.join(' ')} です。各頂点の「(」と「)」は必ず対になっていて、2 つの対は一方が他方を包むか、離れて並ぶかのどちらかで、途中で交差することはありません。これが括弧構造です。今回は${kinds}${count.back ? 'でした。後退辺が現れたので、このグラフには閉路があります。' : 'でした。後退辺が 1 本もないので、このグラフには閉路がありません。'}`),
    });
    return F;
  }

  function setupDfs(fig) {
    const [gDiv, tDiv] = twoPanels(fig);
    V.legend(fig, [
      ['current', V.L('正在探索的點', 'Vertex being explored', '探索中の頂点')], ['frontier', V.L('灰色：已發現、還沒結束', 'Gray: discovered, not finished', '灰色：発見済み、未終了')], ['done', V.L('黑色：已經結束', 'Black: finished', '黒：終了')],
      ['tree', V.L('樹邊（樹）', 'Tree edge (T)', '木辺（木）')], ['bad', V.L('回邊（回）', 'Back edge (B)', '後退辺（後）')], ['key', V.L('前向邊（前）', 'Forward edge (F)', '前進辺（前）')], ['pivot', V.L('交叉邊（交）', 'Cross edge (C)', '横断辺（横）')],
    ]);
    let preset = 'mixed', start = 'A', gRender = null;
    const tRender = V.cells(tDiv, { indexBase: 1 });
    const player = new V.Player(fig, (f) => { gRender(f); tRender(f); });
    const startSel = select([], (v) => { start = v; run(); });
    const fillStarts = () => setOptions(startSel, DFS_PRESETS[preset].spec.nodes.map((n) => [n.id, n.id]));
    const run = () => player.load(dfsFrames(DFS_PRESETS[preset].spec, start));
    const rebuild = () => {
      gRender = V.graph(gDiv, Object.assign({ label: V.L(`深度優先搜尋的範例：${DFS_PRESETS[preset].title}`, `Depth-first search example: ${DFS_PRESETS[preset].title}`, `深さ優先探索の例：${DFS_PRESETS[preset].title}`) }, DFS_PRESETS[preset].spec));
      fillStarts();
      start = 'A';
      startSel.value = 'A';
      run();
    };
    player.extra.append(
      V.field(V.L('圖', 'Graph', 'グラフ'), select(Object.keys(DFS_PRESETS).map((k) => [k, DFS_PRESETS[k].title]), (v) => { preset = v; rebuild(); })),
      V.field(V.L('從哪個點開始', 'Start vertex', '開始する頂点'), startSel),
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
  // 點的名字同時也是 id。英文、日文版換成各自的短名字（圓圈很小：英文 5 個字母、日文 3 個字以內），中文版不變。
  const TOPO_NAMES = {
    計概: V.L('計概', 'Intro', '入門'), 程設: V.L('程設', 'Prog', '実習'), 資結: V.L('資結', 'DS', '構造'), 離散: V.L('離散', 'Disc', '離散'),
    演算: V.L('演算', 'Algo', '算法'), 專題: V.L('專題', 'Proj', '卒研'), 微積: V.L('微積', 'Calc', '微積'), 機率: V.L('機率', 'Prob', '確率'),
    泡茶: V.L('泡茶', 'Tea', 'お茶'), 加糖: V.L('加糖', 'Sugar', '砂糖'), 冰塊: V.L('冰塊', 'Ice', '氷'), 搖勻: V.L('搖勻', 'Shake', '振る'),
    珍珠: V.L('珍珠', 'Pearl', 'タピ'), 選杯: V.L('選杯', 'Cup', 'カップ'), 裝杯: V.L('裝杯', 'Pour', '注ぐ'), 封膜: V.L('封膜', 'Seal', '密封'),
  };
  const topoNodes = (nodes) => nodes.map((nd) => Object.assign({}, nd, { id: TOPO_NAMES[nd.id] }));
  const topoEdges = (pairs) => pairs.map(([u, v]) => ({ u: TOPO_NAMES[u], v: TOPO_NAMES[v] }));
  const TOPO_PRESETS = {
    course: {
      title: V.L('選課（先修關係）', 'Courses (prerequisites)', '履修（前提科目）'), what: V.L('課', 'course', '科目'),
      spec: { width: 600, height: 300, directed: true, r: 22, nodes: topoNodes(COURSE_NODES), edges: topoEdges(COURSE_EDGES) },
    },
    boba: {
      title: V.L('做一杯珍珠奶茶', 'Making bubble tea', 'タピオカミルクティーを作る'), what: V.L('步驟', 'step', '手順'),
      spec: {
        width: 620, height: 290, directed: true, r: 22,
        nodes: topoNodes([
          { id: '泡茶', x: 60, y: 70 }, { id: '加糖', x: 190, y: 70 }, { id: '冰塊', x: 190, y: 215 }, { id: '搖勻', x: 310, y: 140 },
          { id: '珍珠', x: 450, y: 45 }, { id: '選杯', x: 450, y: 240 }, { id: '裝杯', x: 450, y: 140 }, { id: '封膜', x: 570, y: 140, sub: 'above' },
        ]),
        edges: topoEdges([['泡茶', '加糖'], ['加糖', '搖勻'], ['冰塊', '搖勻'], ['搖勻', '裝杯'], ['珍珠', '裝杯'], ['選杯', '裝杯'], ['裝杯', '封膜']]),
      },
    },
    cycle: {
      title: V.L('選課，但多了一條會形成環的邊', 'Courses, plus one edge that makes a cycle', '履修、ただし閉路を作る辺を 1 本追加'), what: V.L('課', 'course', '科目'),
      spec: {
        width: 600, height: 300, directed: true, r: 22, nodes: topoNodes(COURSE_NODES),
        edges: topoEdges(COURSE_EDGES.concat([['演算', '程設']])),
      },
    },
  };
  const Q = (u) => V.L(`「${u}」`, `"${u}"`, `「${u}」`);
  const topoIntro = (key) => (key === 'boba'
    ? V.L('每一個點是做珍珠奶茶的一個步驟，箭頭 X → Y 代表「X 要在 Y 之前完成」。', 'Each vertex is one step in making bubble tea, and an arrow X → Y means "X must be done before Y."', '各頂点はタピオカミルクティーを作る手順の 1 つで、矢印 X → Y は「X を Y より先に済ませる」という意味です。')
    : V.L('每一個點是一門課，箭頭 X → Y 代表「要先修過 X，才能修 Y」。', 'Each vertex is a course, and an arrow X → Y means "you must pass X before you can take Y."', '各頂点は 1 つの科目で、矢印 X → Y は「X を履修してからでないと Y を履修できない」という意味です。'));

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
      msg: V.L(`${topoIntro(key)}我們要排出一個順序，讓每一條箭頭都從前面指向後面。DFS 的做法很短：每個點「結束」的時候記進 finished，最後把 finished 整個反過來。下方的格子直接畫出反過來的樣子，所以會從右邊往左填。`, `${topoIntro(key)} We want an order in which every arrow points from an earlier item to a later one. The DFS way is short: whenever a vertex "finishes," add it to finished, and at the end reverse the whole finished list. The boxes below show the list already reversed, so they fill up from right to left.`, `${topoIntro(key)}すべての矢印が前から後ろへ向くような順番を作りましょう。DFS を使うやり方は短く、各頂点が「終了」したときに finished に記録し、最後に finished 全体を逆順にするだけです。下のマスは逆順にした形をそのまま描くので、右から左へ埋まっていきます。`),
    });
    const visit = (u) => {
      time++;
      d[u] = time;
      color[u] = 'gray';
      stack.push(u);
      snap({ line: 6, msg: V.L(`發現${Q(u)}（d = ${time}），把它塗成灰色，接著沿著它的箭頭往下走。`, `Discover ${Q(u)} (d = ${time}). Color it gray, then follow its arrows onward.`, `${Q(u)}を発見しました（d = ${time}）。灰色に塗って、その矢印をたどって先へ進みます。`) });
      for (const { v, k } of adj[u]) {
        if (cycle) return;
        if (color[v] === 'gray') {
          used[k] = 'bad';
          cycle = [v, u];
          snap({ line: 8, edge: k, msg: V.L(`看箭頭${Q(u + ' → ' + v)}：${Q(v)}是灰色，它還在目前的探索路徑「${stack.join(' → ')}」上！這是一條回邊，表示從${Q(v)}出發可以繞回${Q(v)}，圖裡有環，所以根本不存在拓撲順序。`, `Look at the arrow ${Q(u + ' → ' + v)}: ${Q(v)} is gray, so it is still on the current path ${stack.join(' → ')}! This is a back edge: starting from ${Q(v)} you can come back around to ${Q(v)}. The graph has a cycle, so no topological order exists at all.`, `矢印${Q(u + ' → ' + v)}を見ます。${Q(v)}は灰色で、まだ現在の探索経路「${stack.join(' → ')}」の上にあります！これは後退辺で、${Q(v)}から出発して${Q(v)}に戻ってこられることを表します。グラフに閉路があるので、トポロジカル順序はそもそも存在しません。`) });
          return;
        }
        if (color[v] === 'white') {
          used[k] = 'tree';
          snap({ line: 10, edge: k, msg: V.L(`看箭頭${Q(u + ' → ' + v)}：${Q(v)}還沒去過，先放下${Q(u)}，深入${Q(v)}。`, `Look at the arrow ${Q(u + ' → ' + v)}: ${Q(v)} hasn't been visited yet, so we set ${Q(u)} aside and go deeper into ${Q(v)}.`, `矢印${Q(u + ' → ' + v)}を見ます。${Q(v)}はまだ訪れていないので、${Q(u)}をいったん置いて${Q(v)}へ深く進みます。`) });
          visit(v);
          if (cycle) return;
        } else {
          used[k] = 'dim';
          snap({ line: 10, edge: k, msg: V.L(`看箭頭${Q(u + ' → ' + v)}：${Q(v)}已經結束，也已經記進 finished 了。${Q(u)}會比它晚記進去，反過來之後一定排在它前面，所以不用再管它。`, `Look at the arrow ${Q(u + ' → ' + v)}: ${Q(v)} is already finished and already in finished. ${Q(u)} will be added after it, so once the list is reversed, ${Q(u)} is sure to come before it. Nothing more to do here.`, `矢印${Q(u + ' → ' + v)}を見ます。${Q(v)}はすでに終了して finished に記録済みです。${Q(u)}はそれより後に記録されるので、逆順にすれば必ず前に並びます。だから、もう気にしなくて大丈夫です。`) });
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
        msg: V.L(`${Q(u)}的箭頭都看完了（f = ${time}），把它記進 finished。所有必須排在${Q(u)}後面的點都已經記過了，反過來之後${Q(u)}就會排在它們前面，所以下方的清單把它填在最左邊：${slots.slice(n - filled).join(' → ')}。`, `All the arrows out of ${Q(u)} are checked (f = ${time}), so add it to finished. Every vertex that must come after ${Q(u)} has already been recorded, so after reversing, ${Q(u)} will come before all of them. That's why the list below puts it at the far left: ${slots.slice(n - filled).join(' → ')}.`, `${Q(u)}の矢印をすべて見終わりました（f = ${time}）。finished に記録します。${Q(u)}より後ろに並ぶべき頂点はすべて記録済みなので、逆順にすれば${Q(u)}はそれらより前に来ます。だから下のリストでは、いちばん左に置きます：${slots.slice(n - filled).join(' → ')}。`),
      });
    };
    for (const u of ids) {
      if (cycle) break;
      if (color[u] !== 'white') continue;
      snap({ line: 16, msg: V.L(`主迴圈找到下一個白色的點${Q(u)}，從它開始做 DFS。`, `The main loop finds the next white vertex, ${Q(u)}, and starts a DFS from it.`, `メインループが次の白い頂点${Q(u)}を見つけたので、そこから DFS を始めます。`) });
      visit(u);
    }
    if (cycle) {
      snap({ line: 17, msg: V.L(`因為${Q(cycle[0])}和${Q(cycle[1])}在同一個環上，誰都沒辦法排在誰的前面。拓撲排序只適用於有向無環圖（DAG）；DFS 只要遇到一條回邊，就能確定圖裡有環，可以立刻停下來回報。`, `${Q(cycle[0])} and ${Q(cycle[1])} lie on the same cycle, so neither can be placed before the other. Topological sorting only works on directed acyclic graphs (DAGs). As soon as DFS meets a single back edge, it knows the graph has a cycle, so it can stop and report that right away.`, `${Q(cycle[0])}と${Q(cycle[1])}は同じ閉路の上にあるので、どちらも相手より前に並べることができません。トポロジカルソートは有向非巡回グラフ（DAG）にしか使えません。DFS は後退辺を 1 本でも見つけた時点で閉路があると確定できるので、すぐに止まって報告できます。`) });
    } else {
      snap({
        line: 18,
        msg: V.L(`完成！把 finished 反過來，拓撲順序就是 ${slots.join(' → ')}。你可以檢查看看：每一條箭頭都從左邊的點指向右邊的點。下方的 f 值由左到右越來越小，這正是「依結束時間由大到小」排列。`, `Done! Reverse finished, and the topological order is ${slots.join(' → ')}. Go ahead and check: every arrow points from a vertex on the left to one on the right. The f values below shrink from left to right, which is exactly "sorted by finish time, largest first."`, `完成です！finished を逆順にすると、トポロジカル順序は ${slots.join(' → ')} です。確かめてみてください。どの矢印も左の頂点から右の頂点へ向いています。下の f の値は左から右へ小さくなっていて、まさに「終了時刻の大きい順」に並んでいます。`),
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
        nodeSub[u] = done[u] ? '' : V.L(`入度 ${indeg[u]}`, `in-degree ${indeg[u]}`, `入次数 ${indeg[u]}`);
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
    snap({ line: 5, msg: V.L(`${topoIntro(key)}先數一數每個點有幾條箭頭指進來，也就是它的入度（小字）。入度是 0，代表它不需要等任何人，現在就可以開始。`, `${topoIntro(key)} First, count how many arrows point into each vertex. That number is its in-degree (the small text). An in-degree of 0 means the vertex isn't waiting for anything and can start right now.`, `${topoIntro(key)}まず、各頂点に入ってくる矢印の本数、つまり入次数（小さい文字）を数えます。入次数が 0 なら何も待つ必要がなく、今すぐ始められます。`) });
    ids.forEach((u) => { if (indeg[u] === 0) queue.push(u); });
    snap({ line: 6, msg: V.L(`入度是 0 的點有${listText(queue.map(Q))}，依序把它們放進佇列。`, `The vertices with in-degree 0 are ${listText(queue.map(Q))}. Put them into the queue in that order.`, `入次数が 0 の頂点は${listText(queue.map(Q))}です。順番にキューへ入れます。`) });
    while (queue.length) {
      const u = queue.shift();
      done[u] = true;
      order.push(u);
      snap({ line: 10, current: u, fresh: true, msg: V.L(`從佇列最前面取出${Q(u)}，把它接到順序的最後面：${order.join(' → ')}。${queue.length ? `佇列裡還有${listText(queue.map(Q))}。` : '佇列現在是空的。'}`, `Take ${Q(u)} from the front of the queue and add it to the end of the order: ${order.join(' → ')}. ${queue.length ? `Still in the queue: ${listText(queue.map(Q))}.` : 'The queue is now empty.'}`, `キューの先頭から${Q(u)}を取り出し、順番の最後につなげます：${order.join(' → ')}。${queue.length ? `キューにはまだ${listText(queue.map(Q))}があります。` : 'キューは空になりました。'}`) });
      for (const { v, k } of adj[u]) {
        const before = indeg[v];
        indeg[v]--;
        removed[k] = true;
        const zero = indeg[v] === 0;
        if (zero) queue.push(v);
        snap({
          line: zero ? 14 : 12, current: u, edge: k, changed: v, changedTo0: zero,
          msg: V.L(`拿掉箭頭${Q(u + ' → ' + v)}，${Q(v)}的入度從 ${before} 變成 ${indeg[v]}。${zero ? `${Q(v)}要等的都完成了，放進佇列。` : `${Q(v)}還有 ${indeg[v]} 個前置條件沒完成，再等等。`}`, `Remove the arrow ${Q(u + ' → ' + v)}. The in-degree of ${Q(v)} drops from ${before} to ${indeg[v]}. ${zero ? `Everything ${Q(v)} was waiting for is done, so it goes into the queue.` : `${Q(v)} still has ${indeg[v]} unfinished ${indeg[v] === 1 ? 'prerequisite' : 'prerequisites'}, so it waits a little longer.`}`, `矢印${Q(u + ' → ' + v)}を取り除くと、${Q(v)}の入次数は ${before} から ${indeg[v]} になります。${zero ? `${Q(v)}が待っていたものはすべて終わったので、キューに入れます。` : `${Q(v)}にはまだ終わっていない前提が ${indeg[v]} 個あるので、もう少し待ちます。`}`),
        });
      }
    }
    if (order.length === n) {
      snap({ line: 17, msg: V.L(`佇列空了，${n} 個點全部排進去了：${order.join(' → ')}。每一個點都是在「指向它的點全部排好之後」才放進來的，所以每條箭頭一定由前指向後。`, `The queue is empty, and all ${n} vertices are in the order: ${order.join(' → ')}. Each vertex was added only after every vertex pointing to it had been placed, so every arrow is sure to point from earlier to later.`, `キューが空になり、${n} 個の頂点がすべて並びました：${order.join(' → ')}。どの頂点も「自分を指す頂点がすべて並んだあと」に加えられたので、どの矢印も必ず前から後ろへ向きます。`) });
    } else {
      const rest = ids.filter((u) => !done[u]);
      snap({ line: 16, msg: V.L(`佇列空了，可是${listText(rest.map(Q))}還沒排進去：它們的入度一直降不到 0，因為其中有幾個點繞成了一個環，互相等待對方。只排出 ${order.length} 個點、少於 ${n} 個，就表示圖裡有環，沒有拓撲順序。`, `The queue is empty, but ${listText(rest.map(Q))} still haven't been placed. Their in-degrees never drop to 0, because some of them form a cycle and keep waiting for each other. Placing only ${order.length} of the ${n} vertices tells us the graph has a cycle and no topological order.`, `キューは空になりましたが、${listText(rest.map(Q))}はまだ並んでいません。いくつかの頂点が閉路をつくってお互いを待ち合っているので、入次数がいつまでも 0 になりません。${n} 個のうち ${order.length} 個しか並べられなかったということは、グラフに閉路があり、トポロジカル順序がないということです。`) });
    }
    return F;
  }

  function setupTopo(fig, which) {
    const [gDiv, cDiv] = twoPanels(fig);
    V.legend(fig, which === 'dfs'
      ? [['current', V.L('正在探索', 'Exploring', '探索中')], ['frontier', V.L('灰色：還沒結束', 'Gray: not finished yet', '灰色：未終了')], ['done', V.L('已經結束、放進清單', 'Finished, added to the list', '終了してリストに追加済み')], ['tree', V.L('走下去的邊', 'Edge followed', 'たどった辺')], ['bad', V.L('回邊（有環）', 'Back edge (cycle!)', '後退辺（閉路あり）')]]
      : [['current', V.L('剛取出的點', 'Just taken out', '取り出したばかりの頂点')], ['frontier', V.L('在佇列裡等待', 'Waiting in the queue', 'キューで待機中')], ['done', V.L('已經排進順序', 'Placed in the order', '順番に並べ済み')], ['active', V.L('正在拿掉的箭頭', 'Arrow being removed', '取り除いている矢印')], ['dim', V.L('已經拿掉的箭頭', 'Arrow already removed', '取り除いた矢印')]]);
    let key = 'course', gRender = null;
    const cRender = V.cells(cDiv, { indexBase: 1 });
    const player = new V.Player(fig, (f) => { gRender(f); cRender(f); });
    const run = () => {
      const p = TOPO_PRESETS[key];
      gRender = V.graph(gDiv, Object.assign({ label: V.L(`拓撲排序的範例：${p.title}`, `Topological sort example: ${p.title}`, `トポロジカルソートの例：${p.title}`) }, p.spec));
      player.load(which === 'dfs' ? topoDfsFrames(key) : topoKahnFrames(key));
    };
    player.extra.append(V.field(V.L('例子', 'Example', '例'), select(Object.keys(TOPO_PRESETS).map((k) => [k, TOPO_PRESETS[k].title]), (v) => { key = v; run(); })));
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
    snap1({ line: 9, msg: V.L(`第一步：在原來的圖 G 上做一次完整的 DFS（從 ${start} 開始），目的只有一個：記下每個點的結束時間 f。下方會依結束的先後，把點一個一個排起來。`, `Step 1: run one complete DFS on the original graph G (starting from ${start}). It has just one purpose: to record each vertex's finish time f. Below, the vertices line up one by one in the order they finish.`, `ステップ 1：もとのグラフ G で DFS を 1 回最後まで行います（${start} から開始）。目的はただ 1 つ、各頂点の終了時刻 f を記録することです。下には、終了した順に頂点を 1 つずつ並べていきます。`) });
    const visit1 = (u, from, k0) => {
      time++;
      d[u] = time;
      color[u] = 'gray';
      stack.push(u);
      snap1({ line: 4, edge: k0, msg: from == null ? V.L(`時間 ${time}：從 ${u} 出發，記下 d = ${time}。`, `Time ${time}: start from ${u} and record d = ${time}.`, `時刻 ${time}：${u} から出発し、d = ${time} を記録します。`) : V.L(`時間 ${time}：沿著 ${from} → ${u} 走到 ${u}，記下 d = ${time}。`, `Time ${time}: follow ${from} → ${u} to reach ${u}, and record d = ${time}.`, `時刻 ${time}：${from} → ${u} をたどって ${u} に着き、d = ${time} を記録します。`) });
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
      snap1({ line: 8, fresh: true, msg: V.L(`時間 ${time}：${u} 能走的路都走完了，結束時間 f = ${time}，排到下方清單的第 ${finish.length} 個。`, `Time ${time}: ${u} has no more paths to follow. Its finish time is f = ${time}, and it takes spot ${finish.length} in the list below.`, `時刻 ${time}：${u} から行ける道はすべて行き終えました。終了時刻は f = ${time} で、下のリストの ${finish.length} 番目に並びます。`) });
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
    snap2({ line: 12, msg: V.L(`第二步：把每一條邊都反過來，得到轉置圖 Gᵀ。同一個強連通分量裡的點，反過來之後還是可以互相到達；但是分量和分量之間的箭頭，全部都換了方向。下方的清單也改成依結束時間由大到小排列。`, `Step 2: reverse every edge to get the transpose graph Gᵀ. Vertices in the same strongly connected component can still reach each other after the flip, but every arrow between different components now points the other way. The list below is now sorted by finish time, largest first.`, `ステップ 2：すべての辺の向きを逆にして、転置グラフ Gᵀ を作ります。同じ強連結成分の頂点どうしは、逆にしても互いに行き来できます。けれども、成分と成分の間の矢印はすべて向きが変わります。下のリストも、終了時刻の大きい順に並べ替えました。`) });
    const visit2 = (u, c, members) => {
      comp[u] = c;
      members.push(u);
      visiting[u] = true;
      snap2({ line: 19, current: u, msg: V.L(`在 Gᵀ 上走到 ${u}，把它收進第 ${c + 1} 個分量。目前收到：${listText(members)}。`, `On Gᵀ we reach ${u} and add it to component ${c + 1}. Collected so far: ${listText(members)}.`, `Gᵀ の上で ${u} に着いたので、${c + 1} 番目の成分に加えます。ここまでに集めた頂点：${listText(members)}。`) });
      for (const { v, k } of radj[u]) {
        if (comp[v] == null) {
          tree2[k] = true;
          snap2({ line: 22, current: u, edge: k, msg: V.L(`Gᵀ 上有箭頭 ${u} → ${v}（原圖裡是 ${v} → ${u}），${v} 還沒有分量，走過去。`, `Gᵀ has an arrow ${u} → ${v} (it was ${v} → ${u} in the original graph). ${v} doesn't belong to any component yet, so we go there.`, `Gᵀ には矢印 ${u} → ${v} があります（もとのグラフでは ${v} → ${u}）。${v} はまだどの成分にも属していないので、そちらへ進みます。`) });
          visit2(v, c, members);
        } else if (comp[v] !== c) {
          blockedCount++;
          snap2({
            line: 21, current: u, edge: k, blocked: true,
            msg: blockedCount === 1
              ? V.L(`Gᵀ 上有箭頭 ${u} → ${v}，但 ${v} 已經屬於第 ${comp[v] + 1} 個分量了，不能走過去。這就是整個方法的關鍵：因為依 f 由大到小處理，往外的箭頭只會碰到已經收好的分量，DFS 才不會跑出自己的分量。`, `Gᵀ has an arrow ${u} → ${v}, but ${v} already belongs to component ${comp[v] + 1}, so we don't go there. This is the key to the whole method: because we work from the largest f down, any arrow leading out only reaches components that are already collected, so the DFS never wanders outside its own component.`, `Gᵀ には矢印 ${u} → ${v} がありますが、${v} はすでに ${comp[v] + 1} 番目の成分に属しているので、進みません。これがこの方法全体の鍵です。f の大きい順に処理しているので、外へ向かう矢印はすでに集め終えた成分にしか届かず、DFS が自分の成分の外へはみ出すことがないのです。`)
              : V.L(`Gᵀ 上的箭頭 ${u} → ${v} 通往已經收好的第 ${comp[v] + 1} 個分量，一樣不走過去。`, `The arrow ${u} → ${v} in Gᵀ leads to component ${comp[v] + 1}, which is already collected, so again we don't take it.`, `Gᵀ の矢印 ${u} → ${v} は集め終えた ${comp[v] + 1} 番目の成分へ向かうので、同じく進みません。`),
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
        msg: V.L(`${skippedNote.length ? `${listText(skippedNote)} 已經有分量了，跳過。` : ''}依結束時間由大到小，下一個還沒有分量的點是 ${u}（f = ${f[u]}）。在 Gᵀ 上從 ${u} 出發做 DFS，走得到的點就是 ${u} 所在的強連通分量。`, `${skippedNote.length ? `${listText(skippedNote)} already ${skippedNote.length === 1 ? 'has' : 'have'} a component, so we skip ${skippedNote.length === 1 ? 'it' : 'them'}. ` : ''}Going by finish time from largest to smallest, the next vertex without a component is ${u} (f = ${f[u]}). Run a DFS on Gᵀ from ${u}: the vertices it reaches form the strongly connected component that contains ${u}.`, `${skippedNote.length ? `${listText(skippedNote)} はすでに成分が決まっているので飛ばします。` : ''}終了時刻の大きい順で、まだ成分が決まっていない次の頂点は ${u}（f = ${f[u]}）です。Gᵀ の上で ${u} から DFS を行うと、たどり着ける頂点が ${u} を含む強連結成分になります。`),
      });
      skippedNote = [];
      visit2(u, c, members);
      comps.push(members);
      snap2({ line: 28, pick: u, msg: V.L(`從 ${u} 出發，在 Gᵀ 上一共走到了 ${listText(members)}，它們就是第 ${c + 1} 個強連通分量：彼此都可以互相到達。`, `Starting from ${u}, the DFS on Gᵀ reached ${listText(members)}. ${members.length === 1 ? `So ${u} forms strongly connected component ${c + 1} all by itself.` : `They form strongly connected component ${c + 1}: each of them can reach all the others.`}`, `${u} から出発して、Gᵀ の上で ${listText(members)} にたどり着きました。${members.length === 1 ? `${u} だけで ${c + 1} 番目の強連結成分になります。` : `これが ${c + 1} 番目の強連結成分で、互いに行き来できます。`}`) });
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
      msg: V.L(`完成！回到原圖 G 來看，一共有 ${comps.length} 個強連通分量：${listText(comps.map((_, c) => name(c)))}。${between.length ? `亮起來的是分量之間的邊：${listText(between)}。` : ''}把每個分量縮成一個點，得到的「分量圖」一定沒有環。`, `Done! Back on the original graph G, there are ${comps.length} strongly connected components: ${listText(comps.map((_, c) => name(c)))}. ${between.length ? `The highlighted edges run between components: ${listText(between)}. ` : ''}If you shrink each component down to a single vertex, the resulting "component graph" never has a cycle.`, `完了です！もとのグラフ G に戻ってみると、強連結成分は全部で ${comps.length} 個あります：${listText(comps.map((_, c) => name(c)))}。${between.length ? `光っているのは成分と成分の間の辺です：${listText(between)}。` : ''}各成分を 1 つの頂点に縮めてできる「成分グラフ」には、閉路が決してできません。`),
    });
    return F;
  }

  function setupScc(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), tDiv = V.el('div'), cDiv = V.el('div');
    stage.replaceChildren(gDiv, tDiv, cDiv);
    V.legend(fig, [['current', V.L('正在處理的點', 'Vertex being processed', '処理中の頂点')], ['frontier', V.L('灰色：還沒結束', 'Gray: not finished yet', '灰色：未終了')], ['done', V.L('第一步：已經結束', 'Step 1: finished', 'ステップ 1：終了')], ['tree', V.L('DFS 走過的邊', 'Edge used by the DFS', 'DFS がたどった辺')], ['bad', V.L('碰到別的分量', 'Leads to another component', '別の成分にぶつかる')], ['found', V.L('分量（每個分量一種顏色）', 'Component (one color each)', '成分（成分ごとに 1 色）')]]);
    const gRender = V.graph(gDiv, Object.assign({ label: V.L('原來的有向圖 G', 'The original directed graph G', 'もとの有向グラフ G') }, SCC_SPEC));
    const tRender = V.graph(tDiv, Object.assign({ label: V.L('轉置圖：每一條邊都反過來', 'Transpose graph: every edge reversed', '転置グラフ：すべての辺を逆向きに') }, transpose(SCC_SPEC)));
    const cRender = V.cells(cDiv, { index: false });
    const player = new V.Player(fig, (f) => {
      gDiv.hidden = f.phase !== 1;
      tDiv.hidden = f.phase === 1;
      (f.phase === 1 ? gRender : tRender)(f);
      cRender(f);
    });
    const startSel = select(SCC_SPEC.nodes.map((n) => [n.id, n.id]), (v) => player.load(sccFrames(SCC_SPEC, v)));
    player.extra.append(V.field(V.L('第一次 DFS 從哪裡開始', 'Where the first DFS starts', '1 回目の DFS の開始頂点'), startSel));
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
