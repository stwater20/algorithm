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
      title: V.L('城市供水網', 'City water network', '都市の水道網'),
      nodes: POS6,
      edges: [['s', 'A', 8], ['s', 'B', 10], ['A', 'D', 7], ['A', 'C', 10], ['B', 'D', 9], ['C', 't', 7], ['D', 't', 11], ['D', 'C', 3]],
    },
    undo: {
      title: V.L('需要退回的例子', 'Example that needs undoing', '水を戻す必要がある例'),
      note: V.L('回頭看看第 2 輪：如果不允許把 A→D 的水退回去，第一條路一旦占住 A→D，就再也送不出更多的水，只會停在 5。',
        'Look back at round 2: if the water on A→D could never be sent back, then once the first path took over A→D, no more water could get through, and the total would be stuck at 5.',
        '第 2 ラウンドを振り返ってみましょう。A→D の水を戻すことが許されなければ、最初の経路が A→D をふさいだ時点でそれ以上水を送れなくなり、5 で止まってしまいます。'),
      nodes: POS6,
      edges: [['s', 'A', 5], ['s', 'B', 4], ['A', 'D', 5], ['A', 'C', 6], ['B', 'D', 6], ['C', 't', 6], ['D', 't', 5]],
    },
    trap: {
      title: V.L('亂選路徑會很慢的例子', 'Example where careless path choices are slow', '経路を適当に選ぶと遅くなる例'),
      note: V.L('這裡 BFS 只花了 2 輪。如果改成隨便挑路徑，又每次都剛好挑到經過中間那條容量 1 的管子（或把它退回）的路，每輪只能多送 1，就得做 200 輪。',
        'Here BFS needed only 2 rounds. If paths were picked carelessly instead, and every time the chosen path happened to use the capacity-1 pipe in the middle (or send its water back), each round could add only 1, and it would take 200 rounds.',
        'ここでは BFS は 2 ラウンドで終わりました。もし経路を適当に選び、しかも毎回たまたま真ん中の容量 1 の管を通る（またはその水を戻す）経路を選んでしまうと、1 ラウンドで 1 しか増やせず、200 ラウンドもかかってしまいます。'),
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
    return { title: V.L('隨機的網路', 'Random network', 'ランダムなネットワーク'), nodes: POS6, edges };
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
        if (v === g.s) o[v] = V.L(`送出 ${out[v]}`, `sent ${out[v]}`, `送出 ${out[v]}`);
        else if (v === g.t) o[v] = V.L(`收到 ${inn[v]}`, `got ${inn[v]}`, `受取 ${inn[v]}`);
        else o[v] = V.L(`進 ${inn[v]}／出 ${out[v]}`, `in ${inn[v]} / out ${out[v]}`, `入 ${inn[v]}／出 ${out[v]}`);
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
      msg: V.L(`這是「${net.title}」。左邊的 s 是源頭，右邊的 t 是終點，每條管子上的「0/容量」代表目前流了多少、最多能流多少。一開始所有管子都是空的。`,
        `Network: ${net.title}. The s on the left is where the water comes from, and the t on the right is where it needs to go. Each pipe shows "0/capacity": how much is flowing now, and the most it can carry. At the start, every pipe is empty.`,
        `これは「${net.title}」です。左の s が水源、右の t が終点です。各管の「0/容量」は、いま流れている量と、流せる最大の量を表しています。最初はどの管も空っぽです。`),
    });
    snap({
      line: 1,
      sub: balance(),
      msg: V.L('Edmonds–Karp 的做法是：一次又一次地在「殘餘網路」上用 BFS 找一條從 s 到 t、而且經過的管子最少的路，沿著它多送一點水，直到再也找不到為止。',
        'Here is how Edmonds–Karp works: again and again, it runs BFS on the "residual network" to find a path from s to t that uses as few pipes as possible, then sends a little more water along it. It stops only when no such path is left.',
        'Edmonds–Karp のやり方はこうです。「残余ネットワーク」の上で BFS を使って、s から t まで、通る管がいちばん少ない経路を探し、そこに水を少し多く流します。これを、経路が見つからなくなるまで何度も繰り返します。'),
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
        g.ids.forEach((_, v) => { if (par[v] && v !== g.s) o[v] = V.L(`可送 ${cap[v]}`, `up to ${cap[v]}`, `最大 ${cap[v]}`); });
        return o;
      };
      snap({
        line: 4,
        node: { ...state },
        msg: round === 1
          ? V.L('第 1 輪：從 s 出發做 BFS。殘餘網路的規則是：還沒滿的管子，可以順著方向再多送；已經有水的管子，可以逆著方向把水「退回去」。',
            'Round 1: run BFS starting from s. The residual network has two rules: a pipe that isn\'t full yet can carry more in its own direction, and a pipe that already has water in it can be used backward to "send water back".',
            '第 1 ラウンド：s から BFS を始めます。残余ネットワークのルールは二つです。まだいっぱいでない管は、向きに沿ってさらに流せます。すでに水が流れている管は、逆向きに使って水を「戻す」ことができます。')
          : V.L(`第 ${round} 輪：目前總流量是 ${total}。再一次從 s 出發做 BFS，看看殘餘網路裡還有沒有路可以走到 t。`,
            `Round ${round}: the total flow so far is ${total}. Run BFS from s once more to see whether the residual network still has a way to reach t.`,
            `第 ${round} ラウンド：いまの総流量は ${total} です。もう一度 s から BFS を行い、残余ネットワークに t まで行ける道がまだあるか調べます。`),
      });
      for (let h = 0; h < q.length && !par[g.t]; h++) {
        const u = q[h];
        state[u] = 'current';
        const found = [], notes = [], fresh = [], edge = {};
        g.adj[u].forEach(([k, fw]) => {
          const v = other(g, k, fw), r = residual(g, flow, k, fw);
          if (fw && r === 0 && !par[v]) {
            notes.push(V.L(`往 ${name(v)} 的管子已經滿了`, `the pipe to ${name(v)} is already full`, `${name(v)} への管はもういっぱいです`));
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
              ? V.L(`往 ${name(v)} 還能再送 ${r}`, `${r} more can go to ${name(v)}`, `${name(v)} へはあと ${r} 送れます`)
              : V.L(`可以把 ${edgeName(k)} 上的 ${r} 退回去，等於「改道」走到 ${name(v)}`,
                `the ${r} on ${edgeName(k)} can be sent back, which works like a "detour" to ${name(v)}`,
                `${edgeName(k)} の ${r} を戻せるので、「迂回」して ${name(v)} へ行けます`));
          }
        });
        const here = u === g.s ? V.L('從起點 s 開始', 'Starting from the source s', '出発点 s から始めます')
          : V.L(`從佇列取出 ${name(u)}（沿著目前的路，最多能送 ${cap[u]} 到這裡）`,
            `Take ${name(u)} out of the queue (along the path found so far, up to ${cap[u]} can reach it)`,
            `キューから ${name(u)} を取り出します（いまの経路で、ここまで最大 ${cap[u]} 送れます）`);
        let msg;
        const tName = name(g.t);
        if (found.length) {
          const rest = fresh.filter((x) => x !== tName);
          const tail = !fresh.includes(tName)
            ? V.L(`新發現的點 ${fresh.join('、')} 排到佇列後面。`,
              `${fresh.length > 1 ? 'The newly found vertices' : 'The newly found vertex'} ${fresh.join(', ')} ${fresh.length > 1 ? 'go' : 'goes'} to the back of the queue.`,
              `新しく見つかった ${fresh.join('、')} をキューの後ろに並べます。`)
            : rest.length
              ? V.L(`${rest.join('、')} 排到佇列後面，而且終點 t 也被發現了，這一輪的 BFS 可以停下來。`,
                `${rest.join(', ')} ${rest.length > 1 ? 'go' : 'goes'} to the back of the queue, and the sink t has been found as well, so this round's BFS can stop here.`,
                `${rest.join('、')} をキューの後ろに並べます。終点 t も見つかったので、このラウンドの BFS はここで止めて大丈夫です。`)
              : V.L('終點 t 被發現了，這一輪的 BFS 可以停下來。',
                'The sink t has been found, so this round\'s BFS can stop here.',
                '終点 t が見つかったので、このラウンドの BFS はここで止めて大丈夫です。');
          msg = V.L(`${here}：${found.join('；')}${notes.length ? `；${notes.join('、')}` : ''}。${tail}`,
            `${here}: ${found.join('; ')}${notes.length ? `; ${notes.join('; ')}` : ''}. ${tail}`,
            `${here}。${found.join('。')}${notes.length ? `。${notes.join('。')}` : ''}。${tail}`);
        } else {
          msg = V.L(`${here}：${notes.length ? `${notes.join('、')}，其他` : ''}相連的點不是已經去過，就是沒有剩下的空間，這裡沒有新的點可以加入。`,
            `${here}: ${notes.length ? `${notes.join(', ')}, and every other neighbor` : 'every neighbor'} has either been visited already or has no room left, so no new vertex joins from here.`,
            `${here}。${notes.length ? `${notes.join('。')}。ほかの` : ''}つながっている点は、すでに訪れたか、空きが残っていないかのどちらかなので、ここから新しく加わる点はありません。`);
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
          msg: V.L(`佇列空了，BFS 卻沒有走到 t。從 s 出發，在殘餘網路裡只走得到 ${S.join('、')}。這代表已經沒有增廣路徑了。`,
            `The queue is empty, and BFS never reached t. Starting from s, the residual network only lets us reach ${S.join(', ')}. That means there are no augmenting paths left.`,
            `キューが空になりましたが、BFS は t にたどり着けませんでした。残余ネットワークで s から行けるのは ${S.join('、')} だけです。つまり、増加パスはもう残っていません。`),
        });
        snap({
          line: 13,
          node,
          sub: balance(),
          msg: V.L(`演算法結束，總流量是 ${total}。每個中間的點，流進來的水都等於流出去的水，s 送出的量和 t 收到的量一樣，都是 ${total}。`,
            `The algorithm is finished, and the total flow is ${total}. At every vertex in the middle, the water flowing in equals the water flowing out, and what s sends out matches what t receives: ${total} each.`,
            `アルゴリズムはここで終わりです。総流量は ${total} です。途中のどの点でも、流れ込む水と流れ出る水は等しく、s が送り出した量と t が受け取った量はどちらも ${total} です。`),
        });
        // ---- 最小割 ----
        const cutEdges = [], back = [], edge = {}, cutNode = {}, side = {};
        g.ids.forEach((_, v) => { cutNode[v] = reach[v] ? 'found' : ''; side[v] = reach[v] ? 'S' : 'T'; });
        g.ends.forEach(([u, v], k) => {
          if (reach[u] && !reach[v]) { edge[k] = 'bad'; cutEdges.push(k); }
          if (!reach[u] && reach[v]) back.push(k);
        });
        const sum = cutEdges.reduce((a, k) => a + g.cap[k], 0);
        const list = cutEdges.map((k) => V.L(`${edgeName(k)}（${g.cap[k]}）`, `${edgeName(k)} (${g.cap[k]})`, `${edgeName(k)}（${g.cap[k]}）`)).join(V.L('、', ', ', '、'));
        snap({
          line: 0,
          node: cutNode,
          sub: side,
          edge,
          msg: V.L(`揭曉最小割：把走得到的點 ${S.join('、')} 放在 S 這一邊，其他的點放在 T 那一邊。從 S 跨到 T 的管子是 ${list}，它們全都滿了，容量加起來 ${cutEdges.map((k) => g.cap[k]).join(' + ')} = ${sum}，正好等於總流量 ${total}。${back.length ? `從 T 指回 S 的管子（${back.map(edgeName).join('、')}）上都沒有水。` : ''}任何送水的方法都得穿過這幾條管子，所以不可能超過 ${sum}，我們找到的 ${total} 就是最大流。${net.note || ''}`,
            `Here is the minimum cut: put the ${S.length > 1 ? 'vertices' : 'vertex'} we can still reach (${S.join(', ')}) on the S side, and every other vertex on the T side. The pipes crossing from S to T are ${list}. All of them are full, and their capacities add up to ${cutEdges.map((k) => g.cap[k]).join(' + ')} = ${sum}, exactly the total flow ${total}. ${back.length ? `The pipes pointing from T back into S (${back.map(edgeName).join(', ')}) carry no water at all. ` : ''}Any way of sending water has to pass through these pipes, so no flow can ever be more than ${sum}, and the ${total} we found is the maximum flow.${net.note ? ` ${net.note}` : ''}`,
            `最小カットを見てみましょう。たどり着ける点 ${S.join('、')} を S 側に、それ以外の点を T 側に置きます。S から T へまたがる管は ${list}で、どれもいっぱいです。容量を足すと ${cutEdges.map((k) => g.cap[k]).join(' + ')} = ${sum} となり、総流量 ${total} とちょうど同じです。${back.length ? `T から S へ戻る向きの管（${back.map(edgeName).join('、')}）には、水がまったく流れていません。` : ''}水をどう送っても必ずこれらの管を通るので、${sum} を超えることはできません。見つけた ${total} が最大フローです。${net.note || ''}`),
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
      const parts = steps.map(([, , k, fw], i) => (fw ? `${res[i]}` : V.L(`${res[i]}（退回 ${edgeName(k)}）`, `${res[i]} (sending back on ${edgeName(k)})`, `${res[i]}（${edgeName(k)} を戻す）`))).join(V.L('、', ', ', '、'));
      snap({
        line: 18,
        node: pathNode,
        edge: pathEdge,
        msg: V.L(`走到 t 了！沿著每個點記住的「我是從哪裡來的」往回找，得到增廣路徑 ${route}，一共 ${steps.length} 段。每一段還能多送的量是 ${parts}，最小的是 ${b}，這就是這條路的瓶頸。`,
          `We reached t! Following each vertex's note of "where I came from" back to s gives the augmenting path ${route}, made of ${steps.length} pipes. How much more each one can take: ${parts}. The smallest is ${b}, and that is this path's bottleneck.`,
          `t に着きました！各点が覚えている「どこから来たか」を逆にたどると、増加パス ${route} が得られます。全部で ${steps.length} 区間です。各区間でまだ送れる量は ${parts} で、いちばん小さい ${b} が、この経路のボトルネックです。`),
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
          ? V.L(`沿著這條路多送 ${b}：順方向的管子各加 ${b}，而 ${undone.map(edgeName).join('、')} 上原本的水退回了 ${b}。退回的水改走別的管子，空出來的位置剛好由新來的水補上，所以每個點依然「進多少、出多少」。總流量從 ${before} 變成 ${total}。`,
            `Send ${b} more along this path: each forward pipe gains ${b}, while ${b} of the water already on ${undone.map(edgeName).join(', ')} is sent back. The water that was sent back takes a different pipe instead, and the room it frees up is filled exactly by the new water, so every vertex still sends out as much as it takes in. The total flow goes from ${before} to ${total}.`,
            `この経路に沿って ${b} 多く流します。順方向の管はそれぞれ ${b} 増え、${undone.map(edgeName).join('、')} にあった水は ${b} 戻されます。戻された水は別の管を通るようになり、空いた分はちょうど新しく来た水で埋まるので、どの点も「入った分だけ出る」ままです。総流量は ${before} から ${total} になりました。`)
          : V.L(`沿著這條路多送 ${b}：路上每一條管子的流量都加 ${b}，總流量從 ${before} 變成 ${total}。${steps.some(([, , k]) => flow[k] === g.cap[k]) ? '瓶頸那一段的管子現在滿了，下一輪就不能再順著它送水。' : ''}`,
            `Send ${b} more along this path: the flow on every pipe along it goes up by ${b}, and the total flow goes from ${before} to ${total}.${steps.some(([, , k]) => flow[k] === g.cap[k]) ? ' The bottleneck pipe is now full, so the next round can no longer send water forward through it.' : ''}`,
            `この経路に沿って ${b} 多く流します。経路上のどの管も流量が ${b} 増え、総流量は ${before} から ${total} になりました。${steps.some(([, , k]) => flow[k] === g.cap[k]) ? 'ボトルネックだった管はいっぱいになったので、次のラウンドではもうこの向きには流せません。' : ''}`),
      });
      if (round > 40) break; // 保險：小網路不會走到這裡
    }
    return F;
  }

  const EK_LEGEND = [
    ['current', V.L('正在處理的點', 'Vertex being processed', '処理中の点')],
    ['frontier', V.L('在佇列裡等待', 'Waiting in the queue', 'キューで待っている')],
    ['visited', V.L('BFS 已經走過', 'Already visited by BFS', 'BFS で訪問済み')],
    ['compare', V.L('正在檢查的管子', 'Pipe being checked', '調べている管')],
    ['path', V.L('增廣路徑', 'Augmenting path', '増加パス')],
    ['swap', V.L('逆著方向使用（把水退回）', 'Used backward (sending water back)', '逆向きに使う（水を戻す）')],
    ['tree', V.L('這一步流量增加的管子', 'Pipe whose flow just went up', 'このステップで流量が増えた管')],
    ['dim', V.L('已經滿了的管子', 'Full pipe', 'いっぱいの管')],
    ['found', V.L('最小割的 S 那一邊', 'The S side of the minimum cut', '最小カットの S 側')],
    ['bad', V.L('被最小割切斷的管子', 'Pipe cut by the minimum cut', '最小カットで切られる管')],
  ];

  function setupEK(fig) {
    let stage = null, draw = null;
    const player = V.mount(fig, (st) => { stage = st; return (f) => { if (draw) draw(f); }; }, EK_LEGEND);
    const run = (net) => {
      draw = V.graph(stage, specOf(net, V.L(`${net.title}：一張有 ${net.nodes.length} 個點、${net.edges.length} 條有方向的管子的網路，管子上標著「流量/容量」`,
        `${net.title}: a network with ${net.nodes.length} vertices and ${net.edges.length} one-way pipes, each labeled "flow/capacity"`,
        `${net.title}：${net.nodes.length} 個の点と、向きのある ${net.edges.length} 本の管からなるネットワーク。管には「流量/容量」が書かれています`)));
      player.load(ekFrames(net));
    };
    player.extra.append(
      V.button(V.L('城市供水網', 'City water network', '都市の水道網'), () => run(NETS.city)),
      V.button(V.L('需要退回的例子', 'Example that needs undoing', '水を戻す必要がある例'), () => run(NETS.undo)),
      V.button(V.L('亂選路徑會很慢的例子', 'Example where careless path choices are slow', '経路を適当に選ぶと遅くなる例'), () => run(NETS.trap)),
      V.button(V.L('隨機產生一張網路', 'Generate a random network', 'ランダムなネットワークを作る'), () => run(randomNet(V.rand))),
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
    let msg = V.L(`S = {${S.join(', ')}}，T = {${T.join(', ')}}。從 S 跨到 T 的管子有 ${cross.map((k) => `${en(k)}（${g.cap[k]}）`).join('、')}，這個割的容量是 ${capSum}。`,
      `S = {${S.join(', ')}}, T = {${T.join(', ')}}. The pipes crossing from S to T are ${cross.map((k) => `${en(k)} (${g.cap[k]})`).join(', ')}, so this cut has capacity ${capSum}.`,
      `S = {${S.join(', ')}}、T = {${T.join(', ')}}。S から T へまたがる管は ${cross.map((k) => `${en(k)}（${g.cap[k]}）`).join('、')}で、このカットの容量は ${capSum} です。`);
    if (back.length) {
      msg += V.L(`從 T 指回 S 的 ${back.map(en).join('、')} 不算進容量，因為水不會沿著它從 S 流到 T。`,
        ` ${back.map(en).join(', ')} ${back.length > 1 ? 'point' : 'points'} from T back into S, so ${back.length > 1 ? 'they don\'t' : 'it doesn\'t'} count toward the capacity: water can't use ${back.length > 1 ? 'them' : 'it'} to get from S to T.`,
        `T から S へ戻る向きの ${back.map(en).join('、')} は容量に数えません。水がそこを通って S から T へ流れることはないからです。`);
    }
    if (capSum === flowValue) {
      msg += V.L(`這正好等於最大流 ${flowValue}，你找到一個最小割了！`,
        ` That is exactly the maximum flow ${flowValue}. You found a minimum cut!`,
        `これは最大フロー ${flowValue} とちょうど同じです。最小カットを見つけました！`);
    }
    else {
      msg += V.L(`最大流是 ${flowValue}，而 ${capSum} ≥ ${flowValue}：不管怎麼切，割的容量都不會比最大流小。`,
        ` The maximum flow is ${flowValue}, and ${capSum} ≥ ${flowValue}: however you cut, a cut's capacity is never smaller than the maximum flow.`,
        `最大フローは ${flowValue} で、${capSum} ≥ ${flowValue} です。どう切っても、カットの容量が最大フローより小さくなることはありません。`);
    }
    if (best != null && best !== Infinity) {
      msg += V.L(`（目前試過最小的割容量是 ${best}。）`,
        ` (The smallest cut capacity you've tried so far is ${best}.)`,
        `（これまでに試した中で、いちばん小さいカットの容量は ${best} です。）`);
    }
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
    V.legend(fig, [
      ['found', V.L('S 這一邊（和 s 同一邊）', 'The S side (same side as s)', 'S 側（s と同じ側）')],
      ['bad', V.L('從 S 跨到 T 的管子（計入容量）', 'Pipe from S to T (counts toward the capacity)', 'S から T へまたがる管（容量に数える）')],
      ['dim', V.L('從 T 指回 S 的管子（不計入）', 'Pipe from T back to S (not counted)', 'T から S へ戻る管（数えない）')],
    ]);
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
      toggles.forEach(({ b, v }) => {
        b.textContent = V.L(`${net.nodes[v].id} 在 ${inS[v] ? 'S' : 'T'}（點一下換邊）`,
          `${net.nodes[v].id} is in ${inS[v] ? 'S' : 'T'} (click to switch)`,
          `${net.nodes[v].id} は ${inS[v] ? 'S' : 'T'} 側（クリックで切り替え）`);
      });
    };
    const toggle = (v) => { inS[v] = !inS[v]; render(); };
    const load = (next) => {
      net = next;
      inS = net.nodes.map((_, v) => v === 0);
      best = Infinity;
      draw = V.graph(stage, specOf(net, V.L(`${net.title}：管子上標著容量。和 s 同一邊的點是 S，其他的是 T`,
        `${net.title}: each pipe is labeled with its capacity. Vertices on the same side as s form S, and the rest form T`,
        `${net.title}：管には容量が書かれています。s と同じ側の点が S、それ以外の点が T です`)));
      stage.querySelectorAll('g.node').forEach((g, v) => {
        if (v === 0 || v === net.nodes.length - 1) return;
        g.style.cursor = 'pointer';
        g.addEventListener('click', () => toggle(v));
      });
      toggles = net.nodes.map((p, v) => ({ v })).filter(({ v }) => v > 0 && v < net.nodes.length - 1);
      toggles.forEach((o) => { o.b = V.button('', () => toggle(o.v)); });
      extra.replaceChildren(
        ...toggles.map((o) => o.b),
        V.button(V.L('揭曉最小割', 'Reveal the minimum cut', '最小カットを見る'), () => { inS = minCut(net).inS.slice(); render(); }),
        V.button(V.L('全部放回 T', 'Put everything back in T', 'すべて T に戻す'), () => { inS = net.nodes.map((_, v) => v === 0); render(); }),
        V.button(V.L('換一張隨機網路', 'Try a random network', '別のランダムなネットワーク'), () => load(randomNet(V.rand))),
        V.button(V.L('回到城市供水網', 'Back to the city water network', '都市の水道網に戻る'), () => load(NETS.city)),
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
      if (F[F.length - 1].total !== maxFlow(net).value) throw new Error(V.L('隨機網路的總流量不一致', 'Random network: total flow does not match', 'ランダムなネットワークの総流量が一致しません'));
      lists.push(F);
    }
    if (lists[0][lists[0].length - 1].total !== 17) throw new Error(V.L('城市供水網的最大流應該是 17', 'The city water network should have maximum flow 17', '都市の水道網の最大フローは 17 のはずです'));
    if (lists[1][lists[1].length - 1].total !== 9) throw new Error(V.L('需要退回的例子，最大流應該是 9', 'The undoing example should have maximum flow 9', '水を戻す例の最大フローは 9 のはずです'));
    if (lists[2][lists[2].length - 1].total !== 200) throw new Error(V.L('亂選路徑的例子，最大流應該是 200', 'The careless-path example should have maximum flow 200', '経路を適当に選ぶ例の最大フローは 200 のはずです'));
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
      if (mc.cap !== mf) throw new Error(V.L(`最小割 ${mc.cap} 和最大流 ${mf} 不相等`, `Minimum cut ${mc.cap} and maximum flow ${mf} differ`, `最小カット ${mc.cap} と最大フロー ${mf} が一致しません`));
      out.push(F);
    });
    return out;
  }

  V.register('ch24-edmonds-karp', setupEK, ekSelftest);
  V.register('ch24-cut-explorer', setupCut, cutSelftest);
})();
