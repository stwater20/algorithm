/*
 * 第 24 章 最大流：互動圖解
 *   ch24-edmonds-karp   Edmonds–Karp 一步一步：在殘餘網路上用 BFS 找增廣路徑、找出瓶頸、更新流量，
 *                       最後揭曉「從 s 還走得到的點」所形成的最小割
 *   ch24-cut-explorer   自己切切看：點選節點，把它們分到 S 或 T 兩邊，看看割的容量，親手找出最小割
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用：幾張小小的網路                                                 */
  /* ------------------------------------------------------------------ */
  const W = 580, H = 300;
  const POS6 = [
    { id: 's', x: 50, y: 150 }, { id: 'A', x: 205, y: 62 }, { id: 'B', x: 205, y: 238 },
    { id: 'C', x: 375, y: 62 }, { id: 'D', x: 375, y: 238 }, { id: 't', x: 530, y: 150 },
  ];
  // 慣例：nodes 的第一個是源點 s，最後一個是匯點 t。edges：[起點, 終點, 容量]，順序就是 BFS 檢查的順序。
  const NETS = {
    city: {
      title: '城市供水網',
      nodes: POS6,
      edges: [['s', 'A', 8], ['s', 'B', 10], ['A', 'D', 7], ['A', 'C', 10], ['B', 'D', 9], ['C', 't', 7], ['D', 't', 11], ['D', 'C', 3]],
    },
    undo: {
      title: '需要退回的例子',
      note: '回頭看看第 2 輪：如果不允許把 A→D 的水退回去，第一條路一旦占住 A→D，就再也送不出更多的水，只會停在 5。',
      nodes: POS6,
      edges: [['s', 'A', 5], ['s', 'B', 4], ['A', 'D', 5], ['A', 'C', 6], ['B', 'D', 6], ['C', 't', 6], ['D', 't', 5]],
    },
    trap: {
      title: '亂選路徑會很慢的例子',
      note: '這裡 BFS 只花了 2 輪。如果改成隨便挑路徑，又每次都剛好挑到經過中間那條容量 1 的管子（或把它退回）的路，每輪只能多送 1，就得做 200 輪。',
      nodes: [{ id: 's', x: 50, y: 150 }, { id: 'A', x: 290, y: 62 }, { id: 'B', x: 290, y: 238 }, { id: 't', x: 530, y: 150 }],
      edges: [['s', 'A', 100], ['s', 'B', 100], ['A', 'B', 1], ['A', 't', 100], ['B', 't', 100]],
    },
  };

  /** 產生一張隨機的小網路（rand(lo, hi) 是整數亂數）。結構固定是 s → 兩個點 → 兩個點 → t，再加幾條斜線或直線。 */
  function randomNet(rand) {
    const c = () => rand(2, 12);
    const edges = [['s', 'A', c()], ['s', 'B', c()]];
    const ab = rand(0, 2);
    if (ab === 1) edges.push(['A', 'B', c()]);
    if (ab === 2) edges.push(['B', 'A', c()]);
    if (rand(0, 1)) edges.push(['A', 'D', c()]); else edges.push(['B', 'C', c()]);
    edges.push(['A', 'C', c()], ['B', 'D', c()]);
    const cd = rand(0, 2);
    if (cd === 1) edges.push(['C', 'D', c()]);
    if (cd === 2) edges.push(['D', 'C', c()]);
    edges.push(['C', 't', c()], ['D', 't', c()]);
    return { title: '隨機的網路', nodes: POS6, edges };
  }

  /** 固定種子的亂數，讓離線檢查每次都一樣。 */
  function seeded(seed) {
    let x = seed >>> 0;
    return (lo, hi) => {
      x = (x * 1664525 + 1013904223) >>> 0;
      return lo + (x % (hi - lo + 1));
    };
  }

  const specOf = (net, label) => ({
    width: W, height: H, directed: true, r: 21,
    nodes: net.nodes,
    edges: net.edges.map(([u, v, c]) => ({ u, v, w: c })),
    label,
  });

  /** 把網路整理成方便計算的樣子：每個點的鄰接串列裡放 [邊的編號, 是否為正方向]。 */
  function prepare(net) {
    const ids = net.nodes.map((p) => p.id);
    const at = {};
    ids.forEach((id, k) => { at[id] = k; });
    const ends = net.edges.map(([u, v]) => [at[u], at[v]]);
    const adj = ids.map(() => []);
    ends.forEach(([u, v], k) => { adj[u].push([k, true]); adj[v].push([k, false]); });
    return { ids, at, ends, adj, cap: net.edges.map((e) => e[2]), s: 0, t: ids.length - 1 };
  }

  /** 沿著邊 k 從某一端走到另一端時，殘餘網路裡還能送多少。 */
  const residual = (g, flow, k, forward) => (forward ? g.cap[k] - flow[k] : flow[k]);
  const other = (g, k, forward) => (forward ? g.ends[k][1] : g.ends[k][0]);

  /** 純粹計算：Edmonds–Karp 的最大流量，以及結束時從 s 走得到的點。 */
  function maxFlow(net) {
    const g = prepare(net), flow = g.cap.map(() => 0);
    let total = 0;
    for (;;) {
      const par = g.ids.map(() => null);
      par[g.s] = [-1];
      const q = [g.s];
      for (let h = 0; h < q.length && !par[g.t]; h++) {
        const u = q[h];
        g.adj[u].forEach(([k, fw]) => {
          const v = other(g, k, fw);
          if (!par[v] && residual(g, flow, k, fw) > 0) { par[v] = [u, k, fw]; q.push(v); }
        });
      }
      if (!par[g.t]) {
        const reach = g.ids.map((_, v) => !!par[v]);
        return { value: total, reach, flow };
      }
      let b = Infinity;
      for (let v = g.t; v !== g.s; v = par[v][0]) b = Math.min(b, residual(g, flow, par[v][1], par[v][2]));
      for (let v = g.t; v !== g.s; v = par[v][0]) flow[par[v][1]] += par[v][2] ? b : -b;
      total += b;
    }
  }

  /* ------------------------------------------------------------------ */
  /* 1. Edmonds–Karp 一步一步                                             */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（頁面上的 augment_once）：1 def、4 BFS 起點入佇列、6 從佇列取出、13 沒有增廣路徑、18 瓶頸、20 沿路更新
  function ekFrames(net) {
    const g = prepare(net), name = (v) => g.ids[v];
    const m = g.cap.length, flow = Array(m).fill(0), F = [];
    let total = 0;
    const edgeName = (k) => `${name(g.ends[k][0])}→${name(g.ends[k][1])}`;

    const labels = () => {
      const o = {};
      for (let k = 0; k < m; k++) o[k] = `${flow[k]}/${g.cap[k]}`;
      return o;
    };
    const balance = () => {
      const o = {};
      const inn = g.ids.map(() => 0), out = g.ids.map(() => 0);
      g.ends.forEach(([u, v], k) => { out[u] += flow[k]; inn[v] += flow[k]; });
      g.ids.forEach((id, v) => {
        if (v === g.s) o[v] = `送出 ${out[v]}`;
        else if (v === g.t) o[v] = `收到 ${inn[v]}`;
        else o[v] = `進 ${inn[v]}／出 ${out[v]}`;
      });
      return o;
    };
    const keyed = (obj) => { const o = {}; Object.keys(obj).forEach((v) => { o[name(+v)] = obj[v]; }); return o; };
    const snap = (o) => {
      const edge = {};
      for (let k = 0; k < m; k++) if (flow[k] === g.cap[k]) edge[k] = 'dim';
      Object.assign(edge, o.edge || {});
      F.push({ line: o.line, msg: o.msg, node: keyed(o.node || {}), nodeSub: keyed(o.sub || {}), edge, edgeLabel: labels(), total });
    };

    snap({
      line: 0,
      sub: balance(),
      msg: `這是「${net.title}」。左邊的 s 是源頭，右邊的 t 是終點，每條管子上的「0/容量」代表目前流了多少、最多能流多少。一開始所有管子都是空的。`,
    });
    snap({
      line: 1,
      sub: balance(),
      msg: 'Edmonds–Karp 的做法是：一次又一次地在「殘餘網路」上用 BFS 找一條從 s 到 t、而且經過的管子最少的路，沿著它多送一點水，直到再也找不到為止。',
    });

    for (let round = 1; ; round++) {
      // ---- BFS ----
      const par = g.ids.map(() => null), cap = g.ids.map(() => 0), state = {};
      par[g.s] = [-1];
      cap[g.s] = Infinity;
      const q = [g.s];
      state[g.s] = 'frontier';
      const subs = () => {
        const o = {};
        g.ids.forEach((_, v) => { if (par[v] && v !== g.s) o[v] = `可送 ${cap[v]}`; });
        return o;
      };
      snap({
        line: 4,
        node: { ...state },
        msg: round === 1
          ? '第 1 輪：從 s 出發做 BFS。殘餘網路的規則是：還沒滿的管子，可以順著方向再多送；已經有水的管子，可以逆著方向把水「退回去」。'
          : `第 ${round} 輪：目前總流量是 ${total}。再一次從 s 出發做 BFS，看看殘餘網路裡還有沒有路可以走到 t。`,
      });
      for (let h = 0; h < q.length && !par[g.t]; h++) {
        const u = q[h];
        state[u] = 'current';
        const found = [], notes = [], fresh = [], edge = {};
        g.adj[u].forEach(([k, fw]) => {
          const v = other(g, k, fw), r = residual(g, flow, k, fw);
          if (fw && r === 0 && !par[v]) {
            notes.push(`往 ${name(v)} 的管子已經滿了`);
            edge[k] = 'compare';
          }
          if (r > 0 && !par[v]) {
            par[v] = [u, k, fw];
            cap[v] = Math.min(cap[u], r);
            q.push(v);
            fresh.push(name(v));
            state[v] = 'frontier';
            edge[k] = fw ? 'compare' : 'swap';
            found.push(fw
              ? `往 ${name(v)} 還能再送 ${r}`
              : `可以把 ${edgeName(k)} 上的 ${r} 退回去，等於「改道」走到 ${name(v)}`);
          }
        });
        const here = u === g.s ? '從起點 s 開始' : `從佇列取出 ${name(u)}（沿著目前的路，最多能送 ${cap[u]} 到這裡）`;
        let msg;
        const tName = name(g.t);
        if (found.length) {
          const rest = fresh.filter((x) => x !== tName);
          const tail = !fresh.includes(tName)
            ? `新發現的點 ${fresh.join('、')} 排到佇列後面。`
            : rest.length
              ? `${rest.join('、')} 排到佇列後面，而且終點 t 也被發現了，這一輪的 BFS 可以停下來。`
              : '終點 t 被發現了，這一輪的 BFS 可以停下來。';
          msg = `${here}：${found.join('；')}${notes.length ? `；${notes.join('、')}` : ''}。${tail}`;
        } else {
          msg = `${here}：${notes.length ? `${notes.join('、')}，其他` : ''}相連的點不是已經去過，就是沒有剩下的空間，這裡沒有新的點可以加入。`;
        }
        snap({ line: 6, node: { ...state }, sub: subs(), edge, msg });
        state[u] = 'visited';
      }

      if (!par[g.t]) {
        const reach = g.ids.map((_, v) => !!par[v]);
        const S = g.ids.filter((_, v) => reach[v]);
        const node = {};
        g.ids.forEach((_, v) => { if (reach[v]) node[v] = 'visited'; });
        snap({
          line: 13,
          node,
          sub: balance(),
          msg: `佇列空了，BFS 卻沒有走到 t。從 s 出發，在殘餘網路裡只走得到 ${S.join('、')}。這代表已經沒有增廣路徑了。`,
        });
        snap({
          line: 13,
          node,
          sub: balance(),
          msg: `演算法結束，總流量是 ${total}。每個中間的點，流進來的水都等於流出去的水，s 送出的量和 t 收到的量一樣，都是 ${total}。`,
        });
        // ---- 最小割 ----
        const cutEdges = [], back = [], edge = {}, cutNode = {}, side = {};
        g.ids.forEach((_, v) => { cutNode[v] = reach[v] ? 'found' : ''; side[v] = reach[v] ? 'S' : 'T'; });
        g.ends.forEach(([u, v], k) => {
          if (reach[u] && !reach[v]) { edge[k] = 'bad'; cutEdges.push(k); }
          if (!reach[u] && reach[v]) back.push(k);
        });
        const sum = cutEdges.reduce((a, k) => a + g.cap[k], 0);
        const list = cutEdges.map((k) => `${edgeName(k)}（${g.cap[k]}）`).join('、');
        snap({
          line: 0,
          node: cutNode,
          sub: side,
          edge,
          msg: `揭曉最小割：把走得到的點 ${S.join('、')} 放在 S 這一邊，其他的點放在 T 那一邊。從 S 跨到 T 的管子是 ${list}，它們全都滿了，容量加起來 ${cutEdges.map((k) => g.cap[k]).join(' + ')} = ${sum}，正好等於總流量 ${total}。${back.length ? `從 T 指回 S 的管子（${back.map(edgeName).join('、')}）上都沒有水。` : ''}任何送水的方法都得穿過這幾條管子，所以不可能超過 ${sum}，我們找到的 ${total} 就是最大流。${net.note || ''}`,
        });
        return F;
      }

      // ---- 找到路徑：瓶頸 ----
      const steps = [];
      for (let v = g.t; v !== g.s; v = par[v][0]) steps.push([par[v][0], v, par[v][1], par[v][2]]);
      steps.reverse();
      const pathNode = {}, pathEdge = {};
      steps.forEach(([u, v, k, fw]) => { pathNode[u] = 'path'; pathNode[v] = 'path'; pathEdge[k] = fw ? 'path' : 'swap'; });
      const res = steps.map(([, , k, fw]) => residual(g, flow, k, fw));
      const b = Math.min(...res);
      const route = [name(g.s), ...steps.map(([, v]) => name(v))].join(' → ');
      const parts = steps.map(([, , k, fw], i) => (fw ? `${res[i]}` : `${res[i]}（退回 ${edgeName(k)}）`)).join('、');
      snap({
        line: 18,
        node: pathNode,
        edge: pathEdge,
        msg: `走到 t 了！沿著每個點記住的「我是從哪裡來的」往回找，得到增廣路徑 ${route}，一共 ${steps.length} 段。每一段還能多送的量是 ${parts}，最小的是 ${b}，這就是這條路的瓶頸。`,
      });

      // ---- 沿著路徑增加流量 ----
      const changed = {};
      const undone = [];
      steps.forEach(([, , k, fw]) => {
        flow[k] += fw ? b : -b;
        changed[k] = fw ? 'tree' : 'swap';
        if (!fw) undone.push(k);
      });
      const before = total;
      total += b;
      snap({
        line: 20,
        node: pathNode,
        sub: balance(),
        edge: changed,
        msg: undone.length
          ? `沿著這條路多送 ${b}：順方向的管子各加 ${b}，而 ${undone.map(edgeName).join('、')} 上原本的水退回了 ${b}。退回的水改走別的管子，空出來的位置剛好由新來的水補上，所以每個點依然「進多少、出多少」。總流量從 ${before} 變成 ${total}。`
          : `沿著這條路多送 ${b}：路上每一條管子的流量都加 ${b}，總流量從 ${before} 變成 ${total}。${steps.some(([, , k]) => flow[k] === g.cap[k]) ? '瓶頸那一段的管子現在滿了，下一輪就不能再順著它送水。' : ''}`,
      });
      if (round > 40) break; // 保險：小網路不會走到這裡
    }
    return F;
  }

  const EK_LEGEND = [
    ['current', '正在處理的點'], ['frontier', '在佇列裡等待'], ['visited', 'BFS 已經走過'],
    ['compare', '正在檢查的管子'], ['path', '增廣路徑'], ['swap', '逆著方向使用（把水退回）'],
    ['tree', '這一步流量增加的管子'], ['dim', '已經滿了的管子'], ['found', '最小割的 S 那一邊'], ['bad', '被最小割切斷的管子'],
  ];

  function setupEK(fig) {
    let stage = null, draw = null;
    const player = V.mount(fig, (st) => { stage = st; return (f) => { if (draw) draw(f); }; }, EK_LEGEND);
    const run = (net) => {
      draw = V.graph(stage, specOf(net, `${net.title}：一張有 ${net.nodes.length} 個點、${net.edges.length} 條有方向的管子的網路，管子上標著「流量/容量」`));
      player.load(ekFrames(net));
    };
    player.extra.append(
      V.button('城市供水網', () => run(NETS.city)),
      V.button('需要退回的例子', () => run(NETS.undo)),
      V.button('亂選路徑會很慢的例子', () => run(NETS.trap)),
      V.button('隨機產生一張網路', () => run(randomNet(V.rand))),
    );
    run(NETS.city);
  }

  /* ------------------------------------------------------------------ */
  /* 2. 自己切切看：割的容量                                              */
  /* ------------------------------------------------------------------ */
  function cutFrame(net, inS, best) {
    const g = prepare(net), name = (v) => g.ids[v];
    const node = {}, nodeSub = {}, edge = {}, edgeLabel = {};
    const S = [], T = [], cross = [], back = [];
    g.ids.forEach((id, v) => {
      node[id] = inS[v] ? 'found' : '';
      nodeSub[id] = inS[v] ? 'S' : 'T';
      (inS[v] ? S : T).push(id);
    });
    g.ends.forEach(([u, v], k) => {
      edgeLabel[k] = String(g.cap[k]);
      if (inS[u] && !inS[v]) { edge[k] = 'bad'; cross.push(k); }
      if (!inS[u] && inS[v]) { edge[k] = 'dim'; back.push(k); }
    });
    const capSum = cross.reduce((a, k) => a + g.cap[k], 0);
    const flowValue = maxFlow(net).value;
    const en = (k) => `${name(g.ends[k][0])}→${name(g.ends[k][1])}`;
    let msg = `S = {${S.join(', ')}}，T = {${T.join(', ')}}。從 S 跨到 T 的管子有 ${cross.map((k) => `${en(k)}（${g.cap[k]}）`).join('、')}，這個割的容量是 ${capSum}。`;
    if (back.length) msg += `從 T 指回 S 的 ${back.map(en).join('、')} 不算進容量，因為水不會沿著它從 S 流到 T。`;
    if (capSum === flowValue) msg += `這正好等於最大流 ${flowValue}，你找到一個最小割了！`;
    else msg += `最大流是 ${flowValue}，而 ${capSum} ≥ ${flowValue}：不管怎麼切，割的容量都不會比最大流小。`;
    if (best != null && best !== Infinity) msg += `（目前試過最小的割容量是 ${best}。）`;
    return { node, nodeSub, edge, edgeLabel, msg, cap: capSum, flow: flowValue };
  }

  /** 列舉所有「s 在 S、t 在 T」的切法，找出容量最小的那一個。 */
  function minCut(net) {
    const n = net.nodes.length;
    let best = null;
    for (let mask = 0; mask < 1 << (n - 2); mask++) {
      const inS = net.nodes.map((_, v) => (v === 0 ? true : v === n - 1 ? false : !!(mask & (1 << (v - 1)))));
      const f = cutFrame(net, inS);
      if (!best || f.cap < best.cap) best = { cap: f.cap, inS };
    }
    return best;
  }

  function setupCut(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['found', 'S 這一邊（和 s 同一邊）'], ['bad', '從 S 跨到 T 的管子（計入容量）'], ['dim', '從 T 指回 S 的管子（不計入）']]);
    const msg = fig.querySelector('.viz-msg');
    const extra = V.el('div', 'viz-extra');
    msg.after(extra);

    let net = NETS.city, inS = [], best = Infinity, draw = null, toggles = [];
    const render = () => {
      const f = cutFrame(net, inS, null);
      best = Math.min(best, f.cap);
      const shown = cutFrame(net, inS, best);
      draw(shown);
      msg.textContent = shown.msg;
      toggles.forEach(({ b, v }) => { b.textContent = `${net.nodes[v].id} 在 ${inS[v] ? 'S' : 'T'}（點一下換邊）`; });
    };
    const toggle = (v) => { inS[v] = !inS[v]; render(); };
    const load = (next) => {
      net = next;
      inS = net.nodes.map((_, v) => v === 0);
      best = Infinity;
      draw = V.graph(stage, specOf(net, `${net.title}：管子上標著容量。和 s 同一邊的點是 S，其他的是 T`));
      stage.querySelectorAll('g.node').forEach((g, v) => {
        if (v === 0 || v === net.nodes.length - 1) return;
        g.style.cursor = 'pointer';
        g.addEventListener('click', () => toggle(v));
      });
      toggles = net.nodes.map((p, v) => ({ v })).filter(({ v }) => v > 0 && v < net.nodes.length - 1);
      toggles.forEach((o) => { o.b = V.button('', () => toggle(o.v)); });
      extra.replaceChildren(
        ...toggles.map((o) => o.b),
        V.button('揭曉最小割', () => { inS = minCut(net).inS.slice(); render(); }),
        V.button('全部放回 T', () => { inS = net.nodes.map((_, v) => v === 0); render(); }),
        V.button('換一張隨機網路', () => load(randomNet(V.rand))),
        V.button('回到城市供水網', () => load(NETS.city)),
      );
      render();
    };
    load(NETS.city);
  }

  /* ------------------------------------------------------------------ */
  function ekSelftest() {
    const lists = [ekFrames(NETS.city), ekFrames(NETS.undo), ekFrames(NETS.trap)];
    for (let k = 1; k <= 12; k++) {
      const net = randomNet(seeded(k * 7919));
      const F = ekFrames(net);
      if (F[F.length - 1].total !== maxFlow(net).value) throw new Error('隨機網路的總流量不一致');
      lists.push(F);
    }
    if (lists[0][lists[0].length - 1].total !== 17) throw new Error('城市供水網的最大流應該是 17');
    if (lists[1][lists[1].length - 1].total !== 9) throw new Error('需要退回的例子，最大流應該是 9');
    if (lists[2][lists[2].length - 1].total !== 200) throw new Error('亂選路徑的例子，最大流應該是 200');
    return lists;
  }

  function cutSelftest() {
    const out = [];
    [NETS.city, NETS.undo, NETS.trap, randomNet(seeded(42)), randomNet(seeded(4242))].forEach((net) => {
      const n = net.nodes.length, F = [];
      for (let mask = 0; mask < 1 << (n - 2); mask++) {
        const inS = net.nodes.map((_, v) => (v === 0 ? true : v === n - 1 ? false : !!(mask & (1 << (v - 1)))));
        F.push(cutFrame(net, inS, mask ? 3 : Infinity));
      }
      const mc = minCut(net), mf = maxFlow(net).value;
      if (mc.cap !== mf) throw new Error(`最小割 ${mc.cap} 和最大流 ${mf} 不相等`);
      out.push(F);
    });
    return out;
  }

  V.register('ch24-edmonds-karp', setupEK, ekSelftest);
  V.register('ch24-cut-explorer', setupCut, cutSelftest);
})();
