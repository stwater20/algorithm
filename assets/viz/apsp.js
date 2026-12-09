/*
 * 第 23 章　全點對最短路徑
 *   ch23-floyd-warshall  Floyd–Warshall 一格一格地更新距離表（也可以故意把 k 放到最內層，看看哪裡出錯）
 *   ch23-johnson         Johnson 的重新秤重：h 從哪裡來、為什麼最短路徑不會變、為什麼邊會變成非負
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const INF = Infinity;

  /* ---------------- 小工具（純函式） ---------------- */
  const fmt = (x) => (x === INF ? '∞' : x === -INF ? '−∞' : x < 0 ? '−' + -x : String(x));
  const par = (x) => (x < 0 ? `(${fmt(x)})` : fmt(x));

  function specOf(sc, weights) {
    return {
      width: sc.width,
      height: sc.height,
      r: sc.r || 20,
      directed: true,
      label: sc.aria,
      nodes: sc.nodes.map((n, k) => ({ id: k, x: n.x, y: n.y, label: n.label, sub: n.sub })),
      edges: sc.edges.map(([u, v, w, bend], k) => ({ u, v, w: fmt(weights ? weights[k] : w), bend: bend || 0 })),
    };
  }

  /** 兩個區塊左右並排（窄螢幕會自動變成上下）。 */
  function splitRow(parent, count) {
    const row = V.el('div', 'viz-split');
    row.style.display = 'grid';
    row.style.gridTemplateColumns = 'repeat(auto-fit, minmax(min(100%, 16rem), 1fr))';
    row.style.gap = '0.6rem 1.2rem';
    row.style.alignItems = 'center';
    const parts = [];
    for (let k = 0; k < count; k++) parts.push(row.appendChild(V.el('div')));
    parent.append(row);
    return parts;
  }

  /* ================================================================== */
  /* 1. Floyd–Warshall                                                    */
  /* ================================================================== */
  const FW = {
    width: 380, height: 290,
    aria: '一張有五個點、八條有向邊的圖，其中 C → B 的長度是負的',
    nodes: [
      { label: 'A', x: 60, y: 60 },
      { label: 'B', x: 320, y: 60 },
      { label: 'C', x: 320, y: 230 },
      { label: 'D', x: 190, y: 230 },
      { label: 'E', x: 60, y: 230 },
    ],
    edges: [[0, 1, 7], [1, 0, 3, 26], [0, 3, 2], [0, 4, 1], [4, 3, 3], [3, 2, 2], [2, 1, -1], [3, 1, 6]],
  };
  const FW_DEFAULT = FW.edges.map((e) => e[2]);

  function fwInit(weights) {
    const n = FW.nodes.length;
    const d = [], nxt = [];
    for (let i = 0; i < n; i++) {
      d.push(Array(n).fill(INF));
      nxt.push(Array(n).fill(-1));
      d[i][i] = 0;
      nxt[i][i] = i;
    }
    FW.edges.forEach(([u, v], k) => {
      if (weights[k] < d[u][v]) { d[u][v] = weights[k]; nxt[u][v] = v; }
    });
    return { d, nxt };
  }

  /** 正確順序的 Floyd–Warshall，只回傳最後的結果（拿來和錯誤的順序比對）。 */
  function fwResult(weights) {
    const { d, nxt } = fwInit(weights), n = d.length;
    for (let k = 0; k < n; k++)
      for (let i = 0; i < n; i++)
        for (let j = 0; j < n; j++)
          if (d[i][k] + d[k][j] < d[i][j]) { d[i][j] = d[i][k] + d[k][j]; nxt[i][j] = nxt[i][k]; }
    return { d, nxt };
  }

  function pathOf(nxt, i, j) {
    if (nxt[i][j] < 0) return [];
    const p = [i];
    for (let x = i; x !== j && p.length <= nxt.length; ) { x = nxt[x][j]; p.push(x); }
    return p;
  }

  /**
   * opt：{ gran: 'change'（只看有變小的格子）| 'all'（每一格都看）| 'k'（一次一整個回合）,
   *        wrong: true 時把 k 放在最內層, weights: 每條邊的長度 }
   */
  function fwFrames(opt) {
    const weights = opt.weights || FW_DEFAULT;
    const n = FW.nodes.length, name = (k) => FW.nodes[k].label;
    const edgeAt = {};
    FW.edges.forEach(([u, v], k) => { if (edgeAt[`${u},${v}`] == null || weights[k] < weights[edgeAt[`${u},${v}`]]) edgeAt[`${u},${v}`] = k; });
    const { d, nxt } = fwInit(weights);
    const labels = FW.nodes.map((x) => x.label);
    const F = [];
    const pathText = (p) => p.map(name).join(' → ');
    const snap = (o) => {
      const node = {}, edge = {}, states = {}, rowStates = {}, colStates = {};
      if (o.k != null) {
        node[o.k] = 'pivot';
        rowStates[o.k] = 'active';
        colStates[o.k] = 'active';
        for (let t = 0; t < n; t++) { states[`${o.k},${t}`] = 'active'; states[`${t},${o.k}`] = 'active'; }
      }
      (o.lit || []).forEach(([a, b], idx) => {
        const p = pathOf(nxt, a, b);
        for (let t = 0; t + 1 < p.length; t++) {
          const e = edgeAt[`${p[t]},${p[t + 1]}`];
          if (e != null) edge[e] = o.litState ? o.litState[idx] : 'path';
        }
      });
      if (o.i != null) {
        node[o.i] = 'current';
        node[o.j] = 'compare';
        if (o.k != null) { states[`${o.i},${o.k}`] = 'compare'; states[`${o.k},${o.j}`] = 'compare'; }
        states[`${o.i},${o.j}`] = o.changed ? 'changed' : 'key';
      }
      (o.cells || []).forEach(([a, b, st]) => { states[`${a},${b}`] = st; });
      F.push({
        line: o.line, msg: o.msg, node, edge, states, rowStates, colStates,
        grid: d.map((r) => r.map(fmt)), rowLabels: labels, colLabels: labels,
      });
    };

    if (!opt.wrong) {
      snap({ line: 3, msg: '表格第 i 列、第 j 行的數字，是目前知道「從 i 走到 j」最短要多遠。一開始還不准在中途經過任何點，所以只能直接走一條邊：有邊就填邊的長度，沒有邊就是 ∞，自己到自己是 0。' });
      for (let k = 0; k < n; k++) {
        const allowed = FW.nodes.slice(0, k + 1).map((x) => x.label).join('、');
        const head = k === 0
          ? `第 1 回合：現在允許路徑在中途經過 ${name(k)}。${name(k)} 那一列（從 ${name(k)} 出發）和那一行（走到 ${name(k)}）在這一回合都不會變，因為「先到 ${name(k)} 再從 ${name(k)} 出發」對它們沒有幫助。我們要對其他每一格 d[i][j] 問一句：先走到 ${name(k)}、再從 ${name(k)} 走到 j，會不會比較近？`
          : `第 ${k + 1} 回合：中途可以經過的點變成 ${allowed}（新加入的是 ${name(k)}）。特別標示出來的 ${name(k)} 列和 ${name(k)} 行就是這一回合的材料：任何新的路，都是「i 到 ${name(k)}」接上「${name(k)} 到 j」拼起來的。`;
        snap({ k, line: 6, msg: head });
        const changed = [];
        for (let i = 0; i < n; i++) {
          for (let j = 0; j < n; j++) {
            if (i === k || j === k || i === j) continue;
            const a = d[i][k], b = d[k][j], old = d[i][j];
            const cand = a + b;
            if (cand < old) {
              d[i][j] = cand;
              nxt[i][j] = nxt[i][k];
              changed.push([i, j, old]);
              if (opt.gran !== 'k') {
                snap({
                  k, i, j, changed: true, lit: [[i, j]], line: 10,
                  msg: `${name(i)} 到 ${name(j)}：經過 ${name(k)} 的話是 d[${name(i)}][${name(k)}] + d[${name(k)}][${name(j)}] = ${fmt(a)} + ${par(b)} = ${fmt(cand)}，比目前的 ${fmt(old)} 小，所以改成 ${fmt(cand)}。現在 ${name(i)} 到 ${name(j)} 最短的走法是 ${pathText(pathOf(nxt, i, j))}。`,
                });
              }
            } else if (opt.gran === 'all') {
              let msg;
              if (a === INF) msg = `${name(i)} 到 ${name(j)}：目前還不知道怎麼從 ${name(i)} 走到 ${name(k)}（d[${name(i)}][${name(k)}] = ∞），經過 ${name(k)} 行不通，維持 ${fmt(old)}。`;
              else if (b === INF) msg = `${name(i)} 到 ${name(j)}：目前還不知道怎麼從 ${name(k)} 走到 ${name(j)}（d[${name(k)}][${name(j)}] = ∞），經過 ${name(k)} 行不通，維持 ${fmt(old)}。`;
              else msg = `${name(i)} 到 ${name(j)}：經過 ${name(k)} 是 ${fmt(a)} + ${par(b)} = ${fmt(cand)}，沒有比目前的 ${fmt(old)} 小，維持原樣。`;
              snap({ k, i, j, lit: [[i, k], [k, j]], litState: ['active', 'active'], line: 9, msg });
            }
          }
        }
        if (opt.gran === 'k') {
          const list = changed.map(([i, j, old]) => `d[${name(i)}][${name(j)}] 從 ${fmt(old)} 變成 ${fmt(d[i][j])}`).join('、');
          snap({
            k, cells: changed.map(([i, j]) => [i, j, 'changed']), lit: changed.map(([i, j]) => [i, j]), line: 10,
            msg: changed.length ? `經過 ${name(k)} 之後，有 ${changed.length} 格變小了：${list}。` : `經過 ${name(k)} 沒有讓任何一格變小。`,
          });
        } else if (!changed.length) {
          snap({ k, line: 9, msg: `這一回合檢查完了，經過 ${name(k)} 沒有讓任何一格變小。不要緊，這只代表 ${name(k)} 暫時幫不上忙。` });
        }
      }
      const negative = d.some((r, i) => r[i] < 0);
      snap({
        line: 12,
        msg: negative
          ? '五個回合都做完了，可是對角線上出現了負數：某個點繞一圈回到自己，距離竟然變短了。這代表圖裡有負環，表格裡的數字就沒有意義了。'
          : `五個回合都做完了！表格裡每一格，都是兩點之間真正的最短距離；對角線全都還是 0，代表圖裡沒有負環。三層迴圈各跑 ${n} 次，總共 ${n}³ = ${n * n * n} 次比較，也就是 Θ(n³)。`,
      });
      return F;
    }

    // 錯誤的順序：i、j 在外面，k 在最內層
    const right = fwResult(weights);
    const seen = {};
    snap({ line: 0, msg: '這次故意把 k 放在最內層：先固定一格 (i, j)，再一口氣試遍所有的中繼點 k，試完就換下一格，不再回頭。聽起來好像每一種中繼點都試過了，但我們來看看結果。' });
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        seen[`${i},${j}`] = d.map((r) => r.slice());
        for (let k = 0; k < n; k++) {
          const a = d[i][k], b = d[k][j], old = d[i][j];
          if (a + b < old) {
            d[i][j] = a + b;
            nxt[i][j] = nxt[i][k];
            snap({
              k, i, j, changed: true, lit: [[i, j]], line: 10,
              msg: `處理 ${name(i)} 到 ${name(j)} 這一格：經過 ${name(k)} 是 ${fmt(a)} + ${par(b)} = ${fmt(a + b)}，比 ${fmt(old)} 小，改成 ${fmt(a + b)}。`,
            });
          }
        }
      }
    }
    const wrongCells = [];
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (d[i][j] !== right.d[i][j]) wrongCells.push([i, j]);
    if (!wrongCells.length) {
      snap({ line: 0, msg: '這一組邊長剛好沒有算錯，但這只是運氣好。換回預設的邊長，就會看到錯誤的順序漏掉了一條路。' });
      return F;
    }
    const [wi, wj] = wrongCells[0];
    const truePath = pathOf(right.nxt, wi, wj);
    const p = truePath[truePath.length - 2];
    const then = seen[`${wi},${wj}`][wi][p];
    const list = wrongCells.map(([i, j]) => `d[${name(i)}][${name(j)}] 算成 ${fmt(d[i][j])}，但真正的答案是 ${fmt(right.d[i][j])}`).join('；');
    const why = then > right.d[wi][p]
      ? `問題出在：處理 ${name(wi)} 到 ${name(wj)} 這一格的時候，d[${name(wi)}][${name(p)}] 還是 ${fmt(then)}（${name(wi)} 到 ${name(p)} 的好路要等到後面處理那一格時才會被找到），所以「先到 ${name(p)} 再走 ${name(p)} → ${name(wj)}」這條路被漏掉了；等它被找到的時候，${name(wi)} 到 ${name(wj)} 這一格已經不會再回頭檢查了。`
      : `問題出在：處理 ${name(wi)} 到 ${name(wj)} 這一格的時候，需要的幾段路都還沒有算好，而這一格之後不會再回頭檢查。`;
    snap({
      cells: wrongCells.map(([i, j]) => [i, j, 'bad']), line: 0,
      msg: `結果出錯了：${list}（應該走 ${pathText(truePath)}）。${why}把 k 放在最外層，每加入一個新的中繼點，就把所有格子重新檢查一遍，才不會漏掉。`,
    });
    return F;
  }

  function setupFloyd(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const [gDiv, mDiv] = splitRow(stage, 2);
    V.legend(fig, [['pivot', '中繼點 k'], ['current', '起點 i'], ['compare', '終點 j'], ['active', 'k 那一列與那一行'], ['changed', '剛剛變小的格子'], ['path', '新的最短路'], ['bad', '算錯的格子']]);
    let weights = FW_DEFAULT.slice();
    let drawGraph = V.graph(gDiv, specOf(FW, weights));
    const drawTable = V.matrix(mDiv, { corner: '從＼到', caption: '距離表 d：第 i 列第 j 行是從 i 到 j 的距離' });
    const player = new V.Player(fig, (f) => { drawGraph(f); drawTable(f); });
    const gran = V.el('select');
    [['change', '只看有變小的格子'], ['all', '每一格都看'], ['k', '一次看一整個回合']].forEach(([v, t]) => {
      const o = V.el('option', null, t);
      o.value = v;
      gran.append(o);
    });
    const order = V.el('select');
    [['right', '正確：k 在最外層'], ['wrong', '錯誤：k 在最內層']].forEach(([v, t]) => {
      const o = V.el('option', null, t);
      o.value = v;
      order.append(o);
    });
    const run = () => player.load(fwFrames({ gran: gran.value, wrong: order.value === 'wrong', weights }));
    gran.addEventListener('change', run);
    order.addEventListener('change', run);
    player.extra.append(
      V.field('每一步看', gran),
      V.field('迴圈順序', order),
      V.button('隨機換一組邊長', () => {
        // C → B 可以是負的（−2 到 3），其他邊是 1 到 9；這樣任何環的總長度都還是正的，不會出現負環
        weights = FW.edges.map(([u, v]) => (u === 2 && v === 1 ? V.rand(-2, 3) : V.rand(1, 9)));
        drawGraph = V.graph(gDiv, specOf(FW, weights));
        run();
      }),
      V.button('恢復預設', () => {
        weights = FW_DEFAULT.slice();
        drawGraph = V.graph(gDiv, specOf(FW, weights));
        run();
      }),
    );
    run();
  }

  /* ================================================================== */
  /* 2. Johnson 的重新秤重                                                */
  /* ================================================================== */
  const JO = {
    width: 540, height: 320,
    aria: '五個點的有向圖，加上一個輔助點 q，q 連到每一個點',
    nodes: [
      { label: 'q', x: 270, y: 35 },
      { label: 'A', x: 60, y: 165 },
      { label: 'B', x: 165, y: 270 },
      { label: 'C', x: 270, y: 165 },
      { label: 'D', x: 375, y: 270 },
      { label: 'E', x: 480, y: 165 },
    ],
    // 前 5 條是 q 連出去的輔助邊，後 6 條才是原本的圖
    edges: [[0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0], [0, 5, 0],
      [1, 2, 2], [1, 3, 1], [2, 3, -3], [2, 4, 3], [3, 4, 4], [4, 5, -2]],
  };
  const JO_SPOKES = 5;
  const JO_PAIRS = [[1, 5], [1, 3], [2, 4], [1, 4], [2, 5]];

  /** 從 a 到 b 的所有簡單路徑（只走原本的圖，不經過 q）。 */
  function allPaths(a, b) {
    const out = [];
    const walk = (x, path, es) => {
      if (x === b) { out.push({ nodes: path.slice(), edges: es.slice() }); return; }
      JO.edges.forEach(([u, v], e) => {
        if (e < JO_SPOKES || u !== x || path.includes(v)) return;
        path.push(v); es.push(e);
        walk(v, path, es);
        path.pop(); es.pop();
      });
    };
    walk(a, [a], []);
    return out;
  }

  /** customH：null 表示用 Bellman–Ford 算 h；否則是 [h(A), …, h(E)]。pairIdx：要比較哪一對點的路徑。 */
  function johnsonFrames(customH, pairIdx) {
    const n = JO.nodes.length, name = (k) => JO.nodes[k].label;
    const G = JO.edges.map((e, k) => k).filter((k) => k >= JO_SPOKES);
    const h = Array(n).fill(0), pi = Array(n).fill(-1), piEdge = Array(n).fill(-1);
    if (customH) {
      for (let k = 1; k < n; k++) h[k] = customH[k - 1];
    } else {
      const d = Array(n).fill(INF);
      d[0] = 0;
      for (let r = 1; r < n; r++) {
        JO.edges.forEach(([u, v, w], e) => {
          if (d[u] + w < d[v]) { d[v] = d[u] + w; pi[v] = u; piEdge[v] = e; }
        });
      }
      for (let k = 0; k < n; k++) h[k] = d[k];
    }
    const hw = JO.edges.map(([u, v, w]) => w + h[u] - h[v]);
    const [pa, pb] = JO_PAIRS[pairIdx || 0];
    const paths = allPaths(pa, pb);
    const pw = (p, arr) => p.edges.reduce((t, e) => t + arr[e], 0);
    const original = JO.edges.map((e) => e[2]);

    let stage = 0;           // 0：原圖、1：加上 q、2：知道 h、3：重新秤重中、4：比較路徑
    let doneEdges = 0;       // 已經重新秤重的邊數
    const F = [];
    const snap = (o) => {
      const node = {}, edge = {}, nodeSub = {}, edgeLabel = {}, states = {}, rowStates = {}, states2 = {};
      const showQ = stage === 1 || (stage === 2 && !customH);
      node[0] = showQ ? 'pivot' : 'dim';
      for (let e = 0; e < JO_SPOKES; e++) edge[e] = showQ ? (stage === 1 ? 'active' : '') : 'dim';
      G.forEach((e, idx) => {
        if (idx < doneEdges) {
          edgeLabel[e] = fmt(hw[e]);
          edge[e] = hw[e] >= 0 ? 'good' : 'bad';
        } else {
          edgeLabel[e] = fmt(original[e]);
          if (original[e] < 0) edge[e] = 'bad';
        }
      });
      if (stage >= 2) for (let k = 1; k < n; k++) nodeSub[k] = `h = ${fmt(h[k])}`;
      (o.treeEdges || []).forEach((e) => { edge[e] = 'tree'; });
      if (o.v != null) node[o.v] = 'current';
      if (o.e != null) {
        edge[o.e] = (edge[o.e] ? edge[o.e] + ' ' : '') + 'active';
        node[JO.edges[o.e][0]] = 'current';
        node[JO.edges[o.e][1]] = 'compare';
        rowStates[o.e - JO_SPOKES] = 'active';
      }
      (o.pathEdges || []).forEach((e) => { edge[e] = 'path'; });
      if (o.pair) { node[pa] = 'current'; node[pb] = 'compare'; }
      const grid = G.map((e, idx) => {
        const [u, v, w] = JO.edges[e];
        return [fmt(w), stage >= 2 ? fmt(h[u]) : null, stage >= 2 ? fmt(h[v]) : null, idx < doneEdges ? fmt(hw[e]) : null];
      });
      G.forEach((e, idx) => { if (idx < doneEdges) states[`${idx},3`] = hw[e] >= 0 ? 'good' : 'bad'; });
      const best = Math.min(...paths.map((p) => pw(p, original)));
      const grid2 = paths.map((p) => [fmt(pw(p, original)), stage >= 4 ? fmt(pw(p, hw)) : null, stage >= 4 ? fmt(pw(p, hw) - pw(p, original)) : null]);
      paths.forEach((p, r) => { if (stage >= 4 && pw(p, original) === best) { states2[`${r},0`] = 'found'; states2[`${r},1`] = 'found'; } });
      F.push({
        line: o.line, msg: o.msg, node, edge, nodeSub, edgeLabel,
        grid, states, rowStates,
        rowLabels: G.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])}`),
        colLabels: ['w', 'h(起點)', 'h(終點)', 'ŵ'],
        grid2, states2,
        rowLabels2: paths.map((p) => p.nodes.map(name).join('→')),
        colLabels2: ['原本的長度', '重新秤重後', '相差'],
      });
    };

    const negatives = G.filter((e) => original[e] < 0);
    snap({
      line: 1,
      msg: `這張圖有 ${negatives.length} 條負的邊（${negatives.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} 是 ${fmt(original[e])}`).join('、')}），所以不能直接對每個點跑 Dijkstra。Johnson 的想法是：先幫每條邊「重新秤重」，讓它們都變成非負的，同時又不改變誰是最短路徑。`,
    });

    if (!customH) {
      stage = 1;
      snap({ line: 3, msg: '第一步：加一個新的點 q，從 q 到每一個點都連一條長度 0 的邊。q 只是暫時的幫手，用完就會拿掉；因為 q 只有往外的邊，加上它不會替原本的圖製造任何新的路。' });
      stage = 2;
      for (let v = 1; v < n; v++) {
        const chain = [v], es = [];
        for (let x = v; pi[x] >= 0; x = pi[x]) { chain.push(pi[x]); es.push(piEdge[x]); }
        chain.reverse();
        es.reverse();
        let msg;
        if (chain.length === 2) {
          msg = `h(${name(v)}) = ${fmt(h[v])}：從 q 直接走到 ${name(v)} 就是最短的了。`;
        } else {
          const sum = es.map((e) => par(JO.edges[e][2])).join(' + ');
          msg = `h(${name(v)}) = ${fmt(h[v])}：從 q 出發最短的走法是 ${chain.map(name).join(' → ')}，長度 ${sum} = ${fmt(h[v])}，比直接走 q → ${name(v)} 的 0 還短。`;
        }
        if (v === 1) msg = `用 Bellman–Ford 從 q 出發，算出到每個點的最短距離，記作 h。${msg}因為 q 到每個點都有一條長度 0 的邊，h 一定不會大於 0。`;
        snap({ v, treeEdges: es, line: 4, msg });
      }
    } else {
      stage = 2;
      snap({ line: 4, msg: `這次不跑 Bellman–Ford，直接用你設定的 h：${JO.nodes.slice(1).map((x, k) => `h(${x.label}) = ${fmt(h[k + 1])}`).join('、')}。我們來看看這組 h 好不好用。` });
    }

    stage = 3;
    let explained = false;
    G.forEach((e, idx) => {
      const [u, v, w] = JO.edges[e];
      doneEdges = idx + 1;
      let msg = `${name(u)} → ${name(v)}：ŵ = w + h(${name(u)}) − h(${name(v)}) = ${fmt(w)} + ${par(h[u])} − ${par(h[v])} = ${fmt(hw[e])}。`;
      if (hw[e] < 0) msg += '變成負的了！這組 h 沒辦法讓這條邊變成非負。';
      else if (!customH && !explained) {
        msg += `一定不會是負的，因為 h(${name(v)}) ≤ h(${name(u)}) + w（先從 q 走到 ${name(u)}、再走這條邊，本來就是到 ${name(v)} 的一條候選路線），移項就是 ŵ ≥ 0。`;
        explained = true;
      } else if (!customH && hw[e] === 0) msg += `剛好是 0：這條邊正好躺在 q 到 ${name(v)} 的最短路徑上。`;
      snap({ e, line: 7, msg });
    });
    const badEdges = G.filter((e) => hw[e] < 0);
    let summary;
    if (!badEdges.length) {
      const fixed = negatives.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])}`).join('、');
      summary = customH
        ? '這組 h 也剛好讓每條邊都 ≥ 0。祕訣是：只要每條邊都滿足 h(v) ≤ h(u) + w(u, v)，重新秤重之後就不會有負的邊；Bellman–Ford 從 q 算出來的 h 一定滿足這個條件。'
        : `${G.length} 條邊重新秤重之後全部 ≥ 0，原本是負的 ${fixed} 也都變成了非負的。現在可以放心地使用 Dijkstra 了。`;
    } else {
      summary = `有 ${badEdges.length} 條邊變成負的（${badEdges.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} 是 ${fmt(hw[e])}`).join('、')}），Dijkstra 還是不能用。可見 h 不能隨便挑；從 q 出發的最短距離，才保證每條邊都 ≥ 0。`;
    }
    snap({ line: 8, msg: summary });

    stage = 4;
    const shift = h[pa] - h[pb];
    const bestPath = paths.reduce((bp, p) => (pw(p, original) < pw(bp, original) ? p : bp), paths[0]);
    snap({
      pair: true, pathEdges: bestPath.edges, line: 11,
      msg: `看看 ${name(pa)} 到 ${name(pb)} 的每一條路（「同一對點之間的每一條路」那張表）：重新秤重之後，每一條都剛好加上了 h(${name(pa)}) − h(${name(pb)}) = ${fmt(h[pa])} − ${par(h[pb])} = ${fmt(shift)}。中間經過的點，h 都一加一減抵消掉了，只剩頭尾。大家一起加上同一個數，誰最短就不會改變：最短的還是 ${bestPath.nodes.map(name).join(' → ')}。`,
    });
    snap({
      pair: true, pathEdges: bestPath.edges, line: 12,
      msg: badEdges.length
        ? `所以不管 h 怎麼選，「誰最短」都不會變；但只有讓每條邊都 ≥ 0 的 h，才能讓 Dijkstra 派上用場。換回「用 Bellman–Ford 算出來的 h」看看吧。`
        : `最後一步：對每個點 a 用 ŵ 跑一次 Dijkstra 得到 d̂，再換回原本的距離：δ(a, b) = d̂(a, b) − h(a) + h(b)。以 ${name(pa)} 到 ${name(pb)} 為例，就是 ${fmt(pw(bestPath, hw))} − ${par(h[pa])} + ${par(h[pb])} = ${fmt(pw(bestPath, original))}。`,
    });
    return F;
  }

  function setupJohnson(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div');
    stage.append(gDiv);
    const [t1, t2] = splitRow(stage, 2);
    V.legend(fig, [['pivot', '輔助點 q'], ['current', '起點'], ['compare', '終點'], ['active', '正在處理'], ['tree', 'q 出發的最短路'], ['good', '非負的邊'], ['bad', '負的邊'], ['path', '最短的那條路']]);
    const drawGraph = V.graph(gDiv, specOf(JO));
    const drawEdges = V.matrix(t1, { corner: '邊', caption: '每條邊重新秤重：ŵ = w + h(起點) − h(終點)' });
    const drawPaths = V.matrix(t2, { corner: '路徑', caption: '同一對點之間的每一條路' });
    const player = new V.Player(fig, (f) => {
      drawGraph(f);
      drawEdges(f);
      drawPaths({ grid: f.grid2, states: f.states2, rowLabels: f.rowLabels2, colLabels: f.colLabels2 });
    });

    const mode = V.el('select');
    [['bf', '用 Bellman–Ford 算出來的 h'], ['custom', '自己設定 h']].forEach(([v, t]) => {
      const o = V.el('option', null, t);
      o.value = v;
      mode.append(o);
    });
    const pair = V.el('select');
    JO_PAIRS.forEach(([a, b], k) => {
      const o = V.el('option', null, `${JO.nodes[a].label} → ${JO.nodes[b].label}`);
      o.value = String(k);
      pair.append(o);
    });
    const inputs = JO.nodes.slice(1).map((x, k) => {
      const inp = V.el('input');
      inp.type = 'number';
      inp.min = '-9';
      inp.max = '9';
      inp.step = '1';
      inp.value = String([1, -2, 0, 3, -1][k]);
      inp.style.width = '3.6rem';
      return inp;
    });
    const readH = () => inputs.map((inp) => {
      const v = parseInt(inp.value, 10);
      return Number.isFinite(v) ? Math.max(-9, Math.min(9, v)) : 0;
    });
    const run = () => {
      const custom = mode.value === 'custom';
      inputs.forEach((inp) => { inp.disabled = !custom; });
      player.load(johnsonFrames(custom ? readH() : null, +pair.value));
    };
    mode.addEventListener('change', run);
    pair.addEventListener('change', run);
    inputs.forEach((inp) => inp.addEventListener('change', () => { mode.value = 'custom'; run(); }));
    player.extra.append(V.field('h 從哪裡來', mode), V.field('比較哪一對', pair));
    inputs.forEach((inp, k) => player.extra.append(V.field(`h(${JO.nodes[k + 1].label})`, inp)));
    run();
  }

  /* ================================================================== */
  V.register('ch23-floyd-warshall', setupFloyd, () => {
    const out = [];
    ['change', 'all', 'k'].forEach((gran) => [false, true].forEach((wrong) => out.push(fwFrames({ gran, wrong }))));
    out.push(fwFrames({ gran: 'change', wrong: true, weights: [4, 5, 1, 2, 3, 6, 2, 1] }));
    out.push(fwFrames({ gran: 'all', wrong: false, weights: [9, 9, 9, 9, 9, 9, -2, 9] }));
    return out;
  });
  V.register('ch23-johnson', setupJohnson, () => {
    const out = [];
    JO_PAIRS.forEach((_, k) => out.push(johnsonFrames(null, k)));
    out.push(johnsonFrames([1, -2, 0, 3, -1], 0));
    out.push(johnsonFrames([0, 0, -3, 0, -2], 2));
    return out;
  });

  V._ch23 = { fwFrames, johnsonFrames, fwResult };
})();
