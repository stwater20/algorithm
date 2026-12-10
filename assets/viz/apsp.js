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
    aria: V.L('一張有五個點、八條有向邊的圖，其中 C → B 的長度是負的', 'A graph with five vertices and eight directed edges; the edge C → B has a negative length', '5 個の頂点と 8 本の有向辺からなるグラフ。C → B の長さは負です'),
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
      snap({ line: 3, msg: V.L('表格第 i 列、第 j 行的數字，是目前知道「從 i 走到 j」最短要多遠。一開始還不准在中途經過任何點，所以只能直接走一條邊：有邊就填邊的長度，沒有邊就是 ∞，自己到自己是 0。', 'The number in row i, column j is the shortest distance we currently know for getting from i to j. At first no path may pass through any vertex along the way, so the only option is a single direct edge: if there is an edge, write its length; if not, write ∞. Every vertex is 0 away from itself.', '表の i 行 j 列の数字は、今わかっている「i から j へ行く最短の距離」です。最初は途中でどの頂点も経由してはいけないので、辺を 1 本だけ直接たどるしかありません。辺があればその長さ、なければ ∞、自分から自分へは 0 を書きます。') });
      for (let k = 0; k < n; k++) {
        const allowed = FW.nodes.slice(0, k + 1).map((x) => x.label).join(V.L('、', ', ', '、'));
        const head = k === 0
          ? V.L(`第 1 回合：現在允許路徑在中途經過 ${name(k)}。${name(k)} 那一列（從 ${name(k)} 出發）和那一行（走到 ${name(k)}）在這一回合都不會變，因為「先到 ${name(k)} 再從 ${name(k)} 出發」對它們沒有幫助。我們要對其他每一格 d[i][j] 問一句：先走到 ${name(k)}、再從 ${name(k)} 走到 j，會不會比較近？`,
            `Round 1: paths may now pass through ${name(k)} along the way. Row ${name(k)} (leaving ${name(k)}) and column ${name(k)} (arriving at ${name(k)}) cannot change this round, because "go to ${name(k)}, then leave from ${name(k)}" does not help them. For every other cell d[i][j] we ask one question: is it shorter to walk to ${name(k)} first and then from ${name(k)} to j?`,
            `第 1 ラウンド：経路が途中で ${name(k)} を経由してもよくなりました。${name(k)} の行（${name(k)} から出発）と ${name(k)} の列（${name(k)} へ到着）は、このラウンドでは変わりません。「${name(k)} へ行ってから ${name(k)} を出る」は、それらの役に立たないからです。ほかの各マス d[i][j] について、「まず ${name(k)} へ行き、${name(k)} から j へ向かうほうが近くならないか？」と問いかけます。`)
          : V.L(`第 ${k + 1} 回合：中途可以經過的點變成 ${allowed}（新加入的是 ${name(k)}）。特別標示出來的 ${name(k)} 列和 ${name(k)} 行就是這一回合的材料：任何新的路，都是「i 到 ${name(k)}」接上「${name(k)} 到 j」拼起來的。`,
            `Round ${k + 1}: the vertices allowed along the way are now ${allowed} (the newcomer is ${name(k)}). The highlighted row ${name(k)} and column ${name(k)} are this round's building blocks: every new path is "i to ${name(k)}" joined to "${name(k)} to j".`,
            `第 ${k + 1} ラウンド：途中で経由してよい頂点は ${allowed} になりました（新しく加わったのは ${name(k)}）。強調された ${name(k)} の行と列が、このラウンドの材料です。新しい経路はどれも「i から ${name(k)}」と「${name(k)} から j」をつなげたものです。`);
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
                  msg: V.L(`${name(i)} 到 ${name(j)}：經過 ${name(k)} 的話是 d[${name(i)}][${name(k)}] + d[${name(k)}][${name(j)}] = ${fmt(a)} + ${par(b)} = ${fmt(cand)}，比目前的 ${fmt(old)} 小，所以改成 ${fmt(cand)}。現在 ${name(i)} 到 ${name(j)} 最短的走法是 ${pathText(pathOf(nxt, i, j))}。`,
                    `${name(i)} to ${name(j)}: going through ${name(k)} costs d[${name(i)}][${name(k)}] + d[${name(k)}][${name(j)}] = ${fmt(a)} + ${par(b)} = ${fmt(cand)}, which is less than the current ${fmt(old)}, so the cell becomes ${fmt(cand)}. The shortest way from ${name(i)} to ${name(j)} is now ${pathText(pathOf(nxt, i, j))}.`,
                    `${name(i)} から ${name(j)}：${name(k)} を経由すると d[${name(i)}][${name(k)}] + d[${name(k)}][${name(j)}] = ${fmt(a)} + ${par(b)} = ${fmt(cand)} で、今の ${fmt(old)} より小さいので ${fmt(cand)} に書き換えます。いま ${name(i)} から ${name(j)} への最短の行き方は ${pathText(pathOf(nxt, i, j))} です。`),
                });
              }
            } else if (opt.gran === 'all') {
              let msg;
              if (a === INF) msg = V.L(`${name(i)} 到 ${name(j)}：目前還不知道怎麼從 ${name(i)} 走到 ${name(k)}（d[${name(i)}][${name(k)}] = ∞），經過 ${name(k)} 行不通，維持 ${fmt(old)}。`,
                `${name(i)} to ${name(j)}: we don't yet know any way from ${name(i)} to ${name(k)} (d[${name(i)}][${name(k)}] = ∞), so going through ${name(k)} is not possible. The cell stays ${fmt(old)}.`,
                `${name(i)} から ${name(j)}：${name(i)} から ${name(k)} への行き方はまだわかりません（d[${name(i)}][${name(k)}] = ∞）。${name(k)} 経由は使えないので、${fmt(old)} のままです。`);
              else if (b === INF) msg = V.L(`${name(i)} 到 ${name(j)}：目前還不知道怎麼從 ${name(k)} 走到 ${name(j)}（d[${name(k)}][${name(j)}] = ∞），經過 ${name(k)} 行不通，維持 ${fmt(old)}。`,
                `${name(i)} to ${name(j)}: we don't yet know any way from ${name(k)} to ${name(j)} (d[${name(k)}][${name(j)}] = ∞), so going through ${name(k)} is not possible. The cell stays ${fmt(old)}.`,
                `${name(i)} から ${name(j)}：${name(k)} から ${name(j)} への行き方はまだわかりません（d[${name(k)}][${name(j)}] = ∞）。${name(k)} 経由は使えないので、${fmt(old)} のままです。`);
              else msg = V.L(`${name(i)} 到 ${name(j)}：經過 ${name(k)} 是 ${fmt(a)} + ${par(b)} = ${fmt(cand)}，沒有比目前的 ${fmt(old)} 小，維持原樣。`,
                `${name(i)} to ${name(j)}: going through ${name(k)} costs ${fmt(a)} + ${par(b)} = ${fmt(cand)}, which is not less than the current ${fmt(old)}, so nothing changes.`,
                `${name(i)} から ${name(j)}：${name(k)} 経由だと ${fmt(a)} + ${par(b)} = ${fmt(cand)} で、今の ${fmt(old)} より小さくないので、そのままにします。`);
              snap({ k, i, j, lit: [[i, k], [k, j]], litState: ['active', 'active'], line: 9, msg });
            }
          }
        }
        if (opt.gran === 'k') {
          const list = changed.map(([i, j, old]) => V.L(`d[${name(i)}][${name(j)}] 從 ${fmt(old)} 變成 ${fmt(d[i][j])}`, `d[${name(i)}][${name(j)}] went from ${fmt(old)} to ${fmt(d[i][j])}`, `d[${name(i)}][${name(j)}] が ${fmt(old)} から ${fmt(d[i][j])} に`)).join(V.L('、', '; ', '、'));
          snap({
            k, cells: changed.map(([i, j]) => [i, j, 'changed']), lit: changed.map(([i, j]) => [i, j]), line: 10,
            msg: changed.length
              ? V.L(`經過 ${name(k)} 之後，有 ${changed.length} 格變小了：${list}。`,
                `Allowing ${name(k)} made ${changed.length} ${changed.length === 1 ? 'cell' : 'cells'} smaller: ${list}.`,
                `${name(k)} を経由できるようになって、${changed.length} マスが小さくなりました：${list}。`)
              : V.L(`經過 ${name(k)} 沒有讓任何一格變小。`, `Going through ${name(k)} did not make any cell smaller.`, `${name(k)} を経由しても、小さくなったマスはありませんでした。`),
          });
        } else if (!changed.length) {
          snap({ k, line: 9, msg: V.L(`這一回合檢查完了，經過 ${name(k)} 沒有讓任何一格變小。不要緊，這只代表 ${name(k)} 暫時幫不上忙。`, `This round is done, and going through ${name(k)} did not make any cell smaller. That's fine: it only means ${name(k)} can't help for now.`, `このラウンドの確認が終わりました。${name(k)} を経由しても、小さくなったマスはありません。心配いりません。${name(k)} が今は役に立たないというだけです。`) });
        }
      }
      const negative = d.some((r, i) => r[i] < 0);
      snap({
        line: 12,
        msg: negative
          ? V.L('五個回合都做完了，可是對角線上出現了負數：某個點繞一圈回到自己，距離竟然變短了。這代表圖裡有負環，表格裡的數字就沒有意義了。', 'All five rounds are done, but a negative number appeared on the diagonal: some vertex can loop back to itself and come out with a shorter distance. That means the graph has a negative cycle, and the numbers in the table no longer mean anything.', '5 ラウンドすべて終わりましたが、対角線に負の数が現れました。ある頂点から一周して自分に戻ると、距離が短くなってしまうのです。これはグラフに負閉路があるということで、表の数字には意味がなくなります。')
          : V.L(`五個回合都做完了！表格裡每一格，都是兩點之間真正的最短距離；對角線全都還是 0，代表圖裡沒有負環。三層迴圈各跑 ${n} 次，總共 ${n}³ = ${n * n * n} 次比較，也就是 Θ(n³)。`,
            `All five rounds are done! Every cell now holds the true shortest distance between two vertices, and the diagonal is still all 0, so the graph has no negative cycle. Each of the three loops runs ${n} times, for ${n}³ = ${n * n * n} comparisons in total, which is Θ(n³).`,
            `5 ラウンドすべて終わりました！表のどのマスも、2 頂点間の本当の最短距離です。対角線はすべて 0 のままなので、グラフに負閉路はありません。3 重ループがそれぞれ ${n} 回まわり、合計 ${n}³ = ${n * n * n} 回の比較、つまり Θ(n³) です。`),
      });
      return F;
    }

    // 錯誤的順序：i、j 在外面，k 在最內層
    const right = fwResult(weights);
    const seen = {};
    snap({ line: 0, msg: V.L('這次故意把 k 放在最內層：先固定一格 (i, j)，再一口氣試遍所有的中繼點 k，試完就換下一格，不再回頭。聽起來好像每一種中繼點都試過了，但我們來看看結果。', 'This time we deliberately put k in the innermost loop: fix one cell (i, j), try every intermediate vertex k in one go, then move on to the next cell and never come back. It sounds as if every intermediate vertex gets tried, but let\'s see what happens.', '今回はわざと k をいちばん内側のループに置きます。まずマス (i, j) を 1 つ決め、中継点 k を一気に全部試し、終わったら次のマスへ進んで二度と戻りません。どの中継点も試したように聞こえますが、結果を見てみましょう。') });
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
              msg: V.L(`處理 ${name(i)} 到 ${name(j)} 這一格：經過 ${name(k)} 是 ${fmt(a)} + ${par(b)} = ${fmt(a + b)}，比 ${fmt(old)} 小，改成 ${fmt(a + b)}。`,
                `Working on the cell ${name(i)} to ${name(j)}: going through ${name(k)} costs ${fmt(a)} + ${par(b)} = ${fmt(a + b)}, less than ${fmt(old)}, so it becomes ${fmt(a + b)}.`,
                `${name(i)} から ${name(j)} のマスを処理中：${name(k)} 経由だと ${fmt(a)} + ${par(b)} = ${fmt(a + b)} で、${fmt(old)} より小さいので ${fmt(a + b)} に書き換えます。`),
            });
          }
        }
      }
    }
    const wrongCells = [];
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (d[i][j] !== right.d[i][j]) wrongCells.push([i, j]);
    if (!wrongCells.length) {
      snap({ line: 0, msg: V.L('這一組邊長剛好沒有算錯，但這只是運氣好。換回預設的邊長，就會看到錯誤的順序漏掉了一條路。', 'With these edge lengths nothing happened to go wrong, but that was just luck. Switch back to the default lengths and you will see the wrong loop order miss a path.', 'この辺の長さでは、たまたま間違いが出ませんでした。でもそれは運がよかっただけです。既定の長さに戻すと、間違った順序が経路を 1 本見落とすのがわかります。') });
      return F;
    }
    const [wi, wj] = wrongCells[0];
    const truePath = pathOf(right.nxt, wi, wj);
    const p = truePath[truePath.length - 2];
    const then = seen[`${wi},${wj}`][wi][p];
    const list = wrongCells.map(([i, j]) => V.L(`d[${name(i)}][${name(j)}] 算成 ${fmt(d[i][j])}，但真正的答案是 ${fmt(right.d[i][j])}`, `d[${name(i)}][${name(j)}] came out as ${fmt(d[i][j])}, but the true answer is ${fmt(right.d[i][j])}`, `d[${name(i)}][${name(j)}] は ${fmt(d[i][j])} になりましたが、本当の答えは ${fmt(right.d[i][j])} です`)).join(V.L('；', '; ', '。'));
    const why = then > right.d[wi][p]
      ? V.L(`問題出在：處理 ${name(wi)} 到 ${name(wj)} 這一格的時候，d[${name(wi)}][${name(p)}] 還是 ${fmt(then)}（${name(wi)} 到 ${name(p)} 的好路要等到後面處理那一格時才會被找到），所以「先到 ${name(p)} 再走 ${name(p)} → ${name(wj)}」這條路被漏掉了；等它被找到的時候，${name(wi)} 到 ${name(wj)} 這一格已經不會再回頭檢查了。`,
        `Here is what went wrong: when the cell ${name(wi)} to ${name(wj)} was handled, d[${name(wi)}][${name(p)}] was still ${fmt(then)} (the good route from ${name(wi)} to ${name(p)} is only found later, when that cell's turn comes). So the path "go to ${name(p)}, then take ${name(p)} → ${name(wj)}" was missed, and by the time it was found, nobody went back to check the cell ${name(wi)} to ${name(wj)}.`,
        `問題はここです。${name(wi)} から ${name(wj)} のマスを処理したとき、d[${name(wi)}][${name(p)}] はまだ ${fmt(then)} でした（${name(wi)} から ${name(p)} へのよい経路は、あとでそのマスを処理するときに初めて見つかります）。そのため「${name(p)} まで行ってから ${name(p)} → ${name(wj)} をたどる」経路が見落とされました。見つかったころには、${name(wi)} から ${name(wj)} のマスはもう見直されません。`)
      : V.L(`問題出在：處理 ${name(wi)} 到 ${name(wj)} 這一格的時候，需要的幾段路都還沒有算好，而這一格之後不會再回頭檢查。`,
        `Here is what went wrong: when the cell ${name(wi)} to ${name(wj)} was handled, the pieces it needed had not been computed yet, and that cell is never checked again afterward.`,
        `問題はここです。${name(wi)} から ${name(wj)} のマスを処理したとき、必要な部分経路がまだ計算されておらず、そのマスはあとで見直されることがありません。`);
    snap({
      cells: wrongCells.map(([i, j]) => [i, j, 'bad']), line: 0,
      msg: V.L(`結果出錯了：${list}（應該走 ${pathText(truePath)}）。${why}把 k 放在最外層，每加入一個新的中繼點，就把所有格子重新檢查一遍，才不會漏掉。`,
        `The result is wrong: ${list} (the path should be ${pathText(truePath)}). ${why} With k in the outermost loop, every cell is checked again each time a new intermediate vertex is added, so nothing slips through.`,
        `結果が間違っています：${list}（正しくは ${pathText(truePath)} をたどります）。${why}k をいちばん外側のループに置けば、新しい中継点が加わるたびにすべてのマスを見直すので、見落としが起きません。`),
    });
    return F;
  }

  function setupFloyd(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const [gDiv, mDiv] = splitRow(stage, 2);
    V.legend(fig, [['pivot', V.L('中繼點 k', 'Intermediate vertex k', '中継点 k')], ['current', V.L('起點 i', 'Start i', '始点 i')], ['compare', V.L('終點 j', 'End j', '終点 j')], ['active', V.L('k 那一列與那一行', 'Row k and column k', 'k の行と列')], ['changed', V.L('剛剛變小的格子', 'Cell that just got smaller', '今小さくなったマス')], ['path', V.L('新的最短路', 'New shortest path', '新しい最短路')], ['bad', V.L('算錯的格子', 'Wrong cell', '間違ったマス')]]);
    let weights = FW_DEFAULT.slice();
    let drawGraph = V.graph(gDiv, specOf(FW, weights));
    const drawTable = V.matrix(mDiv, { corner: V.L('從＼到', 'from \\ to', '発＼着'), caption: V.L('距離表 d：第 i 列第 j 行是從 i 到 j 的距離', 'Distance table d: row i, column j holds the distance from i to j', '距離表 d：i 行 j 列は i から j への距離') });
    const player = new V.Player(fig, (f) => { drawGraph(f); drawTable(f); });
    const gran = V.el('select');
    [['change', V.L('只看有變小的格子', 'Only cells that get smaller', '小さくなったマスだけ')], ['all', V.L('每一格都看', 'Every cell', 'すべてのマス')], ['k', V.L('一次看一整個回合', 'One whole round at a time', '1 ラウンドずつまとめて')]].forEach(([v, t]) => {
      const o = V.el('option', null, t);
      o.value = v;
      gran.append(o);
    });
    const order = V.el('select');
    [['right', V.L('正確：k 在最外層', 'Correct: k outermost', '正しい：k がいちばん外側')], ['wrong', V.L('錯誤：k 在最內層', 'Wrong: k innermost', '間違い：k がいちばん内側')]].forEach(([v, t]) => {
      const o = V.el('option', null, t);
      o.value = v;
      order.append(o);
    });
    const run = () => player.load(fwFrames({ gran: gran.value, wrong: order.value === 'wrong', weights }));
    gran.addEventListener('change', run);
    order.addEventListener('change', run);
    player.extra.append(
      V.field(V.L('每一步看', 'Each step shows', '1 ステップで見るもの'), gran),
      V.field(V.L('迴圈順序', 'Loop order', 'ループの順序'), order),
      V.button(V.L('隨機換一組邊長', 'Random edge lengths', '辺の長さをランダムに'), () => {
        // C → B 可以是負的（−2 到 3），其他邊是 1 到 9；這樣任何環的總長度都還是正的，不會出現負環
        weights = FW.edges.map(([u, v]) => (u === 2 && v === 1 ? V.rand(-2, 3) : V.rand(1, 9)));
        drawGraph = V.graph(gDiv, specOf(FW, weights));
        run();
      }),
      V.button(V.L('恢復預設', 'Reset to default', '既定に戻す'), () => {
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
    aria: V.L('五個點的有向圖，加上一個輔助點 q，q 連到每一個點', 'A directed graph with five vertices plus a helper vertex q that has an edge to every vertex', '5 個の頂点からなる有向グラフに、すべての頂点へ辺を張った補助の頂点 q を加えたもの'),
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
        colLabels: ['w', V.L('h(起點)', 'h(start)', 'h(始点)'), V.L('h(終點)', 'h(end)', 'h(終点)'), 'ŵ'],
        grid2, states2,
        rowLabels2: paths.map((p) => p.nodes.map(name).join('→')),
        colLabels2: [V.L('原本的長度', 'Original length', '元の長さ'), V.L('重新秤重後', 'After reweighting', '付け替え後'), V.L('相差', 'Difference', '差')],
      });
    };

    const negatives = G.filter((e) => original[e] < 0);
    snap({
      line: 1,
      msg: V.L(`這張圖有 ${negatives.length} 條負的邊（${negatives.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} 是 ${fmt(original[e])}`).join('、')}），所以不能直接對每個點跑 Dijkstra。Johnson 的想法是：先幫每條邊「重新秤重」，讓它們都變成非負的，同時又不改變誰是最短路徑。`,
        `This graph has ${negatives.length} negative ${negatives.length === 1 ? 'edge' : 'edges'} (${negatives.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} is ${fmt(original[e])}`).join(', ')}), so we can't simply run Dijkstra from every vertex. Johnson's idea: first "reweight" every edge so that all of them become non-negative, without changing which paths are the shortest.`,
        `このグラフには負の辺が ${negatives.length} 本あります（${negatives.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} は ${fmt(original[e])}`).join('、')}）。そのため、各頂点からそのまま Dijkstra を走らせることはできません。Johnson のアイデアは、まずすべての辺の「重みを付け替えて」非負にし、しかもどの経路が最短かは変えない、というものです。`),
    });

    if (!customH) {
      stage = 1;
      snap({ line: 3, msg: V.L('第一步：加一個新的點 q，從 q 到每一個點都連一條長度 0 的邊。q 只是暫時的幫手，用完就會拿掉；因為 q 只有往外的邊，加上它不會替原本的圖製造任何新的路。', 'Step one: add a new vertex q, with an edge of length 0 from q to every vertex. q is only a temporary helper and will be removed afterward. Since q has only outgoing edges, adding it creates no new paths in the original graph.', '最初のステップ：新しい頂点 q を加え、q からすべての頂点へ長さ 0 の辺を張ります。q は一時的なお手伝いで、使い終わったら取り除きます。q には出ていく辺しかないので、加えても元のグラフに新しい経路は生まれません。') });
      stage = 2;
      for (let v = 1; v < n; v++) {
        const chain = [v], es = [];
        for (let x = v; pi[x] >= 0; x = pi[x]) { chain.push(pi[x]); es.push(piEdge[x]); }
        chain.reverse();
        es.reverse();
        let msg;
        if (chain.length === 2) {
          msg = V.L(`h(${name(v)}) = ${fmt(h[v])}：從 q 直接走到 ${name(v)} 就是最短的了。`,
            `h(${name(v)}) = ${fmt(h[v])}: going straight from q to ${name(v)} is already the shortest way.`,
            `h(${name(v)}) = ${fmt(h[v])}：q から ${name(v)} へ直接行くのが、すでに最短です。`);
        } else {
          const sum = es.map((e) => par(JO.edges[e][2])).join(' + ');
          msg = V.L(`h(${name(v)}) = ${fmt(h[v])}：從 q 出發最短的走法是 ${chain.map(name).join(' → ')}，長度 ${sum} = ${fmt(h[v])}，比直接走 q → ${name(v)} 的 0 還短。`,
            `h(${name(v)}) = ${fmt(h[v])}: the shortest way from q is ${chain.map(name).join(' → ')}, with length ${sum} = ${fmt(h[v])}, which beats the 0 of going straight along q → ${name(v)}.`,
            `h(${name(v)}) = ${fmt(h[v])}：q からの最短の行き方は ${chain.map(name).join(' → ')} で、長さは ${sum} = ${fmt(h[v])}。q → ${name(v)} を直接たどる 0 より短くなります。`);
        }
        if (v === 1) msg = V.L(`用 Bellman–Ford 從 q 出發，算出到每個點的最短距離，記作 h。${msg}因為 q 到每個點都有一條長度 0 的邊，h 一定不會大於 0。`,
          `Run Bellman–Ford from q to get the shortest distance to every vertex, and call it h. ${msg} Because q has an edge of length 0 to every vertex, h can never be greater than 0.`,
          `q から Bellman–Ford を走らせて、各頂点までの最短距離を求め、h と呼びます。${msg}q からどの頂点へも長さ 0 の辺があるので、h が 0 より大きくなることはありません。`);
        snap({ v, treeEdges: es, line: 4, msg });
      }
    } else {
      stage = 2;
      snap({ line: 4, msg: V.L(`這次不跑 Bellman–Ford，直接用你設定的 h：${JO.nodes.slice(1).map((x, k) => `h(${x.label}) = ${fmt(h[k + 1])}`).join('、')}。我們來看看這組 h 好不好用。`,
        `This time we skip Bellman–Ford and use the h you set: ${JO.nodes.slice(1).map((x, k) => `h(${x.label}) = ${fmt(h[k + 1])}`).join(', ')}. Let's see whether this h does the job.`,
        `今回は Bellman–Ford を使わず、あなたが決めた h をそのまま使います：${JO.nodes.slice(1).map((x, k) => `h(${x.label}) = ${fmt(h[k + 1])}`).join('、')}。この h がうまく働くか見てみましょう。`) });
    }

    stage = 3;
    let explained = false;
    G.forEach((e, idx) => {
      const [u, v, w] = JO.edges[e];
      doneEdges = idx + 1;
      let msg = V.L(`${name(u)} → ${name(v)}：ŵ = w + h(${name(u)}) − h(${name(v)}) = ${fmt(w)} + ${par(h[u])} − ${par(h[v])} = ${fmt(hw[e])}。`,
        `${name(u)} → ${name(v)}: ŵ = w + h(${name(u)}) − h(${name(v)}) = ${fmt(w)} + ${par(h[u])} − ${par(h[v])} = ${fmt(hw[e])}.`,
        `${name(u)} → ${name(v)}：ŵ = w + h(${name(u)}) − h(${name(v)}) = ${fmt(w)} + ${par(h[u])} − ${par(h[v])} = ${fmt(hw[e])}。`);
      if (hw[e] < 0) msg += V.L('變成負的了！這組 h 沒辦法讓這條邊變成非負。', ' It turned negative! This h cannot make this edge non-negative.', '負になってしまいました！この h では、この辺を非負にできません。');
      else if (!customH && !explained) {
        msg += V.L(`一定不會是負的，因為 h(${name(v)}) ≤ h(${name(u)}) + w（先從 q 走到 ${name(u)}、再走這條邊，本來就是到 ${name(v)} 的一條候選路線），移項就是 ŵ ≥ 0。`,
          ` It can never be negative, because h(${name(v)}) ≤ h(${name(u)}) + w (walking from q to ${name(u)} and then taking this edge is one possible route to ${name(v)}). Move the terms around and you get ŵ ≥ 0.`,
          `これは決して負になりません。h(${name(v)}) ≤ h(${name(u)}) + w だからです（q から ${name(u)} へ行き、この辺をたどるのは、${name(v)} へ行く候補の 1 つです）。移項すると ŵ ≥ 0 になります。`);
        explained = true;
      } else if (!customH && hw[e] === 0) msg += V.L(`剛好是 0：這條邊正好躺在 q 到 ${name(v)} 的最短路徑上。`, ` Exactly 0: this edge lies right on the shortest path from q to ${name(v)}.`, `ちょうど 0 です。この辺は q から ${name(v)} への最短路のちょうど上にあります。`);
      snap({ e, line: 7, msg });
    });
    const badEdges = G.filter((e) => hw[e] < 0);
    let summary;
    if (!badEdges.length) {
      const fixed = negatives.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])}`).join(V.L('、', ' and ', '、'));
      summary = customH
        ? V.L('這組 h 也剛好讓每條邊都 ≥ 0。祕訣是：只要每條邊都滿足 h(v) ≤ h(u) + w(u, v)，重新秤重之後就不會有負的邊；Bellman–Ford 從 q 算出來的 h 一定滿足這個條件。', 'This h also happens to make every edge ≥ 0. The secret: as long as every edge satisfies h(v) ≤ h(u) + w(u, v), no edge is negative after reweighting, and the h that Bellman–Ford computes from q always satisfies this condition.', 'この h でも、たまたますべての辺が ≥ 0 になりました。秘訣は、すべての辺が h(v) ≤ h(u) + w(u, v) を満たしていれば、付け替えたあとに負の辺は残らない、ということです。q から Bellman–Ford で求めた h は、必ずこの条件を満たします。')
        : V.L(`${G.length} 條邊重新秤重之後全部 ≥ 0，原本是負的 ${fixed} 也都變成了非負的。現在可以放心地使用 Dijkstra 了。`,
          `After reweighting, all ${G.length} edges are ≥ 0, and ${fixed}, which used to be negative, ${negatives.length === 1 ? 'is' : 'are'} now non-negative too. Now Dijkstra is safe to use.`,
          `重みを付け替えると ${G.length} 本の辺がすべて ≥ 0 になり、もともと負だった ${fixed} も非負になりました。これで安心して Dijkstra を使えます。`);
    } else {
      summary = V.L(`有 ${badEdges.length} 條邊變成負的（${badEdges.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} 是 ${fmt(hw[e])}`).join('、')}），Dijkstra 還是不能用。可見 h 不能隨便挑；從 q 出發的最短距離，才保證每條邊都 ≥ 0。`,
        `${badEdges.length} ${badEdges.length === 1 ? 'edge is' : 'edges are'} negative (${badEdges.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} is ${fmt(hw[e])}`).join(', ')}), so Dijkstra still can't be used. In other words, h can't be picked at random: only the shortest distances from q guarantee that every edge is ≥ 0.`,
        `負になった辺が ${badEdges.length} 本あります（${badEdges.map((e) => `${name(JO.edges[e][0])} → ${name(JO.edges[e][1])} は ${fmt(hw[e])}`).join('、')}）。これでは Dijkstra はまだ使えません。h は適当に選んではいけないのです。q からの最短距離を使ってはじめて、すべての辺が ≥ 0 になると保証されます。`);
    }
    snap({ line: 8, msg: summary });

    stage = 4;
    const shift = h[pa] - h[pb];
    const bestPath = paths.reduce((bp, p) => (pw(p, original) < pw(bp, original) ? p : bp), paths[0]);
    snap({
      pair: true, pathEdges: bestPath.edges, line: 11,
      msg: V.L(`看看 ${name(pa)} 到 ${name(pb)} 的每一條路（「同一對點之間的每一條路」那張表）：重新秤重之後，每一條都剛好加上了 h(${name(pa)}) − h(${name(pb)}) = ${fmt(h[pa])} − ${par(h[pb])} = ${fmt(shift)}。中間經過的點，h 都一加一減抵消掉了，只剩頭尾。大家一起加上同一個數，誰最短就不會改變：最短的還是 ${bestPath.nodes.map(name).join(' → ')}。`,
        `Look at every path from ${name(pa)} to ${name(pb)} (the table "Every path between the same pair"): after reweighting, each one grew by exactly h(${name(pa)}) − h(${name(pb)}) = ${fmt(h[pa])} − ${par(h[pb])} = ${fmt(shift)}. For every vertex in the middle, its h is added once and subtracted once, so only the two ends remain. When everyone gets the same number added, the shortest one stays the shortest: it is still ${bestPath.nodes.map(name).join(' → ')}.`,
        `${name(pa)} から ${name(pb)} へのすべての経路を見てみましょう（「同じ 2 頂点を結ぶすべての経路」の表）。重みを付け替えると、どの経路もちょうど h(${name(pa)}) − h(${name(pb)}) = ${fmt(h[pa])} − ${par(h[pb])} = ${fmt(shift)} だけ増えています。途中の頂点の h は足されて引かれて打ち消し合い、両端だけが残るのです。みんなに同じ数が足されるので、どれが最短かは変わりません。最短はやはり ${bestPath.nodes.map(name).join(' → ')} です。`),
    });
    snap({
      pair: true, pathEdges: bestPath.edges, line: 12,
      msg: badEdges.length
        ? V.L(`所以不管 h 怎麼選，「誰最短」都不會變；但只有讓每條邊都 ≥ 0 的 h，才能讓 Dijkstra 派上用場。換回「用 Bellman–Ford 算出來的 h」看看吧。`,
          `So whatever h you pick, which path is shortest never changes. But only an h that makes every edge ≥ 0 lets Dijkstra do its job. Try switching back to "h computed by Bellman–Ford".`,
          `つまり h をどう選んでも「どれが最短か」は変わりません。けれども、すべての辺を ≥ 0 にする h でなければ、Dijkstra は使えません。「Bellman–Ford で求めた h」に戻して見てみましょう。`)
        : V.L(`最後一步：對每個點 a 用 ŵ 跑一次 Dijkstra 得到 d̂，再換回原本的距離：δ(a, b) = d̂(a, b) − h(a) + h(b)。以 ${name(pa)} 到 ${name(pb)} 為例，就是 ${fmt(pw(bestPath, hw))} − ${par(h[pa])} + ${par(h[pb])} = ${fmt(pw(bestPath, original))}。`,
          `Last step: from every vertex a, run Dijkstra with ŵ to get d̂, then convert back to the original distances: δ(a, b) = d̂(a, b) − h(a) + h(b). For ${name(pa)} to ${name(pb)}, that is ${fmt(pw(bestPath, hw))} − ${par(h[pa])} + ${par(h[pb])} = ${fmt(pw(bestPath, original))}.`,
          `最後のステップ：各頂点 a から ŵ で Dijkstra を走らせて d̂ を求め、元の距離に戻します：δ(a, b) = d̂(a, b) − h(a) + h(b)。${name(pa)} から ${name(pb)} の例なら ${fmt(pw(bestPath, hw))} − ${par(h[pa])} + ${par(h[pb])} = ${fmt(pw(bestPath, original))} です。`),
    });
    return F;
  }

  function setupJohnson(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div');
    stage.append(gDiv);
    const [t1, t2] = splitRow(stage, 2);
    V.legend(fig, [['pivot', V.L('輔助點 q', 'Helper vertex q', '補助の頂点 q')], ['current', V.L('起點', 'Start', '始点')], ['compare', V.L('終點', 'End', '終点')], ['active', V.L('正在處理', 'Being processed', '処理中')], ['tree', V.L('q 出發的最短路', 'Shortest paths from q', 'q からの最短路')], ['good', V.L('非負的邊', 'Non-negative edge', '非負の辺')], ['bad', V.L('負的邊', 'Negative edge', '負の辺')], ['path', V.L('最短的那條路', 'The shortest path', '最短の経路')]]);
    const drawGraph = V.graph(gDiv, specOf(JO));
    const drawEdges = V.matrix(t1, { corner: V.L('邊', 'Edge', '辺'), caption: V.L('每條邊重新秤重：ŵ = w + h(起點) − h(終點)', 'Reweighting each edge: ŵ = w + h(start) − h(end)', '各辺の重みの付け替え：ŵ = w + h(始点) − h(終点)') });
    const drawPaths = V.matrix(t2, { corner: V.L('路徑', 'Path', '経路'), caption: V.L('同一對點之間的每一條路', 'Every path between the same pair', '同じ 2 頂点を結ぶすべての経路') });
    const player = new V.Player(fig, (f) => {
      drawGraph(f);
      drawEdges(f);
      drawPaths({ grid: f.grid2, states: f.states2, rowLabels: f.rowLabels2, colLabels: f.colLabels2 });
    });

    const mode = V.el('select');
    [['bf', V.L('用 Bellman–Ford 算出來的 h', 'h computed by Bellman–Ford', 'Bellman–Ford で求めた h')], ['custom', V.L('自己設定 h', 'Set h yourself', 'h を自分で決める')]].forEach(([v, t]) => {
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
    player.extra.append(V.field(V.L('h 從哪裡來', 'Where h comes from', 'h の出どころ'), mode), V.field(V.L('比較哪一對', 'Pair to compare', '比べる 2 頂点'), pair));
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
