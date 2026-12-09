/*
 * 第 18 章　B 樹
 *   ch18-btree-insert  插入：往下走的路上，先把滿的節點分裂（t = 2 或 t = 3）
 *   ch18-btree-search  搜尋：每走到一個節點，就是一次磁碟讀取
 *   ch18-btree-height  高度計算器：同樣的資料量，B 樹和二元搜尋樹各要讀幾次磁碟
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 純資料結構：最小分支度 t 的 B 樹（不碰 DOM）                         */
  /* ------------------------------------------------------------------ */
  const makeTree = (t) => ({ t, root: null, nextId: 1 });
  const makeNode = (T, leaf, keys) => ({ id: T.nextId++, leaf, keys: keys || [], kids: [] });
  const isFull = (T, x) => x.keys.length === 2 * T.t - 1;
  const lab = (x) => x.keys.join(' · ');

  /** 第一個「比 k 大或等於 k」的鍵的位置；都比 k 小就是 keys.length。 */
  const slot = (keys, k) => { let i = 0; while (i < keys.length && k > keys[i]) i++; return i; };

  function contains(x, k) {
    while (x) {
      const i = slot(x.keys, k);
      if (i < x.keys.length && x.keys[i] === k) return true;
      if (x.leaf) return false;
      x = x.kids[i];
    }
    return false;
  }

  /** 把 x 的第 i 個孩子（已經滿了）分成兩半，中位數搬進 x。 */
  function splitChild(T, x, i) {
    const t = T.t, y = x.kids[i], z = makeNode(T, y.leaf);
    const median = y.keys[t - 1];
    z.keys = y.keys.slice(t);
    y.keys = y.keys.slice(0, t - 1);
    if (!y.leaf) {
      z.kids = y.kids.slice(t);
      y.kids = y.kids.slice(0, t);
    }
    x.keys.splice(i, 0, median);
    x.kids.splice(i + 1, 0, z);
    return { median, y, z };
  }

  /** 把整棵樹轉成 V.tree 需要的節點；look 指定每個節點的狀態、小字、連到它的邊的狀態。 */
  function view(x, look) {
    if (!x) return null;
    return {
      label: lab(x),
      cls: look.cls[x.id] || '',
      sub: look.sub[x.id] || '',
      edgeCls: look.edge[x.id] || '',
      children: x.leaf ? [] : x.kids.map((c) => view(c, look)),
    };
  }

  function between(keys, k, i) {
    if (keys.length === 1) return `${k} 比 ${keys[0]} ${i === 0 ? '小' : '大'}`;
    if (i === 0) return `${k} 比最左邊的 ${keys[0]} 還小`;
    if (i === keys.length) return `${k} 比最右邊的 ${keys[keys.length - 1]} 還大`;
    return `${k} 介於 ${keys[i - 1]} 和 ${keys[i]} 之間`;
  }

  function stats(T) {
    let keys = 0, nodes = 0, height = 0;
    const walk = (x, d) => {
      nodes++;
      keys += x.keys.length;
      if (x.leaf) height = d;
      else x.kids.forEach((c) => walk(c, d + 1));
    };
    if (T.root) walk(T.root, 0);
    return { keys, nodes, height };
  }

  /** 插入 k。say(frame) 會收到每一步；say 是 null 的時候就安靜地插入。 */
  function insertKey(T, k, say) {
    const t = T.t, cap = 2 * t - 1;
    const snap = (line, msg, cls = {}, sub = {}, edge = {}) => {
      if (say) say({ tree: view(T.root, { cls, sub, edge }), line, msg });
    };
    if (!T.root) {
      T.root = makeNode(T, true, [k]);
      snap(15, `樹原本是空的，所以 ${k} 自己成為根節點，同時也是唯一的一片葉子。`, { [T.root.id]: 'key' });
      return true;
    }
    if (contains(T.root, k)) {
      snap(0, `${k} 已經在樹裡了。這個圖解裡的鍵都不重複，所以這一次就不再插入。`);
      return false;
    }
    snap(1, T.told ? `準備插入 ${k}，一樣從根節點開始往下走。` : `準備插入 ${k}。新的鍵最後一定會放進某一片葉子；往下走的路上，只要看到已經滿了的節點，就先把它分裂，確保待會兒一定有位置。`);
    T.told = true;
    if (isFull(T, T.root)) {
      const old = T.root;
      snap(3, `根節點「${lab(old)}」已經有 2t − 1 = ${cap} 個鍵，滿了。在往下走之前，先處理它。`, { [old.id]: 'compare' }, { [old.id]: '已滿' });
      const s = makeNode(T, false);
      s.kids = [old];
      T.root = s;
      const { median, y, z } = splitChild(T, s, 0);
      snap(6, `中位數 ${median} 往上成為新的根，左半「${lab(y)}」和右半「${lab(z)}」成為它的兩個孩子。樹因此長高了一層；因為是從最上面長高，所有葉子依然在同一層。`,
        { [s.id]: 'key', [y.id]: 'swap', [z.id]: 'swap' });
    }
    let x = T.root;
    const trail = {};
    while (!x.leaf) {
      let i = slot(x.keys, k);
      let c = x.kids[i];
      snap(9, `在「${lab(x)}」裡，${between(x.keys, k, i)}，所以應該往第 ${i + 1} 個孩子「${lab(c)}」走。`,
        { [x.id]: 'current', [c.id]: 'compare' }, {}, Object.assign({}, trail, { [c.id]: 'active' }));
      if (isFull(T, c)) {
        snap(10, `這個孩子已經有 ${cap} 個鍵，滿了。先把它分裂再走下去：這樣就算更下面需要把鍵往上送，父節點「${lab(x)}」也一定還有空位。`,
          { [x.id]: 'current', [c.id]: 'compare' }, { [c.id]: '已滿' }, trail);
        const { median, y, z } = splitChild(T, x, i);
        snap(11, `分裂完成：中位數 ${median} 搬進父節點，父節點變成「${lab(x)}」；左半「${lab(y)}」和右半「${lab(z)}」各有 t − 1 = ${t - 1} 個鍵，剛好符合最少鍵數的規定。`,
          { [x.id]: 'current', [y.id]: 'swap', [z.id]: 'swap' }, {}, trail);
        if (k > median) i += 1;
        c = x.kids[i];
        trail[c.id] = 'path';
        snap(k > median ? 13 : 12, `${k} 比剛剛搬上來的 ${median} ${k > median ? '大，所以改往右半' : '小，所以往左半'}「${lab(c)}」走。`,
          { [x.id]: 'visited', [c.id]: 'current' }, {}, trail);
      } else {
        trail[c.id] = 'path';
        snap(14, `「${lab(c)}」只有 ${c.keys.length} 個鍵，還沒滿，可以直接往下走。`, { [x.id]: 'visited', [c.id]: 'current' }, {}, trail);
      }
      x = c;
    }
    const i = slot(x.keys, k);
    x.keys.splice(i, 0, k);
    snap(15, `到達葉子了。把 ${k} 依照大小放進去，葉子變成「${lab(x)}」，現在有 ${x.keys.length} 個鍵（最多可以放 ${cap} 個）。${x === T.root ? '' : '一路上滿的節點都先分裂過了，所以這裡一定放得下。'}`,
      { [x.id]: 'key' }, {}, trail);
    return true;
  }

  const plain = () => ({ cls: {}, sub: {}, edge: {} });

  function insertFrames(t, before, adds) {
    const T = makeTree(t);
    before.forEach((k) => insertKey(T, k, null));
    T.told = before.length > 0;
    const F = [];
    const say = (f) => F.push(f);
    const cap = 2 * t - 1;
    const rule = `t = ${t} 的 B 樹：每個節點最多 ${cap} 個鍵（${2 * t} 個孩子），除了根以外，每個節點至少要有 ${t - 1} 個鍵。`;
    if (!adds.length) {
      F.push({ tree: view(T.root, plain()), line: 0, msg: `這是一棵空的、${rule}在下面輸入一個數字，按「插入」就可以開始了。` });
      return { frames: F, tree: T };
    }
    if (!before.length) {
      F.push({ tree: null, line: 0, msg: `這是一棵空的、${rule}接下來依序插入 ${adds.join('、')}。` });
    } else {
      F.push({ tree: view(T.root, plain()), line: 0, msg: `這是目前的樹，一棵 ${rule}接下來要插入 ${adds.join('、')}。` });
    }
    adds.forEach((k) => insertKey(T, k, say));
    const s = stats(T);
    const head = adds.length === 1 ? `${adds[0]} 插入完成。` : '全部插入完成。';
    F.push({
      tree: view(T.root, plain()),
      line: 0,
      msg: `${head}這棵樹現在有 ${s.keys} 個鍵、${s.nodes} 個節點，高度是 ${s.height}（從根走到葉子要經過 ${s.height} 條邊），而且所有葉子都在同一層。`,
    });
    return { frames: F, tree: T };
  }

  /* ------------------------------------------------------------------ */
  /* 搜尋                                                                */
  /* ------------------------------------------------------------------ */
  function searchFrames(t, keys, target) {
    const T = makeTree(t);
    keys.forEach((k) => insertKey(T, k, null));
    const F = [];
    const cls = {}, sub = {}, edge = {};
    const snap = (line, msg, extra = {}) => F.push({ tree: view(T.root, { cls: Object.assign({}, cls, extra), sub: Object.assign({}, sub), edge: Object.assign({}, edge) }), line, msg });
    const h = stats(T).height;
    snap(1, `要在這棵 t = ${t}、高度 ${h} 的 B 樹裡找 ${target}。想像每個節點都存在磁碟上的一個區塊裡：每走到一個節點，就要讀一次磁碟。我們來數數看總共要讀幾次。`);
    let x = T.root, reads = 0;
    while (x) {
      reads++;
      const i = slot(x.keys, target);
      const steps = [];
      for (let j = 0; j < i; j++) steps.push(`${target} > ${x.keys[j]}`);
      if (i < x.keys.length) steps.push(`${target} ${target === x.keys[i] ? '=' : '<'} ${x.keys[i]}`);
      cls[x.id] = 'current';
      sub[x.id] = `第 ${reads} 次讀取`;
      snap(3, `讀進節點「${lab(x)}」，這是第 ${reads} 次讀取磁碟。在記憶體裡由左往右比較：${steps.join('，')}${i === x.keys.length ? '，已經比完所有的鍵' : '，停下來'}。`);
      if (i < x.keys.length && x.keys[i] === target) {
        cls[x.id] = 'found';
        snap(6, `找到了！${target} 就是這個節點的第 ${i + 1} 個鍵。總共只讀了 ${reads} 個區塊；節點裡的比較都在記憶體中進行，非常快。`);
        return F;
      }
      if (x.leaf) {
        cls[x.id] = 'bad';
        snap(8, `這裡已經是葉子，沒有更下面的孩子可以找了，所以 ${target} 不在樹裡。我們讀了 ${reads} 個區塊就確定了這件事，剛好是樹高 ${h} 再加 1。`);
        return F;
      }
      const c = x.kids[i];
      cls[x.id] = 'visited';
      edge[c.id] = 'path';
      snap(9, `${between(x.keys, target, i)}，所以如果 ${target} 在樹裡，它只可能在第 ${i + 1} 個孩子「${lab(c)}」底下。其他孩子整棵都不用看了。`, { [c.id]: 'compare' });
      x = c;
    }
    return F;
  }

  /* ------------------------------------------------------------------ */
  /* 高度計算器（純計算）                                                */
  /* ------------------------------------------------------------------ */
  const N_CHOICES = [1e3, 1e6, 1e9, 1e12];
  const N_NAMES = ['一千', '一百萬', '十億', '一兆'];
  const T_CHOICES = [2, 16, 128, 512, 1024];

  function heightReport(n, t) {
    // B 樹：t^h ≤ (n + 1) / 2，所以最壞要讀 h + 1 個節點
    const h = Math.floor(Math.log((n + 1) / 2) / Math.log(t) + 1e-9);
    const bReads = h + 1;
    const perfect = Math.ceil(Math.log2(n + 1));
    const rb = Math.floor(2 * Math.log2(n + 1));
    return { h, bReads, perfect, rb };
  }

  const readTime = (reads, ms) => {
    const v = reads * ms;
    return v >= 1 ? `約 ${Math.round(v * 10) / 10} 毫秒` : `約 ${Math.round(v * 1000)} 微秒`;
  };

  /* ------------------------------------------------------------------ */
  /* 畫面                                                                */
  /* ------------------------------------------------------------------ */
  const randomKeys = (count) => {
    const s = new Set();
    while (s.size < count) s.add(V.rand(1, 99));
    return [...s];
  };

  function numberField(label, value) {
    const input = V.el('input');
    input.type = 'number';
    input.min = '1';
    input.max = '99';
    input.value = String(value);
    return { input, field: V.field(label, input) };
  }

  function tSelect(initial) {
    const sel = V.el('select');
    [2, 3].forEach((t) => {
      const o = V.el('option', null, `t = ${t}`);
      o.value = String(t);
      sel.append(o);
    });
    sel.value = String(initial);
    return { sel, field: V.field('最小分支度', sel) };
  }

  function setupInsert(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { gapX: 50, gapY: 78, label: 'B 樹', empty: '（空的 B 樹）' }), [
      ['current', '目前所在的節點'], ['compare', '正在檢查的孩子'], ['swap', '剛剛分裂出來的兩半'], ['key', '剛剛放進鍵的節點'],
    ]);
    const ts = tSelect(2);
    const num = numberField('要插入的數字', 42);
    let keys = [];
    const count = () => (V.narrow() ? 8 : Number(ts.sel.value) === 2 ? 10 : 14);
    const replay = (seq) => {
      keys = [];
      const r = insertFrames(Number(ts.sel.value), [], seq);
      seq.forEach((k) => { if (!keys.includes(k)) keys.push(k); });
      player.load(r.frames);
    };
    const insertOne = () => {
      const k = parseInt(num.input.value, 10);
      if (Number.isNaN(k) || k < 1 || k > 99) {
        player.load([{ tree: null, line: 0, msg: '請輸入 1 到 99 之間的整數，再按一次「插入」。' }]);
        return;
      }
      const r = insertFrames(Number(ts.sel.value), keys, [k]);
      if (!keys.includes(k)) keys.push(k);
      player.load(r.frames);
      player.play();
    };
    num.input.addEventListener('keydown', (e) => { if (e.key === 'Enter') insertOne(); });
    ts.sel.addEventListener('change', () => replay(keys.length ? keys.slice() : randomKeys(count())));
    player.extra.append(
      ts.field,
      num.field,
      V.button('插入', insertOne),
      V.button('換一組隨機數字', () => replay(randomKeys(count()))),
      V.button('由小到大依序插入', () => replay(V.span(1, count()).map((k) => k * 5))),
      V.button('清空', () => { keys = []; player.load(insertFrames(Number(ts.sel.value), [], []).frames); }),
    );
    replay([30, 10, 50, 20, 40, 60, 70, 25, 35, 80].slice(0, count()));
  }

  function setupSearch(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { gapX: 50, gapY: 80, label: 'B 樹的搜尋路徑' }), [
      ['current', '剛剛讀進來的節點'], ['visited', '已經讀過的節點'], ['compare', '下一個要讀的節點'], ['found', '找到了'], ['bad', '找到葉子還是沒有'],
    ]);
    const ts = tSelect(2);
    const num = numberField('要找的數字', 0);
    let keys = [];
    const newTree = () => { keys = randomKeys(V.narrow() ? 10 : Number(ts.sel.value) === 2 ? 15 : 22); };
    const run = () => {
      const k = parseInt(num.input.value, 10);
      if (Number.isNaN(k)) return;
      player.load(searchFrames(Number(ts.sel.value), keys, k));
    };
    num.input.addEventListener('change', run);
    ts.sel.addEventListener('change', () => { newTree(); num.input.value = String(keys[V.rand(0, keys.length - 1)]); run(); });
    player.extra.append(
      ts.field,
      num.field,
      V.button('搜尋', run),
      V.button('換一棵樹', () => { newTree(); num.input.value = String(keys[V.rand(0, keys.length - 1)]); run(); }),
      V.button('找一個不存在的數字', () => {
        let k;
        do { k = V.rand(1, 99); } while (keys.includes(k));
        num.input.value = String(k);
        run();
      }),
    );
    newTree();
    num.input.value = String(keys[V.rand(0, keys.length - 1)]);
    run();
  }

  function setupHeight(fig) {
    const stage = fig.querySelector('.viz-stage');
    const nSel = V.el('select'), tSel = V.el('select');
    N_CHOICES.forEach((n, k) => { const o = V.el('option', null, `${N_NAMES[k]}個鍵`); o.value = String(k); nSel.append(o); });
    T_CHOICES.forEach((t) => { const o = V.el('option', null, `t = ${t}`); o.value = String(t); tSel.append(o); });
    nSel.value = '2';
    tSel.value = '512';
    const control = V.el('div', 'growth-control');
    control.append(V.field('資料量', nSel), V.field('B 樹的最小分支度', tSel));
    const rows = ['平衡二元樹', '紅黑樹上限', 'B 樹上限'].map((name) => {
      const row = V.el('div', 'growth-row');
      const track = V.el('div', 'growth-track'), fill = V.el('div', 'growth-fill');
      track.append(fill);
      const meta = V.el('div', 'growth-meta'), a = V.el('span'), b = V.el('span');
      meta.append(a, b);
      row.append(V.el('span', 'growth-name', name), track, meta);
      return { row, fill, a, b };
    });
    const msg = fig.querySelector('.viz-msg') || V.el('p', 'viz-msg');
    stage.replaceChildren(control, ...rows.map((r) => r.row));
    const update = () => {
      const k = Number(nSel.value), n = N_CHOICES[k], t = Number(tSel.value);
      const r = heightReport(n, t);
      const reads = [r.perfect, r.rb, r.bReads];
      const top = Math.max(...reads);
      reads.forEach((v, j) => {
        rows[j].fill.style.width = `${Math.max(3, (100 * v) / top)}%`;
        rows[j].a.textContent = `最多讀 ${v} 次磁碟`;
        rows[j].b.textContent = `傳統硬碟${readTime(v, 10)}，SSD ${readTime(v, 0.1)}`;
      });
      msg.textContent = heightMessage(N_NAMES[k], t, r);
    };
    nSel.addEventListener('change', update);
    tSel.addEventListener('change', update);
    update();
  }

  function heightMessage(name, t, r) {
    return `${name}個鍵時，完全平衡的二元搜尋樹也要走 ${r.perfect} 層；t = ${t} 的 B 樹高度最多是 ${r.h}，從根到葉子最多只讀 ${r.bReads} 個節點。` +
      (r.bReads <= 4 ? '實務上根節點和第二層通常一直放在記憶體裡，真正需要碰磁碟的次數還會更少。' : '試著把 t 調大，看看高度怎麼一下子變矮。');
  }

  /* ------------------------------------------------------------------ */
  /* 離線自我檢查：除了產生 frames，也順便驗證 B 樹的每一條規則           */
  /* ------------------------------------------------------------------ */
  function validate(T) {
    const t = T.t, out = [];
    let leafDepth = -1;
    const walk = (x, d, lo, hi) => {
      const n = x.keys.length;
      if (x !== T.root && n < t - 1) throw new Error(`節點 ${lab(x)} 的鍵太少`);
      if (n > 2 * t - 1) throw new Error(`節點 ${lab(x)} 的鍵太多`);
      for (let j = 0; j < n; j++) {
        if (j && x.keys[j - 1] >= x.keys[j]) throw new Error(`節點 ${lab(x)} 沒有排好`);
        if ((lo != null && x.keys[j] <= lo) || (hi != null && x.keys[j] >= hi)) throw new Error(`節點 ${lab(x)} 超出範圍`);
      }
      if (x.leaf) {
        if (leafDepth < 0) leafDepth = d;
        if (leafDepth !== d) throw new Error('葉子不在同一層');
        out.push(...x.keys);
        return;
      }
      if (x.kids.length !== n + 1) throw new Error(`節點 ${lab(x)} 的孩子數不對`);
      x.kids.forEach((c, j) => {
        walk(c, d + 1, j ? x.keys[j - 1] : lo, j < n ? x.keys[j] : hi);
        if (j < n) out.push(x.keys[j]);
      });
    };
    if (T.root) walk(T.root, 0, null, null);
    return out;
  }

  function selftest() {
    let seed = 18;
    const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
    for (let round = 0; round < 60; round++) {
      const t = 2 + (round % 3);
      const T = makeTree(t), set = new Set();
      const n = 1 + Math.floor(rnd() * 60);
      for (let j = 0; j < n; j++) {
        const k = 1 + Math.floor(rnd() * 120);
        insertKey(T, k, null);
        set.add(k);
      }
      const got = validate(T).join(',');
      const want = [...set].sort((a, b) => a - b).join(',');
      if (got !== want) throw new Error(`t = ${t} 的插入結果不對：${got}`);
    }
    const seq = [30, 10, 50, 20, 40, 60, 70, 25, 35, 80];
    const msgs = [heightMessage('十億', 512, heightReport(1e9, 512)), heightMessage('一千', 2, heightReport(1e3, 2))];
    return [
      insertFrames(2, [], seq).frames,
      insertFrames(3, [], seq.concat([5, 15, 45, 55])).frames,
      insertFrames(2, seq, [42]).frames,
      insertFrames(2, seq, [30]).frames,
      insertFrames(2, [], []).frames,
      searchFrames(2, seq, 35),
      searchFrames(2, seq, 36),
      searchFrames(3, seq, 80),
      msgs.map((m) => ({ msg: m })),
    ];
  }

  V.register('ch18-btree-insert', setupInsert, () => selftest().slice(0, 5));
  V.register('ch18-btree-search', setupSearch, () => selftest().slice(5, 8));
  V.register('ch18-btree-height', setupHeight, () => [selftest()[8]]);
})();
