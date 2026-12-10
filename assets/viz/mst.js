/*
 * 第 21 章　最小生成樹：互動圖解
 *   ch21-kruskal   Kruskal：邊由短到長排好，用不相交集合判斷兩端是否已經相通，會形成環的邊就跳過
 *   ch21-prim      Prim：從一個城鎮開始長出一棵樹，每次接上「離樹最近」的城鎮（小字是 key）
 *   ch21-cut       切割性質探索：點選城鎮分成兩邊，看橫跨的邊與最輕的那一條，親手一條一條蓋出最小生成樹
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用：八個城鎮、十三條可以鋪光纖的路線                                 */
  /* ------------------------------------------------------------------ */
  const TOWN_NODES = [
    { id: 'A', x: 70, y: 90 }, { id: 'B', x: 220, y: 50 }, { id: 'C', x: 380, y: 60 }, { id: 'D', x: 530, y: 110 },
    { id: 'E', x: 90, y: 250 }, { id: 'F', x: 250, y: 180 }, { id: 'G', x: 410, y: 230 }, { id: 'H', x: 540, y: 270 },
  ];
  const IDS = TOWN_NODES.map((n) => n.id);
  const TOWN_EDGES = [
    ['A', 'B', 4], ['A', 'E', 7], ['A', 'F', 9], ['B', 'F', 3], ['B', 'C', 8], ['C', 'F', 6], ['C', 'D', 5],
    ['C', 'G', 10], ['D', 'G', 2], ['D', 'H', 12], ['E', 'F', 11], ['F', 'G', 1], ['G', 'H', 13],
  ];
  // 分量（組）的顏色：都是 GUIDE 允許的狀態名稱
  const COMP = ['found', 'pivot', 'key', 'compare', 'path'];
  const listText = (xs) => xs.join(V.L('、', ', ', '、'));
  const ename = (e) => `${e[0]}–${e[1]}`;
  // 英文的單複數：many(3, 'route', 'routes') → '3 routes'
  const many = (k, one, more) => `${k} ${k === 1 ? one : more}`;

  const townSpec = (edges, label) => ({
    width: 610, height: 330, r: 20, label,
    nodes: TOWN_NODES,
    edges: edges.map(([u, v, w]) => ({ u, v, w })),
  });

  function seeded(seed) {
    let x = seed >>> 0;
    return (lo, hi) => {
      x = (x * 1664525 + 1013904223) >>> 0;
      return lo + (x % (hi - lo + 1));
    };
  }
  /** 換一組長度：distinct = true 時長度全部不同（1～20 裡挑），否則只用 1～4（會有很多一樣長的邊）。 */
  function reweight(rand, distinct) {
    const pool = [];
    for (let w = 1; w <= 20; w++) pool.push(w);
    for (let k = pool.length - 1; k > 0; k--) { const j = rand(0, k); [pool[k], pool[j]] = [pool[j], pool[k]]; }
    return TOWN_EDGES.map(([u, v], k) => [u, v, distinct ? pool[k] : rand(1, 4)]);
  }

  /** 不相交集合森林（依大小合併），另外記住每一組的顏色，讓合併前後的顏色盡量不變。 */
  function makeSets() {
    const parent = {}, size = {}, color = {};
    IDS.forEach((u) => { parent[u] = u; size[u] = 1; });
    const find = (x) => { while (parent[x] !== x) x = parent[x]; return x; };
    const union = (a, b) => {
      let ra = find(a), rb = find(b);
      if (ra === rb) return ra;
      if (size[ra] < size[rb]) [ra, rb] = [rb, ra];
      parent[rb] = ra;
      size[ra] += size[rb];
      if (color[ra] == null) color[ra] = color[rb] ?? COMP.find((c) => !Object.values(color).includes(c)) ?? COMP[0];
      delete color[rb];
      return ra;
    };
    const nodeColors = () => {
      const node = {};
      IDS.forEach((u) => { const r = find(u); if (size[r] > 1) node[u] = color[r]; });
      return node;
    };
    return { find, union, nodeColors, size };
  }

  /** 在已選的邊（森林）裡找 u 到 v 的路徑，回傳點的陣列。 */
  function forestPath(edges, chosen, u, v) {
    const adj = {};
    IDS.forEach((x) => { adj[x] = []; });
    chosen.forEach((k) => { const [a, b] = edges[k]; adj[a].push(b); adj[b].push(a); });
    const prev = { [u]: null }, queue = [u];
    while (queue.length) {
      const x = queue.shift();
      if (x === v) break;
      adj[x].forEach((y) => { if (!(y in prev)) { prev[y] = x; queue.push(y); } });
    }
    if (!(v in prev)) return [];
    const path = [];
    for (let x = v; x != null; x = prev[x]) path.unshift(x);
    return path;
  }

  /* ================================================================== */
  /* 1. Kruskal                                                          */
  /* ================================================================== */
  function kruskalFrames(edges) {
    const n = IDS.length, m = edges.length;
    const order = edges.map((_, k) => k).sort((a, b) => edges[a][2] - edges[b][2] || a - b);
    const sets = makeSets();
    const status = {};            // 邊的索引 → 'take' 或 'skip'
    const chosen = [];
    let total = 0;
    const F = [];
    const snap = (o) => {
      const node = sets.nodeColors(), nodeSub = {};
      IDS.forEach((u) => { nodeSub[u] = V.L(`組 ${sets.find(u)}`, `set ${sets.find(u)}`, `組 ${sets.find(u)}`); });
      const edge = {};
      Object.keys(status).forEach((k) => { edge[k] = status[k] === 'take' ? 'tree' : 'dim'; });
      if (o.edge != null) edge[o.edge] = o.reject ? 'bad active' : (status[o.edge] === 'take' ? 'tree active' : 'active');
      const cells = order.map((k) => edges[k][2]);
      const marks = {}, states = {};
      order.forEach((k, i) => {
        marks[i] = ename(edges[k]);
        if (status[k] === 'take') states[i] = 'sorted';
        else if (status[k] === 'skip') states[i] = 'bad';
        else if (o.finished) states[i] = 'dim';
      });
      if (o.pos != null) states[o.pos] = 'compare';
      F.push({ node, nodeSub, edge, cells, marks, states, line: o.line, msg: o.msg });
    };

    snap({
      line: 4,
      msg: V.L(`有 ${n} 個城鎮、${m} 條可以鋪設光纖的路線，路線上的數字是鋪設的成本。一開始每個城鎮自成一組（小字是它所屬的組）。下方把 ${m} 條路線依成本由小到大排好，Kruskal 會從最便宜的開始，一條一條決定要不要。`,
        `There are ${n} towns and ${m} routes where fiber could be laid; the number on each route is what it costs to lay. At first every town is a set of its own (the small label shows which set it belongs to). Below, the ${m} routes are sorted from cheapest to most expensive. Kruskal starts with the cheapest and decides, one route at a time, whether to take it.`,
        `町が ${n} 個、光ファイバーを敷ける路線が ${m} 本あり、路線の数字は敷設コストです。最初は町がそれぞれ 1 つの組になっています（小さな文字は所属する組）。下には ${m} 本の路線をコストの小さい順に並べてあります。クラスカル法はいちばん安いものから 1 本ずつ、採用するかどうかを決めていきます。`),
    });
    let finishedEarly = false;
    for (let i = 0; i < order.length; i++) {
      const k = order[i];
      const [u, v, w] = edges[k];
      const ru = sets.find(u), rv = sets.find(v);
      snap({
        line: 5, edge: k, pos: i,
        msg: V.L(`接下來最便宜的是 ${u}–${v}（成本 ${w}）。查一查兩端屬於哪一組：${u} 在組 ${ru}，${v} 在組 ${rv}${ru === rv ? '，是同一組。' : '，是不同的組。'}`,
          `The next cheapest route is ${u}–${v} (cost ${w}). Which sets are its two ends in? ${u} is in set ${ru} and ${v} is in set ${rv}${ru === rv ? ': the same set.' : ': different sets.'}`,
          `次に安いのは ${u}–${v}（コスト ${w}）です。両端がどの組にいるか調べると、${u} は組 ${ru}、${v} は組 ${rv}${ru === rv ? ' で、同じ組です。' : ' で、別々の組です。'}`),
      });
      if (ru !== rv) {
        status[k] = 'take';
        chosen.push(k);
        total += w;
        const r = sets.union(u, v);
        snap({
          line: 8, edge: k, pos: i,
          msg: V.L(`${u} 和 ${v} 原本不相通，接上這條線不會形成環，所以選它！兩組合併成組 ${r}。目前選了 ${chosen.length} 條，總成本 ${total}。`,
            `${u} and ${v} were not connected yet, so this route cannot create a cycle. Take it! The two sets merge into set ${r}. Chosen so far: ${many(chosen.length, 'route', 'routes')}, total cost ${total}.`,
            `${u} と ${v} はまだつながっていないので、この路線を足しても閉路はできません。採用です！ 2 つの組が合わさって組 ${r} になりました。ここまでで ${chosen.length} 本、総コストは ${total} です。`),
        });
      } else {
        const path = forestPath(edges, chosen, u, v);
        status[k] = 'skip';
        snap({
          line: 12, edge: k, pos: i, reject: true,
          msg: V.L(`${u} 和 ${v} 早就相通了：沿著已經選好的 ${path.join('–')} 就走得到。再接 ${u}–${v} 只會繞出一個環、多花 ${w}，所以跳過它。`,
            `${u} and ${v} are already connected: you can get from one to the other along the chosen routes ${path.join('–')}. Adding ${u}–${v} would only make a cycle and cost ${w} more, so skip it.`,
            `${u} と ${v} はすでにつながっています。選んだ路線 ${path.join('–')} をたどれば行けます。${u}–${v} を足しても閉路ができてコストが ${w} 増えるだけなので、飛ばします。`),
        });
      }
      if (chosen.length === n - 1) {
        const rest = order.length - i - 1;
        if (rest > 0) {
          finishedEarly = true;
          snap({
            line: 10, finished: true,
            msg: V.L(`已經選了 ${n - 1} 條線，${n} 個城鎮全都在同一組了。剩下的 ${rest} 條不用再看：不管是哪一條，兩端都一定已經相通，接了只會形成環。最小生成樹的總成本是 ${total}。`,
              `${n - 1} routes are chosen, and all ${n} towns are now in one set. ${rest === 1 ? 'There is no need to look at the last route: its two ends are already connected, so it could only form a cycle.' : `There is no need to look at the remaining ${rest} routes: whichever one you pick, its two ends are already connected, so it could only form a cycle.`} The minimum spanning tree costs ${total} in total.`,
              `${n - 1} 本選んだので、${n} 個の町がすべて同じ組になりました。残りの ${rest} 本は見なくてかまいません。${rest === 1 ? 'その' : 'どの'}路線も両端がすでにつながっていて、足せば閉路になるだけだからです。最小全域木の総コストは ${total} です。`),
          });
        }
        break;
      }
    }
    if (!finishedEarly) {
      const groups = new Set(IDS.map((u) => sets.find(u))).size;
      snap({
        line: groups === 1 ? 15 : 14, finished: true,
        msg: groups === 1
          ? V.L(`每一條線都看過了。選出的 ${chosen.length} 條線把 ${n} 個城鎮連在一起，總成本 ${total}，這就是最小生成樹。`,
            `Every route has been checked. The ${chosen.length} chosen routes connect all ${n} towns for a total cost of ${total}. That is the minimum spanning tree.`,
            `すべての路線を見終わりました。選んだ ${chosen.length} 本の路線で ${n} 個の町がつながり、総コストは ${total}。これが最小全域木です。`)
          : V.L(`每一條線都看過了，城鎮還分成 ${groups} 組：這張圖本身就不連通，只能得到每一塊各自的最小生成樹（最小生成森林）。`,
            `Every route has been checked, but the towns are still split into ${groups} sets. The graph itself is not connected, so the best you can get is a minimum spanning tree for each piece (a minimum spanning forest).`,
            `すべての路線を見終わりましたが、町はまだ ${groups} 組に分かれています。グラフ自体が連結ではないので、得られるのは各部分の最小全域木（最小全域森）です。`),
      });
    }
    return F;
  }

  /* ================================================================== */
  /* 2. Prim                                                             */
  /* ================================================================== */
  function primFrames(edges, root) {
    const n = IDS.length;
    const rank = {};
    IDS.forEach((u, i) => { rank[u] = i; });
    const adj = {};
    IDS.forEach((u) => { adj[u] = []; });
    edges.forEach(([u, v, w], k) => { adj[u].push({ v, w, k }); adj[v].push({ v: u, w, k }); });
    IDS.forEach((u) => adj[u].sort((a, b) => rank[a.v] - rank[b.v]));
    const key = {}, via = {}, inTree = {};
    IDS.forEach((u) => { key[u] = Infinity; });
    key[root] = 0;
    let total = 0, count = 0;
    const show = (x) => (x === Infinity ? '∞' : String(x));
    const queue = () => IDS.filter((u) => !inTree[u]).sort((a, b) => key[a] - key[b] || rank[a] - rank[b]);
    const F = [];
    const snap = (o) => {
      const node = {}, nodeSub = {};
      IDS.forEach((u) => {
        nodeSub[u] = `key ${show(key[u])}`;
        if (inTree[u]) node[u] = 'done';
      });
      if (o.current) node[o.current] = 'current';
      if (o.look) node[o.look] = o.better ? 'changed compare' : 'compare';
      const edge = {};
      IDS.forEach((u) => {
        if (via[u] == null) return;
        edge[via[u]] = inTree[u] ? 'tree' : 'compare';
      });
      if (o.edge != null) edge[o.edge] = 'active';
      const q = queue();
      const cells = q.slice(), marks = {}, states = {};
      q.forEach((u, i) => {
        marks[i] = show(key[u]);
        if (u === o.look && o.better) states[i] = 'changed';
      });
      if (o.showMin && q.length) states[0] = 'compare';
      F.push({ node, nodeSub, edge, cells, marks, states, line: o.line, msg: o.msg });
    };

    snap({
      line: 5, showMin: true,
      msg: V.L(`從 ${root} 開始長出一棵樹。每個城鎮旁邊的 key 是「目前用一條線把它接到樹上，最便宜要多少」。一開始樹是空的，只有 ${root} 的 key 是 0，其他都是 ∞。下方是依 key 由小到大排隊的優先佇列。`,
        `We'll grow a tree starting from ${root}. The key next to each town means "the cheapest single route that could connect it to the tree right now." The tree starts out empty: only ${root} has key 0, and every other key is ∞. Below is the priority queue, lined up by key from smallest to largest.`,
        `${root} から木を育てていきます。各町の横の key は「いま 1 本の路線で木につなぐとしたら、最安でいくらか」です。最初は木が空で、${root} の key だけが 0、ほかはすべて ∞ です。下は key の小さい順に並んだ優先度付きキューです。`),
    });
    while (count < n) {
      const q = queue();
      const u = q[0];
      if (key[u] === Infinity) {
        snap({
          line: 10,
          msg: V.L(`佇列裡剩下的 ${listText(q)} 的 key 都是 ∞，沒有任何一條線能把它們接到樹上：這張圖不連通。`,
            `The towns left in the queue, ${listText(q)}, all have key ∞: no route can connect them to the tree. This graph is not connected.`,
            `キューに残っている ${listText(q)} の key はすべて ∞ で、木につなげる路線が 1 本もありません。このグラフは連結ではありません。`),
        });
        break;
      }
      inTree[u] = true;
      count++;
      const p = via[u] != null ? edges[via[u]] : null;
      if (p) total += key[u];
      snap({
        line: 11, current: u,
        msg: V.L(`優先佇列裡 key 最小的是 ${u}（key = ${show(key[u])}）。${p ? `把它連同 ${ename(p)} 這條線（成本 ${p[2]}）一起接到樹上。` : '它是起點，直接放進樹裡。'}現在樹裡有 ${count} 個城鎮，總成本 ${total}。`,
          `The smallest key in the priority queue belongs to ${u} (key = ${show(key[u])}). ${p ? `Attach it to the tree along with the route ${ename(p)} (cost ${p[2]}).` : 'It is the starting town, so it goes straight into the tree.'} The tree now has ${many(count, 'town', 'towns')}, total cost ${total}.`,
          `優先度付きキューで key が最小なのは ${u}（key = ${show(key[u])}）です。${p ? `路線 ${ename(p)}（コスト ${p[2]}）と一緒に木につなぎます。` : '始点なので、そのまま木に入れます。'}いま木には ${count} 個の町があり、総コストは ${total} です。`),
      });
      for (const { v, w, k } of adj[u]) {
        if (inTree[v]) continue;
        const old = key[v];
        const better = w < old;
        if (better) { key[v] = w; via[v] = k; }
        snap({
          line: better ? 15 : 14, current: u, look: v, better, edge: k,
          msg: better
            ? V.L(`看 ${u} 的鄰居 ${v}：線 ${u}–${v} 的成本 ${w} 比 ${v} 原本的 key ${show(old)} 便宜，把 ${v} 的 key 改成 ${w}，並記下「從 ${u} 接過來最划算」。`,
              `Look at ${u}'s neighbor ${v}: route ${u}–${v} costs ${w}, which is cheaper than ${v}'s current key ${show(old)}. Lower ${v}'s key to ${w} and note that "connecting through ${u} is the best deal so far."`,
              `${u} の隣の ${v} を見ます。路線 ${u}–${v} のコスト ${w} は、${v} のいまの key ${show(old)} より安いので、${v} の key を ${w} に下げ、「${u} からつなぐのがいちばんお得」と記録します。`)
            : V.L(`看 ${u} 的鄰居 ${v}：線 ${u}–${v} 的成本 ${w} 沒有比 ${v} 原本的 key ${show(old)} 便宜，維持原樣。`,
              `Look at ${u}'s neighbor ${v}: route ${u}–${v} costs ${w}, which is not cheaper than ${v}'s current key ${show(old)}, so nothing changes.`,
              `${u} の隣の ${v} を見ます。路線 ${u}–${v} のコスト ${w} は、${v} のいまの key ${show(old)} より安くないので、そのままにします。`),
        });
      }
    }
    if (count === n) {
      snap({
        line: 17,
        msg: V.L(`${n} 個城鎮全部接上了！標出來的 ${n - 1} 條線就是最小生成樹，總成本 ${total}。換一個起點試試看：長的順序會不一樣，但總成本會一模一樣。`,
          `All ${n} towns are connected! The ${n - 1} highlighted routes form the minimum spanning tree, with a total cost of ${total}. Try a different starting town: the tree grows in a different order, but the total cost comes out exactly the same.`,
          `${n} 個の町がすべてつながりました！ 色のついた ${n - 1} 本の路線が最小全域木で、総コストは ${total} です。始点を変えて試してみてください。育つ順番は変わっても、総コストはまったく同じになります。`),
      });
    }
    return F;
  }

  /* ================================================================== */
  /* 3. 切割性質探索                                                      */
  /* ================================================================== */
  /** 根據切割的一邊 S（Set）和籃子 A（已選的線，Set，存邊的索引），算出畫面與說明。 */
  function cutFrame(edges, S, A) {
    const n = IDS.length;
    const node = {}, edge = {};
    IDS.forEach((u) => { if (S.has(u)) node[u] = 'key'; });
    const crossing = [], cutA = [];
    edges.forEach(([u, v], k) => {
      if (S.has(u) === S.has(v)) return;
      if (A.has(k)) cutA.push(k); else crossing.push(k);
    });
    A.forEach((k) => { edge[k] = 'tree'; });
    crossing.forEach((k) => { edge[k] = 'compare'; });
    cutA.forEach((k) => { edge[k] = 'bad'; });
    let totalA = 0;
    A.forEach((k) => { totalA += edges[k][2]; });
    const side = IDS.filter((u) => S.has(u)), other = IDS.filter((u) => !S.has(u));
    const result = { node, edge, canAdd: false, light: null };

    if (A.size === n - 1) {
      result.msg = V.L(`籃子裡已經有 ${n - 1} 條線，把 ${n} 個城鎮全部連在一起了，這就是一棵最小生成樹，總成本 ${totalA}。每一條都是當時某個切割的輕邊，切割性質保證了每一步都安全。按「全部重來」可以再玩一次。`,
        `The basket now holds ${n - 1} routes that connect all ${n} towns. That is a minimum spanning tree, with a total cost of ${totalA}. Each route was a light edge of some cut when you added it, and the cut property guarantees that every step was safe. Press "Start over" to play again.`,
        `かごには ${n - 1} 本の路線が入り、${n} 個の町がすべてつながりました。これが最小全域木で、総コストは ${totalA} です。どの路線も、入れた時点で何かのカットの軽い辺でした。カット性質のおかげで、どの一歩も安全だったのです。「最初からやり直す」を押すと、もう一度遊べます。`);
      return result;
    }
    if (!side.length || !other.length) {
      result.msg = A.size
        ? V.L(`籃子裡目前有 ${A.size} 條線（總成本 ${totalA}）。再點選一些城鎮，做出一個不會切斷籃子裡任何一條線的切割，找下一條輕邊。小提示：已經用籃子裡的線連在一起的城鎮，整群放在同一邊，就不會切斷它們。`,
          `The basket holds ${many(A.size, 'route', 'routes')} so far (total cost ${totalA}). Click some towns to make a cut that doesn't slice through any route in the basket, and find the next light edge. Tip: if some towns are already joined by routes in the basket, keep that whole group on the same side and you won't cut them apart.`,
          `かごにはいま ${A.size} 本の路線があります（総コスト ${totalA}）。町をいくつかクリックして、かごの路線を 1 本も切らないカットを作り、次の軽い辺を探しましょう。ヒント：かごの路線でつながっている町は、まとめて同じ側に置けば切らずにすみます。`)
        : V.L('點一下城鎮（或下面的按鈕），把它放進切割的 S 這一邊。切割會把城鎮分成兩群，橫跨兩群的線會亮起來，最輕的那一條會特別標出來。',
          'Click a town (or one of the buttons below) to put it on the S side of the cut. A cut splits the towns into two groups: the routes crossing between the groups light up, and the lightest one gets its own highlight.',
          '町（または下のボタン）をクリックして、カットの S 側に入れてみましょう。カットは町を 2 つのグループに分けます。グループの間をまたぐ路線が光り、いちばん軽いものは特別な色になります。');
      return result;
    }
    if (cutA.length) {
      result.msg = V.L(`S 這一邊是 ${listText(side)}。這個切割把籃子裡的 ${listText(cutA.map((k) => ename(edges[k])))} 切斷了（特別標出來的那幾條），也就是沒有「尊重」籃子，這時候切割性質不保證什麼。換一種切法，讓籃子裡的線都不要橫跨兩邊。`,
        `The S side is ${listText(side)}. This cut slices through ${listText(cutA.map((k) => ename(edges[k])))} from the basket (the highlighted ${cutA.length === 1 ? 'route' : 'routes'}), so it does not "respect" the basket, and the cut property promises nothing here. Try another cut, one where no route in the basket crosses between the two sides.`,
        `S 側は ${listText(side)} です。このカットはかごの中の ${listText(cutA.map((k) => ename(edges[k])))} を切ってしまっています（色のついた辺）。つまりかごを「尊重」していないので、カット性質は何も保証してくれません。かごの路線が両側をまたがないように、別の切り方を試してみましょう。`);
      return result;
    }
    let best = Infinity;
    crossing.forEach((k) => { best = Math.min(best, edges[k][2]); });
    const lights = crossing.filter((k) => edges[k][2] === best);
    lights.forEach((k) => { edge[k] = 'good'; });
    const pick = lights[0];
    const crossText = crossing.map((k) => V.L(`${ename(edges[k])}（${edges[k][2]}）`, `${ename(edges[k])} (${edges[k][2]})`, `${ename(edges[k])}（${edges[k][2]}）`));
    result.canAdd = true;
    result.light = pick;
    result.msg = V.L(`S 這一邊是 ${listText(side)}，另一邊是 ${listText(other)}。橫跨兩邊的線有 ${crossing.length} 條：${listText(crossText)}。其中最輕的是 ${ename(edges[pick])}（成本 ${best}）${lights.length > 1 ? `，和 ${listText(lights.slice(1).map((k) => ename(edges[k])))} 一樣輕，挑哪一條都可以` : ''}。${A.size ? '這個切割沒有切斷籃子裡的任何一條線，所以' : ''}切割性質保證：把這條輕邊放進籃子，籃子裡的線仍然全都屬於某一棵最小生成樹。`,
      `The S side is ${listText(side)}; the other side is ${listText(other)}. ${crossing.length === 1 ? 'One route crosses' : `${crossing.length} routes cross`} between them: ${listText(crossText)}. The lightest is ${ename(edges[pick])} (cost ${best})${lights.length > 1 ? `, tied with ${listText(lights.slice(1).map((k) => ename(edges[k])))}, so any of them will do` : ''}. ${A.size ? 'This cut does not slice through any route in the basket, so the' : 'The'} cut property guarantees that if you put this light edge in the basket, every route in the basket still belongs to some minimum spanning tree.`,
      `S 側は ${listText(side)}、反対側は ${listText(other)} です。両側をまたぐ路線は ${crossing.length} 本：${listText(crossText)}。いちばん軽いのは ${ename(edges[pick])}（コスト ${best}）${lights.length > 1 ? `で、${listText(lights.slice(1).map((k) => ename(edges[k])))} も同じ軽さなので、どれを選んでもかまいません` : 'です'}。${A.size ? 'このカットはかごの路線を 1 本も切っていないので、' : ''}カット性質により、この軽い辺をかごに入れても、かごの路線はすべてどれかの最小全域木に含まれたままです。`);
    return result;
  }

  /** 依目前籃子裡的線，把城鎮分成幾群（用來「幫我挑一個切割」）。 */
  function groupsOf(edges, A) {
    const sets = makeSets();
    A.forEach((k) => sets.union(edges[k][0], edges[k][1]));
    const groups = {};
    IDS.forEach((u) => { const r = sets.find(u); (groups[r] = groups[r] || []).push(u); });
    return Object.values(groups);
  }

  function setupCut(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const msg = fig.querySelector('.viz-msg');
    V.legend(fig, [
      ['key', V.L('切割的 S 這一邊', 'The S side of the cut', 'カットの S 側')],
      ['compare', V.L('橫跨切割的線', 'Routes crossing the cut', 'カットをまたぐ路線')],
      ['good', V.L('最輕的橫跨線（輕邊）', 'Lightest crossing route (light edge)', 'いちばん軽いまたぐ路線（軽い辺）')],
      ['tree', V.L('已經放進籃子的線', 'Routes already in the basket', 'かごに入れた路線')],
      ['bad', V.L('被切斷的籃子裡的線', 'Basket routes cut by the cut', 'カットに切られたかごの路線')],
    ]);
    const edges = TOWN_EDGES;
    const render = V.graph(stage, townSpec(edges, V.L('八個城鎮與可以鋪設光纖的路線，可以點選城鎮來做切割', 'Eight towns and the routes where fiber could be laid; click towns to make a cut', '8 つの町と光ファイバーを敷ける路線。町をクリックしてカットを作れます')));
    const S = new Set(), A = new Set();
    let current = null;

    const controls = V.el('div', 'viz-controls');
    const row = V.el('div', 'viz-buttons');
    const extra = V.el('div', 'viz-extra');
    controls.append(row, extra);
    msg.after(controls);
    const toggles = IDS.map((u) => {
      const b = V.button(u, () => toggle(u));
      b.setAttribute('aria-pressed', 'false');
      b.setAttribute('aria-label', V.L(`把城鎮 ${u} 放進或移出 S 這一邊`, `Move town ${u} into or out of the S side`, `町 ${u} を S 側に入れる／S 側から出す`));
      return b;
    });
    row.append(...toggles);
    const addBtn = V.button(V.L('把輕邊放進籃子', 'Put the light edge in the basket', '軽い辺をかごに入れる'), () => {
      if (!current || !current.canAdd) return;
      A.add(current.light);
      S.clear();
      update();
    }, 'primary');
    extra.append(
      addBtn,
      V.button(V.L('幫我挑一個切割', 'Pick a cut for me', 'カットを選んでもらう'), () => {
        const groups = groupsOf(edges, A);
        if (groups.length < 2) return;
        S.clear();
        groups[V.rand(0, groups.length - 1)].forEach((u) => S.add(u));
        update();
      }),
      V.button(V.L('清空切割', 'Clear the cut', 'カットを消す'), () => { S.clear(); update(); }),
      V.button(V.L('全部重來', 'Start over', '最初からやり直す'), () => { S.clear(); A.clear(); update(); }),
    );
    function toggle(u) {
      if (S.has(u)) S.delete(u); else S.add(u);
      update();
    }
    function update() {
      current = cutFrame(edges, S, A);
      render(current);
      msg.textContent = current.msg;
      addBtn.disabled = !current.canAdd;
      toggles.forEach((b, i) => {
        const on = S.has(IDS[i]);
        b.setAttribute('aria-pressed', String(on));
        b.classList.toggle('primary', on);
      });
    }
    stage.querySelectorAll('g.node').forEach((g, i) => {
      g.style.cursor = 'pointer';
      g.addEventListener('click', () => toggle(IDS[i]));
    });
    update();
  }

  /* ------------------------------------------------------------------ */
  /* Kruskal、Prim 的播放器                                               */
  /* ------------------------------------------------------------------ */
  function setupMst(fig, which) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const gDiv = V.el('div'), cDiv = V.el('div');
    stage.replaceChildren(gDiv, cDiv);
    V.legend(fig, which === 'kruskal'
      ? [
        ['compare', V.L('正在考慮的線', 'Route being considered', '検討中の路線')],
        ['tree', V.L('選進最小生成樹', 'Chosen for the MST', '最小全域木に採用')],
        ['bad', V.L('會形成環，跳過', 'Would form a cycle, skipped', '閉路になるので飛ばす')],
        ['found', V.L('同一組的城鎮（每組一種顏色）', 'Towns in the same set (one color per set)', '同じ組の町（組ごとに色分け）')],
      ]
      : [
        ['current', V.L('剛接上樹的城鎮', 'Town just added to the tree', 'いま木につないだ町')],
        ['done', V.L('已經在樹裡', 'Already in the tree', 'すでに木の中')],
        ['active', V.L('正在檢查的線', 'Route being checked', '調べている路線')],
        ['compare', V.L('目前最划算的候選線', 'Best candidate route so far', 'いまいちばんお得な候補の路線')],
        ['tree', V.L('樹上的線', 'Routes in the tree', '木の路線')],
      ]);
    let edges = TOWN_EDGES, root = 'A', gRender = null;
    const cRender = V.cells(cDiv, { index: false });
    const player = new V.Player(fig, (f) => { gRender(f); cRender(f); });
    const run = () => {
      gRender = V.graph(gDiv, townSpec(edges, which === 'kruskal'
        ? V.L('Kruskal 演算法的城鎮地圖', "Town map for Kruskal's algorithm", 'クラスカル法の町の地図')
        : V.L('Prim 演算法的城鎮地圖', "Town map for Prim's algorithm", 'プリム法の町の地図')));
      player.load(which === 'kruskal' ? kruskalFrames(edges) : primFrames(edges, root));
    };
    if (which === 'prim') {
      const s = V.el('select');
      IDS.forEach((u) => { const o = V.el('option', null, u); o.value = u; s.append(o); });
      s.addEventListener('change', () => { root = s.value; run(); });
      player.extra.append(V.field(V.L('從哪個城鎮開始', 'Start from town', '始点の町'), s));
    }
    player.extra.append(
      V.button(V.L('換一組隨機成本', 'New random costs', 'コストをランダムに変える'), () => { edges = reweight(V.rand, true); run(); }),
      V.button(V.L('很多一樣的成本', 'Lots of equal costs', '同じコストをたくさん'), () => { edges = reweight(V.rand, false); run(); }),
      V.button(V.L('回到預設', 'Back to default', '最初の例に戻す'), () => { edges = TOWN_EDGES; run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  const variants = () => {
    const rand = seeded(21);
    return [TOWN_EDGES, reweight(rand, true), reweight(rand, false), reweight(rand, false)];
  };
  V.register('ch21-kruskal', (fig) => setupMst(fig, 'kruskal'), () => variants().map(kruskalFrames));
  V.register('ch21-prim', (fig) => setupMst(fig, 'prim'), () => {
    const out = [];
    variants().forEach((edges) => IDS.forEach((r) => out.push(primFrames(edges, r))));
    return out;
  });
  V.register('ch21-cut', setupCut, () => {
    // 模擬讀者：每次都挑「已選線分出的第一群」當切割，加進輕邊，直到蓋完
    const F = [];
    const S = new Set(), A = new Set();
    F.push(cutFrame(TOWN_EDGES, S, A));
    S.add('A'); S.add('B');
    F.push(cutFrame(TOWN_EDGES, S, A));
    for (let guard = 0; guard < 20; guard++) {
      const groups = groupsOf(TOWN_EDGES, A);
      if (groups.length < 2) break;
      S.clear();
      groups[guard % groups.length].forEach((u) => S.add(u));
      const f = cutFrame(TOWN_EDGES, S, A);
      F.push(f);
      if (!f.canAdd) throw new Error(V.L('尊重 A 的切割一定找得到輕邊', 'A cut that respects A must have a light edge', 'A を尊重するカットには必ず軽い辺がある'));
      A.add(f.light);
    }
    S.clear();
    F.push(cutFrame(TOWN_EDGES, S, A));
    S.add('F');
    F.push(cutFrame(TOWN_EDGES, S, A));
    let total = 0;
    A.forEach((k) => { total += TOWN_EDGES[k][2]; });
    if (A.size !== IDS.length - 1 || total !== 34) {
      throw new Error(V.L(`切割性質蓋出的樹不對：${total}`, `The tree built with the cut property is wrong: ${total}`, `カット性質で作った木が正しくありません：${total}`));
    }
    // 切斷 A 的情況
    const A2 = new Set([11]);
    F.push(cutFrame(TOWN_EDGES, new Set(['F']), A2));
    return F;
  });
})();
