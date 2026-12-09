/*
 * 第 17 章：擴充資料結構（Augmenting Data Structures）的互動圖解
 *
 *   ch17-os-select        順序統計樹：每個節點多記子樹大小 s，一步一步看 Select（第 k 小）、Rank（排第幾）與插入時 s 怎麼更新
 *   ch17-interval-search  區間樹：每個節點多記子樹裡最晚的結束時間 max，看重疊搜尋怎麼決定往左或往右，下方附一條時間軸
 *
 * 產生 frames 的函式都不碰 DOM，也不修改傳進來的樹；每個 frame 都存一份畫面用的完整快照。
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 1. 順序統計樹                                                        */
  /* 程式碼行號：1～2 size、3 select、5 r = 左子樹大小 + 1、7 剛好是它、     */
  /*   9 往左、11 往右（k − r）；13 rank、14 r 從 0 開始、17 往左不用加、    */
  /*   19 往右要加、22 找到了、23 不在樹裡                                   */
  /* ------------------------------------------------------------------ */
  const sizeOf = (n) => (n ? n.size : 0);
  function osBuild(sorted) {
    const rec = (lo, hi, parent) => {
      if (lo > hi) return null;
      const m = (lo + hi) >> 1;
      const n = { key: sorted[m], left: null, right: null, parent, size: hi - lo + 1 };
      n.left = rec(lo, m - 1, n);
      n.right = rec(m + 1, hi, n);
      return n;
    };
    return rec(0, sorted.length - 1, null);
  }
  function osClone(n, parent = null) {
    if (!n) return null;
    const c = { key: n.key, left: null, right: null, parent, size: n.size };
    c.left = osClone(n.left, c);
    c.right = osClone(n.right, c);
    return c;
  }
  const keysOf = (n, out = []) => {
    if (n) { keysOf(n.left, out); out.push(n.key); keysOf(n.right, out); }
    return out;
  };
  const osHeight = (n) => (n ? 1 + Math.max(osHeight(n.left), osHeight(n.right)) : -1);
  /** 畫面用的樹：每個節點下方的小字是 s（子樹大小）。 */
  function osView(n, st = {}) {
    if (!n) return null;
    const pick = (m) => (m && m[n.key] != null ? m[n.key] : '');
    return {
      label: String(n.key),
      cls: pick(st.node),
      sub: `s=${n.size}`,
      edgeCls: pick(st.edge),
      children: [osView(n.left, st), osView(n.right, st)],
    };
  }

  function selectFrames(root, k) {
    const F = [];
    const st = { node: {}, edge: {} };
    const n = sizeOf(root);
    const snap = (line, msg) => F.push({ tree: osView(root, st), line, msg });
    const mark = (t, cls) => keysOf(t).forEach((key) => { st.node[key] = cls; });
    if (!root) {
      F.push({ tree: null, line: 3, msg: '樹是空的，沒有第幾小可以找。先換一棵樹吧。' });
      return F;
    }
    if (!Number.isInteger(k) || k < 1 || k > n) {
      snap(3, `這棵樹只有 ${n} 個數字，所以「第 ${k} 小」不存在。請輸入 1 到 ${n} 之間的整數。`);
      return F;
    }
    snap(3, `要找整棵樹裡第 ${k} 小的數字（從 1 開始數）。每個節點下方的 s 是「以它為根的子樹有幾個節點」。不需要一個一個數，只要每到一個節點，看看左子樹有多大，就知道答案在哪一邊。`);
    let x = root, kk = k, depth = 0;
    while (x) {
      const L = sizeOf(x.left), r = L + 1;
      st.node[x.key] = 'compare';
      snap(5, `來到 ${x.key}。它的左子樹有 ${L} 個節點，所以在以 ${x.key} 為根的這 ${x.size} 個數字裡，${x.key} 排第 r = ${L} + 1 = ${r} 小。我們要找的，是這一群裡的第 ${kk} 小。`);
      if (kk === r) {
        st.node[x.key] = 'found';
        snap(7, `${kk} 剛好等於 r，答案就是 ${x.key}！整棵樹裡第 ${k} 小的數字是 ${x.key}。我們只從根往下走了 ${depth} 層，比較的次數和樹高有關，和 k 的大小無關。`);
        break;
      }
      if (kk < r) {
        mark(x.right, 'dim');
        st.node[x.key] = 'dim';
        st.edge[x.left.key] = 'path';
        snap(9, `${kk} < ${r}：答案比 ${x.key} 小，一定在左子樹裡，而且在左子樹裡也是第 ${kk} 小。${x.key} 和它右邊的 ${x.size - r} 個數字都可以不用看了。`);
        x = x.left;
      } else {
        mark(x.left, 'dim');
        st.node[x.key] = 'dim';
        st.edge[x.right.key] = 'path';
        snap(11, `${kk} > ${r}：答案在右子樹。左子樹的 ${L} 個數字加上 ${x.key} 自己，一共 ${r} 個都比答案小，所以到了右子樹，要找的是第 ${kk} − ${r} = ${kk - r} 小。`);
        kk -= r;
        x = x.right;
      }
      depth++;
    }
    return F;
  }

  function rankFrames(root, key) {
    const F = [];
    const st = { node: {}, edge: {} };
    const snap = (line, msg) => F.push({ tree: osView(root, st), line, msg });
    const mark = (t, cls) => keysOf(t).forEach((k) => { st.node[k] = cls; });
    if (!root) {
      F.push({ tree: null, line: 23, msg: '樹是空的，沒有任何數字可以查名次，回傳 None。' });
      return F;
    }
    snap(14, `要算出 ${key} 在整棵樹裡排第幾小。做法是從根往下找 ${key}，一路數「有幾個數字比 ${key} 小」，用 r 記下來，一開始 r = 0。淡藍色是已經算進 r 的數字，灰色是確定比 ${key} 大、不用數的數字。`);
    let x = root, r = 0;
    while (x) {
      st.node[x.key] = 'compare';
      if (key < x.key) {
        snap(17, `${key} 比 ${x.key} 小，往左走。${x.key} 和它的右子樹（${sizeOf(x.right)} 個）都比 ${key} 大，一個都不用算，r 還是 ${r}。`);
        st.node[x.key] = 'dim';
        mark(x.right, 'dim');
        if (x.left) st.edge[x.left.key] = 'path';
        x = x.left;
      } else if (key > x.key) {
        const add = sizeOf(x.left) + 1;
        r += add;
        st.node[x.key] = 'visited';
        mark(x.left, 'visited');
        snap(19, `${key} 比 ${x.key} 大，往右走。${x.key} 自己和它的左子樹都比 ${key} 小。左子樹有幾個數字，看左孩子下方的 s 就知道，不必一個一個數${x.left ? `（${sizeOf(x.left)} 個）` : '（這裡是空的，0 個）'}，所以一共 ${add} 個，r 加上 ${add}，變成 ${r}。`);
        if (x.right) st.edge[x.right.key] = 'path';
        x = x.right;
      } else {
        const L = sizeOf(x.left);
        mark(x.left, 'visited');
        st.node[x.key] = 'found';
        const all = keysOf(root);
        snap(22, `找到 ${key} 了。它的左子樹還有 ${L} 個數字比它小，再算上它自己，${key} 排第 ${r} + ${L} + 1 = ${r + L + 1} 小。淡藍色的 ${r + L} 個節點，就是所有比 ${key} 小的數字。對照中序走訪 ${all.join('、')}，${key} 確實是第 ${all.indexOf(key) + 1} 個。只走了一條從根往下的路，所以是 O(h)。`);
        return F;
      }
    }
    snap(23, `走到空的地方了，${key} 不在樹裡，回傳 None。有趣的是，這時候的 r = ${r} 剛好就是「樹裡比 ${key} 小的數字有幾個」，就算 ${key} 不在樹裡，這個數字也很有用。`);
    return F;
  }

  function osInsertFrames(root0, key) {
    const root = osClone(root0);
    const F = [];
    const st = { node: {}, edge: {} };
    const snap = (line, msg, r = root) => F.push({ tree: osView(r, st), line, msg });
    if (keysOf(root).includes(key)) {
      snap(0, `${key} 已經在樹裡了。為了讓畫面清楚，這個圖解不放重複的數字，換一個試試看吧。`);
      return { frames: F, root: root0 };
    }
    const z = { key, left: null, right: null, parent: null, size: 1 };
    if (!root) {
      st.node[key] = 'key';
      snap(0, `樹是空的，${key} 直接成為根節點，它的子樹只有自己，s = 1。`, z);
      return { frames: F, root: z };
    }
    snap(0, `要插入 ${key}，同時把 s 維護好。關鍵的觀察是：新節點會成為「沿路每一個節點」的子孫，所以沿路每個節點的 s 都要加一，其他節點完全不受影響。`);
    let x = root, y = null;
    while (x) {
      x.size += 1;
      st.node[x.key] = 'compare';
      const left = key < x.key, next = left ? x.left : x.right;
      snap(0, `${key} 比 ${x.key} ${left ? '小，往左' : '大，往右'}。${key} 會住進 ${x.key} 的子樹，所以 ${x.key} 的 s 從 ${x.size - 1} 變成 ${x.size}。`);
      st.node[x.key] = 'visited';
      if (next) st.edge[next.key] = 'path';
      y = x;
      x = next;
    }
    z.parent = y;
    if (key < y.key) y.left = z; else y.right = z;
    st.node[key] = 'key';
    st.edge[key] = 'path';
    snap(0, `把 ${key} 掛成 ${y.key} 的${key < y.key ? '左' : '右'}孩子，它的 s = 1。插入多花的力氣，只是沿路每個節點各加一，總共還是 O(h)。如果這是一棵紅黑樹，修補時的每次旋轉，也只需要重新計算兩個節點的 s。`);
    return { frames: F, root };
  }

  const OS_START = [8, 15, 21, 27, 33, 40, 46, 52, 59, 64, 71, 78];

  function setupSelect(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { binary: true, label: '一棵每個節點都記著子樹大小的順序統計樹', empty: '（樹是空的）' }), [
      ['compare', '正在看的節點'], ['found', '答案'], ['visited', '已經算進來（比答案小）'], ['dim', '確定不用看的部分'], ['key', '新插入的節點'],
    ]);
    const maxNodes = V.narrow() ? 11 : 15;
    let root = osBuild(V.narrow() ? OS_START.slice(0, 9) : OS_START);
    const input = V.el('input');
    input.type = 'number';
    input.min = '1';
    input.max = '99';
    input.value = '5';
    const read = () => {
      const v = Number(input.value);
      return Number.isInteger(v) ? v : null;
    };
    const say = (msg) => player.load([{ tree: osView(root), line: 0, msg }]);
    player.extra.append(
      V.field('k 或數字', input),
      V.button('找第 k 小（Select）', () => {
        const k = read();
        if (k == null) return say('請先在格子裡輸入一個整數 k，再按「找第 k 小」。');
        player.load(selectFrames(root, k));
      }),
      V.button('查名次（Rank）', () => {
        const k = read();
        if (k == null) return say('請先在格子裡輸入樹上的某個數字，再按「查名次」。');
        player.load(rankFrames(root, k));
      }),
      V.button('插入這個數字', () => {
        const k = read();
        if (k == null || k < 1 || k > 99) return say('請先在格子裡輸入一個 1～99 的整數，再按「插入這個數字」。');
        if (!keysOf(root).includes(k) && sizeOf(root) >= maxNodes) return say(`樹上已經有 ${sizeOf(root)} 個節點了，為了讓畫面看得清楚，請按「換一棵樹」再繼續。`);
        const r = osInsertFrames(root, k);
        root = r.root;
        player.load(r.frames);
      }),
      V.button('換一棵樹', () => {
        const set = new Set();
        while (set.size < (V.narrow() ? 7 : V.rand(9, 12))) set.add(V.rand(1, 99));
        root = osBuild([...set].sort((a, b) => a - b));
        say(`換了一棵 ${sizeOf(root)} 個節點的樹。試著輸入 1 到 ${sizeOf(root)} 之間的 k 找第 k 小，或輸入樹上的數字查它的名次。`);
      }),
    );
    const intro = {
      tree: osView(root), line: 0,
      msg: '這是一棵二元搜尋樹，每個節點下方多記了一個 s：以它為根的子樹有幾個節點。有了 s，就能很快回答「第 k 小是誰」和「某個數字排第幾」。先一起看怎麼找第 5 小。',
    };
    player.load([intro, ...selectFrames(root, 5)]);
  }

  function selectSelftest() {
    const root = osBuild(OS_START);
    const lists = [];
    OS_START.forEach((key, i) => {
      const s = selectFrames(root, i + 1);
      if (!/答案就是/.test(s[s.length - 1].msg) || s[s.length - 1].msg.indexOf(` ${key}！`) < 0) throw new Error(`第 ${i + 1} 小應該是 ${key}`);
      const r = rankFrames(root, key);
      if (r[r.length - 1].msg.indexOf(`= ${i + 1} 小`) < 0 || r[r.length - 1].line !== 22) throw new Error(`${key} 的名次應該是 ${i + 1}`);
      lists.push(s, r);
    });
    lists.push(selectFrames(root, 0), selectFrames(root, 99), selectFrames(null, 1), rankFrames(root, 50), rankFrames(null, 3));
    // 不在樹裡的數字：最後的 r 要剛好等於「比它小的數字有幾個」
    [1, 9, 50, 60, 99].forEach((key) => {
      const r = rankFrames(root, key), last = r[r.length - 1];
      const less = OS_START.filter((k) => k < key).length;
      if (last.line !== 23 || last.msg.indexOf(`r = ${less} 剛好`) < 0) throw new Error(`${key} 前面應該有 ${less} 個數字`);
      lists.push(r);
    });
    // 插入之後，每個節點的 s 都要正確
    let t = null;
    const check = (n) => {
      if (!n) return 0;
      const s = check(n.left) + check(n.right) + 1;
      if (s !== n.size) throw new Error(`${n.key} 的 s 應該是 ${s}`);
      if ((n.left && n.left.parent !== n) || (n.right && n.right.parent !== n)) throw new Error('parent 指標不對');
      return s;
    };
    [50, 20, 80, 10, 30, 60, 90, 25, 27, 26, 30].forEach((k) => {
      const r = osInsertFrames(t, k);
      lists.push(r.frames);
      t = r.root;
      check(t);
    });
    keysOf(t).forEach((key, i) => {
      const s = selectFrames(t, i + 1);
      if (s[s.length - 1].msg.indexOf(` ${key}！`) < 0) throw new Error('插入之後 Select 不正確');
    });
    return lists;
  }

  /* ------------------------------------------------------------------ */
  /* 2. 區間樹的重疊搜尋                                                  */
  /* 程式碼行號：1～2 overlaps、3 interval_overlap、4 x = root、            */
  /*   7 左邊可能有，往左、9 否則往右、10 return x（找到了或 None）          */
  /* ------------------------------------------------------------------ */
  const ivId = (n) => `${n.lo},${n.hi}`;
  const overlaps = (n, q) => n.lo <= q[1] && q[0] <= n.hi;
  function itBuild(list) {
    const sorted = list.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const rec = (lo, hi) => {
      if (lo > hi) return null;
      const m = (lo + hi) >> 1;
      const n = { lo: sorted[m][0], hi: sorted[m][1], left: rec(lo, m - 1), right: rec(m + 1, hi) };
      n.max = Math.max(n.hi, n.left ? n.left.max : -Infinity, n.right ? n.right.max : -Infinity);
      return n;
    };
    return rec(0, sorted.length - 1);
  }
  const itNodes = (n, out = []) => {
    if (n) { itNodes(n.left, out); out.push(n); itNodes(n.right, out); }
    return out;
  };
  function itView(n, st) {
    if (!n) return null;
    const id = ivId(n);
    return {
      label: `[${n.lo},${n.hi}]`,
      cls: st.node[id] || '',
      sub: `max ${n.max}`,
      edgeCls: st.edge[id] || '',
      children: [itView(n.left, st), itView(n.right, st)],
    };
  }

  function intervalFrames(root, q) {
    const F = [];
    const st = { node: {}, edge: {} };
    const all = itNodes(root);
    const snap = (line, msg) => F.push({
      tree: itView(root, st),
      bars: all.map((n) => ({ lo: n.lo, hi: n.hi, state: st.node[ivId(n)] || '' })),
      query: q.slice(),
      line, msg,
    });
    const dimAll = (t) => itNodes(t).forEach((n) => { st.node[ivId(n)] = 'dim'; });
    const name = (n) => `[${n.lo}, ${n.hi}]`;
    const qs = `[${q[0]}, ${q[1]}]`;
    if (!root) {
      F.push({ tree: null, bars: [], query: q.slice(), line: 10, msg: '樹是空的，不可能有區間和查詢重疊，回傳 None。' });
      return F;
    }
    snap(4, `查詢區間 q = ${qs}，想找樹裡任何一個和它重疊的區間。每個節點是一個區間，依照左端點排成二元搜尋樹；節點下方的 max，是這棵子樹裡所有區間「最晚的結束時間」。下方的時間軸畫出了每個區間，藍色的帶子就是 q。`);
    let x = root, checked = 0;
    while (x) {
      checked++;
      st.node[ivId(x)] = 'compare';
      if (overlaps(x, q)) {
        st.node[ivId(x)] = 'found';
        snap(10, `${name(x)} 和 q 重疊：它在 ${q[1]} 之前（含）開始（${x.lo} ≤ ${q[1]}），又在 ${q[0]} 之後（含）才結束（${q[0]} ≤ ${x.hi}）。找到了！我們只檢查了 ${checked} 個區間，這和樹高成正比，也就是 O(log n)。`);
        return F;
      }
      const why = x.hi < q[0] ? `它在 ${x.hi} 就結束了，比 q 的起點 ${q[0]} 還早` : `它從 ${x.lo} 才開始，比 q 的終點 ${q[1]} 還晚`;
      if (x.left && x.left.max >= q[0]) {
        snap(7, `${name(x)} 和 q 不重疊：${why}。左子樹的 max 是 ${x.left.max}，不小於 q 的起點 ${q[0]}：左邊有某個區間一直延續到 ${x.left.max}，所以左邊有機會重疊，往左走。而且就算左邊最後找不到，右邊也一定找不到，所以右邊可以放心不看。`);
        st.node[ivId(x)] = 'dim';
        dimAll(x.right);
        st.edge[ivId(x.left)] = 'path';
        x = x.left;
      } else {
        snap(9, `${name(x)} 和 q 不重疊：${why}。` + (x.left
          ? `左子樹的 max 只有 ${x.left.max}，比 q 的起點 ${q[0]} 還早：左邊每一個區間都在 q 開始之前就結束了，不可能重疊。`
          : '左子樹是空的。') + (x.right ? '所以往右走。' : '右邊也是空的。'));
        st.node[ivId(x)] = 'dim';
        dimAll(x.left);
        if (x.right) st.edge[ivId(x.right)] = 'path';
        x = x.right;
      }
    }
    snap(10, `走到空的地方了，回傳 None：樹裡沒有任何區間和 q = ${qs} 重疊。我們只檢查了 ${checked} 個區間就能確定，因為每一次被跳過的那一邊，都保證不會有答案。`);
    return F;
  }

  /** 時間軸：每個區間一列，藍色的帶子是查詢區間 q。顏色用 CSS 變數，深色模式也看得清楚。 */
  function timelineRenderer(stage) {
    const W = 560, ROW = 19, TOP = 28;
    const svg = V.svg('svg', { role: 'img', 'aria-label': '數線上的所有區間，以及查詢區間 q' });
    stage.replaceChildren(svg);
    const COLOR = {
      compare: 'var(--c-compare, #e9c46a)',
      found: 'var(--c-sorted, #9cc5b3)',
      dim: 'var(--muted, #888)',
      visited: 'var(--muted, #888)',
    };
    return (f) => {
      const bars = f.bars || [];
      const q = f.query;
      const maxT = Math.max(30, ...bars.map((b) => b.hi), q ? q[1] : 0);
      const X = (t) => 24 + (t * (W - 48)) / maxT;
      const H = TOP + bars.length * ROW + 36;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      if (q) {
        const w = Math.max(3, X(q[1]) - X(q[0]));
        V.svg('rect', { x: X(q[0]), y: 4, width: w, height: H - 34, rx: 4, style: 'fill: var(--c-key, #6c9bd2); opacity: 0.16' }, svg);
        V.svg('rect', { x: X(q[0]), y: 6, width: w, height: 12, rx: 4, style: 'fill: var(--c-key, #6c9bd2)' }, svg);
        const t = V.svg('text', { x: X(q[1]) + 6, y: 16, 'font-size': 12, style: 'fill: currentColor' }, svg);
        t.textContent = `q = [${q[0]}, ${q[1]}]`;
      }
      bars.forEach((b, i) => {
        const y = TOP + i * ROW;
        const fill = COLOR[b.state] || 'var(--muted, #888)';
        const opacity = b.state === 'dim' ? 0.18 : b.state === 'visited' ? 0.5 : b.state ? 1 : 0.42;
        V.svg('rect', { x: X(b.lo), y, width: Math.max(4, X(b.hi) - X(b.lo)), height: 12, rx: 4, style: `fill: ${fill}; opacity: ${opacity}` }, svg);
        const right = X(b.hi) + 52 < W;
        const t = V.svg('text', {
          x: right ? X(b.hi) + 6 : X(b.lo) - 6, y: y + 10, 'font-size': 11, 'text-anchor': right ? 'start' : 'end',
          style: `fill: currentColor; opacity: ${b.state === 'dim' ? 0.35 : 0.85}`,
        }, svg);
        t.textContent = `[${b.lo}, ${b.hi}]`;
      });
      const ay = TOP + bars.length * ROW + 8;
      V.svg('line', { x1: X(0), y1: ay, x2: X(maxT), y2: ay, style: 'stroke: currentColor; opacity: 0.45' }, svg);
      for (let t = 0; t <= maxT; t += 5) {
        V.svg('line', { x1: X(t), y1: ay - 3, x2: X(t), y2: ay + 3, style: 'stroke: currentColor; opacity: 0.45' }, svg);
        const label = V.svg('text', { x: X(t), y: ay + 17, 'font-size': 11, 'text-anchor': 'middle', style: 'fill: currentColor; opacity: 0.7' }, svg);
        label.textContent = String(t);
      }
    };
  }

  const IV_START = [[1, 4], [3, 9], [6, 7], [9, 12], [11, 14], [13, 22], [16, 18], [20, 21], [24, 28], [26, 30]];
  const IV_START_NARROW = [[1, 4], [3, 9], [9, 12], [11, 14], [13, 22], [20, 21], [24, 28]];

  function randomIntervals(n) {
    const los = V.shuffle(V.span(0, 26)).slice(0, n);
    return los.map((lo) => [lo, Math.min(30, lo + V.rand(0, 8))]);
  }

  function setupInterval(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [['compare', '正在檢查的區間'], ['found', '和 q 重疊'], ['dim', '確定不用看的部分'], ['key', '查詢區間 q']]);
    const drawTree = V.tree(top, { binary: true, gapY: 72, label: '一棵區間樹，每個節點下方記著子樹裡最晚的結束時間' });
    const drawLine = timelineRenderer(bottom);
    const player = new V.Player(fig, (f) => { drawTree(f); drawLine(f); });
    let list = V.narrow() ? IV_START_NARROW : IV_START;
    let root = itBuild(list);
    const lo = V.el('input'), hi = V.el('input');
    [lo, hi].forEach((inp) => { inp.type = 'number'; inp.min = '0'; inp.max = '30'; });
    lo.value = '15';
    hi.value = '16';
    const run = () => {
      const a = Number(lo.value), b = Number(hi.value);
      if (!Number.isInteger(a) || !Number.isInteger(b) || a < 0 || b > 30 || a > b) {
        player.load([{ tree: itView(root, { node: {}, edge: {} }), bars: itNodes(root).map((n) => ({ lo: n.lo, hi: n.hi, state: '' })), query: null, line: 0,
          msg: '請輸入 0～30 之間的兩個整數當作查詢區間 q，而且起點不能比終點大。' }]);
        return;
      }
      player.load(intervalFrames(root, [a, b]));
    };
    const missQuery = () => {
      // 找一段沒有任何區間覆蓋的時間；找不到就說一聲
      for (let tries = 0; tries < 200; tries++) {
        const a = V.rand(0, 30), b = Math.min(30, a + V.rand(0, 2));
        if (!itNodes(root).some((n) => overlaps(n, [a, b]))) return [a, b];
      }
      return null;
    };
    player.extra.append(
      V.field('q 的起點', lo),
      V.field('終點', hi),
      V.button('搜尋重疊', run),
      V.button('隨機查詢', () => {
        const a = V.rand(0, 28);
        lo.value = String(a);
        hi.value = String(Math.min(30, a + V.rand(0, 3)));
        run();
      }),
      V.button('找一個會落空的查詢', () => {
        const q = missQuery();
        if (!q) {
          player.load([{ tree: itView(root, { node: {}, edge: {} }), bars: itNodes(root).map((n) => ({ lo: n.lo, hi: n.hi, state: '' })), query: null, line: 0,
            msg: '這組區間把 0 到 30 幾乎都蓋滿了，找不到會落空的查詢。按「換一組區間」再試一次吧。' }]);
          return;
        }
        lo.value = String(q[0]);
        hi.value = String(q[1]);
        run();
      }),
      V.button('換一組區間', () => {
        list = randomIntervals(V.narrow() ? 7 : V.rand(8, 10));
        root = itBuild(list);
        run();
      }),
    );
    run();
  }

  function intervalSelftest() {
    const root = itBuild(IV_START);
    const lists = [intervalFrames(root, [15, 16]), intervalFrames(root, [23, 23]), intervalFrames(root, [10, 10]), intervalFrames(root, [0, 30]), intervalFrames(null, [1, 2])];
    const found = (F) => F[F.length - 1].bars.some((b) => b.state === 'found');
    if (!found(lists[0]) || found(lists[1])) throw new Error('示範的查詢結果不對');
    // 隨機測試：和「一個一個檢查」的暴力解比對有沒有找到
    let seed = 17;
    const rnd = (n) => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor((seed / 2147483648) * n); };
    for (let t = 0; t < 400; t++) {
      const n = 1 + rnd(12), los = new Set();
      while (los.size < n) los.add(rnd(27));
      const list = [...los].map((a) => [a, Math.min(30, a + rnd(9))]);
      const r = itBuild(list);
      const q0 = rnd(31), q = [q0, Math.min(30, q0 + rnd(4))];
      const F = intervalFrames(r, q);
      const want = list.some(([a, b]) => a <= q[1] && q[0] <= b);
      if (found(F) !== want) throw new Error(`區間樹搜尋的結果和暴力解不一樣：${JSON.stringify(list)} 查詢 ${q}`);
    }
    return lists;
  }

  V.register('ch17-os-select', setupSelect, selectSelftest);
  V.register('ch17-interval-search', setupInterval, intervalSelftest);
})();
