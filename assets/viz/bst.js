/*
 * 第 12 章：二元搜尋樹（Binary Search Trees）的互動圖解
 *
 *   ch12-bst-ops        插入／搜尋／刪除：讀者自己輸入數字，一步一步看路徑與三種刪除情況
 *   ch12-bst-traversal  中序／前序／後序走訪：節點依序亮起，下方記下輸出的順序
 *   ch12-bst-height     同樣的數字，排好的順序與打亂的順序插入，樹的高度差多少
 *
 * 一棵樹就是 { key, left, right } 組成的普通物件。產生 frames 的函式都不碰 DOM，
 * 每一個 frame 都存一份「畫面要用的樹」的完整快照（由 view() 產生的新物件）。
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                        */
  /* ------------------------------------------------------------------ */
  const clone = (n) => (n ? { key: n.key, left: clone(n.left), right: clone(n.right) } : null);
  const heightOf = (n) => (n ? 1 + Math.max(heightOf(n.left), heightOf(n.right)) : -1);
  const sizeOf = (n) => (n ? 1 + sizeOf(n.left) + sizeOf(n.right) : 0);
  const keysInorder = (n, out = []) => {
    if (n) { keysInorder(n.left, out); out.push(n.key); keysInorder(n.right, out); }
    return out;
  };
  const contains = (n, k) => {
    while (n) { if (k === n.key) return true; n = k < n.key ? n.left : n.right; }
    return false;
  };
  const allNodes = (n, out = []) => {
    if (n) { out.push(n); allNodes(n.left, out); allNodes(n.right, out); }
    return out;
  };

  /** 直接修改 root 的插入（用在建樹與實驗），回傳新的根。用迴圈寫，排好的資料長成長鏈也不怕。 */
  function plainInsert(root, key) {
    const z = { key, left: null, right: null };
    if (!root) return z;
    let x = root;
    for (;;) {
      if (key < x.key) { if (!x.left) { x.left = z; break; } x = x.left; }
      else { if (!x.right) { x.right = z; break; } x = x.right; }
    }
    return root;
  }
  const build = (keys) => keys.reduce((r, k) => plainInsert(r, k), null);

  /** 把排好的 keys 排成「先放中間」的插入順序，插入後會是一棵很平衡的樹。 */
  function balancedOrder(sorted) {
    const order = [];
    const rec = (lo, hi) => {
      if (lo > hi) return;
      const mid = (lo + hi) >> 1;
      order.push(sorted[mid]);
      rec(lo, mid - 1);
      rec(mid + 1, hi);
    };
    rec(0, sorted.length - 1);
    return order;
  }

  /** 隨機長一棵 n 個節點、高度不超過 maxH 的樹（太高的話重新抽，畫面才看得清楚）。 */
  function randomTree(n, maxH) {
    for (let tries = 0; tries < 300; tries++) {
      const set = new Set();
      while (set.size < n) set.add(V.rand(1, 99));
      const root = build(V.shuffle([...set]));
      if (heightOf(root) <= maxH) return root;
    }
    const set = new Set();
    while (set.size < n) set.add(V.rand(1, 99));
    return build(balancedOrder([...set].sort((a, b) => a - b)));
  }

  /**
   * 轉成 V.tree 需要的節點格式。st.node／st.sub／st.edge 都是「key → 文字」的對照表：
   * node 是節點的狀態、sub 是節點下方的小字、edge 是「從父親連到這個節點」那條邊的狀態。
   */
  function view(n, st = {}) {
    if (!n) return null;
    const pick = (m) => (m && m[n.key] != null ? m[n.key] : '');
    return {
      label: String(n.key),
      cls: pick(st.node),
      sub: pick(st.sub),
      edgeCls: pick(st.edge),
      children: [view(n.left, st), view(n.right, st)],
    };
  }

  /** 一個簡單、可重現的亂數產生器（做實驗用，讓 selftest 每次結果都一樣）。 */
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

  /* ------------------------------------------------------------------ */
  /* 1. 插入／搜尋／刪除                                                  */
  /* 程式碼行號：1 search、3 往左或往右、4 return；5 insert、8 往下走、     */
  /*   10 空樹、12/14 掛上去、15 完成；16 delete、18 空樹、20/22 往下找、   */
  /*   24 沒有左孩子、26 沒有右孩子、27 兩個孩子、28～30 找後繼、           */
  /*   31 後繼是右孩子、32 y 的右子樹接手、35 y 搬到 z 的位置              */
  /* ------------------------------------------------------------------ */
  function searchFrames(root, key) {
    const F = [];
    const st = { node: {}, edge: {}, sub: {} };
    const snap = (line, msg) => F.push({ tree: view(root, st), line, msg });
    if (!root) {
      F.push({ tree: null, line: 4, msg: `樹是空的，所以 ${key} 一定不在裡面。先插入幾個數字，再來找找看吧。` });
      return F;
    }
    snap(1, `我們要在這棵二元搜尋樹裡找 ${key}。搜尋永遠從根節點 ${root.key} 出發，每走到一個節點，只需要決定「往左」還是「往右」。`);
    let x = root, steps = 0;
    while (x) {
      steps++;
      st.node[x.key] = 'compare';
      if (key === x.key) {
        st.node[x.key] = 'found';
        snap(4, `${key} 就等於這個節點的值，找到了！我們一共只比較了 ${steps} 次。不管樹有多大，比較的次數都不會超過「樹高 + 1」，這棵樹的高度是 ${heightOf(root)}。`);
        return F;
      }
      const left = key < x.key;
      const next = left ? x.left : x.right;
      if (!next) {
        snap(3, `${key} 比 ${x.key} ${left ? '小，應該往左走' : '大，應該往右走'}，可是 ${x.key} 的${left ? '左' : '右'}邊是空的（None）。路已經走到底了，這代表 ${key} 不在樹裡。我們只比較了 ${steps} 次，就能放心地下這個結論。`);
        return F;
      }
      snap(3, left
        ? `${key} 比 ${x.key} 小。依照規則，比 ${x.key} 小的數字都住在它的左子樹，所以右子樹整個都不用看了，往左走到 ${next.key}。`
        : `${key} 比 ${x.key} 大。依照規則，比 ${x.key} 大的數字都住在它的右子樹，所以左子樹整個都不用看了，往右走到 ${next.key}。`);
      st.node[x.key] = 'visited';
      st.edge[next.key] = 'path';
      x = next;
    }
    return F;
  }

  function insertFrames(root0, key) {
    const root = clone(root0);
    const F = [];
    const st = { node: {}, edge: {}, sub: {} };
    const snap = (line, msg) => F.push({ tree: view(root, st), line, msg });
    if (!root) {
      const r = { key, left: null, right: null };
      F.push({ tree: view(r, { node: { [key]: 'key' }, sub: { [key]: '新' } }), line: 10, msg: `樹原本是空的，所以 ${key} 直接成為根節點。之後插入的每一個數字，都會從這裡出發，尋找自己的位置。` });
      return { frames: F, root: r };
    }
    snap(5, `要把 ${key} 放進這棵樹。插入其實就是「搜尋到找不到為止」：沿著搜尋的路往下走，最後掉出樹外的那個空位，就是 ${key} 的新家。`);
    let x = root, y = null, depth = 0;
    while (x) {
      st.node[x.key] = 'compare';
      if (key === x.key) {
        snap(8, `${key} 已經在樹裡了。程式碼裡的 insert 會把一樣大的數字往右放；不過為了讓畫面清楚，這個圖解不放重複的數字。`);
        return { frames: F, root: root0 };
      }
      const left = key < x.key;
      const next = left ? x.left : x.right;
      snap(8, `${key} 比 ${x.key} ${left ? '小，往左' : '大，往右'}。` + (next ? `下一站是 ${next.key}。` : `${x.key} 的${left ? '左' : '右'}邊是空的，找到空位了！`));
      st.node[x.key] = 'visited';
      y = x;
      if (next) { st.edge[next.key] = 'path'; depth++; }
      x = next;
    }
    const z = { key, left: null, right: null };
    const asLeft = key < y.key;
    if (asLeft) y.left = z; else y.right = z;
    depth++;
    st.node[key] = 'key';
    st.edge[key] = 'path';
    st.sub[key] = '新';
    snap(asLeft ? 12 : 14, `把 ${key} 接成 ${y.key} 的${asLeft ? '左' : '右'}孩子。新來的節點一定是一片葉子，樹上其他節點完全不用移動，這就是插入這麼輕鬆的原因。`);
    st.node = { [key]: 'key' };
    st.edge = {};
    snap(15, `插入完成。${key} 住在第 ${depth} 層（根是第 0 層），插入時一路比較了 ${depth} 次。現在樹上有 ${sizeOf(root)} 個節點，高度是 ${heightOf(root)}。`);
    return { frames: F, root };
  }

  function deleteFrames(root0, key) {
    let root = clone(root0);
    const F = [];
    const st = { node: {}, edge: {}, sub: {} };
    const snap = (line, msg, extra) => F.push(extra
      ? { forest: [view(root, st), ...extra], line, msg }
      : { tree: view(root, st), line, msg });
    // 找到 u 的父親（u 必須還在樹裡、而且位置符合二元搜尋樹的規則）
    const parentOf = (u) => {
      let p = null, x = root;
      while (x && x !== u) { p = x; x = u.key < x.key ? x.left : x.right; }
      return p;
    };
    // 讓 v 這棵子樹接手 u 這棵子樹的位置（v 可以是空的）
    const transplant = (u, v) => {
      const p = parentOf(u);
      if (!p) root = v;
      else if (p.left === u) p.left = v;
      else p.right = v;
    };

    if (!root) {
      F.push({ tree: null, line: 18, msg: `樹是空的，沒有 ${key} 可以刪除。` });
      return { frames: F, root: null };
    }
    snap(16, `要刪除 ${key}。第一步是先用搜尋找到它：從根節點 ${root.key} 出發，順著「小的往左、大的往右」往下走。`);
    let z = root;
    while (z && z.key !== key) {
      st.node[z.key] = 'compare';
      const left = key < z.key, next = left ? z.left : z.right;
      snap(left ? 20 : 22, `${key} 比 ${z.key} ${left ? '小，往左走' : '大，往右走'}。` + (next ? '' : `可是${left ? '左' : '右'}邊是空的，所以 ${key} 不在樹裡，沒有東西需要刪除。`));
      st.node[z.key] = 'visited';
      if (next) st.edge[next.key] = 'path';
      z = next;
    }
    if (!z) return { frames: F, root: root0 };

    st.node[z.key] = 'pivot';
    st.sub[z.key] = 'z';
    const zl = z.left, zr = z.right;
    if (!zl || !zr) {
      const child = zl || zr;
      if (!child) {
        snap(24, `找到 ${key} 了，我們叫它 z。z 是一片葉子，左右都沒有孩子，這是最輕鬆的情況：直接把它拿掉，讓父親原本指向它的那一格變成空的就好。`);
      } else if (!zl) {
        snap(24, `找到 ${key} 了，我們叫它 z。z 沒有左孩子，只有一棵右子樹（根是 ${zr.key}）。只要讓這棵右子樹整個往上提，接手 z 的位置就好。`);
      } else {
        snap(26, `找到 ${key} 了，我們叫它 z。z 沒有右孩子，只有一棵左子樹（根是 ${zl.key}）。只要讓這棵左子樹整個往上提，接手 z 的位置就好。`);
      }
      transplant(z, child);
      st.node = {};
      st.edge = {};
      st.sub = {};
      if (child) {
        st.node[child.key] = 'sorted';
        st.edge[child.key] = 'path';
        snap(!zl ? 24 : 26, `完成！${child.key} 帶著它的整棵子樹往上提了一層，接手 z 原本的位置。大小關係不會亂掉，因為這棵子樹本來就和 z 待在祖先們的同一側，它和祖先們的大小關係一點都沒變。`);
      } else {
        snap(24, `完成！${key} 被拿掉了，樹上其他節點都不用移動。`);
      }
    } else {
      snap(27, `找到 ${key} 了，我們叫它 z。z 有兩個孩子，不能直接拿掉，否則兩棵子樹會有一棵沒地方接。我們要請一個節點來接手 z 的位置：右子樹裡最小的那一個，也就是 z 的後繼（successor），中序走訪時緊接在 z 後面的數字。`);
      let y = zr;
      st.edge[y.key] = 'path';
      st.node[y.key] = 'compare';
      snap(28, `從 z 的右孩子 ${y.key} 出發。` + (y.left ? '它還有左孩子，代表右子樹裡還有更小的數字，繼續往左走。' : `它沒有左孩子，所以 ${y.key} 就是右子樹裡最小的數字。`));
      while (y.left) {
        st.node[y.key] = 'visited';
        y = y.left;
        st.edge[y.key] = 'path';
        st.node[y.key] = 'compare';
        snap(30, `來到 ${y.key}。` + (y.left ? '左邊還有孩子，繼續往左走。' : `左邊沒有孩子了，所以 ${y.key} 就是右子樹裡最小的數字，也就是 z 的後繼。`));
      }
      st.node[y.key] = 'key';
      st.sub[y.key] = 'y';
      if (y === zr) {
        snap(31, `後繼 y = ${y.key} 剛好就是 z 的右孩子，而且它沒有左孩子（它是右子樹裡最小的）。所以只要讓 y 帶著自己的右子樹往上提、接手 z 的位置，再把 z 的左子樹（根是 ${zl.key}）接到 y 空著的左邊就好。`);
      } else {
        const yr = y.right;
        snap(32, `後繼 y = ${y.key} 不是 z 的右孩子，所以要分兩步。第一步：y 一定沒有左孩子（它已經是最小的），先讓 y 的右子樹${yr ? `（根是 ${yr.key}）` : '（這裡是空的）'}接手 y 原本的位置，把 y 騰出來。`);
        transplant(y, yr);
        y.right = null;
        st.edge = {};
        if (yr) { st.node[yr.key] = 'sorted'; st.edge[yr.key] = 'path'; }
        snap(32, `第一步完成：${yr ? `${yr.key} 往上提，接在 y 原本的位置` : 'y 原本的位置變成空的'}。y 暫時被請到旁邊（最右邊那顆單獨的節點），留下來的部分依然是一棵合法的二元搜尋樹。`, [view({ key: y.key, left: null, right: null }, st)]);
        y.right = zr;
      }
      transplant(z, y);
      y.left = zl;
      st.node = { [y.key]: 'sorted' };
      st.sub = { [y.key]: 'y' };
      st.edge = { [zl.key]: 'path' };
      if (y.right) st.edge[y.right.key] = 'path';
      const why = '大小關係不會亂掉，因為 y 是 z 的右子樹裡最小的數字：它比左子樹的每一個數字都大，也比右子樹剩下的每一個數字都小。';
      snap(35, y === zr
        ? `y = ${y.key} 往上提，接手 z 原本的位置，z 的左子樹（根是 ${zl.key}）接到 y 的左邊${y.right ? `，y 原本的右子樹（根是 ${y.right.key}）則跟著它一起上來` : ''}。${why}`
        : `第二步：y = ${y.key} 搬到 z 原本的位置，接手 z 的左子樹（根是 ${zl.key}）${y.right ? `和右子樹（根是 ${y.right.key}）` : ''}。${why}`);
    }
    st.node = {};
    st.edge = {};
    st.sub = {};
    snap(0, root
      ? `刪除完成。現在的中序走訪是 ${keysInorder(root).join('、')}，依然由小到大排好，代表二元搜尋樹的規則被好好地保住了。`
      : '刪除完成，樹變成空的了。可以再插入幾個數字試試看。');
    return { frames: F, root };
  }

  const OPS_START = [50, 30, 72, 18, 41, 61, 85, 25, 36, 47, 66];
  const OPS_START_NARROW = [50, 30, 72, 18, 41, 61, 85, 36];

  function setupOps(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { binary: true, label: '一棵二元搜尋樹', empty: '（樹是空的）' }), [
      ['compare', '正在比較的節點'], ['visited', '走過的節點'], ['found', '找到了'], ['key', '新插入或接手的節點'],
      ['pivot', '要刪除的節點 z'], ['sorted', '剛剛調整好位置的節點'],
    ]);
    const maxNodes = V.narrow() ? 10 : 15;
    let root = build(V.narrow() ? OPS_START_NARROW : OPS_START);

    const input = V.el('input');
    input.type = 'number';
    input.min = '1';
    input.max = '99';
    input.value = '41';
    const read = () => {
      const k = Number(input.value);
      return Number.isInteger(k) && k >= 1 && k <= 99 ? k : null;
    };
    const say = (msg) => player.load([{ tree: view(root), line: 0, msg }]);
    const ask = () => say('請先在「數字」格子裡輸入一個 1～99 的整數，再按下想做的操作。');

    const doSearch = () => {
      const k = read();
      if (k == null) return ask();
      player.load(searchFrames(root, k));
    };
    const doInsert = () => {
      const k = read();
      if (k == null) return ask();
      if (!contains(root, k) && sizeOf(root) >= maxNodes) {
        return say(`樹上已經有 ${sizeOf(root)} 個節點了。為了讓畫面看得清楚，請先刪掉幾個數字，再插入新的吧。`);
      }
      const r = insertFrames(root, k);
      root = r.root;
      player.load(r.frames);
    };
    const doDelete = () => {
      const k = read();
      if (k == null) return ask();
      const r = deleteFrames(root, k);
      root = r.root;
      player.load(r.frames);
    };
    const deleteTwoChildren = () => {
      const cands = allNodes(root).filter((n) => n.left && n.right);
      if (!cands.length) return say('現在樹上沒有「左右都有孩子」的節點。先插入幾個數字，讓樹長得茂盛一點，再試一次吧。');
      input.value = String(cands[V.rand(0, cands.length - 1)].key);
      doDelete();
    };
    const randomInsert = () => {
      if (sizeOf(root) >= maxNodes) return say(`樹上已經有 ${sizeOf(root)} 個節點了，先刪掉幾個再插入吧。`);
      let k;
      do { k = V.rand(1, 99); } while (contains(root, k));
      input.value = String(k);
      doInsert();
    };
    const newTree = () => {
      root = randomTree(V.narrow() ? 7 : 10, 4);
      say(`換了一棵新的樹，上面有 ${sizeOf(root)} 個節點，高度是 ${heightOf(root)}。輸入一個數字，選擇插入、搜尋或刪除，看看會發生什麼事。`);
    };

    player.extra.append(
      V.field('數字', input),
      V.button('搜尋', doSearch),
      V.button('插入', doInsert),
      V.button('刪除', doDelete),
      V.button('隨機插入一個數字', randomInsert),
      V.button('刪除一個有兩個孩子的節點', deleteTwoChildren),
      V.button('換一棵隨機的樹', newTree),
    );
    const intro = {
      tree: view(root),
      line: 0,
      msg: '這是一棵二元搜尋樹：每個節點左子樹裡的數字都比它小，右子樹裡的都比它大。先一起看看怎麼找到 41；之後可以在下面輸入任何數字，自己試試插入、搜尋和刪除。',
    };
    player.load([intro, ...searchFrames(root, 41)]);
  }

  function opsSelftest() {
    const r0 = build(OPS_START);
    const before = keysInorder(r0).join(',');
    const lists = [
      searchFrames(r0, 47), searchFrames(r0, 44), searchFrames(r0, 50), searchFrames(null, 5),
      insertFrames(r0, 44).frames, insertFrames(r0, 50).frames, insertFrames(null, 7).frames, insertFrames(r0, 99).frames,
      deleteFrames(r0, 25).frames, // 葉子
      deleteFrames(r0, 18).frames, // 沒有左孩子
      deleteFrames(build([50, 30, 20]), 30).frames, // 沒有右孩子
      deleteFrames(r0, 72).frames, // 兩個孩子，後繼剛好是右孩子
      deleteFrames(r0, 30).frames, // 兩個孩子，後繼在更深的地方
      deleteFrames(build([50, 30, 80, 60, 90, 70]), 50).frames, // 刪除根，後繼 60 有右孩子 70
      deleteFrames(build([5]), 5).frames, // 刪到變成空樹
      deleteFrames(r0, 99).frames, deleteFrames(null, 3).frames,
    ];
    if (keysInorder(r0).join(',') !== before) throw new Error('產生 frames 時不小心修改了原本的樹');
    // 隨機測試：一連串的插入與刪除之後，中序走訪必須剛好是「目前所有數字由小到大」
    const rnd = seeded(12);
    for (let t = 0; t < 300; t++) {
      let root = null;
      const set = new Set();
      for (let i = 0; i < 30; i++) {
        const k = 1 + Math.floor(rnd() * 40);
        if (rnd() < 0.6) { root = insertFrames(root, k).root; set.add(k); }
        else { root = deleteFrames(root, k).root; set.delete(k); }
        const want = [...set].sort((a, b) => a - b).join(',');
        if (keysInorder(root).join(',') !== want) throw new Error(`插入／刪除的結果不正確：得到 ${keysInorder(root)}，應該是 ${want}`);
      }
    }
    return lists;
  }

  /* ------------------------------------------------------------------ */
  /* 2. 走訪：中序、前序、後序                                            */
  /* 程式碼行號：1 walk、3 空的就回去、5 前序輸出、6 走左子樹、             */
  /*            8 中序輸出、9 走右子樹、11 後序輸出                         */
  /* ------------------------------------------------------------------ */
  const ORDER_NAME = { pre: '前序', in: '中序', post: '後序' };

  function traversalFrames(root, order) {
    const F = [], out = [];
    const n = sizeOf(root);
    const done = new Set(), stack = new Set();
    let cur = null;
    const snap = (line, msg, fresh) => {
      const st = { node: {}, sub: {}, edge: {} };
      allNodes(root).forEach((x) => {
        if (x === cur) st.node[x.key] = 'current';
        else if (done.has(x)) st.node[x.key] = 'visited';
        else if (stack.has(x)) st.node[x.key] = 'frontier';
        if (x !== root && (stack.has(x) || x === cur)) st.edge[x.key] = 'path';
      });
      out.forEach((k, i) => { st.sub[k] = String(i + 1); });
      const cells = out.slice();
      while (cells.length < n) cells.push(null);
      F.push({ tree: view(root, st), cells, states: fresh ? { [out.length - 1]: 'key' } : {}, line, msg });
    };
    const emit = (x) => { out.push(x.key); done.add(x); };
    const rank = () => `第 ${out.length} 個`;

    if (!root) {
      F.push({ tree: null, cells: [], line: 3, msg: '樹是空的，走訪一下子就結束了。' });
      return F;
    }
    const rule = {
      in: '中序（inorder）的規則是：先走完左子樹，再輸出自己，最後走右子樹。',
      pre: '前序（preorder）的規則是：一到節點就先輸出自己，再走左子樹、右子樹。',
      post: '後序（postorder）的規則是：先走完左子樹和右子樹，最後才輸出自己。',
    }[order];
    snap(1, `我們要用${ORDER_NAME[order]}走訪這棵樹。${rule}下方的格子會依序記下輸出的數字，節點下方的小字則是它第幾個被輸出。`);

    const walk = (x, from) => {
      cur = x;
      const where = from ? `${from.side === 'L' ? '往左' : '往右'}來到 ${x.key}` : `從根節點 ${x.key} 出發`;
      if (order === 'pre') {
        emit(x);
        snap(5, `${where}。前序走訪一到節點就先輸出自己：寫下 ${x.key}（${rank()}）。` + (x.left || x.right ? '接著才去看它的子樹。' : '它是葉子，沒有子樹要看。'), true);
      } else if (order === 'in') {
        if (x.left) snap(6, `${where}。中序走訪要先把左子樹全部走完，才能輸出 ${x.key}，所以先往左走到 ${x.left.key}，${x.key} 在這裡等我們回來。`);
      } else if (x.left || x.right) {
        snap(x.left ? 6 : 9, `${where}。後序走訪要等左右兩棵子樹都走完，最後才輸出自己，所以 ${x.key} 先在這裡等著，我們往${x.left ? '左' : '右'}走到 ${(x.left || x.right).key}。`);
      }
      if (x.left) {
        stack.add(x);
        walk(x.left, { side: 'L' });
        stack.delete(x);
        cur = x;
      }
      if (order === 'in') {
        emit(x);
        snap(8, x.left
          ? `左子樹走完了，回到 ${x.key}，輸出它（${rank()}）。左子樹裡的數字都比 ${x.key} 小，它們剛好都已經先輸出了。`
          : `${where}。${x.key} 沒有左子樹，所以可以馬上輸出它（${rank()}）。`, true);
      }
      if (x.right) {
        if (order === 'post' && x.left) snap(9, `${x.key} 的左子樹走完了，但後序還要等右子樹，所以往右走到 ${x.right.key}。`);
        stack.add(x);
        walk(x.right, { side: 'R' });
        stack.delete(x);
        cur = x;
      }
      if (order === 'post') {
        emit(x);
        snap(11, x.left || x.right
          ? `${x.key} 的子樹全部走完了，現在才輸出 ${x.key}（${rank()}）。`
          : `${where}。${x.key} 是葉子，沒有子樹要等，直接輸出它（${rank()}）。`, true);
      }
    };
    walk(root, null);
    cur = null;
    const seq = out.join('、');
    const ending = {
      in: `輸出的順序是 ${seq}，剛好由小到大排好！這就是二元搜尋樹最重要的性質：中序走訪一定會得到排好的順序。`,
      pre: `輸出的順序是 ${seq}。前序的第一個一定是根；如果照這個順序把數字重新插入一棵空樹，會長出一模一樣的樹，所以前序很適合拿來「備份」一棵樹的形狀。`,
      post: `輸出的順序是 ${seq}。後序的最後一個一定是根；「孩子先處理完，自己再處理」的工作，例如計算子樹大小、釋放整棵樹的記憶體，用的都是後序。`,
    }[order];
    snap(0, `${ORDER_NAME[order]}走訪完成，每個節點剛好被輸出一次，總共花 O(n) 的時間。${ending}`);
    return F;
  }

  function setupTraversal(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['current', '正在拜訪的節點'], ['frontier', '等著我們回來的祖先'], ['visited', '已經輸出（小字是第幾個）'], ['key', '剛剛輸出的數字']]);
    const drawTree = V.tree(top, { binary: true, label: '一棵二元搜尋樹' });
    const drawCells = V.cells(bottom, { indexBase: 1 });
    const player = new V.Player(fig, (f) => { drawTree(f); drawCells(f); });
    let order = 'in';
    let root = build(balancedOrder([12, 25, 31, 40, 47, 58, 66, 73, 89]));
    const run = () => player.load(traversalFrames(root, order));
    player.extra.append(
      V.button('中序走訪', () => { order = 'in'; run(); }),
      V.button('前序走訪', () => { order = 'pre'; run(); }),
      V.button('後序走訪', () => { order = 'post'; run(); }),
      V.button('換一棵隨機的樹', () => { root = randomTree(V.narrow() ? 7 : V.rand(8, 10), 3); run(); }),
    );
    run();
  }

  function traversalSelftest() {
    const lists = [];
    const root = build(balancedOrder([12, 25, 31, 40, 47, 58, 66, 73, 89]));
    const odd = build([40, 20, 60, 30, 70, 65]); // 有只有一邊孩子的節點
    ['in', 'pre', 'post'].forEach((o) => {
      lists.push(traversalFrames(root, o), traversalFrames(odd, o), traversalFrames(build([7]), o));
    });
    lists.push(traversalFrames(null, 'in'));
    // 中序走訪輸出的順序必須是排好的
    const last = traversalFrames(odd, 'in').pop();
    if (last.cells.join(',') !== '20,30,40,60,65,70') throw new Error('中序走訪的輸出順序不對：' + last.cells);
    const post = traversalFrames(odd, 'post').pop();
    if (post.cells.join(',') !== '30,20,65,70,60,40') throw new Error('後序走訪的輸出順序不對：' + post.cells);
    return lists;
  }

  /* ------------------------------------------------------------------ */
  /* 3. 排好的順序 vs 打亂的順序：樹的高度                                */
  /* ------------------------------------------------------------------ */
  /** 把 1..n 隨機打亂後插入，重複 trials 次，回傳平均高度與最高的一次。 */
  const AVG_CACHE = {};
  function experiment(n, trials) {
    const id = `${n}x${trials}`;
    if (AVG_CACHE[id]) return AVG_CACHE[id];
    const rnd = seeded(n * 7919 + trials);
    let total = 0, worst = 0;
    for (let t = 0; t < trials; t++) {
      const keys = V.span(1, n);
      for (let k = n - 1; k > 0; k--) {
        const j = Math.floor(rnd() * (k + 1));
        [keys[k], keys[j]] = [keys[j], keys[k]];
      }
      let root = null, h = 0;
      keys.forEach((key) => {
        if (!root) { root = { key, left: null, right: null }; return; }
        let x = root, d = 1;
        for (;;) {
          if (key < x.key) { if (!x.left) { x.left = { key, left: null, right: null }; break; } x = x.left; }
          else { if (!x.right) { x.right = { key, left: null, right: null }; break; } x = x.right; }
          d++;
        }
        if (d > h) h = d;
      });
      total += h;
      if (h > worst) worst = h;
    }
    AVG_CACHE[id] = { avg: total / trials, worst };
    return AVG_CACHE[id];
  }

  function heightFrames(n, shuffled) {
    const F = [];
    let A = null, B = null;
    const depthOf = (r, k) => { let d = 0, x = r; while (x.key !== k) { x = k < x.key ? x.left : x.right; d++; } return d; };
    const pathEdges = (r, k) => {
      const e = {};
      let x = r;
      while (x.key !== k) { x = k < x.key ? x.left : x.right; e[x.key] = 'path'; }
      return e;
    };
    F.push({ a: null, b: null, msg: `我們準備了 1 到 ${n} 這 ${n} 個數字，分成兩種順序插入兩棵空的二元搜尋樹。上面那棵照著由小到大的順序插入；下面那棵照著打亂後的順序插入：${shuffled.join('、')}。` });
    for (let i = 0; i < n; i++) {
      const a = i + 1, b = shuffled[i];
      A = plainInsert(A, a);
      B = plainInsert(B, b);
      const da = depthOf(A, a), db = depthOf(B, b);
      const msg = i === 0
        ? `第 1 個數字：上面插入 ${a}、下面插入 ${b}，它們各自成為自己那棵樹的根節點。`
        : `第 ${i + 1} 個數字。上面插入 ${a}：它比樹裡每一個數字都大，只能一路往右走，掛在第 ${da} 層。下面插入 ${b}，掛在第 ${db} 層。目前的高度：上面 ${heightOf(A)}，下面 ${heightOf(B)}。`;
      F.push({
        a: view(A, { node: { [a]: 'key' }, edge: pathEdges(A, a) }),
        b: view(B, { node: { [b]: 'key' }, edge: pathEdges(B, b) }),
        msg,
      });
    }
    const small = experiment(n, 1000), big = experiment(1000, 200);
    F.push({
      a: view(A), b: view(B),
      msg: `${n} 個數字都放好了。排好的順序讓樹長成一條往右下斜的鏈，高度是 ${n - 1}，搜尋最壞要比較 ${n} 次；`
        + (heightOf(B) < n - 1 ? `打亂的順序，高度只有 ${heightOf(B)}。` : '這次打亂的順序運氣很差，剛好也長成了一條鏈（這種事發生的機率非常小）。')
        + `多做幾次實驗會更清楚：把 ${n} 個數字隨機打亂再插入，重複 1000 次，平均高度大約是 ${small.avg.toFixed(1)}，1000 次裡最高的一次是 ${small.worst}。`
        + `數字越多，差距越驚人：1000 個數字隨機插入，平均高度大約只有 ${Math.round(big.avg)}（log₂ 1000 大約是 10），排好的順序卻是 999。`,
    });
    return F;
  }

  function setupHeight(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const capA = V.el('p', 'viz-caption', '上：依照由小到大的順序插入');
    const capB = V.el('p', 'viz-caption', '下：依照打亂後的順序插入');
    const divA = V.el('div'), divB = V.el('div');
    stage.replaceChildren(capA, divA, capB, divB);
    V.legend(fig, [['key', '剛剛插入的數字（連到它的邊是它走過的路）']]);
    const opts = { binary: true, gapX: 40, gapY: 46, r: 17, empty: '（還沒有任何節點）' };
    const drawA = V.tree(divA, { ...opts, label: '依照排好的順序插入所長成的樹' });
    const drawB = V.tree(divB, { ...opts, label: '依照打亂的順序插入所長成的樹' });
    const player = new V.Player(fig, (f) => { drawA({ tree: f.a }); drawB({ tree: f.b }); });
    let n = V.narrow() ? 8 : 10;
    const select = V.el('select');
    [6, 8, 10, 12].forEach((k) => {
      const o = V.el('option', null, `${k} 個`);
      o.value = String(k);
      select.append(o);
    });
    select.value = String(n);
    const run = () => player.load(heightFrames(n, V.shuffle(V.span(1, n))));
    select.addEventListener('change', () => { n = Number(select.value) || 10; run(); });
    player.extra.append(V.field('數字個數', select), V.button('換一組打亂的順序', run));
    run();
  }

  V.register('ch12-bst-ops', setupOps, opsSelftest);
  V.register('ch12-bst-traversal', setupTraversal, traversalSelftest);
  V.register('ch12-bst-height', setupHeight, () => [heightFrames(6, [4, 1, 6, 2, 5, 3]), heightFrames(1, [1]), heightFrames(10, [3, 9, 1, 7, 5, 10, 2, 8, 4, 6])]);
})();
