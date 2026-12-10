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
      sub: showRank ? V.L(`秩 ${D.rank[i]}`, `rank ${D.rank[i]}`, `ランク ${D.rank[i]}`) : '',
      edgeCls: look.edge[i] || '',
      children: kids[i].map(build),
    });
    return V.span(0, n - 1).filter((i) => D.parent[i] === i).map(build);
  }

  function snapper(D, opts, F) {
    return (line, msg, cls = {}, edge = {}) => {
      if (!F) return;
      const marks = {};
      D.parent.forEach((p, i) => { if (p === i) marks[i] = V.L('根', 'root', '根'); });
      F.push({ forest: forestOf(D, { cls, edge }, opts.rank), cells: D.parent.slice(), states: Object.assign({}, cls), marks, line, msg });
    };
  }

  function find(D, x, opts, snap) {
    const path = [x];
    let r = x;
    if (D.parent[x] === x) {
      snap(4, V.L(
        `find(${x})：${x} 的 parent 就是它自己，所以 ${x} 就是這一組的代表，一步都不用走。`,
        `find(${x}): ${x}'s parent is itself, so ${x} is the representative of this group, with no steps needed at all.`,
        `find(${x})：${x} の parent は自分自身なので、${x} がこのグループの代表です。1 歩も進む必要はありません。`), { [x]: 'found' });
      return x;
    }
    snap(3, V.L(
      `find(${x})：從 ${x} 出發，沿著 parent 一路往上走，走到「parent 就是自己」的那個點，它就是這一組的代表。`,
      `find(${x}): start at ${x} and follow parent all the way up to the node whose parent is itself; that node is the representative of this group.`,
      `find(${x})：${x} から出発して parent をたどって上へ進み、「parent が自分自身」の点に着いたら、それがこのグループの代表です。`), { [x]: 'current' });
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
      snap(5, V.L(
        `${r} 的 parent 是 ${p}，不是自己，所以繼續往上走到 ${p}。`,
        `${r}'s parent is ${p}, not itself, so keep climbing up to ${p}.`,
        `${r} の parent は ${p} で自分自身ではないので、${p} へ上がります。`), cls, edge);
      r = p;
      path.push(r);
    }
    const steps = path.length - 1;
    const done = look();
    done.cls[r] = 'found';
    const moved = path.slice(0, -1).filter((v) => D.parent[v] !== r);
    snap(4, V.L(
      `${r} 的 parent 就是它自己，所以 ${r} 是代表。從 ${x} 出發，一共往上走了 ${steps} 步。${opts.compress && !moved.length ? `路上的點本來就直接指向 ${r}，不需要壓縮。` : ''}`,
      `${r}'s parent is itself, so ${r} is the representative. Starting from ${x}, we climbed ${steps} ${steps === 1 ? 'step' : 'steps'} in all.${opts.compress && !moved.length ? ` The nodes along the way already point straight at ${r}, so there's nothing to compress.` : ''}`,
      `${r} の parent は自分自身なので、${r} が代表です。${x} から出発して、全部で ${steps} 歩上がりました。${opts.compress && !moved.length ? `途中の点はもともと ${r} を直接指しているので、圧縮は必要ありません。` : ''}`), done.cls, done.edge);
    if (opts.compress && moved.length) {
      moved.forEach((v) => { D.parent[v] = r; });
      const cls = { [r]: 'found' }, edge = {};
      moved.forEach((v) => { cls[v] = 'swap'; edge[v] = 'active'; });
      snap(7, V.L(
        `路徑壓縮：把剛剛路上經過的 ${moved.join('、')} 都直接改成指向代表 ${r}。樹變矮了，下次再對它們做 find，一步就能走到。`,
        `Path compression: make ${moved.join(', ')}, which we just passed on the way up, point straight at the representative ${r}. The tree got shorter, so the next find on any of them takes a single step.`,
        `経路圧縮：いま通ってきた ${moved.join('、')} を、すべて代表 ${r} を直接指すように変えます。木が低くなったので、次にこれらで find をすると 1 歩で着きます。`), cls, edge);
    }
    return r;
  }

  function union(D, a, b, opts, snap) {
    if (a === b) {
      snap(12, V.L(
        `union(${a}, ${b})：兩個參數是同一個點，它當然和自己在同一組，什麼都不用做。`,
        `union(${a}, ${b}): both arguments are the same node, which is of course in the same group as itself, so there's nothing to do.`,
        `union(${a}, ${b})：2 つの引数が同じ点です。自分自身と同じグループなのは当然なので、何もしません。`), { [a]: 'key' });
      return false;
    }
    snap(10, V.L(
      `union(${a}, ${b})：想把 ${a} 所在的組和 ${b} 所在的組合成一組。第一件事，是分別找出兩組的代表。`,
      `union(${a}, ${b}): we want to merge ${a}'s group and ${b}'s group into one. The first job is to find the representative of each group.`,
      `union(${a}, ${b})：${a} のグループと ${b} のグループを 1 つにまとめたいので、まずそれぞれのグループの代表を探します。`), { [a]: 'key', [b]: 'key' });
    let ra = find(D, a, opts, snap);
    let rb = find(D, b, opts, snap);
    if (ra === rb) {
      snap(12, V.L(
        `${a} 和 ${b} 的代表都是 ${ra}，它們本來就在同一組，什麼都不用做。`,
        `${a} and ${b} both have representative ${ra}, so they're already in the same group and there's nothing to do.`,
        `${a} と ${b} の代表はどちらも ${ra} で、もともと同じグループなので、何もしません。`), { [ra]: 'found', [a]: 'key', [b]: 'key' });
      return false;
    }
    if (opts.rank) {
      let msg;
      if (D.rank[ra] === D.rank[rb]) {
        msg = V.L(
          `按秩合併：兩個代表 ${ra} 和 ${rb} 的秩一樣都是 ${D.rank[ra]}，誰接到誰底下都可以，這裡讓 ${rb} 掛到 ${ra} 底下。`,
          `Union by rank: the two representatives ${ra} and ${rb} have the same rank, ${D.rank[ra]}, so either can go under the other. Here we hang ${rb} under ${ra}.`,
          `ランクによる併合：2 つの代表 ${ra} と ${rb} のランクはどちらも ${D.rank[ra]} なので、どちらをどちらの下につないでもかまいません。ここでは ${rb} を ${ra} の下につなぎます。`);
      } else {
        if (D.rank[ra] < D.rank[rb]) [ra, rb] = [rb, ra];
        msg = V.L(
          `按秩合併：${ra} 的秩是 ${D.rank[ra]}，比 ${rb} 的秩 ${D.rank[rb]} 大，所以讓比較矮的 ${rb} 掛到 ${ra} 底下。矮的樹接到高的樹下面，整體的高度不會增加。`,
          `Union by rank: ${ra} has rank ${D.rank[ra]}, larger than ${rb}'s rank of ${D.rank[rb]}, so the shorter ${rb} goes under ${ra}. Hanging a short tree under a tall one doesn't make the whole thing any taller.`,
          `ランクによる併合：${ra} のランクは ${D.rank[ra]} で、${rb} のランク ${D.rank[rb]} より大きいので、低いほうの ${rb} を ${ra} の下につなぎます。低い木を高い木の下につなげば、全体の高さは増えません。`);
      }
      snap(13, msg, { [ra]: 'pivot', [rb]: 'compare' });
    }
    D.parent[rb] = ra;
    snap(15, opts.rank
      ? V.L(
        `把 ${rb} 的 parent 改成 ${ra}：整棵以 ${rb} 為根的樹，現在掛在 ${ra} 底下了。`,
        `Set ${rb}'s parent to ${ra}: the whole tree rooted at ${rb} now hangs under ${ra}.`,
        `${rb} の parent を ${ra} に変えます。${rb} を根とする木全体が、これで ${ra} の下にぶら下がりました。`)
      : V.L(
        `沒有開啟按秩合併，就直接照順序，把 ${b} 那一組的代表 ${rb} 掛到 ${a} 那一組的代表 ${ra} 底下。這樣做很省事，但運氣不好時，樹會越疊越高。`,
        `Union by rank is off, so we just go in order and hang ${rb}, the representative of ${b}'s group, under ${ra}, the representative of ${a}'s group. It's easy, but with bad luck the trees keep stacking up taller and taller.`,
        `ランクによる併合がオフなので、順番どおりに、${b} のグループの代表 ${rb} を ${a} のグループの代表 ${ra} の下につなぎます。手軽ですが、運が悪いと木がどんどん高くなります。`),
    { [ra]: 'found', [rb]: 'swap' }, { [rb]: 'active' });
    if (opts.rank && D.rank[ra] === D.rank[rb]) {
      D.rank[ra] += 1;
      snap(17, V.L(
        `兩棵樹原本的秩一樣，接在一起之後可能多出一層，所以 ${ra} 的秩加 1，變成 ${D.rank[ra]}。`,
        `The two trees had the same rank, so joining them may add a level. ${ra}'s rank goes up by 1, to ${D.rank[ra]}.`,
        `2 つの木のランクは同じだったので、つなぐと 1 段高くなるかもしれません。そこで ${ra} のランクに 1 を足して ${D.rank[ra]} にします。`), { [ra]: 'changed' });
    }
    return true;
  }

  function wrapUp(D, opts, snap, head) {
    const h = tallest(D);
    const g = groups(D);
    snap(0, V.L(
      `${head}現在一共有 ${groups(D)} 組，最高的一棵樹高度是 ${h}${h >= 4 ? '，有點高了，find 會走比較多步' : ''}。`,
      `${head} There ${g === 1 ? 'is now 1 group' : `are now ${g} groups`}, and the tallest tree has height ${h}${h >= 4 ? ', which is getting a bit tall, so find will take more steps' : ''}.`,
      `${head}いまのグループ数は ${g} で、いちばん高い木の高さは ${h} です${h >= 4 ? '。少し高くなってきたので、find の歩数が増えます' : ''}。`));
  }

  function opFrames(D, op, opts) {
    const F = [];
    const snap = snapper(D, opts, F);
    if (op.type === 'union') {
      union(D, op.a, op.b, opts, snap);
      wrapUp(D, opts, snap, V.L(`union(${op.a}, ${op.b}) 完成。`, `union(${op.a}, ${op.b}) is done.`, `union(${op.a}, ${op.b}) が終わりました。`));
    } else {
      const r = find(D, op.x, opts, snap);
      wrapUp(D, opts, snap, V.L(`find(${op.x}) 回傳 ${r}。`, `find(${op.x}) returns ${r}.`, `find(${op.x}) は ${r} を返します。`));
    }
    return F;
  }

  function resetFrames(D, opts) {
    const F = [];
    snapper(D, opts, F)(0, V.L(
      `一開始，${D.parent.length} 個數字各自成為一組：每個點的 parent 都指向自己，所以每個點都是自己的代表，也就是一棵只有根的小樹。下方的 parent 陣列和上面的森林永遠保持同步。`,
      `At the start, each of the ${D.parent.length} numbers is a group of its own: every node's parent points to itself, so every node is its own representative, a tiny tree that is just a root. The parent array below always stays in sync with the forest above.`,
      `最初、${D.parent.length} 個の数はそれぞれ 1 つのグループです。どの点も parent が自分自身を指しているので、どの点も自分の代表で、根だけの小さな木になっています。下の parent 配列は、上の森といつも同期しています。`));
    return F;
  }

  function randomFrames(D, opts, pairs) {
    const F = [];
    const snap = snapper(D, opts, F);
    pairs.forEach(([a, b]) => union(D, a, b, opts, snap));
    wrapUp(D, opts, snap, V.L(`${pairs.length} 次 union 都做完了。`, `All ${pairs.length} unions are done.`, `${pairs.length} 回の union がすべて終わりました。`));
    return F;
  }

  /** 關掉兩個技巧時，union(1, 0)、union(2, 0)…… 會疊出一條長鏈。 */
  function chainFrames(n) {
    const D = makeDsu(n), opts = { rank: false, compress: false };
    for (let k = 1; k < n; k++) union(D, k, 0, opts, () => {});
    const F = [];
    const snap = snapper(D, opts, F);
    snap(0, V.L(
      `我們關掉兩個技巧，依序做了 union(1, 0)、union(2, 0)、…、union(${n - 1}, 0)。每一次，都是把「舊的那一大組」的代表，掛到一個單獨的新點底下，結果疊成一條長長的鏈。`,
      `With both tricks turned off, we ran union(1, 0), union(2, 0), …, union(${n - 1}, 0) in order. Each time, the representative of "the old big group" was hung under a lone new node, and the result piled up into one long chain.`,
      `2 つの工夫をオフにして、union(1, 0)、union(2, 0)、…、union(${n - 1}, 0) を順に行いました。毎回「古い大きなグループ」の代表を、ひとりぼっちの新しい点の下につないだので、長い長い鎖になりました。`));
    find(D, 0, opts, snap);
    snap(0, V.L(
      `find(0) 走了 ${n - 1} 步才找到代表 ${n - 1}。如果這樣的 find 重複做很多次，就會很慢。試著勾選「路徑壓縮」，再按一次 find(0) 看看。`,
      `find(0) took ${n - 1} steps to reach the representative ${n - 1}. Repeating a find like this many times would be slow. Try checking "Path compression" and running find(0) once more.`,
      `find(0) は ${n - 1} 歩かかって、やっと代表 ${n - 1} に着きました。こんな find を何度も繰り返すと遅くなります。「経路圧縮」にチェックを入れて、もう一度 find(0) をやってみましょう。`));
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
      for (let v = 0; v < n; v++) s[v] = V.L(`代表 ${rootOf(D, v)}`, `rep ${rootOf(D, v)}`, `代表 ${rootOf(D, v)}`);
      return s;
    };
    const snap = (line, msg, node = {}, edge = {}) => F.push({ node, nodeSub: subs(), edge: Object.assign({}, edgeState, edge), line, msg });
    snap(2, V.L(
      `一開始有 ${n} 個點，還沒有任何邊。每個點自己就是一個連通塊（connected component），代表就是自己。`,
      `At the start there are ${n} vertices and no edges yet. Each vertex is a connected component by itself, and its own representative.`,
      `最初は ${n} 個の点があり、辺はまだありません。どの点もそれだけで 1 つの連結成分（connected component）で、代表は自分自身です。`));
    snap(3, V.L(
      `count = ${n}：目前有 ${n} 個連通塊。接下來一條一條地看每一條邊。`,
      `count = ${n}: there are ${n} connected components so far. Next, we look at the edges one at a time.`,
      `count = ${n}：いまは連結成分が ${n} 個あります。ここから辺を 1 本ずつ見ていきます。`));
    edges.forEach(([u, v], e) => {
      const ru = rootOf(D, u), rv = rootOf(D, v);
      snap(5, V.L(
        `第 ${e + 1} 條邊連接 ${u} 和 ${v}。find(${u}) = ${ru}，find(${v}) = ${rv}。`,
        `Edge ${e + 1} connects ${u} and ${v}. find(${u}) = ${ru} and find(${v}) = ${rv}.`,
        `${e + 1} 本目の辺は ${u} と ${v} を結びます。find(${u}) = ${ru}、find(${v}) = ${rv} です。`), { [u]: 'current', [v]: 'current' }, { [e]: 'active' });
      if (ru !== rv) {
        union(D, u, v, opts, quiet);
        count -= 1;
        edgeState[e] = 'tree';
        snap(8, V.L(
          `代表不一樣，表示 ${u} 和 ${v} 原本不連通。把兩組合併，連通塊從 ${count + 1} 個變成 ${count} 個。`,
          `The representatives differ, so ${u} and ${v} weren't connected before. Merge the two groups, and the connected components go from ${count + 1} to ${count}.`,
          `代表が違うので、${u} と ${v} はもともとつながっていませんでした。2 つのグループを併合すると、連結成分は ${count + 1} 個から ${count} 個になります。`), { [u]: 'found', [v]: 'found' });
      } else {
        edgeState[e] = 'bad';
        snap(7, V.L(
          `代表都是 ${ru}，表示 ${u} 和 ${v} 早就連通了。這條邊沒有讓連通塊變少，反而在圖裡圍出一個環（cycle）；在 Kruskal 演算法裡，這種邊會被跳過。`,
          `Both representatives are ${ru}, so ${u} and ${v} were already connected. This edge doesn't reduce the number of components; instead it closes a cycle in the graph. In Kruskal's algorithm, an edge like this gets skipped.`,
          `代表はどちらも ${ru} なので、${u} と ${v} はとっくにつながっています。この辺は連結成分を減らさず、かわりにグラフの中に閉路（cycle）を作ります。クラスカル法では、こういう辺は飛ばされます。`), { [u]: 'bad', [v]: 'bad' });
      }
    });
    const byRoot = {};
    for (let v = 0; v < n; v++) (byRoot[rootOf(D, v)] = byRoot[rootOf(D, v)] || []).push(v);
    const text = Object.values(byRoot).map((g) => `{${g.join(', ')}}`).join(V.L('、', ', ', '、'));
    snap(10, V.L(
      `所有的邊都看完了，答案是 ${count} 個連通塊：${text}。綠色的邊合起來，剛好是每一塊各自的一棵生成樹（spanning tree）；紅色的邊都是多出來的。`,
      `We've looked at every edge, and the answer is ${count} connected ${count === 1 ? 'component' : 'components'}: ${text}. Together, the green edges form exactly one spanning tree for each piece; the red edges are all extras.`,
      `すべての辺を見終わりました。答えは連結成分 ${count} 個：${text} です。緑の辺を合わせると、ちょうど各成分の全域木（spanning tree）になります。赤い辺はすべて余分なものです。`));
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
    const caption = V.el('p', 'viz-caption', V.L(
      'parent 陣列：格子上方是 parent[i]，下方的小字是 i；寫著「根」的就是代表。',
      'The parent array: each box shows parent[i] with the small i below it; the ones marked "root" are representatives.',
      'parent 配列：マスの中は parent[i]、その下の小さな字が i です。「根」と書いてあるのが代表です。'));
    const bottom = V.el('div', 'viz-stage viz-sub');
    stage.replaceChildren(top, caption, bottom);
    const drawTree = V.tree(top, { gapX: 46, gapY: 72, label: V.L('不相交集合森林', 'Disjoint-set forest', '素集合の森') });
    const drawCells = V.cells(bottom);
    V.legend(fig, [
      ['current', V.L('正在看的點', 'Node being examined', 'いま見ている点')],
      ['path', V.L('find 走過的路', 'Path walked by find', 'find が通った道')],
      ['found', V.L('代表（根）', 'Representative (root)', '代表（根）')],
      ['swap', V.L('剛剛改了 parent 的點', 'Node whose parent just changed', 'parent を変えたばかりの点')],
      ['key', V.L('union 的兩個點', 'The two nodes in the union', 'union の 2 つの点')],
    ]);
    const player = new V.Player(fig, (f) => { drawTree(f); drawCells(f); });

    let D = makeDsu(n);
    const rank = checkbox(V.L('按秩合併', 'Union by rank', 'ランクによる併合'), true);
    const comp = checkbox(V.L('路徑壓縮', 'Path compression', '経路圧縮'), true);
    const opts = () => ({ rank: rank.box.checked, compress: comp.box.checked });
    const a = numberInput(3, n - 1), b = numberInput(5, n - 1), x = numberInput(3, n - 1);
    const valid = (input) => {
      const v = parseInt(input.value, 10);
      return Number.isInteger(v) && v >= 0 && v < n ? v : null;
    };
    const oops = () => player.load([Object.assign({}, snapperFrame(D, opts()), { msg: V.L(`請輸入 0 到 ${n - 1} 之間的整數。`, `Please enter a whole number from 0 to ${n - 1}.`, `0 から ${n - 1} までの整数を入力してください。`) })]);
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
        msg: rank.box.checked
          ? V.L('打開了按秩合併：每棵樹的根記錄一個「秩」，它是樹高的上限。合併時，秩小的樹會接到秩大的樹底下。', 'Union by rank is on: each tree\'s root records a "rank," an upper bound on the tree\'s height. When merging, the tree with the smaller rank goes under the one with the larger rank.', 'ランクによる併合をオンにしました。各木の根は「ランク」を記録します。これは木の高さの上限です。併合するときは、ランクの小さい木をランクの大きい木の下につなぎます。')
          : V.L('關掉了按秩合併：之後的 union 會直接把第二組的代表掛到第一組的代表底下，不管誰高誰矮。', 'Union by rank is off: from now on, union simply hangs the second group\'s representative under the first group\'s, no matter which tree is taller.', 'ランクによる併合をオフにしました。これからの union は、どちらが高いかに関係なく、2 番目のグループの代表を 1 番目のグループの代表の下にそのままつなぎます。'),
      })]);
    });
    comp.box.addEventListener('change', () => {
      player.load([Object.assign({}, snapperFrame(D, opts()), {
        msg: comp.box.checked
          ? V.L('打開了路徑壓縮：每次 find 走完之後，會把路上經過的點都直接接到代表底下。', 'Path compression is on: after each find, every node it passed on the way gets attached directly under the representative.', '経路圧縮をオンにしました。find が終わるたびに、途中で通った点をすべて代表の直下につなぎ直します。')
          : V.L('關掉了路徑壓縮：find 只會往上走、找到代表，不會改動任何 parent。', 'Path compression is off: find only climbs up to the representative and doesn\'t change any parent.', '経路圧縮をオフにしました。find は上へ進んで代表を見つけるだけで、parent は何も変えません。'),
      })]);
    });
    [a, b].forEach((inp) => inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') doUnion(); }));
    x.addEventListener('keydown', (e) => { if (e.key === 'Enter') doFind(); });
    const unionBox = V.el('span', 'viz-field');
    unionBox.append(V.el('span', null, 'union('), a, V.el('span', null, ','), b, V.el('span', null, ')'));
    const findBox = V.el('span', 'viz-field');
    findBox.append(V.el('span', null, 'find('), x, V.el('span', null, ')'));
    player.extra.append(
      unionBox, V.button(V.L('合併', 'Merge', '併合'), doUnion),
      findBox, V.button(V.L('找代表', 'Find representative', '代表を探す'), doFind),
      rank.field, comp.field,
      V.button(V.L('隨機做 5 次 union', '5 random unions', 'ランダムに union を 5 回'), () => {
        const pairs = Array.from({ length: 5 }, () => [V.rand(0, n - 1), V.rand(0, n - 1)]);
        player.load(randomFrames(D, opts(), pairs));
        player.play();
      }),
      V.button(V.L('長鏈情境', 'Long chain', '長い鎖'), () => {
        rank.box.checked = false;
        comp.box.checked = false;
        const r = chainFrames(n);
        D = r.D;
        x.value = '0';
        player.load(r.F);
      }),
      V.button(V.L('重新開始', 'Start over', '最初からやり直す'), () => { D = makeDsu(n); player.load(resetFrames(D, opts())); }),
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
    }, [
      ['current', V.L('這條邊的兩個端點', 'The two ends of this edge', 'この辺の両端')],
      ['active', V.L('正在檢查的邊', 'Edge being checked', 'いま調べている辺')],
      ['tree', V.L('讓兩塊合併的邊', 'Edge that merged two pieces', '2 つの成分をつないだ辺')],
      ['bad', V.L('多出來、會形成環的邊', 'Extra edge that forms a cycle', '余分で閉路を作る辺')],
    ]);
    const load = (edges) => {
      current = edges;
      draw = V.graph(stageRef, { width: 560, height: 250, nodes: CC_NODES, edges: current.map(([u, v]) => ({ u, v })), r: 20, label: V.L('由 8 個點和一些邊組成的圖', 'A graph with 8 vertices and some edges', '8 個の点といくつかの辺からなるグラフ') });
      player.load(componentFrames(CC_NODES.length, current));
    };
    player.extra.append(
      V.button(V.L('換一張隨機的圖', 'Try a random graph', 'ランダムなグラフに替える'), () => load(V.shuffle(CC_POOL.slice()).slice(0, V.rand(6, 9)))),
      V.button(V.L('回到範例', 'Back to the example', '例に戻る'), () => load(CC_SAMPLE)),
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
