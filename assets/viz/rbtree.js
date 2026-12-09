/*
 * 第 13 章：紅黑樹（Red-Black Trees）的互動圖解
 *
 *   ch13-rb-rotate  旋轉探索器：選一個節點做左旋或右旋，看 β 子樹怎麼換父親、中序走訪為什麼不變
 *   ch13-rb-insert  插入的一步一步：新節點塗紅、看叔叔的顏色、情況 1／2／3、最後把根塗黑
 *
 * 節點是 { key, red, left, right, parent } 的普通物件。產生 frames 的函式先複製一份樹再操作，
 * 每一個 frame 都存一份畫面用的完整快照，不會修改傳進來的樹，也不碰 DOM。
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                        */
  /* ------------------------------------------------------------------ */
  const isRed = (n) => !!n && n.red;
  function cloneTree(n, parent = null) {
    if (!n) return null;
    const c = { key: n.key, red: n.red, left: null, right: null, parent };
    c.left = cloneTree(n.left, c);
    c.right = cloneTree(n.right, c);
    return c;
  }
  const heightOf = (n) => (n ? 1 + Math.max(heightOf(n.left), heightOf(n.right)) : -1);
  const sizeOf = (n) => (n ? 1 + sizeOf(n.left) + sizeOf(n.right) : 0);
  const keysInorder = (n, out = []) => {
    if (n) { keysInorder(n.left, out); out.push(n.key); keysInorder(n.right, out); }
    return out;
  };
  const nodesOf = (n, out = []) => {
    if (n) { out.push(n); nodesOf(n.left, out); nodesOf(n.right, out); }
    return out;
  };
  const findKey = (n, k) => {
    while (n && n.key !== k) n = k < n.key ? n.left : n.right;
    return n;
  };
  /** 從根往下走到任何一個 nil，路上會經過幾個黑色節點（算根、不算 nil）。 */
  const blackCount = (n) => { let b = 0; for (let x = n; x; x = x.left) if (!x.red) b++; return b; };

  /** 左旋：x 的右孩子 y 升上來，x 成為 y 的左孩子，y 原本的左子樹改掛到 x 的右邊。 */
  function rotateLeft(T, x) {
    const y = x.right;
    x.right = y.left;
    if (y.left) y.left.parent = x;
    y.parent = x.parent;
    if (!x.parent) T.root = y;
    else if (x === x.parent.left) x.parent.left = y;
    else x.parent.right = y;
    y.left = x;
    x.parent = y;
  }
  /** 右旋：左旋的鏡像。 */
  function rotateRight(T, x) {
    const y = x.left;
    x.left = y.right;
    if (y.right) y.right.parent = x;
    y.parent = x.parent;
    if (!x.parent) T.root = y;
    else if (x === x.parent.right) x.parent.right = y;
    else x.parent.left = y;
    y.right = x;
    x.parent = y;
  }

  /**
   * 轉成 V.tree 的節點格式。st.node／st.sub／st.edge 都是「key → 文字」的對照表。
   * colored = true 時，節點的狀態就是它的顏色（red／black）。
   */
  function view(n, st = {}, colored = false) {
    if (!n) return null;
    const pick = (m) => (m && m[n.key] != null ? m[n.key] : '');
    const cls = colored ? (n.red ? 'red' : 'black') : pick(st.node);
    return {
      label: String(n.key),
      cls,
      sub: pick(st.sub),
      edgeCls: pick(st.edge),
      children: [view(n.left, st, colored), view(n.right, st, colored)],
    };
  }

  /** 檢查紅黑樹的規則（selftest 用），回傳「從根到 nil 的黑色節點數」。 */
  function checkRB(root) {
    if (isRed(root)) throw new Error('根節點不是黑色');
    const walk = (n, lo, hi, parent) => {
      if (!n) return 0;
      if (n.parent !== parent) throw new Error(`${n.key} 的 parent 指標不對`);
      if ((lo != null && n.key <= lo) || (hi != null && n.key >= hi)) throw new Error(`${n.key} 違反了左小右大`);
      if (n.red && (isRed(n.left) || isRed(n.right))) throw new Error(`紅色節點 ${n.key} 有紅色的孩子`);
      const a = walk(n.left, lo, n.key, n), b = walk(n.right, n.key, hi, n);
      if (a !== b) throw new Error(`${n.key} 底下左右兩邊的黑色節點數不一樣`);
      return a + (n.red ? 0 : 1);
    };
    return walk(root, null, null, null);
  }

  /* ------------------------------------------------------------------ */
  /* 1. 旋轉探索器                                                        */
  /* 程式碼（left_rotate）：1 def、2 y = x.right、3～5 β 改掛到 x、         */
  /*   6～12 y 接手 x 在父親底下的位置、13～14 x 成為 y 的左孩子            */
  /* ------------------------------------------------------------------ */
  function rotateFrames(root0, key, dir) {
    const T = { root: cloneTree(root0) };
    const L = dir === 'L';
    const name = L ? '左旋' : '右旋';
    const x = findKey(T.root, key);
    const plain = (st, msg, line) => {
      const states = {};
      keysInorder(T.root).forEach((k, i) => { if (st.node[k]) states[i] = st.node[k]; });
      return { tree: view(T.root, st), cells: keysInorder(T.root), states, line, msg };
    };
    if (!x) return { frames: [plain({ node: {} }, `樹上沒有 ${key} 這個節點，請從選單裡挑一個。`, 0)], root: root0 };
    const y = L ? x.right : x.left;
    if (!y) {
      return {
        frames: [plain({ node: { [key]: 'pivot' }, sub: { [key]: 'x' } },
          `x = ${key} 沒有${L ? '右' : '左'}孩子，沒有節點可以升上來，所以沒辦法對它${name}。${name}需要「往${L ? '右' : '左'}下方」有一個孩子，換一個節點試試看吧。`, 1)],
        root: root0,
      };
    }
    const alpha = L ? x.left : x.right, beta = L ? y.left : y.right, gamma = L ? y.right : y.left;
    const st = { node: { [x.key]: 'pivot', [y.key]: 'key' }, sub: { [x.key]: 'x', [y.key]: 'y' }, edge: {} };
    nodesOf(beta).forEach((n) => { st.node[n.key] = 'compare'; });
    if (beta) { st.sub[beta.key] = 'β'; st.edge[beta.key] = 'path'; }
    if (alpha) st.sub[alpha.key] = 'α';
    if (gamma) st.sub[gamma.key] = 'γ';
    const lo = Math.min(x.key, y.key), hi = Math.max(x.key, y.key);
    const sub = (s, t) => (t ? `（根是 ${t.key}）` : '（這裡是空的）');
    const h0 = heightOf(T.root);
    const F = [];
    F.push(plain(st, `要對 x = ${x.key} 做${name}。x 的${L ? '右' : '左'}孩子 y = ${y.key} 會升上來，x 降下去成為 y 的${L ? '左' : '右'}孩子。`
      + `α${sub('', alpha)}一直跟著 x、γ${sub('', gamma)}一直跟著 y，它們都不用動。` + (L ? '' : '右旋是左旋的鏡像，程式碼裡的 left 和 right 對調就是右旋。'), 2));
    F.push(plain(st, beta
      ? `唯一需要換父親的，是夾在中間的 β（根是 ${beta.key}，黃色的那一群）：它裡面的數字都比 ${lo} 大、比 ${hi} 小。旋轉之後，β 要從 y 身上拆下來，改掛到 x 的${L ? '右' : '左'}邊。`
      : `唯一可能需要換父親的，是夾在 ${lo} 和 ${hi} 中間的 β，不過這次 β 是空的，所以沒有東西要搬，x 的${L ? '右' : '左'}邊會變成空的。`, 3));
    const parent = x.parent;
    if (L) rotateLeft(T, x); else rotateRight(T, x);
    F.push(plain(st, `${name}完成。y = ${y.key} 升到原本 x 的位置${parent ? `（${parent.key} 的${parent.left === y ? '左' : '右'}孩子）` : '，成為新的根'}，x = ${x.key} 成為 y 的${L ? '左' : '右'}孩子，β 掛到了 x 的${L ? '右' : '左'}邊。整個過程只改了三個指標（和它們的父親指標），所以只要 O(1) 的時間。`, 13));
    const h1 = heightOf(T.root);
    F.push(plain(st, `看看下方的中序走訪：旋轉前後一模一樣，代表左小右大的規則完全沒有被破壞，改變的只有形狀。整棵樹的高度${h0 === h1 ? `維持 ${h1}` : `從 ${h0} 變成 ${h1}`}。想轉回去的話，選 ${y.key}，按「${L ? '右旋' : '左旋'}」。`, 0));
    return { frames: F, root: T.root };
  }

  /** 用一般的二元搜尋樹插入建一棵樹（旋轉探索器用，不需要顏色）。 */
  function buildPlain(keys) {
    const T = { root: null };
    keys.forEach((k) => {
      const z = { key: k, red: false, left: null, right: null, parent: null };
      let x = T.root, y = null;
      while (x) { y = x; x = k < x.key ? x.left : x.right; }
      z.parent = y;
      if (!y) T.root = z; else if (k < y.key) y.left = z; else y.right = z;
    });
    return T.root;
  }
  const ROTATE_START = [30, 15, 60, 45, 75, 40, 50, 90];

  function setupRotate(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['pivot', 'x：往下降的節點'], ['key', 'y：往上升的節點'], ['compare', 'β：換父親的子樹']]);
    const drawTree = V.tree(top, { binary: true, label: '一棵二元搜尋樹，正在示範旋轉' });
    const drawCells = V.cells(bottom, { index: false });
    const player = new V.Player(fig, (f) => { drawTree(f); drawCells(f); });
    let root = buildPlain(ROTATE_START);
    const select = V.el('select');
    const fill = () => {
      const keep = select.value;
      select.replaceChildren(...keysInorder(root).map((k) => {
        const o = V.el('option', null, String(k));
        o.value = String(k);
        return o;
      }));
      if (keep) select.value = keep;
    };
    const rotate = (dir) => {
      const k = Number(select.value);
      const r = rotateFrames(root, k, dir);
      root = r.root;
      player.load(r.frames);
      const y = findKey(root, k) && findKey(root, k).parent;
      if (r.frames.length > 1 && y) select.value = String(y.key);
    };
    fill();
    select.value = '30';
    player.extra.append(
      V.field('節點', select),
      V.button('左旋', () => rotate('L')),
      V.button('右旋', () => rotate('R')),
      V.button('回到一開始的樹', () => {
        root = buildPlain(ROTATE_START);
        select.value = '30';
        player.load([{ tree: view(root), cells: keysInorder(root), line: 0, msg: '回到一開始的樹了。選一個節點，按「左旋」或「右旋」試試看。' }]);
      }),
    );
    const intro = {
      tree: view(root), cells: keysInorder(root), line: 1,
      msg: '這是一棵普通的二元搜尋樹，下方是它的中序走訪。旋轉是平衡搜尋樹最重要的小動作：讓一個孩子升上來、父親降下去。先一起看對根節點 30 做一次左旋；之後可以自己選節點試試看。',
    };
    const first = rotateFrames(root, 30, 'L');
    root = first.root;
    select.value = '60';
    player.load([intro, ...first.frames]);
  }

  function rotateSelftest() {
    const r0 = buildPlain(ROTATE_START);
    const lists = [];
    keysInorder(r0).forEach((k) => {
      ['L', 'R'].forEach((d) => {
        const r = rotateFrames(r0, k, d);
        if (keysInorder(r.root).join(',') !== keysInorder(r0).join(',')) throw new Error('旋轉之後中序走訪改變了');
        lists.push(r.frames);
      });
    });
    // 左旋之後再右旋，要回到原本的形狀
    const a = rotateFrames(r0, 30, 'L').root;
    const b = rotateFrames(a, 60, 'R').root;
    const shape = (n) => (n ? `(${shape(n.left)} ${n.key} ${shape(n.right)})` : '.');
    if (shape(b) !== shape(r0)) throw new Error('左旋再右旋沒有回到原本的樹');
    lists.push(rotateFrames(r0, 99, 'L').frames);
    return lists;
  }

  /* ------------------------------------------------------------------ */
  /* 2. 插入                                                              */
  /* 程式碼（rb_insert）：1 def、2 一般插入並塗紅、4 while 父親是紅色、    */
  /*   8 叔叔 u、10 情況 1 上色、12 z 往上搬、14 情況 2 拐彎、16 拉直、      */
  /*   18 情況 3 上色、20 對祖父旋轉、21 根塗黑                              */
  /* ------------------------------------------------------------------ */
  function insertFrames(root0, key, opts = {}) {
    const T = { root: cloneTree(root0) };
    const F = [];
    let roles = {}, edges = {};
    const snap = (line, msg) => F.push({ tree: view(T.root, { sub: roles, edge: edges }, true), line, msg });
    const prefix = opts.prefix || '';

    if (findKey(T.root, key)) {
      roles = { [key]: '已有' };
      snap(1, `${prefix}${key} 已經在樹裡了。為了讓畫面清楚，這個圖解不放重複的數字，換一個數字試試看吧。`);
      return { frames: F, root: root0, rotations: 0, recolors: 0 };
    }
    if (!opts.quiet) snap(1, `${prefix}要把 ${key} 插入這棵紅黑樹。節點下方的小字會標出這一步的主角：z 是需要處理的紅色節點，p 是它的父親，g 是祖父，u 是叔叔（祖父的另一個孩子）。`);

    // 一般的二元搜尋樹插入
    let x = T.root, y = null;
    const path = [];
    while (x) { path.push(x.key); y = x; x = key < x.key ? x.left : x.right; }
    const z = { key, red: true, left: null, right: null, parent: y };
    if (!y) T.root = z; else if (key < y.key) y.left = z; else y.right = z;
    roles = { [key]: 'z' };
    edges = {};
    path.slice(1).forEach((k) => { edges[k] = 'path'; });
    if (y) edges[key] = 'path';
    const side = y && key < y.key ? '左' : '右';
    const where = !y ? '' : path.length === 1
      ? `根節點 ${y.key} 的${side}邊是空的，就把 ${key} 掛在那裡。`
      : `和一般的二元搜尋樹一樣，從根往下找空位：${path.join(' → ')}，把 ${key} 掛在 ${y.key} 的${side}邊。`;
    const why = opts.quiet
      ? '新節點先塗成紅色。'
      : '新節點一律先塗成紅色：多一個紅色節點，不會改變任何一條路上的黑色節點數，所以只有「紅色不能相連」或「根是黑色」這兩條規則可能被破壞。';
    snap(2, (opts.quiet ? prefix : '') + (y ? where + why : `樹是空的，${key} 直接成為根節點。新節點一律先塗成紅色。`));

    let cur = z, rotations = 0, recolors = 0;
    const roleMap = (n) => {
      const p = n.parent, g = p && p.parent;
      const r = { [n.key]: 'z' };
      if (p) r[p.key] = 'p';
      if (g) {
        r[g.key] = 'g';
        const u = p === g.left ? g.right : g.left;
        if (u) r[u.key] = 'u';
      }
      return r;
    };
    if (!isRed(cur.parent)) {
      edges = {};
      snap(4, cur.parent
        ? `z 的父親 ${cur.parent.key} 是黑色，紅色的 z 接在黑色節點底下，沒有紅紅相連，不需要任何修補。`
        : 'z 沒有父親（它就是根），不會有紅紅相連的問題，迴圈不用執行。');
    }
    while (isRed(cur.parent)) {
      const p = cur.parent, g = p.parent; // p 是紅色，所以不是根，一定有祖父 g
      const pLeft = p === g.left;
      const u = pLeft ? g.right : g.left;
      roles = roleMap(cur);
      edges = { [cur.key]: 'path', [p.key]: 'path' };
      snap(8, `z = ${cur.key} 的父親 p = ${p.key} 也是紅色，兩個紅色節點連在一起了。要怎麼修補，取決於叔叔 u，也就是祖父 g = ${g.key} 的另一個孩子：`
        + (u ? `u = ${u.key}，是${u.red ? '紅色' : '黑色'}的。` : 'u 是空的（None），空的位置一律算是黑色，所以 is_red(u) 是 False。'));
      if (isRed(u)) {
        p.red = false;
        u.red = false;
        g.red = true;
        recolors++;
        snap(10, `情況 1：叔叔是紅色。把 p = ${p.key} 和 u = ${u.key} 塗黑，祖父 g = ${g.key} 塗紅。經過 g 往下的每一條路，都是少了 g 這個黑色、多了 p 或 u 這個黑色，黑色節點數不變；p 和 z 的紅紅相連也解開了。`);
        cur = g;
        roles = roleMap(cur);
        edges = {};
        if (!cur.parent) snap(12, `把 z 移到 g = ${g.key}。它是根節點，沒有父親，迴圈結束；根現在是紅色的，最後一步會處理它。`);
        else if (isRed(cur.parent)) snap(12, `可是 g = ${g.key} 變紅之後，它的父親 ${cur.parent.key} 也是紅色，問題往上搬了兩層。把 z 移到 ${g.key}，用同樣的方法繼續處理。`);
        else snap(12, `把 z 移到 g = ${g.key}。它的父親 ${cur.parent.key} 是黑色，沒有紅紅相連了，迴圈結束。`);
      } else {
        const inner = pLeft ? cur === p.right : cur === p.left;
        if (inner) {
          snap(14, `情況 2：叔叔是黑色，而且 z 是「內側」的孫子：從 g 往${pLeft ? '左' : '右'}到 p，從 p 卻往${pLeft ? '右' : '左'}到 z，拐了一個彎。先對 p = ${p.key} 做一次${pLeft ? '左' : '右'}旋，把這個彎拉直。`);
          if (pLeft) rotateLeft(T, p); else rotateRight(T, p);
          rotations++;
          cur = p;
          roles = roleMap(cur);
          edges = { [cur.key]: 'path', [cur.parent.key]: 'path' };
          snap(16, `彎拉直了。z 改成指向原本的父親 ${cur.key}，它和新的父親 ${cur.parent.key}、祖父 ${g.key} 排成一直線。紅紅相連還在，但已經變成情況 3 的樣子了。`);
        }
        const q = cur.parent;
        snap(18, `情況 3：叔叔是黑色，而且 z = ${cur.key}、p = ${q.key}、g = ${g.key} 排成一直線。把 p 塗黑、g 塗紅，再對 g 做一次${pLeft ? '右' : '左'}旋，讓 p 升上去，當這一小段的新頂點。`);
        q.red = false;
        g.red = true;
        if (pLeft) rotateRight(T, g); else rotateLeft(T, g);
        rotations++;
        roles = { [cur.key]: 'z', [q.key]: 'p', [g.key]: 'g' };
        edges = { [cur.key]: 'path', [g.key]: 'path' };
        snap(20, `旋轉完成。黑色的 ${q.key} 站上了原本 g 的位置，紅色的 ${cur.key} 和 ${g.key} 分站在它的兩邊。紅紅相連消失了，而且穿過這一小段的每一條路，黑色節點數都和原來一樣。p 現在是黑色，迴圈自然結束。`);
      }
    }
    roles = {};
    edges = {};
    if (T.root.red) {
      T.root.red = false;
      snap(21, `最後一步：把根節點 ${T.root.key} 塗成黑色。根從紅變黑，等於每一條路都多了一個黑色節點，大家一起加一，依然一樣多。`);
    } else if (!opts.quiet) {
      snap(21, `最後一步：根節點 ${T.root.key} 本來就是黑色，不用動。`);
    }
    if (!opts.quiet) {
      const work = [];
      if (recolors) work.push(`${recolors} 次情況 1 的重新上色`);
      if (rotations) work.push(`${rotations} 次旋轉`);
      snap(0, `插入完成，五條規則全部成立。現在有 ${sizeOf(T.root)} 個節點，高度是 ${heightOf(T.root)}，每一條從根往下走到底的路都剛好經過 ${blackCount(T.root)} 個黑色節點。這次修補${work.length ? `一共用了 ${work.join('和 ')}` : '什麼都不用做'}。`);
    }
    return { frames: F, root: T.root, rotations, recolors };
  }

  /** 從空樹開始，依序插入 keys，把每一次插入的 frames 接起來。 */
  function sequenceFrames(keys) {
    let root = null, rotations = 0;
    const F = [{ tree: null, line: 1, msg: `從一棵空的紅黑樹開始，依序插入 ${keys.join('、')}。如果是一般的二元搜尋樹，排好的資料會長成一條鏈；看看紅黑樹怎麼一路調整，讓自己保持矮矮的。` }];
    keys.forEach((k, i) => {
      const r = insertFrames(root, k, { quiet: true, prefix: `第 ${i + 1} 個數字 ${k}：` });
      root = r.root;
      rotations += r.rotations;
      F.push(...r.frames);
    });
    F.push({
      tree: view(root, {}, true), line: 0,
      msg: `${keys.length} 個數字都插入完成了。這棵紅黑樹的高度是 ${heightOf(root)}，而一般的二元搜尋樹依同樣的順序插入，高度會是 ${keys.length - 1}。一路上總共只用了 ${rotations} 次旋轉。`,
    });
    return F;
  }

  function buildRB(keys) {
    return keys.reduce((r, k) => insertFrames(r, k, { quiet: true }).root, null);
  }
  const INSERT_START = [40, 20, 60, 10, 30, 50, 70, 25, 35];
  const INSERT_DEMO = 27;

  function setupInsert(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { binary: true, label: '一棵紅黑樹', empty: '（樹是空的）' }), [
      ['red', '紅色節點'], ['black', '黑色節點'],
    ]);
    const maxNodes = V.narrow() ? 11 : 15;
    let root = buildRB(INSERT_START);
    const input = V.el('input');
    input.type = 'number';
    input.min = '1';
    input.max = '99';
    input.value = String(INSERT_DEMO);
    const say = (msg) => player.load([{ tree: view(root, {}, true), line: 0, msg }]);
    const insert = (k) => {
      if (!findKey(root, k) && sizeOf(root) >= maxNodes) {
        return say(`樹上已經有 ${sizeOf(root)} 個節點了。為了讓畫面看得清楚，按「清空」或「換一棵隨機的紅黑樹」再繼續吧。`);
      }
      const r = insertFrames(root, k);
      root = r.root;
      player.load(r.frames);
    };
    player.extra.append(
      V.field('數字', input),
      V.button('插入', () => {
        const k = Number(input.value);
        if (!Number.isInteger(k) || k < 1 || k > 99) return say('請先在「數字」格子裡輸入一個 1～99 的整數，再按「插入」。');
        insert(k);
      }),
      V.button('隨機插入一個數字', () => {
        if (sizeOf(root) >= maxNodes) return insert(root ? root.key : 1);
        let k;
        do { k = V.rand(1, 99); } while (findKey(root, k));
        input.value = String(k);
        insert(k);
      }),
      V.button('從空樹依序插入 1～10', () => {
        const keys = V.span(1, V.narrow() ? 8 : 10);
        root = buildRB(keys);
        player.load(sequenceFrames(keys));
      }),
      V.button('換一棵隨機的紅黑樹', () => {
        const set = new Set();
        while (set.size < (V.narrow() ? 6 : 8)) set.add(V.rand(1, 99));
        root = buildRB([...set]);
        say(`換了一棵新的紅黑樹：${sizeOf(root)} 個節點，高度 ${heightOf(root)}。輸入一個數字按「插入」，或是按「隨機插入一個數字」，看看它怎麼修補。`);
      }),
      V.button('清空', () => {
        root = null;
        say('樹清空了。試著一個一個插入數字，看看紅黑樹從零開始長大的樣子。');
      }),
    );
    const intro = {
      tree: view(root, {}, true), line: 0,
      msg: `這是一棵有 ${sizeOf(root)} 個節點的紅黑樹，每一條從根往下走到底的路，都剛好經過 ${blackCount(root)} 個黑色節點。先一起看插入 ${INSERT_DEMO} 會發生什麼事：它會先遇到情況 1，問題往上搬，再遇到情況 2 和 3。`,
    };
    const first = insertFrames(root, INSERT_DEMO);
    root = first.root;
    player.load([intro, ...first.frames]);
  }

  function insertSelftest() {
    const start = buildRB(INSERT_START);
    checkRB(start);
    const demo = insertFrames(start, INSERT_DEMO);
    checkRB(demo.root);
    // 示範用的例子要真的經過情況 1、2、3
    const lines = demo.frames.map((f) => f.line);
    if (!(lines.includes(10) && lines.includes(14) && lines.includes(20))) throw new Error('示範的插入沒有經過三種情況');
    const lists = [demo.frames, insertFrames(null, 5).frames, insertFrames(start, 40).frames, insertFrames(start, 99).frames, sequenceFrames(V.span(1, 10))];
    // 隨機測試：亂序、排好、反過來的插入，每一步之後都要符合五條規則，而且高度 ≤ 2 log₂(n + 1)
    let seed = 2026;
    const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
    for (let t = 0; t < 200; t++) {
      const n = 1 + Math.floor(rnd() * 60);
      let keys = V.span(1, n);
      if (t % 3 === 0) keys.reverse();
      else if (t % 3 === 1) {
        for (let k = n - 1; k > 0; k--) { const j = Math.floor(rnd() * (k + 1)); [keys[k], keys[j]] = [keys[j], keys[k]]; }
      }
      let root = null;
      keys.forEach((k, i) => {
        const r = insertFrames(root, k, { quiet: t % 2 === 0 });
        root = r.root;
        checkRB(root);
        if (heightOf(root) + 1 > 2 * Math.log2(i + 2) + 1e-9) throw new Error('紅黑樹的高度超過了 2 log₂(n + 1)');
        if (r.rotations > 2) throw new Error('一次插入用了超過兩次旋轉');
      });
      if (keysInorder(root).join(',') !== V.span(1, n).join(',')) throw new Error('紅黑樹的中序走訪不正確');
    }
    if (keysInorder(start).join(',') !== [...INSERT_START].sort((a, b) => a - b).join(',')) throw new Error('產生 frames 時修改了原本的樹');
    return lists;
  }

  V.register('ch13-rb-rotate', setupRotate, rotateSelftest);
  V.register('ch13-rb-insert', setupInsert, insertSelftest);
})();
