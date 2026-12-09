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
    return `根的數量 t(H) = ${t}，被標記的節點 m(H) = ${m}，位能 Φ = t + 2m = ${t + 2 * m}`;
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
      snap({ line: 0, msg: '堆積已經是空的了，沒有東西可以取出。可以先 insert 幾個數字再試試看。' });
      return null;
    }
    snap({ line: 2, cls: { [z.id]: 'current' }, msg: `min 指標指向 ${z.key}，它就是整個堆積裡最小的鍵，我們要把它取出來。` });
    if (z.kids.length) {
      const kids = z.kids;
      kids.forEach((c) => { c.parent = null; c.mark = false; });
      z.kids = [];
      H.roots.push(...kids);
      const cls = { [z.id]: 'current' };
      kids.forEach((c) => { cls[c.id] = 'key'; });
      snap({ line: 3, cls, msg: `${z.key} 有 ${kids.length} 個孩子（${kids.map((c) => c.key).join('、')}）。把它們全部搬到根串列上，各自變成獨立的樹；如果它們有標記，也順便清掉。這一步只是改幾個指標，不需要比較大小。` });
    }
    H.roots.splice(H.roots.indexOf(z), 1);
    H.n -= 1;
    H.min = null;
    if (!H.roots.length) {
      snap({ line: 6, msg: `把 ${z.key} 從根串列拿掉之後，堆積就空了。extract-min 回傳 ${z.key}。` });
      return z.key;
    }
    snap({ line: 6, msg: `把 ${z.key} 從根串列拿掉。現在根串列上有 ${H.roots.length} 棵樹，而且我們暫時不知道誰最小。接下來要「整理」它們，讓每一種度數最多只剩一棵樹。` });
    const A = Array(size).fill(null);
    const look = (extra) => Object.assign({ A: A.slice(), hideMin: true }, extra);
    snap(look({ line: 7, msg: `準備一張以度數為索引的表 A（下方的格子）：A[d] 記錄「目前看過、度數剛好是 d 的那一棵樹」。度數就是根有幾個孩子。${H.n} 個節點時，度數不會超過 ⌊log_φ ${H.n}⌋ = ${size - 1}，所以 ${size} 格就夠了。` }));
    const todo = H.roots.slice();
    todo.forEach((w) => {
      let x = w, d = x.kids.length;
      snap(look({ line: 9, cls: { [x.id]: 'current' }, Astates: { [d]: 'compare' }, msg: `輪到根 ${x.key}，它的度數是 ${d}。看看 A[${d}] 有沒有別的樹。` }));
      while (A[d]) {
        let y = A[d];
        const before = `A[${d}] 已經有 ${y.key} 了，兩棵樹的度數都是 ${d}，要把它們合成一棵。`;
        if (y.key < x.key) [x, y] = [y, x];
        snap(look({ line: 12, cls: { [x.id]: 'current', [y.id]: 'compare' }, Astates: { [d]: 'compare' }, msg: `${before}比較兩個根：${x.key} 比 ${y.key} 小，所以 ${x.key} 留在根上，${y.key} 要接到它底下。` }));
        H.roots.splice(H.roots.indexOf(y), 1);
        y.parent = x;
        y.mark = false;
        x.kids.push(y);
        A[d] = null;
        d += 1;
        while (A.length <= d) A.push(null);
        snap(look({ line: 14, cls: { [x.id]: 'current', [y.id]: 'key' }, edge: { [y.id]: 'active' }, Astates: { [d - 1]: 'swap', [d]: 'compare' }, msg: `${y.key} 成為 ${x.key} 的孩子，${x.key} 的度數變成 ${d}；A[${d - 1}] 清空。${A[d] ? `可是 A[${d}] 也有樹，還要再合一次。` : ''}` }));
      }
      A[d] = x;
      snap(look({ line: 15, cls: { [x.id]: 'current' }, Astates: { [d]: 'key' }, msg: `A[${d}] 是空的，把 ${x.key} 記在 A[${d}]，換下一棵樹。` }));
    });
    H.roots.forEach((r) => { if (!H.min || r.key < H.min.key) H.min = r; });
    const degs = H.roots.map((r) => `${r.key}（度數 ${r.kids.length}）`).join('、');
    snap(look({ line: 17, hideMin: false, msg: `整理完成！根串列上剩下 ${H.roots.length} 棵樹：${degs}，每一種度數最多只有一棵。掃過表 A，新的最小值是 ${H.min.key}。` }));
    snap({ line: 18, msg: `extract-min 回傳 ${z.key}。${potential(H)}。合併時做了很多事，但那些樹都是之前 insert 時「欠下」的，用位能付清就好。` });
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
    snap({ line: 1, cls: { [x.id]: 'current' }, msg: `decrease-key：要把 ${old} 減少成 ${k}。` });
    x.key = k;
    const y = x.parent;
    if (!y) {
      snap({ line: 4, cls: { [x.id]: 'changed' }, msg: `${old} 改成 ${k}。它本來就是根，沒有父節點，不可能違反「父節點不比孩子大」的規則，所以只要改數字就好。` });
    } else if (k >= y.key) {
      snap({ line: 4, cls: { [x.id]: 'changed', [y.id]: 'compare' }, msg: `${old} 改成 ${k}。${k} 仍然不比父節點 ${y.key} 小，堆積的規則沒有被破壞，什麼都不用搬。這種情況只花 O(1)。` });
    } else {
      snap({ line: 4, cls: { [x.id]: 'current', [y.id]: 'compare' }, msg: `${old} 改成 ${k} 之後，比父節點 ${y.key} 還小，違反了「父節點不比孩子大」的規則。費氏堆積不像二元堆積那樣一路往上交換，而是直接把它剪下來。` });
      cut(H, x);
      cuts += 1;
      snap({ line: 5, cls: { [x.id]: 'swap' }, edge: {}, msg: `把 ${k}（連同它底下的整棵子樹）剪下來，放進根串列，並清除它的標記。接著檢查原本的父節點 ${y.key}。` });
      let p = y;
      for (;;) {
        const z = p.parent;
        if (!z) {
          snap({ line: 10, cls: { [p.id]: 'compare' }, msg: `${p.key} 是根。根不需要做標記，連鎖到這裡就停下來了。` });
          break;
        }
        if (!p.mark) {
          p.mark = true;
          snap({ line: 12, cls: { [p.id]: 'compare' }, msg: `${p.key} 是第一次失去孩子，先替它做個標記（mark），記住「它已經失去過一個孩子了」。連鎖到這裡就停下來了；標記過的節點會畫成深色。` });
          break;
        }
        snap({ line: 15, cls: { [p.id]: 'swap', [z.id]: 'compare' }, msg: `${p.key} 之前就已經失去過一個孩子（有標記），現在又失去一個。為了不讓樹變得太稀疏，把 ${p.key} 也剪下來放進根串列，然後繼續檢查它的父節點 ${z.key}。` });
        cut(H, p);
        cuts += 1;
        snap({ line: 16, cls: { [p.id]: 'swap' }, msg: `${p.key} 剪下來了，標記也清掉。這就是「連鎖切斷」（cascading cut）：一路往上，直到遇到沒有標記的節點或是根為止。` });
        p = z;
      }
    }
    if (k < H.min.key) {
      H.min = x;
      snap({ line: 8, msg: `${k} 比原本的最小值 ${oldMin.key} 還小，min 指標改指向 ${k}。` });
    }
    snap({ line: 0, msg: `decrease-key 完成，這一次一共剪了 ${cuts} 刀。${potential(H)}。` });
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
    F.push(frame(H, { size: slots(Math.max(1, H.n - 1)), line: 0, msg: `連續 insert 了 ${keys.join('、')}。每次 insert 都只是把一個新節點放進根串列，不比較、不整理，所以現在是 ${keys.length} 棵只有一個點的小樹。${potential(H)}。` }));
    extractMin(H, (f) => F.push(f));
    return { H, F };
  }

  function insertFrames(H, k) {
    const size = slots(Math.max(1, H.n));
    const F = [];
    const before = H.min ? H.min.key : null;
    F.push(frame(H, { size, line: 0, msg: `insert(${k})：做一棵只有 ${k} 一個點的小樹。` }));
    const x = insertKey(H, k);
    F.push(frame(H, { size, line: 0, cls: { [x.id]: H.min === x ? 'pivot' : 'key' }, msg: `把它直接放進根串列就完成了。${before == null ? `堆積原本是空的，所以 ${k} 就是最小值。` : k < before ? `${k} 比原本的最小值 ${before} 小，min 指標改指向它。` : `${k} 沒有比最小值 ${before} 小，min 指標不用動。`}實際只花 O(1)；根多了一棵，位能也多 1。${potential(H)}。` }));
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
    const drawTree = V.tree(top, { gapX: 44, gapY: 76, label: '費氏堆積的根串列' });
    const drawCells = V.cells(bottom);
    V.legend(fig, legendItems);
    return new V.Player(fig, (f) => { drawTree(f); drawCells(f); });
  }

  function setupExtract(fig) {
    const player = twoPart(fig, '度數表 A：第 d 格放的是「度數為 d 的根」，只有在整理（consolidate）的時候才會用到。', [
      ['pivot', 'min 指標指向的根'], ['current', '正在處理的根'], ['compare', '度數相同、準備合併'], ['key', '剛剛接到別人底下'], ['black', '被標記的節點'],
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
      V.field('數字', input),
      V.button('insert', doInsert),
      V.button('換一組隨機數字', () => fresh(randomKeys())),
      V.button('回到範例', () => fresh(SAMPLE.slice(0, V.narrow() ? 7 : 10))),
    );
    fresh(SAMPLE.slice(0, V.narrow() ? 7 : 10));
  }

  function setupDecrease(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { gapX: 44, gapY: 76, label: '費氏堆積' }), [
      ['pivot', 'min 指標指向的根'], ['current', '正在處理'], ['compare', '正在檢查的父節點'], ['swap', '剛剛被剪下來'], ['black', '被標記的節點'],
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
        const o = V.el('option', null, x.parent ? `${x.key}（在 ${x.parent.key} 底下）` : `${x.key}（根）`);
        o.value = String(x.id);
        select.append(o);
      });
      if ([...select.options].some((o) => o.value === keep)) select.value = keep;
    };
    const intro = () => [frame(H, { line: 0, msg: `這是一個費氏堆積：根串列上有 ${H.roots.length} 棵樹，深色的節點已經被標記過（失去過一個孩子）。${potential(H)}。選一個節點、填一個比較小的新數字，按「decrease-key」試試看。` })];
    const reset = () => { H = presetHeap(); refill(); select.value = String(allNodes(H).find((x) => x.key === 30).id); input.value = '1'; player.load(intro()); };
    const go = () => {
      const x = allNodes(H).find((n) => String(n.id) === select.value);
      const k = parseInt(input.value, 10);
      if (!x || Number.isNaN(k)) return;
      if (k >= x.key) { player.load([frame(H, { line: 0, cls: { [x.id]: 'current' }, msg: `decrease-key 只能把鍵變小：${k} 沒有比 ${x.key} 小，請換一個比較小的數字。` })]); return; }
      if (allNodes(H).some((n) => n !== x && n.key === k)) { player.load([frame(H, { line: 0, msg: `${k} 已經有別的節點在用了。為了讓畫面清楚，這個圖解裡的鍵都不重複，請換一個數字。` })]); return; }
      const F = [];
      decreaseKey(H, x, k, (f) => F.push(f));
      refill();
      player.load(F);
      player.play();
    };
    player.extra.append(
      V.field('節點', select),
      V.field('新的值', input),
      V.button('decrease-key', go),
      V.button('連鎖切斷示範', () => {
        reset();
        const x = allNodes(H).find((n) => n.key === 30);
        const F = [];
        decreaseKey(H, x, 1, (f) => F.push(f));
        refill();
        player.load(F);
      }),
      V.button('恢復範例堆積', reset),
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
