/*
 * 第 35 章 近似演算法的互動圖解
 *   ch35-vertex-cover   頂點覆蓋的 2-近似（每次收下一條邊的兩個端點），和暴力找到的最佳答案比一比
 *   ch35-tsp            度量 TSP 的 2-近似：最小生成樹 → 前序走訪 → 抄捷徑，和最佳旅程比一比
 *   ch35-set-cover      集合覆蓋的貪婪法：每次挑能蓋住最多新元素的集合
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const NAMES = 'ABCDEFGHIJKL';
  const vtx = (n) => `${n} ${n === 1 ? 'vertex' : 'vertices'}`;   // 英文的單複數
  const edgesEn = (n) => `${n} ${n === 1 ? 'edge' : 'edges'}`;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                        */
  /* ------------------------------------------------------------------ */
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
  const shuffleWith = (a, rnd) => {
    for (let k = a.length - 1; k > 0; k--) { const j = Math.floor(rnd() * (k + 1)); [a[k], a[j]] = [a[j], a[k]]; }
    return a;
  };
  const bits = (mask, n) => { const out = []; for (let v = 0; v < n; v++) if (mask & (1 << v)) out.push(v); return out; };
  const ratio = (a, b) => (b ? (a / b).toFixed(2) : '1.00');
  const fact = (n) => (n <= 1 ? 1 : n * fact(n - 1));

  /* ------------------------------------------------------------------ */
  /* 1. 頂點覆蓋的 2-近似                                                */
  /* ------------------------------------------------------------------ */
  function randomGraph(n, rnd, p = 0.36) {
    const edges = [], has = new Set();
    const add = (u, v) => {
      const a = Math.min(u, v), b = Math.max(u, v);
      if (a === b || has.has(a * 16 + b)) return;
      has.add(a * 16 + b);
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
    return { n, edges, names: NAMES.slice(0, n).split(''), layout: 'circle' };
  }
  const starGraph = (n) => ({ n, edges: Array.from({ length: n - 1 }, (_, k) => [0, k + 1]), names: NAMES.slice(0, n).split(''), layout: 'star' });
  const matchingGraph = (pairs) => ({ n: 2 * pairs, edges: Array.from({ length: pairs }, (_, k) => [2 * k, 2 * k + 1]), names: NAMES.slice(0, 2 * pairs).split(''), layout: 'circle' });

  function minCover(g) {
    let best = null;
    for (let mask = 0; mask < 1 << g.n; mask++) {
      const S = bits(mask, g.n);
      if (best && S.length >= best.length) continue;
      if (g.edges.every(([u, v]) => mask & (1 << u) || mask & (1 << v))) best = S;
    }
    return best || [];
  }

  /** order：挑邊的順序（邊的編號），代表程式碼裡的「任選」。 */
  function coverFrames(g, order) {
    const F = [];
    const n = g.n, m = g.edges.length;
    const nm = (v) => g.names[v];
    const inC = new Set();
    const covered = new Set();
    const matching = [];
    const etext = (e) => `${nm(g.edges[e][0])}–${nm(g.edges[e][1])}`;
    const snap = (o) => {
      const node = {}, edge = {};
      inC.forEach((v) => { node[v] = 'pivot'; });
      covered.forEach((e) => { edge[e] = 'dim'; });
      matching.forEach((e) => { edge[e] = 'tree'; });
      F.push({ node: { ...node, ...(o.node || {}) }, edge: { ...edge, ...(o.edge || {}) }, line: o.line, msg: o.msg });
    };
    const setText = (S) => `{${[...S].sort((a, b) => a - b).map(nm).join(', ')}}`;

    snap({
      line: 1,
      msg: V.L(`這張圖有 ${n} 個點、${m} 條邊。我們想用最少的點蓋住每一條邊（頂點覆蓋），可是要找到「最少」得試遍所有子集合。所以先用一個又快、又保證不會差太多的方法：每次撿一條還沒被蓋住的邊，把它的兩個端點都收下。`,
        `This graph has ${vtx(n)} and ${edgesEn(m)}. We'd like to cover every edge with as few vertices as possible (a vertex cover), but finding the true minimum means trying every subset. So we use a method that is fast and guaranteed not to be too far off: again and again, pick an edge that isn't covered yet and take both of its endpoints.`,
        `このグラフには ${n} 個の頂点と ${m} 本の辺があります。できるだけ少ない頂点ですべての辺を覆いたい（頂点被覆）のですが、本当の最小を見つけるには、すべての部分集合を試す必要があります。そこで、速くて、しかも悪くなりすぎないことが保証された方法を使います。まだ覆われていない辺を 1 本拾って、その両端を両方とも取る、という手順を繰り返すのです。`),
    });
    snap({ line: 3, msg: V.L(`一開始 S 是空的，${m} 條邊全都還沒被蓋住。`, `At first S is empty, and none of the ${edgesEn(m)} is covered yet.`, `最初は S は空で、${m} 本の辺はどれもまだ覆われていません。`) });
    for (const e of order) {
      if (covered.has(e)) continue;
      const [u, v] = g.edges[e];
      snap({
        line: 5,
        edge: { [e]: 'active' },
        node: { [u]: 'compare', [v]: 'compare' },
        msg: V.L(`還沒被蓋住的邊裡，挑出 ${etext(e)}。我們不知道兩個端點哪一個比較好，乾脆兩個都收下。`,
          `From the edges not yet covered, pick ${etext(e)}. We don't know which endpoint is the better choice, so we simply take both.`,
          `まだ覆われていない辺から ${etext(e)} を選びます。両端のどちらがよいかは分からないので、思い切って両方とも取ります。`),
      });
      inC.add(u);
      inC.add(v);
      matching.push(e);
      snap({ line: 6, msg: V.L(`把 ${nm(u)} 和 ${nm(v)} 加進 S，現在 S = ${setText(inC)}，有 ${inC.size} 個點。`, `Add ${nm(u)} and ${nm(v)} to S. Now S = ${setText(inC)}, with ${vtx(inC.size)}.`, `${nm(u)} と ${nm(v)} を S に加えます。いま S = ${setText(inC)} で、頂点は ${inC.size} 個です。`) });
      const newly = [];
      g.edges.forEach(([a, b], k) => {
        if (!covered.has(k) && k !== e && (a === u || a === v || b === u || b === v)) newly.push(k);
      });
      covered.add(e);
      newly.forEach((k) => covered.add(k));
      const rest = m - covered.size;
      snap({
        line: 7,
        msg: V.L(`${newly.length ? `碰到 ${nm(u)} 或 ${nm(v)} 的另外 ${newly.length} 條邊（${newly.map(etext).join('、')}）也一起被蓋住了，變淡表示不用再管它們。` : `除了 ${etext(e)} 自己，沒有其他還沒被蓋住的邊碰到 ${nm(u)} 或 ${nm(v)}。`}${rest ? `還剩 ${rest} 條邊沒被蓋住。` : '所有的邊都被蓋住了！'}`,
          `${newly.length ? `${newly.length} more ${newly.length === 1 ? 'edge' : 'edges'} touching ${nm(u)} or ${nm(v)} (${newly.map(etext).join(', ')}) ${newly.length === 1 ? 'is' : 'are'} covered along the way; faded means we don't need to worry about ${newly.length === 1 ? 'it' : 'them'} anymore. ` : `Apart from ${etext(e)} itself, no uncovered edge touches ${nm(u)} or ${nm(v)}. `}${rest ? `${rest === 1 ? '1 edge is' : `${rest} edges are`} still uncovered.` : 'Every edge is covered!'}`,
          `${newly.length ? `${nm(u)} か ${nm(v)} に接するほかの ${newly.length} 本の辺（${newly.map(etext).join('、')}）も一緒に覆われました。薄くなった辺は、もう気にしなくて大丈夫です。` : `${etext(e)} 自身を除けば、${nm(u)} や ${nm(v)} に接する、まだ覆われていない辺はありません。`}${rest ? `覆われていない辺は残り ${rest} 本です。` : 'すべての辺が覆われました！'}`),
      });
    }
    snap({
      line: 9,
      msg: V.L(`完成了。近似演算法選出 S = ${setText(inC)}，一共 ${inC.size} 個點；綠色的 ${matching.length} 條邊，是我們親手挑過的邊。`,
        `Done. The approximation algorithm chose S = ${setText(inC)}, ${vtx(inC.size)} in total. ${matching.length === 1 ? 'The green edge is the one' : `The ${matching.length} green edges are the ones`} we picked by hand.`,
        `完成です。近似アルゴリズムが選んだのは S = ${setText(inC)}、全部で ${inC.size} 個の頂点です。緑の ${matching.length} 本の辺は、私たちが実際に選んだ辺です。`),
    });

    const opt = minCover(g);
    const optNode = {};
    opt.forEach((v) => { optNode[v] = 'found'; });
    const allNode = {};
    for (let v = 0; v < n; v++) allNode[v] = optNode[v] || '';
    const r = ratio(inC.size, opt.length);
    snap({
      line: 0,
      node: allNode,
      msg: V.L(`為了對照，電腦把 2^${n} = ${1 << n} 個子集合全部試過，最少只需要 ${opt.length} 個點：${setText(opt)}（青綠色）。近似答案 ${inC.size} 個，是最佳的 ${r} 倍${+r === 2 ? '，剛好碰到保證的上限 2 倍。' : +r === 1 ? '，這一次運氣很好，和最佳一樣。' : '，沒有超過 2 倍。'}`,
        `For comparison, the computer tried all 2^${n} = ${1 << n} subsets: the minimum needs only ${vtx(opt.length)}, ${setText(opt)} (teal). The approximate answer has ${inC.size}, which is ${r} times the best${+r === 2 ? ', landing exactly on the guaranteed limit of 2.' : +r === 1 ? '. Lucky this time: it matches the best exactly.' : ', staying within the factor of 2.'}`,
        `比較のために、コンピューターが 2^${n} = ${1 << n} 個の部分集合をすべて試したところ、最小は ${opt.length} 個の頂点で足ります：${setText(opt)}（青緑）。近似解は ${inC.size} 個で、最適の ${r} 倍${+r === 2 ? 'です。保証された上限の 2 倍ちょうどになりました。' : +r === 1 ? 'です。今回は運がよく、最適と同じでした。' : 'で、2 倍を超えていません。'}`),
    });
    snap({
      line: 0,
      node: allNode,
      msg: V.L(`為什麼一定不超過 2 倍？綠色的 ${matching.length} 條邊兩兩沒有共同的端點（挑一條邊時，碰到它的邊都被刪掉了）。任何一組頂點覆蓋，都得替每一條綠色的邊至少出一個端點，而且沒辦法共用，所以最佳答案至少有 ${matching.length} 個點。我們剛好拿了 2 × ${matching.length} = ${2 * matching.length} 個，最多就是最佳的 2 倍。`,
        `Why is it never more than 2 times? ${matching.length === 1 ? 'There is only one green edge' : `No two of the ${matching.length} green edges share an endpoint`} (whenever we picked an edge, every edge touching it was removed). Any vertex cover must supply at least one endpoint for each green edge, and no single vertex can serve two of them, so the best answer has at least ${vtx(matching.length)}. We took exactly 2 × ${matching.length} = ${2 * matching.length}, so we are at most twice the best.`,
        `なぜ 2 倍を超えないのでしょうか。緑の ${matching.length} 本の辺は、どの 2 本も端点を共有していません（辺を 1 本選ぶたびに、それに接する辺はすべて取り除かれたからです）。どんな頂点被覆も、緑の辺それぞれに少なくとも 1 つの端点を出さなければならず、しかも使い回しはできません。なので最適解は少なくとも ${matching.length} 個の頂点を持ちます。私たちが取ったのはちょうど 2 × ${matching.length} = ${2 * matching.length} 個なので、多くても最適の 2 倍です。`),
    });
    return F;
  }

  function coverSpec(g, W, H) {
    const cx = W / 2, cy = H / 2 + 4, R = Math.min(W, H) / 2 - 36;
    const nodes = g.names.map((name, k) => {
      if (g.layout === 'star') {
        if (k === 0) return { id: 0, x: cx, y: cy, label: name };
        const a = -Math.PI / 2 + (2 * Math.PI * (k - 1)) / (g.n - 1);
        return { id: k, x: Math.round(cx + R * Math.cos(a)), y: Math.round(cy + R * Math.sin(a)), label: name };
      }
      const a = -Math.PI / 2 + (2 * Math.PI * k) / g.n;
      return { id: k, x: Math.round(cx + R * Math.cos(a)), y: Math.round(cy + R * Math.sin(a)), label: name };
    });
    return { width: W, height: H, nodes, edges: g.edges.map(([u, v]) => ({ u, v })), label: V.L(`一張有 ${g.n} 個點、${g.edges.length} 條邊的圖`, `A graph with ${vtx(g.n)} and ${edgesEn(g.edges.length)}`, `${g.n} 個の頂点と ${g.edges.length} 本の辺を持つグラフ`) };
  }

  function setupCover(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['active', V.L('正在挑的邊', 'Edge being picked', '選んでいる辺')],
      ['tree', V.L('挑過的邊（互不相鄰）', 'Picked edges (no shared endpoints)', '選んだ辺（互いに隣接しない）')],
      ['pivot', V.L('近似答案 S', 'Approximate answer S', '近似解 S')],
      ['found', V.L('暴力找到的最佳答案', 'Best answer (brute force)', '総当たりで見つけた最適解')],
      ['dim', V.L('已經被蓋住的邊', 'Already covered', 'すでに覆われた辺')],
    ]);
    const W = 520, H = 300;
    let g = null, order = [], draw = null;
    const player = new V.Player(fig, (f) => draw && draw(f));
    const run = () => player.load(coverFrames(g, order));
    const load = (graph) => {
      g = graph;
      order = V.shuffle(g.edges.map((_, k) => k));
      draw = V.graph(stage, coverSpec(g, W, H));
      run();
    };
    player.extra.append(
      V.button(V.L('換一張隨機圖', 'New random graph', '別のランダムなグラフ'), () => load(randomGraph(V.narrow() ? 6 : 7, Math.random))),
      V.button(V.L('換一個挑邊的順序', 'Shuffle the edge order', '辺を選ぶ順番を変える'), () => { order = V.shuffle(order.slice()); run(); }),
      V.button(V.L('星形圖（剛好 2 倍）', 'Star graph (exactly 2×)', '星形グラフ（ちょうど 2 倍）'), () => load(starGraph(V.narrow() ? 6 : 7))),
      V.button(V.L('互不相連的邊（剛好 2 倍）', 'Separate edges (exactly 2×)', '離ればなれの辺（ちょうど 2 倍）'), () => load(matchingGraph(4))),
    );
    load(randomGraph(V.narrow() ? 6 : 7, Math.random));
  }

  /* ------------------------------------------------------------------ */
  /* 2. 度量 TSP 的 2-近似                                               */
  /* ------------------------------------------------------------------ */
  const KM = 20;   // 畫面上 20 個單位算 1 公里
  const fmt = (x) => x.toFixed(1);

  function randomPoints(n, rnd, W = 520, H = 300) {
    for (let tries = 0; tries < 200; tries++) {
      const pts = [];
      let guard = 0;
      while (pts.length < n && guard++ < 2000) {
        const p = { x: Math.round(45 + rnd() * (W - 90)), y: Math.round(38 + rnd() * (H - 76)) };
        if (pts.every((q) => Math.hypot(p.x - q.x, p.y - q.y) >= 78)) pts.push(p);
      }
      if (pts.length === n) return pts;
    }
    return Array.from({ length: n }, (_, k) => ({ x: 60 + ((k * 97) % 400), y: 50 + ((k * 61) % 200) }));
  }

  function tspFrames(pts) {
    const n = pts.length, F = [];
    const nm = (v) => NAMES[v];
    // 距離先四捨五入到 0.1 公里，畫面上的加總才會和說明文字對得起來
    const d = (a, b) => Math.round((Math.hypot(pts[a].x - pts[b].x, pts[a].y - pts[b].y) / KM) * 10) / 10;

    // 先把整個過程算好：Prim、前序、旅程、最佳旅程
    const inTree = Array(n).fill(false), parent = Array(n).fill(-1), best = Array(n).fill(Infinity);
    const added = [];
    best[0] = 0;
    for (let it = 0; it < n; it++) {
      let u = -1;
      for (let v = 0; v < n; v++) if (!inTree[v] && (u === -1 || best[v] < best[u])) u = v;
      inTree[u] = true;
      if (parent[u] >= 0) added.push([parent[u], u]);
      for (let v = 0; v < n; v++) if (!inTree[v] && d(u, v) < best[v]) { best[v] = d(u, v); parent[v] = u; }
    }
    const children = Array.from({ length: n }, () => []);
    added.forEach(([p, c]) => children[p].push(c));
    children.forEach((c) => c.sort((a, b) => a - b));
    const order = [], walk = [];
    const dfs = (u) => {
      order.push(u);
      walk.push(u);
      children[u].forEach((c) => { dfs(c); walk.push(u); });
    };
    dfs(0);
    const mst = added.reduce((s, [a, b]) => s + d(a, b), 0);
    const tour = order.concat(0);
    const tourLen = tour.slice(1).reduce((s, v, i) => s + d(tour[i], v), 0);
    const depth = Array(n).fill(0);
    order.forEach((v) => { if (parent[v] >= 0) depth[v] = depth[parent[v]] + 1; });
    const treePath = (a, b) => {   // 沿著樹從 a 走到 b 會經過的點（含兩端）
      const up = [], down = [];
      let x = a, y = b;
      while (depth[x] > depth[y]) { up.push(x); x = parent[x]; }
      while (depth[y] > depth[x]) { down.push(y); y = parent[y]; }
      while (x !== y) { up.push(x); down.push(y); x = parent[x]; y = parent[y]; }
      return up.concat([x], down.reverse());
    };
    // 最佳旅程：固定從 A 出發，試遍其他點的所有排列（有剪枝）
    let optLen = Infinity, optTour = null;
    const used = Array(n).fill(false), cur = [0];
    used[0] = true;
    const search = (len) => {
      if (len >= optLen - 1e-9) return;
      if (cur.length === n) {
        const total = len + d(cur[n - 1], 0);
        if (total < optLen - 1e-9) { optLen = total; optTour = cur.concat(0); }
        return;
      }
      for (let v = 1; v < n; v++) {
        if (used[v]) continue;
        used[v] = true; cur.push(v);
        search(len + d(cur[cur.length - 2], v));
        cur.pop(); used[v] = false;
      }
    };
    search(0);

    // 邊的編號：0..n−2 是樹邊，n−1..2n−2 是旅程（有方向），2n−1.. 是最佳旅程
    const T0 = n - 1, O0 = 2 * n - 1;
    const edges = added.map(([u, v]) => ({ u, v }))
      .concat(tour.slice(1).map((v, i) => ({ u: tour[i], v, directed: true })))
      .concat(optTour.slice(1).map((v, i) => ({ u: optTour[i], v })));
    const spec = { width: 520, height: 300, nodes: pts.map((p, k) => ({ id: k, x: p.x, y: p.y, label: nm(k) })), edges, label: V.L(`地圖上的 ${n} 個地點`, `${n} places on a map`, `地図上の ${n} か所の地点`) };

    let mstShown = 0, tourShown = 0, phase = 'mst';
    const snap = (o) => {
      const vis = Array(edges.length).fill(0), edge = {};
      for (let k = 0; k < mstShown; k++) { vis[k] = 1; edge[k] = phase === 'mst' ? 'tree' : 'dim'; }
      if (phase === 'opt') for (let k = 0; k < n - 1; k++) vis[k] = 0;
      for (let k = 0; k < tourShown; k++) { vis[T0 + k] = 1; edge[T0 + k] = phase === 'opt' ? 'dim' : 'active'; }
      Object.keys(o.edge || {}).forEach((k) => { vis[k] = 1; edge[k] = o.edge[k]; });
      F.push({ spec, vis, edge, node: o.node || {}, nodeSub: o.nodeSub || {}, line: o.line, msg: o.msg });
    };

    snap({
      line: 1,
      msg: V.L(`地圖上有 ${n} 個地點，任兩個地點之間都可以直接往來，距離就是直線距離，所以一定滿足三角不等式：直接走，不會比繞路遠。我們想找一條從 A 出發、每個地點剛好拜訪一次、最後回到 A 的最短旅程。`,
        `There are ${n} places on the map. You can travel directly between any two of them, and the distance is the straight-line distance, so the triangle inequality always holds: going directly is never longer than taking a detour. We want the shortest tour that starts at A, visits every place exactly once, and comes back to A.`,
        `地図上に ${n} か所の地点があります。どの 2 地点の間も直接行き来でき、距離は直線距離なので、三角不等式が必ず成り立ちます。つまり、まっすぐ行くほうが回り道より長くなることはありません。A から出発して各地点をちょうど 1 回ずつ訪れ、最後に A に戻る、最短の巡回路を探したいのです。`),
    });
    const treeNode = { 0: 'done' };
    snap({ line: 2, node: { ...treeNode }, msg: V.L('第一步：從 A 開始長出一棵最小生成樹（Prim 演算法）。現在樹上只有 A。', "Step one: grow a minimum spanning tree starting from A (Prim's algorithm). Right now the tree contains only A.", 'ステップ 1：A から最小全域木を育てていきます（プリム法）。いま木にあるのは A だけです。') });
    added.forEach(([p, c]) => {
      snap({
        line: 2,
        node: { ...treeNode, [c]: 'current' },
        edge: { [mstShown]: 'compare' },
        msg: V.L(`樹外的地點裡，離樹最近的是 ${nm(c)}：靠 ${nm(p)}–${nm(c)} 這條 ${fmt(d(p, c))} 公里的邊接上來。`,
          `Of the places outside the tree, ${nm(c)} is the closest. It joins through the edge ${nm(p)}–${nm(c)}, which is ${fmt(d(p, c))} km long.`,
          `木の外にある地点のうち、木にいちばん近いのは ${nm(c)} です。長さ ${fmt(d(p, c))} km の辺 ${nm(p)}–${nm(c)} でつながります。`),
      });
      treeNode[c] = 'done';
      mstShown++;
    });
    snap({
      line: 2,
      node: { ...treeNode },
      msg: V.L(`最小生成樹完成了，總長 ${fmt(mst)} 公里。任何一條旅程拿掉其中一段路，都會變成一棵生成樹，所以最佳旅程至少有 ${fmt(mst)} 公里——這是我們手上的「下限」。`,
        `The minimum spanning tree is done, ${fmt(mst)} km in total. Remove any one leg from any tour and what's left is a spanning tree, so the best tour is at least ${fmt(mst)} km long. That is the "lower bound" we now hold in our hands.`,
        `最小全域木ができました。長さの合計は ${fmt(mst)} km です。どんな巡回路も、1 区間を取り除くと全域木になるので、最適な巡回路は少なくとも ${fmt(mst)} km あります。これが手元にある「下限」です。`),
    });

    phase = 'walk';
    const sub = {}, seen = {};
    order.forEach((v, i) => {
      sub[v] = V.L(`第 ${i + 1} 站`, `stop ${i + 1}`, `${i + 1} 番目`);
      seen[v] = 'visited';
      let msg;
      if (i === 0) {
        msg = V.L('第二步：從 A 出發，對這棵樹做前序走訪（先拜訪自己，再依序拜訪每個孩子），記下每個地點「第一次被拜訪」的順序。A 是第 1 站。',
          'Step two: starting from A, walk the tree in preorder (visit a place first, then each of its children in turn), and write down the order in which each place is visited for the first time. A is stop 1.',
          'ステップ 2：A から出発して、この木を行きがけ順（先行順）でたどります（まず自分を訪れ、次に子を順番に訪れます）。各地点を「初めて訪れた」順番を記録します。A が 1 番目です。');
      } else if (parent[v] === order[i - 1]) {
        msg = V.L(`從 ${nm(order[i - 1])} 沿著樹往下走到 ${nm(v)}，它是第 ${i + 1} 站。`, `From ${nm(order[i - 1])}, walk down the tree to ${nm(v)}. It is stop ${i + 1}.`, `${nm(order[i - 1])} から木に沿って ${nm(v)} へ下ります。これが ${i + 1} 番目です。`);
      } else {
        const back = treePath(order[i - 1], parent[v]).slice(1);
        msg = V.L(`${nm(order[i - 1])} 底下已經沒有新的地點了，沿著樹退回 ${back.map(nm).join('、')}，再往下走到 ${nm(v)}，它是第 ${i + 1} 站。`,
          `There are no new places below ${nm(order[i - 1])}, so back up the tree to ${back.map(nm).join(', then ')}, and then walk down to ${nm(v)}. It is stop ${i + 1}.`,
          `${nm(order[i - 1])} の下にはもう新しい地点がないので、木に沿って ${back.map(nm).join('、')} へ戻り、そこから ${nm(v)} へ下ります。これが ${i + 1} 番目です。`);
      }
      snap({ line: i === 0 ? 12 : 9, node: { ...seen, [v]: 'current' }, nodeSub: { ...sub }, msg });
    });
    snap({
      line: 0,
      node: { ...seen },
      nodeSub: { ...sub },
      msg: V.L(`如果真的沿著樹完整走一圈（每條樹邊去一次、回來一次），路線是 ${walk.map(nm).join(' → ')}，總長剛好是 2 × ${fmt(mst)} = ${fmt(2 * mst)} 公里。只是這樣會重複經過一些地點。`,
        `If we really walked all the way around the tree (each tree edge once out and once back), the route would be ${walk.map(nm).join(' → ')}, exactly 2 × ${fmt(mst)} = ${fmt(2 * mst)} km in total. The catch is that it passes through some places more than once.`,
        `本当に木を一周まるごと歩くと（木の辺をそれぞれ行きと帰りで 1 回ずつ）、道順は ${walk.map(nm).join(' → ')} で、合計はちょうど 2 × ${fmt(mst)} = ${fmt(2 * mst)} km です。ただし、これだといくつかの地点を何度も通ってしまいます。`),
    });

    phase = 'tour';
    for (let i = 1; i < tour.length; i++) {
      const a = tour[i - 1], b = tour[i];
      const path = treePath(a, b);
      const skipped = path.slice(1, -1);
      const along = path.slice(1).reduce((s, v, k) => s + d(path[k], v), 0);
      const closing = i === tour.length - 1;
      let msg;
      if (!skipped.length) {
        msg = V.L(`從 ${nm(a)} 直接走到 ${nm(b)}，這一段本來就是樹邊，長 ${fmt(d(a, b))} 公里。`,
          `Go straight from ${nm(a)} to ${nm(b)}. This leg is already a tree edge, ${fmt(d(a, b))} km long.`,
          `${nm(a)} から ${nm(b)} へまっすぐ進みます。この区間はもともと木の辺で、長さは ${fmt(d(a, b))} km です。`);
      } else if (d(a, b) <= along) {
        msg = V.L(`從 ${nm(a)} 直接走到 ${nm(b)}，跳過已經去過的 ${skipped.map(nm).join('、')}。三角不等式保證這條捷徑（${fmt(d(a, b))} 公里）不會比沿著樹繞過去（${fmt(along)} 公里）更長。`,
          `Go straight from ${nm(a)} to ${nm(b)}, skipping ${skipped.map(nm).join(', ')}, which we've already visited. The triangle inequality guarantees that this shortcut (${fmt(d(a, b))} km) is no longer than going around along the tree (${fmt(along)} km).`,
          `${nm(a)} から ${nm(b)} へまっすぐ進み、訪問済みの ${skipped.map(nm).join('、')} を飛ばします。三角不等式により、この近道（${fmt(d(a, b))} km）は木に沿って回り込む道（${fmt(along)} km）より長くならないことが保証されています。`);
      } else {
        msg = V.L(`從 ${nm(a)} 直接走到 ${nm(b)}，跳過已經去過的 ${skipped.map(nm).join('、')}。這幾個點幾乎排成一直線，所以捷徑和沿著樹繞過去差不多長（四捨五入後是 ${fmt(d(a, b))} 和 ${fmt(along)} 公里）。`,
          `Go straight from ${nm(a)} to ${nm(b)}, skipping ${skipped.map(nm).join(', ')}, which we've already visited. These points lie almost in a straight line, so the shortcut and the route along the tree are about the same length (${fmt(d(a, b))} and ${fmt(along)} km after rounding).`,
          `${nm(a)} から ${nm(b)} へまっすぐ進み、訪問済みの ${skipped.map(nm).join('、')} を飛ばします。これらの点はほぼ一直線に並んでいるので、近道と木に沿った道はほとんど同じ長さです（四捨五入すると ${fmt(d(a, b))} km と ${fmt(along)} km）。`);
      }
      if (closing) msg = V.L(`最後回到起點：${msg}`, `Finally, back to the start. ${msg}`, `最後に出発点へ戻ります。${msg}`);
      snap({ line: 13, node: { ...seen, [b]: 'current' }, nodeSub: { ...sub }, edge: { [T0 + i - 1]: 'compare' }, msg });
      tourShown++;
    }
    snap({
      line: 13,
      node: { ...seen },
      nodeSub: { ...sub },
      msg: V.L(`旅程完成：${tour.map(nm).join(' → ')}，總長 ${fmt(tourLen)} 公里。抄捷徑只會讓路變短，所以它沒有超過完整繞樹一圈的 ${fmt(2 * mst)} 公里，也就一定不超過最佳旅程的 2 倍。`,
        `The tour is complete: ${tour.map(nm).join(' → ')}, ${fmt(tourLen)} km in total. Shortcuts can only make the route shorter, so it is no longer than the ${fmt(2 * mst)} km of the full walk around the tree, and therefore never more than twice the best tour.`,
        `巡回路が完成しました：${tour.map(nm).join(' → ')}、合計 ${fmt(tourLen)} km です。近道は道を短くするだけなので、木を一周する ${fmt(2 * mst)} km を超えません。したがって、最適な巡回路の 2 倍を超えることも決してありません。`),
    });

    phase = 'opt';
    const oEdge = {};
    for (let k = 0; k < n; k++) oEdge[O0 + k] = 'path';
    const same = Math.abs(optLen - tourLen) < 1e-6;
    snap({
      line: 0,
      nodeSub: { ...sub },
      edge: oEdge,
      msg: V.L(`為了對照，電腦試遍了全部 ${fact(n - 1) / 2} 種不同的旅程，最短的是 ${optTour.map(nm).join(' → ')}，長 ${fmt(optLen)} 公里（靛藍色）。${same ? '這一次 MST 近似剛好就找到了最佳旅程！' : `MST 近似的旅程是它的 ${ratio(tourLen, optLen)} 倍，比保證的 2 倍好得多。`}`,
        `For comparison, the computer tried all ${(fact(n - 1) / 2).toLocaleString(V.locale)} different tours. The shortest is ${optTour.map(nm).join(' → ')}, ${fmt(optLen)} km long (indigo). ${same ? 'This time the MST approximation found the best tour exactly!' : `The MST approximation's tour is ${ratio(tourLen, optLen)} times as long, much better than the guaranteed factor of 2.`}`,
        `比較のために、コンピューターが ${fact(n - 1) / 2} 通りの異なる巡回路をすべて試しました。最短は ${optTour.map(nm).join(' → ')} で、長さは ${fmt(optLen)} km です（藍色）。${same ? '今回は MST による近似が、ちょうど最適な巡回路を見つけました！' : `MST による近似の巡回路はその ${ratio(tourLen, optLen)} 倍で、保証された 2 倍よりずっと良い結果です。`}`),
    });
    snap({
      line: 0,
      nodeSub: { ...sub },
      edge: oEdge,
      msg: V.L(`小結：MST ≤ 最佳旅程（${fmt(mst)} ≤ ${fmt(optLen)}），而近似旅程 ≤ 2 × MST（${fmt(tourLen)} ≤ ${fmt(2 * mst)}），合起來就是近似旅程 ≤ 2 × 最佳旅程。如果再把樹上度數為奇數的點兩兩配對（Christofides 的做法），保證還能降到 1.5 倍。`,
        `To sum up: MST ≤ best tour (${fmt(mst)} ≤ ${fmt(optLen)}), and approximate tour ≤ 2 × MST (${fmt(tourLen)} ≤ ${fmt(2 * mst)}). Put together, approximate tour ≤ 2 × best tour. If you also pair up the tree's odd-degree vertices (the Christofides approach), the guarantee improves to 1.5 times.`,
        `まとめ：MST ≤ 最適な巡回路（${fmt(mst)} ≤ ${fmt(optLen)}）、そして近似の巡回路 ≤ 2 × MST（${fmt(tourLen)} ≤ ${fmt(2 * mst)}）。合わせると、近似の巡回路 ≤ 2 × 最適な巡回路です。さらに木の次数が奇数の頂点どうしをペアにすると（Christofides の方法）、保証は 1.5 倍まで良くなります。`),
    });
    return F;
  }

  function setupTsp(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['tree', V.L('最小生成樹', 'Minimum spanning tree', '最小全域木')],
      ['current', V.L('正在拜訪的地點', 'Place being visited', '訪問中の地点')],
      ['visited', V.L('已經拜訪', 'Visited', '訪問済み')],
      ['active', V.L('近似旅程', 'Approximate tour', '近似の巡回路')],
      ['path', V.L('最佳旅程', 'Best tour', '最適な巡回路')],
    ]);
    let spec = null, draw = null, gs = [];
    const player = new V.Player(fig, (f) => {
      if (f.spec !== spec) {
        spec = f.spec;
        draw = V.graph(stage, spec);
        gs = Array.from(stage.querySelectorAll('g.edge'));
      }
      draw(f);
      gs.forEach((el, k) => { el.style.opacity = f.vis[k] ? '' : '0'; });
    }, { speed: 1 });
    const nSel = V.el('select');
    [5, 6, 7, 8].forEach((k) => { const o = V.el('option', null, V.L(`${k} 個`, `${k} places`, `${k} か所`)); o.value = String(k); nSel.append(o); });
    nSel.value = V.narrow() ? '6' : '7';
    const run = () => player.load(tspFrames(randomPoints(+nSel.value, Math.random)));
    nSel.addEventListener('change', run);
    player.extra.append(V.field(V.L('地點數', 'Places', '地点の数'), nSel), V.button(V.L('換一組隨機地點', 'New random places', '別のランダムな地点'), run));
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. 集合覆蓋的貪婪法                                                 */
  /* ------------------------------------------------------------------ */
  const TRAP = { U: 6, sets: [[1, 2, 3], [4, 5, 6], [1, 2, 4, 5], [2, 3], [5, 6]] };

  function randomSetCover(rnd, U = 8, m = 6) {
    const sets = Array.from({ length: m }, () => {
      const size = 2 + Math.floor(rnd() * 3);
      return shuffleWith(Array.from({ length: U }, (_, k) => k + 1), rnd).slice(0, size);
    });
    for (let x = 1; x <= U; x++) if (!sets.some((s) => s.includes(x))) sets[Math.floor(rnd() * m)].push(x);
    sets.forEach((s) => s.sort((a, b) => a - b));
    return { U, sets };
  }

  function minSetCover(inst) {
    const m = inst.sets.length;
    let best = null;
    for (let mask = 1; mask < 1 << m; mask++) {
      const pick = bits(mask, m);
      if (best && pick.length >= best.length) continue;
      const cov = new Set();
      pick.forEach((i) => inst.sets[i].forEach((x) => cov.add(x)));
      if (cov.size === inst.U) best = pick;
    }
    return best || [];
  }

  function setCoverFrames(inst) {
    const F = [];
    const { U, sets } = inst;
    const m = sets.length;
    const nm = (i) => `S${i + 1}`;
    const covered = new Set(), chosen = [];
    const colLabels = Array.from({ length: U }, (_, k) => String(k + 1)).concat(V.L('新蓋住', 'New', '新たに'));
    const rowLabels = sets.map((_, i) => nm(i));
    const gainOf = (i) => sets[i].filter((x) => !covered.has(x)).length;
    const snap = (o) => {
      const grid = sets.map((s, i) => {
        const row = Array.from({ length: U }, (_, k) => (s.includes(k + 1) ? '●' : ''));
        row.push(chosen.includes(i) ? V.L('已選', 'chosen', '選択済') : o.showGain ? gainOf(i) : '');
        return row;
      });
      const states = {};
      sets.forEach((s, i) => s.forEach((x) => {
        if (chosen.includes(i)) states[`${i},${x - 1}`] = 'sorted';
        else if (covered.has(x)) states[`${i},${x - 1}`] = 'dim';
      }));
      Object.assign(states, o.states || {});
      F.push({ grid, rowLabels, colLabels, states, rowStates: o.rowStates || {}, line: o.line, msg: o.msg });
    };

    snap({
      line: 1,
      msg: V.L(`上面一排是要蓋住的 ${U} 個元素，左邊每一列是一個可以挑選的集合，● 表示這個集合含有這個元素。目標是挑最少的集合，把每個元素都蓋住。這是 NP 困難的問題，所以我們改用貪婪法：每次都挑「能蓋住最多新元素」的那個集合。`,
        `The top row lists the ${U} elements to cover, and each row on the left is a set you can choose; ● means the set contains that element. The goal is to choose as few sets as possible so that every element is covered. This problem is NP-hard, so we use a greedy method instead: each time, pick the set that "covers the most new elements."`,
        `上の行は覆いたい ${U} 個の要素、左の各行は選べる集合で、● はその集合がその要素を含むことを表します。目標は、できるだけ少ない集合を選んで、すべての要素を覆うことです。これは NP 困難な問題なので、代わりに貪欲法を使います。毎回「新しい要素をいちばん多く覆える」集合を選ぶのです。`),
    });
    let first = null;
    while (covered.size < U) {
      let best = -1;
      for (let i = 0; i < m; i++) if (!chosen.includes(i) && (best === -1 || gainOf(i) > gainOf(best))) best = i;
      const g = gainOf(best);
      const others = [];
      for (let i = 0; i < m; i++) if (!chosen.includes(i)) others.push(V.L(`${nm(i)} ${gainOf(i)} 個`, `${nm(i)}: ${gainOf(i)}`, `${nm(i)} は ${gainOf(i)} 個`));
      const tie = sets.some((_, i) => i !== best && !chosen.includes(i) && gainOf(i) === g);
      const cand = {};
      sets[best].forEach((x) => { if (!covered.has(x)) cand[`${best},${x - 1}`] = 'compare'; });
      cand[`${best},${U}`] = 'compare';
      snap({
        line: 5,
        showGain: true,
        states: cand,
        rowStates: { [best]: 'compare' },
        msg: V.L(`還有 ${U - covered.size} 個元素沒被蓋住。最右邊一欄是每個集合「還能新蓋住幾個」：${others.join('、')}。${nm(best)} 最多（${g} 個），選它${tie ? '（同分時先選編號小的）' : ''}。`,
          `${U - covered.size === 1 ? '1 element is' : `${U - covered.size} elements are`} still uncovered. The rightmost column shows how many new elements each set could still cover: ${others.join(', ')}. ${nm(best)} has the most (${g}), so we choose it${tie ? ' (on a tie, we take the lower-numbered set first)' : ''}.`,
          `まだ覆われていない要素が ${U - covered.size} 個あります。いちばん右の列は、各集合が「あと何個新しく覆えるか」です：${others.join('、')}。${nm(best)} がいちばん多い（${g} 個）ので、これを選びます${tie ? '（同点のときは番号の小さいほうを先に選びます）' : ''}。`),
      });
      const newly = sets[best].filter((x) => !covered.has(x));
      chosen.push(best);
      if (first === null) first = best;
      const fresh = {};
      newly.forEach((x) => { fresh[`${best},${x - 1}`] = 'found'; });
      snap({
        line: 7,
        states: fresh,
        rowStates: { [best]: 'key' },
        msg: V.L(`把 ${nm(best)} 加進答案，元素 ${newly.join('、')} 被蓋住了。`,
          `Add ${nm(best)} to the answer. ${newly.length === 1 ? `Element ${newly[0]} is` : `Elements ${newly.join(', ')} are`} now covered.`,
          `${nm(best)} を答えに加えます。要素 ${newly.join('、')} が覆われました。`),
      });
      newly.forEach((x) => covered.add(x));
      snap({
        line: 8,
        msg: U - covered.size
          ? V.L(`已經蓋住 ${covered.size} 個元素，其他集合裡這些元素變淡了，因為它們不會再帶來新的貢獻。還剩 ${U - covered.size} 個元素。`,
            `${covered.size} elements are covered so far. They fade out in the other sets, because they won't contribute anything new anymore. ${U - covered.size === 1 ? '1 element remains' : `${U - covered.size} elements remain`}.`,
            `${covered.size} 個の要素が覆われました。ほかの集合にあるこれらの要素は、もう新しい貢献をしないので薄く表示します。残りは ${U - covered.size} 個です。`)
          : V.L(`${U} 個元素全部蓋住了。`, `All ${U} elements are covered.`, `${U} 個の要素がすべて覆われました。`),
      });
    }
    snap({ line: 9, msg: V.L(`貪婪法一共挑了 ${chosen.length} 個集合：${chosen.map(nm).join('、')}。`, `The greedy method chose ${chosen.length} sets in all: ${chosen.map(nm).join(', ')}.`, `貪欲法が選んだ集合は全部で ${chosen.length} 個です：${chosen.map(nm).join('、')}。`) });

    const opt = minSetCover(inst);
    const ostates = {};
    sets.forEach((s, i) => s.forEach((x) => { ostates[`${i},${x - 1}`] = opt.includes(i) ? 'found' : 'dim'; }));
    const rowStates = {};
    opt.forEach((i) => { rowStates[i] = 'key'; });
    const maxSize = Math.max(...sets.map((s) => s.length));
    let H = 0;
    for (let k = 1; k <= maxSize; k++) H += 1 / k;
    snap({
      line: 0,
      states: ostates,
      rowStates,
      msg: V.L(`電腦試遍了全部 2^${m} = ${1 << m} 種挑法，最少只要 ${opt.length} 個集合：${opt.map(nm).join('、')}（青綠色）。${chosen.length === opt.length ? '這一次貪婪法剛好也是最好的。' : `貪婪法多用了 ${chosen.length - opt.length} 個：它被第一步「看起來最划算」的 ${nm(first)} 吸引了，之後只好再花集合去收拾零散的元素。`}可以證明，貪婪法用的集合數最多是最佳的 H(s) 倍，s 是最大集合的大小；這裡 s = ${maxSize}，H(s) = 1 + 1/2 + … + 1/${maxSize} ≈ ${H.toFixed(2)}。`,
        `The computer tried all 2^${m} = ${1 << m} ways of choosing, and the minimum is just ${opt.length} ${opt.length === 1 ? 'set' : 'sets'}: ${opt.map(nm).join(', ')} (teal). ${chosen.length === opt.length ? 'This time the greedy method happens to be optimal too. ' : `The greedy method used ${chosen.length - opt.length} more: it was lured by ${nm(first)}, which "looked like the best deal" at the first step, and then had to spend extra sets mopping up scattered elements. `}One can prove that the greedy method uses at most H(s) times as many sets as the best answer, where s is the size of the largest set; here s = ${maxSize}, and H(s) = 1 + 1/2 + … + 1/${maxSize} ≈ ${H.toFixed(2)}.`,
        `コンピューターが 2^${m} = ${1 << m} 通りの選び方をすべて試したところ、最小は ${opt.length} 個の集合で足ります：${opt.map(nm).join('、')}（青緑）。${chosen.length === opt.length ? '今回は貪欲法もちょうど最適でした。' : `貪欲法は ${chosen.length - opt.length} 個多く使いました。最初の一手で「いちばんお得に見えた」${nm(first)} に引き寄せられ、そのあと散らばった要素を片付けるために、集合を余計に使うことになったのです。`}貪欲法が使う集合の数は、多くても最適解の H(s) 倍であることが証明できます。s は最大の集合の大きさで、ここでは s = ${maxSize}、H(s) = 1 + 1/2 + … + 1/${maxSize} ≈ ${H.toFixed(2)} です。`),
    });
    return F;
  }

  function setupSetCover(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: V.L('集合＼元素', 'Set \\ element', '集合＼要素') }), [
      ['compare', V.L('這一輪最划算的集合', 'Best deal this round', 'この回でいちばんお得な集合')],
      ['found', V.L('剛被蓋住的元素', 'Just covered', '覆われたばかりの要素')],
      ['sorted', V.L('已選集合', 'Chosen sets', '選んだ集合')],
      ['dim', V.L('已經被蓋住的元素', 'Already covered', 'すでに覆われた要素')],
    ]);
    const run = (inst) => player.load(setCoverFrames(inst));
    player.extra.append(
      V.button(V.L('換一組隨機集合', 'New random sets', '別のランダムな集合'), () => run(randomSetCover(Math.random, V.narrow() ? 6 : 8, 6))),
      V.button(V.L('會讓貪婪法吃虧的例子', 'An example that trips up greedy', '貪欲法が損をする例'), () => run(TRAP)),
    );
    run(randomSetCover(Math.random, V.narrow() ? 6 : 8, 6));
  }

  /* ------------------------------------------------------------------ */
  const testGraph = { n: 6, edges: [[0, 1], [0, 2], [1, 2], [1, 3], [2, 4], [3, 4], [4, 5]], names: NAMES.slice(0, 6).split(''), layout: 'circle' };
  V.register('ch35-vertex-cover', setupCover, () => {
    const rg = randomGraph(7, seeded(35));
    return [
      coverFrames(testGraph, [0, 1, 2, 3, 4, 5, 6]),
      coverFrames(testGraph, [6, 5, 4, 3, 2, 1, 0]),
      coverFrames(starGraph(7), [2, 0, 1, 3, 4, 5]),
      coverFrames(matchingGraph(4), [3, 2, 1, 0]),
      coverFrames(rg, shuffleWith(rg.edges.map((_, k) => k), seeded(7))),
    ];
  });
  V.register('ch35-tsp', setupTsp, () => [5, 6, 7, 8].map((n) => tspFrames(randomPoints(n, seeded(100 + n)))));
  V.register('ch35-set-cover', setupSetCover, () => [setCoverFrames(TRAP), setCoverFrames(randomSetCover(seeded(5))), setCoverFrames(randomSetCover(seeded(9), 6, 6))]);
})();
