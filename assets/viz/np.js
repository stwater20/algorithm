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
      name: '頂點覆蓋（vertex cover）',
    },
    clique: {
      name: '團（clique）',
    },
    independent: {
      name: '獨立集（independent set）',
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
    const setText = S.length ? `{${S.map(nm).join(', ')}}` : '空集合 ∅';
    const checked = {};
    const snap = (o) => {
      const node = {};
      S.forEach((v) => { node[v] = 'pivot'; });
      Object.assign(node, o.node || {});
      F.push({ node, edge: { ...checked, ...(o.edge || {}) }, line: o.line, msg: o.msg });
    };
    const question = mode === 'cover'
      ? `「能不能只用不超過 k = ${k} 個點，就蓋住每一條邊？」（一條邊被蓋住，意思是它至少有一個端點被選中）`
      : mode === 'clique'
        ? `「圖裡有沒有至少 k = ${k} 個點，兩兩之間都有邊相連？」這樣的一群點叫做團（clique）`
        : `「圖裡有沒有至少 k = ${k} 個點，兩兩之間都沒有邊？」這樣的一群點叫做獨立集（independent set）`;
    snap({
      line: 2,
      msg: `${note}這張圖有 ${n} 個點、${m} 條邊。紫色的點是你選的集合 S = ${setText}，共 ${S.length} 個點。問題是：${question}。S 就是一份「憑證」，驗證者只要檢查它，不必自己去找答案。`,
    });

    // 第一關：大小
    const tooBig = mode === 'cover' ? S.length > k : S.length < k;
    if (tooBig) {
      snap({
        line: mode === 'cover' ? 5 : 11,
        msg: mode === 'cover'
          ? `先看大小：S 有 ${S.length} 個點，超過了 k = ${k}。太大的集合不符合題目的要求，驗證者直接回答「否」。試著拿掉一些點，或是把 k 調大一點。`
          : `先看大小：S 只有 ${S.length} 個點，比 k = ${k} 少，不夠大，驗證者直接回答「否」。試著多選幾個點，或是把 k 調小一點。`,
      });
      return F;
    }
    snap({
      line: mode === 'cover' ? 4 : 10,
      msg: mode === 'cover'
        ? `先看大小：S 有 ${S.length} 個點，沒有超過 k = ${k}，通過第一關。接下來把 ${m} 條邊一條一條拿出來檢查。`
        : `先看大小：S 有 ${S.length} 個點，至少有 k = ${k} 個，通過第一關。接下來把 S 裡的 ${(S.length * (S.length - 1)) / 2} 對點一對一對拿出來檢查。`,
    });

    if (mode === 'cover') {
      const bad = g.edges.filter(([u, v]) => !inS.has(u) && !inS.has(v));
      for (let i = 0; i < m; i++) {
        const [u, v] = g.edges[i];
        if (inS.has(u) || inS.has(v)) {
          const who = inS.has(u) && inS.has(v) ? `${nm(u)} 和 ${nm(v)} 都` : `${inS.has(u) ? nm(u) : nm(v)} `;
          snap({ line: 7, edge: { [i]: 'compare' }, msg: `第 ${i + 1} 條邊 ${nm(u)}–${nm(v)}：${who}在 S 裡，這條邊被蓋住了。` });
          checked[i] = 'good';
        } else {
          snap({ line: 8, edge: { [i]: 'bad' }, node: { [u]: 'compare', [v]: 'compare' }, msg: `第 ${i + 1} 條邊 ${nm(u)}–${nm(v)}：${nm(u)} 和 ${nm(v)} 都不在 S 裡，這條邊沒有被蓋住。只要漏掉一條邊，S 就不是頂點覆蓋，驗證者回答「否」。` });
          const all = {};
          bad.forEach(([a, b]) => { all[edgeIndex(a, b)] = 'bad'; });
          snap({
            line: 8,
            edge: all,
            msg: bad.length === 1
              ? `回頭看一下，整張圖只有這一條邊 ${nm(u)}–${nm(v)} 沒被蓋住。把 ${nm(u)} 或 ${nm(v)} 加進 S（點一下圖上的點），再驗證一次看看吧。`
              : `回頭看一下，這張圖一共有 ${bad.length} 條邊沒被蓋住（紅色）：${bad.map(([a, b]) => `${nm(a)}–${nm(b)}`).join('、')}。替每一條補上一個端點，再驗證一次看看吧。`,
          });
          return F;
        }
      }
      snap({ line: 9, msg: `${m} 條邊全部檢查完，每一條都至少有一個端點在 S 裡，而且 S 只有 ${S.length} 個點，沒有超過 k = ${k}。驗證者回答「是」！整個檢查只看了 ${m} 條邊，花的時間和圖的大小成正比，這就是「可以在多項式時間內驗證」。` });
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
            snap({ line: 14, edge: { [e]: 'compare' }, node: { [u]: 'compare', [v]: 'compare' }, msg: `第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間有邊，這一對沒有問題。` });
            checked[e] = 'good';
          } else {
            snap({ line: 14, node: { [u]: 'compare', [v]: 'compare' }, msg: `第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間沒有邊，這一對沒有問題。` });
          }
        } else {
          const e = linked ? edgeIndex(u, v) : ghostIndex(u, v);
          snap({
            line: 15,
            edge: { [e]: 'bad' },
            node: { [u]: 'compare', [v]: 'compare' },
            msg: wantEdge
              ? `第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間沒有邊（紅色虛線表示「這裡少了一條邊」），所以 S 不是一個團，驗證者回答「否」。`
              : `第 ${count} 對：${nm(u)} 和 ${nm(v)} 之間有一條邊，它們不能同時待在獨立集裡，驗證者回答「否」。`,
          });
          const wrong = [];
          for (let a = 0; a < S.length; a++) for (let b = a + 1; b < S.length; b++) if (adj[S[a]][S[b]] !== wantEdge) wrong.push([S[a], S[b]]);
          if (wrong.length > 1) {
            const all = {};
            wrong.forEach(([a, b]) => { all[adj[a][b] ? edgeIndex(a, b) : ghostIndex(a, b)] = 'bad'; });
            snap({ line: 15, edge: all, msg: `回頭看一下，S 裡一共有 ${wrong.length} 對點不符合要求：${wrong.map(([a, b]) => `${nm(a)}–${nm(b)}`).join('、')}。換掉其中幾個點，再驗證一次看看吧。` });
          }
          return F;
        }
      }
    }
    snap({
      line: 16,
      msg: `S 裡的 ${count} 對點全部檢查完，${wantEdge ? '每一對之間都有邊' : '沒有任何一對之間有邊'}，而且 S 有 ${S.length} 個點，至少有 k = ${k} 個。驗證者回答「是」！要檢查的對數是 |S|(|S| − 1) / 2，最多也只是 n² 的量級，一樣是多項式時間。`,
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
    const spec = circleSpec(g, W, H, `一張有 ${g.n} 個點、${g.edges.length} 條邊的圖`);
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
    V.legend(fig, [['pivot', '你選的集合 S'], ['compare', '正在檢查'], ['good', '檢查通過'], ['bad', '不符合條件']]);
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
    togglesWrap.append(V.el('span', null, 'S 裡的點'), toggles);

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
      run(note ? `電腦把全部 2^${g.n} = ${1 << g.n} 個子集合都試過一遍，才確定${mode === 'cover' ? '最少' : '最多'}是 ${S.length} 個點，並把它放進 S。對照一下：等一下的驗證只需要${mode === 'cover' ? `看 ${g.edges.length} 條邊` : `看 ${(S.length * (S.length - 1)) / 2} 對點`}。` : '');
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
      V.field('問題', modeSel),
      V.field('門檻 k', kInput),
      togglesWrap,
      V.button('清空 S', () => { S = []; run(); }),
      V.button('讓電腦暴力找最佳答案', () => best(true)),
      V.button('換一張隨機圖', newGraph),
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
    if (badTok) return { error: `看不懂「${badTok.error}」這個文字。變數請用英文字母開頭、最多 3 個字元，例如 x1；想表示「不是」就在前面加上 - 或 ¬。` };
    if (clauses.length < 2 || clauses.length > 4) return { error: `請輸入 2 到 4 個子句（現在有 ${clauses.length} 個），子句之間用逗號分開。` };
    if (clauses.some((c) => c.length > 3)) return { error: '每個子句最多 3 個文字，這樣畫出來的圖才看得清楚。' };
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

    snap({ line: 1, msg: `這是一個有 ${k} 個子句的公式：${formulaText(clauses)}。歸約要把它變成一張圖 G 和一個數字 k，而且必須保證：公式可以被滿足，若且唯若 G 裡有一個大小為 k = ${k} 的團。` });

    clauses.forEach((c, i) => {
      const group = {};
      nodes.forEach((nd, t) => { if (nd.group === i) { created[t] = true; group[t] = 'key'; } });
      snap({ line: 5, node: group, msg: `第 ${i + 1} 個子句 ${clauseText(c)} 有 ${c.length} 個文字（literal），每個文字變成一個點，放在第 ${i + 1} 組。${i === 0 ? '同一組的點代表「這個子句可以靠誰成立」。' : ''}` });
    });

    snap({ line: 7, msg: `${N} 個點都準備好了。接下來只在「不同組」的點之間考慮連線；同一組的點永遠不連，所以一個團最多只能從每一組挑一個點。` });

    for (let gi = 0; gi < k; gi++) {
      for (let gj = gi + 1; gj < k; gj++) {
        const edge = {};
        const clashes = [];
        let added = 0, total = 0;
        pairs.forEach((p, e) => {
          if (nodes[p.a].group !== gi || nodes[p.b].group !== gj) return;
          total++;
          if (p.ok) { edge[e] = 'active'; added++; vis[e] = 1; } else { edge[e] = 'bad'; clashes.push(`${nodes[p.a].name} 和 ${nodes[p.b].name}`); }
        });
        snap({
          line: clashes.length ? 10 : 11,
          edge,
          msg: `第 ${gi + 1} 組和第 ${gj + 1} 組之間有 ${total} 對點，其中 ${added} 對連上了邊${clashes.length ? `；${clashes.join('、')} 互相矛盾（一個要求變數為真、一個要求它為假），不可能同時成立，所以不連（紅色虛線）` : '，沒有任何一對互相矛盾'}。`,
        });
      }
    }

    const M = vis.filter(Boolean).length;
    snap({ line: 12, msg: `圖建好了：${N} 個點、${M} 條邊，k = ${k}。歸約到這裡就完成了。它只是把每一對文字看一遍，花的時間和公式長度的平方成正比，是多項式時間。` });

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
    snap({ line: 0, msg: `接下來用暴力法找找看，G 裡有沒有大小 ${k} 的團。這一步不屬於歸約（找團本身也很難），只是為了讓你親眼確認：兩邊的答案真的一致。` });

    if (!clique) {
      snap({ line: 0, msg: `「每一組挑一個點」一共有 ${combos} 種組合，全部試過之後，沒有任何一種是兩兩相連的，所以 G 裡沒有大小 ${k} 的團。照歸約的保證，公式也一定沒有辦法被滿足；你可以自己試試看，不管變數怎麼設定，總會有一個子句不成立。` });
      return F;
    }

    const cNode = {}, cEdge = {};
    clique.forEach((t) => { cNode[t] = 'found'; });
    pairs.forEach((p, e) => { if (cNode[p.a] && cNode[p.b]) cEdge[e] = 'path'; });
    snap({ line: 0, node: cNode, edge: cEdge, msg: `找到了！${clique.map((t) => `${nodes[t].name}（第 ${nodes[t].group + 1} 組）`).join('、')}兩兩之間都有邊，是一個大小 ${k} 的團。` });

    const value = {};
    clique.forEach((t) => { value[nodes[t].lit.v] = !nodes[t].lit.neg; });
    const allVars = [...new Set(nodes.map((nd) => nd.lit.v))];
    const free = allVars.filter((x) => !(x in value));
    free.forEach((x) => { value[x] = true; });
    const truth = (lit) => value[lit.v] !== lit.neg;
    const sub = {};
    nodes.forEach((nd, t) => { sub[t] = truth(nd.lit) ? '真' : '假'; });
    const assign = allVars.filter((x) => !free.includes(x)).map((x) => `${x} = ${value[x] ? '真' : '假'}`).join('、');
    snap({
      line: 0,
      node: cNode,
      edge: cEdge,
      nodeSub: sub,
      msg: `讓團裡的每個文字都成立：${assign}。${free.length ? `沒有出現在團裡的變數 ${free.join('、')} 隨便設都可以，這裡設成真。` : ''}團裡的點兩兩不矛盾，所以這樣的設定一定做得到。每個點旁邊的小字是這個文字現在的真假。`,
    });
    const reasons = clauses.map((c, i) => `第 ${i + 1} 個子句靠 ${nodes[clique[i]].name} 成立`).join('，');
    snap({ line: 0, node: cNode, edge: cEdge, nodeSub: sub, msg: `代回公式檢查：${reasons}。每個子句都至少有一個文字為真，整個公式被滿足了！` });
    snap({
      line: 0,
      node: cNode,
      edge: cEdge,
      nodeSub: sub,
      msg: `反過來也成立：如果公式能被滿足，就從每個子句挑一個為真的文字，這 ${k} 個點來自不同組、彼此不矛盾，所以兩兩相連，正好是一個大小 ${k} 的團。「公式可以滿足」和「G 有大小 ${k} 的團」永遠同時成立、或同時不成立，這就是一個正確的歸約。`,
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
      label: `由公式轉換出來的圖：${N} 個點分成 ${red.k} 組`,
    };
  }

  function setupSatClique(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['key', '剛建立的一組點'], ['active', '剛連上的邊'], ['bad', '互相矛盾、不連'], ['found', '找到的團'], ['dim', '還沒建立']]);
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
    input.setAttribute('aria-label', '公式：子句用逗號分開，文字用空白分開，前面加 - 表示「不是」');
    input.style.width = '15rem';
    const run = (text) => {
      if (text != null) input.value = text;
      const parsed = parseFormula(input.value);
      if (parsed.error) {
        const last = player.frames[player.i] || {};
        player.load([{ ...last, line: 0, msg: `${parsed.error}（例如：x1 -x2 x3, -x1 x2 x3）` }]);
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
      V.field('公式', input),
      V.button('預設公式', () => run(PRESETS.sat)),
      V.button('隨機公式', () => run(randomFormula())),
      V.button('沒辦法滿足的公式', () => run(PRESETS.unsat)),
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
      verifyFrames(rg, bestSet(rg, 'cover'), bestSet(rg, 'cover').length, 'cover', '（測試）'),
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
