/*
 * 第 19 章　不相交集合（Disjoint Sets / Union-Find）
 *   ch19-dsu-forest      森林遊樂場：自己做 union、find，開關「按秩合併」與「路徑壓縮」，下方是同步的 parent 陣列
 *   ch19-dsu-components  一條一條加邊，數連通塊，順便找出多餘（會形成環）的邊
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 純資料結構                                                          */
  /* ------------------------------------------------------------------ */
  const makeDsu = (n) => ({ parent: V.span(0, n - 1), rank: Array(n).fill(0) });

  /** 不修改任何東西，單純往上找代表（畫面顯示用）。 */
  const rootOf = (D, x) => { while (D.parent[x] !== x) x = D.parent[x]; return x; };

  const groups = (D) => D.parent.filter((p, i) => p === i).length;

  function depthOf(D, x) { let d = 0; while (D.parent[x] !== x) { x = D.parent[x]; d++; } return d; }
  const tallest = (D) => Math.max(0, ...D.parent.map((_, i) => depthOf(D, i)));

  /** 每個點的子樹高度（打開「按秩合併」時，用它當作一開始的秩）。 */
  function heights(D) {
    const h = Array(D.parent.length).fill(0);
    D.parent.forEach((_, i) => {
      let x = i, d = 0;
      while (D.parent[x] !== x) { x = D.parent[x]; d++; if (h[x] < d) h[x] = d; }
    });
    return h;
  }

  function forestOf(D, look, showRank) {
    const n = D.parent.length, kids = Array.from({ length: n }, () => []);
    D.parent.forEach((p, i) => { if (p !== i) kids[p].push(i); });
    const build = (i) => ({
      label: String(i),
      cls: look.cls[i] || '',
      sub: showRank ? `秩 ${D.rank[i]}` : '',
      edgeCls: look.edge[i] || '',
      children: kids[i].map(build),
    });
    return V.span(0, n - 1).filter((i) => D.parent[i] === i).map(build);
  }

  function snapper(D, opts, F) {
    return (line, msg, cls = {}, edge = {}) => {
      if (!F) return;
      const marks = {};
      D.parent.forEach((p, i) => { if (p === i) marks[i] = '根'; });
      F.push({ forest: forestOf(D, { cls, edge }, opts.rank), cells: D.parent.slice(), states: Object.assign({}, cls), marks, line, msg });
    };
  }

  function find(D, x, opts, snap) {
    const path = [x];
    let r = x;
    if (D.parent[x] === x) {
      snap(4, `find(${x})：${x} 的 parent 就是它自己，所以 ${x} 就是這一組的代表，一步都不用走。`, { [x]: 'found' });
      return x;
    }
    snap(3, `find(${x})：從 ${x} 出發，沿著 parent 一路往上走，走到「parent 就是自己」的那個點，它就是這一組的代表。`, { [x]: 'current' });
    const look = () => {
      const cls = {}, edge = {};
      path.forEach((v) => { cls[v] = 'path'; if (v !== path[path.length - 1]) edge[v] = 'path'; });
      return { cls, edge };
    };
    while (D.parent[r] !== r) {
      const p = D.parent[r];
      const { cls, edge } = look();
      cls[p] = 'current';
      edge[r] = 'path';
      snap(5, `${r} 的 parent 是 ${p}，不是自己，所以繼續往上走到 ${p}。`, cls, edge);
      r = p;
      path.push(r);
    }
    const steps = path.length - 1;
    const done = look();
    done.cls[r] = 'found';
    const moved = path.slice(0, -1).filter((v) => D.parent[v] !== r);
    snap(4, `${r} 的 parent 就是它自己，所以 ${r} 是代表。從 ${x} 出發，一共往上走了 ${steps} 步。${opts.compress && !moved.length ? `路上的點本來就直接指向 ${r}，不需要壓縮。` : ''}`, done.cls, done.edge);
    if (opts.compress && moved.length) {
      moved.forEach((v) => { D.parent[v] = r; });
      const cls = { [r]: 'found' }, edge = {};
      moved.forEach((v) => { cls[v] = 'swap'; edge[v] = 'active'; });
      snap(7, `路徑壓縮：把剛剛路上經過的 ${moved.join('、')} 都直接改成指向代表 ${r}。樹變矮了，下次再對它們做 find，一步就能走到。`, cls, edge);
    }
    return r;
  }

  function union(D, a, b, opts, snap) {
    if (a === b) {
      snap(12, `union(${a}, ${b})：兩個參數是同一個點，它當然和自己在同一組，什麼都不用做。`, { [a]: 'key' });
      return false;
    }
    snap(10, `union(${a}, ${b})：想把 ${a} 所在的組和 ${b} 所在的組合成一組。第一件事，是分別找出兩組的代表。`, { [a]: 'key', [b]: 'key' });
    let ra = find(D, a, opts, snap);
    let rb = find(D, b, opts, snap);
    if (ra === rb) {
      snap(12, `${a} 和 ${b} 的代表都是 ${ra}，它們本來就在同一組，什麼都不用做。`, { [ra]: 'found', [a]: 'key', [b]: 'key' });
      return false;
    }
    if (opts.rank) {
      let msg;
      if (D.rank[ra] === D.rank[rb]) {
        msg = `按秩合併：兩個代表 ${ra} 和 ${rb} 的秩一樣都是 ${D.rank[ra]}，誰接到誰底下都可以，這裡讓 ${rb} 掛到 ${ra} 底下。`;
      } else {
        if (D.rank[ra] < D.rank[rb]) [ra, rb] = [rb, ra];
        msg = `按秩合併：${ra} 的秩是 ${D.rank[ra]}，比 ${rb} 的秩 ${D.rank[rb]} 大，所以讓比較矮的 ${rb} 掛到 ${ra} 底下。矮的樹接到高的樹下面，整體的高度不會增加。`;
      }
      snap(13, msg, { [ra]: 'pivot', [rb]: 'compare' });
    }
    D.parent[rb] = ra;
    snap(15, opts.rank
      ? `把 ${rb} 的 parent 改成 ${ra}：整棵以 ${rb} 為根的樹，現在掛在 ${ra} 底下了。`
      : `沒有開啟按秩合併，就直接照順序，把 ${b} 那一組的代表 ${rb} 掛到 ${a} 那一組的代表 ${ra} 底下。這樣做很省事，但運氣不好時，樹會越疊越高。`,
    { [ra]: 'found', [rb]: 'swap' }, { [rb]: 'active' });
    if (opts.rank && D.rank[ra] === D.rank[rb]) {
      D.rank[ra] += 1;
      snap(17, `兩棵樹原本的秩一樣，接在一起之後可能多出一層，所以 ${ra} 的秩加 1，變成 ${D.rank[ra]}。`, { [ra]: 'changed' });
    }
    return true;
  }

  function wrapUp(D, opts, snap, head) {
    const h = tallest(D);
    snap(0, `${head}現在一共有 ${groups(D)} 組，最高的一棵樹高度是 ${h}${h >= 4 ? '，有點高了，find 會走比較多步' : ''}。`);
  }

  function opFrames(D, op, opts) {
    const F = [];
    const snap = snapper(D, opts, F);
    if (op.type === 'union') {
      union(D, op.a, op.b, opts, snap);
      wrapUp(D, opts, snap, `union(${op.a}, ${op.b}) 完成。`);
    } else {
      const r = find(D, op.x, opts, snap);
      wrapUp(D, opts, snap, `find(${op.x}) 回傳 ${r}。`);
    }
    return F;
  }

  function resetFrames(D, opts) {
    const F = [];
    snapper(D, opts, F)(0, `一開始，${D.parent.length} 個數字各自成為一組：每個點的 parent 都指向自己，所以每個點都是自己的代表，也就是一棵只有根的小樹。下方的 parent 陣列和上面的森林永遠保持同步。`);
    return F;
  }

  function randomFrames(D, opts, pairs) {
    const F = [];
    const snap = snapper(D, opts, F);
    pairs.forEach(([a, b]) => union(D, a, b, opts, snap));
    wrapUp(D, opts, snap, `${pairs.length} 次 union 都做完了。`);
    return F;
  }

  /** 關掉兩個技巧時，union(1, 0)、union(2, 0)…… 會疊出一條長鏈。 */
  function chainFrames(n) {
    const D = makeDsu(n), opts = { rank: false, compress: false };
    for (let k = 1; k < n; k++) union(D, k, 0, opts, () => {});
    const F = [];
    const snap = snapper(D, opts, F);
    snap(0, `我們關掉兩個技巧，依序做了 union(1, 0)、union(2, 0)、…、union(${n - 1}, 0)。每一次，都是把「舊的那一大組」的代表，掛到一個單獨的新點底下，結果疊成一條長長的鏈。`);
    find(D, 0, opts, snap);
    snap(0, `find(0) 走了 ${n - 1} 步才找到代表 ${n - 1}。如果這樣的 find 重複做很多次，就會很慢。試著勾選「路徑壓縮」，再按一次 find(0) 看看。`);
    return { D, F };
  }

  /* ---------- 連通塊 ---------- */
  const CC_NODES = [
    { id: 0, x: 60, y: 70 }, { id: 1, x: 180, y: 40 }, { id: 2, x: 110, y: 190 }, { id: 3, x: 240, y: 160 },
    { id: 4, x: 335, y: 70 }, { id: 5, x: 460, y: 50 }, { id: 6, x: 385, y: 200 }, { id: 7, x: 495, y: 175 },
  ];
  const CC_POOL = [[0, 1], [0, 2], [1, 2], [1, 3], [2, 3], [3, 4], [1, 4], [4, 5], [4, 6], [5, 6], [6, 7], [5, 7], [3, 6]];
  const CC_SAMPLE = [[0, 1], [4, 5], [1, 2], [6, 7], [0, 2], [5, 7], [4, 6]];

  function componentFrames(n, edges) {
    const D = makeDsu(n), opts = { rank: true, compress: true }, quiet = () => {};
    const F = [], edgeState = {};
    let count = n;
    const subs = () => {
      const s = {};
      for (let v = 0; v < n; v++) s[v] = `代表 ${rootOf(D, v)}`;
      return s;
    };
    const snap = (line, msg, node = {}, edge = {}) => F.push({ node, nodeSub: subs(), edge: Object.assign({}, edgeState, edge), line, msg });
    snap(2, `一開始有 ${n} 個點，還沒有任何邊。每個點自己就是一個連通塊（connected component），代表就是自己。`);
    snap(3, `count = ${n}：目前有 ${n} 個連通塊。接下來一條一條地看每一條邊。`);
    edges.forEach(([u, v], e) => {
      const ru = rootOf(D, u), rv = rootOf(D, v);
      snap(5, `第 ${e + 1} 條邊連接 ${u} 和 ${v}。find(${u}) = ${ru}，find(${v}) = ${rv}。`, { [u]: 'current', [v]: 'current' }, { [e]: 'active' });
      if (ru !== rv) {
        union(D, u, v, opts, quiet);
        count -= 1;
        edgeState[e] = 'tree';
        snap(8, `代表不一樣，表示 ${u} 和 ${v} 原本不連通。把兩組合併，連通塊從 ${count + 1} 個變成 ${count} 個。`, { [u]: 'found', [v]: 'found' });
      } else {
        edgeState[e] = 'bad';
        snap(7, `代表都是 ${ru}，表示 ${u} 和 ${v} 早就連通了。這條邊沒有讓連通塊變少，反而在圖裡圍出一個環（cycle）；在 Kruskal 演算法裡，這種邊會被跳過。`, { [u]: 'bad', [v]: 'bad' });
      }
    });
    const byRoot = {};
    for (let v = 0; v < n; v++) (byRoot[rootOf(D, v)] = byRoot[rootOf(D, v)] || []).push(v);
    const text = Object.values(byRoot).map((g) => `{${g.join(', ')}}`).join('、');
    snap(10, `所有的邊都看完了，答案是 ${count} 個連通塊：${text}。綠色的邊合起來，剛好是每一塊各自的一棵生成樹（spanning tree）；紅色的邊都是多出來的。`);
    return F;
  }

  /* ------------------------------------------------------------------ */
  /* 畫面                                                                */
  /* ------------------------------------------------------------------ */
  function numberInput(value, max) {
    const input = V.el('input');
    input.type = 'number';
    input.min = '0';
    input.max = String(max);
    input.value = String(value);
    return input;
  }

  function checkbox(label, checked) {
    const box = V.el('input');
    box.type = 'checkbox';
    box.checked = checked;
    return { box, field: V.field(label, box) };
  }

  function setupForest(fig) {
    const n = V.narrow() ? 8 : 10;
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div', 'viz-stage viz-sub');
    const caption = V.el('p', 'viz-caption', 'parent 陣列：格子上方是 parent[i]，下方的小字是 i；寫著「根」的就是代表。');
    const bottom = V.el('div', 'viz-stage viz-sub');
    stage.replaceChildren(top, caption, bottom);
    const drawTree = V.tree(top, { gapX: 46, gapY: 72, label: '不相交集合森林' });
    const drawCells = V.cells(bottom);
    V.legend(fig, [['current', '正在看的點'], ['path', 'find 走過的路'], ['found', '代表（根）'], ['swap', '剛剛改了 parent 的點'], ['key', 'union 的兩個點']]);
    const player = new V.Player(fig, (f) => { drawTree(f); drawCells(f); });

    let D = makeDsu(n);
    const rank = checkbox('按秩合併', true);
    const comp = checkbox('路徑壓縮', true);
    const opts = () => ({ rank: rank.box.checked, compress: comp.box.checked });
    const a = numberInput(3, n - 1), b = numberInput(5, n - 1), x = numberInput(3, n - 1);
    const valid = (input) => {
      const v = parseInt(input.value, 10);
      return Number.isInteger(v) && v >= 0 && v < n ? v : null;
    };
    const oops = () => player.load([Object.assign({}, snapperFrame(D, opts()), { msg: `請輸入 0 到 ${n - 1} 之間的整數。` })]);
    const doUnion = () => {
      const p = valid(a), q = valid(b);
      if (p == null || q == null) { oops(); return; }
      player.load(opFrames(D, { type: 'union', a: p, b: q }, opts()));
      player.play();
    };
    const doFind = () => {
      const p = valid(x);
      if (p == null) { oops(); return; }
      player.load(opFrames(D, { type: 'find', x: p }, opts()));
      player.play();
    };
    rank.box.addEventListener('change', () => {
      if (rank.box.checked) D.rank = heights(D);
      player.load([Object.assign({}, snapperFrame(D, opts()), {
        msg: rank.box.checked ? '打開了按秩合併：每棵樹的根記錄一個「秩」，它是樹高的上限。合併時，秩小的樹會接到秩大的樹底下。' : '關掉了按秩合併：之後的 union 會直接把第二組的代表掛到第一組的代表底下，不管誰高誰矮。',
      })]);
    });
    comp.box.addEventListener('change', () => {
      player.load([Object.assign({}, snapperFrame(D, opts()), {
        msg: comp.box.checked ? '打開了路徑壓縮：每次 find 走完之後，會把路上經過的點都直接接到代表底下。' : '關掉了路徑壓縮：find 只會往上走、找到代表，不會改動任何 parent。',
      })]);
    });
    [a, b].forEach((inp) => inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') doUnion(); }));
    x.addEventListener('keydown', (e) => { if (e.key === 'Enter') doFind(); });
    const unionBox = V.el('span', 'viz-field');
    unionBox.append(V.el('span', null, 'union('), a, V.el('span', null, ','), b, V.el('span', null, ')'));
    const findBox = V.el('span', 'viz-field');
    findBox.append(V.el('span', null, 'find('), x, V.el('span', null, ')'));
    player.extra.append(
      unionBox, V.button('合併', doUnion),
      findBox, V.button('找代表', doFind),
      rank.field, comp.field,
      V.button('隨機做 5 次 union', () => {
        const pairs = Array.from({ length: 5 }, () => [V.rand(0, n - 1), V.rand(0, n - 1)]);
        player.load(randomFrames(D, opts(), pairs));
        player.play();
      }),
      V.button('長鏈情境', () => {
        rank.box.checked = false;
        comp.box.checked = false;
        const r = chainFrames(n);
        D = r.D;
        x.value = '0';
        player.load(r.F);
      }),
      V.button('重新開始', () => { D = makeDsu(n); player.load(resetFrames(D, opts())); }),
    );
    player.load(resetFrames(D, opts()));
  }

  function snapperFrame(D, opts) {
    const F = [];
    snapper(D, opts, F)(0, '');
    return F[0];
  }

  function setupComponents(fig) {
    let draw = null, stageRef = null, current = CC_SAMPLE;
    const player = V.mount(fig, (stage) => {
      stageRef = stage;
      return (f) => { if (draw) draw(f); };
    }, [['current', '這條邊的兩個端點'], ['active', '正在檢查的邊'], ['tree', '讓兩塊合併的邊'], ['bad', '多出來、會形成環的邊']]);
    const load = (edges) => {
      current = edges;
      draw = V.graph(stageRef, { width: 560, height: 250, nodes: CC_NODES, edges: current.map(([u, v]) => ({ u, v })), r: 20, label: '由 8 個點和一些邊組成的圖' });
      player.load(componentFrames(CC_NODES.length, current));
    };
    player.extra.append(
      V.button('換一張隨機的圖', () => load(V.shuffle(CC_POOL.slice()).slice(0, V.rand(6, 9)))),
      V.button('回到範例', () => load(CC_SAMPLE)),
    );
    load(CC_SAMPLE);
  }

  /* ------------------------------------------------------------------ */
  /* 離線自我檢查：四種開關組合都和「直接標記組別」的暴力法比對           */
  /* ------------------------------------------------------------------ */
  function selftest() {
    let seed = 19;
    const rnd = (k) => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor((seed / 2147483648) * k); };
    const lists = [];
    [[true, true], [true, false], [false, true], [false, false]].forEach(([r, c]) => {
      const opts = { rank: r, compress: c }, n = 10, D = makeDsu(n), label = V.span(0, n - 1);
      for (let step = 0; step < 40; step++) {
        const p = rnd(n), q = rnd(n);
        const F = opFrames(D, step % 3 ? { type: 'union', a: p, b: q } : { type: 'find', x: p }, opts);
        if (step % 3) {
          const lp = label[p], lq = label[q];
          for (let k = 0; k < n; k++) if (label[k] === lq) label[k] = lp;
        }
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
          if ((rootOf(D, i) === rootOf(D, j)) !== (label[i] === label[j])) throw new Error('union-find 的結果和暴力法不同');
        }
        if (r && !c) for (let i = 0; i < n; i++) if (depthOf(D, i) > Math.log2(n)) throw new Error('按秩合併之後樹太高了');
        if (step < 6) lists.push(F);
      }
    });
    return lists;
  }

  V.register('ch19-dsu-forest', setupForest, () => {
    const D = makeDsu(8), o = { rank: true, compress: true };
    return selftest().concat([resetFrames(D, o), randomFrames(D, o, [[1, 2], [3, 4], [2, 4], [5, 5], [6, 1]]), chainFrames(10).F]);
  });
  V.register('ch19-dsu-components', setupComponents, () => [componentFrames(8, CC_SAMPLE), componentFrames(8, CC_POOL), componentFrames(3, [])]);
})();
