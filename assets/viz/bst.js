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
  // 英文的單複數：1 comparison、2 comparisons
  const enCount = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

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
      F.push({ tree: null, line: 4, msg: V.L(
        `樹是空的，所以 ${key} 一定不在裡面。先插入幾個數字，再來找找看吧。`,
        `The tree is empty, so ${key} can't be in it. Insert a few numbers first, then try searching again.`,
        `木は空なので、${key} が入っているはずはありません。まずいくつか数を挿入してから、もう一度探してみましょう。`) });
      return F;
    }
    snap(1, V.L(
      `我們要在這棵二元搜尋樹裡找 ${key}。搜尋永遠從根節點 ${root.key} 出發，每走到一個節點，只需要決定「往左」還是「往右」。`,
      `We want to find ${key} in this binary search tree. A search always starts at the root, ${root.key}, and at each node we only have to decide one thing: go left or go right.`,
      `この二分探索木から ${key} を探します。探索はいつも根 ${root.key} から始まり、ノードに着くたびに「左へ行くか、右へ行くか」を決めるだけです。`));
    let x = root, steps = 0;
    while (x) {
      steps++;
      st.node[x.key] = 'compare';
      if (key === x.key) {
        st.node[x.key] = 'found';
        snap(4, V.L(
          `${key} 就等於這個節點的值，找到了！我們一共只比較了 ${steps} 次。不管樹有多大，比較的次數都不會超過「樹高 + 1」，這棵樹的高度是 ${heightOf(root)}。`,
          `${key} equals the key of this node. Found it! We made only ${enCount(steps, 'comparison')}. However big the tree gets, a search never needs more than "height + 1" comparisons, and this tree has height ${heightOf(root)}.`,
          `${key} はこのノードの値と等しいので、見つかりました！比較はたったの ${steps} 回です。木がどれだけ大きくても、比較の回数は「木の高さ + 1」を超えません。この木の高さは ${heightOf(root)} です。`));
        return F;
      }
      const left = key < x.key;
      const next = left ? x.left : x.right;
      if (!next) {
        snap(3, V.L(
          `${key} 比 ${x.key} ${left ? '小，應該往左走' : '大，應該往右走'}，可是 ${x.key} 的${left ? '左' : '右'}邊是空的（None）。路已經走到底了，這代表 ${key} 不在樹裡。我們只比較了 ${steps} 次，就能放心地下這個結論。`,
          `${key} is ${left ? 'smaller' : 'larger'} than ${x.key}, so we should go ${left ? 'left' : 'right'}, but the ${left ? 'left' : 'right'} side of ${x.key} is empty (None). We've reached the end of the road, which means ${key} is not in the tree. It took only ${enCount(steps, 'comparison')} to be sure of that.`,
          `${key} は ${x.key} より${left ? '小さいので左へ' : '大きいので右へ'}進むはずですが、${x.key} の${left ? '左' : '右'}側は空（None）です。道が行き止まりになったので、${key} は木の中にありません。たった ${steps} 回の比較で、安心してそう言い切れます。`));
        return F;
      }
      snap(3, left
        ? V.L(
          `${key} 比 ${x.key} 小。依照規則，比 ${x.key} 小的數字都住在它的左子樹，所以右子樹整個都不用看了，往左走到 ${next.key}。`,
          `${key} is smaller than ${x.key}. By the rule, every number smaller than ${x.key} lives in its left subtree, so we can skip the entire right subtree and go left to ${next.key}.`,
          `${key} は ${x.key} より小さいです。ルールにより、${x.key} より小さい数はすべて左部分木にあるので、右部分木はまるごと見なくてよく、左の ${next.key} へ進みます。`)
        : V.L(
          `${key} 比 ${x.key} 大。依照規則，比 ${x.key} 大的數字都住在它的右子樹，所以左子樹整個都不用看了，往右走到 ${next.key}。`,
          `${key} is larger than ${x.key}. By the rule, every number larger than ${x.key} lives in its right subtree, so we can skip the entire left subtree and go right to ${next.key}.`,
          `${key} は ${x.key} より大きいです。ルールにより、${x.key} より大きい数はすべて右部分木にあるので、左部分木はまるごと見なくてよく、右の ${next.key} へ進みます。`));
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
    const NEW = V.L('新', 'new', '新');
    if (!root) {
      const r = { key, left: null, right: null };
      F.push({ tree: view(r, { node: { [key]: 'key' }, sub: { [key]: NEW } }), line: 10, msg: V.L(
        `樹原本是空的，所以 ${key} 直接成為根節點。之後插入的每一個數字，都會從這裡出發，尋找自己的位置。`,
        `The tree was empty, so ${key} simply becomes the root. Every number inserted after this will start from here to look for its own spot.`,
        `木はもともと空なので、${key} がそのまま根になります。このあと挿入する数はどれも、ここから出発して自分の居場所を探します。`) });
      return { frames: F, root: r };
    }
    snap(5, V.L(
      `要把 ${key} 放進這棵樹。插入其實就是「搜尋到找不到為止」：沿著搜尋的路往下走，最後掉出樹外的那個空位，就是 ${key} 的新家。`,
      `Let's put ${key} into this tree. Inserting is really just "searching until you come up empty": follow the search path down, and the empty spot where you fall off the tree is ${key}'s new home.`,
      `${key} をこの木に入れます。挿入とは、実は「見つからなくなるまで探索する」ことです。探索の道をたどって下りていき、最後に木の外へ落ちたその空き場所が、${key} の新しい家になります。`));
    let x = root, y = null, depth = 0;
    while (x) {
      st.node[x.key] = 'compare';
      if (key === x.key) {
        snap(8, V.L(
          `${key} 已經在樹裡了。程式碼裡的 insert 會把一樣大的數字往右放；不過為了讓畫面清楚，這個圖解不放重複的數字。`,
          `${key} is already in the tree. The insert in the code would send an equal number to the right, but to keep the picture clear, this demo doesn't store duplicates.`,
          `${key} はもう木の中にあります。コードの insert なら同じ大きさの数は右に置きますが、図を見やすくするため、この図解では重複した数は入れません。`));
        return { frames: F, root: root0 };
      }
      const left = key < x.key;
      const next = left ? x.left : x.right;
      snap(8, V.L(
        `${key} 比 ${x.key} ${left ? '小，往左' : '大，往右'}。` + (next ? `下一站是 ${next.key}。` : `${x.key} 的${left ? '左' : '右'}邊是空的，找到空位了！`),
        `${key} is ${left ? 'smaller' : 'larger'} than ${x.key}, so go ${left ? 'left' : 'right'}. ` + (next ? `Next stop: ${next.key}.` : `The ${left ? 'left' : 'right'} side of ${x.key} is empty. We found a free spot!`),
        `${key} は ${x.key} より${left ? '小さいので左へ' : '大きいので右へ'}。` + (next ? `次は ${next.key} です。` : `${x.key} の${left ? '左' : '右'}側は空です。空き場所が見つかりました！`)));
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
    st.sub[key] = NEW;
    snap(asLeft ? 12 : 14, V.L(
      `把 ${key} 接成 ${y.key} 的${asLeft ? '左' : '右'}孩子。新來的節點一定是一片葉子，樹上其他節點完全不用移動，這就是插入這麼輕鬆的原因。`,
      `Attach ${key} as the ${asLeft ? 'left' : 'right'} child of ${y.key}. A new node is always a leaf, and no other node in the tree has to move. That's why insertion is so painless.`,
      `${key} を ${y.key} の${asLeft ? '左' : '右'}の子としてつなぎます。新しいノードは必ず葉になり、ほかのノードは一つも動かなくてよいのです。挿入がこんなに楽なのはそのためです。`));
    st.node = { [key]: 'key' };
    st.edge = {};
    snap(15, V.L(
      `插入完成。${key} 住在第 ${depth} 層（根是第 0 層），插入時一路比較了 ${depth} 次。現在樹上有 ${sizeOf(root)} 個節點，高度是 ${heightOf(root)}。`,
      `Insertion complete. ${key} lives at depth ${depth} (the root is depth 0), and getting there took ${enCount(depth, 'comparison')}. The tree now has ${sizeOf(root)} nodes and height ${heightOf(root)}.`,
      `挿入が終わりました。${key} は深さ ${depth}（根が深さ 0）にあり、ここまで ${depth} 回比較しました。今の木にはノードが ${sizeOf(root)} 個あり、高さは ${heightOf(root)} です。`));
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
      F.push({ tree: null, line: 18, msg: V.L(
        `樹是空的，沒有 ${key} 可以刪除。`,
        `The tree is empty, so there's no ${key} to delete.`,
        `木が空なので、削除する ${key} はありません。`) });
      return { frames: F, root: null };
    }
    snap(16, V.L(
      `要刪除 ${key}。第一步是先用搜尋找到它：從根節點 ${root.key} 出發，順著「小的往左、大的往右」往下走。`,
      `Let's delete ${key}. The first step is to find it with a search: start at the root, ${root.key}, and head down following "smaller goes left, larger goes right".`,
      `${key} を削除します。まずは探索で見つけます。根 ${root.key} から出発して、「小さければ左、大きければ右」に従って下りていきます。`));
    let z = root;
    while (z && z.key !== key) {
      st.node[z.key] = 'compare';
      const left = key < z.key, next = left ? z.left : z.right;
      snap(left ? 20 : 22, V.L(
        `${key} 比 ${z.key} ${left ? '小，往左走' : '大，往右走'}。` + (next ? '' : `可是${left ? '左' : '右'}邊是空的，所以 ${key} 不在樹裡，沒有東西需要刪除。`),
        `${key} is ${left ? 'smaller' : 'larger'} than ${z.key}, so go ${left ? 'left' : 'right'}.` + (next ? '' : ` But the ${left ? 'left' : 'right'} side is empty, so ${key} is not in the tree and there's nothing to delete.`),
        `${key} は ${z.key} より${left ? '小さいので左へ進みます' : '大きいので右へ進みます'}。` + (next ? '' : `ところが${left ? '左' : '右'}側は空なので、${key} は木の中になく、削除するものはありません。`)));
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
        snap(24, V.L(
          `找到 ${key} 了，我們叫它 z。z 是一片葉子，左右都沒有孩子，這是最輕鬆的情況：直接把它拿掉，讓父親原本指向它的那一格變成空的就好。`,
          `Found ${key}; let's call it z. z is a leaf with no children on either side, which is the easiest case: just remove it, and empty out the parent's pointer that used to point to it.`,
          `${key} が見つかりました。これを z と呼びましょう。z は葉で、左右どちらにも子がありません。いちばん楽な場合です。そのまま取り除いて、親の中で z を指していた欄を空にするだけです。`));
      } else if (!zl) {
        snap(24, V.L(
          `找到 ${key} 了，我們叫它 z。z 沒有左孩子，只有一棵右子樹（根是 ${zr.key}）。只要讓這棵右子樹整個往上提，接手 z 的位置就好。`,
          `Found ${key}; let's call it z. z has no left child, only a right subtree (rooted at ${zr.key}). We simply lift that whole right subtree up to take z's place.`,
          `${key} が見つかりました。これを z と呼びましょう。z には左の子がなく、右部分木（根は ${zr.key}）だけがあります。この右部分木をまるごと持ち上げて、z の位置を引き継がせるだけです。`));
      } else {
        snap(26, V.L(
          `找到 ${key} 了，我們叫它 z。z 沒有右孩子，只有一棵左子樹（根是 ${zl.key}）。只要讓這棵左子樹整個往上提，接手 z 的位置就好。`,
          `Found ${key}; let's call it z. z has no right child, only a left subtree (rooted at ${zl.key}). We simply lift that whole left subtree up to take z's place.`,
          `${key} が見つかりました。これを z と呼びましょう。z には右の子がなく、左部分木（根は ${zl.key}）だけがあります。この左部分木をまるごと持ち上げて、z の位置を引き継がせるだけです。`));
      }
      transplant(z, child);
      st.node = {};
      st.edge = {};
      st.sub = {};
      if (child) {
        st.node[child.key] = 'sorted';
        st.edge[child.key] = 'path';
        snap(!zl ? 24 : 26, V.L(
          `完成！${child.key} 帶著它的整棵子樹往上提了一層，接手 z 原本的位置。大小關係不會亂掉，因為這棵子樹本來就和 z 待在祖先們的同一側，它和祖先們的大小關係一點都沒變。`,
          `Done! ${child.key} moved up one level, bringing its whole subtree along, and took over z's old place. The ordering stays intact: this subtree was already on the same side of every ancestor as z was, so how it compares with each ancestor hasn't changed at all.`,
          `完了です！${child.key} が部分木ごと 1 段持ち上がり、z がいた位置を引き継ぎました。大小関係は崩れません。この部分木はもともと z と同じく祖先たちの同じ側にいたので、祖先との大小関係はまったく変わらないからです。`));
      } else {
        snap(24, V.L(
          `完成！${key} 被拿掉了，樹上其他節點都不用移動。`,
          `Done! ${key} has been removed, and no other node had to move.`,
          `完了です！${key} を取り除きました。ほかのノードは動かす必要がありません。`));
      }
    } else {
      snap(27, V.L(
        `找到 ${key} 了，我們叫它 z。z 有兩個孩子，不能直接拿掉，否則兩棵子樹會有一棵沒地方接。我們要請一個節點來接手 z 的位置：右子樹裡最小的那一個，也就是 z 的後繼（successor），中序走訪時緊接在 z 後面的數字。`,
        `Found ${key}; let's call it z. z has two children, so we can't just pull it out, or one of the two subtrees would have nowhere to hang. Instead we'll ask another node to take over z's place: the smallest node in the right subtree. That's z's successor, the number that comes right after z in an inorder traversal.`,
        `${key} が見つかりました。これを z と呼びましょう。z には子が 2 つあるので、そのまま取り除くことはできません。そうすると 2 つの部分木のうち一方のつなぎ先がなくなってしまいます。そこで、あるノードに z の位置を引き継いでもらいます。右部分木でいちばん小さいノード、つまり z の後続（successor）で、通りがけ順で z のすぐ次に来る数です。`));
      let y = zr;
      st.edge[y.key] = 'path';
      st.node[y.key] = 'compare';
      snap(28, V.L(
        `從 z 的右孩子 ${y.key} 出發。` + (y.left ? '它還有左孩子，代表右子樹裡還有更小的數字，繼續往左走。' : `它沒有左孩子，所以 ${y.key} 就是右子樹裡最小的數字。`),
        `Start at z's right child, ${y.key}. ` + (y.left ? 'It still has a left child, which means the right subtree holds something smaller, so keep going left.' : `It has no left child, so ${y.key} is the smallest number in the right subtree.`),
        `z の右の子 ${y.key} から出発します。` + (y.left ? 'まだ左の子がいるので、右部分木にはもっと小さい数があります。左へ進み続けます。' : `左の子がいないので、${y.key} が右部分木でいちばん小さい数です。`)));
      while (y.left) {
        st.node[y.key] = 'visited';
        y = y.left;
        st.edge[y.key] = 'path';
        st.node[y.key] = 'compare';
        snap(30, V.L(
          `來到 ${y.key}。` + (y.left ? '左邊還有孩子，繼續往左走。' : `左邊沒有孩子了，所以 ${y.key} 就是右子樹裡最小的數字，也就是 z 的後繼。`),
          `Now at ${y.key}. ` + (y.left ? 'There is still a left child, so keep going left.' : `There's no left child anymore, so ${y.key} is the smallest number in the right subtree, which makes it z's successor.`),
          `${y.key} に来ました。` + (y.left ? 'まだ左に子がいるので、さらに左へ進みます。' : `もう左に子はいないので、${y.key} が右部分木でいちばん小さい数、つまり z の後続です。`)));
      }
      st.node[y.key] = 'key';
      st.sub[y.key] = 'y';
      if (y === zr) {
        snap(31, V.L(
          `後繼 y = ${y.key} 剛好就是 z 的右孩子，而且它沒有左孩子（它是右子樹裡最小的）。所以只要讓 y 帶著自己的右子樹往上提、接手 z 的位置，再把 z 的左子樹（根是 ${zl.key}）接到 y 空著的左邊就好。`,
          `The successor y = ${y.key} happens to be z's right child, and it has no left child (it's the smallest in the right subtree). So we just lift y up, together with its own right subtree, into z's place, then attach z's left subtree (rooted at ${zl.key}) to y's empty left side.`,
          `後続 y = ${y.key} はちょうど z の右の子で、左の子を持っていません（右部分木でいちばん小さいからです）。そこで、y を自分の右部分木ごと持ち上げて z の位置を引き継がせ、z の左部分木（根は ${zl.key}）を y の空いている左側につなげば完了です。`));
      } else {
        const yr = y.right;
        snap(32, V.L(
          `後繼 y = ${y.key} 不是 z 的右孩子，所以要分兩步。第一步：y 一定沒有左孩子（它已經是最小的），先讓 y 的右子樹${yr ? `（根是 ${yr.key}）` : '（這裡是空的）'}接手 y 原本的位置，把 y 騰出來。`,
          `The successor y = ${y.key} is not z's right child, so this takes two steps. Step one: y can't have a left child (it's already the smallest), so first let y's right subtree ${yr ? `(rooted at ${yr.key})` : '(empty here)'} take over y's old spot, which frees y up.`,
          `後続 y = ${y.key} は z の右の子ではないので、2 段階に分けます。第 1 段階：y には必ず左の子がありません（すでにいちばん小さいからです）。まず y の右部分木${yr ? `（根は ${yr.key}）` : '（ここでは空）'}に y の元の位置を引き継がせて、y を空けます。`));
        transplant(y, yr);
        y.right = null;
        st.edge = {};
        if (yr) { st.node[yr.key] = 'sorted'; st.edge[yr.key] = 'path'; }
        snap(32, V.L(
          `第一步完成：${yr ? `${yr.key} 往上提，接在 y 原本的位置` : 'y 原本的位置變成空的'}。y 暫時被請到旁邊（最右邊那顆單獨的節點），留下來的部分依然是一棵合法的二元搜尋樹。`,
          `Step one done: ${yr ? `${yr.key} moved up into y's old spot` : "y's old spot is now empty"}. y has stepped aside for a moment (the lone node at the far right), and what's left is still a valid binary search tree.`,
          `第 1 段階が終わりました。${yr ? `${yr.key} が持ち上がって y の元の位置に付きました` : 'y の元の位置は空になりました'}。y にはいったん脇へ移ってもらい（右端にぽつんとあるノード）、残った部分は今も正しい二分探索木です。`), [view({ key: y.key, left: null, right: null }, st)]);
        y.right = zr;
      }
      transplant(z, y);
      y.left = zl;
      st.node = { [y.key]: 'sorted' };
      st.sub = { [y.key]: 'y' };
      st.edge = { [zl.key]: 'path' };
      if (y.right) st.edge[y.right.key] = 'path';
      const why = V.L(
        '大小關係不會亂掉，因為 y 是 z 的右子樹裡最小的數字：它比左子樹的每一個數字都大，也比右子樹剩下的每一個數字都小。',
        "The ordering stays intact because y was the smallest number in z's right subtree: it is larger than every number in the left subtree and smaller than every number still in the right subtree.",
        '大小関係は崩れません。y は z の右部分木でいちばん小さい数なので、左部分木のどの数よりも大きく、右部分木に残ったどの数よりも小さいからです。');
      snap(35, y === zr
        ? V.L(
          `y = ${y.key} 往上提，接手 z 原本的位置，z 的左子樹（根是 ${zl.key}）接到 y 的左邊${y.right ? `，y 原本的右子樹（根是 ${y.right.key}）則跟著它一起上來` : ''}。${why}`,
          `y = ${y.key} moves up and takes over z's old place, and z's left subtree (rooted at ${zl.key}) attaches to y's left${y.right ? `, while y's own right subtree (rooted at ${y.right.key}) comes up along with it` : ''}. ${why}`,
          `y = ${y.key} が持ち上がって z の元の位置を引き継ぎ、z の左部分木（根は ${zl.key}）が y の左につながります${y.right ? `。y の元の右部分木（根は ${y.right.key}）も一緒に上がってきます` : ''}。${why}`)
        : V.L(
          `第二步：y = ${y.key} 搬到 z 原本的位置，接手 z 的左子樹（根是 ${zl.key}）${y.right ? `和右子樹（根是 ${y.right.key}）` : ''}。${why}`,
          `Step two: y = ${y.key} moves into z's old place and takes over z's left subtree (rooted at ${zl.key})${y.right ? ` and right subtree (rooted at ${y.right.key})` : ''}. ${why}`,
          `第 2 段階：y = ${y.key} が z の元の位置に移り、z の左部分木（根は ${zl.key}）${y.right ? `と右部分木（根は ${y.right.key}）` : ''}を引き継ぎます。${why}`));
    }
    st.node = {};
    st.edge = {};
    st.sub = {};
    snap(0, root
      ? V.L(
        `刪除完成。現在的中序走訪是 ${keysInorder(root).join('、')}，依然由小到大排好，代表二元搜尋樹的規則被好好地保住了。`,
        `Deletion complete. The inorder traversal is now ${keysInorder(root).join(', ')}, still sorted from smallest to largest, so the binary search tree rule has been safely preserved.`,
        `削除が終わりました。今の通りがけ順は ${keysInorder(root).join('、')} で、やはり小さい順に並んでいます。二分探索木のルールがきちんと守られている証拠です。`)
      : V.L(
        '刪除完成，樹變成空的了。可以再插入幾個數字試試看。',
        'Deletion complete, and the tree is now empty. Try inserting a few numbers again.',
        '削除が終わり、木は空になりました。また数をいくつか挿入して試してみましょう。'));
    return { frames: F, root };
  }

  const OPS_START = [50, 30, 72, 18, 41, 61, 85, 25, 36, 47, 66];
  const OPS_START_NARROW = [50, 30, 72, 18, 41, 61, 85, 36];

  function setupOps(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { binary: true, label: V.L('一棵二元搜尋樹', 'A binary search tree', '二分探索木'), empty: V.L('（樹是空的）', '(The tree is empty)', '（木は空です）') }), [
      ['compare', V.L('正在比較的節點', 'Node being compared', '比較中のノード')],
      ['visited', V.L('走過的節點', 'Nodes passed on the way', '通ってきたノード')],
      ['found', V.L('找到了', 'Found', '見つかった')],
      ['key', V.L('新插入或接手的節點', 'New node, or the node taking over', '新しく挿入した、または位置を引き継いだノード')],
      ['pivot', V.L('要刪除的節點 z', 'Node z to delete', '削除するノード z')],
      ['sorted', V.L('剛剛調整好位置的節點', 'Node that just moved into place', '位置を整えたばかりのノード')],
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
    const ask = () => say(V.L(
      '請先在「數字」格子裡輸入一個 1～99 的整數，再按下想做的操作。',
      'First type a whole number from 1 to 99 in the "Number" box, then press the operation you want.',
      'まず「数」の欄に 1〜99 の整数を入力してから、やりたい操作のボタンを押してください。'));

    const doSearch = () => {
      const k = read();
      if (k == null) return ask();
      player.load(searchFrames(root, k));
    };
    const doInsert = () => {
      const k = read();
      if (k == null) return ask();
      if (!contains(root, k) && sizeOf(root) >= maxNodes) {
        return say(V.L(
          `樹上已經有 ${sizeOf(root)} 個節點了。為了讓畫面看得清楚，請先刪掉幾個數字，再插入新的吧。`,
          `The tree already has ${sizeOf(root)} nodes. To keep the picture easy to read, please delete a few numbers before inserting new ones.`,
          `木にはもう ${sizeOf(root)} 個のノードがあります。図を見やすく保つために、いくつか削除してから新しい数を挿入してください。`));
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
      if (!cands.length) return say(V.L(
        '現在樹上沒有「左右都有孩子」的節點。先插入幾個數字，讓樹長得茂盛一點，再試一次吧。',
        'Right now no node in the tree has both a left and a right child. Insert a few numbers to let the tree fill out, then try again.',
        '今の木には「左右両方に子がある」ノードがありません。いくつか数を挿入して木を茂らせてから、もう一度試してみましょう。'));
      input.value = String(cands[V.rand(0, cands.length - 1)].key);
      doDelete();
    };
    const randomInsert = () => {
      if (sizeOf(root) >= maxNodes) return say(V.L(
        `樹上已經有 ${sizeOf(root)} 個節點了，先刪掉幾個再插入吧。`,
        `The tree already has ${sizeOf(root)} nodes. Delete a few before inserting more.`,
        `木にはもう ${sizeOf(root)} 個のノードがあります。いくつか削除してから挿入しましょう。`));
      let k;
      do { k = V.rand(1, 99); } while (contains(root, k));
      input.value = String(k);
      doInsert();
    };
    const newTree = () => {
      root = randomTree(V.narrow() ? 7 : 10, 4);
      say(V.L(
        `換了一棵新的樹，上面有 ${sizeOf(root)} 個節點，高度是 ${heightOf(root)}。輸入一個數字，選擇插入、搜尋或刪除，看看會發生什麼事。`,
        `Here's a new tree with ${sizeOf(root)} nodes and height ${heightOf(root)}. Type a number and choose Search, Insert or Delete to see what happens.`,
        `新しい木に取り替えました。ノードは ${sizeOf(root)} 個、高さは ${heightOf(root)} です。数を入力して、探索・挿入・削除のどれかを選び、何が起こるか見てみましょう。`));
    };

    player.extra.append(
      V.field(V.L('數字', 'Number', '数'), input),
      V.button(V.L('搜尋', 'Search', '探索'), doSearch),
      V.button(V.L('插入', 'Insert', '挿入'), doInsert),
      V.button(V.L('刪除', 'Delete', '削除'), doDelete),
      V.button(V.L('隨機插入一個數字', 'Insert a random number', 'ランダムな数を挿入'), randomInsert),
      V.button(V.L('刪除一個有兩個孩子的節點', 'Delete a node with two children', '子が 2 つあるノードを削除'), deleteTwoChildren),
      V.button(V.L('換一棵隨機的樹', 'New random tree', 'ランダムな木に取り替える'), newTree),
    );
    const intro = {
      tree: view(root),
      line: 0,
      msg: V.L(
        '這是一棵二元搜尋樹：每個節點左子樹裡的數字都比它小，右子樹裡的都比它大。先一起看看怎麼找到 41；之後可以在下面輸入任何數字，自己試試插入、搜尋和刪除。',
        "This is a binary search tree: for every node, the numbers in its left subtree are smaller and the numbers in its right subtree are larger. Let's first watch how we find 41. After that, type any number below and try searching, inserting and deleting on your own.",
        'これは二分探索木です。どのノードでも、左部分木の数はそのノードより小さく、右部分木の数は大きくなっています。まずは 41 の探し方を一緒に見てみましょう。そのあとは下に好きな数を入力して、探索・挿入・削除を自分で試してみてください。'),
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
  const ORDER_EN = { pre: 'preorder', in: 'inorder', post: 'postorder' };
  const ORDER_EN_A = { pre: 'a preorder', in: 'an inorder', post: 'a postorder' };
  const ORDER_JA = { pre: '行きがけ順', in: '通りがけ順', post: '帰りがけ順' };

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
    const rank = () => V.L(`第 ${out.length} 個`, `#${out.length}`, `${out.length} 番目`);

    if (!root) {
      F.push({ tree: null, cells: [], line: 3, msg: V.L(
        '樹是空的，走訪一下子就結束了。',
        'The tree is empty, so the traversal is over in no time.',
        '木が空なので、走査はあっという間に終わります。') });
      return F;
    }
    const rule = V.L({
      in: '中序（inorder）的規則是：先走完左子樹，再輸出自己，最後走右子樹。',
      pre: '前序（preorder）的規則是：一到節點就先輸出自己，再走左子樹、右子樹。',
      post: '後序（postorder）的規則是：先走完左子樹和右子樹，最後才輸出自己。',
    }[order], {
      in: 'The inorder rule is: finish the left subtree first, then output the node itself, and finally walk the right subtree.',
      pre: 'The preorder rule is: output the node itself as soon as you arrive, then walk the left subtree and then the right subtree.',
      post: 'The postorder rule is: finish both the left and the right subtree first, and output the node itself last.',
    }[order], {
      in: '通りがけ順（inorder）のルールは、まず左部分木を回り終え、次に自分を出力し、最後に右部分木を回る、というものです。',
      pre: '行きがけ順（preorder）のルールは、ノードに着いたらすぐ自分を出力し、それから左部分木、右部分木の順に回る、というものです。',
      post: '帰りがけ順（postorder）のルールは、左部分木と右部分木を両方回り終えてから、最後に自分を出力する、というものです。',
    }[order]);
    snap(1, V.L(
      `我們要用${ORDER_NAME[order]}走訪這棵樹。${rule}下方的格子會依序記下輸出的數字，節點下方的小字則是它第幾個被輸出。`,
      `Let's walk this tree with ${ORDER_EN_A[order]} traversal. ${rule} The boxes below record the numbers in the order they come out, and the small number under each node tells you when it was output.`,
      `この木を${ORDER_JA[order]}で走査します。${rule}下のマスには出力された数が順番に記録され、ノードの下の小さな数字は、それが何番目に出力されたかを表します。`));

    const walk = (x, from) => {
      cur = x;
      const where = from
        ? V.L(`${from.side === 'L' ? '往左' : '往右'}來到 ${x.key}`, `Going ${from.side === 'L' ? 'left' : 'right'}, we arrive at ${x.key}`, `${from.side === 'L' ? '左' : '右'}へ進んで ${x.key} に来ました`)
        : V.L(`從根節點 ${x.key} 出發`, `We start at the root, ${x.key}`, `根 ${x.key} から出発します`);
      if (order === 'pre') {
        emit(x);
        snap(5, V.L(
          `${where}。前序走訪一到節點就先輸出自己：寫下 ${x.key}（${rank()}）。` + (x.left || x.right ? '接著才去看它的子樹。' : '它是葉子，沒有子樹要看。'),
          `${where}. A preorder traversal outputs a node the moment it arrives: write down ${x.key} (${rank()}). ` + (x.left || x.right ? 'Only then do we visit its subtrees.' : "It's a leaf, so there are no subtrees to visit."),
          `${where}。行きがけ順では、ノードに着いたらまず自分を出力します。${x.key} を書き出します（${rank()}）。` + (x.left || x.right ? 'そのあとで部分木を見に行きます。' : '葉なので、見に行く部分木はありません。')), true);
      } else if (order === 'in') {
        if (x.left) snap(6, V.L(
          `${where}。中序走訪要先把左子樹全部走完，才能輸出 ${x.key}，所以先往左走到 ${x.left.key}，${x.key} 在這裡等我們回來。`,
          `${where}. An inorder traversal has to finish the whole left subtree before it can output ${x.key}, so we first go left to ${x.left.key}, and ${x.key} waits here for us to come back.`,
          `${where}。通りがけ順では、左部分木をすべて回り終えるまで ${x.key} を出力できません。そこでまず左の ${x.left.key} へ進み、${x.key} はここで私たちの帰りを待ちます。`));
      } else if (x.left || x.right) {
        snap(x.left ? 6 : 9, V.L(
          `${where}。後序走訪要等左右兩棵子樹都走完，最後才輸出自己，所以 ${x.key} 先在這裡等著，我們往${x.left ? '左' : '右'}走到 ${(x.left || x.right).key}。`,
          `${where}. A postorder traversal waits until both subtrees are finished before it outputs the node itself, so ${x.key} waits here while we go ${x.left ? 'left' : 'right'} to ${(x.left || x.right).key}.`,
          `${where}。帰りがけ順では、左右両方の部分木を回り終えてから最後に自分を出力するので、${x.key} はここで待ち、私たちは${x.left ? '左' : '右'}の ${(x.left || x.right).key} へ進みます。`));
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
          ? V.L(
            `左子樹走完了，回到 ${x.key}，輸出它（${rank()}）。左子樹裡的數字都比 ${x.key} 小，它們剛好都已經先輸出了。`,
            `The left subtree is done, so we're back at ${x.key} and output it (${rank()}). Every number in the left subtree is smaller than ${x.key}, and every one of them has already been output.`,
            `左部分木を回り終えたので ${x.key} に戻り、出力します（${rank()}）。左部分木の数はどれも ${x.key} より小さく、ちょうどすべて先に出力されています。`)
          : V.L(
            `${where}。${x.key} 沒有左子樹，所以可以馬上輸出它（${rank()}）。`,
            `${where}. ${x.key} has no left subtree, so we can output it right away (${rank()}).`,
            `${where}。${x.key} には左部分木がないので、すぐに出力できます（${rank()}）。`), true);
      }
      if (x.right) {
        if (order === 'post' && x.left) snap(9, V.L(
          `${x.key} 的左子樹走完了，但後序還要等右子樹，所以往右走到 ${x.right.key}。`,
          `The left subtree of ${x.key} is done, but postorder still has to wait for the right subtree, so we go right to ${x.right.key}.`,
          `${x.key} の左部分木は回り終えましたが、帰りがけ順では右部分木も待たなければならないので、右の ${x.right.key} へ進みます。`));
        stack.add(x);
        walk(x.right, { side: 'R' });
        stack.delete(x);
        cur = x;
      }
      if (order === 'post') {
        emit(x);
        snap(11, x.left || x.right
          ? V.L(
            `${x.key} 的子樹全部走完了，現在才輸出 ${x.key}（${rank()}）。`,
            `All of ${x.key}'s subtrees are done, and only now do we output ${x.key} (${rank()}).`,
            `${x.key} の部分木をすべて回り終えたので、ここでやっと ${x.key} を出力します（${rank()}）。`)
          : V.L(
            `${where}。${x.key} 是葉子，沒有子樹要等，直接輸出它（${rank()}）。`,
            `${where}. ${x.key} is a leaf with no subtrees to wait for, so we output it right away (${rank()}).`,
            `${where}。${x.key} は葉で、待つべき部分木がないので、すぐに出力します（${rank()}）。`), true);
      }
    };
    walk(root, null);
    cur = null;
    const seq = out.join('、');
    const seqEn = out.join(', ');
    const ending = V.L({
      in: `輸出的順序是 ${seq}，剛好由小到大排好！這就是二元搜尋樹最重要的性質：中序走訪一定會得到排好的順序。`,
      pre: `輸出的順序是 ${seq}。前序的第一個一定是根；如果照這個順序把數字重新插入一棵空樹，會長出一模一樣的樹，所以前序很適合拿來「備份」一棵樹的形狀。`,
      post: `輸出的順序是 ${seq}。後序的最後一個一定是根；「孩子先處理完，自己再處理」的工作，例如計算子樹大小、釋放整棵樹的記憶體，用的都是後序。`,
    }[order], {
      in: `The output order is ${seqEn}, sorted from smallest to largest! This is the most important property of a binary search tree: an inorder traversal always gives you the keys in sorted order.`,
      pre: `The output order is ${seqEn}. In preorder the first key is always the root. If you insert the numbers into an empty tree in this order, you grow exactly the same tree, so preorder is a handy way to "back up" the shape of a tree.`,
      post: `The output order is ${seqEn}. In postorder the last key is always the root. Jobs of the form "finish the children first, then handle yourself", such as computing subtree sizes or freeing the memory of a whole tree, all use postorder.`,
    }[order], {
      in: `出力の順番は ${seq} で、ちょうど小さい順に並んでいます！これが二分探索木のいちばん大切な性質です。通りがけ順で走査すると、必ずソートされた順番が得られます。`,
      pre: `出力の順番は ${seq} です。行きがけ順の最初は必ず根です。この順番で数を空の木に挿入し直すと、まったく同じ木ができるので、行きがけ順は木の形を「バックアップ」するのに向いています。`,
      post: `出力の順番は ${seq} です。帰りがけ順の最後は必ず根です。部分木の大きさを数える、木全体のメモリを解放する、といった「子を先に片付けてから自分を処理する」仕事には、帰りがけ順が使われます。`,
    }[order]);
    snap(0, V.L(
      `${ORDER_NAME[order]}走訪完成，每個節點剛好被輸出一次，總共花 O(n) 的時間。${ending}`,
      `The ${ORDER_EN[order]} traversal is complete. Each node was output exactly once, so the whole walk takes O(n) time. ${ending}`,
      `${ORDER_JA[order]}の走査が終わりました。どのノードもちょうど 1 回ずつ出力されたので、全体で O(n) の時間です。${ending}`));
    return F;
  }

  function setupTraversal(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, [
      ['current', V.L('正在拜訪的節點', 'Node being visited', '訪問中のノード')],
      ['frontier', V.L('等著我們回來的祖先', 'Ancestors waiting for us to return', '帰りを待っている祖先')],
      ['visited', V.L('已經輸出（小字是第幾個）', 'Already output (small number = its position)', '出力済み（小さな数字は何番目か）')],
      ['key', V.L('剛剛輸出的數字', 'Number just output', '今出力した数')],
    ]);
    const drawTree = V.tree(top, { binary: true, label: V.L('一棵二元搜尋樹', 'A binary search tree', '二分探索木') });
    const drawCells = V.cells(bottom, { indexBase: 1 });
    const player = new V.Player(fig, (f) => { drawTree(f); drawCells(f); });
    let order = 'in';
    let root = build(balancedOrder([12, 25, 31, 40, 47, 58, 66, 73, 89]));
    const run = () => player.load(traversalFrames(root, order));
    player.extra.append(
      V.button(V.L('中序走訪', 'Inorder', '通りがけ順'), () => { order = 'in'; run(); }),
      V.button(V.L('前序走訪', 'Preorder', '行きがけ順'), () => { order = 'pre'; run(); }),
      V.button(V.L('後序走訪', 'Postorder', '帰りがけ順'), () => { order = 'post'; run(); }),
      V.button(V.L('換一棵隨機的樹', 'New random tree', 'ランダムな木に取り替える'), () => { root = randomTree(V.narrow() ? 7 : V.rand(8, 10), 3); run(); }),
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
    F.push({ a: null, b: null, msg: V.L(
      `我們準備了 1 到 ${n} 這 ${n} 個數字，分成兩種順序插入兩棵空的二元搜尋樹。上面那棵照著由小到大的順序插入；下面那棵照著打亂後的順序插入：${shuffled.join('、')}。`,
      `We have the ${n} numbers from 1 to ${n}, and we'll insert them into two empty binary search trees in two different orders. The top tree gets them in increasing order; the bottom tree gets them in this shuffled order: ${shuffled.join(', ')}.`,
      `1 から ${n} までの ${n} 個の数を用意して、2 通りの順番で 2 つの空の二分探索木に挿入します。上の木には小さい順に、下の木にはシャッフルした順番（${shuffled.join('、')}）で挿入します。`) });
    for (let i = 0; i < n; i++) {
      const a = i + 1, b = shuffled[i];
      A = plainInsert(A, a);
      B = plainInsert(B, b);
      const da = depthOf(A, a), db = depthOf(B, b);
      const msg = i === 0
        ? V.L(
          `第 1 個數字：上面插入 ${a}、下面插入 ${b}，它們各自成為自己那棵樹的根節點。`,
          `Number 1: the top tree gets ${a} and the bottom tree gets ${b}. Each one becomes the root of its own tree.`,
          `1 個目の数です。上に ${a}、下に ${b} を挿入すると、それぞれが自分の木の根になります。`)
        : V.L(
          `第 ${i + 1} 個數字。上面插入 ${a}：它比樹裡每一個數字都大，只能一路往右走，掛在第 ${da} 層。下面插入 ${b}，掛在第 ${db} 層。目前的高度：上面 ${heightOf(A)}，下面 ${heightOf(B)}。`,
          `Number ${i + 1}. The top tree gets ${a}: it's larger than every number already there, so it can only keep going right, and it lands at depth ${da}. The bottom tree gets ${b}, which lands at depth ${db}. Heights so far: top ${heightOf(A)}, bottom ${heightOf(B)}.`,
          `${i + 1} 個目の数です。上には ${a} を挿入します。木のどの数よりも大きいので右へ進むしかなく、深さ ${da} の位置に付きます。下には ${b} を挿入し、深さ ${db} の位置に付きます。今の高さは、上が ${heightOf(A)}、下が ${heightOf(B)} です。`);
      F.push({
        a: view(A, { node: { [a]: 'key' }, edge: pathEdges(A, a) }),
        b: view(B, { node: { [b]: 'key' }, edge: pathEdges(B, b) }),
        msg,
      });
    }
    const small = experiment(n, 1000), big = experiment(1000, 200);
    F.push({
      a: view(A), b: view(B),
      msg: V.L(
        `${n} 個數字都放好了。排好的順序讓樹長成一條往右下斜的鏈，高度是 ${n - 1}，搜尋最壞要比較 ${n} 次；`
        + (heightOf(B) < n - 1 ? `打亂的順序，高度只有 ${heightOf(B)}。` : '這次打亂的順序運氣很差，剛好也長成了一條鏈（這種事發生的機率非常小）。')
        + `多做幾次實驗會更清楚：把 ${n} 個數字隨機打亂再插入，重複 1000 次，平均高度大約是 ${small.avg.toFixed(1)}，1000 次裡最高的一次是 ${small.worst}。`
        + `數字越多，差距越驚人：1000 個數字隨機插入，平均高度大約只有 ${Math.round(big.avg)}（log₂ 1000 大約是 10），排好的順序卻是 999。`,
        `All ${n} numbers are in place. The sorted order made the tree grow into a chain slanting down to the right, with height ${n - 1}, so a search may need ${enCount(n, 'comparison')} in the worst case. `
        + (heightOf(B) < n - 1 ? `The shuffled order gave a height of only ${heightOf(B)}. ` : 'This time the shuffled order was very unlucky and also happened to form a chain (the chance of that is tiny). ')
        + `Repeating the experiment makes it clearer: shuffle the ${n} numbers and insert them, 1000 times over, and the average height comes out around ${small.avg.toFixed(1)}, with the tallest of the 1000 trees at ${small.worst}. `
        + `The more numbers you have, the more striking the gap: insert 1000 numbers in random order and the average height is only about ${Math.round(big.avg)} (log₂ 1000 is about 10), while the sorted order gives 999.`,
        `${n} 個の数をすべて入れ終えました。小さい順に入れた木は右下へ伸びる 1 本の鎖になり、高さは ${n - 1}、探索には最悪 ${n} 回の比較が必要です。`
        + (heightOf(B) < n - 1 ? `シャッフルした順番では、高さはたったの ${heightOf(B)} です。` : '今回はシャッフルした順番の運がとても悪く、たまたまこちらも鎖になってしまいました（こうなる確率はとても小さいです）。')
        + `実験を何度も繰り返すと、もっとはっきりします。${n} 個の数をランダムに並べ替えて挿入するのを 1000 回繰り返すと、平均の高さはおよそ ${small.avg.toFixed(1)}、1000 回のうち最も高かったのは ${small.worst} でした。`
        + `数が多いほど差は驚くほど大きくなります。1000 個の数をランダムな順番で挿入すると、平均の高さはおよそ ${Math.round(big.avg)} しかありません（log₂ 1000 はおよそ 10）が、小さい順に入れると 999 になります。`),
    });
    return F;
  }

  function setupHeight(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const capA = V.el('p', 'viz-caption', V.L('上：依照由小到大的順序插入', 'Top: inserted in increasing order', '上：小さい順に挿入'));
    const capB = V.el('p', 'viz-caption', V.L('下：依照打亂後的順序插入', 'Bottom: inserted in shuffled order', '下：シャッフルした順に挿入'));
    const divA = V.el('div'), divB = V.el('div');
    stage.replaceChildren(capA, divA, capB, divB);
    V.legend(fig, [['key', V.L('剛剛插入的數字（連到它的邊是它走過的路）', 'Number just inserted (the highlighted edges are the path it took)', '今挿入した数（そこへ続く辺は通ってきた道）')]]);
    const opts = { binary: true, gapX: 40, gapY: 46, r: 17, empty: V.L('（還沒有任何節點）', '(no nodes yet)', '（まだノードがありません）') };
    const drawA = V.tree(divA, { ...opts, label: V.L('依照排好的順序插入所長成的樹', 'The tree grown by inserting in sorted order', 'ソート済みの順に挿入してできた木') });
    const drawB = V.tree(divB, { ...opts, label: V.L('依照打亂的順序插入所長成的樹', 'The tree grown by inserting in shuffled order', 'シャッフルした順に挿入してできた木') });
    const player = new V.Player(fig, (f) => { drawA({ tree: f.a }); drawB({ tree: f.b }); });
    let n = V.narrow() ? 8 : 10;
    const select = V.el('select');
    [6, 8, 10, 12].forEach((k) => {
      const o = V.el('option', null, V.L(`${k} 個`, `${k} numbers`, `${k} 個`));
      o.value = String(k);
      select.append(o);
    });
    select.value = String(n);
    const run = () => player.load(heightFrames(n, V.shuffle(V.span(1, n))));
    select.addEventListener('change', () => { n = Number(select.value) || 10; run(); });
    player.extra.append(V.field(V.L('數字個數', 'How many numbers', '数の個数'), select), V.button(V.L('換一組打亂的順序', 'Reshuffle', '別の順番にシャッフル'), run));
    run();
  }

  V.register('ch12-bst-ops', setupOps, opsSelftest);
  V.register('ch12-bst-traversal', setupTraversal, traversalSelftest);
  V.register('ch12-bst-height', setupHeight, () => [heightFrames(6, [4, 1, 6, 2, 5, 3]), heightFrames(1, [1]), heightFrames(10, [3, 9, 1, 7, 5, 10, 2, 8, 4, 6])]);
})();
