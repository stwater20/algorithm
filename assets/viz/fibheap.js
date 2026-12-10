/*
 * 補充章節　費氏堆積（Fibonacci Heaps）
 *   ext-fib-extract   根串列與 extract-min：依照度數把樹兩兩合併（consolidate）
 *   ext-fib-decrease  decrease-key：剪下來、做標記、連鎖切斷（cascading cut）
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const PHI = (1 + Math.sqrt(5)) / 2;

  /* ------------------------------------------------------------------ */
  /* 純資料結構                                                          */
  /* ------------------------------------------------------------------ */
  const makeHeap = () => ({ roots: [], min: null, n: 0, nextId: 1 });
  const makeNode = (H, key) => ({ id: H.nextId++, key, kids: [], parent: null, mark: false });

  function insertKey(H, key) {
    const x = makeNode(H, key);
    H.roots.push(x);
    H.n += 1;
    if (!H.min || key < H.min.key) H.min = x;
    return x;
  }

  function allNodes(H) {
    const out = [];
    const walk = (x) => { out.push(x); x.kids.forEach(walk); };
    H.roots.forEach(walk);
    return out;
  }

  const marked = (H) => allNodes(H).filter((x) => x.mark).length;
  const potential = (H) => {
    const t = H.roots.length, m = marked(H);
    return V.L(
      `根的數量 t(H) = ${t}，被標記的節點 m(H) = ${m}，位能 Φ = t + 2m = ${t + 2 * m}`,
      `Roots t(H) = ${t}, marked nodes m(H) = ${m}, potential Φ = t + 2m = ${t + 2 * m}`,
      `根の数 t(H) = ${t}、印のついた節点 m(H) = ${m}、ポテンシャル Φ = t + 2m = ${t + 2 * m}`);
  };
  /** 度數上限 D(n) = ⌊log_φ n⌋，表 A 需要 D(n) + 1 格。 */
  const slots = (n) => (n <= 1 ? 1 : Math.floor(Math.log(n) / Math.log(PHI) + 1e-9) + 1);

  function nodeView(x, look) {
    return {
      label: String(x.key),
      cls: look.cls[x.id] || (x.mark ? 'black' : ''),
      sub: look.sub[x.id] || '',
      edgeCls: look.edge[x.id] || '',
      children: x.kids.map((c) => nodeView(c, look)),
    };
  }

  /** 一個 frame：森林（根串列）＋ 度數表 A。 */
  function frame(H, o) {
    const cls = Object.assign({}, o.cls || {}), sub = Object.assign({}, o.sub || {});
    if (H.min && !o.hideMin) {
      if (!cls[H.min.id]) cls[H.min.id] = 'pivot';
      if (!sub[H.min.id]) sub[H.min.id] = 'min';
    }
    const look = { cls, sub, edge: o.edge || {} };
    const f = { forest: H.roots.map((r) => nodeView(r, look)), line: o.line, msg: o.msg };
    if (o.A) {
      f.cells = o.A.map((a) => (a ? a.key : ''));
      f.states = Object.assign({}, o.Astates || {});
    } else if (o.size) {
      f.cells = Array(o.size).fill('');
      f.states = {};
      for (let k = 0; k < o.size; k++) f.states[k] = 'dim';
    }
    return f;
  }

  function extractMin(H, say) {
    const size = slots(Math.max(1, H.n - 1));
    const snap = (o) => { if (say) say(frame(H, Object.assign({ size }, o))); };
    const z = H.min;
    if (!z) {
      snap({ line: 0, msg: V.L('堆積已經是空的了，沒有東西可以取出。可以先 insert 幾個數字再試試看。', 'The heap is already empty, so there\'s nothing to take out. Try inserting a few numbers first.', 'ヒープはもう空なので、取り出すものがありません。先にいくつか数を insert してから試してみましょう。') });
      return null;
    }
    snap({ line: 2, cls: { [z.id]: 'current' }, msg: V.L(`min 指標指向 ${z.key}，它就是整個堆積裡最小的鍵，我們要把它取出來。`, `The min pointer points to ${z.key}, the smallest key in the whole heap, and that's what we'll take out.`, `min ポインタは ${z.key} を指しています。これがヒープ全体で最小のキーなので、これを取り出します。`) });
    if (z.kids.length) {
      const kids = z.kids;
      kids.forEach((c) => { c.parent = null; c.mark = false; });
      z.kids = [];
      H.roots.push(...kids);
      const cls = { [z.id]: 'current' };
      kids.forEach((c) => { cls[c.id] = 'key'; });
      snap({ line: 3, cls, msg: V.L(
        `${z.key} 有 ${kids.length} 個孩子（${kids.map((c) => c.key).join('、')}）。把它們全部搬到根串列上，各自變成獨立的樹；如果它們有標記，也順便清掉。這一步只是改幾個指標，不需要比較大小。`,
        `${z.key} has ${kids.length === 1 ? '1 child' : `${kids.length} children`} (${kids.map((c) => c.key).join(', ')}). Move ${kids.length === 1 ? 'it' : 'them all'} onto the root list, where each becomes a tree of its own, and clear any marks while we're at it. This step just changes a few pointers; no comparisons needed.`,
        `${z.key} には子が ${kids.length} 個あります（${kids.map((c) => c.key).join('、')}）。それらをすべて根リストに移し、それぞれ独立した木にします。印がついていれば、ついでに消します。このステップはポインタをいくつか変えるだけで、大小の比較はいりません。`) });
    }
    H.roots.splice(H.roots.indexOf(z), 1);
    H.n -= 1;
    H.min = null;
    if (!H.roots.length) {
      snap({ line: 6, msg: V.L(`把 ${z.key} 從根串列拿掉之後，堆積就空了。extract-min 回傳 ${z.key}。`, `With ${z.key} removed from the root list, the heap is empty. extract-min returns ${z.key}.`, `${z.key} を根リストから取り除くと、ヒープは空になりました。extract-min は ${z.key} を返します。`) });
      return z.key;
    }
    snap({ line: 6, msg: V.L(
      `把 ${z.key} 從根串列拿掉。現在根串列上有 ${H.roots.length} 棵樹，而且我們暫時不知道誰最小。接下來要「整理」它們，讓每一種度數最多只剩一棵樹。`,
      `Remove ${z.key} from the root list. The root list now holds ${H.roots.length === 1 ? '1 tree' : `${H.roots.length} trees`}, and for the moment we don't know which is smallest. Next we "consolidate" them, so that each degree is left with at most one tree.`,
      `${z.key} を根リストから取り除きます。いま根リストには木が ${H.roots.length} 本あり、どれが最小かはまだわかりません。ここからそれらを「整理」して、どの次数の木も多くて 1 本になるようにします。`) });
    const A = Array(size).fill(null);
    const look = (extra) => Object.assign({ A: A.slice(), hideMin: true }, extra);
    snap(look({ line: 7, msg: V.L(
      `準備一張以度數為索引的表 A（下方的格子）：A[d] 記錄「目前看過、度數剛好是 d 的那一棵樹」。度數就是根有幾個孩子。${H.n} 個節點時，度數不會超過 ⌊log_φ ${H.n}⌋ = ${size - 1}，所以 ${size} 格就夠了。`,
      `Set up a table A indexed by degree (the boxes below): A[d] records "the tree seen so far whose degree is exactly d." A degree is just how many children a root has. With ${H.n} ${H.n === 1 ? 'node' : 'nodes'}, no degree can exceed ⌊log_φ ${H.n}⌋ = ${size - 1}, so ${size} ${size === 1 ? 'slot is' : 'slots are'} enough.`,
      `次数を添字とする表 A（下のマス）を用意します。A[d] には「これまでに見た木のうち、次数がちょうど d の木」を記録します。次数とは、根の子の数のことです。節点が ${H.n} 個なら次数は ⌊log_φ ${H.n}⌋ = ${size - 1} を超えないので、${size} マスあれば足ります。`) }));
    const todo = H.roots.slice();
    todo.forEach((w) => {
      let x = w, d = x.kids.length;
      snap(look({ line: 9, cls: { [x.id]: 'current' }, Astates: { [d]: 'compare' }, msg: V.L(`輪到根 ${x.key}，它的度數是 ${d}。看看 A[${d}] 有沒有別的樹。`, `Now it's root ${x.key}'s turn; its degree is ${d}. Check whether A[${d}] already holds another tree.`, `根 ${x.key} の番です。次数は ${d} です。A[${d}] にほかの木があるか見てみます。`) }));
      while (A[d]) {
        let y = A[d];
        const before = V.L(`A[${d}] 已經有 ${y.key} 了，兩棵樹的度數都是 ${d}，要把它們合成一棵。`, `A[${d}] already holds ${y.key}. Both trees have degree ${d}, so we merge them into one. `, `A[${d}] にはもう ${y.key} があります。どちらの木も次数は ${d} なので、1 本にまとめます。`);
        if (y.key < x.key) [x, y] = [y, x];
        snap(look({ line: 12, cls: { [x.id]: 'current', [y.id]: 'compare' }, Astates: { [d]: 'compare' }, msg: V.L(`${before}比較兩個根：${x.key} 比 ${y.key} 小，所以 ${x.key} 留在根上，${y.key} 要接到它底下。`, `${before}Compare the two roots: ${x.key} is smaller than ${y.key}, so ${x.key} stays a root and ${y.key} goes under it.`, `${before}2 つの根を比べると ${x.key} のほうが ${y.key} より小さいので、${x.key} は根のまま残り、${y.key} をその下につなぎます。`) }));
        H.roots.splice(H.roots.indexOf(y), 1);
        y.parent = x;
        y.mark = false;
        x.kids.push(y);
        A[d] = null;
        d += 1;
        while (A.length <= d) A.push(null);
        snap(look({ line: 14, cls: { [x.id]: 'current', [y.id]: 'key' }, edge: { [y.id]: 'active' }, Astates: { [d - 1]: 'swap', [d]: 'compare' }, msg: V.L(
          `${y.key} 成為 ${x.key} 的孩子，${x.key} 的度數變成 ${d}；A[${d - 1}] 清空。${A[d] ? `可是 A[${d}] 也有樹，還要再合一次。` : ''}`,
          `${y.key} becomes a child of ${x.key}, and ${x.key}'s degree becomes ${d}; A[${d - 1}] is cleared.${A[d] ? ` But A[${d}] holds a tree too, so we merge once more.` : ''}`,
          `${y.key} が ${x.key} の子になり、${x.key} の次数は ${d} になります。A[${d - 1}] は空にします。${A[d] ? `でも A[${d}] にも木があるので、もう一度まとめます。` : ''}`) }));
      }
      A[d] = x;
      snap(look({ line: 15, cls: { [x.id]: 'current' }, Astates: { [d]: 'key' }, msg: V.L(`A[${d}] 是空的，把 ${x.key} 記在 A[${d}]，換下一棵樹。`, `A[${d}] is empty, so record ${x.key} at A[${d}] and move on to the next tree.`, `A[${d}] は空なので、${x.key} を A[${d}] に記録して、次の木に進みます。`) }));
    });
    H.roots.forEach((r) => { if (!H.min || r.key < H.min.key) H.min = r; });
    const degs = H.roots.map((r) => V.L(`${r.key}（度數 ${r.kids.length}）`, `${r.key} (degree ${r.kids.length})`, `${r.key}（次数 ${r.kids.length}）`)).join(V.L('、', ', ', '、'));
    snap(look({ line: 17, hideMin: false, msg: V.L(
      `整理完成！根串列上剩下 ${H.roots.length} 棵樹：${degs}，每一種度數最多只有一棵。掃過表 A，新的最小值是 ${H.min.key}。`,
      `Consolidation is done! The root list is down to ${H.roots.length === 1 ? '1 tree' : `${H.roots.length} trees`}: ${degs}, with at most one tree of each degree. Scanning table A, the new minimum is ${H.min.key}.`,
      `整理が終わりました！根リストに残った木は ${H.roots.length} 本：${degs} で、どの次数も多くて 1 本です。表 A を見渡すと、新しい最小値は ${H.min.key} です。`) }));
    snap({ line: 18, msg: V.L(
      `extract-min 回傳 ${z.key}。${potential(H)}。合併時做了很多事，但那些樹都是之前 insert 時「欠下」的，用位能付清就好。`,
      `extract-min returns ${z.key}. ${potential(H)}. The merging took a lot of work, but those trees were all "debt" run up by earlier inserts, and the potential pays it off.`,
      `extract-min は ${z.key} を返します。${potential(H)}。まとめるときにたくさん仕事をしましたが、それらの木はどれも以前の insert で「つけにしておいた」ものなので、ポテンシャルで清算すれば済みます。`) });
    return z.key;
  }

  /* ---------- decrease-key ---------- */
  function cut(H, x) {
    const y = x.parent;
    y.kids.splice(y.kids.indexOf(x), 1);
    x.parent = null;
    x.mark = false;
    H.roots.push(x);
  }

  function decreaseKey(H, x, k, say) {
    const snap = (o) => { if (say) say(frame(H, o)); };
    const old = x.key, oldMin = H.min;
    let cuts = 0;
    snap({ line: 1, cls: { [x.id]: 'current' }, msg: V.L(`decrease-key：要把 ${old} 減少成 ${k}。`, `decrease-key: we want to decrease ${old} to ${k}.`, `decrease-key：${old} を ${k} に減らします。`) });
    x.key = k;
    const y = x.parent;
    if (!y) {
      snap({ line: 4, cls: { [x.id]: 'changed' }, msg: V.L(`${old} 改成 ${k}。它本來就是根，沒有父節點，不可能違反「父節點不比孩子大」的規則，所以只要改數字就好。`, `${old} becomes ${k}. It's already a root with no parent, so it can't break the rule "a parent is never bigger than its children," and changing the number is all it takes.`, `${old} を ${k} に変えます。もともと根で親がないので、「親は子より大きくない」というルールを破ることはありえず、数を変えるだけで済みます。`) });
    } else if (k >= y.key) {
      snap({ line: 4, cls: { [x.id]: 'changed', [y.id]: 'compare' }, msg: V.L(`${old} 改成 ${k}。${k} 仍然不比父節點 ${y.key} 小，堆積的規則沒有被破壞，什麼都不用搬。這種情況只花 O(1)。`, `${old} becomes ${k}. ${k} is still not smaller than its parent ${y.key}, so the heap rule isn't broken and nothing needs to move. This case costs only O(1).`, `${old} を ${k} に変えます。${k} は親の ${y.key} より小さくないので、ヒープのルールは破られておらず、何も動かす必要はありません。この場合は O(1) しかかかりません。`) });
    } else {
      snap({ line: 4, cls: { [x.id]: 'current', [y.id]: 'compare' }, msg: V.L(`${old} 改成 ${k} 之後，比父節點 ${y.key} 還小，違反了「父節點不比孩子大」的規則。費氏堆積不像二元堆積那樣一路往上交換，而是直接把它剪下來。`, `After ${old} becomes ${k}, it's smaller than its parent ${y.key}, which breaks the rule "a parent is never bigger than its children." Instead of swapping its way up like a binary heap, a Fibonacci heap just cuts it off.`, `${old} を ${k} に変えると、親の ${y.key} より小さくなり、「親は子より大きくない」というルールを破ってしまいます。フィボナッチヒープは二分ヒープのように上へ交換していくのではなく、その節点を切り取ってしまいます。`) });
      cut(H, x);
      cuts += 1;
      snap({ line: 5, cls: { [x.id]: 'swap' }, edge: {}, msg: V.L(`把 ${k}（連同它底下的整棵子樹）剪下來，放進根串列，並清除它的標記。接著檢查原本的父節點 ${y.key}。`, `Cut ${k} off (along with its whole subtree), put it in the root list, and clear its mark. Next, check its former parent ${y.key}.`, `${k} を（その下の部分木ごと）切り取って根リストに入れ、印を消します。続いて、もとの親 ${y.key} を調べます。`) });
      let p = y;
      for (;;) {
        const z = p.parent;
        if (!z) {
          snap({ line: 10, cls: { [p.id]: 'compare' }, msg: V.L(`${p.key} 是根。根不需要做標記，連鎖到這裡就停下來了。`, `${p.key} is a root. Roots don't need marks, so the cascade stops here.`, `${p.key} は根です。根には印をつける必要がないので、連鎖はここで止まります。`) });
          break;
        }
        if (!p.mark) {
          p.mark = true;
          snap({ line: 12, cls: { [p.id]: 'compare' }, msg: V.L(`${p.key} 是第一次失去孩子，先替它做個標記（mark），記住「它已經失去過一個孩子了」。連鎖到這裡就停下來了；標記過的節點會畫成深色。`, `This is the first time ${p.key} has lost a child, so we give it a mark to remember "it has already lost one child." The cascade stops here; marked nodes are drawn dark.`, `${p.key} が子を失うのはこれが初めてなので、印（mark）をつけて「すでに子を 1 つ失った」ことを覚えておきます。連鎖はここで止まります。印のついた節点は濃い色で描かれます。`) });
          break;
        }
        snap({ line: 15, cls: { [p.id]: 'swap', [z.id]: 'compare' }, msg: V.L(`${p.key} 之前就已經失去過一個孩子（有標記），現在又失去一個。為了不讓樹變得太稀疏，把 ${p.key} 也剪下來放進根串列，然後繼續檢查它的父節點 ${z.key}。`, `${p.key} had already lost a child before (it's marked), and now it has lost another. To keep the tree from getting too sparse, cut ${p.key} off too and put it in the root list, then go on to check its parent ${z.key}.`, `${p.key} は以前にも子を 1 つ失っていて（印がついています）、いままた 1 つ失いました。木がまばらになりすぎないように、${p.key} も切り取って根リストに入れ、続いてその親 ${z.key} を調べます。`) });
        cut(H, p);
        cuts += 1;
        snap({ line: 16, cls: { [p.id]: 'swap' }, msg: V.L(`${p.key} 剪下來了，標記也清掉。這就是「連鎖切斷」（cascading cut）：一路往上，直到遇到沒有標記的節點或是根為止。`, `${p.key} has been cut off and its mark cleared. This is a cascading cut: keep going up until you reach an unmarked node or a root.`, `${p.key} を切り取り、印も消しました。これが「連鎖的切り取り」（cascading cut）です。印のない節点か根に着くまで、上へ上へと続きます。`) });
        p = z;
      }
    }
    if (k < H.min.key) {
      H.min = x;
      snap({ line: 8, msg: V.L(`${k} 比原本的最小值 ${oldMin.key} 還小，min 指標改指向 ${k}。`, `${k} is smaller than the old minimum ${oldMin.key}, so the min pointer now points to ${k}.`, `${k} はもとの最小値 ${oldMin.key} より小さいので、min ポインタを ${k} に向け直します。`) });
    }
    snap({ line: 0, msg: V.L(`decrease-key 完成，這一次一共剪了 ${cuts} 刀。${potential(H)}。`, `decrease-key is done, with ${cuts} ${cuts === 1 ? 'cut' : 'cuts'} this time. ${potential(H)}.`, `decrease-key が終わりました。今回の切り取りは全部で ${cuts} 回です。${potential(H)}。`) });
    return cuts;
  }

  /** 範例堆積：有兩個被標記的節點，方便看到連鎖切斷。 */
  function presetHeap() {
    const H = makeHeap();
    const mk = (key, mark, kids) => {
      const x = makeNode(H, key);
      x.mark = mark;
      x.kids = kids;
      kids.forEach((c) => { c.parent = x; });
      H.n += 1;
      return x;
    };
    const a = mk(5, false, [mk(12, true, [mk(18, true, [mk(30, false, [])]), mk(15, false, [])]), mk(9, false, [mk(14, false, [])]), mk(7, false, [])]);
    const b = mk(2, false, [mk(8, false, [])]);
    const c = mk(26, false, []);
    H.roots = [a, b, c];
    H.min = b;
    return H;
  }

  const SAMPLE = [14, 6, 21, 9, 3, 17, 11, 25, 8, 19];

  function buildFrames(keys) {
    const H = makeHeap();
    keys.forEach((k) => insertKey(H, k));
    const F = [];
    F.push(frame(H, { size: slots(Math.max(1, H.n - 1)), line: 0, msg: V.L(
      `連續 insert 了 ${keys.join('、')}。每次 insert 都只是把一個新節點放進根串列，不比較、不整理，所以現在是 ${keys.length} 棵只有一個點的小樹。${potential(H)}。`,
      `We inserted ${keys.join(', ')} in a row. Each insert just puts a new node into the root list, with no comparing and no tidying, so right now there are ${keys.length} tiny one-node trees. ${potential(H)}.`,
      `${keys.join('、')} を続けて insert しました。insert のたびに新しい節点を根リストに入れるだけで、比較も整理もしないので、いまは 1 点だけの小さな木が ${keys.length} 本あります。${potential(H)}。`) }));
    extractMin(H, (f) => F.push(f));
    return { H, F };
  }

  function insertFrames(H, k) {
    const size = slots(Math.max(1, H.n));
    const F = [];
    const before = H.min ? H.min.key : null;
    F.push(frame(H, { size, line: 0, msg: V.L(`insert(${k})：做一棵只有 ${k} 一個點的小樹。`, `insert(${k}): make a tiny tree whose only node is ${k}.`, `insert(${k})：${k} の 1 点だけからなる小さな木を作ります。`) }));
    const x = insertKey(H, k);
    F.push(frame(H, { size, line: 0, cls: { [x.id]: H.min === x ? 'pivot' : 'key' }, msg: V.L(
      `把它直接放進根串列就完成了。${before == null ? `堆積原本是空的，所以 ${k} 就是最小值。` : k < before ? `${k} 比原本的最小值 ${before} 小，min 指標改指向它。` : `${k} 沒有比最小值 ${before} 小，min 指標不用動。`}實際只花 O(1)；根多了一棵，位能也多 1。${potential(H)}。`,
      `Drop it straight into the root list and we're done. ${before == null ? `The heap was empty, so ${k} is the minimum.` : k < before ? `${k} is smaller than the old minimum ${before}, so the min pointer now points to it.` : `${k} isn't smaller than the minimum ${before}, so the min pointer stays put.`} The actual cost is only O(1); there's one more root, so the potential goes up by 1. ${potential(H)}.`,
      `根リストにそのまま入れれば終わりです。${before == null ? `ヒープはもともと空だったので、${k} が最小値です。` : k < before ? `${k} はもとの最小値 ${before} より小さいので、min ポインタをこれに向け直します。` : `${k} は最小値 ${before} より小さくないので、min ポインタは動かしません。`}実際のコストは O(1) だけです。根が 1 本増えたので、ポテンシャルも 1 増えます。${potential(H)}。`) }));
    return F;
  }

  /* ------------------------------------------------------------------ */
  /* 畫面                                                                */
  /* ------------------------------------------------------------------ */
  function twoPart(fig, captionText, legendItems) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div', 'viz-stage viz-sub');
    const caption = V.el('p', 'viz-caption', captionText);
    const bottom = V.el('div', 'viz-stage viz-sub');
    stage.replaceChildren(top, caption, bottom);
    const drawTree = V.tree(top, { gapX: 44, gapY: 76, label: V.L('費氏堆積的根串列', 'Root list of a Fibonacci heap', 'フィボナッチヒープの根リスト') });
    const drawCells = V.cells(bottom);
    V.legend(fig, legendItems);
    return new V.Player(fig, (f) => { drawTree(f); drawCells(f); });
  }

  function setupExtract(fig) {
    const player = twoPart(fig, V.L(
      '度數表 A：第 d 格放的是「度數為 d 的根」，只有在整理（consolidate）的時候才會用到。',
      'Degree table A: slot d holds "the root with degree d." It is used only while consolidating.',
      '次数の表 A：d 番目のマスには「次数 d の根」が入ります。整理（consolidate）のときにだけ使います。'), [
      ['pivot', V.L('min 指標指向的根', 'Root the min pointer points to', 'min ポインタが指す根')],
      ['current', V.L('正在處理的根', 'Root being processed', 'いま処理している根')],
      ['compare', V.L('度數相同、準備合併', 'Same degree, about to merge', '次数が同じで、まとめる直前')],
      ['key', V.L('剛剛接到別人底下', 'Just linked under another root', 'ほかの根の下につないだばかり')],
      ['black', V.L('被標記的節點', 'Marked node', '印のついた節点')],
    ]);
    let H = null;
    const input = V.el('input');
    input.type = 'number';
    input.min = '1';
    input.max = '99';
    input.value = '4';
    const randomKeys = () => {
      const s = new Set();
      while (s.size < (V.narrow() ? 7 : 10)) s.add(V.rand(1, 60));
      return [...s];
    };
    const fresh = (keys) => { const r = buildFrames(keys); H = r.H; player.load(r.F); };
    const doInsert = () => {
      const k = parseInt(input.value, 10);
      if (Number.isNaN(k)) return;
      player.load(insertFrames(H, k));
      player.play();
    };
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter') doInsert(); });
    player.extra.append(
      V.button('extract-min', () => {
        const F = [];
        extractMin(H, (f) => F.push(f));
        player.load(F);
        player.play();
      }),
      V.field(V.L('數字', 'Number', '数'), input),
      V.button('insert', doInsert),
      V.button(V.L('換一組隨機數字', 'Try random numbers', 'ランダムな数に替える'), () => fresh(randomKeys())),
      V.button(V.L('回到範例', 'Back to the example', '例に戻る'), () => fresh(SAMPLE.slice(0, V.narrow() ? 7 : 10))),
    );
    fresh(SAMPLE.slice(0, V.narrow() ? 7 : 10));
  }

  function setupDecrease(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { gapX: 44, gapY: 76, label: V.L('費氏堆積', 'Fibonacci heap', 'フィボナッチヒープ') }), [
      ['pivot', V.L('min 指標指向的根', 'Root the min pointer points to', 'min ポインタが指す根')],
      ['current', V.L('正在處理', 'Being processed', '処理中')],
      ['compare', V.L('正在檢查的父節點', 'Parent being checked', 'いま調べている親')],
      ['swap', V.L('剛剛被剪下來', 'Just cut off', '切り取ったばかり')],
      ['black', V.L('被標記的節點', 'Marked node', '印のついた節点')],
    ]);
    let H = presetHeap();
    const select = V.el('select');
    const input = V.el('input');
    input.type = 'number';
    input.value = '1';
    const refill = () => {
      const keep = select.value;
      select.replaceChildren();
      allNodes(H).sort((p, q) => p.key - q.key).forEach((x) => {
        const o = V.el('option', null, x.parent
          ? V.L(`${x.key}（在 ${x.parent.key} 底下）`, `${x.key} (under ${x.parent.key})`, `${x.key}（${x.parent.key} の下）`)
          : V.L(`${x.key}（根）`, `${x.key} (root)`, `${x.key}（根）`));
        o.value = String(x.id);
        select.append(o);
      });
      if ([...select.options].some((o) => o.value === keep)) select.value = keep;
    };
    const intro = () => [frame(H, { line: 0, msg: V.L(
      `這是一個費氏堆積：根串列上有 ${H.roots.length} 棵樹，深色的節點已經被標記過（失去過一個孩子）。${potential(H)}。選一個節點、填一個比較小的新數字，按「decrease-key」試試看。`,
      `Here's a Fibonacci heap: the root list holds ${H.roots.length === 1 ? '1 tree' : `${H.roots.length} trees`}, and the dark nodes are already marked (they've lost a child). ${potential(H)}. Pick a node, enter a smaller new number, and press "decrease-key" to try it.`,
      `これはフィボナッチヒープです。根リストには木が ${H.roots.length} 本あり、濃い色の節点にはすでに印がついています（子を 1 つ失っています）。${potential(H)}。節点を 1 つ選び、それより小さい新しい数を入れて「decrease-key」を押してみましょう。`) })];
    const reset = () => { H = presetHeap(); refill(); select.value = String(allNodes(H).find((x) => x.key === 30).id); input.value = '1'; player.load(intro()); };
    const go = () => {
      const x = allNodes(H).find((n) => String(n.id) === select.value);
      const k = parseInt(input.value, 10);
      if (!x || Number.isNaN(k)) return;
      if (k >= x.key) { player.load([frame(H, { line: 0, cls: { [x.id]: 'current' }, msg: V.L(`decrease-key 只能把鍵變小：${k} 沒有比 ${x.key} 小，請換一個比較小的數字。`, `decrease-key can only make a key smaller: ${k} isn't smaller than ${x.key}, so please pick a smaller number.`, `decrease-key はキーを小さくすることしかできません。${k} は ${x.key} より小さくないので、もっと小さい数にしてください。`) })]); return; }
      if (allNodes(H).some((n) => n !== x && n.key === k)) { player.load([frame(H, { line: 0, msg: V.L(`${k} 已經有別的節點在用了。為了讓畫面清楚，這個圖解裡的鍵都不重複，請換一個數字。`, `Another node is already using ${k}. To keep the picture clear, keys in this visualization never repeat, so please pick another number.`, `${k} はもうほかの節点が使っています。図をわかりやすくするため、この図解ではキーが重複しないようにしているので、別の数にしてください。`) })]); return; }
      const F = [];
      decreaseKey(H, x, k, (f) => F.push(f));
      refill();
      player.load(F);
      player.play();
    };
    player.extra.append(
      V.field(V.L('節點', 'Node', '節点'), select),
      V.field(V.L('新的值', 'New value', '新しい値'), input),
      V.button('decrease-key', go),
      V.button(V.L('連鎖切斷示範', 'Cascading cut demo', '連鎖的切り取りの実演'), () => {
        reset();
        const x = allNodes(H).find((n) => n.key === 30);
        const F = [];
        decreaseKey(H, x, 1, (f) => F.push(f));
        refill();
        player.load(F);
      }),
      V.button(V.L('恢復範例堆積', 'Restore the example heap', '例のヒープに戻す'), reset),
    );
    reset();
  }

  /* ------------------------------------------------------------------ */
  /* 離線自我檢查：隨機操作，和「排好的陣列」比對                         */
  /* ------------------------------------------------------------------ */
  function verify(H) {
    const seen = allNodes(H);
    if (seen.length !== H.n) throw new Error('節點數不對');
    H.roots.forEach((r) => { if (r.parent || r.mark) throw new Error('根不應該有父節點或標記'); });
    seen.forEach((x) => x.kids.forEach((c) => { if (c.parent !== x || c.key < x.key) throw new Error('違反堆積規則'); }));
    if (H.n) {
      const m = Math.min(...H.roots.map((r) => r.key));
      if (H.min.key !== m) throw new Error('min 指標不對');
      seen.forEach((x) => { if (x.kids.length > slots(H.n) - 1 + 1) throw new Error('度數太大'); });
    }
  }

  function selftest() {
    let seed = 1910;
    const rnd = (k) => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor((seed / 2147483648) * k); };
    for (let round = 0; round < 40; round++) {
      const H = makeHeap(), ref = [];
      for (let step = 0; step < 80; step++) {
        const op = rnd(10);
        if (op < 5 || !H.n) {
          const k = rnd(200);
          insertKey(H, k);
          ref.push(k);
        } else if (op < 8) {
          ref.sort((p, q) => p - q);
          const got = extractMin(H, null);
          if (got !== ref.shift()) throw new Error('extract-min 取出的不是最小值');
        } else {
          const nodes = allNodes(H), x = nodes[rnd(nodes.length)], k = x.key - 1 - rnd(30);
          ref.splice(ref.indexOf(x.key), 1, k);
          decreaseKey(H, x, k, null);
        }
        verify(H);
      }
    }
    const lists = [buildFrames(SAMPLE).F];
    const H = buildFrames(SAMPLE).H;
    lists.push(insertFrames(H, 1));
    const F = [];
    extractMin(H, (f) => F.push(f));
    lists.push(F);
    const E = makeHeap(), G = [];
    extractMin(E, (f) => G.push(f));
    lists.push(G);
    const one = makeHeap(), I = [];
    insertKey(one, 5);
    extractMin(one, (f) => I.push(f));
    lists.push(I);
    return lists;
  }

  function selftestDecrease() {
    const lists = [];
    [[30, 1], [15, 10], [14, 11], [7, 4], [8, 6], [5, 1]].forEach(([from, to]) => {
      const H = presetHeap(), F = [];
      decreaseKey(H, allNodes(H).find((x) => x.key === from), to, (f) => F.push(f));
      verify(H);
      lists.push(F);
    });
    return lists;
  }

  V.register('ext-fib-extract', setupExtract, selftest);
  V.register('ext-fib-decrease', setupDecrease, selftestDecrease);
})();
