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
  const nameOf = (sc) => (k) => sc.nodes[k].label;
  /** 句子裡的點名稱：英文字母前後留空白，中文名稱加上「」。多出來的空白最後由 tidy 收掉。 */
  const sayOf = (sc) => (k) => (/[\u3400-\u9fff]/.test(sc.nodes[k].label) ? `「${sc.nodes[k].label}」` : ` ${sc.nodes[k].label} `);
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
    aria: '一張有四個點、五條有向邊的小圖，起點是 S',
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
        rowLabels: ['d（目前的估計）', 'δ（真正的答案）', 'π（從哪裡來）'],
        colLabels: sc.nodes.map((x) => x.label),
      });
    };

    snap({
      line: 0,
      msg: '圓圈旁邊的小字是目前的估計值 d。一開始我們只確定 d[S] = 0，其他點都還不知道怎麼去，先寫成 ∞。用下面的按鈕挑一條邊來鬆弛，順序完全由你決定。',
    });
    seq.forEach((e, step) => {
      const [u, v, w] = sc.edges[e];
      const label = `${name(u)} → ${name(v)}`;
      if (d[u] === INF) {
        snap({ e, line: 2, msg: `第 ${step + 1} 次：鬆弛 ${label}。d[${name(u)}] 還是 ∞，也就是說我們還不知道怎麼走到 ${name(u)}，從它出發什麼也改不了，所以這次不改任何東西。` });
        return;
      }
      const cand = d[u] + w, old = d[v];
      if (cand < old) {
        d[v] = cand;
        pi[v] = u;
        piEdge[v] = e;
        let tail;
        if (d[v] === delta[v]) tail = `現在 d[${name(v)}] 已經等於真正的最短距離 ${fmt(delta[v])}，之後不管再鬆弛哪一條邊，它都不會再變了。`;
        else tail = `不過真正的最短距離是 ${fmt(delta[v])}，d[${name(v)}] 還比它大，表示還有更好的路沒有被發現。`;
        snap({
          e, changed: true, line: 3,
          msg: `第 ${step + 1} 次：鬆弛 ${label}。d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)}，比原本的 d[${name(v)}] = ${fmt(old)} 小，所以把 d[${name(v)}] 改成 ${fmt(cand)}，並記下 π[${name(v)}] = ${name(u)}。${tail}`,
        });
      } else {
        snap({
          e, line: 2,
          msg: `第 ${step + 1} 次：鬆弛 ${label}。d[${name(u)}] + ${w} = ${fmt(d[u])} + ${w} = ${fmt(cand)}，沒有比目前的 d[${name(v)}] = ${fmt(old)} 小，所以什麼都不改。鬆弛只會讓估計值變小，永遠不會讓它變大。`,
        });
      }
    });
    if (seq.length) {
      const all = d.every((x, k) => x === delta[k]);
      const wrongs = d.map((x, k) => k).filter((k) => d[k] !== delta[k]).map(name);
      snap({
        line: 0,
        msg: all
          ? `目前做了 ${seq.length} 次鬆弛，每個點的估計值都等於真正的最短距離了。仔細看：過程中 d 從來沒有比 δ 小過，這就是「上界性質」；而只要最短路徑上的邊依照順序被鬆弛過，答案就一定會出現。`
          : `目前做了 ${seq.length} 次鬆弛，${wrongs.join('、')} 的估計值還比真正的答案大。不過不管你怎麼挑，d 都不會比 δ 小，這就是「上界性質」。試著沿著 S → B → A → T 的順序鬆弛看看吧。`,
      });
    }
    return F;
  }

  function setupRelax(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), mDiv = V.el('div');
    stage.append(gDiv, mDiv);
    V.legend(fig, [['current', '邊的起點 u'], ['compare', '邊的終點 v'], ['active', '正在鬆弛的邊'], ['tree', '目前的 π'], ['done', '估計值已經等於答案'], ['changed', '剛剛變小的值']]);
    const drawGraph = V.graph(gDiv, specOf(RX, false));
    const drawTable = V.matrix(mDiv, { corner: '', caption: '每個點目前的估計值、真正的答案，以及從哪裡來' });
    const player = new V.Player(fig, (f) => { drawGraph(f); drawTable(f); }, { speed: 1 });
    let seq = [];
    const show = (toEnd) => {
      player.load(relaxFrames(seq));
      if (toEnd) player.go(player.frames.length - 1);
    };
    const name = nameOf(RX);
    RX.edges.forEach(([u, v, w], e) => {
      player.extra.append(V.button(`鬆弛 ${name(u)} → ${name(v)}`, () => { seq.push(e); show(true); }));
    });
    player.extra.append(
      V.button('示範：沿著最短路徑的順序', () => { seq = RX_PATH_DEMO.slice(); show(false); }),
      V.button('隨便亂鬆弛 6 次', () => {
        seq = [];
        for (let k = 0; k < 6; k++) seq.push(V.rand(0, RX.edges.length - 1));
        show(false);
      }),
      V.button('清空重來', () => { seq = []; show(false); }),
    );
    show(false);
  }

  /* ================================================================== */
  /* 2. Bellman–Ford                                                      */
  /* ================================================================== */
  const BF_SCENES = {
    map: {
      width: 560, height: 300,
      aria: '一張有六個點的有向圖，有些邊的長度是負的',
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
      extraName: '加上 D → A（−2），做出負環',
      source: 0,
    },
    plan: {
      width: 460, height: 300, r: 22,
      aria: '差分約束的約束圖：一個虛擬起點 v₀ 和四件工作',
      nodes: [
        { label: 'v₀', x: 60, y: 150 },
        { label: '場佈', x: 220, y: 60 },
        { label: '彩排', x: 380, y: 60 },
        { label: '海報', x: 220, y: 240 },
        { label: '演出', x: 380, y: 240 },
      ],
      edges: [[2, 1, -1], [2, 4, 3], [4, 2, -1, 26], [4, 3, -4], [3, 1, 2], [1, 4, 5], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0]],
      extra: [3, 4, 3, 26],
      extraName: '加上「演出 − 海報 ≤ 3」，做出矛盾',
      source: 0,
      dayPlan: true,
    },
  };
  const BF_CHOICES = {
    unlucky: { scene: 'map', order: [7, 6, 5, 3, 4, 2, 0, 1], title: '小地圖：不湊巧的檢查順序' },
    lucky: { scene: 'map', order: [0, 1, 2, 4, 3, 5, 6, 7], title: '小地圖：順著路走的檢查順序' },
    plan: { scene: 'plan', order: [6, 7, 8, 9, 0, 1, 2, 3, 4, 5], title: '差分約束：社團成果展排程' },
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
    const rowLabels = ['開始'];
    for (let r = 1; r < n; r++) rowLabels.push(`第 ${r} 輪`);
    rowLabels.push('檢查');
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
        rowLabels, colLabels: sc.nodes.map((x) => x.label),
      });
    };
    const edgeText = (e) => `${name(edges[e][0])} → ${name(edges[e][1])}`;

    snap({
      row: 0, line: 4,
      msg: `起點${say(s)}的距離是 0，其他點先寫成 ∞。Bellman–Ford 每一輪都把全部 ${edges.length} 條邊依照固定的順序檢查一次，最多做 V − 1 = ${n - 1} 輪。這次的順序是：${order.map(edgeText).join('、')}。`,
    });

    let stoppedAt = 0;
    for (let r = 1; r < n; r++) {
      const before = d.slice();
      const touched = [];
      const via = {};
      if (!opt.byRound) snap({ row: r, line: 5, msg: `第 ${r} 輪開始：照同樣的順序，把 ${edges.length} 條邊從頭到尾再檢查一次。` });
      for (const e of order) {
        const [u, v, w] = edges[e];
        const label = edgeText(e);
        if (d[u] === INF) {
          if (!opt.byRound) snap({ row: r, e, line: 8, msg: `檢查 ${label}：d[${name(u)}] 還是 ∞，目前還不知道怎麼走到${say(u)}，從它出發什麼也改不了。` });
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
            snap({ row: r, e, marks: [v], line: 9, msg: `檢查 ${label}：d[${name(u)}] + ${par(w)} = ${fmt(d[u])} + ${par(w)} = ${fmt(cand)}，比 d[${name(v)}] = ${fmt(old)} 小，所以更新 d[${name(v)}] = ${fmt(cand)}，π[${name(v)}] = ${name(u)}。` });
          }
        } else if (!opt.byRound) {
          snap({ row: r, e, line: 8, msg: `檢查 ${label}：${fmt(d[u])} + ${par(w)} = ${fmt(cand)}，沒有比 d[${name(v)}] = ${fmt(old)} 小，不用改。` });
        }
      }
      stoppedAt = r;
      if (touched.length) {
        const list = touched.map((v) => `${say(v)}從 ${fmt(before[v])} 變成 ${fmt(d[v])}（經過 ${via[v]}）`).join('、');
        snap({
          row: r, marks: touched, lit: touched, line: 7,
          msg: `第 ${r} 輪結束：${list}。到這裡為止，所有「最多走 ${r} 條邊」的路線都已經被考慮過了，d 不會比其中任何一條還長。`,
        });
      } else {
        const tail = opt.early
          ? `既然這一輪什麼都沒有變，之後的每一輪也只會做一樣的檢查、一樣什麼都不改，所以可以提早結束，省下後面 ${n - 1 - r} 輪。`
          : '這一輪什麼都沒有變。我們沒有開啟「提早結束」，所以還是會老老實實地把剩下的輪數跑完。';
        snap({ row: r, line: opt.early ? 13 : 12, msg: `第 ${r} 輪結束：這一輪沒有任何一個點的距離變小。${tail}` });
        if (opt.early) break;
      }
    }

    // 最後再檢查一次：還能鬆弛的話，就有負環
    let bad = -1;
    for (const e of order) {
      const [u, v, w] = edges[e];
      if (d[u] + w < d[v]) { bad = e; break; }
      if (!opt.byRound && stoppedAt === n - 1) {
        snap({ line: 15, e, msg: `再檢查一次 ${edgeText(e)}：${fmt(d[u])} + ${par(w)} = ${fmt(d[u] + w)}，沒有比 d[${name(v)}] = ${fmt(d[v])} 小，很好。` });
      }
    }
    if (bad < 0) {
      const summary = sc.nodes.map((x, k) => `${x.label} ${fmt(d[k])}`).join('、');
      let note = '';
      if (sc.dayPlan) {
        const low = Math.min(...d.slice(1));
        const plan = d.map((x, k) => [k, x - low]).slice(1).sort((a, b) => a[1] - b[1]);
        note = `把 d 當成日期：${sc.nodes.slice(1).map((x, k) => `${x.label} ${fmt(d[k + 1])}`).join('、')}。全部加上 ${-low}，就得到從第 0 天開始的排程：${plan.map(([k, day]) => `${name(k)}第 ${day} 天`).join('、')}，每一條約束都滿足。`;
      }
      const why = stoppedAt < n - 1
        ? `因為第 ${stoppedAt} 輪已經沒有任何變化，每一條邊都滿足 d[v] ≤ d[u] + w，所以一定沒有負環。`
        : '最後再把每條邊檢查一次，沒有任何一條還能讓距離變小，所以沒有負環。';
      snap({ line: 17, msg: `${why}最短距離是 ${summary}。把每個點的 π（圖例裡的「目前的 π」）連起來，就是一棵最短路徑樹。${note}` });
      return F;
    }

    const [u, v, w] = edges[bad];
    const old = d[v];
    d[v] = d[u] + w;
    pi[v] = u;
    piEdge[v] = bad;
    snap({
      row: n, e: bad, marks: [v], markState: 'bad', line: 16,
      msg: `做完 ${n - 1} 輪之後，${edgeText(bad)} 竟然還能讓 d[${name(v)}] 從 ${fmt(old)} 變成 ${fmt(d[v])}。如果圖裡沒有負環，${n - 1} 輪一定已經夠了，所以這代表起點走得到一個負環。`,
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
      ? '換成排程的語言，就是這幾條約束彼此矛盾：不管日期怎麼排，都不可能同時滿足它們。'
      : '每多繞一圈，距離就再少一點，「最短距離」根本不存在。';
    snap({
      row: n, marks: [v], markState: 'bad', line: 16,
      msg: `沿著 π 往回找，找到了這個環：${path}，總長度是 ${sum} = ${fmt(total)}，是負的。${note}Bellman–Ford 只能誠實地回報：有負環。`,
    });
    return F;
  }

  function setupBellmanFord(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), mDiv = V.el('div');
    stage.append(gDiv, mDiv);
    V.legend(fig, [['pivot', '起點'], ['current', '邊的起點 u'], ['compare', '邊的終點 v'], ['active', '正在檢查的邊'], ['tree', '目前的 π'], ['changed', '剛剛變小的距離'], ['bad', '負環']]);
    let drawGraph = () => {};
    const drawTable = V.matrix(mDiv, { corner: '', caption: '每一輪結束時的 d（目前這一輪會跟著更新）' });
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
    [['edge', '一條邊一步'], ['round', '一整輪一步']].forEach(([v, t]) => {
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
    player.extra.append(V.field('情境', choice), V.field('每一步看', step), extraField, V.field('提早結束', early));
    run();
  }

  /* ================================================================== */
  /* 3. DAG 上的最短路徑／關鍵路徑                                        */
  /* ================================================================== */
  const DAG_SCENES = {
    general: {
      title: '一般的 DAG（有負的邊）',
      width: 480, height: 300, mode: 'min',
      aria: '一張有六個點的有向無環圖，有兩條邊的長度是負的',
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
      title: '專案排程：找關鍵路徑',
      width: 590, height: 320, r: 22, mode: 'max',
      aria: '社團成果展的工作流程圖：每個點是一件工作，箭頭代表先後順序',
      nodes: [
        { label: '開始', x: 45, y: 160 },
        { label: '場地', x: 165, y: 55 },
        { label: '定題', x: 165, y: 225 },
        { label: '講稿', x: 295, y: 140 },
        { label: '海報', x: 295, y: 265 },
        { label: '彩排', x: 425, y: 60 },
        { label: '傳單', x: 425, y: 255 },
        { label: '結束', x: 545, y: 160 },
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
        rowLabels: maxMode ? ['最早開工', '要等誰'] : ['d', 'π'],
        colLabels: order.map(name),
      });
    };

    if (maxMode) {
      snap({ line: 0, msg: '每個點是一件工作，箭頭「u → v」代表 v 要等 u 做完才能開始，箭頭上的數字是 u 需要的天數。我們想知道每件工作最早什麼時候可以開工，以及整個活動最快幾天能完成。' });
    } else {
      snap({ line: 0, msg: `這是一張有向無環圖（DAG）：沿著箭頭走，永遠不會繞回原來的地方。邊的長度可以是負的（C → D 是 −2、E → F 是 −3）。我們要找從 ${name(s)} 出發，到每個點的最短距離。` });
    }
    snap({ line: 5, msg: `第一步先做拓撲排序，把點排成一列，讓每一條邊都從左邊指向右邊：${order.map(name).join('、')}。下面表格的欄位就是照這個順序排的。` });
    d[s] = 0;
    snap({
      line: 8,
      msg: maxMode
        ? '「開始」的時間是 0。其他工作先寫成 −∞，意思是「還不知道最早什麼時候能開工」。因為要找的是「最晚的那個限制」，所以比較的時候改成取比較大的那一個。'
        : `d[${name(s)}] = 0，其他點先寫成 ∞，表示還不知道怎麼走過去。`,
    });

    for (const u of order) {
      const out = sc.edges.map((e, k) => [e, k]).filter(([e]) => e[0] === u);
      if (d[u] === START) {
        snap({ u, line: 11, msg: `輪到 ${name(u)}：d[${name(u)}] 還是 ∞，代表從 ${name(s)} 根本走不到 ${name(u)}（它在拓撲順序裡排在起點前面，或是沒有路通過來），從它出發的邊都不用看。` });
        finished[u] = true;
        continue;
      }
      let intro;
      if (u === s) intro = maxMode ? '先從「開始」出發，它的時間是 0。' : `先處理起點 ${name(u)}，d[${name(u)}] = 0。`;
      else if (maxMode) intro = `輪到「${name(u)}」：它要等的工作都已經處理過了，所以它最早第 ${fmt(d[u])} 天可以開工，這個數字不會再變。`;
      else intro = `輪到 ${name(u)}：排在它前面的點都處理完了，所有可能通往 ${name(u)} 的邊也都鬆弛過了，所以 d[${name(u)}] = ${fmt(d[u])} 已經是最終答案。`;
      snap({ u, line: 9, msg: out.length ? `${intro}接著看從它出發的 ${out.length} 條邊。` : `${intro}它沒有往外的邊。` });
      finished[u] = true;
      for (const [[, v, w], e] of out) {
        const cand = d[u] + w, old = d[v];
        const better = maxMode ? cand > old : cand < old;
        if (better) { d[v] = cand; pi[v] = u; piEdge[v] = e; }
        let msg;
        if (maxMode) {
          msg = (u === s
            ? `看「${name(u)} → ${name(v)}」：「${name(v)}」不用等任何工作，第 0 天就可以開工。`
            : `看「${name(u)} → ${name(v)}」：「${name(u)}」第 ${fmt(d[u])} 天開工、要做 ${w} 天，所以「${name(v)}」最早要等到第 ${fmt(d[u])} + ${w} = ${fmt(cand)} 天。`)
            + (better ? `這比原本記錄的 ${fmt(old)} 還晚，改成 ${fmt(cand)}。` : `沒有比原本記錄的 ${fmt(old)} 晚，不用改。`);
        } else {
          msg = `看 ${name(u)} → ${name(v)}：${fmt(d[u])} + ${par(w)} = ${fmt(cand)}，`
            + (better ? `比 d[${name(v)}] = ${fmt(old)} 小，更新 d[${name(v)}] = ${fmt(cand)}，π[${name(v)}] = ${name(u)}。` : `沒有比 d[${name(v)}] = ${fmt(old)} 小，不用改。`);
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
      snap({ line: 16, msg: `全部完成！「結束」的時間是 ${fmt(d[end])}，代表整個活動最快 ${fmt(d[end])} 天可以完成。從結束沿著「要等誰」往回走：${back}。這條最長的路就是關鍵路徑（critical path），路上任何一件工作延誤一天，整個活動就跟著延誤一天；不在路上的${off.join('、')}則有一些餘裕。` });
    } else {
      const reach = order.filter((v) => d[v] !== INF);
      const summary = reach.map((v) => `${name(v)} ${fmt(d[v])}`).join('、');
      const none = order.filter((v) => d[v] === INF).map(name);
      snap({ line: 16, msg: `完成！每個點、每條邊都只看了一次，總共是 O(V + E)。從 ${name(s)} 出發的最短距離：${summary}${none.length ? `；${none.join('、')} 走不到，維持 ∞` : ''}。就算有負的邊，只要圖裡沒有環，照拓撲順序做一遍就對了。` });
    }
    return F;
  }

  function setupDag(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), mDiv = V.el('div');
    stage.append(gDiv, mDiv);
    V.legend(fig, [['pivot', '起點'], ['current', '正在處理的點'], ['done', '已經處理完'], ['active', '正在看的邊'], ['tree', '目前的 π'], ['path', '關鍵路徑'], ['changed', '剛剛更新的值']]);
    let drawGraph = () => {};
    const drawTable = V.matrix(mDiv, { corner: '', caption: '依照拓撲順序排好的表格' });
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
    const startField = V.field('起點', start);
    const run = () => {
      const key = scene.value;
      startField.hidden = key !== 'general';
      drawGraph = V.graph(gDiv, specOf(DAG_SCENES[key], false));
      player.load(dagFrames(key, key === 'general' ? +start.value : null));
    };
    scene.addEventListener('change', run);
    start.addEventListener('change', run);
    player.extra.append(V.field('情境', scene), startField);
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
