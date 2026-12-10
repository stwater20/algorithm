/*
 * 第 34 章 NP 完備性的互動圖解
 *   ch34-verify       憑證驗證遊樂場：自己挑一組點，看驗證者怎麼在多項式時間內檢查
 *                     （頂點覆蓋、團、獨立集三種問題）
 *   ch34-sat-clique   3-CNF-SAT → 團（clique）的歸約：把一個公式一步一步變成一張圖
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const NAMES = 'ABCDEFGHIJKL';
  const vtx = (n) => `${n} ${n === 1 ? 'vertex' : 'vertices'}`;   // 英文的單複數

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                        */
  /* ------------------------------------------------------------------ */
  /** 可以重現的亂數（selftest 用固定種子，畫面上用 Math.random）。 */
  function seeded(seed) {
    let s = seed >>> 0;
    return () => {
      s = (s + 0x6d2b79f5) >>> 0;
      let t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /** 隨機的小圖：每一對點以機率 p 相連，並確保沒有孤立的點。 */
  function randomGraph(n, rnd, p = 0.38) {
    const edges = [];
    const has = new Set();
    const add = (u, v) => {
      const a = Math.min(u, v), b = Math.max(u, v), key = a * 16 + b;
      if (a === b || has.has(key)) return;
      has.add(key);
      edges.push([a, b]);
    };
    for (let u = 0; u < n; u++) for (let v = u + 1; v < n; v++) if (rnd() < p) add(u, v);
    for (let u = 0; u < n; u++) {
      if (!edges.some(([a, b]) => a === u || b === u)) {
        let v = Math.floor(rnd() * (n - 1));
        if (v >= u) v++;
        add(u, v);
      }
    }
    edges.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
    return { n, edges, names: NAMES.slice(0, n).split('') };
  }

  const adjacency = (g) => {
    const adj = Array.from({ length: g.n }, () => Array(g.n).fill(false));
    g.edges.forEach(([u, v]) => { adj[u][v] = adj[v][u] = true; });
    return adj;
  };

  const bits = (mask, n) => { const out = []; for (let v = 0; v < n; v++) if (mask & (1 << v)) out.push(v); return out; };

  /** 暴力找最佳答案：頂點覆蓋找最小，團與獨立集找最大。回傳點的陣列。 */
  function bestSet(g, mode) {
    const adj = adjacency(g);
    let best = null;
    for (let mask = 0; mask < 1 << g.n; mask++) {
      const S = bits(mask, g.n);
      if (!satisfies(g, adj, S, mode)) continue;
      if (!best || (mode === 'cover' ? S.length < best.length : S.length > best.length)) best = S;
    }
    return best || [];
  }

  function satisfies(g, adj, S, mode) {
    const inS = new Set(S);
    if (mode === 'cover') return g.edges.every(([u, v]) => inS.has(u) || inS.has(v));
    for (let i = 0; i < S.length; i++) {
      for (let j = i + 1; j < S.length; j++) {
        if (mode === 'clique' && !adj[S[i]][S[j]]) return false;
        if (mode === 'independent' && adj[S[i]][S[j]]) return false;
      }
    }
    return true;
  }

  /** 把點排在一個圓上。 */
  function circleSpec(g, W, H, label) {
    const cx = W / 2, cy = H / 2 + 4, R = Math.min(W, H) / 2 - 34;
    const nodes = g.names.map((name, k) => {
      const a = -Math.PI / 2 + (2 * Math.PI * k) / g.n;
      return { id: k, x: Math.round(cx + R * Math.cos(a)), y: Math.round(cy + R * Math.sin(a)), label: name };
    });
    return { width: W, height: H, nodes, label };
  }

  /* ------------------------------------------------------------------ */
  /* 1. 憑證驗證遊樂場                                                   */
  /* ------------------------------------------------------------------ */
  const MODES = {
    cover: {
      name: V.L('頂點覆蓋（vertex cover）', 'Vertex cover', '頂点被覆（vertex cover）'),
    },
    clique: {
      name: V.L('團（clique）', 'Clique', 'クリーク（clique）'),
    },
    independent: {
      name: V.L('獨立集（independent set）', 'Independent set', '独立集合（independent set）'),
    },
  };

  /**
   * 驗證的每一步。g：圖；S：憑證（點的陣列）；k：門檻；mode：cover / clique / independent。
   * 邊的編號：0..m−1 是真正的邊；m 之後是「不相鄰的點對」，只在需要說明「這裡沒有邊」時才畫成虛線。
   */
  function verifyFrames(g, S, k, mode, note = '') {
    const F = [];
    const n = g.n, m = g.edges.length;
    const adj = adjacency(g);
    const nm = (v) => g.names[v];
    S = S.slice().sort((a, b) => a - b);
    const inS = new Set(S);
    const ghosts = nonEdges(g);
    const ghostIndex = (u, v) => m + ghosts.findIndex(([a, b]) => a === Math.min(u, v) && b === Math.max(u, v));
    const edgeIndex = (u, v) => g.edges.findIndex(([a, b]) => a === Math.min(u, v) && b === Math.max(u, v));
    const setText = S.length ? `{${S.map(nm).join(', ')}}` : V.L('空集合 ∅', 'the empty set ∅', '空集合 ∅');
    const checked = {};
    const snap = (o) => {
      const node = {};
      S.forEach((v) => { node[v] = 'pivot'; });
      Object.assign(node, o.node || {});
      F.push({ node, edge: { ...checked, ...(o.edge || {}) }, line: o.line, msg: o.msg });
    };
    const question = mode === 'cover'
      ? V.L(`「能不能只用不超過 k = ${k} 個點，就蓋住每一條邊？」（一條邊被蓋住，意思是它至少有一個端點被選中）`,
        `"Can every edge be covered using at most k = ${k} vertices?" (An edge counts as covered when at least one of its endpoints is chosen)`,
        `「k = ${k} 個以下の頂点で、すべての辺を覆えるか？」（辺が覆われるとは、両端の少なくとも一方が選ばれていることです）`)
      : mode === 'clique'
        ? V.L(`「圖裡有沒有至少 k = ${k} 個點，兩兩之間都有邊相連？」這樣的一群點叫做團（clique）`,
          `"Are there at least k = ${k} vertices where every two are joined by an edge?" A group like that is called a clique`,
          `「どの 2 つの間にも辺がある頂点が、k = ${k} 個以上あるか？」このような頂点の集まりをクリーク（clique）と呼びます`)
        : V.L(`「圖裡有沒有至少 k = ${k} 個點，兩兩之間都沒有邊？」這樣的一群點叫做獨立集（independent set）`,
          `"Are there at least k = ${k} vertices with no edge between any two of them?" A group like that is called an independent set`,
          `「どの 2 つの間にも辺がない頂点が、k = ${k} 個以上あるか？」このような頂点の集まりを独立集合（independent set）と呼びます`);
    snap({
      line: 2,
      msg: V.L(`${note}這張圖有 ${n} 個點、${m} 條邊。紫色的點是你選的集合 S = ${setText}，共 ${S.length} 個點。問題是：${question}。S 就是一份「憑證」，驗證者只要檢查它，不必自己去找答案。`,
        `${note}This graph has ${vtx(n)} and ${m} edges. The purple vertices are the set you chose, S = ${setText}, with ${vtx(S.length)} in all. The question is: ${question}. S is a "certificate": the verifier only has to check it, not go looking for an answer on its own.`,
        `${note}このグラフには ${n} 個の頂点と ${m} 本の辺があります。紫の頂点が、あなたが選んだ集合 S = ${setText}（${S.length} 個）です。問題はこうです：${question}。S は「証拠（certificate）」です。検証者はそれを確かめるだけでよく、自分で答えを探す必要はありません。`),
    });

    // 第一關：大小
    const tooBig = mode === 'cover' ? S.length > k : S.length < k;
    if (tooBig) {
      snap({
        line: mode === 'cover' ? 5 : 11,
        msg: mode === 'cover'
          ? V.L(`先看大小：S 有 ${S.length} 個點，超過了 k = ${k}。太大的集合不符合題目的要求，驗證者直接回答「否」。試著拿掉一些點，或是把 k 調大一點。`,
            `First, the size: S has ${vtx(S.length)}, which is more than k = ${k}. A set that big doesn't meet the requirement, so the verifier answers "no" right away. Try removing a few vertices, or raise k a little.`,
            `まずは大きさから。S には ${S.length} 個の頂点があり、k = ${k} を超えています。大きすぎる集合は条件を満たさないので、検証者はすぐに「いいえ」と答えます。頂点をいくつか外すか、k を少し大きくしてみましょう。`)
          : V.L(`先看大小：S 只有 ${S.length} 個點，比 k = ${k} 少，不夠大，驗證者直接回答「否」。試著多選幾個點，或是把 k 調小一點。`,
            `First, the size: S has only ${vtx(S.length)}, fewer than k = ${k}. That isn't big enough, so the verifier answers "no" right away. Try choosing a few more vertices, or lower k a little.`,
            `まずは大きさから。S には ${S.length} 個の頂点しかなく、k = ${k} より少ないので足りません。検証者はすぐに「いいえ」と答えます。頂点をもう少し選ぶか、k を少し小さくしてみましょう。`),
      });
      return F;
    }
    snap({
      line: mode === 'cover' ? 4 : 10,
      msg: mode === 'cover'
        ? V.L(`先看大小：S 有 ${S.length} 個點，沒有超過 k = ${k}，通過第一關。接下來把 ${m} 條邊一條一條拿出來檢查。`,
          `First, the size: S has ${vtx(S.length)}, no more than k = ${k}, so it passes the first check. Next we take the ${m} edges one at a time and check each of them.`,
          `まずは大きさから。S には ${S.length} 個の頂点があり、k = ${k} を超えていないので、最初のチェックは合格です。次に、${m} 本の辺を一本ずつ取り出して確かめます。`)
        : V.L(`先看大小：S 有 ${S.length} 個點，至少有 k = ${k} 個，通過第一關。接下來把 S 裡的 ${(S.length * (S.length - 1)) / 2} 對點一對一對拿出來檢查。`,
          `First, the size: S has ${vtx(S.length)}, at least k = ${k}, so it passes the first check. Next we go through the pairs of vertices in S (${(S.length * (S.length - 1)) / 2} in all) one pair at a time.`,
          `まずは大きさから。S には ${S.length} 個の頂点があり、k = ${k} 個以上あるので、最初のチェックは合格です。次に、S の中の頂点の組 ${(S.length * (S.length - 1)) / 2} 組を、一組ずつ確かめます。`),
    });

    if (mode === 'cover') {
      const bad = g.edges.filter(([u, v]) => !inS.has(u) && !inS.has(v));
      for (let i = 0; i < m; i++) {
        const [u, v] = g.edges[i];
        if (inS.has(u) || inS.has(v)) {
          const both = inS.has(u) && inS.has(v), one = inS.has(u) ? nm(u) : nm(v);
          const who = both ? `${nm(u)} 和 ${nm(v)} 都` : `${one} `;
          snap({
            line: 7,
            edge: { [i]: 'compare' },
            msg: V.L(`第 ${i + 1} 條邊 ${nm(u)}–${nm(v)}：${who}在 S 裡，這條邊被蓋住了。`,
              `Edge ${i + 1}, ${nm(u)}–${nm(v)}: ${both ? `both ${nm(u)} and ${nm(v)} are` : `${one} is`} in S, so this edge is covered.`,
              `${i + 1} 本目の辺 ${nm(u)}–${nm(v)}：${both ? `${nm(u)} と ${nm(v)} の両方が` : `${one} が`} S に入っているので、この辺は覆われています。`),
          });
          checked[i] = 'good';
        } else {
          snap({ line: 8, edge: { [i]: 'bad' }, node: { [u]: 'compare', [v]: 'compare' }, msg: V.L(`第 ${i + 1} 條邊 ${nm(u)}–${nm(v)}：${nm(u)} 和 ${nm(v)} 都不在 S 裡，這條邊沒有被蓋住。只要漏掉一條邊，S 就不是頂點覆蓋，驗證者回答「否」。`,
            `Edge ${i + 1}, ${nm(u)}–${nm(v)}: neither ${nm(u)} nor ${nm(v)} is in S, so this edge is not covered. Missing even one edge means S is not a vertex cover, and the verifier answers "no".`,
            `${i + 1} 本目の辺 ${nm(u)}–${nm(v)}：${nm(u)} も ${nm(v)} も S に入っていないので、この辺は覆われていません。一本でも取りこぼすと S は頂点被覆ではなくなるので、検証者は「いいえ」と答えます。`) });
          const all = {};
          bad.forEach(([a, b]) => { all[edgeIndex(a, b)] = 'bad'; });
          snap({
            line: 8,
            edge: all,
            msg: bad.length === 1
              ? V.L(`回頭看一下，整張圖只有這一條邊 ${nm(u)}–${nm(v)} 沒被蓋住。把 ${nm(u)} 或 ${nm(v)} 加進 S（點一下圖上的點），再驗證一次看看吧。`,
                `Looking back over the whole graph, ${nm(u)}–${nm(v)} is the only edge left uncovered. Add ${nm(u)} or ${nm(v)} to S (click it in the graph) and run the check again.`,
                `グラフ全体を見直すと、覆われていない辺はこの ${nm(u)}–${nm(v)} だけです。${nm(u)} か ${nm(v)} を S に加えて（図の頂点をクリック）、もう一度検証してみましょう。`)
              : V.L(`回頭看一下，這張圖一共有 ${bad.length} 條邊沒被蓋住（紅色）：${bad.map(([a, b]) => `${nm(a)}–${nm(b)}`).join('、')}。替每一條補上一個端點，再驗證一次看看吧。`,
                `Looking back, ${bad.length} edges in this graph are not covered (in red): ${bad.map(([a, b]) => `${nm(a)}–${nm(b)}`).join(', ')}. Add one endpoint of each to S and run the check again.`,
                `見直すと、このグラフには覆われていない辺が ${bad.length} 本あります（赤）：${bad.map(([a, b]) => `${nm(a)}–${nm(b)}`).join('、')}。それぞれの端点を一つずつ S に補って、もう一度検証してみましょう。`),
          });
          return F;
        }
      }
      snap({
        line: 9,
        msg: V.L(`${m} 條邊全部檢查完，每一條都至少有一個端點在 S 裡，而且 S 只有 ${S.length} 個點，沒有超過 k = ${k}。驗證者回答「是」！整個檢查只看了 ${m} 條邊，花的時間和圖的大小成正比，這就是「可以在多項式時間內驗證」。`,
          `All ${m} edges have been checked, and each one has at least one endpoint in S. S has only ${vtx(S.length)}, no more than k = ${k}. The verifier answers "yes"! The whole check looked at just ${m} edges, so its time grows in step with the size of the graph. That is what "verifiable in polynomial time" means.`,
          `${m} 本の辺をすべて確かめました。どの辺も少なくとも一方の端点が S に入っていて、S の頂点は ${S.length} 個だけで、k = ${k} を超えていません。検証者の答えは「はい」です！見たのは ${m} 本の辺だけで、かかる時間はグラフの大きさに比例します。これが「多項式時間で検証できる」ということです。`),
      });
      return F;
    }

    // 團與獨立集：檢查每一對點
    const wantEdge = mode === 'clique';
    let count = 0;
    for (let i = 0; i < S.length; i++) {
      for (let j = i + 1; j < S.length; j++) {
        const u = S[i], v = S[j];
        count++;
        const linked = adj[u][v];
        if (linked === wantEdge) {
          if (linked) {
            const e = edgeIndex(u, v);
            snap({ line: 14, edge: { [e]: 'compare' }, node: { [u]: 'compare', [v]: 'compare' }, msg: V.L(`第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間有邊，這一對沒有問題。`, `Pair ${count}: there is an edge between ${nm(u)} and ${nm(v)}, so this pair is fine.`, `${count} 組目：${nm(u)} と ${nm(v)} の間には辺があるので、この組は問題ありません。`) });
            checked[e] = 'good';
          } else {
            snap({ line: 14, node: { [u]: 'compare', [v]: 'compare' }, msg: V.L(`第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間沒有邊，這一對沒有問題。`, `Pair ${count}: there is no edge between ${nm(u)} and ${nm(v)}, so this pair is fine.`, `${count} 組目：${nm(u)} と ${nm(v)} の間には辺がないので、この組は問題ありません。`) });
          }
        } else {
          const e = linked ? edgeIndex(u, v) : ghostIndex(u, v);
          snap({
            line: 15,
            edge: { [e]: 'bad' },
            node: { [u]: 'compare', [v]: 'compare' },
            msg: wantEdge
              ? V.L(`第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間沒有邊（紅色虛線表示「這裡少了一條邊」），所以 S 不是一個團，驗證者回答「否」。`,
                `Pair ${count}: there is no edge between ${nm(u)} and ${nm(v)} (the red dashed line means "an edge is missing here"), so S is not a clique. The verifier answers "no".`,
                `${count} 組目：${nm(u)} と ${nm(v)} の間には辺がありません（赤い点線は「ここに辺が足りない」という意味です）。なので S はクリークではなく、検証者は「いいえ」と答えます。`)
              : V.L(`第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間有一條邊，它們不能同時待在獨立集裡，驗證者回答「否」。`,
                `Pair ${count}: there is an edge between ${nm(u)} and ${nm(v)}, so they can't both be in an independent set. The verifier answers "no".`,
                `${count} 組目：${nm(u)} と ${nm(v)} の間には辺があるので、両方を独立集合に入れることはできません。検証者は「いいえ」と答えます。`),
          });
          const wrong = [];
          for (let a = 0; a < S.length; a++) for (let b = a + 1; b < S.length; b++) if (adj[S[a]][S[b]] !== wantEdge) wrong.push([S[a], S[b]]);
          if (wrong.length > 1) {
            const all = {};
            wrong.forEach(([a, b]) => { all[adj[a][b] ? edgeIndex(a, b) : ghostIndex(a, b)] = 'bad'; });
            snap({
              line: 15,
              edge: all,
              msg: V.L(`回頭看一下，S 裡一共有 ${wrong.length} 對點不符合要求：${wrong.map(([a, b]) => `${nm(a)}–${nm(b)}`).join('、')}。換掉其中幾個點，再驗證一次看看吧。`,
                `Looking back, ${wrong.length} pairs in S break the rule: ${wrong.map(([a, b]) => `${nm(a)}–${nm(b)}`).join(', ')}. Swap out a few of these vertices and run the check again.`,
                `見直すと、S の中で条件を満たさない組は全部で ${wrong.length} 組あります：${wrong.map(([a, b]) => `${nm(a)}–${nm(b)}`).join('、')}。いくつかの頂点を入れ替えて、もう一度検証してみましょう。`),
            });
          }
          return F;
        }
      }
    }
    snap({
      line: 16,
      msg: V.L(`S 裡的 ${count} 對點全部檢查完，${wantEdge ? '每一對之間都有邊' : '沒有任何一對之間有邊'}，而且 S 有 ${S.length} 個點，至少有 k = ${k} 個。驗證者回答「是」！要檢查的對數是 |S|(|S| − 1) / 2，最多也只是 n² 的量級，一樣是多項式時間。`,
        `Every pair in S has been checked (${count} in all): ${wantEdge ? 'each pair is joined by an edge' : 'no pair is joined by an edge'}, and S has ${vtx(S.length)}, at least k = ${k}. The verifier answers "yes"! The number of pairs to check is |S|(|S| − 1) / 2, which is at most on the order of n², so this is polynomial time too.`,
        `S の中の ${count} 組をすべて確かめました。${wantEdge ? 'どの組の間にも辺があり' : 'どの組の間にも辺がなく'}、S の頂点は ${S.length} 個で、k = ${k} 個以上あります。検証者の答えは「はい」です！確かめる組の数は |S|(|S| − 1) / 2 で、多くても n² 程度なので、これも多項式時間です。`),
    });
    return F;
  }

  function nonEdges(g) {
    const adj = adjacency(g), out = [];
    for (let u = 0; u < g.n; u++) for (let v = u + 1; v < g.n; v++) if (!adj[u][v]) out.push([u, v]);
    return out;
  }

  /** 建立可以顯示「虛線的不存在邊」的圖。 */
  function graphWithGhosts(stage, g, W, H) {
    const spec = circleSpec(g, W, H, V.L(`一張有 ${g.n} 個點、${g.edges.length} 條邊的圖`, `A graph with ${vtx(g.n)} and ${g.edges.length} edges`, `${g.n} 個の頂点と ${g.edges.length} 本の辺を持つグラフ`));
    const ghosts = nonEdges(g);
    spec.edges = g.edges.map(([u, v]) => ({ u, v })).concat(ghosts.map(([u, v]) => ({ u, v })));
    const draw = V.graph(stage, spec);
    const gs = Array.from(stage.querySelectorAll('g.edge'));
    const m = g.edges.length;
    gs.forEach((el, k) => { if (k >= m) el.style.strokeDasharray = '7 6'; });
    return (f) => {
      draw(f);
      gs.forEach((el, k) => { if (k >= m) el.style.opacity = f.edge && f.edge[k] ? '' : '0'; });
    };
  }

  function setupVerify(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['pivot', V.L('你選的集合 S', 'Your set S', 'あなたが選んだ集合 S')],
      ['compare', V.L('正在檢查', 'Checking now', '確認中')],
      ['good', V.L('檢查通過', 'Passed', '合格')],
      ['bad', V.L('不符合條件', 'Breaks the rule', '条件を満たさない')],
    ]);
    const W = 520, H = 300;
    let g = null, draw = null, mode = 'cover', S = [], k = 0;
    const player = new V.Player(fig, (f) => draw && draw(f));

    const modeSel = V.el('select');
    Object.entries(MODES).forEach(([key, info]) => { const o = V.el('option', null, info.name); o.value = key; modeSel.append(o); });
    const kInput = V.el('input');
    kInput.type = 'number';
    kInput.min = '0';
    const toggles = V.el('span', 'viz-buttons');
    const togglesWrap = V.el('span', 'viz-field');   // 不用 <label>：label 裡放按鈕，點文字會誤觸第一個按鈕
    togglesWrap.append(V.el('span', null, V.L('S 裡的點', 'Vertices in S', 'S の頂点')), toggles);

    const run = (note) => {
      kInput.value = String(k);
      Array.from(toggles.children).forEach((b, v) => {
        const on = S.includes(v);
        b.classList.toggle('primary', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      player.load(verifyFrames(g, S, k, mode, note));
    };
    const toggle = (v) => {
      S = S.includes(v) ? S.filter((x) => x !== v) : S.concat(v).sort((a, b) => a - b);
      run();
    };
    const best = (note) => {
      S = bestSet(g, mode);
      k = S.length;
      run(note ? V.L(`電腦把全部 2^${g.n} = ${1 << g.n} 個子集合都試過一遍，才確定${mode === 'cover' ? '最少' : '最多'}是 ${S.length} 個點，並把它放進 S。對照一下：等一下的驗證只需要${mode === 'cover' ? `看 ${g.edges.length} 條邊` : `看 ${(S.length * (S.length - 1)) / 2} 對點`}。`,
        `The computer had to try all 2^${g.n} = ${1 << g.n} subsets before it could be sure the ${mode === 'cover' ? 'minimum' : 'maximum'} is ${vtx(S.length)}, and it put that set into S. Compare that with the check you're about to watch, which only needs to look at ${mode === 'cover' ? `${g.edges.length} edges` : `${(S.length * (S.length - 1)) / 2} pairs of vertices`}. `,
        `コンピューターは 2^${g.n} = ${1 << g.n} 個の部分集合をすべて試して、ようやく${mode === 'cover' ? '最小' : '最大'}が ${S.length} 個の頂点だと分かり、それを S に入れました。比べてみてください。このあとの検証では、${mode === 'cover' ? `${g.edges.length} 本の辺` : `${(S.length * (S.length - 1)) / 2} 組の頂点`}を見るだけで済みます。`) : '');
    };
    const newGraph = () => {
      g = randomGraph(V.narrow() ? 6 : 7, Math.random);
      draw = graphWithGhosts(stage, g, W, H);
      stage.querySelectorAll('g.node').forEach((el, v) => {
        el.style.cursor = 'pointer';
        el.addEventListener('click', () => toggle(v));
      });
      toggles.replaceChildren(...g.names.map((name, v) => V.button(name, () => toggle(v))));
      best(false);
    };
    const setMode = () => {
      mode = modeSel.value;
      best(false);
    };

    modeSel.addEventListener('change', setMode);
    kInput.addEventListener('change', () => {
      const v = parseInt(kInput.value, 10);
      if (!Number.isNaN(v)) { k = Math.max(0, Math.min(g.n, v)); run(); }
    });
    player.extra.append(
      V.field(V.L('問題', 'Problem', '問題'), modeSel),
      V.field(V.L('門檻 k', 'Threshold k', 'しきい値 k'), kInput),
      togglesWrap,
      V.button(V.L('清空 S', 'Clear S', 'S を空にする'), () => { S = []; run(); }),
      V.button(V.L('讓電腦暴力找最佳答案', 'Let the computer brute-force the best answer', 'コンピューターに総当たりで最適解を探させる'), () => best(true)),
      V.button(V.L('換一張隨機圖', 'New random graph', '別のランダムなグラフ'), newGraph),
    );
    newGraph();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 3-CNF-SAT → 團                                                  */
  /* ------------------------------------------------------------------ */
  const PRESETS = {
    sat: 'x1 -x2 x3, -x1 x2 x3, x1 x2 -x3',
    unsat: 'x y, x -y, -x y, -x -y',
  };

  /** 讀公式：子句用逗號分開，文字用空白分開，前面加 - 或 ¬ 表示「不是」。 */
  function parseFormula(text) {
    const clauses = String(text)
      .replace(/[()（）]/g, ' ')
      .split(/[,;，；∧&]+/)
      .map((c) => c.trim())
      .filter(Boolean)
      .map((c) => c.split(/[\s∨|+]+/).filter(Boolean).map((tok) => {
        const m = /^([-¬!~－]*)([A-Za-z][A-Za-z0-9]{0,2})$/.exec(tok);
        if (!m) return { error: tok };
        return { v: m[2], neg: m[1].length % 2 === 1 };
      }));
    const badTok = clauses.flat().find((l) => l.error);
    if (badTok) {
      return { error: V.L(`看不懂「${badTok.error}」這個文字。變數請用英文字母開頭、最多 3 個字元，例如 x1；想表示「不是」就在前面加上 - 或 ¬。`,
        `I can't read "${badTok.error}". A variable should start with a letter and be at most 3 characters long, like x1. To say "not", put - or ¬ in front of it.`,
        `「${badTok.error}」が読み取れません。変数は英字で始まる 3 文字以内の名前にしてください（例：x1）。「否定」を表すには、前に - か ¬ を付けます。`) };
    }
    if (clauses.length < 2 || clauses.length > 4) {
      return { error: V.L(`請輸入 2 到 4 個子句（現在有 ${clauses.length} 個），子句之間用逗號分開。`,
        `Please enter 2 to 4 clauses (right now there ${clauses.length === 1 ? 'is 1' : `are ${clauses.length}`}), separated by commas.`,
        `節は 2〜4 個にしてください（今は ${clauses.length} 個です）。節と節の間はカンマで区切ります。`) };
    }
    if (clauses.some((c) => c.length > 3)) {
      return { error: V.L('每個子句最多 3 個文字，這樣畫出來的圖才看得清楚。', 'Each clause can have at most 3 literals, so that the graph stays easy to read.', '1 つの節に入れられるリテラルは 3 個までです。そのほうが図が見やすくなります。') };
    }
    return { clauses };
  }

  const litText = (l) => (l.neg ? '¬' : '') + l.v;
  const clauseText = (c) => `(${c.map(litText).join(' ∨ ')})`;
  const formulaText = (cl) => cl.map(clauseText).join(' ∧ ');

  /** 把公式變成圖：每個文字一個點；不同組、而且不互相矛盾的兩個點相連。 */
  function buildReduction(clauses) {
    const nodes = [];
    clauses.forEach((c, i) => c.forEach((lit, j) => nodes.push({ group: i, lit, name: litText(lit), j })));
    const pairs = [];
    for (let a = 0; a < nodes.length; a++) {
      for (let b = a + 1; b < nodes.length; b++) {
        if (nodes[a].group === nodes[b].group) continue;
        const clash = nodes[a].lit.v === nodes[b].lit.v && nodes[a].lit.neg !== nodes[b].lit.neg;
        pairs.push({ a, b, ok: !clash });
      }
    }
    return { nodes, pairs, k: clauses.length };
  }

  function satCliqueFrames(clauses) {
    const F = [];
    const red = buildReduction(clauses);
    const { nodes, pairs, k } = red;
    const N = nodes.length;
    const created = Array(N).fill(false);
    const vis = Array(pairs.length).fill(0);
    const snap = (o) => {
      const node = {};
      nodes.forEach((_, t) => { if (!created[t]) node[t] = 'dim'; });
      Object.assign(node, o.node || {});
      const shown = vis.slice();
      Object.keys(o.edge || {}).forEach((e) => { shown[e] = 1; });
      F.push({ red, node, edge: o.edge || {}, vis: shown, nodeSub: o.nodeSub || {}, line: o.line, msg: o.msg });
    };

    snap({
      line: 1,
      msg: V.L(`這是一個有 ${k} 個子句的公式：${formulaText(clauses)}。歸約要把它變成一張圖 G 和一個數字 k，而且必須保證：公式可以被滿足，若且唯若 G 裡有一個大小為 k = ${k} 的團。`,
        `Here is a formula with ${k} clauses: ${formulaText(clauses)}. The reduction turns it into a graph G and a number k, with one promise it must keep: the formula can be satisfied if and only if G has a clique of size k = ${k}.`,
        `これは ${k} 個の節からなる論理式です：${formulaText(clauses)}。帰着では、これをグラフ G と数 k に変換します。ただし「論理式が充足可能であるとき、かつそのときに限り、G にサイズ k = ${k} のクリークがある」ことを保証しなければなりません。`),
    });

    clauses.forEach((c, i) => {
      const group = {};
      nodes.forEach((nd, t) => { if (nd.group === i) { created[t] = true; group[t] = 'key'; } });
      snap({
        line: 5,
        node: group,
        msg: V.L(`第 ${i + 1} 個子句 ${clauseText(c)} 有 ${c.length} 個文字（literal），每個文字變成一個點，放在第 ${i + 1} 組。${i === 0 ? '同一組的點代表「這個子句可以靠誰成立」。' : ''}`,
          `Clause ${i + 1}, ${clauseText(c)}, has ${c.length} ${c.length === 1 ? 'literal' : 'literals'}. Each literal becomes a vertex in group ${i + 1}.${i === 0 ? ' The vertices in a group stand for "the ways this clause could be made true."' : ''}`,
          `${i + 1} 番目の節 ${clauseText(c)} には ${c.length} 個のリテラル（literal）があります。リテラルを一つずつ頂点にして、グループ ${i + 1} に置きます。${i === 0 ? '同じグループの頂点は「この節を成り立たせてくれる候補」を表します。' : ''}`),
      });
    });

    snap({
      line: 7,
      msg: V.L(`${N} 個點都準備好了。接下來只在「不同組」的點之間考慮連線；同一組的點永遠不連，所以一個團最多只能從每一組挑一個點。`,
        `All ${N} vertices are ready. From here on we only consider edges between vertices in different groups. Vertices in the same group are never joined, so a clique can take at most one vertex from each group.`,
        `${N} 個の頂点がそろいました。ここからは「異なるグループ」の頂点の間だけで辺を考えます。同じグループの頂点は決して結ばないので、クリークは各グループから多くても 1 つしか頂点を選べません。`),
    });

    for (let gi = 0; gi < k; gi++) {
      for (let gj = gi + 1; gj < k; gj++) {
        const edge = {};
        const clashes = [];
        let added = 0, total = 0;
        pairs.forEach((p, e) => {
          if (nodes[p.a].group !== gi || nodes[p.b].group !== gj) return;
          total++;
          if (p.ok) { edge[e] = 'active'; added++; vis[e] = 1; } else { edge[e] = 'bad'; clashes.push(V.L(`${nodes[p.a].name} 和 ${nodes[p.b].name}`, `${nodes[p.a].name} and ${nodes[p.b].name}`, `${nodes[p.a].name} と ${nodes[p.b].name}`)); }
        });
        snap({
          line: clashes.length ? 10 : 11,
          edge,
          msg: V.L(`第 ${gi + 1} 組和第 ${gj + 1} 組之間有 ${total} 對點，其中 ${added} 對連上了邊${clashes.length ? `；${clashes.join('、')} 互相矛盾（一個要求變數為真、一個要求它為假），不可能同時成立，所以不連（紅色虛線）` : '，沒有任何一對互相矛盾'}。`,
            `Between group ${gi + 1} and group ${gj + 1} there ${total === 1 ? 'is 1 pair' : `are ${total} pairs`} of vertices, and ${added} of them ${added === 1 ? 'gets' : 'get'} an edge.${clashes.length ? ` Left unjoined (red dashed line): ${clashes.join('; ')}. ${clashes.length === 1 ? 'In this pair' : 'In each of these pairs'}, one literal needs the variable to be true and the other needs it to be false, so they can never both hold.` : ' None of the pairs contradict each other.'}`,
            `グループ ${gi + 1} とグループ ${gj + 1} の間には頂点の組が ${total} 組あり、そのうち ${added} 組を辺で結びました${clashes.length ? `。${clashes.join('、')} は互いに矛盾する（一方は変数が真、もう一方は偽であることを求める）ので、同時には成り立たず、結びません（赤い点線）` : '。矛盾する組は一つもありません'}。`),
        });
      }
    }

    const M = vis.filter(Boolean).length;
    snap({
      line: 12,
      msg: V.L(`圖建好了：${N} 個點、${M} 條邊，k = ${k}。歸約到這裡就完成了。它只是把每一對文字看一遍，花的時間和公式長度的平方成正比，是多項式時間。`,
        `The graph is ready: ${vtx(N)}, ${M} ${M === 1 ? 'edge' : 'edges'}, and k = ${k}. That completes the reduction. All it did was look at each pair of literals once, so its time grows with the square of the formula's length. That is polynomial time.`,
        `グラフができあがりました。頂点 ${N} 個、辺 ${M} 本、k = ${k} です。帰着はここで完了です。リテラルの組を一度ずつ見ただけなので、かかる時間は論理式の長さの 2 乗に比例し、多項式時間です。`),
    });

    // 以下不是歸約的一部分：用暴力法確認兩邊的答案一致
    const groups = Array.from({ length: k }, (_, i) => nodes.map((nd, t) => (nd.group === i ? t : -1)).filter((t) => t >= 0));
    const okPair = new Map(pairs.map((p) => [p.a * 64 + p.b, p.ok]));
    const linked = (a, b) => okPair.get(Math.min(a, b) * 64 + Math.max(a, b)) === true;
    let combos = 1;
    groups.forEach((gr) => { combos *= gr.length; });
    let clique = null;
    const pick = [];
    const dfs = (i) => {
      if (clique) return;
      if (i === k) { clique = pick.slice(); return; }
      for (const t of groups[i]) {
        if (pick.every((s) => linked(s, t))) { pick.push(t); dfs(i + 1); pick.pop(); }
      }
    };
    dfs(0);
    snap({
      line: 0,
      msg: V.L(`接下來用暴力法找找看，G 裡有沒有大小 ${k} 的團。這一步不屬於歸約（找團本身也很難），只是為了讓你親眼確認：兩邊的答案真的一致。`,
        `Next, let's use brute force to see whether G has a clique of size ${k}. This step is not part of the reduction (finding a clique is itself hard). It is here only so you can see with your own eyes that the two answers really agree.`,
        `次に、G にサイズ ${k} のクリークがあるかどうか、総当たりで探してみます。この手順は帰着の一部ではありません（クリークを探すこと自体も難しい問題です）。両方の答えが本当に一致することを、自分の目で確かめるためのものです。`),
    });

    if (!clique) {
      snap({
        line: 0,
        msg: V.L(`「每一組挑一個點」一共有 ${combos} 種組合，全部試過之後，沒有任何一種是兩兩相連的，所以 G 裡沒有大小 ${k} 的團。照歸約的保證，公式也一定沒有辦法被滿足；你可以自己試試看，不管變數怎麼設定，總會有一個子句不成立。`,
          `There are ${combos} ways to "pick one vertex from each group." After trying them all, none of them has every pair joined, so G has no clique of size ${k}. By the reduction's promise, the formula cannot be satisfied either. Try it yourself: however you set the variables, some clause always ends up false.`,
          `「各グループから 1 つずつ選ぶ」組み合わせは全部で ${combos} 通りあります。すべて試しても、どの 2 つも結ばれているものは一つもないので、G にサイズ ${k} のクリークはありません。帰着の保証により、論理式も決して充足できません。変数をどう設定しても必ずどこかの節が成り立たなくなることを、自分でも試してみてください。`),
      });
      return F;
    }

    const cNode = {}, cEdge = {};
    clique.forEach((t) => { cNode[t] = 'found'; });
    pairs.forEach((p, e) => { if (cNode[p.a] && cNode[p.b]) cEdge[e] = 'path'; });
    snap({
      line: 0,
      node: cNode,
      edge: cEdge,
      msg: V.L(`找到了！${clique.map((t) => `${nodes[t].name}（第 ${nodes[t].group + 1} 組）`).join('、')}兩兩之間都有邊，是一個大小 ${k} 的團。`,
        `Found one! ${clique.map((t) => `${nodes[t].name} (group ${nodes[t].group + 1})`).join(', ')}: every two of these are joined by an edge, so together they form a clique of size ${k}.`,
        `見つかりました！${clique.map((t) => `${nodes[t].name}（グループ ${nodes[t].group + 1}）`).join('、')}は、どの 2 つの間にも辺があるので、サイズ ${k} のクリークです。`),
    });

    const value = {};
    clique.forEach((t) => { value[nodes[t].lit.v] = !nodes[t].lit.neg; });
    const allVars = [...new Set(nodes.map((nd) => nd.lit.v))];
    const free = allVars.filter((x) => !(x in value));
    free.forEach((x) => { value[x] = true; });
    const truth = (lit) => value[lit.v] !== lit.neg;
    const sub = {};
    const T = V.L('真', 'true', '真'), Fa = V.L('假', 'false', '偽');
    nodes.forEach((nd, t) => { sub[t] = truth(nd.lit) ? T : Fa; });
    const assign = allVars.filter((x) => !free.includes(x)).map((x) => `${x} = ${value[x] ? T : Fa}`).join(V.L('、', ', ', '、'));
    snap({
      line: 0,
      node: cNode,
      edge: cEdge,
      nodeSub: sub,
      msg: V.L(`讓團裡的每個文字都成立：${assign}。${free.length ? `沒有出現在團裡的變數 ${free.join('、')} 隨便設都可以，這裡設成真。` : ''}團裡的點兩兩不矛盾，所以這樣的設定一定做得到。每個點旁邊的小字是這個文字現在的真假。`,
        `Now make every literal in the clique true: ${assign}. ${free.length ? `${free.length === 1 ? 'The variable' : 'The variables'} ${free.join(', ')} ${free.length === 1 ? "doesn't" : "don't"} appear in the clique, so any value works; here we set ${free.length === 1 ? 'it' : 'them'} to true. ` : ''}No two vertices in the clique contradict each other, so this is always possible. The small text next to each vertex shows whether that literal is now true or false.`,
        `クリークに入っているリテラルがすべて真になるように設定します：${assign}。${free.length ? `クリークに出てこない変数 ${free.join('、')} はどう設定してもよいので、ここでは真にしておきます。` : ''}クリークの頂点はどの 2 つも矛盾しないので、この設定は必ず作れます。各頂点の横の小さな文字は、そのリテラルがいま真か偽かを表しています。`),
    });
    const reasons = clauses.map((c, i) => V.L(`第 ${i + 1} 個子句靠 ${nodes[clique[i]].name} 成立`, `clause ${i + 1} holds thanks to ${nodes[clique[i]].name}`, `${i + 1} 番目の節は ${nodes[clique[i]].name} で成立`)).join(V.L('，', '; ', '、'));
    snap({
      line: 0,
      node: cNode,
      edge: cEdge,
      nodeSub: sub,
      msg: V.L(`代回公式檢查：${reasons}。每個子句都至少有一個文字為真，整個公式被滿足了！`,
        `Plug it back into the formula to check: ${reasons}. Every clause has at least one true literal, so the whole formula is satisfied!`,
        `論理式に代入して確かめます。${reasons}。どの節にも真のリテラルが少なくとも 1 つあるので、論理式全体が充足されました！`),
    });
    snap({
      line: 0,
      node: cNode,
      edge: cEdge,
      nodeSub: sub,
      msg: V.L(`反過來也成立：如果公式能被滿足，就從每個子句挑一個為真的文字，這 ${k} 個點來自不同組、彼此不矛盾，所以兩兩相連，正好是一個大小 ${k} 的團。「公式可以滿足」和「G 有大小 ${k} 的團」永遠同時成立、或同時不成立，這就是一個正確的歸約。`,
        `It works the other way too: if the formula can be satisfied, pick one true literal from each clause. Those ${k} vertices come from different groups and don't contradict each other, so every pair is joined, and they form a clique of size ${k}. "The formula is satisfiable" and "G has a clique of size ${k}" are always both true or both false. That is exactly what makes this a correct reduction.`,
        `逆も成り立ちます。論理式が充足可能なら、各節から真のリテラルを 1 つずつ選びます。この ${k} 個の頂点は異なるグループから来ていて互いに矛盾しないので、どの 2 つも結ばれており、ちょうどサイズ ${k} のクリークになります。「論理式が充足可能」と「G にサイズ ${k} のクリークがある」は、いつも両方成り立つか、両方成り立たないかのどちらかです。これが正しい帰着ということです。`),
    });
    return F;
  }

  /** 把點分組排在一個圓上，組與組之間留一點空隙。 */
  function reductionSpec(red, W, H) {
    const N = red.nodes.length, slots = N + red.k;
    const cx = W / 2, cy = H / 2, R = Math.min(W, H) / 2 - 40;
    let slot = 0, prev = -1;
    const nodes = red.nodes.map((nd, t) => {
      if (nd.group !== prev) { if (prev !== -1) slot++; prev = nd.group; }
      const a = -Math.PI / 2 - (Math.PI / slots) * (red.nodes.filter((x) => x.group === 0).length - 1) + (2 * Math.PI * slot) / slots;
      slot++;
      return { id: t, x: Math.round(cx + R * Math.cos(a)), y: Math.round(cy + R * Math.sin(a)), label: nd.name };
    });
    return {
      width: W, height: H, nodes, r: 22,
      edges: red.pairs.map((p) => ({ u: p.a, v: p.b })),
      label: V.L(`由公式轉換出來的圖：${N} 個點分成 ${red.k} 組`, `The graph built from the formula: ${vtx(N)} in ${red.k} groups`, `論理式から作ったグラフ：${N} 個の頂点を ${red.k} グループに分けたもの`),
    };
  }

  function setupSatClique(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['key', V.L('剛建立的一組點', 'Group just created', '作ったばかりのグループ')],
      ['active', V.L('剛連上的邊', 'Edge just added', '結んだばかりの辺')],
      ['bad', V.L('互相矛盾、不連', 'Contradictory, not joined', '矛盾するので結ばない')],
      ['found', V.L('找到的團', 'Clique found', '見つかったクリーク')],
      ['dim', V.L('還沒建立', 'Not created yet', 'まだ作っていない')],
    ]);
    const W = 520, H = 330;
    let red = null, draw = null, gs = [], pairs = [];
    const player = new V.Player(fig, (f) => {
      if (f.red && f.red !== red) {
        red = f.red;
        draw = V.graph(stage, reductionSpec(red, W, H));
        gs = Array.from(stage.querySelectorAll('g.edge'));
        pairs = red.pairs;
        gs.forEach((el, e) => { if (!pairs[e].ok) el.style.strokeDasharray = '7 6'; });
      }
      if (!draw) return;
      draw(f);
      gs.forEach((el, e) => { el.style.opacity = f.vis && f.vis[e] ? '' : '0'; });
    });

    const input = V.el('input');
    input.type = 'text';
    input.setAttribute('aria-label', V.L('公式：子句用逗號分開，文字用空白分開，前面加 - 表示「不是」', 'Formula: separate clauses with commas and literals with spaces; put - in front of a literal to mean "not"', '論理式：節はカンマで、リテラルは空白で区切ります。前に - を付けると「否定」になります'));
    input.style.width = '15rem';
    const run = (text) => {
      if (text != null) input.value = text;
      const parsed = parseFormula(input.value);
      if (parsed.error) {
        const last = player.frames[player.i] || {};
        player.load([{ ...last, line: 0, msg: V.L(`${parsed.error}（例如：x1 -x2 x3, -x1 x2 x3）`, `${parsed.error} (For example: x1 -x2 x3, -x1 x2 x3)`, `${parsed.error}（例：x1 -x2 x3, -x1 x2 x3）`) }]);
        return;
      }
      player.load(satCliqueFrames(parsed.clauses));
    };
    const randomFormula = () => {
      const vars = ['x1', 'x2', 'x3', 'x4'];
      const k = V.narrow() ? 3 : V.rand(3, 4);
      const len = k === 4 ? 2 : 3;
      return Array.from({ length: k }, () => V.shuffle(vars.slice()).slice(0, len).map((x) => (Math.random() < 0.5 ? '-' : '') + x).join(' ')).join(', ');
    };
    input.addEventListener('change', () => run());
    player.extra.append(
      V.field(V.L('公式', 'Formula', '論理式'), input),
      V.button(V.L('預設公式', 'Starting formula', '最初の論理式'), () => run(PRESETS.sat)),
      V.button(V.L('隨機公式', 'Random formula', 'ランダムな論理式'), () => run(randomFormula())),
      V.button(V.L('沒辦法滿足的公式', 'Unsatisfiable formula', '充足できない論理式'), () => run(PRESETS.unsat)),
    );
    run(PRESETS.sat);
  }

  /* ------------------------------------------------------------------ */
  const sampleGraph = { n: 6, edges: [[0, 1], [0, 2], [1, 2], [1, 3], [2, 4], [3, 4], [4, 5]], names: NAMES.slice(0, 6).split('') };
  V.register('ch34-verify', setupVerify, () => {
    const rg = randomGraph(7, seeded(34));
    return [
      verifyFrames(sampleGraph, [1, 2, 4], 3, 'cover'),
      verifyFrames(sampleGraph, [1, 4], 3, 'cover'),
      verifyFrames(sampleGraph, [0, 1, 2, 3], 3, 'cover'),
      verifyFrames(sampleGraph, [0, 1, 2], 3, 'clique'),
      verifyFrames(sampleGraph, [0, 1, 3], 3, 'clique'),
      verifyFrames(sampleGraph, [0, 3, 5], 3, 'independent'),
      verifyFrames(sampleGraph, [0, 1, 5], 2, 'independent'),
      verifyFrames(sampleGraph, [], 0, 'cover'),
      verifyFrames(rg, bestSet(rg, 'cover'), bestSet(rg, 'cover').length, 'cover', V.L('（測試）', '(Test) ', '（テスト）')),
      verifyFrames(rg, bestSet(rg, 'clique'), 2, 'clique'),
    ];
  });
  V.register('ch34-sat-clique', setupSatClique, () => [
    satCliqueFrames(parseFormula(PRESETS.sat).clauses),
    satCliqueFrames(parseFormula(PRESETS.unsat).clauses),
    satCliqueFrames(parseFormula('a, -a b, -b').clauses),
    satCliqueFrames(parseFormula('(x1 ∨ ¬x2) ∧ (¬x1 ∨ x3) ∧ (x2 ∨ ¬x3 ∨ x4)').clauses),
    [{ msg: parseFormula('x1 x2 x3 x4, x1').error || '' }],
  ]);
})();
