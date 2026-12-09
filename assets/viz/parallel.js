/*
 * 第 26 章 平行演算法：互動圖解
 *   ch26-fib-dag   PFib(n) 的計算 DAG：處理器無限多時，一步做完一整層；層數就是 span，最後標出關鍵路徑
 *   ch26-greedy    貪婪排程器：只有 P 個處理器時，每一步盡量多做；區分「完整步」與「不完整步」，驗證 T_P ≤ T₁/P + T∞
 *   ch26-race      競爭條件：兩位工作者同時把共用的 x 加 1，不同的交錯順序會得到不同的答案
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用：PFib(n) 的計算 DAG                                            */
  /* ------------------------------------------------------------------ */
  // 每次呼叫 PFib(k)（k ≥ 2）切成三段 strand：
  //   k   ：檢查 k ≤ 1、spawn PFib(k − 1)
  //   k′  ：自己呼叫 PFib(k − 2)
  //   k+  ：sync 之後把兩個答案加起來
  // k ≤ 1 的呼叫只有一段。節點編號本身就是一個拓撲順序。
  function fibDag(n) {
    const nodes = [], edges = [];
    let col = 0;
    const build = (k) => {
      if (k <= 1) {
        const id = nodes.length;
        nodes.push({ id, label: String(k), col: col++ });
        return { first: id, last: id };
      }
      const a = nodes.length;
      nodes.push({ id: a, label: String(k) });
      const left = build(k - 1);
      const c = col++;
      const b = nodes.length;
      nodes.push({ id: b, label: `${k}′` });
      const right = build(k - 2);
      const d = nodes.length;
      nodes.push({ id: d, label: `${k}+` });
      nodes[a].col = nodes[b].col = nodes[d].col = c;
      edges.push([a, b], [a, left.first], [b, right.first], [left.last, d], [right.last, d]);
      return { first: a, last: d };
    };
    build(n);
    const preds = nodes.map(() => []), succs = nodes.map(() => []);
    edges.forEach(([u, v]) => { preds[v].push(u); succs[u].push(v); });
    const level = nodes.map(() => 0);
    nodes.forEach((_, v) => { preds[v].forEach((u) => { level[v] = Math.max(level[v], level[u] + 1); }); });
    const span = Math.max(...level) + 1;
    // 關鍵路徑：從最後一層往回找「剛好少一層」的前一個節點
    const path = [];
    let v = level.indexOf(span - 1);
    path.push(v);
    while (preds[v].length) {
      v = preds[v].find((u) => level[u] === level[v] - 1);
      path.push(v);
    }
    path.reverse();
    return { n, nodes, edges, preds, succs, level, work: nodes.length, span, path, cols: col };
  }

  const DX = 40, DY = 42, PAD = 28;
  const dagSpec = (g) => ({
    width: PAD * 2 + (g.cols - 1) * DX,
    height: PAD * 2 + (g.span - 1) * DY,
    directed: true, r: 14,
    nodes: g.nodes.map((p) => ({ id: 'n' + p.id, label: p.label, x: PAD + p.col * DX, y: PAD + g.level[p.id] * DY })),
    edges: g.edges.map(([u, v]) => ({ u: 'n' + u, v: 'n' + v })),
    label: `PFib(${g.n}) 的計算 DAG：一共 ${g.work} 個節點，最長的一條路有 ${g.span} 個節點`,
  });

  const fmt = (x) => (Number.isInteger(x) ? String(x) : x.toFixed(1));

  /* ------------------------------------------------------------------ */
  /* 1. 處理器無限多：一步做完一整層                                      */
  /* ------------------------------------------------------------------ */
  function levelFrames(n) {
    const g = fibDag(n), F = [];
    const byLevel = [];
    g.nodes.forEach((_, v) => { (byLevel[g.level[v]] = byLevel[g.level[v]] || []).push(v); });
    const node = {};
    F.push({
      node: {},
      msg: `這是 PFib(${n}) 的計算 DAG。每個圓圈是一段中間沒有 spawn、sync 的連續指令（strand），箭頭表示「後面的要等前面的做完才能開始」。圓圈裡的 k 是 PFib(k) 一開始的那段，k′ 是 spawn 之後自己去呼叫 PFib(k − 2) 的那段，k+ 是 sync 之後把答案加起來的那段。一共有 ${g.work} 個圓圈，所以只有一個處理器時要做 ${g.work} 步：工作量 T₁ = ${g.work}。`,
    });
    byLevel.forEach((vs, k) => {
      const cur = {};
      Object.assign(cur, node);
      vs.forEach((v) => { cur['n' + v] = 'current'; });
      F.push({
        node: cur,
        msg: k === 0
          ? `假設處理器有無限多個。第 1 步：只有最上面的 ${g.nodes[vs[0]].label} 沒有任何前置工作，先執行它。`
          : `第 ${k + 1} 步：有 ${vs.length} 個節點的前置工作都已經做完，處理器無限多，${vs.length === 1 ? '這一個節點馬上執行' : `它們（${vs.map((v) => g.nodes[v].label).join('、')}）可以同時執行`}。`,
      });
      vs.forEach((v) => { node['n' + v] = 'done'; });
    });
    const pn = {}, pe = {};
    g.nodes.forEach((_, v) => { pn['n' + v] = 'done'; });
    g.path.forEach((v) => { pn['n' + v] = 'path'; });
    g.edges.forEach(([u, v], k) => { if (g.path.includes(u) && g.path.includes(v) && g.level[v] === g.level[u] + 1 && g.path.indexOf(v) === g.path.indexOf(u) + 1) pe[k] = 'path'; });
    const widest = Math.max(...byLevel.map((vs) => vs.length));
    F.push({
      node: pn, edge: pe,
      msg: `就算處理器無限多，也需要 ${g.span} 步，因為圖上最長的一條路（標成靛藍色的 ${g.path.map((v) => g.nodes[v].label).join(' → ')}）有 ${g.span} 個節點，它們必須一個接一個做。這個長度叫做 span，T∞ = ${g.span}。平行度 T₁ / T∞ = ${g.work} / ${g.span} ≈ ${fmt(g.work / g.span)}：平均來說，同一時間大約只有這麼多事情可以一起做（最寬的一層有 ${widest} 個）。`,
    });
    return F;
  }

  function nSelect(onChange, def) {
    const select = V.el('select');
    const max = V.narrow() ? 4 : 5;
    for (let k = 2; k <= max; k++) { const o = V.el('option', null, `PFib(${k})`); o.value = k; select.append(o); }
    select.value = String(Math.min(def, max));
    select.addEventListener('change', () => onChange(+select.value));
    return select;
  }

  function setupLevels(fig) {
    let stage = null, draw = null;
    const player = V.mount(fig, (st) => { stage = st; return (f) => { if (draw) draw(f); }; }, [
      ['current', '這一步同時執行的節點'], ['done', '已經做完'], ['path', '最長的一條路（關鍵路徑）'],
    ]);
    const run = (n) => { draw = V.graph(stage, dagSpec(fibDag(n))); player.load(levelFrames(n)); };
    const select = nSelect(run, 4);
    player.extra.append(V.field('要看的呼叫', select));
    run(+select.value);
  }

  /* ------------------------------------------------------------------ */
  /* 2. 貪婪排程器                                                       */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（頁面上的 greedy_steps）：7 一開始準備好的節點、12 完整步、14 不完整步、21 回傳步數
  function greedyFrames(n, P) {
    const g = fibDag(n), F = [];
    const left = g.preds.map((ps) => ps.length), done = g.nodes.map(() => false);
    let ready = g.nodes.filter((_, v) => left[v] === 0).map((p) => p.id);
    let t = 0, full = 0, partial = 0;
    const T1 = g.work, Tinf = g.span;
    const states = (run, rd) => {
      const node = {};
      done.forEach((d, v) => { if (d) node['n' + v] = 'done'; });
      rd.forEach((v) => { node['n' + v] = 'frontier'; });
      run.forEach((v) => { node['n' + v] = 'current'; });
      return node;
    };
    F.push({
      line: 7, node: states([], ready),
      msg: `現在只有 ${P} 個處理器。貪婪排程器的規則只有一條：每一步，把「已經準備好」的節點（前置工作都做完了）盡量分給處理器，能做幾個就做幾個。PFib(${n}) 的工作量 T₁ = ${T1}，span T∞ = ${Tinf}。`,
    });
    while (ready.length) {
      t++;
      ready.sort((a, b) => a - b);
      const run = ready.slice(0, P);
      const complete = ready.length >= P;
      if (complete) full++; else partial++;
      F.push({
        line: complete ? 12 : 14,
        node: states(run, ready),
        msg: complete
          ? `第 ${t} 步：有 ${ready.length} 個節點準備好了，處理器有 ${P} 個，這是「完整步」：每個處理器都有事做，挑 ${run.length} 個（${run.map((v) => g.nodes[v].label).join('、')}）執行${ready.length > P ? `，其他 ${ready.length - P} 個等下一步` : ''}。`
          : `第 ${t} 步：只有 ${ready.length} 個節點準備好，比 ${P} 個處理器少，這是「不完整步」：全部執行（${run.map((v) => g.nodes[v].label).join('、')}），有 ${P - ready.length} 個處理器只能閒著。`,
      });
      run.forEach((v) => { done[v] = true; });
      const rest = ready.slice(run.length);
      run.forEach((v) => g.succs[v].forEach((w) => { left[w]--; if (left[w] === 0) rest.push(w); }));
      ready = rest;
    }
    const lower = Math.max(Math.ceil(T1 / P), Tinf);
    F.push({
      line: 21, node: states([], []),
      msg: `全部做完了，一共 T${P === 1 ? '₁' : '_P'} = ${t} 步，其中完整步 ${full} 個、不完整步 ${partial} 個。完整步每一步都做 ${P} 個節點，所以最多 T₁ / P = ${fmt(T1 / P)} 個；每個不完整步都會把「剩下的工作裡最長的那條路」縮短 1，所以最多 T∞ = ${Tinf} 個。合起來 ${t} ≤ T₁ / P + T∞ = ${fmt(T1 / P + Tinf)}。另一方面，任何排程都至少要 max(⌈T₁ / P⌉, T∞) = ${lower} 步，所以貪婪排程離最好的情況不會超過兩倍。${P >= 3 ? '試著把處理器再加多，看看步數還會不會減少。' : '試著把處理器加多一點，看看步數怎麼變。'}`,
    });
    return F;
  }

  function setupGreedy(fig) {
    let stage = null, draw = null, n = V.narrow() ? 4 : 5, P = 2;
    const player = V.mount(fig, (st) => { stage = st; return (f) => { if (draw) draw(f); }; }, [
      ['frontier', '準備好、等著被執行'], ['current', '這一步正在執行'], ['done', '已經做完'],
    ]);
    const run = () => { draw = V.graph(stage, dagSpec(fibDag(n))); player.load(greedyFrames(n, P)); };
    const select = nSelect((k) => { n = k; run(); }, n);
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '1';
    slider.max = '6';
    slider.value = String(P);
    slider.setAttribute('aria-label', '處理器的數量 P');
    const out = V.el('output', null, `P = ${P}`);
    slider.addEventListener('input', () => { P = +slider.value; out.textContent = `P = ${P}`; run(); });
    const pField = V.field('處理器', slider);
    pField.append(out);
    player.extra.append(V.field('要看的呼叫', select), pField);
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. 競爭條件                                                         */
  /* ------------------------------------------------------------------ */
  // 程式碼行號：1 x = 10；左邊 4 讀、5 加、6 寫；右邊 9 讀、10 加、11 寫
  const X0 = 10;
  const WHO = { L: '左邊', R: '右邊' };
  const OPS = ['讀', '加', '寫'];

  function raceFrames(order, label) {
    let x = X0;
    const r = { L: null, R: null }, pc = { L: 0, R: 0 }, readVal = { L: null, R: null }, wrote = { L: false, R: false };
    const timeline = [];
    const F = [];
    const show = (v) => (v == null ? '—' : String(v));
    const snap = (o) => F.push({
      line: o.line || 0, msg: o.msg,
      top: { cells: [show(r.L), show(x), show(r.R)], states: o.top || {} },
      bottom: { cells: [...timeline, ...Array(6 - timeline.length).fill('')], states: o.bottom || {} },
    });
    const doneStates = () => { const s = {}; timeline.forEach((_, k) => { s[k] = 'done'; }); return s; };
    snap({ line: 1, msg: `${label}共用的計數器 x 目前是 ${X0}（已經有 ${X0} 人報名）。左右兩位工作者各自又幫一個人報名，所以各要把 x 加 1，正確答案應該是 ${X0 + 2}。可是「x = x + 1」在電腦裡其實是三個動作：讀出 x、在自己的暫存（r₁ 或 r₂）裡加 1、再寫回 x。` });
    for (const w of order) {
      const step = pc[w]++;
      const me = w === 'L' ? 'r₁' : 'r₂', idx = w === 'L' ? 0 : 2, other = w === 'L' ? 'R' : 'L';
      const line = (w === 'L' ? 4 : 9) + step;
      timeline.push(`${WHO[w]}${OPS[step]}`);
      const bottom = doneStates();
      bottom[timeline.length - 1] = 'current';
      if (step === 0) {
        r[w] = x;
        readVal[w] = x;
        snap({ line, top: { 1: 'compare', [idx]: 'changed' }, bottom, msg: `${WHO[w]}讀取 x，看到的是 ${x}，記在自己的暫存 ${me} 裡。${wrote[other] ? `（${WHO[other]}已經寫回過了，所以這次讀到的是更新後的值。）` : pc[other] > 0 ? `（${WHO[other]}也已經開始了，但還沒寫回，所以 x 還是舊的值。）` : ''}` });
      } else if (step === 1) {
        r[w] += 1;
        snap({ line, top: { [idx]: 'changed' }, bottom, msg: `${WHO[w]}在自己的暫存裡算 ${me} + 1 = ${r[w]}。這個結果只在${WHO[w]}手上，x 本身還是 ${x}，${WHO[other]}看不到。` });
      } else {
        const before = x;
        x = r[w];
        wrote[w] = true;
        const lost = wrote[other] && x === before;
        snap({ line, top: { 1: 'changed' }, bottom, msg: lost ? `${WHO[w]}把 ${r[w]} 寫回 x。可是 x 本來就已經是 ${before} 了，${WHO[other]}剛才的那一次加 1，就這樣被蓋掉了。` : `${WHO[w]}把 ${r[w]} 寫回 x，x 從 ${before} 變成 ${x}。` });
      }
    }
    const ok = x === X0 + 2;
    snap({
      line: 0, top: { 1: ok ? 'good' : 'bad' }, bottom: doneStates(),
      msg: ok
        ? `兩個人都做完了，x = ${x}，結果正確。因為其中一位是在另一位寫回之後才讀取的，等於兩件事一前一後發生，沒有互相干擾。`
        : `兩個人都做完了，x 卻只有 ${x}，少算了一個人！兩位工作者都在對方寫回之前，讀到了舊的值 ${X0}，各自算出 ${X0 + 1}，後寫的蓋掉先寫的。這就是競爭條件（race condition）：結果取決於誰先誰後，而這個先後每次執行都可能不一樣。`,
    });
    return F;
  }

  /** 列出全部 C(6, 3) = 20 種交錯，每一種一個畫面。 */
  function allOrders() {
    const out = [];
    const go = (s, l, r) => {
      if (l === 3 && r === 3) { out.push(s); return; }
      if (l < 3) go(s + 'L', l + 1, r);
      if (r < 3) go(s + 'R', l, r + 1);
    };
    go('', 0, 0);
    return out;
  }

  function summaryFrames() {
    const orders = allOrders(), F = [];
    let good = 0;
    orders.forEach((o, k) => {
      const last = raceFrames(o, '')[6];
      const x = +last.top.cells[1];
      if (x === X0 + 2) good++;
      F.push({
        line: 0,
        top: { cells: last.top.cells, states: { 1: x === X0 + 2 ? 'good' : 'bad' } },
        bottom: { cells: last.bottom.cells, states: {} },
        msg: `第 ${k + 1} 種交錯（${o.split('').map((c) => (c === 'L' ? '左' : '右')).join('')}）：最後 x = ${x}，${x === X0 + 2 ? '正確。' : '少了一次。'}`,
      });
    });
    F.push({
      line: 0,
      top: { cells: ['—', '?', '—'], states: {} },
      bottom: { cells: ['', '', '', '', '', ''], states: {} },
      msg: `全部 ${orders.length} 種交錯裡，只有 ${good} 種得到正確的 ${X0 + 2}，就是「左邊全部做完再換右邊」和「右邊全部做完再換左邊」；其他 ${orders.length - good} 種都只得到 ${X0 + 1}。只要兩段平行的工作會寫同一個位置，就可能出錯。`,
    });
    F.unshift({
      line: 0,
      top: { cells: ['—', String(X0), '—'], states: {} },
      bottom: { cells: ['', '', '', '', '', ''], states: {} },
      msg: '左右兩位工作者各有 3 個動作，各自的順序不能亂，但兩人之間可以任意穿插。從 6 個位置裡挑 3 個給左邊，一共有 20 種交錯方式。按「下一步」一種一種看它們的結果。',
    });
    return F;
  }

  function setupRace(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['compare', '正在被讀取'], ['changed', '剛剛被寫入'], ['current', '這一步的動作'], ['done', '已經做完的動作'], ['good', '結果正確'], ['bad', '結果少算了']]);
    const drawTop = V.cells(top);
    const drawBottom = V.cells(bottom);
    const player = new V.Player(fig, (f) => {
      drawTop({ ...f.top, indexLabels: ['左邊的暫存 r₁', '共用的 x', '右邊的暫存 r₂'] });
      drawBottom({ ...f.bottom, indexLabels: ['第 1 個', '第 2 個', '第 3 個', '第 4 個', '第 5 個', '第 6 個'] });
    });
    const randomOrder = () => {
      const all = allOrders();
      return all[V.rand(0, all.length - 1)];
    };
    player.extra.append(
      V.button('輪流執行（會出錯）', () => player.load(raceFrames('LRLRLR', '輪流執行：'))),
      V.button('左邊先全部做完', () => player.load(raceFrames('LLLRRR', '一前一後：'))),
      V.button('隨機的交錯', () => player.load(raceFrames(randomOrder(), '隨機的交錯：'))),
      V.button('列出全部 20 種', () => player.load(summaryFrames())),
    );
    player.load(raceFrames('LRLRLR', '輪流執行：'));
  }

  /* ------------------------------------------------------------------ */
  function levelSelftest() {
    const expect = { 2: [5, 4], 3: [9, 6], 4: [17, 8], 5: [29, 10] };
    return [2, 3, 4, 5].map((n) => {
      const g = fibDag(n);
      if (g.work !== expect[n][0] || g.span !== expect[n][1]) throw new Error(`PFib(${n}) 的工作量或 span 不對`);
      if (g.path.length !== g.span) throw new Error('關鍵路徑的長度應該等於 span');
      return levelFrames(n);
    });
  }

  function greedySelftest() {
    const out = [];
    [2, 3, 4, 5].forEach((n) => {
      for (let P = 1; P <= 6; P++) {
        const F = greedyFrames(n, P), g = fibDag(n);
        const steps = F.length - 2;
        if (steps > g.work / P + g.span || steps < Math.max(Math.ceil(g.work / P), g.span)) throw new Error('貪婪排程的步數不在理論範圍內');
        if (P === 1 && steps !== g.work) throw new Error('一個處理器時，步數應該等於工作量');
        out.push(F);
      }
    });
    return out;
  }

  function raceSelftest() {
    const out = allOrders().map((o) => raceFrames(o, '測試：'));
    const good = out.filter((F) => F[F.length - 1].top.cells[1] === String(X0 + 2)).length;
    if (out.length !== 20 || good !== 2) throw new Error('20 種交錯裡應該剛好有 2 種是正確的');
    out.push(summaryFrames());
    return out;
  }

  V.register('ch26-fib-dag', setupLevels, levelSelftest);
  V.register('ch26-greedy', setupGreedy, greedySelftest);
  V.register('ch26-race', setupRace, raceSelftest);
})();
