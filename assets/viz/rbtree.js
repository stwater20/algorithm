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
  // 英文的單複數：1 rotation、2 rotations
  const enCount = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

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
    const nameEn = L ? 'left rotation' : 'right rotation';
    const nameJa = L ? '左回転' : '右回転';
    const x = findKey(T.root, key);
    const plain = (st, msg, line) => {
      const states = {};
      keysInorder(T.root).forEach((k, i) => { if (st.node[k]) states[i] = st.node[k]; });
      return { tree: view(T.root, st), cells: keysInorder(T.root), states, line, msg };
    };
    if (!x) return { frames: [plain({ node: {} }, V.L(
      `樹上沒有 ${key} 這個節點，請從選單裡挑一個。`,
      `There's no node ${key} in the tree. Please pick one from the menu.`,
      `木に ${key} というノードはありません。メニューから選んでください。`), 0)], root: root0 };
    const y = L ? x.right : x.left;
    if (!y) {
      return {
        frames: [plain({ node: { [key]: 'pivot' }, sub: { [key]: 'x' } },
          V.L(
            `x = ${key} 沒有${L ? '右' : '左'}孩子，沒有節點可以升上來，所以沒辦法對它${name}。${name}需要「往${L ? '右' : '左'}下方」有一個孩子，換一個節點試試看吧。`,
            `x = ${key} has no ${L ? 'right' : 'left'} child, so there's no node to move up, and we can't do a ${nameEn} on it. A ${nameEn} needs a child "down to the ${L ? 'right' : 'left'}". Try another node.`,
            `x = ${key} には${L ? '右' : '左'}の子がないので、持ち上げるノードがなく、${nameJa}はできません。${nameJa}には「${L ? '右' : '左'}下」に子が必要です。別のノードで試してみましょう。`), 1)],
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
    const subEn = (t) => (t ? ` (rooted at ${t.key})` : ' (empty here)');
    const subJa = (t) => (t ? `（根は ${t.key}）` : '（ここでは空）');
    const h0 = heightOf(T.root);
    const F = [];
    F.push(plain(st, V.L(
      `要對 x = ${x.key} 做${name}。x 的${L ? '右' : '左'}孩子 y = ${y.key} 會升上來，x 降下去成為 y 的${L ? '左' : '右'}孩子。`
      + `α${sub('', alpha)}一直跟著 x、γ${sub('', gamma)}一直跟著 y，它們都不用動。` + (L ? '' : '右旋是左旋的鏡像，程式碼裡的 left 和 right 對調就是右旋。'),
      `Let's do a ${nameEn} on x = ${x.key}. x's ${L ? 'right' : 'left'} child y = ${y.key} moves up, and x moves down to become y's ${L ? 'left' : 'right'} child. `
      + `α${subEn(alpha)} stays with x and γ${subEn(gamma)} stays with y, so neither of them has to move.` + (L ? '' : ' A right rotation is the mirror image of a left rotation: swap left and right in the code and you have it.'),
      `x = ${x.key} を${nameJa}します。x の${L ? '右' : '左'}の子 y = ${y.key} が上がり、x は下がって y の${L ? '左' : '右'}の子になります。`
      + `α${subJa(alpha)}はずっと x に、γ${subJa(gamma)}はずっと y についていくので、どちらも動かなくて大丈夫です。` + (L ? '' : '右回転は左回転の鏡写しで、コードの left と right を入れ替えれば右回転になります。')), 2));
    F.push(plain(st, beta
      ? V.L(
        `唯一需要換父親的，是夾在中間的 β（根是 ${beta.key}，黃色的那一群）：它裡面的數字都比 ${lo} 大、比 ${hi} 小。旋轉之後，β 要從 y 身上拆下來，改掛到 x 的${L ? '右' : '左'}邊。`,
        `The only piece that needs a new parent is β in the middle (rooted at ${beta.key}, the yellow group): every number in it is larger than ${lo} and smaller than ${hi}. After the rotation, β is unhooked from y and hung on x's ${L ? 'right' : 'left'} side instead.`,
        `親を替える必要があるのは、間に挟まれた β（根は ${beta.key}、黄色のグループ）だけです。その中の数はどれも ${lo} より大きく ${hi} より小さいので、回転のあと β は y から外され、x の${L ? '右' : '左'}側につけ替えられます。`)
      : V.L(
        `唯一可能需要換父親的，是夾在 ${lo} 和 ${hi} 中間的 β，不過這次 β 是空的，所以沒有東西要搬，x 的${L ? '右' : '左'}邊會變成空的。`,
        `The only piece that might need a new parent is β, sandwiched between ${lo} and ${hi}. This time β is empty, so there's nothing to move, and x's ${L ? 'right' : 'left'} side becomes empty.`,
        `親を替える可能性があるのは ${lo} と ${hi} の間に挟まれた β だけですが、今回 β は空なので運ぶものはなく、x の${L ? '右' : '左'}側は空になります。`), 3));
    const parent = x.parent;
    if (L) rotateLeft(T, x); else rotateRight(T, x);
    F.push(plain(st, V.L(
      `${name}完成。y = ${y.key} 升到原本 x 的位置${parent ? `（${parent.key} 的${parent.left === y ? '左' : '右'}孩子）` : '，成為新的根'}，x = ${x.key} 成為 y 的${L ? '左' : '右'}孩子，β 掛到了 x 的${L ? '右' : '左'}邊。整個過程只改了三個指標（和它們的父親指標），所以只要 O(1) 的時間。`,
      `The ${nameEn} is done. y = ${y.key} moved up into x's old place${parent ? ` (as ${parent.key}'s ${parent.left === y ? 'left' : 'right'} child)` : ', becoming the new root'}, x = ${x.key} became y's ${L ? 'left' : 'right'} child, and β now hangs on x's ${L ? 'right' : 'left'} side. Only three pointers changed (plus their parent pointers), so it takes just O(1) time.`,
      `${nameJa}が終わりました。y = ${y.key} が x の元の位置に上がり${parent ? `（${parent.key} の${parent.left === y ? '左' : '右'}の子）` : '、新しい根になり'}、x = ${x.key} は y の${L ? '左' : '右'}の子に、β は x の${L ? '右' : '左'}側につきました。変わったのはポインタ 3 本（とそれぞれの親ポインタ）だけなので、O(1) の時間で済みます。`), 13));
    const h1 = heightOf(T.root);
    F.push(plain(st, V.L(
      `看看下方的中序走訪：旋轉前後一模一樣，代表左小右大的規則完全沒有被破壞，改變的只有形狀。整棵樹的高度${h0 === h1 ? `維持 ${h1}` : `從 ${h0} 變成 ${h1}`}。想轉回去的話，選 ${y.key}，按「${L ? '右旋' : '左旋'}」。`,
      `Look at the inorder traversal below: it's exactly the same before and after the rotation, so the smaller-left, larger-right rule wasn't broken at all; only the shape changed. The height of the whole tree ${h0 === h1 ? `stayed at ${h1}` : `went from ${h0} to ${h1}`}. To rotate back, pick ${y.key} and press "${L ? 'Rotate right' : 'Rotate left'}".`,
      `下の通りがけ順を見てください。回転の前と後でまったく同じです。つまり「左が小さく右が大きい」ルールは少しも崩れておらず、変わったのは形だけです。木全体の高さは${h0 === h1 ? ` ${h1} のままです` : ` ${h0} から ${h1} に変わりました`}。元に戻したいときは ${y.key} を選んで「${L ? '右回転' : '左回転'}」を押してください。`), 0));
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
    V.legend(fig, [
      ['pivot', V.L('x：往下降的節點', 'x: the node moving down', 'x：下がるノード')],
      ['key', V.L('y：往上升的節點', 'y: the node moving up', 'y：上がるノード')],
      ['compare', V.L('β：換父親的子樹', 'β: the subtree that changes parent', 'β：親が替わる部分木')],
    ]);
    const drawTree = V.tree(top, { binary: true, label: V.L('一棵二元搜尋樹，正在示範旋轉', 'A binary search tree demonstrating a rotation', '回転を実演している二分探索木') });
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
      V.field(V.L('節點', 'Node', 'ノード'), select),
      V.button(V.L('左旋', 'Rotate left', '左回転'), () => rotate('L')),
      V.button(V.L('右旋', 'Rotate right', '右回転'), () => rotate('R')),
      V.button(V.L('回到一開始的樹', 'Back to the starting tree', '最初の木に戻す'), () => {
        root = buildPlain(ROTATE_START);
        select.value = '30';
        player.load([{ tree: view(root), cells: keysInorder(root), line: 0, msg: V.L(
          '回到一開始的樹了。選一個節點，按「左旋」或「右旋」試試看。',
          'We\'re back to the starting tree. Pick a node and press "Rotate left" or "Rotate right" to try it out.',
          '最初の木に戻りました。ノードを選んで「左回転」か「右回転」を押してみましょう。') }]);
      }),
    );
    const intro = {
      tree: view(root), cells: keysInorder(root), line: 1,
      msg: V.L(
        '這是一棵普通的二元搜尋樹，下方是它的中序走訪。旋轉是平衡搜尋樹最重要的小動作：讓一個孩子升上來、父親降下去。先一起看對根節點 30 做一次左旋；之後可以自己選節點試試看。',
        "This is an ordinary binary search tree, with its inorder traversal shown below. A rotation is the most important little move in balanced search trees: a child moves up and its parent moves down. Let's first watch a left rotation on the root, 30; after that, pick nodes yourself and try it.",
        'これはふつうの二分探索木で、下にはその通りがけ順が表示されています。回転は平衡探索木でいちばん大切な小さな操作で、子を持ち上げて親を下げます。まずは根 30 を左回転する様子を一緒に見てみましょう。そのあとは自分でノードを選んで試してみてください。'),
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
      roles = { [key]: V.L('已有', 'exists', '既存') };
      snap(1, V.L(
        `${prefix}${key} 已經在樹裡了。為了讓畫面清楚，這個圖解不放重複的數字，換一個數字試試看吧。`,
        `${prefix}${key} is already in the tree. To keep the picture clear, this demo doesn't store duplicates, so try a different number.`,
        `${prefix}${key} はもう木の中にあります。図を見やすくするため、この図解では重複した数は入れません。別の数で試してみましょう。`));
      return { frames: F, root: root0, rotations: 0, recolors: 0 };
    }
    if (!opts.quiet) snap(1, V.L(
      `${prefix}要把 ${key} 插入這棵紅黑樹。節點下方的小字會標出這一步的主角：z 是需要處理的紅色節點，p 是它的父親，g 是祖父，u 是叔叔（祖父的另一個孩子）。`,
      `${prefix}Let's insert ${key} into this red-black tree. The small labels under the nodes mark the key players at each step: z is the red node that needs attention, p is its parent, g is its grandparent, and u is its uncle (the grandparent's other child).`,
      `${prefix}この赤黒木に ${key} を挿入します。ノードの下の小さな文字は、各ステップの主役を表します。z は手当てが必要な赤いノード、p はその親、g は祖父、u はおじ（祖父のもう一方の子）です。`));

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
    const sideEn = y && key < y.key ? 'left' : 'right';
    const where = !y ? '' : path.length === 1
      ? V.L(
        `根節點 ${y.key} 的${side}邊是空的，就把 ${key} 掛在那裡。`,
        `The ${sideEn} side of the root ${y.key} is empty, so ${key} goes there. `,
        `根 ${y.key} の${side}側が空いているので、${key} をそこにつけます。`)
      : V.L(
        `和一般的二元搜尋樹一樣，從根往下找空位：${path.join(' → ')}，把 ${key} 掛在 ${y.key} 的${side}邊。`,
        `Just like in an ordinary binary search tree, walk down from the root to find an empty spot (${path.join(' → ')}) and hang ${key} on the ${sideEn} side of ${y.key}. `,
        `ふつうの二分探索木と同じように、根から下りて空き場所を探し（${path.join(' → ')}）、${key} を ${y.key} の${side}側につけます。`);
    const why = opts.quiet
      ? V.L('新節點先塗成紅色。', 'The new node starts out red.', '新しいノードはまず赤く塗ります。')
      : V.L(
        '新節點一律先塗成紅色：多一個紅色節點，不會改變任何一條路上的黑色節點數，所以只有「紅色不能相連」或「根是黑色」這兩條規則可能被破壞。',
        'A new node is always painted red first: one extra red node doesn\'t change the number of black nodes on any path, so only two rules can possibly break, "no two reds in a row" and "the root is black".',
        '新しいノードは必ずまず赤く塗ります。赤いノードが 1 つ増えても、どの道の黒いノードの数も変わらないので、崩れる可能性があるのは「赤は連続できない」と「根は黒」の 2 つのルールだけです。');
    snap(2, (opts.quiet ? prefix : '') + (y ? where + why : V.L(
      `樹是空的，${key} 直接成為根節點。新節點一律先塗成紅色。`,
      `The tree is empty, so ${key} simply becomes the root. A new node always starts out red.`,
      `木が空なので、${key} がそのまま根になります。新しいノードは必ずまず赤く塗ります。`)));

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
        ? V.L(
          `z 的父親 ${cur.parent.key} 是黑色，紅色的 z 接在黑色節點底下，沒有紅紅相連，不需要任何修補。`,
          `z's parent ${cur.parent.key} is black. A red z under a black node means no two reds in a row, so no repair is needed.`,
          `z の親 ${cur.parent.key} は黒です。赤い z が黒いノードの下につくので赤が連続することはなく、修復はいりません。`)
        : V.L(
          'z 沒有父親（它就是根），不會有紅紅相連的問題，迴圈不用執行。',
          'z has no parent (it is the root), so there can be no red-red problem, and the loop doesn\'t run at all.',
          'z には親がありません（z 自身が根です）。赤が連続する問題は起こらないので、ループは実行されません。'));
    }
    while (isRed(cur.parent)) {
      const p = cur.parent, g = p.parent; // p 是紅色，所以不是根，一定有祖父 g
      const pLeft = p === g.left;
      const u = pLeft ? g.right : g.left;
      roles = roleMap(cur);
      edges = { [cur.key]: 'path', [p.key]: 'path' };
      snap(8, V.L(
        `z = ${cur.key} 的父親 p = ${p.key} 也是紅色，兩個紅色節點連在一起了。要怎麼修補，取決於叔叔 u，也就是祖父 g = ${g.key} 的另一個孩子：`
        + (u ? `u = ${u.key}，是${u.red ? '紅色' : '黑色'}的。` : 'u 是空的（None），空的位置一律算是黑色，所以 is_red(u) 是 False。'),
        `z = ${cur.key}'s parent p = ${p.key} is red too, so now two red nodes are in a row. How we repair this depends on the uncle u, the other child of the grandparent g = ${g.key}: `
        + (u ? `u = ${u.key}, which is ${u.red ? 'red' : 'black'}.` : 'u is empty (None). An empty spot always counts as black, so is_red(u) is False.'),
        `z = ${cur.key} の親 p = ${p.key} も赤なので、赤いノードが 2 つ続いてしまいました。どう直すかは、おじ u、つまり祖父 g = ${g.key} のもう一方の子で決まります。`
        + (u ? `u = ${u.key} は${u.red ? '赤' : '黒'}です。` : 'u は空（None）です。空の場所は必ず黒として数えるので、is_red(u) は False です。')));
      if (isRed(u)) {
        p.red = false;
        u.red = false;
        g.red = true;
        recolors++;
        snap(10, V.L(
          `情況 1：叔叔是紅色。把 p = ${p.key} 和 u = ${u.key} 塗黑，祖父 g = ${g.key} 塗紅。經過 g 往下的每一條路，都是少了 g 這個黑色、多了 p 或 u 這個黑色，黑色節點數不變；p 和 z 的紅紅相連也解開了。`,
          `Case 1: the uncle is red. Paint p = ${p.key} and u = ${u.key} black, and paint the grandparent g = ${g.key} red. Every path going down through g loses g's black and gains the black of p or u, so the black count doesn't change, and the red-red link between p and z is gone.`,
          `ケース 1：おじが赤の場合です。p = ${p.key} と u = ${u.key} を黒に、祖父 g = ${g.key} を赤に塗ります。g を通って下りるどの道も、g の黒が 1 つ減って p か u の黒が 1 つ増えるので、黒いノードの数は変わりません。p と z の赤の連続も解消されます。`));
        cur = g;
        roles = roleMap(cur);
        edges = {};
        if (!cur.parent) snap(12, V.L(
          `把 z 移到 g = ${g.key}。它是根節點，沒有父親，迴圈結束；根現在是紅色的，最後一步會處理它。`,
          `Move z up to g = ${g.key}. It's the root and has no parent, so the loop ends. The root is red right now; the last step will take care of that.`,
          `z を g = ${g.key} に移します。g は根で親がないので、ループは終わります。今は根が赤ですが、最後のステップで直します。`));
        else if (isRed(cur.parent)) snap(12, V.L(
          `可是 g = ${g.key} 變紅之後，它的父親 ${cur.parent.key} 也是紅色，問題往上搬了兩層。把 z 移到 ${g.key}，用同樣的方法繼續處理。`,
          `But now that g = ${g.key} is red, its parent ${cur.parent.key} is red too: the problem has moved up two levels. Move z to ${g.key} and keep going the same way.`,
          `ところが g = ${g.key} が赤になったので、その親 ${cur.parent.key} も赤で、問題が 2 段上に移りました。z を ${g.key} に移して、同じ方法で続けます。`));
        else snap(12, V.L(
          `把 z 移到 g = ${g.key}。它的父親 ${cur.parent.key} 是黑色，沒有紅紅相連了，迴圈結束。`,
          `Move z to g = ${g.key}. Its parent ${cur.parent.key} is black, so there's no red-red link anymore, and the loop ends.`,
          `z を g = ${g.key} に移します。その親 ${cur.parent.key} は黒なので赤の連続はもうなく、ループは終わります。`));
      } else {
        const inner = pLeft ? cur === p.right : cur === p.left;
        if (inner) {
          snap(14, V.L(
            `情況 2：叔叔是黑色，而且 z 是「內側」的孫子：從 g 往${pLeft ? '左' : '右'}到 p，從 p 卻往${pLeft ? '右' : '左'}到 z，拐了一個彎。先對 p = ${p.key} 做一次${pLeft ? '左' : '右'}旋，把這個彎拉直。`,
            `Case 2: the uncle is black, and z is an "inner" grandchild: from g we go ${pLeft ? 'left' : 'right'} to p, but from p we go ${pLeft ? 'right' : 'left'} to z, so the path bends. First do a ${pLeft ? 'left' : 'right'} rotation on p = ${p.key} to straighten the bend.`,
            `ケース 2：おじが黒で、z が「内側」の孫の場合です。g から p へは${pLeft ? '左' : '右'}に、p から z へは${pLeft ? '右' : '左'}に進むので、道が折れ曲がっています。まず p = ${p.key} を${pLeft ? '左' : '右'}回転して、この曲がりをまっすぐにします。`));
          if (pLeft) rotateLeft(T, p); else rotateRight(T, p);
          rotations++;
          cur = p;
          roles = roleMap(cur);
          edges = { [cur.key]: 'path', [cur.parent.key]: 'path' };
          snap(16, V.L(
            `彎拉直了。z 改成指向原本的父親 ${cur.key}，它和新的父親 ${cur.parent.key}、祖父 ${g.key} 排成一直線。紅紅相連還在，但已經變成情況 3 的樣子了。`,
            `The bend is straightened. z now points to the old parent, ${cur.key}, which lines up with its new parent ${cur.parent.key} and grandparent ${g.key}. The red-red link is still there, but it now has the shape of case 3.`,
            `曲がりがまっすぐになりました。z は元の親 ${cur.key} を指すように変わり、新しい親 ${cur.parent.key}、祖父 ${g.key} と一直線に並びました。赤の連続はまだ残っていますが、ケース 3 の形になりました。`));
        }
        const q = cur.parent;
        snap(18, V.L(
          `情況 3：叔叔是黑色，而且 z = ${cur.key}、p = ${q.key}、g = ${g.key} 排成一直線。把 p 塗黑、g 塗紅，再對 g 做一次${pLeft ? '右' : '左'}旋，讓 p 升上去，當這一小段的新頂點。`,
          `Case 3: the uncle is black, and z = ${cur.key}, p = ${q.key} and g = ${g.key} form a straight line. Paint p black and g red, then do a ${pLeft ? 'right' : 'left'} rotation on g so that p moves up to become the new top of this little section.`,
          `ケース 3：おじが黒で、z = ${cur.key}、p = ${q.key}、g = ${g.key} が一直線に並んでいる場合です。p を黒に、g を赤に塗ってから g を${pLeft ? '右' : '左'}回転し、p を持ち上げてこの小さな部分の新しい頂点にします。`));
        q.red = false;
        g.red = true;
        if (pLeft) rotateRight(T, g); else rotateLeft(T, g);
        rotations++;
        roles = { [cur.key]: 'z', [q.key]: 'p', [g.key]: 'g' };
        edges = { [cur.key]: 'path', [g.key]: 'path' };
        snap(20, V.L(
          `旋轉完成。黑色的 ${q.key} 站上了原本 g 的位置，紅色的 ${cur.key} 和 ${g.key} 分站在它的兩邊。紅紅相連消失了，而且穿過這一小段的每一條路，黑色節點數都和原來一樣。p 現在是黑色，迴圈自然結束。`,
          `Rotation done. The black ${q.key} now stands where g used to be, with the red ${cur.key} and ${g.key} on either side. The red-red link is gone, and every path through this little section has the same number of black nodes as before. p is black now, so the loop ends on its own.`,
          `回転が終わりました。黒い ${q.key} が g の元の位置に立ち、赤い ${cur.key} と ${g.key} がその両側に分かれました。赤の連続は消え、この小さな部分を通るどの道も黒いノードの数は前と同じです。p が黒になったので、ループは自然に終わります。`));
      }
    }
    roles = {};
    edges = {};
    if (T.root.red) {
      T.root.red = false;
      snap(21, V.L(
        `最後一步：把根節點 ${T.root.key} 塗成黑色。根從紅變黑，等於每一條路都多了一個黑色節點，大家一起加一，依然一樣多。`,
        `Last step: paint the root ${T.root.key} black. Turning the root from red to black adds one black node to every path at once, so they all go up by one and stay equal.`,
        `最後のステップ：根 ${T.root.key} を黒に塗ります。根を赤から黒にすると、どの道にも黒いノードが 1 つずつ増えるので、みんな一緒に 1 増えて、やはり同じ数のままです。`));
    } else if (!opts.quiet) {
      snap(21, V.L(
        `最後一步：根節點 ${T.root.key} 本來就是黑色，不用動。`,
        `Last step: the root ${T.root.key} is already black, so there's nothing to do.`,
        `最後のステップ：根 ${T.root.key} はもともと黒なので、何もしなくて大丈夫です。`));
    }
    if (!opts.quiet) {
      const work = [], workEn = [], workJa = [];
      if (recolors) {
        work.push(`${recolors} 次情況 1 的重新上色`);
        workEn.push(`${enCount(recolors, 'recoloring')} (case 1)`);
        workJa.push(`ケース 1 の塗り替え ${recolors} 回`);
      }
      if (rotations) {
        work.push(`${rotations} 次旋轉`);
        workEn.push(enCount(rotations, 'rotation'));
        workJa.push(`回転 ${rotations} 回`);
      }
      snap(0, V.L(
        `插入完成，五條規則全部成立。現在有 ${sizeOf(T.root)} 個節點，高度是 ${heightOf(T.root)}，每一條從根往下走到底的路都剛好經過 ${blackCount(T.root)} 個黑色節點。這次修補${work.length ? `一共用了 ${work.join('和 ')}` : '什麼都不用做'}。`,
        `Insertion complete, and all five rules hold. There are now ${sizeOf(T.root)} nodes, the height is ${heightOf(T.root)}, and every path from the root down to the bottom passes through exactly ${blackCount(T.root)} black nodes. ${workEn.length ? `This repair took ${workEn.join(' and ')} in all.` : 'This time no repair was needed at all.'}`,
        `挿入が終わり、5 つのルールがすべて成り立っています。今のノード数は ${sizeOf(T.root)}、高さは ${heightOf(T.root)} で、根から一番下まで下りるどの道もちょうど ${blackCount(T.root)} 個の黒いノードを通ります。${workJa.length ? `今回の修復は${workJa.join('と')}でした` : '今回の修復では何もする必要がありませんでした'}。`));
    }
    return { frames: F, root: T.root, rotations, recolors };
  }

  /** 從空樹開始，依序插入 keys，把每一次插入的 frames 接起來。 */
  function sequenceFrames(keys) {
    let root = null, rotations = 0;
    const F = [{ tree: null, line: 1, msg: V.L(
      `從一棵空的紅黑樹開始，依序插入 ${keys.join('、')}。如果是一般的二元搜尋樹，排好的資料會長成一條鏈；看看紅黑樹怎麼一路調整，讓自己保持矮矮的。`,
      `Start from an empty red-black tree and insert ${keys.join(', ')} in order. In an ordinary binary search tree, sorted data would grow into a chain; watch how the red-black tree keeps adjusting itself to stay short.`,
      `空の赤黒木から始めて、${keys.join('、')} を順に挿入します。ふつうの二分探索木なら、ソート済みのデータは鎖になってしまいます。赤黒木がどうやって調整を続けて低い形を保つのか、見てみましょう。`) }];
    keys.forEach((k, i) => {
      const r = insertFrames(root, k, { quiet: true, prefix: V.L(`第 ${i + 1} 個數字 ${k}：`, `Number ${i + 1}, ${k}: `, `${i + 1} 個目の数 ${k}：`) });
      root = r.root;
      rotations += r.rotations;
      F.push(...r.frames);
    });
    F.push({
      tree: view(root, {}, true), line: 0,
      msg: V.L(
        `${keys.length} 個數字都插入完成了。這棵紅黑樹的高度是 ${heightOf(root)}，而一般的二元搜尋樹依同樣的順序插入，高度會是 ${keys.length - 1}。一路上總共只用了 ${rotations} 次旋轉。`,
        `All ${keys.length} numbers are in. This red-black tree has height ${heightOf(root)}, while an ordinary binary search tree built in the same order would have height ${keys.length - 1}. Along the way it needed only ${enCount(rotations, 'rotation')} in total.`,
        `${keys.length} 個の数をすべて挿入しました。この赤黒木の高さは ${heightOf(root)} ですが、ふつうの二分探索木に同じ順番で挿入すると高さは ${keys.length - 1} になります。途中で使った回転は全部でたったの ${rotations} 回です。`),
    });
    return F;
  }

  function buildRB(keys) {
    return keys.reduce((r, k) => insertFrames(r, k, { quiet: true }).root, null);
  }
  const INSERT_START = [40, 20, 60, 10, 30, 50, 70, 25, 35];
  const INSERT_DEMO = 27;

  function setupInsert(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { binary: true, label: V.L('一棵紅黑樹', 'A red-black tree', '赤黒木'), empty: V.L('（樹是空的）', '(The tree is empty)', '（木は空です）') }), [
      ['red', V.L('紅色節點', 'Red node', '赤いノード')], ['black', V.L('黑色節點', 'Black node', '黒いノード')],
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
        return say(V.L(
          `樹上已經有 ${sizeOf(root)} 個節點了。為了讓畫面看得清楚，按「清空」或「換一棵隨機的紅黑樹」再繼續吧。`,
          `The tree already has ${sizeOf(root)} nodes. To keep the picture easy to read, press "Clear" or "New random red-black tree" before going on.`,
          `木にはもう ${sizeOf(root)} 個のノードがあります。図を見やすく保つために、「空にする」か「ランダムな赤黒木に取り替える」を押してから続けましょう。`));
      }
      const r = insertFrames(root, k);
      root = r.root;
      player.load(r.frames);
    };
    player.extra.append(
      V.field(V.L('數字', 'Number', '数'), input),
      V.button(V.L('插入', 'Insert', '挿入'), () => {
        const k = Number(input.value);
        if (!Number.isInteger(k) || k < 1 || k > 99) return say(V.L(
          '請先在「數字」格子裡輸入一個 1～99 的整數，再按「插入」。',
          'First type a whole number from 1 to 99 in the "Number" box, then press "Insert".',
          'まず「数」の欄に 1〜99 の整数を入力してから、「挿入」を押してください。'));
        insert(k);
      }),
      V.button(V.L('隨機插入一個數字', 'Insert a random number', 'ランダムな数を挿入'), () => {
        if (sizeOf(root) >= maxNodes) return insert(root ? root.key : 1);
        let k;
        do { k = V.rand(1, 99); } while (findKey(root, k));
        input.value = String(k);
        insert(k);
      }),
      V.button(V.L('從空樹依序插入 1～10', 'Insert 1–10 into an empty tree', '空の木に 1〜10 を順に挿入'), () => {
        const keys = V.span(1, V.narrow() ? 8 : 10);
        root = buildRB(keys);
        player.load(sequenceFrames(keys));
      }),
      V.button(V.L('換一棵隨機的紅黑樹', 'New random red-black tree', 'ランダムな赤黒木に取り替える'), () => {
        const set = new Set();
        while (set.size < (V.narrow() ? 6 : 8)) set.add(V.rand(1, 99));
        root = buildRB([...set]);
        say(V.L(
          `換了一棵新的紅黑樹：${sizeOf(root)} 個節點，高度 ${heightOf(root)}。輸入一個數字按「插入」，或是按「隨機插入一個數字」，看看它怎麼修補。`,
          `Here's a new red-black tree: ${sizeOf(root)} nodes, height ${heightOf(root)}. Type a number and press "Insert", or press "Insert a random number", to see how it repairs itself.`,
          `新しい赤黒木に取り替えました。ノードは ${sizeOf(root)} 個、高さは ${heightOf(root)} です。数を入力して「挿入」を押すか、「ランダムな数を挿入」を押して、どう修復するか見てみましょう。`));
      }),
      V.button(V.L('清空', 'Clear', '空にする'), () => {
        root = null;
        say(V.L(
          '樹清空了。試著一個一個插入數字，看看紅黑樹從零開始長大的樣子。',
          'The tree is empty now. Try inserting numbers one at a time and watch a red-black tree grow from scratch.',
          '木を空にしました。数を 1 つずつ挿入して、赤黒木がゼロから育っていく様子を見てみましょう。'));
      }),
    );
    const intro = {
      tree: view(root, {}, true), line: 0,
      msg: V.L(
        `這是一棵有 ${sizeOf(root)} 個節點的紅黑樹，每一條從根往下走到底的路，都剛好經過 ${blackCount(root)} 個黑色節點。先一起看插入 ${INSERT_DEMO} 會發生什麼事：它會先遇到情況 1，問題往上搬，再遇到情況 2 和 3。`,
        `This is a red-black tree with ${sizeOf(root)} nodes, and every path from the root down to the bottom passes through exactly ${blackCount(root)} black nodes. Let's first watch what happens when we insert ${INSERT_DEMO}: it runs into case 1, the problem moves up, and then it meets cases 2 and 3.`,
        `これはノードが ${sizeOf(root)} 個の赤黒木で、根から一番下まで下りるどの道もちょうど ${blackCount(root)} 個の黒いノードを通ります。まず ${INSERT_DEMO} を挿入すると何が起こるか一緒に見てみましょう。最初にケース 1 に出会って問題が上へ移り、続いてケース 2 と 3 に出会います。`),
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
