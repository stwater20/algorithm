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
  // 英文的單複數與序數：1 node、2 nodes；1st、2nd、3rd、4th
  const enCount = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
  const ordinal = (k) => {
    const a = Math.abs(k) % 100, b = a % 10;
    return `${k}${a >= 11 && a <= 13 ? 'th' : b === 1 ? 'st' : b === 2 ? 'nd' : b === 3 ? 'rd' : 'th'}`;
  };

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
      F.push({ tree: null, line: 3, msg: V.L(
        '樹是空的，沒有第幾小可以找。先換一棵樹吧。',
        'The tree is empty, so there is no k-th smallest to find. Try a new tree first.',
        '木が空なので、k 番目に小さい数は探せません。まず木を取り替えてみましょう。') });
      return F;
    }
    if (!Number.isInteger(k) || k < 1 || k > n) {
      snap(3, V.L(
        `這棵樹只有 ${n} 個數字，所以「第 ${k} 小」不存在。請輸入 1 到 ${n} 之間的整數。`,
        `This tree holds only ${enCount(n, 'number')}, so there is no "${ordinal(k)} smallest". Please enter a whole number from 1 to ${n}.`,
        `この木には ${n} 個の数しかないので、「${k} 番目に小さい数」はありません。1 から ${n} までの整数を入力してください。`));
      return F;
    }
    snap(3, V.L(
      `要找整棵樹裡第 ${k} 小的數字（從 1 開始數）。每個節點下方的 s 是「以它為根的子樹有幾個節點」。不需要一個一個數，只要每到一個節點，看看左子樹有多大，就知道答案在哪一邊。`,
      `We want the ${ordinal(k)} smallest number in the whole tree (counting from 1). The s under each node is "how many nodes are in the subtree rooted here." There's no need to count one by one: at each node, just look at how big the left subtree is, and you'll know which side the answer is on.`,
      `木全体で ${k} 番目に小さい数（1 から数えます）を探します。各ノードの下の s は「そのノードを根とする部分木にノードがいくつあるか」です。1 つずつ数える必要はありません。ノードに着くたびに左部分木の大きさを見れば、答えがどちら側にあるかわかります。`));
    let x = root, kk = k, depth = 0;
    while (x) {
      const L = sizeOf(x.left), r = L + 1;
      st.node[x.key] = 'compare';
      snap(5, V.L(
        `來到 ${x.key}。它的左子樹有 ${L} 個節點，所以在以 ${x.key} 為根的這 ${x.size} 個數字裡，${x.key} 排第 r = ${L} + 1 = ${r} 小。我們要找的，是這一群裡的第 ${kk} 小。`,
        `Now at ${x.key}. Its left subtree has ${enCount(L, 'node')}, so among the ${x.size} numbers in the subtree rooted at ${x.key}, ${x.key} ranks r = ${L} + 1 = ${r} from the smallest. What we're looking for is the ${ordinal(kk)} smallest in this group.`,
        `${x.key} に来ました。左部分木にはノードが ${L} 個あるので、${x.key} を根とするこの ${x.size} 個の数の中で、${x.key} は小さいほうから r = ${L} + 1 = ${r} 番目です。探しているのは、このグループの中で ${kk} 番目に小さい数です。`));
      if (kk === r) {
        st.node[x.key] = 'found';
        snap(7, V.L(
          `${kk} 剛好等於 r，答案就是 ${x.key}！整棵樹裡第 ${k} 小的數字是 ${x.key}。我們只從根往下走了 ${depth} 層，比較的次數和樹高有關，和 k 的大小無關。`,
          `${kk} equals r exactly, so the answer is ${x.key}! The ${ordinal(k)} smallest number in the whole tree is ${x.key}. We walked only ${enCount(depth, 'level')} down from the root; the number of steps depends on the height of the tree, not on how big k is.`,
          `${kk} は r とちょうど等しいので、答えは ${x.key} です！木全体で ${k} 番目に小さい数は ${x.key} です。根から ${depth} 段下りただけで、かかる手間は木の高さで決まり、k の大きさには関係しません。`));
        F[F.length - 1].answer = x.key; // 給 selftest 對答案用（不顯示）
        break;
      }
      if (kk < r) {
        mark(x.right, 'dim');
        st.node[x.key] = 'dim';
        st.edge[x.left.key] = 'path';
        snap(9, V.L(
          `${kk} < ${r}：答案比 ${x.key} 小，一定在左子樹裡，而且在左子樹裡也是第 ${kk} 小。${x.key} 和它右邊的 ${x.size - r} 個數字都可以不用看了。`,
          `${kk} < ${r}: the answer is smaller than ${x.key}, so it must be in the left subtree, where it is also the ${ordinal(kk)} smallest. We can stop looking at ${x.key} and the ${enCount(x.size - r, 'number')} to its right.`,
          `${kk} < ${r}：答えは ${x.key} より小さいので必ず左部分木にあり、左部分木の中でもやはり ${kk} 番目に小さい数です。${x.key} とその右側の ${x.size - r} 個の数は、もう見なくて大丈夫です。`));
        x = x.left;
      } else {
        mark(x.left, 'dim');
        st.node[x.key] = 'dim';
        st.edge[x.right.key] = 'path';
        snap(11, V.L(
          `${kk} > ${r}：答案在右子樹。左子樹的 ${L} 個數字加上 ${x.key} 自己，一共 ${r} 個都比答案小，所以到了右子樹，要找的是第 ${kk} − ${r} = ${kk - r} 小。`,
          `${kk} > ${r}: the answer is in the right subtree. The ${enCount(L, 'number')} in the left subtree plus ${x.key} itself, ${r} in all, are smaller than the answer, so in the right subtree we look for the ${ordinal(kk - r)} smallest (${kk} − ${r} = ${kk - r}).`,
          `${kk} > ${r}：答えは右部分木にあります。左部分木の ${L} 個の数と ${x.key} 自身、合わせて ${r} 個はどれも答えより小さいので、右部分木では ${kk} − ${r} = ${kk - r} 番目に小さい数を探します。`));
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
      F.push({ tree: null, line: 23, msg: V.L(
        '樹是空的，沒有任何數字可以查名次，回傳 None。',
        'The tree is empty, so there is no number to rank. Return None.',
        '木が空なので、順位を調べられる数はありません。None を返します。') });
      return F;
    }
    snap(14, V.L(
      `要算出 ${key} 在整棵樹裡排第幾小。做法是從根往下找 ${key}，一路數「有幾個數字比 ${key} 小」，用 r 記下來，一開始 r = 0。淡藍色是已經算進 r 的數字，灰色是確定比 ${key} 大、不用數的數字。`,
      `Let's work out where ${key} ranks in the whole tree, counting from the smallest. We walk down from the root looking for ${key}, counting along the way "how many numbers are smaller than ${key}" and keeping the tally in r, which starts at 0. Light blue marks numbers already counted in r; gray marks numbers we know are larger than ${key}, so we don't count them.`,
      `${key} が木全体で小さいほうから何番目かを求めます。根から ${key} を探して下りながら、「${key} より小さい数がいくつあるか」を数えて r に記録していきます。最初は r = 0 です。水色はもう r に数えた数、灰色は ${key} より大きいと確定して数えなくてよい数です。`));
    let x = root, r = 0;
    while (x) {
      st.node[x.key] = 'compare';
      if (key < x.key) {
        snap(17, V.L(
          `${key} 比 ${x.key} 小，往左走。${x.key} 和它的右子樹（${sizeOf(x.right)} 個）都比 ${key} 大，一個都不用算，r 還是 ${r}。`,
          `${key} is smaller than ${x.key}, so go left. ${x.key} and its right subtree (${sizeOf(x.right)} of them) are all larger than ${key}, so none of them count, and r stays at ${r}.`,
          `${key} は ${x.key} より小さいので左へ進みます。${x.key} とその右部分木（${sizeOf(x.right)} 個）はどれも ${key} より大きいので数えず、r は ${r} のままです。`));
        st.node[x.key] = 'dim';
        mark(x.right, 'dim');
        if (x.left) st.edge[x.left.key] = 'path';
        x = x.left;
      } else if (key > x.key) {
        const add = sizeOf(x.left) + 1;
        r += add;
        st.node[x.key] = 'visited';
        mark(x.left, 'visited');
        snap(19, V.L(
          `${key} 比 ${x.key} 大，往右走。${x.key} 自己和它的左子樹都比 ${key} 小。左子樹有幾個數字，看左孩子下方的 s 就知道，不必一個一個數${x.left ? `（${sizeOf(x.left)} 個）` : '（這裡是空的，0 個）'}，所以一共 ${add} 個，r 加上 ${add}，變成 ${r}。`,
          `${key} is larger than ${x.key}, so go right. ${x.key} itself and its left subtree are all smaller than ${key}. To know how many numbers the left subtree holds, just read the s under the left child; no need to count them one by one ${x.left ? `(${sizeOf(x.left)} of them)` : '(it is empty here, so 0)'}. That makes ${add} in all, so r goes up by ${add} to ${r}.`,
          `${key} は ${x.key} より大きいので右へ進みます。${x.key} 自身とその左部分木は、どれも ${key} より小さいです。左部分木にいくつ数があるかは、左の子の下の s を見ればわかり、1 つずつ数える必要はありません${x.left ? `（${sizeOf(x.left)} 個）` : '（ここは空なので 0 個）'}。合わせて ${add} 個なので、r に ${add} を足して ${r} になります。`));
        if (x.right) st.edge[x.right.key] = 'path';
        x = x.right;
      } else {
        const L = sizeOf(x.left);
        mark(x.left, 'visited');
        st.node[x.key] = 'found';
        const all = keysOf(root);
        snap(22, V.L(
          `找到 ${key} 了。它的左子樹還有 ${L} 個數字比它小，再算上它自己，${key} 排第 ${r} + ${L} + 1 = ${r + L + 1} 小。淡藍色的 ${r + L} 個節點，就是所有比 ${key} 小的數字。對照中序走訪 ${all.join('、')}，${key} 確實是第 ${all.indexOf(key) + 1} 個。只走了一條從根往下的路，所以是 O(h)。`,
          `Found ${key}. Its left subtree holds ${enCount(L, 'more number')} smaller than it, and counting ${key} itself, ${key} ranks ${r} + ${L} + 1 = ${r + L + 1} from the smallest. The ${r + L} light blue nodes are exactly the numbers smaller than ${key}. Compare with the inorder traversal ${all.join(', ')}: ${key} really is number ${all.indexOf(key) + 1}. We walked just one path down from the root, so this is O(h).`,
          `${key} が見つかりました。左部分木にはさらに ${key} より小さい数が ${L} 個あり、自分自身も数に入れると、${key} は小さいほうから ${r} + ${L} + 1 = ${r + L + 1} 番目です。水色の ${r + L} 個のノードが、${key} より小さい数のすべてです。通りがけ順 ${all.join('、')} と見比べると、${key} は確かに ${all.indexOf(key) + 1} 番目です。根から 1 本の道を下りただけなので O(h) です。`));
        F[F.length - 1].rank = r + L + 1; // 給 selftest 對答案用（不顯示）
        return F;
      }
    }
    snap(23, V.L(
      `走到空的地方了，${key} 不在樹裡，回傳 None。有趣的是，這時候的 r = ${r} 剛好就是「樹裡比 ${key} 小的數字有幾個」，就算 ${key} 不在樹裡，這個數字也很有用。`,
      `We've reached an empty spot, so ${key} isn't in the tree, and we return None. Interestingly, r = ${r} at this point is exactly "how many numbers in the tree are smaller than ${key}". Even when ${key} isn't in the tree, that number is handy to have.`,
      `空の場所に着いたので、${key} は木の中になく、None を返します。面白いことに、このときの r = ${r} はちょうど「木の中で ${key} より小さい数の個数」になっています。${key} が木になくても、この数はとても役に立ちます。`));
    F[F.length - 1].less = r; // 給 selftest 對答案用（不顯示）
    return F;
  }

  function osInsertFrames(root0, key) {
    const root = osClone(root0);
    const F = [];
    const st = { node: {}, edge: {} };
    const snap = (line, msg, r = root) => F.push({ tree: osView(r, st), line, msg });
    if (keysOf(root).includes(key)) {
      snap(0, V.L(
        `${key} 已經在樹裡了。為了讓畫面清楚，這個圖解不放重複的數字，換一個試試看吧。`,
        `${key} is already in the tree. To keep the picture clear, this demo doesn't store duplicates, so try another one.`,
        `${key} はもう木の中にあります。図を見やすくするため、この図解では重複した数は入れません。別の数で試してみましょう。`));
      return { frames: F, root: root0 };
    }
    const z = { key, left: null, right: null, parent: null, size: 1 };
    if (!root) {
      st.node[key] = 'key';
      snap(0, V.L(
        `樹是空的，${key} 直接成為根節點，它的子樹只有自己，s = 1。`,
        `The tree is empty, so ${key} becomes the root. Its subtree is just itself, so s = 1.`,
        `木が空なので、${key} がそのまま根になります。部分木は自分だけなので s = 1 です。`), z);
      return { frames: F, root: z };
    }
    snap(0, V.L(
      `要插入 ${key}，同時把 s 維護好。關鍵的觀察是：新節點會成為「沿路每一個節點」的子孫，所以沿路每個節點的 s 都要加一，其他節點完全不受影響。`,
      `Let's insert ${key} and keep every s up to date at the same time. The key observation: the new node becomes a descendant of "every node along the way," so each of those nodes gets one added to its s, and no other node is affected at all.`,
      `${key} を挿入しながら、s も正しく保ちます。ポイントは、新しいノードが「通り道にあるすべてのノード」の子孫になることです。そのため通り道の各ノードの s を 1 ずつ増やせばよく、ほかのノードにはまったく影響しません。`));
    let x = root, y = null;
    while (x) {
      x.size += 1;
      st.node[x.key] = 'compare';
      const left = key < x.key, next = left ? x.left : x.right;
      snap(0, V.L(
        `${key} 比 ${x.key} ${left ? '小，往左' : '大，往右'}。${key} 會住進 ${x.key} 的子樹，所以 ${x.key} 的 s 從 ${x.size - 1} 變成 ${x.size}。`,
        `${key} is ${left ? 'smaller' : 'larger'} than ${x.key}, so go ${left ? 'left' : 'right'}. ${key} will live in ${x.key}'s subtree, so ${x.key}'s s goes from ${x.size - 1} to ${x.size}.`,
        `${key} は ${x.key} より${left ? '小さいので左へ' : '大きいので右へ'}。${key} は ${x.key} の部分木に入るので、${x.key} の s は ${x.size - 1} から ${x.size} になります。`));
      st.node[x.key] = 'visited';
      if (next) st.edge[next.key] = 'path';
      y = x;
      x = next;
    }
    z.parent = y;
    if (key < y.key) y.left = z; else y.right = z;
    st.node[key] = 'key';
    st.edge[key] = 'path';
    snap(0, V.L(
      `把 ${key} 掛成 ${y.key} 的${key < y.key ? '左' : '右'}孩子，它的 s = 1。插入多花的力氣，只是沿路每個節點各加一，總共還是 O(h)。如果這是一棵紅黑樹，修補時的每次旋轉，也只需要重新計算兩個節點的 s。`,
      `Hang ${key} as ${y.key}'s ${key < y.key ? 'left' : 'right'} child, with s = 1. The only extra work insertion does is add one at each node along the way, so it's still O(h) in total. If this were a red-black tree, each rotation during the repair would only need to recompute s for two nodes.`,
      `${key} を ${y.key} の${key < y.key ? '左' : '右'}の子としてつけ、その s = 1 とします。挿入で増える手間は、通り道の各ノードに 1 を足すことだけなので、全体でもやはり O(h) です。これが赤黒木なら、修復のときの回転 1 回ごとに、s を計算し直すノードは 2 つだけです。`));
    return { frames: F, root };
  }

  const OS_START = [8, 15, 21, 27, 33, 40, 46, 52, 59, 64, 71, 78];

  function setupSelect(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, {
      binary: true,
      label: V.L('一棵每個節點都記著子樹大小的順序統計樹', 'An order-statistic tree in which every node remembers its subtree size', 'どのノードも部分木の大きさを覚えている順序統計木'),
      empty: V.L('（樹是空的）', '(The tree is empty)', '（木は空です）'),
    }), [
      ['compare', V.L('正在看的節點', 'Node being examined', '見ているノード')],
      ['found', V.L('答案', 'Answer', '答え')],
      ['visited', V.L('已經算進來（比答案小）', 'Already counted (smaller than the answer)', '数えた（答えより小さい）')],
      ['dim', V.L('確定不用看的部分', 'Parts we can safely skip', '見なくてよいと確定した部分')],
      ['key', V.L('新插入的節點', 'Newly inserted node', '新しく挿入したノード')],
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
      V.field(V.L('k 或數字', 'k or number', 'k または数'), input),
      V.button(V.L('找第 k 小（Select）', 'Find the k-th smallest (Select)', 'k 番目に小さい数（Select）'), () => {
        const k = read();
        if (k == null) return say(V.L(
          '請先在格子裡輸入一個整數 k，再按「找第 k 小」。',
          'First type a whole number k in the box, then press "Find the k-th smallest".',
          'まず欄に整数 k を入力してから、「k 番目に小さい数」を押してください。'));
        player.load(selectFrames(root, k));
      }),
      V.button(V.L('查名次（Rank）', 'Find the rank (Rank)', '順位を調べる（Rank）'), () => {
        const k = read();
        if (k == null) return say(V.L(
          '請先在格子裡輸入樹上的某個數字，再按「查名次」。',
          'First type a number from the tree in the box, then press "Find the rank".',
          'まず欄に木の中の数を入力してから、「順位を調べる」を押してください。'));
        player.load(rankFrames(root, k));
      }),
      V.button(V.L('插入這個數字', 'Insert this number', 'この数を挿入'), () => {
        const k = read();
        if (k == null || k < 1 || k > 99) return say(V.L(
          '請先在格子裡輸入一個 1～99 的整數，再按「插入這個數字」。',
          'First type a whole number from 1 to 99 in the box, then press "Insert this number".',
          'まず欄に 1〜99 の整数を入力してから、「この数を挿入」を押してください。'));
        if (!keysOf(root).includes(k) && sizeOf(root) >= maxNodes) return say(V.L(
          `樹上已經有 ${sizeOf(root)} 個節點了，為了讓畫面看得清楚，請按「換一棵樹」再繼續。`,
          `The tree already has ${sizeOf(root)} nodes. To keep the picture easy to read, please press "New tree" before going on.`,
          `木にはもう ${sizeOf(root)} 個のノードがあります。図を見やすく保つために、「木を取り替える」を押してから続けてください。`));
        const r = osInsertFrames(root, k);
        root = r.root;
        player.load(r.frames);
      }),
      V.button(V.L('換一棵樹', 'New tree', '木を取り替える'), () => {
        const set = new Set();
        while (set.size < (V.narrow() ? 7 : V.rand(9, 12))) set.add(V.rand(1, 99));
        root = osBuild([...set].sort((a, b) => a - b));
        say(V.L(
          `換了一棵 ${sizeOf(root)} 個節點的樹。試著輸入 1 到 ${sizeOf(root)} 之間的 k 找第 k 小，或輸入樹上的數字查它的名次。`,
          `Here's a new tree with ${sizeOf(root)} nodes. Try entering a k between 1 and ${sizeOf(root)} to find the k-th smallest, or enter a number from the tree to find its rank.`,
          `ノードが ${sizeOf(root)} 個の新しい木に取り替えました。1 から ${sizeOf(root)} までの k を入力して k 番目に小さい数を探すか、木の中の数を入力して順位を調べてみましょう。`));
      }),
    );
    const intro = {
      tree: osView(root), line: 0,
      msg: V.L(
        '這是一棵二元搜尋樹，每個節點下方多記了一個 s：以它為根的子樹有幾個節點。有了 s，就能很快回答「第 k 小是誰」和「某個數字排第幾」。先一起看怎麼找第 5 小。',
        'This is a binary search tree in which every node also stores an s underneath: the number of nodes in the subtree rooted there. With s, we can quickly answer "which key is the k-th smallest?" and "where does a given number rank?" Let\'s start by finding the 5th smallest together.',
        'これは二分探索木で、各ノードの下に s を余分に記録しています。s はそのノードを根とする部分木のノード数です。s があれば、「k 番目に小さい数はどれか」と「ある数は何番目か」にすばやく答えられます。まずは 5 番目に小さい数の探し方を一緒に見てみましょう。'),
    };
    player.load([intro, ...selectFrames(root, 5)]);
  }

  function selectSelftest() {
    const root = osBuild(OS_START);
    const lists = [];
    OS_START.forEach((key, i) => {
      const s = selectFrames(root, i + 1);
      if (s[s.length - 1].answer !== key) throw new Error(`第 ${i + 1} 小應該是 ${key}`);
      const r = rankFrames(root, key);
      if (r[r.length - 1].rank !== i + 1 || r[r.length - 1].line !== 22) throw new Error(`${key} 的名次應該是 ${i + 1}`);
      lists.push(s, r);
    });
    lists.push(selectFrames(root, 0), selectFrames(root, 99), selectFrames(null, 1), rankFrames(root, 50), rankFrames(null, 3));
    // 不在樹裡的數字：最後的 r 要剛好等於「比它小的數字有幾個」
    [1, 9, 50, 60, 99].forEach((key) => {
      const r = rankFrames(root, key), last = r[r.length - 1];
      const less = OS_START.filter((k) => k < key).length;
      if (last.line !== 23 || last.less !== less) throw new Error(`${key} 前面應該有 ${less} 個數字`);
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
      if (s[s.length - 1].answer !== key) throw new Error('插入之後 Select 不正確');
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
      F.push({ tree: null, bars: [], query: q.slice(), line: 10, msg: V.L(
        '樹是空的，不可能有區間和查詢重疊，回傳 None。',
        'The tree is empty, so no interval can overlap the query. Return None.',
        '木が空なので、クエリと重なる区間はありえません。None を返します。') });
      return F;
    }
    snap(4, V.L(
      `查詢區間 q = ${qs}，想找樹裡任何一個和它重疊的區間。每個節點是一個區間，依照左端點排成二元搜尋樹；節點下方的 max，是這棵子樹裡所有區間「最晚的結束時間」。下方的時間軸畫出了每個區間，藍色的帶子就是 q。`,
      `The query interval is q = ${qs}, and we want to find any interval in the tree that overlaps it. Each node is an interval, and the nodes are arranged as a binary search tree by left endpoint; the max under a node is "the latest end time" of all the intervals in its subtree. The timeline below draws every interval, and the blue band is q.`,
      `クエリ区間は q = ${qs} です。木の中から、これと重なる区間をどれか 1 つ見つけます。各ノードは 1 つの区間で、左端の値で二分探索木に並んでいます。ノードの下の max は、その部分木にあるすべての区間の「いちばん遅い終わりの時刻」です。下のタイムラインには各区間が描かれていて、青い帯が q です。`));
    let x = root, checked = 0;
    while (x) {
      checked++;
      st.node[ivId(x)] = 'compare';
      if (overlaps(x, q)) {
        st.node[ivId(x)] = 'found';
        snap(10, V.L(
          `${name(x)} 和 q 重疊：它在 ${q[1]} 之前（含）開始（${x.lo} ≤ ${q[1]}），又在 ${q[0]} 之後（含）才結束（${q[0]} ≤ ${x.hi}）。找到了！我們只檢查了 ${checked} 個區間，這和樹高成正比，也就是 O(log n)。`,
          `${name(x)} overlaps q: it starts no later than ${q[1]} (${x.lo} ≤ ${q[1]}) and ends no earlier than ${q[0]} (${q[0]} ≤ ${x.hi}). Found one! We checked only ${enCount(checked, 'interval')}, a number proportional to the height of the tree, which is O(log n).`,
          `${name(x)} は q と重なっています。${q[1]} 以前に始まり（${x.lo} ≤ ${q[1]}）、${q[0]} 以降に終わる（${q[0]} ≤ ${x.hi}）からです。見つかりました！調べた区間はたったの ${checked} 個で、これは木の高さに比例する、つまり O(log n) です。`));
        return F;
      }
      const why = x.hi < q[0] ? `它在 ${x.hi} 就結束了，比 q 的起點 ${q[0]} 還早` : `它從 ${x.lo} 才開始，比 q 的終點 ${q[1]} 還晚`;
      const whyEn = x.hi < q[0] ? `it ends at ${x.hi}, before q starts at ${q[0]}` : `it doesn't start until ${x.lo}, after q ends at ${q[1]}`;
      const whyJa = x.hi < q[0] ? `${x.hi} で終わっていて、q の始まり ${q[0]} より早い` : `${x.lo} になってから始まり、q の終わり ${q[1]} より遅い`;
      if (x.left && x.left.max >= q[0]) {
        snap(7, V.L(
          `${name(x)} 和 q 不重疊：${why}。左子樹的 max 是 ${x.left.max}，不小於 q 的起點 ${q[0]}：左邊有某個區間一直延續到 ${x.left.max}，所以左邊有機會重疊，往左走。而且就算左邊最後找不到，右邊也一定找不到，所以右邊可以放心不看。`,
          `${name(x)} doesn't overlap q: ${whyEn}. The left subtree's max is ${x.left.max}, which is not less than q's start, ${q[0]}: some interval on the left lasts until ${x.left.max}, so an overlap on the left is possible, and we go left. What's more, if the left side turns out to have nothing, the right side can't have anything either, so we can safely ignore the right.`,
          `${name(x)} は q と重なりません。${whyJa}からです。左部分木の max は ${x.left.max} で、q の始まり ${q[0]} より小さくありません。左側には ${x.left.max} まで続く区間があるので、左で重なる可能性があり、左へ進みます。しかも、もし左で見つからなかったとしても右でも必ず見つからないので、右は安心して見なくてかまいません。`));
        st.node[ivId(x)] = 'dim';
        dimAll(x.right);
        st.edge[ivId(x.left)] = 'path';
        x = x.left;
      } else {
        snap(9, V.L(
          `${name(x)} 和 q 不重疊：${why}。` + (x.left
            ? `左子樹的 max 只有 ${x.left.max}，比 q 的起點 ${q[0]} 還早：左邊每一個區間都在 q 開始之前就結束了，不可能重疊。`
            : '左子樹是空的。') + (x.right ? '所以往右走。' : '右邊也是空的。'),
          `${name(x)} doesn't overlap q: ${whyEn}. ` + (x.left
            ? `The left subtree's max is only ${x.left.max}, earlier than q's start, ${q[0]}: every interval on the left ends before q begins, so none of them can overlap. `
            : 'The left subtree is empty. ') + (x.right ? 'So we go right.' : 'The right side is empty too.'),
          `${name(x)} は q と重なりません。${whyJa}からです。` + (x.left
            ? `左部分木の max は ${x.left.max} しかなく、q の始まり ${q[0]} より早いので、左側の区間はどれも q が始まる前に終わっていて、重なることはありません。`
            : '左部分木は空です。') + (x.right ? 'そこで右へ進みます。' : '右側も空です。')));
        st.node[ivId(x)] = 'dim';
        dimAll(x.left);
        if (x.right) st.edge[ivId(x.right)] = 'path';
        x = x.right;
      }
    }
    snap(10, V.L(
      `走到空的地方了，回傳 None：樹裡沒有任何區間和 q = ${qs} 重疊。我們只檢查了 ${checked} 個區間就能確定，因為每一次被跳過的那一邊，都保證不會有答案。`,
      `We've reached an empty spot, so we return None: no interval in the tree overlaps q = ${qs}. Checking just ${enCount(checked, 'interval')} was enough to be sure, because every side we skipped was guaranteed to hold no answer.`,
      `空の場所に着いたので None を返します。木の中に q = ${qs} と重なる区間は 1 つもありません。調べたのは ${checked} 個の区間だけですが、それで確かだと言えます。飛ばした側には答えがないことが毎回保証されていたからです。`));
    return F;
  }

  /** 時間軸：每個區間一列，藍色的帶子是查詢區間 q。顏色用 CSS 變數，深色模式也看得清楚。 */
  function timelineRenderer(stage) {
    const W = 560, ROW = 19, TOP = 28;
    const svg = V.svg('svg', { role: 'img', 'aria-label': V.L('數線上的所有區間，以及查詢區間 q', 'All the intervals on a number line, plus the query interval q', '数直線上のすべての区間とクエリ区間 q') });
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
    V.legend(fig, [
      ['compare', V.L('正在檢查的區間', 'Interval being checked', '調べている区間')],
      ['found', V.L('和 q 重疊', 'Overlaps q', 'q と重なる')],
      ['dim', V.L('確定不用看的部分', 'Parts we can safely skip', '見なくてよいと確定した部分')],
      ['key', V.L('查詢區間 q', 'Query interval q', 'クエリ区間 q')],
    ]);
    const drawTree = V.tree(top, { binary: true, gapY: 72, label: V.L('一棵區間樹，每個節點下方記著子樹裡最晚的結束時間', 'An interval tree; under each node is the latest end time in its subtree', '区間木。各ノードの下には、部分木の中でいちばん遅い終わりの時刻が記録されています') });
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
          msg: V.L(
            '請輸入 0～30 之間的兩個整數當作查詢區間 q，而且起點不能比終點大。',
            'Please enter two whole numbers from 0 to 30 as the query interval q, with the start no larger than the end.',
            'クエリ区間 q として 0〜30 の整数を 2 つ入力してください。始まりは終わりより大きくしないでください。') }]);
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
      V.field(V.L('q 的起點', 'Start of q', 'q の始まり'), lo),
      V.field(V.L('終點', 'End', '終わり'), hi),
      V.button(V.L('搜尋重疊', 'Search for an overlap', '重なりを探す'), run),
      V.button(V.L('隨機查詢', 'Random query', 'ランダムなクエリ'), () => {
        const a = V.rand(0, 28);
        lo.value = String(a);
        hi.value = String(Math.min(30, a + V.rand(0, 3)));
        run();
      }),
      V.button(V.L('找一個會落空的查詢', 'Find a query that misses', '見つからないクエリを探す'), () => {
        const q = missQuery();
        if (!q) {
          player.load([{ tree: itView(root, { node: {}, edge: {} }), bars: itNodes(root).map((n) => ({ lo: n.lo, hi: n.hi, state: '' })), query: null, line: 0,
            msg: V.L(
              '這組區間把 0 到 30 幾乎都蓋滿了，找不到會落空的查詢。按「換一組區間」再試一次吧。',
              'These intervals cover almost all of 0 to 30, so there is no query that misses. Press "New set of intervals" and try again.',
              'この区間の組は 0 から 30 をほとんど覆っているので、見つからないクエリはありません。「区間を取り替える」を押して、もう一度試してみましょう。') }]);
          return;
        }
        lo.value = String(q[0]);
        hi.value = String(q[1]);
        run();
      }),
      V.button(V.L('換一組區間', 'New set of intervals', '区間を取り替える'), () => {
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
