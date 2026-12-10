/*
 * 第 22 章　單源最短路徑
 *   ch22-relax         鬆弛小實驗：自己挑邊來鬆弛，看估計值怎麼一步步逼近真正的答案
 *   ch22-bellman-ford  Bellman–Ford 一輪一輪地跑（可以加上負環、也有差分約束的排程例子）
 *   ch22-dag           DAG 上的最短路徑，以及專案排程的關鍵路徑
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const INF = Infinity;

  /* ---------------- 小工具（純函式） ---------------- */
  const fmt = (x) => (x === INF ? '∞' : x === -INF ? '−∞' : x < 0 ? '−' + -x : String(x));
  const par = (x) => (x < 0 ? `(${fmt(x)})` : fmt(x));
  // 點在句子與表格裡的名稱（name）；圓圈裡放不下長名稱時，另外給一個短的 label
  const nameOf = (sc) => (k) => sc.nodes[k].name ?? sc.nodes[k].label;
  /** 句子裡的點名稱：英文字母前後留空白，中文（日文）名稱加上「」。多出來的空白最後由 tidy 收掉。（英文的句子直接用 name） */
  const sayOf = (sc) => (k) => (/[\u3040-\u30ff\u3400-\u9fff]/.test(sc.nodes[k].label) ? V.L(`「${sc.nodes[k].label}」`, `"${sc.nodes[k].label}"`, `「${sc.nodes[k].label}」`) : ` ${sc.nodes[k].label} `);
  const sep = () => V.L('、', ', ', '、');
  const plural = (k, one, many) => (k === 1 ? one : many);
  /** 英文的清單：A、B、C → "A, B and C" */
  const andList = (xs) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`);
  const tidy = (s) => s.replace(/ {2,}/g, ' ').replace(/ ([，。、：；！）」])/g, '$1').replace(/([（「，。、：；！]) /g, '$1').trim();

  /** 把情境轉成 V.graph 要的 spec。extra 為 true 時，多畫一條額外的邊（負環或矛盾的約束）。 */
  function specOf(sc, extra) {
    const edges = sc.edges.concat(extra && sc.extra ? [sc.extra] : []);
    return {
      width: sc.width,
      height: sc.height,
      r: sc.r || 20,
      directed: true,
      label: sc.aria,
      nodes: sc.nodes.map((n, k) => ({ id: k, x: n.x, y: n.y, label: n.label, sub: n.sub })),
      edges: edges.map(([u, v, w, bend]) => ({ u, v, w: fmt(w), bend: bend || 0 })),
    };
  }

  /** 用 Bellman–Ford 算出真正的最短距離（給鬆弛小實驗當作標準答案）。 */
  function trueDist(n, edges, s) {
    const d = Array(n).fill(INF);
    d[s] = 0;
    for (let r = 1; r < n; r++) {
      edges.forEach(([u, v, w]) => { if (d[u] + w < d[v]) d[v] = d[u] + w; });
    }
    return d;
  }

  /* ================================================================== */
  /* 1. 鬆弛小實驗                                                        */
  /* ================================================================== */
  const RX = {
    width: 440, height: 260,
    aria: V.L('一張有四個點、五條有向邊的小圖，起點是 S', 'A small graph with four vertices and five directed edges; the source is S', '4 つの頂点と 5 本の有向辺からなる小さなグラフ。始点は S'),
    nodes: [
      { label: 'S', x: 60, y: 130 },
      { label: 'A', x: 220, y: 45 },
      { label: 'B', x: 220, y: 215 },
      { label: 'T', x: 380, y: 130 },
    ],
    edges: [[0, 1, 4], [0, 2, 1], [2, 1, 2], [1, 3, 1], [2, 3, 5]],
    source: 0,
  };
  // 示範用的順序：最短路徑 S → B → A → T 的三條邊依序出現，中間夾雜了別的邊
  const RX_PATH_DEMO = [0, 1, 3, 4, 2, 0, 3];

  function relaxFrames(seq) {
    const sc = RX, n = sc.nodes.length, name = nameOf(sc), s = sc.source;
    const delta = trueDist(n, sc.edges, s);
    const d = Array(n).fill(INF), pi = Array(n).fill(-1), piEdge = Array(n).fill(-1);
    d[s] = 0;
    const F = [];
    const snap = (o) => {
      const node = {}, edge = {}, nodeSub = {}, states = {};
      for (let k = 0; k < n; k++) {
        nodeSub[k] = fmt(d[k]);
        if (d[k] === delta[k]) node[k] = 'done';
        if (d[k] === delta[k]) states[`0,${k}`] = 'good';
        if (piEdge[k] >= 0) edge[piEdge[k]] = 'tree';
      }
      if (o.e != null) {
        const [u, v] = sc.edges[o.e];
        node[u] = 'current';
        node[v] = 'compare';
        edge[o.e] = (edge[o.e] ? edge[o.e] + ' ' : '') + 'active';
        if (o.changed) states[`0,${v}`] = 'changed';
      }
      F.push({
        line: o.line, msg: o.msg, node, edge, nodeSub, states,
        grid: [d.map(fmt), delta.map(fmt), pi.map((p) => (p < 0 ? '—' : name(p)))],
        rowLabels: [V.L('d（目前的估計）', 'd (current estimate)', 'd（いまの推定値）'), V.L('δ（真正的答案）', 'δ (true answer)', 'δ（本当の答え）'), V.L('π（從哪裡來）', 'π (came from)', 'π（どこから来たか）')],
        colLabels: sc.nodes.map((x) => x.label),
      });
    };

    snap({
      line: 0,
      msg: V.L('圓圈旁邊的小字是目前的估計值 d。一開始我們只確定 d[S] = 0，其他點都還不知道怎麼去，先寫成 ∞。用下面的按鈕挑一條邊來鬆弛，順序完全由你決定。',
        'The small number next to each circle is the current estimate d. At first the only thing we know for sure is d[S] = 0. We have no idea yet how to reach the other vertices, so they start at ∞. Use the buttons below to pick an edge to relax. The order is entirely up to you.',
        '円の横の小さな数字は、いまの推定値 d です。最初に確かなのは d[S] = 0 だけで、ほかの頂点へはまだ行き方がわからないので ∞ にしておきます。下のボタンで緩和する辺を選んでください。順番はあなたの自由です。'),
    });
    seq.forEach((e, step) => {
      const [u, v, w] = sc.edges[e];
      const label = `${name(u)} → ${name(v)}`;
      if (d[u] === INF) {
        snap({ e, line: 2, msg: V.L(`第 ${step + 1} 次：鬆弛 ${label}。d[${name(u)}] 還是 ∞，也就是說我們還不知道怎麼走到 ${name(u)}，從它出發什麼也改不了，所以這次不改任何東西。`,
          `Step ${step + 1}: relax ${label}. d[${name(u)}] is still ∞, which means we don't know how to reach ${name(u)} yet. Starting from it can't improve anything, so nothing changes this time.`,
          `${step + 1} 回目：${label} を緩和します。d[${name(u)}] はまだ ∞ です。つまり ${name(u)} への行き方がまだわからないので、${name(u)} を経由しても推定値は良くなりません。今回は何も変わりません。`) });
        return;
      }
      const cand = d[u] + w, old = d[v];
      if (cand < old) {
        d[v] = cand;
        pi[v] = u;
        piEdge[v] = e;
        let tail;
        if (d[v] === delta[v]) {
          tail = V.L(`現在 d[${name(v)}] 已經等於真正的最短距離 ${fmt(delta[v])}，之後不管再鬆弛哪一條邊，它都不會再變了。`,
            `Now d[${name(v)}] equals the true shortest distance ${fmt(delta[v])}. No matter which edges you relax from here on, it will never change again.`,
            `これで d[${name(v)}] は本当の最短距離 ${fmt(delta[v])} と同じになりました。この先どの辺を緩和しても、もう変わりません。`);
        } else {
          tail = V.L(`不過真正的最短距離是 ${fmt(delta[v])}，d[${name(v)}] 還比它大，表示還有更好的路沒有被發現。`,
            `But the true shortest distance is ${fmt(delta[v])}, and d[${name(v)}] is still larger, so a better route is still waiting to be found.`,
            `ただ、本当の最短距離は ${fmt(delta[v])} です。d[${name(v)}] はまだそれより大きいので、もっと良い道が見つかっていないということです。`);
        }
        snap({
          e, changed: true, line: 3,
          msg: V.L(`第 ${step + 1} 次：鬆弛 ${label}。d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)}，比原本的 d[${name(v)}] = ${fmt(old)} 小，所以把 d[${name(v)}] 改成 ${fmt(cand)}，並記下 π[${name(v)}] = ${name(u)}。${tail}`,
            `Step ${step + 1}: relax ${label}. d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)}, which is less than the old d[${name(v)}] = ${fmt(old)}, so we set d[${name(v)}] to ${fmt(cand)} and record π[${name(v)}] = ${name(u)}. ${tail}`,
            `${step + 1} 回目：${label} を緩和します。d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)} は、これまでの d[${name(v)}] = ${fmt(old)} より小さいので、d[${name(v)}] を ${fmt(cand)} に変え、π[${name(v)}] = ${name(u)} と記録します。${tail}`),
        });
      } else {
        snap({
          e, line: 2,
          msg: V.L(`第 ${step + 1} 次：鬆弛 ${label}。d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)}，沒有比目前的 d[${name(v)}] = ${fmt(old)} 小，所以什麼都不改。鬆弛只會讓估計值變小，永遠不會讓它變大。`,
            `Step ${step + 1}: relax ${label}. d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)}, which is not less than the current d[${name(v)}] = ${fmt(old)}, so nothing changes. Relaxing can only make an estimate smaller; it never makes it larger.`,
            `${step + 1} 回目：${label} を緩和します。d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)} は、いまの d[${name(v)}] = ${fmt(old)} より小さくないので、何も変えません。緩和は推定値を小さくするだけで、大きくすることはありません。`),
        });
      }
    });
    if (seq.length) {
      const all = d.every((x, k) => x === delta[k]);
      const wrongs = d.map((x, k) => k).filter((k) => d[k] !== delta[k]).map(name);
      snap({
        line: 0,
        msg: all
          ? V.L(`目前做了 ${seq.length} 次鬆弛，每個點的估計值都等於真正的最短距離了。仔細看：過程中 d 從來沒有比 δ 小過，這就是「上界性質」；而只要最短路徑上的邊依照順序被鬆弛過，答案就一定會出現。`,
            `After ${seq.length} ${plural(seq.length, 'relaxation', 'relaxations')}, every estimate equals the true shortest distance. Look closely: d never dropped below δ at any point. That is the "upper-bound property". And once the edges of a shortest path have been relaxed in order, the right answer is guaranteed to appear.`,
            `ここまでで ${seq.length} 回緩和し、どの頂点の推定値も本当の最短距離と同じになりました。よく見ると、途中で d が δ より小さくなったことは一度もありません。これが「上界の性質」です。そして、最短経路上の辺が順番どおりに緩和されれば、答えは必ず出てきます。`)
          : V.L(`目前做了 ${seq.length} 次鬆弛，${wrongs.join('、')} 的估計值還比真正的答案大。不過不管你怎麼挑，d 都不會比 δ 小，這就是「上界性質」。試著沿著 S → B → A → T 的順序鬆弛看看吧。`,
            `After ${seq.length} ${plural(seq.length, 'relaxation', 'relaxations')}, the estimates for ${andList(wrongs)} ${plural(wrongs.length, 'is', 'are')} still larger than the true answer. Still, no matter which edges you pick, d never drops below δ. That is the "upper-bound property". Try relaxing in the order S → B → A → T and see what happens.`,
            `ここまでで ${seq.length} 回緩和しましたが、${wrongs.join('、')} の推定値はまだ本当の答えより大きいままです。それでも、どう選んでも d が δ より小さくなることはありません。これが「上界の性質」です。S → B → A → T の順に緩和してみましょう。`),
      });
    }
    return F;
  }

  function setupRelax(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), mDiv = V.el('div');
    stage.append(gDiv, mDiv);
    V.legend(fig, [
      ['current', V.L('邊的起點 u', 'Start of the edge, u', '辺の始点 u')], ['compare', V.L('邊的終點 v', 'End of the edge, v', '辺の終点 v')],
      ['active', V.L('正在鬆弛的邊', 'Edge being relaxed', '緩和中の辺')], ['tree', V.L('目前的 π', 'Current π', '現在の π')],
      ['done', V.L('估計值已經等於答案', 'Estimate equals the answer', '推定値が答えと一致')], ['changed', V.L('剛剛變小的值', 'Value that just got smaller', 'いま小さくなった値')],
    ]);
    const drawGraph = V.graph(gDiv, specOf(RX, false));
    const drawTable = V.matrix(mDiv, { corner: '', caption: V.L('每個點目前的估計值、真正的答案，以及從哪裡來', "Each vertex's current estimate, the true answer, and where it came from", '各頂点のいまの推定値、本当の答え、そしてどこから来たか') });
    const player = new V.Player(fig, (f) => { drawGraph(f); drawTable(f); }, { speed: 1 });
    let seq = [];
    const show = (toEnd) => {
      player.load(relaxFrames(seq));
      if (toEnd) player.go(player.frames.length - 1);
    };
    const name = nameOf(RX);
    RX.edges.forEach(([u, v, w], e) => {
      player.extra.append(V.button(V.L(`鬆弛 ${name(u)} → ${name(v)}`, `Relax ${name(u)} → ${name(v)}`, `${name(u)} → ${name(v)} を緩和`), () => { seq.push(e); show(true); }));
    });
    player.extra.append(
      V.button(V.L('示範：沿著最短路徑的順序', 'Demo: follow the shortest path in order', 'お手本：最短経路の順番で'), () => { seq = RX_PATH_DEMO.slice(); show(false); }),
      V.button(V.L('隨便亂鬆弛 6 次', 'Relax 6 random edges', 'でたらめに 6 回緩和'), () => {
        seq = [];
        for (let k = 0; k < 6; k++) seq.push(V.rand(0, RX.edges.length - 1));
        show(false);
      }),
      V.button(V.L('清空重來', 'Clear and start over', '消してやり直す'), () => { seq = []; show(false); }),
    );
    show(false);
  }

  /* ================================================================== */
  /* 2. Bellman–Ford                                                      */
  /* ================================================================== */
  const BF_SCENES = {
    map: {
      width: 560, height: 300,
      aria: V.L('一張有六個點的有向圖，有些邊的長度是負的', 'A directed graph with six vertices; some edges have negative lengths', '6 つの頂点をもつ有向グラフ。いくつかの辺の長さは負'),
      nodes: [
        { label: 'S', x: 60, y: 150 },
        { label: 'A', x: 200, y: 60 },
        { label: 'B', x: 200, y: 240 },
        { label: 'C', x: 360, y: 60 },
        { label: 'D', x: 360, y: 240 },
        { label: 'E', x: 500, y: 150 },
      ],
      edges: [[0, 1, 6], [0, 2, 2], [2, 1, 3], [1, 3, 4], [2, 4, 7], [3, 4, -3], [3, 5, 5], [4, 5, 2]],
      extra: [4, 1, -2],
      extraName: V.L('加上 D → A（−2），做出負環', 'Add D → A (−2) to make a negative cycle', 'D → A（−2）を加えて負閉路を作る'),
      source: 0,
    },
    plan: {
      width: 460, height: 300, r: 22,
      aria: V.L('差分約束的約束圖：一個虛擬起點 v₀ 和四件工作', 'Constraint graph for difference constraints: a dummy source v₀ and four tasks', '差分制約の制約グラフ：仮の始点 v₀ と 4 つの作業'),
      nodes: [
        { label: 'v₀', x: 60, y: 150 },
        { label: V.L('場佈', 'Setup', '設営'), x: 220, y: 60 },
        { label: V.L('彩排', 'Reh', 'リハ'), name: V.L('彩排', 'Rehearsal', 'リハ'), x: 380, y: 60 },
        { label: V.L('海報', 'Post', '掲示'), name: V.L('海報', 'Posters', '掲示'), x: 220, y: 240 },
        { label: V.L('演出', 'Show', '本番'), x: 380, y: 240 },
      ],
      edges: [[2, 1, -1], [2, 4, 3], [4, 2, -1, 26], [4, 3, -4], [3, 1, 2], [1, 4, 5], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0]],
      extra: [3, 4, 3, 26],
      extraName: V.L('加上「演出 − 海報 ≤ 3」，做出矛盾', 'Add "Show − Posters ≤ 3" to create a contradiction', '「本番 − 掲示 ≤ 3」を加えて矛盾を作る'),
      source: 0,
      dayPlan: true,
    },
  };
  const BF_CHOICES = {
    unlucky: { scene: 'map', order: [7, 6, 5, 3, 4, 2, 0, 1], title: V.L('小地圖：不湊巧的檢查順序', 'Small map: an unlucky edge order', '小さな地図：運の悪い順番で調べる') },
    lucky: { scene: 'map', order: [0, 1, 2, 4, 3, 5, 6, 7], title: V.L('小地圖：順著路走的檢查順序', 'Small map: an order that follows the paths', '小さな地図：道なりの順番で調べる') },
    plan: { scene: 'plan', order: [6, 7, 8, 9, 0, 1, 2, 3, 4, 5], title: V.L('差分約束：社團成果展排程', 'Difference constraints: scheduling a club showcase', '差分制約：サークル発表会のスケジュール') },
  };

  /**
   * Bellman–Ford 的每一步。opt：{ choice: 'unlucky' | 'lucky' | 'plan', extra: 是否加上額外的邊,
   *   byRound: 一整輪算一步, early: 某一輪沒有變化就提早結束 }
   */
  function bfFrames(opt) {
    const choice = BF_CHOICES[opt.choice], sc = BF_SCENES[choice.scene];
    const edges = sc.edges.concat(opt.extra ? [sc.extra] : []);
    const order = choice.order.concat(opt.extra ? [edges.length - 1] : []);
    const n = sc.nodes.length, s = sc.source, name = nameOf(sc), say = sayOf(sc);
    const d = Array(n).fill(INF), pi = Array(n).fill(-1), piEdge = Array(n).fill(-1);
    d[s] = 0;
    const rows = [];
    for (let r = 0; r <= n; r++) rows.push(Array(n).fill(null));
    const rowLabels = [V.L('開始', 'Start', '開始')];
    for (let r = 1; r < n; r++) rowLabels.push(V.L(`第 ${r} 輪`, `Round ${r}`, `${r} 巡目`));
    rowLabels.push(V.L('檢查', 'Check', '確認'));
    const F = [];
    let cycle = null;

    const snap = (o) => {
      if (o.row != null) rows[o.row] = d.slice();
      const node = {}, edge = {}, nodeSub = {}, states = {};
      node[s] = 'pivot';
      for (let k = 0; k < n; k++) {
        nodeSub[k] = fmt(d[k]);
        if (piEdge[k] >= 0) edge[piEdge[k]] = 'tree';
      }
      (o.marks || []).forEach((v) => { states[`${o.row},${v}`] = o.markState || 'changed'; });
      (o.lit || []).forEach((v) => { node[v] = 'compare'; });
      if (o.e != null) {
        const [u, v] = edges[o.e];
        node[u] = 'current';
        node[v] = 'compare';
        edge[o.e] = (edge[o.e] ? edge[o.e] + ' ' : '') + 'active';
      }
      if (cycle) {
        cycle.nodes.forEach((v) => { node[v] = 'bad'; });
        cycle.edges.forEach((e) => { edge[e] = 'bad'; });
      }
      const rowStates = {};
      if (o.row != null) rowStates[o.row] = 'active';
      F.push({
        line: o.line, msg: tidy(o.msg), node, edge, nodeSub, states, rowStates,
        grid: rows.map((r) => r.map((x) => (x == null ? null : fmt(x)))),
        rowLabels, colLabels: sc.nodes.map((x, k) => name(k)),
      });
    };
    const edgeText = (e) => `${name(edges[e][0])} → ${name(edges[e][1])}`;

    snap({
      row: 0, line: 4,
      msg: V.L(`起點${say(s)}的距離是 0，其他點先寫成 ∞。Bellman–Ford 每一輪都把全部 ${edges.length} 條邊依照固定的順序檢查一次，最多做 V − 1 = ${n - 1} 輪。這次的順序是：${order.map(edgeText).join('、')}。`,
        `The source ${name(s)} has distance 0, and every other vertex starts at ∞. In every round, Bellman–Ford checks all ${edges.length} edges once, always in the same fixed order, and it runs at most V − 1 = ${n - 1} rounds. This time the order is: ${order.map(edgeText).join(', ')}.`,
        `始点${say(s)}の距離は 0、ほかの頂点はひとまず ∞ にします。Bellman–Ford は 1 巡ごとに ${edges.length} 本の辺すべてを決まった順番で 1 回ずつ調べ、最大で V − 1 = ${n - 1} 巡します。今回の順番は ${order.map(edgeText).join('、')} です。`),
    });

    let stoppedAt = 0;
    for (let r = 1; r < n; r++) {
      const before = d.slice();
      const touched = [];
      const via = {};
      if (!opt.byRound) {
        snap({ row: r, line: 5, msg: V.L(`第 ${r} 輪開始：照同樣的順序，把 ${edges.length} 條邊從頭到尾再檢查一次。`,
          `Round ${r} begins: go through all ${edges.length} edges from first to last, in the same order as before.`,
          `${r} 巡目の始まり：これまでと同じ順番で、${edges.length} 本の辺を最初から最後まで調べます。`) });
      }
      for (const e of order) {
        const [u, v, w] = edges[e];
        const label = edgeText(e);
        if (d[u] === INF) {
          if (!opt.byRound) {
            snap({ row: r, e, line: 8, msg: V.L(`檢查 ${label}：d[${name(u)}] 還是 ∞，目前還不知道怎麼走到${say(u)}，從它出發什麼也改不了。`,
              `Check ${label}: d[${name(u)}] is still ∞. We don't know how to reach ${name(u)} yet, so starting from it can't improve anything.`,
              `${label} を調べます：d[${name(u)}] はまだ ∞ です。${say(u)}への行き方がまだわからないので、${say(u)}を経由しても推定値は良くなりません。`) });
          }
          continue;
        }
        const cand = d[u] + w, old = d[v];
        if (cand < old) {
          d[v] = cand;
          pi[v] = u;
          piEdge[v] = e;
          if (!touched.includes(v)) touched.push(v);
          via[v] = label;
          if (!opt.byRound) {
            snap({ row: r, e, marks: [v], line: 9, msg: V.L(`檢查 ${label}：d[${name(u)}] + ${par(w)} = ${fmt(d[u])} + ${par(w)} = ${fmt(cand)}，比 d[${name(v)}] = ${fmt(old)} 小，所以更新 d[${name(v)}] = ${fmt(cand)}，π[${name(v)}] = ${name(u)}。`,
              `Check ${label}: d[${name(u)}] + ${par(w)} = ${fmt(d[u])} + ${par(w)} = ${fmt(cand)}, which is less than d[${name(v)}] = ${fmt(old)}, so update d[${name(v)}] = ${fmt(cand)} and π[${name(v)}] = ${name(u)}.`,
              `${label} を調べます：d[${name(u)}] + ${par(w)} = ${fmt(d[u])} + ${par(w)} = ${fmt(cand)} は d[${name(v)}] = ${fmt(old)} より小さいので、d[${name(v)}] = ${fmt(cand)}、π[${name(v)}] = ${name(u)} に更新します。`) });
          }
        } else if (!opt.byRound) {
          snap({ row: r, e, line: 8, msg: V.L(`檢查 ${label}：${fmt(d[u])} + ${par(w)} = ${fmt(cand)}，沒有比 d[${name(v)}] = ${fmt(old)} 小，不用改。`,
            `Check ${label}: ${fmt(d[u])} + ${par(w)} = ${fmt(cand)}, which is not less than d[${name(v)}] = ${fmt(old)}. No change needed.`,
            `${label} を調べます：${fmt(d[u])} + ${par(w)} = ${fmt(cand)} は d[${name(v)}] = ${fmt(old)} より小さくないので、変更はいりません。`) });
        }
      }
      stoppedAt = r;
      if (touched.length) {
        const list = V.L(touched.map((v) => `${say(v)}從 ${fmt(before[v])} 變成 ${fmt(d[v])}（經過 ${via[v]}）`).join('、'),
          touched.map((v) => `${name(v)} went from ${fmt(before[v])} to ${fmt(d[v])} (via ${via[v]})`).join('; '),
          touched.map((v) => `${say(v)}が ${fmt(before[v])} から ${fmt(d[v])} に（${via[v]} 経由）`).join('、'));
        snap({
          row: r, marks: touched, lit: touched, line: 7,
          msg: V.L(`第 ${r} 輪結束：${list}。到這裡為止，所有「最多走 ${r} 條邊」的路線都已經被考慮過了，d 不會比其中任何一條還長。`,
            `End of round ${r}: ${list}. By now every route that uses at most ${r} ${plural(r, 'edge', 'edges')} has been taken into account, so no d is longer than any of those routes.`,
            `${r} 巡目の終わり：${list}。ここまでで「辺を ${r} 本以下しか使わない」経路はすべて考えに入れたので、d がそのどれよりも長いことはありません。`),
        });
      } else {
        const rest = n - 1 - r;
        const tail = opt.early
          ? V.L(`既然這一輪什麼都沒有變，之後的每一輪也只會做一樣的檢查、一樣什麼都不改，所以可以提早結束，省下後面 ${n - 1 - r} 輪。`,
            `Since nothing changed in this round, every later round would make exactly the same checks and change nothing as well${rest ? `, so we can stop early and skip the last ${rest} ${plural(rest, 'round', 'rounds')}.` : '. We can stop here.'}`,
            `この巡で何も変わらなかったなら、この先の巡でも同じ確認をくり返し、やはり何も変わりません。${rest ? `だから早めに終わって、残りの ${rest} 巡を省けます。` : 'ここで終わりにできます。'}`)
          : V.L('這一輪什麼都沒有變。我們沒有開啟「提早結束」，所以還是會老老實實地把剩下的輪數跑完。',
            'Nothing changed in this round. "Stop early" is turned off, so the algorithm faithfully runs the remaining rounds anyway.',
            'この巡では何も変わりませんでした。「早めに終了」をオンにしていないので、残りの巡もまじめに最後まで実行します。');
        snap({ row: r, line: opt.early ? 13 : 12, msg: V.L(`第 ${r} 輪結束：這一輪沒有任何一個點的距離變小。${tail}`,
          `End of round ${r}: no vertex got a shorter distance in this round. ${tail}`,
          `${r} 巡目の終わり：この巡では、どの頂点の距離も小さくなりませんでした。${tail}`) });
        if (opt.early) break;
      }
    }

    // 最後再檢查一次：還能鬆弛的話，就有負環
    let bad = -1;
    for (const e of order) {
      const [u, v, w] = edges[e];
      if (d[u] + w < d[v]) { bad = e; break; }
      if (!opt.byRound && stoppedAt === n - 1) {
        snap({ line: 15, e, msg: V.L(`再檢查一次 ${edgeText(e)}：${fmt(d[u])} + ${par(w)} = ${fmt(d[u] + w)}，沒有比 d[${name(v)}] = ${fmt(d[v])} 小，很好。`,
          `Check ${edgeText(e)} one more time: ${fmt(d[u])} + ${par(w)} = ${fmt(d[u] + w)}, which is not less than d[${name(v)}] = ${fmt(d[v])}. Good.`,
          `${edgeText(e)} をもう一度調べます：${fmt(d[u])} + ${par(w)} = ${fmt(d[u] + w)} は d[${name(v)}] = ${fmt(d[v])} より小さくありません。大丈夫です。`) });
      }
    }
    if (bad < 0) {
      const summary = V.L(sc.nodes.map((x, k) => `${x.label} ${fmt(d[k])}`).join('、'),
        sc.nodes.map((x, k) => `${name(k)} ${fmt(d[k])}`).join(', '),
        sc.nodes.map((x, k) => `${name(k)} ${fmt(d[k])}`).join('、'));
      let note = '';
      if (sc.dayPlan) {
        const low = Math.min(...d.slice(1));
        const plan = d.map((x, k) => [k, x - low]).slice(1).sort((a, b) => a[1] - b[1]);
        note = V.L(`把 d 當成日期：${sc.nodes.slice(1).map((x, k) => `${x.label} ${fmt(d[k + 1])}`).join('、')}。全部加上 ${-low}，就得到從第 0 天開始的排程：${plan.map(([k, day]) => `${name(k)}第 ${day} 天`).join('、')}，每一條約束都滿足。`,
          `Now read each d as a date: ${sc.nodes.slice(1).map((x, k) => `${name(k + 1)} ${fmt(d[k + 1])}`).join(', ')}. Add ${-low} to all of them and you get a schedule that starts on day 0: ${plan.map(([k, day]) => `${name(k)} on day ${day}`).join(', ')}. Every constraint is satisfied.`,
          `d を日付として読むと、${sc.nodes.slice(1).map((x, k) => `${name(k + 1)} ${fmt(d[k + 1])}`).join('、')} です。全部に ${-low} を足すと、0 日目から始まる予定表になります：${plan.map(([k, day]) => `${name(k)} ${day} 日目`).join('、')}。どの制約も満たしています。`);
      }
      const why = stoppedAt < n - 1
        ? V.L(`因為第 ${stoppedAt} 輪已經沒有任何變化，每一條邊都滿足 d[v] ≤ d[u] + w，所以一定沒有負環。`,
          `Round ${stoppedAt} changed nothing, so every edge already satisfies d[v] ≤ d[u] + w. That means there can't be a negative cycle.`,
          `${stoppedAt} 巡目で何も変わらなかったので、すべての辺が d[v] ≤ d[u] + w を満たしています。だから負閉路はありえません。`)
        : V.L('最後再把每條邊檢查一次，沒有任何一條還能讓距離變小，所以沒有負環。',
          'One last pass over every edge found no edge that could still shrink a distance, so there is no negative cycle.',
          '最後にすべての辺をもう一度調べても、距離をまだ小さくできる辺は 1 本もなかったので、負閉路はありません。');
      snap({ line: 17, msg: V.L(`${why}最短距離是 ${summary}。把每個點的 π（圖例裡的「目前的 π」）連起來，就是一棵最短路徑樹。${note}`,
        `${why} The shortest distances are ${summary}. Connect each vertex to its π ("Current π" in the color key) and you get a shortest-paths tree. ${note}`,
        `${why}最短距離は ${summary} です。各頂点の π（色の説明の「現在の π」）をつなぐと、最短路木になります。${note}`) });
      return F;
    }

    const [u, v, w] = edges[bad];
    const old = d[v];
    d[v] = d[u] + w;
    pi[v] = u;
    piEdge[v] = bad;
    snap({
      row: n, e: bad, marks: [v], markState: 'bad', line: 16,
      msg: V.L(`做完 ${n - 1} 輪之後，${edgeText(bad)} 竟然還能讓 d[${name(v)}] 從 ${fmt(old)} 變成 ${fmt(d[v])}。如果圖裡沒有負環，${n - 1} 輪一定已經夠了，所以這代表起點走得到一個負環。`,
        `After ${n - 1} rounds, ${edgeText(bad)} can still lower d[${name(v)}] from ${fmt(old)} to ${fmt(d[v])}! If there were no negative cycle, ${n - 1} rounds would definitely have been enough, so this means a negative cycle can be reached from the source.`,
        `${n - 1} 巡を終えたのに、${edgeText(bad)} でまだ d[${name(v)}] を ${fmt(old)} から ${fmt(d[v])} に下げられます。負閉路がなければ ${n - 1} 巡で必ず足りるはずなので、始点から行ける負閉路があるということです。`),
    });
    // 沿著 π 往回走 n 步，一定會走進環裡；再繞一圈把環找出來
    let x = v;
    for (let k = 0; k < n; k++) x = pi[x];
    const cyc = [x];
    for (let y = pi[x]; y !== x && cyc.length <= n; y = pi[y]) cyc.push(y);
    cyc.reverse();
    // 反過來之後是前進的方向：cyc[0] → cyc[1] → … → cyc[0]，走進 cyc[k + 1] 的那條邊就是 piEdge[cyc[k + 1]]
    const ring = cyc.map((y, k) => piEdge[cyc[(k + 1) % cyc.length]]);
    const total = ring.reduce((t, e) => t + edges[e][2], 0);
    cycle = { nodes: cyc, edges: ring };
    const path = cyc.concat([cyc[0]]).map(name).join(' → ');
    const sum = ring.map((e) => par(edges[e][2])).join(' + ');
    const note = sc.dayPlan
      ? V.L('換成排程的語言，就是這幾條約束彼此矛盾：不管日期怎麼排，都不可能同時滿足它們。',
        'In scheduling terms, these constraints contradict each other: however you pick the dates, you can never satisfy all of them at once.',
        'スケジュールの言葉に直すと、これらの制約はお互いに矛盾しています。日付をどう決めても、全部を同時に満たすことはできません。')
      : V.L('每多繞一圈，距離就再少一點，「最短距離」根本不存在。',
        'Every extra lap around it makes the distance a little smaller, so a "shortest distance" simply doesn\'t exist.',
        'ひと回りするたびに距離がさらに少し小さくなるので、「最短距離」はそもそも存在しません。');
    snap({
      row: n, marks: [v], markState: 'bad', line: 16,
      msg: V.L(`沿著 π 往回找，找到了這個環：${path}，總長度是 ${sum} = ${fmt(total)}，是負的。${note}Bellman–Ford 只能誠實地回報：有負環。`,
        `Walking back along π, we find this cycle: ${path}. Its total length is ${sum} = ${fmt(total)}, which is negative. ${note} All Bellman–Ford can honestly report is: there is a negative cycle.`,
        `π をたどって戻ると、この閉路が見つかりました：${path}。長さの合計は ${sum} = ${fmt(total)} で、負です。${note}Bellman–Ford は正直に「負閉路があります」と報告するしかありません。`),
    });
    return F;
  }

  function setupBellmanFord(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), mDiv = V.el('div');
    stage.append(gDiv, mDiv);
    V.legend(fig, [
      ['pivot', V.L('起點', 'Source', '始点')], ['current', V.L('邊的起點 u', 'Start of the edge, u', '辺の始点 u')], ['compare', V.L('邊的終點 v', 'End of the edge, v', '辺の終点 v')],
      ['active', V.L('正在檢查的邊', 'Edge being checked', '調べている辺')], ['tree', V.L('目前的 π', 'Current π', '現在の π')],
      ['changed', V.L('剛剛變小的距離', 'Distance that just got smaller', 'いま小さくなった距離')], ['bad', V.L('負環', 'Negative cycle', '負閉路')],
    ]);
    let drawGraph = () => {};
    const drawTable = V.matrix(mDiv, { corner: '', caption: V.L('每一輪結束時的 d（目前這一輪會跟著更新）', 'd at the end of each round (the current round fills in as you go)', '各巡の終わりの d（いまの巡は進むにつれて更新されます）') });
    const player = new V.Player(fig, (f) => { drawGraph(f); drawTable(f); });

    const choice = V.el('select');
    Object.keys(BF_CHOICES).forEach((k) => {
      const o = V.el('option', null, BF_CHOICES[k].title);
      o.value = k;
      choice.append(o);
    });
    const extra = V.el('input');
    extra.type = 'checkbox';
    const extraField = V.field('', extra);
    const step = V.el('select');
    [['edge', V.L('一條邊一步', 'One edge per step', '1 ステップで辺 1 本')], ['round', V.L('一整輪一步', 'One full round per step', '1 ステップで 1 巡')]].forEach(([v, t]) => {
      const o = V.el('option', null, t);
      o.value = v;
      step.append(o);
    });
    const early = V.el('input');
    early.type = 'checkbox';
    early.checked = true;

    const run = () => {
      const sc = BF_SCENES[BF_CHOICES[choice.value].scene];
      extraField.firstChild.textContent = sc.extraName;
      drawGraph = V.graph(gDiv, specOf(sc, extra.checked));
      player.load(bfFrames({ choice: choice.value, extra: extra.checked, byRound: step.value === 'round', early: early.checked }));
    };
    [choice, extra, step, early].forEach((c) => c.addEventListener('change', run));
    player.extra.append(V.field(V.L('情境', 'Scenario', '場面'), choice), V.field(V.L('每一步看', 'Each step shows', '1 ステップで見るもの'), step), extraField, V.field(V.L('提早結束', 'Stop early', '早めに終了'), early));
    run();
  }

  /* ================================================================== */
  /* 3. DAG 上的最短路徑／關鍵路徑                                        */
  /* ================================================================== */
  const DAG_SCENES = {
    general: {
      title: V.L('一般的 DAG（有負的邊）', 'A general DAG (with negative edges)', '一般的な DAG（負の辺あり）'),
      width: 480, height: 300, mode: 'min',
      aria: V.L('一張有六個點的有向無環圖，有兩條邊的長度是負的', 'A directed acyclic graph with six vertices; two edges have negative lengths', '6 つの頂点をもつ有向非巡回グラフ。2 本の辺の長さは負'),
      nodes: [
        { label: 'A', x: 50, y: 150 },
        { label: 'B', x: 170, y: 60 },
        { label: 'C', x: 170, y: 240 },
        { label: 'D', x: 300, y: 150 },
        { label: 'E', x: 430, y: 60 },
        { label: 'F', x: 430, y: 240 },
      ],
      edges: [[0, 1, 3], [0, 2, 6], [1, 2, 2], [1, 3, 4], [2, 3, -2], [1, 4, 9], [3, 4, 1], [3, 5, 5], [2, 5, 8], [4, 5, -3]],
      source: 0,
    },
    project: {
      title: V.L('專案排程：找關鍵路徑', 'Project scheduling: find the critical path', 'プロジェクトの日程：クリティカルパスを探す'),
      width: 590, height: 320, r: 22, mode: 'max',
      aria: V.L('社團成果展的工作流程圖：每個點是一件工作，箭頭代表先後順序', 'Task chart for a club showcase: each vertex is a task, and the arrows show which task must come first', 'サークル発表会の作業の流れ：各頂点が 1 つの作業で、矢印は作業の順番を表します'),
      nodes: [
        { label: V.L('開始', 'Start', '開始'), x: 45, y: 160 },
        { label: V.L('場地', 'Venue', '会場'), x: 165, y: 55 },
        { label: V.L('定題', 'Topic', 'テーマ'), x: 165, y: 225 },
        { label: V.L('講稿', 'Script', '原稿'), x: 295, y: 140 },
        { label: V.L('海報', 'Post', '掲示'), name: V.L('海報', 'Posters', '掲示'), x: 295, y: 265 },
        { label: V.L('彩排', 'Reh', 'リハ'), name: V.L('彩排', 'Rehearsal', 'リハ'), x: 425, y: 60 },
        { label: V.L('傳單', 'Flyer', 'チラシ'), name: V.L('傳單', 'Flyers', 'チラシ'), x: 425, y: 255 },
        { label: V.L('結束', 'End', '終了'), x: 545, y: 160 },
      ],
      edges: [[0, 1, 0], [0, 2, 0], [2, 3, 2], [2, 4, 2], [1, 5, 1], [3, 5, 4], [4, 6, 3], [5, 7, 2], [6, 7, 1]],
      source: 0,
    },
  };

  /** 拓撲排序（Kahn 的方法），同時可以入列的點，編號小的先出來。 */
  function topoOrder(n, edges) {
    const indeg = Array(n).fill(0);
    edges.forEach(([, v]) => { indeg[v]++; });
    const ready = [], order = [];
    for (let k = 0; k < n; k++) if (!indeg[k]) ready.push(k);
    while (ready.length) {
      ready.sort((a, b) => a - b);
      const u = ready.shift();
      order.push(u);
      edges.forEach(([a, v]) => { if (a === u && --indeg[v] === 0) ready.push(v); });
    }
    return order;
  }

  function dagFrames(key, source) {
    const sc = DAG_SCENES[key], n = sc.nodes.length, name = nameOf(sc);
    const maxMode = sc.mode === 'max';
    const s = source == null ? sc.source : source;
    const order = topoOrder(n, sc.edges);
    const col = Array(n);
    order.forEach((v, c) => { col[v] = c; });
    const START = maxMode ? -INF : INF;
    const d = Array(n).fill(START), pi = Array(n).fill(-1), piEdge = Array(n).fill(-1);
    const finished = Array(n).fill(false);
    const F = [];
    let pathMark = null;
    const snap = (o) => {
      const node = {}, edge = {}, nodeSub = {}, states = {}, colStates = {};
      node[s] = 'pivot';
      for (let k = 0; k < n; k++) {
        nodeSub[k] = fmt(d[k]);
        if (finished[k]) node[k] = 'done';
        if (piEdge[k] >= 0) edge[piEdge[k]] = 'tree';
      }
      if (o.u != null) {
        node[o.u] = 'current';
        colStates[col[o.u]] = 'active';
        states[`0,${col[o.u]}`] = 'active';
        states[`1,${col[o.u]}`] = 'active';
      }
      if (o.e != null) {
        const [, v] = sc.edges[o.e];
        node[v] = 'compare';
        edge[o.e] = (edge[o.e] ? edge[o.e] + ' ' : '') + 'active';
        if (o.changed) { states[`0,${col[v]}`] = 'changed'; states[`1,${col[v]}`] = 'changed'; }
      }
      if (pathMark) {
        pathMark.nodes.forEach((v) => { node[v] = 'path'; });
        pathMark.edges.forEach((e) => { edge[e] = 'path'; });
      }
      F.push({
        line: o.line, msg: o.msg, node, edge, nodeSub, states, colStates,
        grid: [order.map((v) => fmt(d[v])), order.map((v) => (pi[v] < 0 ? '—' : name(pi[v])))],
        rowLabels: maxMode ? [V.L('最早開工', 'Earliest start', '最早開始'), V.L('要等誰', 'Waits for', '待つ相手')] : ['d', 'π'],
        colLabels: order.map(name),
      });
    };

    if (maxMode) {
      snap({ line: 0, msg: V.L('每個點是一件工作，箭頭「u → v」代表 v 要等 u 做完才能開始，箭頭上的數字是 u 需要的天數。我們想知道每件工作最早什麼時候可以開工，以及整個活動最快幾天能完成。',
        'Each vertex is a task. An arrow u → v means v can only start after u is finished, and the number on the arrow is how many days u takes. We want to know the earliest day each task can start, and the fewest days the whole event needs.',
        '各頂点は 1 つの作業です。矢印「u → v」は、u が終わるまで v を始められないという意味で、矢印の数字は u にかかる日数です。それぞれの作業をいちばん早くいつ始められるか、そしてイベント全体が最短で何日で終わるかを調べます。') });
    } else {
      snap({ line: 0, msg: V.L(`這是一張有向無環圖（DAG）：沿著箭頭走，永遠不會繞回原來的地方。邊的長度可以是負的（C → D 是 −2、E → F 是 −3）。我們要找從 ${name(s)} 出發，到每個點的最短距離。`,
        `This is a directed acyclic graph (DAG): if you follow the arrows, you can never come back to where you started. Edge lengths may be negative (C → D is −2 and E → F is −3). We want the shortest distance from ${name(s)} to every vertex.`,
        `これは有向非巡回グラフ（DAG）です。矢印に沿って進んでも、元の場所に戻ってくることはありません。辺の長さは負でもかまいません（C → D は −2、E → F は −3）。${name(s)} から各頂点への最短距離を求めます。`) });
    }
    snap({ line: 5, msg: V.L(`第一步先做拓撲排序，把點排成一列，讓每一條邊都從左邊指向右邊：${order.map(name).join('、')}。下面表格的欄位就是照這個順序排的。`,
      `First, do a topological sort: line the vertices up so that every edge points from left to right: ${order.map(name).join(', ')}. The columns of the table below follow this order.`,
      `まずトポロジカルソートをして、どの辺も左から右を向くように頂点を一列に並べます：${order.map(name).join('、')}。下の表の列はこの順番に並んでいます。`) });
    d[s] = 0;
    snap({
      line: 8,
      msg: maxMode
        ? V.L('「開始」的時間是 0。其他工作先寫成 −∞，意思是「還不知道最早什麼時候能開工」。因為要找的是「最晚的那個限制」，所以比較的時候改成取比較大的那一個。',
          '"Start" is at time 0. The other tasks begin at −∞, meaning "we don\'t know yet when they can start." Because we are looking for the latest of all the limits, each comparison keeps the larger value instead.',
          '「開始」の時刻は 0 です。ほかの作業はひとまず −∞ にします。「いつ始められるか、まだわからない」という意味です。探しているのは「いちばん遅い制約」なので、比べるときは大きいほうを取ります。')
        : V.L(`d[${name(s)}] = 0，其他點先寫成 ∞，表示還不知道怎麼走過去。`,
          `d[${name(s)}] = 0, and the other vertices start at ∞, meaning we don't know how to get there yet.`,
          `d[${name(s)}] = 0 とし、ほかの頂点はひとまず ∞ にします。まだ行き方がわからない、という意味です。`),
    });

    for (const u of order) {
      const out = sc.edges.map((e, k) => [e, k]).filter(([e]) => e[0] === u);
      if (d[u] === START) {
        snap({ u, line: 11, msg: V.L(`輪到 ${name(u)}：d[${name(u)}] 還是 ∞，代表從 ${name(s)} 根本走不到 ${name(u)}（它在拓撲順序裡排在起點前面，或是沒有路通過來），從它出發的邊都不用看。`,
          `Now it's ${name(u)}'s turn: d[${name(u)}] is still ∞, so ${name(u)} can't be reached from ${name(s)} at all (it comes before the source in topological order, or no path leads to it). We can skip all of its outgoing edges.`,
          `${name(u)} の番です：d[${name(u)}] はまだ ∞ なので、${name(s)} からは ${name(u)} にまったく行けません（トポロジカル順序で始点より前にあるか、そこへ通じる道がありません）。ここから出る辺は見なくてかまいません。`) });
        finished[u] = true;
        continue;
      }
      let intro;
      if (u === s) {
        intro = maxMode
          ? V.L('先從「開始」出發，它的時間是 0。', 'We begin with "Start", whose time is 0.', 'まず「開始」から始めます。時刻は 0 です。')
          : V.L(`先處理起點 ${name(u)}，d[${name(u)}] = 0。`, `First, handle the source ${name(u)}: d[${name(u)}] = 0.`, `まず始点 ${name(u)} を処理します。d[${name(u)}] = 0 です。`);
      } else if (maxMode) {
        intro = V.L(`輪到「${name(u)}」：它要等的工作都已經處理過了，所以它最早第 ${fmt(d[u])} 天可以開工，這個數字不會再變。`,
          `Next up is "${name(u)}". Every task it waits for has been handled, so it can start on day ${fmt(d[u])} at the earliest, and this number won't change again.`,
          `「${name(u)}」の番です：待つべき作業はすべて処理済みなので、いちばん早くて ${fmt(d[u])} 日目に始められます。この数字はもう変わりません。`);
      } else {
        intro = V.L(`輪到 ${name(u)}：排在它前面的點都處理完了，所有可能通往 ${name(u)} 的邊也都鬆弛過了，所以 d[${name(u)}] = ${fmt(d[u])} 已經是最終答案。`,
          `Now it's ${name(u)}'s turn: every vertex before it has been processed, and every edge that could lead into ${name(u)} has already been relaxed, so d[${name(u)}] = ${fmt(d[u])} is final.`,
          `${name(u)} の番です：前に並ぶ頂点はすべて処理済みで、${name(u)} に入ってくる可能性のある辺もすべて緩和済みなので、d[${name(u)}] = ${fmt(d[u])} が最終的な答えです。`);
      }
      snap({ u, line: 9, msg: out.length
        ? V.L(`${intro}接著看從它出發的 ${out.length} 條邊。`, `${intro} Next, look at its ${out.length} outgoing ${plural(out.length, 'edge', 'edges')}.`, `${intro}次に、ここから出る ${out.length} 本の辺を見ます。`)
        : V.L(`${intro}它沒有往外的邊。`, `${intro} It has no outgoing edges.`, `${intro}ここから出る辺はありません。`) });
      finished[u] = true;
      for (const [[, v, w], e] of out) {
        const cand = d[u] + w, old = d[v];
        const better = maxMode ? cand > old : cand < old;
        if (better) { d[v] = cand; pi[v] = u; piEdge[v] = e; }
        let msg;
        if (maxMode) {
          msg = (u === s
            ? V.L(`看「${name(u)} → ${name(v)}」：「${name(v)}」不用等任何工作，第 0 天就可以開工。`,
              `Look at "${name(u)} → ${name(v)}": "${name(v)}" doesn't wait for any task, so it can start on day 0.`,
              `「${name(u)} → ${name(v)}」を見ます：「${name(v)}」は何も待たなくてよいので、0 日目に始められます。`)
            : V.L(`看「${name(u)} → ${name(v)}」：「${name(u)}」第 ${fmt(d[u])} 天開工、要做 ${w} 天，所以「${name(v)}」最早要等到第 ${fmt(d[u])} + ${w} = ${fmt(cand)} 天。`,
              `Look at "${name(u)} → ${name(v)}": "${name(u)}" starts on day ${fmt(d[u])} and takes ${w} ${plural(w, 'day', 'days')}, so "${name(v)}" can start on day ${fmt(d[u])} + ${w} = ${fmt(cand)} at the earliest.`,
              `「${name(u)} → ${name(v)}」を見ます：「${name(u)}」は ${fmt(d[u])} 日目に始まって ${w} 日かかるので、「${name(v)}」は早くても ${fmt(d[u])} + ${w} = ${fmt(cand)} 日目まで待つことになります。`))
            + (better
              ? V.L(`這比原本記錄的 ${fmt(old)} 還晚，改成 ${fmt(cand)}。`, ` That is later than the recorded ${fmt(old)}, so change it to ${fmt(cand)}.`, `これは記録してある ${fmt(old)} より遅いので、${fmt(cand)} に変えます。`)
              : V.L(`沒有比原本記錄的 ${fmt(old)} 晚，不用改。`, ` That is not later than the recorded ${fmt(old)}, so no change.`, `記録してある ${fmt(old)} より遅くはないので、変更はいりません。`));
        } else {
          msg = V.L(`看 ${name(u)} → ${name(v)}：${fmt(d[u])} + ${par(w)} = ${fmt(cand)}，`, `Look at ${name(u)} → ${name(v)}: ${fmt(d[u])} + ${par(w)} = ${fmt(cand)}, `, `${name(u)} → ${name(v)} を見ます：${fmt(d[u])} + ${par(w)} = ${fmt(cand)} は、`)
            + (better
              ? V.L(`比 d[${name(v)}] = ${fmt(old)} 小，更新 d[${name(v)}] = ${fmt(cand)}，π[${name(v)}] = ${name(u)}。`,
                `which is less than d[${name(v)}] = ${fmt(old)}, so update d[${name(v)}] = ${fmt(cand)} and π[${name(v)}] = ${name(u)}.`,
                `d[${name(v)}] = ${fmt(old)} より小さいので、d[${name(v)}] = ${fmt(cand)}、π[${name(v)}] = ${name(u)} に更新します。`)
              : V.L(`沒有比 d[${name(v)}] = ${fmt(old)} 小，不用改。`, `which is not less than d[${name(v)}] = ${fmt(old)}, so no change.`, `d[${name(v)}] = ${fmt(old)} より小さくないので、変更はいりません。`));
        }
        snap({ u, e, changed: better, line: better ? 14 : 13, msg });
      }
    }

    if (maxMode) {
      const end = n - 1, nodes = [end], es = [];
      for (let v = end; pi[v] >= 0; v = pi[v]) { nodes.push(pi[v]); es.push(piEdge[v]); }
      pathMark = { nodes, edges: es };
      const back = nodes.map(name).join(' ← ');
      const off = sc.nodes.map((x, k) => k).filter((k) => !nodes.includes(k)).map(name);
      snap({ line: 16, msg: V.L(`全部完成！「結束」的時間是 ${fmt(d[end])}，代表整個活動最快 ${fmt(d[end])} 天可以完成。從結束沿著「要等誰」往回走：${back}。這條最長的路就是關鍵路徑（critical path），路上任何一件工作延誤一天，整個活動就跟著延誤一天；不在路上的${off.join('、')}則有一些餘裕。`,
        `All done! "End" is at time ${fmt(d[end])}, so the whole event can be finished in ${fmt(d[end])} days at the earliest. Walk back from End along "Waits for": ${back}. This longest path is the critical path: if any task on it slips by one day, the whole event slips by one day. The tasks that are not on it (${andList(off)}) have some slack.`,
        `すべて完了！「終了」の時刻は ${fmt(d[end])} なので、イベント全体は最短 ${fmt(d[end])} 日で終わります。終了から「待つ相手」をたどって戻ると、${back} となります。このいちばん長い道がクリティカルパス（critical path）で、この道の作業が 1 日遅れると、イベント全体も 1 日遅れます。道から外れている${off.join('、')}には少し余裕があります。`) });
    } else {
      const reach = order.filter((v) => d[v] !== INF);
      const summary = reach.map((v) => `${name(v)} ${fmt(d[v])}`).join(sep());
      const none = order.filter((v) => d[v] === INF).map(name);
      snap({ line: 16, msg: V.L(`完成！每個點、每條邊都只看了一次，總共是 O(V + E)。從 ${name(s)} 出發的最短距離：${summary}${none.length ? `；${none.join('、')} 走不到，維持 ∞` : ''}。就算有負的邊，只要圖裡沒有環，照拓撲順序做一遍就對了。`,
        `Done! Each vertex and each edge was looked at only once, so the total is O(V + E). Shortest distances from ${name(s)}: ${summary}${none.length ? `; ${andList(none)} can't be reached and ${plural(none.length, 'stays', 'stay')} at ∞` : ''}. Even with negative edges, as long as the graph has no cycle, one pass in topological order gets everything right.`,
        `完了！どの頂点もどの辺も 1 回しか見ていないので、全体で O(V + E) です。${name(s)} からの最短距離は ${summary} です${none.length ? `（${none.join('、')} には行けないので ∞ のまま）` : ''}。負の辺があっても、閉路さえなければトポロジカル順序で 1 回処理するだけで正しい答えが出ます。`) });
    }
    return F;
  }

  function setupDag(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), mDiv = V.el('div');
    stage.append(gDiv, mDiv);
    V.legend(fig, [
      ['pivot', V.L('起點', 'Source', '始点')], ['current', V.L('正在處理的點', 'Vertex being processed', '処理中の頂点')], ['done', V.L('已經處理完', 'Already processed', '処理済み')],
      ['active', V.L('正在看的邊', 'Edge being examined', '見ている辺')], ['tree', V.L('目前的 π', 'Current π', '現在の π')], ['path', V.L('關鍵路徑', 'Critical path', 'クリティカルパス')],
      ['changed', V.L('剛剛更新的值', 'Value just updated', 'いま更新された値')],
    ]);
    let drawGraph = () => {};
    const drawTable = V.matrix(mDiv, { corner: '', caption: V.L('依照拓撲順序排好的表格', 'The table, arranged in topological order', 'トポロジカル順序に並べた表') });
    const player = new V.Player(fig, (f) => { drawGraph(f); drawTable(f); });
    const scene = V.el('select');
    Object.keys(DAG_SCENES).forEach((k) => {
      const o = V.el('option', null, DAG_SCENES[k].title);
      o.value = k;
      scene.append(o);
    });
    const start = V.el('select');
    DAG_SCENES.general.nodes.forEach((x, k) => {
      const o = V.el('option', null, x.label);
      o.value = String(k);
      start.append(o);
    });
    const startField = V.field(V.L('起點', 'Source', '始点'), start);
    const run = () => {
      const key = scene.value;
      startField.hidden = key !== 'general';
      drawGraph = V.graph(gDiv, specOf(DAG_SCENES[key], false));
      player.load(dagFrames(key, key === 'general' ? +start.value : null));
    };
    scene.addEventListener('change', run);
    start.addEventListener('change', run);
    player.extra.append(V.field(V.L('情境', 'Scenario', '場面'), scene), startField);
    run();
  }

  /* ================================================================== */
  V.register('ch22-relax', setupRelax, () => [relaxFrames([]), relaxFrames(RX_PATH_DEMO), relaxFrames([3, 2, 1, 4, 0])]);
  V.register('ch22-bellman-ford', setupBellmanFord, () => {
    const out = [];
    Object.keys(BF_CHOICES).forEach((choice) => {
      [false, true].forEach((extra) => {
        [false, true].forEach((byRound) => {
          [true, false].forEach((early) => out.push(bfFrames({ choice, extra, byRound, early })));
        });
      });
    });
    return out;
  });
  V.register('ch22-dag', setupDag, () => [0, 1, 2, 3, 4, 5].map((s) => dagFrames('general', s)).concat([dagFrames('project')]));

  // 給離線檢查用：讓 tools/check_viz.py 之外的測試也能直接呼叫
  V._ch22 = { relaxFrames, bfFrames, dagFrames };
})();
