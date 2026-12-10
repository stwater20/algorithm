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
    label: V.L(`PFib(${g.n}) 的計算 DAG：一共 ${g.work} 個節點，最長的一條路有 ${g.span} 個節點`, `Computation DAG of PFib(${g.n}): ${g.work} nodes in total; the longest path has ${g.span} nodes`, `PFib(${g.n}) の計算 DAG：ノードは全部で ${g.work} 個、いちばん長い経路には ${g.span} 個のノードがあります`),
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
      msg: V.L(`這是 PFib(${n}) 的計算 DAG。每個圓圈是一段中間沒有 spawn、sync 的連續指令（strand），箭頭表示「後面的要等前面的做完才能開始」。圓圈裡的 k 是 PFib(k) 一開始的那段，k′ 是 spawn 之後自己去呼叫 PFib(k − 2) 的那段，k+ 是 sync 之後把答案加起來的那段。一共有 ${g.work} 個圓圈，所以只有一個處理器時要做 ${g.work} 步：工作量 T₁ = ${g.work}。`, `This is the computation DAG of PFib(${n}). Each circle is a strand: a run of instructions with no spawn or sync in the middle. An arrow means "the later one has to wait until the earlier one is done before it can start." A circle labeled k is the first strand of PFib(k), k′ is the strand that calls PFib(k − 2) itself after the spawn, and k+ is the strand that adds up the answers after the sync. There are ${g.work} circles, so with a single processor it takes ${g.work} steps: the work is T₁ = ${g.work}.`, `これは PFib(${n}) の計算 DAG です。丸の一つひとつは、途中に spawn も sync もない連続した命令のまとまり（ストランド）で、矢印は「後ろのものは、前のものが終わるまで始められない」ことを表します。丸の中の k は PFib(k) の最初の部分、k′ は spawn のあとで自分で PFib(k − 2) を呼び出す部分、k+ は sync のあとで答えを足し合わせる部分です。丸は全部で ${g.work} 個あるので、プロセッサが 1 個だけなら ${g.work} ステップかかります。これが仕事量 T₁ = ${g.work} です。`),
    });
    byLevel.forEach((vs, k) => {
      const cur = {};
      Object.assign(cur, node);
      vs.forEach((v) => { cur['n' + v] = 'current'; });
      F.push({
        node: cur,
        msg: k === 0
          ? V.L(`假設處理器有無限多個。第 1 步：只有最上面的 ${g.nodes[vs[0]].label} 沒有任何前置工作，先執行它。`, `Suppose there are infinitely many processors. Step 1: only the node ${g.nodes[vs[0]].label} at the very top has no prerequisites, so it runs first.`, `プロセッサが無限にあると考えます。ステップ 1：前提となる作業がないのは、いちばん上の ${g.nodes[vs[0]].label} だけなので、まずそれを実行します。`)
          : V.L(`第 ${k + 1} 步：有 ${vs.length} 個節點的前置工作都已經做完，處理器無限多，${vs.length === 1 ? '這一個節點馬上執行' : `它們（${vs.map((v) => g.nodes[v].label).join('、')}）可以同時執行`}。`, `Step ${k + 1}: ${vs.length === 1 ? '1 node has all its prerequisites done, and with infinitely many processors it runs right away' : `${vs.length} nodes have all their prerequisites done, and with infinitely many processors they (${vs.map((v) => g.nodes[v].label).join(', ')}) can all run at the same time`}.`, `ステップ ${k + 1}：前提となる作業がすべて終わったノードが ${vs.length} 個あります。プロセッサは無限にあるので、${vs.length === 1 ? 'このノードはすぐに実行されます' : `それら（${vs.map((v) => g.nodes[v].label).join('、')}）を同時に実行できます`}。`),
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
      msg: V.L(`就算處理器無限多，也需要 ${g.span} 步，因為圖上最長的一條路（標成靛藍色的 ${g.path.map((v) => g.nodes[v].label).join(' → ')}）有 ${g.span} 個節點，它們必須一個接一個做。這個長度叫做 span，T∞ = ${g.span}。平行度 T₁ / T∞ = ${g.work} / ${g.span} ≈ ${fmt(g.work / g.span)}：平均來說，同一時間大約只有這麼多事情可以一起做（最寬的一層有 ${widest} 個）。`, `Even with infinitely many processors, it takes ${g.span} steps, because the longest path in the picture (${g.path.map((v) => g.nodes[v].label).join(' → ')}, shown in indigo) has ${g.span} nodes, and they have to run one after another. This length is called the span: T∞ = ${g.span}. The parallelism is T₁ / T∞ = ${g.work} / ${g.span} ≈ ${fmt(g.work / g.span)}: on average, only about this many things can happen at once (the widest level has ${widest}).`, `プロセッサが無限にあっても ${g.span} ステップかかります。図の中でいちばん長い経路（藍色で示した ${g.path.map((v) => g.nodes[v].label).join(' → ')}）には ${g.span} 個のノードがあり、それらは一つずつ順番に実行するしかないからです。この長さをスパンと呼び、T∞ = ${g.span} です。並列度は T₁ / T∞ = ${g.work} / ${g.span} ≈ ${fmt(g.work / g.span)} です。平均すると、同時に進められるのはだいたいこのくらいの数だけです（いちばん幅の広い段には ${widest} 個あります）。`),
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
      ['current', V.L('這一步同時執行的節點', 'Nodes running together in this step', 'このステップで同時に実行するノード')], ['done', V.L('已經做完', 'Done', '実行済み')], ['path', V.L('最長的一條路（關鍵路徑）', 'Longest path (critical path)', 'いちばん長い経路（クリティカルパス）')],
    ]);
    const run = (n) => { draw = V.graph(stage, dagSpec(fibDag(n))); player.load(levelFrames(n)); };
    const select = nSelect(run, 4);
    player.extra.append(V.field(V.L('要看的呼叫', 'Call to show', '表示する呼び出し'), select));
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
      msg: V.L(`現在只有 ${P} 個處理器。貪婪排程器的規則只有一條：每一步，把「已經準備好」的節點（前置工作都做完了）盡量分給處理器，能做幾個就做幾個。PFib(${n}) 的工作量 T₁ = ${T1}，span T∞ = ${Tinf}。`, `Now there ${P === 1 ? 'is only 1 processor' : `are only ${P} processors`}. The greedy scheduler has just one rule: at every step, hand out as many "ready" nodes (nodes whose prerequisites are all done) to the processors as possible. PFib(${n}) has work T₁ = ${T1} and span T∞ = ${Tinf}.`, `今度はプロセッサが ${P} 個しかありません。貪欲スケジューラのルールはひとつだけです。各ステップで、「準備ができた」ノード（前提となる作業がすべて終わったもの）をできるだけ多くプロセッサに割り当て、実行できるだけ実行します。PFib(${n}) の仕事量は T₁ = ${T1}、スパンは T∞ = ${Tinf} です。`),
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
          ? V.L(`第 ${t} 步：有 ${ready.length} 個節點準備好了，處理器有 ${P} 個，這是「完整步」：每個處理器都有事做，挑 ${run.length} 個（${run.map((v) => g.nodes[v].label).join('、')}）執行${ready.length > P ? `，其他 ${ready.length - P} 個等下一步` : ''}。`, `Step ${t}: ${ready.length} ${ready.length === 1 ? 'node is' : 'nodes are'} ready and there ${P === 1 ? 'is 1 processor' : `are ${P} processors`}, so this is a "complete step": every processor has something to do. Pick ${run.length} (${run.map((v) => g.nodes[v].label).join(', ')}) to run${ready.length > P ? `; the other ${ready.length - P} ${ready.length - P === 1 ? 'waits' : 'wait'} for the next step` : ''}.`, `ステップ ${t}：準備ができたノードが ${ready.length} 個、プロセッサが ${P} 個あるので、これは「完全ステップ」です。どのプロセッサにも仕事があり、${run.length} 個（${run.map((v) => g.nodes[v].label).join('、')}）を選んで実行します${ready.length > P ? `。残りの ${ready.length - P} 個は次のステップまで待ちます` : ''}。`)
          : V.L(`第 ${t} 步：只有 ${ready.length} 個節點準備好，比 ${P} 個處理器少，這是「不完整步」：全部執行（${run.map((v) => g.nodes[v].label).join('、')}），有 ${P - ready.length} 個處理器只能閒著。`, `Step ${t}: only ${ready.length} ${ready.length === 1 ? 'node is' : 'nodes are'} ready, fewer than the ${P} processors, so this is an "incomplete step": run them all (${run.map((v) => g.nodes[v].label).join(', ')}), and ${P - ready.length} ${P - ready.length === 1 ? 'processor has' : 'processors have'} to sit idle.`, `ステップ ${t}：準備ができたノードは ${ready.length} 個だけで、プロセッサ ${P} 個より少ないので、これは「不完全ステップ」です。全部（${run.map((v) => g.nodes[v].label).join('、')}）を実行し、${P - ready.length} 個のプロセッサは手が空いたままになります。`),
      });
      run.forEach((v) => { done[v] = true; });
      const rest = ready.slice(run.length);
      run.forEach((v) => g.succs[v].forEach((w) => { left[w]--; if (left[w] === 0) rest.push(w); }));
      ready = rest;
    }
    const lower = Math.max(Math.ceil(T1 / P), Tinf);
    F.push({
      line: 21, node: states([], []),
      msg: V.L(`全部做完了，一共 T${P === 1 ? '₁' : '_P'} = ${t} 步，其中完整步 ${full} 個、不完整步 ${partial} 個。完整步每一步都做 ${P} 個節點，所以最多 T₁ / P = ${fmt(T1 / P)} 個；每個不完整步都會把「剩下的工作裡最長的那條路」縮短 1，所以最多 T∞ = ${Tinf} 個。合起來 ${t} ≤ T₁ / P + T∞ = ${fmt(T1 / P + Tinf)}。另一方面，任何排程都至少要 max(⌈T₁ / P⌉, T∞) = ${lower} 步，所以貪婪排程離最好的情況不會超過兩倍。${P >= 3 ? '試著把處理器再加多，看看步數還會不會減少。' : '試著把處理器加多一點，看看步數怎麼變。'}`, `All done: T${P === 1 ? '₁' : '_P'} = ${t} steps in total, with ${full} complete ${full === 1 ? 'step' : 'steps'} and ${partial} incomplete ${partial === 1 ? 'step' : 'steps'}. Each complete step runs ${P} ${P === 1 ? 'node' : 'nodes'}, so there can be at most T₁ / P = ${fmt(T1 / P)} of them; each incomplete step shortens "the longest path in the remaining work" by 1, so there can be at most T∞ = ${Tinf} of them. Together, ${t} ≤ T₁ / P + T∞ = ${fmt(T1 / P + Tinf)}. On the other hand, any schedule needs at least max(⌈T₁ / P⌉, T∞) = ${lower} steps, so greedy scheduling is never more than twice as slow as the best possible schedule. ${P >= 3 ? 'Try adding even more processors and see whether the number of steps still goes down.' : 'Try adding a few more processors and see how the number of steps changes.'}`, `全部終わりました。合計 T${P === 1 ? '₁' : '_P'} = ${t} ステップで、そのうち完全ステップが ${full} 個、不完全ステップが ${partial} 個です。完全ステップでは毎回 ${P} 個のノードを実行するので、多くても T₁ / P = ${fmt(T1 / P)} 個です。不完全ステップは毎回「残りの作業の中でいちばん長い経路」を 1 だけ短くするので、多くても T∞ = ${Tinf} 個です。合わせて ${t} ≤ T₁ / P + T∞ = ${fmt(T1 / P + Tinf)} となります。一方、どんなスケジュールでも少なくとも max(⌈T₁ / P⌉, T∞) = ${lower} ステップは必要なので、貪欲スケジューリングが最善のスケジュールの 2 倍を超えることはありません。${P >= 3 ? 'プロセッサをさらに増やして、ステップ数がまだ減るかどうか見てみましょう。' : 'プロセッサをもう少し増やして、ステップ数がどう変わるか見てみましょう。'}`),
    });
    return F;
  }

  function setupGreedy(fig) {
    let stage = null, draw = null, n = V.narrow() ? 4 : 5, P = 2;
    const player = V.mount(fig, (st) => { stage = st; return (f) => { if (draw) draw(f); }; }, [
      ['frontier', V.L('準備好、等著被執行', 'Ready, waiting to run', '準備ができて実行待ち')], ['current', V.L('這一步正在執行', 'Running in this step', 'このステップで実行中')], ['done', V.L('已經做完', 'Done', '実行済み')],
    ]);
    const run = () => { draw = V.graph(stage, dagSpec(fibDag(n))); player.load(greedyFrames(n, P)); };
    const select = nSelect((k) => { n = k; run(); }, n);
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '1';
    slider.max = '6';
    slider.value = String(P);
    slider.setAttribute('aria-label', V.L('處理器的數量 P', 'Number of processors P', 'プロセッサの数 P'));
    const out = V.el('output', null, `P = ${P}`);
    slider.addEventListener('input', () => { P = +slider.value; out.textContent = `P = ${P}`; run(); });
    const pField = V.field(V.L('處理器', 'Processors', 'プロセッサ'), slider);
    pField.append(out);
    player.extra.append(V.field(V.L('要看的呼叫', 'Call to show', '表示する呼び出し'), select), pField);
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. 競爭條件                                                         */
  /* ------------------------------------------------------------------ */
  // 程式碼行號：1 x = 10；左邊 4 讀、5 加、6 寫；右邊 9 讀、10 加、11 寫
  const X0 = 10;
  const WHO = { L: V.L('左邊', 'left', '左'), R: V.L('右邊', 'right', '右') };
  const OPS = [V.L('讀', 'read', '読む'), V.L('加', 'add', '足す'), V.L('寫', 'write', '書く')];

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
    snap({ line: 1, msg: V.L(`${label}共用的計數器 x 目前是 ${X0}（已經有 ${X0} 人報名）。左右兩位工作者各自又幫一個人報名，所以各要把 x 加 1，正確答案應該是 ${X0 + 2}。可是「x = x + 1」在電腦裡其實是三個動作：讀出 x、在自己的暫存（r₁ 或 r₂）裡加 1、再寫回 x。`, `${label}The shared counter x is currently ${X0} (${X0} people have signed up so far). The left and right workers each sign up one more person, so each of them adds 1 to x, and the right answer should be ${X0 + 2}. But inside the computer, "x = x + 1" is really three actions: read x, add 1 in the worker's own register (r₁ or r₂), and write the result back to x.`, `${label}共有のカウンター x は今 ${X0} です（すでに ${X0} 人が申し込んでいます）。左右の二人の作業者がそれぞれもう一人ずつ申し込みを受け付けるので、二人とも x に 1 を足します。正しい答えは ${X0 + 2} のはずです。ところが「x = x + 1」は、コンピュータの中では実は三つの動作です。x を読み出し、自分のレジスタ（r₁ または r₂）で 1 を足し、x に書き戻します。`) });
    for (const w of order) {
      const step = pc[w]++;
      const me = w === 'L' ? 'r₁' : 'r₂', idx = w === 'L' ? 0 : 2, other = w === 'L' ? 'R' : 'L';
      const line = (w === 'L' ? 4 : 9) + step;
      timeline.push(V.L(`${WHO[w]}${OPS[step]}`, `${w} ${OPS[step]}`, `${WHO[w]}が${OPS[step]}`));
      const bottom = doneStates();
      bottom[timeline.length - 1] = 'current';
      if (step === 0) {
        r[w] = x;
        readVal[w] = x;
        snap({ line, top: { 1: 'compare', [idx]: 'changed' }, bottom, msg: V.L(`${WHO[w]}讀取 x，看到的是 ${x}，記在自己的暫存 ${me} 裡。${wrote[other] ? `（${WHO[other]}已經寫回過了，所以這次讀到的是更新後的值。）` : pc[other] > 0 ? `（${WHO[other]}也已經開始了，但還沒寫回，所以 x 還是舊的值。）` : ''}`, `The ${WHO[w]} worker reads x, sees ${x}, and keeps it in their own register ${me}.${wrote[other] ? ` (The ${WHO[other]} worker has already written back, so this read gets the updated value.)` : pc[other] > 0 ? ` (The ${WHO[other]} worker has started too but hasn't written back yet, so x still holds the old value.)` : ''}`, `${WHO[w]}の人が x を読み取ると ${x} だったので、自分のレジスタ ${me} に記録します。${wrote[other] ? `（${WHO[other]}の人はもう書き戻しているので、今回読んだのは更新後の値です。）` : pc[other] > 0 ? `（${WHO[other]}の人もすでに始めていますが、まだ書き戻していないので、x は古い値のままです。）` : ''}`) });
      } else if (step === 1) {
        r[w] += 1;
        snap({ line, top: { [idx]: 'changed' }, bottom, msg: V.L(`${WHO[w]}在自己的暫存裡算 ${me} + 1 = ${r[w]}。這個結果只在${WHO[w]}手上，x 本身還是 ${x}，${WHO[other]}看不到。`, `The ${WHO[w]} worker computes ${me} + 1 = ${r[w]} in their own register. Only the ${WHO[w]} worker has this result; x itself is still ${x}, and the ${WHO[other]} worker can't see it.`, `${WHO[w]}の人は自分のレジスタで ${me} + 1 = ${r[w]} を計算します。この結果は${WHO[w]}の人の手元にしかなく、x 自体はまだ ${x} のままで、${WHO[other]}の人からは見えません。`) });
      } else {
        const before = x;
        x = r[w];
        wrote[w] = true;
        const lost = wrote[other] && x === before;
        snap({ line, top: { 1: 'changed' }, bottom, msg: lost ? V.L(`${WHO[w]}把 ${r[w]} 寫回 x。可是 x 本來就已經是 ${before} 了，${WHO[other]}剛才的那一次加 1，就這樣被蓋掉了。`, `The ${WHO[w]} worker writes ${r[w]} back to x. But x was already ${before}, so the ${WHO[other]} worker's increment from a moment ago just got covered up.`, `${WHO[w]}の人が ${r[w]} を x に書き戻します。でも x はもともと ${before} だったので、${WHO[other]}の人がさっき足した 1 は、こうして上書きされて消えてしまいました。`) : V.L(`${WHO[w]}把 ${r[w]} 寫回 x，x 從 ${before} 變成 ${x}。`, `The ${WHO[w]} worker writes ${r[w]} back to x, and x changes from ${before} to ${x}.`, `${WHO[w]}の人が ${r[w]} を x に書き戻し、x は ${before} から ${x} に変わります。`) });
      }
    }
    const ok = x === X0 + 2;
    snap({
      line: 0, top: { 1: ok ? 'good' : 'bad' }, bottom: doneStates(),
      msg: ok
        ? V.L(`兩個人都做完了，x = ${x}，結果正確。因為其中一位是在另一位寫回之後才讀取的，等於兩件事一前一後發生，沒有互相干擾。`, `Both workers are done and x = ${x}, which is correct. One of them read x only after the other had written back, so the two jobs effectively happened one after the other without getting in each other's way.`, `二人とも終わって x = ${x}、正しい結果です。片方がもう片方の書き戻しのあとで読み取ったので、二つの作業が順番に起きたのと同じになり、お互いに邪魔をしませんでした。`)
        : V.L(`兩個人都做完了，x 卻只有 ${x}，少算了一個人！兩位工作者都在對方寫回之前，讀到了舊的值 ${X0}，各自算出 ${X0 + 1}，後寫的蓋掉先寫的。這就是競爭條件（race condition）：結果取決於誰先誰後，而這個先後每次執行都可能不一樣。`, `Both workers are done, but x is only ${x}: one person went uncounted! Both workers read the old value ${X0} before the other wrote back, each computed ${X0 + 1}, and the later write covered up the earlier one. This is a race condition: the result depends on who goes first, and that order can be different every time the program runs.`, `二人とも終わったのに、x は ${x} しかありません。一人分、数え漏れています！二人の作業者はどちらも相手が書き戻す前に古い値 ${X0} を読み取り、それぞれ ${X0 + 1} を計算したので、あとから書いたほうが先に書いたほうを上書きしてしまいました。これが競合状態（race condition）です。結果がどちらが先かで決まり、しかもその順番は実行するたびに変わるかもしれません。`),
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
        msg: V.L(`第 ${k + 1} 種交錯（${o.split('').map((c) => (c === 'L' ? '左' : '右')).join('')}）：最後 x = ${x}，${x === X0 + 2 ? '正確。' : '少了一次。'}`, `Interleaving ${k + 1} (${o}): in the end x = ${x}, ${x === X0 + 2 ? 'correct.' : 'one increment short.'}`, `${k + 1} 番目の交互実行（${o.split('').map((c) => (c === 'L' ? '左' : '右')).join('')}）：最後は x = ${x}、${x === X0 + 2 ? '正しい結果です。' : '1 回分足りません。'}`),
      });
    });
    F.push({
      line: 0,
      top: { cells: ['—', '?', '—'], states: {} },
      bottom: { cells: ['', '', '', '', '', ''], states: {} },
      msg: V.L(`全部 ${orders.length} 種交錯裡，只有 ${good} 種得到正確的 ${X0 + 2}，就是「左邊全部做完再換右邊」和「右邊全部做完再換左邊」；其他 ${orders.length - good} 種都只得到 ${X0 + 1}。只要兩段平行的工作會寫同一個位置，就可能出錯。`, `Out of all ${orders.length} interleavings, only ${good} give the correct ${X0 + 2}: "left finishes everything, then right" and "right finishes everything, then left." The other ${orders.length - good} all give just ${X0 + 1}. Whenever two parallel pieces of work write to the same location, things can go wrong.`, `全 ${orders.length} 通りの交互実行のうち、正しい ${X0 + 2} になるのは ${good} 通りだけで、「左が全部終わってから右」と「右が全部終わってから左」の二つです。残りの ${orders.length - good} 通りはどれも ${X0 + 1} にしかなりません。二つの並列な作業が同じ場所に書き込むなら、間違いが起こりうるのです。`),
    });
    F.unshift({
      line: 0,
      top: { cells: ['—', String(X0), '—'], states: {} },
      bottom: { cells: ['', '', '', '', '', ''], states: {} },
      msg: V.L('左右兩位工作者各有 3 個動作，各自的順序不能亂，但兩人之間可以任意穿插。從 6 個位置裡挑 3 個給左邊，一共有 20 種交錯方式。按「下一步」一種一種看它們的結果。', 'Each of the two workers has 3 actions. Each worker has to keep their own actions in order, but the two can be interleaved in any way. Choosing 3 of the 6 positions for the left worker gives 20 interleavings in total. Press Next to see their results one by one.', '左右の二人の作業者には、それぞれ 3 つの動作があります。それぞれの順番は崩せませんが、二人の間ではどう入り混じってもかまいません。6 つの位置から左の人の分を 3 つ選ぶので、交互実行の仕方は全部で 20 通りです。「次へ」を押して、一つずつ結果を見ていきましょう。'),
    });
    return F;
  }

  function setupRace(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['compare', V.L('正在被讀取', 'Being read', '読み取り中')], ['changed', V.L('剛剛被寫入', 'Just written', '書き込まれたところ')], ['current', V.L('這一步的動作', "This step's action", 'このステップの動作')], ['done', V.L('已經做完的動作', 'Actions already done', '終わった動作')], ['good', V.L('結果正確', 'Correct result', '正しい結果')], ['bad', V.L('結果少算了', 'Result came up short', '数え漏れ')]]);
    const drawTop = V.cells(top);
    const drawBottom = V.cells(bottom);
    const player = new V.Player(fig, (f) => {
      drawTop({ ...f.top, indexLabels: [V.L('左邊的暫存 r₁', 'Left register r₁', '左のレジスタ r₁'), V.L('共用的 x', 'Shared x', '共有の x'), V.L('右邊的暫存 r₂', 'Right register r₂', '右のレジスタ r₂')] });
      drawBottom({ ...f.bottom, indexLabels: [V.L('第 1 個', '1st', '1 番目'), V.L('第 2 個', '2nd', '2 番目'), V.L('第 3 個', '3rd', '3 番目'), V.L('第 4 個', '4th', '4 番目'), V.L('第 5 個', '5th', '5 番目'), V.L('第 6 個', '6th', '6 番目')] });
    });
    const randomOrder = () => {
      const all = allOrders();
      return all[V.rand(0, all.length - 1)];
    };
    player.extra.append(
      V.button(V.L('輪流執行（會出錯）', 'Take turns (goes wrong)', '交互に実行（間違える）'), () => player.load(raceFrames('LRLRLR', V.L('輪流執行：', 'Taking turns: ', '交互に実行：')))),
      V.button(V.L('左邊先全部做完', 'Left finishes first', '左が先に全部終える'), () => player.load(raceFrames('LLLRRR', V.L('一前一後：', 'One after the other: ', '順番に実行：')))),
      V.button(V.L('隨機的交錯', 'Random interleaving', 'ランダムな交互実行'), () => player.load(raceFrames(randomOrder(), V.L('隨機的交錯：', 'A random interleaving: ', 'ランダムな交互実行：')))),
      V.button(V.L('列出全部 20 種', 'Show all 20', '20 通りすべて表示'), () => player.load(summaryFrames())),
    );
    player.load(raceFrames('LRLRLR', V.L('輪流執行：', 'Taking turns: ', '交互に実行：')));
  }

  /* ------------------------------------------------------------------ */
  function levelSelftest() {
    const expect = { 2: [5, 4], 3: [9, 6], 4: [17, 8], 5: [29, 10] };
    return [2, 3, 4, 5].map((n) => {
      const g = fibDag(n);
      if (g.work !== expect[n][0] || g.span !== expect[n][1]) throw new Error(V.L(`PFib(${n}) 的工作量或 span 不對`, `Wrong work or span for PFib(${n})`, `PFib(${n}) の仕事量またはスパンが正しくありません`));
      if (g.path.length !== g.span) throw new Error(V.L('關鍵路徑的長度應該等於 span', 'The critical path should be as long as the span', 'クリティカルパスの長さはスパンと等しいはずです'));
      return levelFrames(n);
    });
  }

  function greedySelftest() {
    const out = [];
    [2, 3, 4, 5].forEach((n) => {
      for (let P = 1; P <= 6; P++) {
        const F = greedyFrames(n, P), g = fibDag(n);
        const steps = F.length - 2;
        if (steps > g.work / P + g.span || steps < Math.max(Math.ceil(g.work / P), g.span)) throw new Error(V.L('貪婪排程的步數不在理論範圍內', 'The number of greedy steps is outside the theoretical bounds', '貪欲スケジューリングのステップ数が理論上の範囲に入っていません'));
        if (P === 1 && steps !== g.work) throw new Error(V.L('一個處理器時，步數應該等於工作量', 'With one processor, the number of steps should equal the work', 'プロセッサが 1 個なら、ステップ数は仕事量と等しいはずです'));
        out.push(F);
      }
    });
    return out;
  }

  function raceSelftest() {
    const out = allOrders().map((o) => raceFrames(o, V.L('測試：', 'Test: ', 'テスト：')));
    const good = out.filter((F) => F[F.length - 1].top.cells[1] === String(X0 + 2)).length;
    if (out.length !== 20 || good !== 2) throw new Error(V.L('20 種交錯裡應該剛好有 2 種是正確的', 'Exactly 2 of the 20 interleavings should be correct', '20 通りの交互実行のうち、ちょうど 2 通りが正しいはずです'));
    out.push(summaryFrames());
    return out;
  }

  V.register('ch26-fib-dag', setupLevels, levelSelftest);
  V.register('ch26-greedy', setupGreedy, greedySelftest);
  V.register('ch26-race', setupRace, raceSelftest);
})();
