/*
 * 第 18 章　B 樹
 *   ch18-btree-insert  插入：往下走的路上，先把滿的節點分裂（t = 2 或 t = 3）
 *   ch18-btree-search  搜尋：每走到一個節點，就是一次磁碟讀取
 *   ch18-btree-height  高度計算器：同樣的資料量，B 樹和二元搜尋樹各要讀幾次磁碟
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  // 英文的單複數與序數：1 key、2 keys；1st、2nd、3rd、4th
  const enCount = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
  const ordinal = (k) => {
    const a = Math.abs(k) % 100, b = a % 10;
    return `${k}${a >= 11 && a <= 13 ? 'th' : b === 1 ? 'st' : b === 2 ? 'nd' : b === 3 ? 'rd' : 'th'}`;
  };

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
    if (keys.length === 1) return V.L(`${k} 比 ${keys[0]} ${i === 0 ? '小' : '大'}`, `${k} is ${i === 0 ? 'smaller' : 'larger'} than ${keys[0]}`, `${k} は ${keys[0]} より${i === 0 ? '小さい' : '大きい'}`);
    if (i === 0) return V.L(`${k} 比最左邊的 ${keys[0]} 還小`, `${k} is smaller than the leftmost key, ${keys[0]}`, `${k} は左端の ${keys[0]} よりも小さい`);
    if (i === keys.length) return V.L(`${k} 比最右邊的 ${keys[keys.length - 1]} 還大`, `${k} is larger than the rightmost key, ${keys[keys.length - 1]}`, `${k} は右端の ${keys[keys.length - 1]} よりも大きい`);
    return V.L(`${k} 介於 ${keys[i - 1]} 和 ${keys[i]} 之間`, `${k} lies between ${keys[i - 1]} and ${keys[i]}`, `${k} は ${keys[i - 1]} と ${keys[i]} の間にある`);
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
      snap(15, V.L(
        `樹原本是空的，所以 ${k} 自己成為根節點，同時也是唯一的一片葉子。`,
        `The tree was empty, so ${k} becomes the root all by itself, and it's also the only leaf.`,
        `木は空だったので、${k} がそのまま根になり、同時にただ 1 つの葉にもなります。`), { [T.root.id]: 'key' });
      return true;
    }
    if (contains(T.root, k)) {
      snap(0, V.L(
        `${k} 已經在樹裡了。這個圖解裡的鍵都不重複，所以這一次就不再插入。`,
        `${k} is already in the tree. The keys in this demo are all distinct, so it won't be inserted again.`,
        `${k} はもう木の中にあります。この図解のキーはすべて異なるので、今回は挿入しません。`));
      return false;
    }
    snap(1, T.told
      ? V.L(`準備插入 ${k}，一樣從根節點開始往下走。`, `Getting ready to insert ${k}. As before, start at the root and walk down.`, `${k} を挿入します。今回も根から下りていきます。`)
      : V.L(
        `準備插入 ${k}。新的鍵最後一定會放進某一片葉子；往下走的路上，只要看到已經滿了的節點，就先把它分裂，確保待會兒一定有位置。`,
        `Getting ready to insert ${k}. A new key always ends up in some leaf. On the way down, whenever we meet a node that's already full, we split it first, so there's guaranteed to be room later.`,
        `${k} を挿入します。新しいキーは最後に必ずどこかの葉に入ります。下りる途中で満杯のノードに出会ったら先に分割しておくので、あとで必ず場所があります。`));
    T.told = true;
    if (isFull(T, T.root)) {
      const old = T.root;
      snap(3, V.L(
        `根節點「${lab(old)}」已經有 2t − 1 = ${cap} 個鍵，滿了。在往下走之前，先處理它。`,
        `The root "${lab(old)}" already has 2t − 1 = ${cap} keys, so it's full. Before walking down, deal with it first.`,
        `根「${lab(old)}」にはもう 2t − 1 = ${cap} 個のキーがあり、満杯です。下りる前に、まずこれを処理します。`), { [old.id]: 'compare' }, { [old.id]: V.L('已滿', 'full', '満杯') });
      const s = makeNode(T, false);
      s.kids = [old];
      T.root = s;
      const { median, y, z } = splitChild(T, s, 0);
      snap(6, V.L(
        `中位數 ${median} 往上成為新的根，左半「${lab(y)}」和右半「${lab(z)}」成為它的兩個孩子。樹因此長高了一層；因為是從最上面長高，所有葉子依然在同一層。`,
        `The median ${median} moves up to become the new root, and the left half "${lab(y)}" and right half "${lab(z)}" become its two children. The tree grows one level taller; since it grows from the very top, all the leaves stay on the same level.`,
        `中央値 ${median} が上がって新しい根になり、左半分「${lab(y)}」と右半分「${lab(z)}」がその 2 つの子になります。これで木は 1 段高くなりますが、いちばん上から伸びるので、葉はすべて同じ段のままです。`),
        { [s.id]: 'key', [y.id]: 'swap', [z.id]: 'swap' });
    }
    let x = T.root;
    const trail = {};
    while (!x.leaf) {
      let i = slot(x.keys, k);
      let c = x.kids[i];
      snap(9, V.L(
        `在「${lab(x)}」裡，${between(x.keys, k, i)}，所以應該往第 ${i + 1} 個孩子「${lab(c)}」走。`,
        `In "${lab(x)}", ${between(x.keys, k, i)}, so we head for the ${ordinal(i + 1)} child, "${lab(c)}".`,
        `「${lab(x)}」の中では、${between(x.keys, k, i)}ので、${i + 1} 番目の子「${lab(c)}」へ進みます。`),
        { [x.id]: 'current', [c.id]: 'compare' }, {}, Object.assign({}, trail, { [c.id]: 'active' }));
      if (isFull(T, c)) {
        snap(10, V.L(
          `這個孩子已經有 ${cap} 個鍵，滿了。先把它分裂再走下去：這樣就算更下面需要把鍵往上送，父節點「${lab(x)}」也一定還有空位。`,
          `This child already has ${cap} keys, so it's full. Split it before going down: that way, even if something further down has to push a key up, the parent "${lab(x)}" is sure to have room.`,
          `この子にはもう ${cap} 個のキーがあり、満杯です。下りる前に分割しておきます。こうすれば、もっと下でキーを上へ送ることになっても、親「${lab(x)}」には必ず空きがあります。`),
          { [x.id]: 'current', [c.id]: 'compare' }, { [c.id]: V.L('已滿', 'full', '満杯') }, trail);
        const { median, y, z } = splitChild(T, x, i);
        snap(11, V.L(
          `分裂完成：中位數 ${median} 搬進父節點，父節點變成「${lab(x)}」；左半「${lab(y)}」和右半「${lab(z)}」各有 t − 1 = ${t - 1} 個鍵，剛好符合最少鍵數的規定。`,
          `Split done: the median ${median} moves into the parent, which becomes "${lab(x)}". The left half "${lab(y)}" and the right half "${lab(z)}" each have t − 1 = ${enCount(t - 1, 'key')}, exactly the minimum allowed.`,
          `分割が終わりました。中央値 ${median} が親に移り、親は「${lab(x)}」になります。左半分「${lab(y)}」と右半分「${lab(z)}」はどちらも t − 1 = ${t - 1} 個のキーを持ち、最小キー数の決まりをちょうど満たしています。`),
          { [x.id]: 'current', [y.id]: 'swap', [z.id]: 'swap' }, {}, trail);
        if (k > median) i += 1;
        c = x.kids[i];
        trail[c.id] = 'path';
        snap(k > median ? 13 : 12, V.L(
          `${k} 比剛剛搬上來的 ${median} ${k > median ? '大，所以改往右半' : '小，所以往左半'}「${lab(c)}」走。`,
          `${k} is ${k > median ? 'larger' : 'smaller'} than ${median}, the key that just moved up, so we ${k > median ? 'switch to the right half' : 'go into the left half'}, "${lab(c)}".`,
          `${k} はいま上がってきた ${median} より${k > median ? '大きいので、右半分' : '小さいので、左半分'}「${lab(c)}」へ進みます。`),
          { [x.id]: 'visited', [c.id]: 'current' }, {}, trail);
      } else {
        trail[c.id] = 'path';
        snap(14, V.L(
          `「${lab(c)}」只有 ${c.keys.length} 個鍵，還沒滿，可以直接往下走。`,
          `"${lab(c)}" has only ${enCount(c.keys.length, 'key')} and isn't full, so we can go straight down.`,
          `「${lab(c)}」にはキーが ${c.keys.length} 個しかなく、まだ満杯ではないので、そのまま下りられます。`), { [x.id]: 'visited', [c.id]: 'current' }, {}, trail);
      }
      x = c;
    }
    const i = slot(x.keys, k);
    x.keys.splice(i, 0, k);
    snap(15, V.L(
      `到達葉子了。把 ${k} 依照大小放進去，葉子變成「${lab(x)}」，現在有 ${x.keys.length} 個鍵（最多可以放 ${cap} 個）。${x === T.root ? '' : '一路上滿的節點都先分裂過了，所以這裡一定放得下。'}`,
      `We've reached a leaf. Put ${k} in its sorted place: the leaf becomes "${lab(x)}" and now has ${enCount(x.keys.length, 'key')} (it can hold up to ${cap}).${x === T.root ? '' : ' Every full node along the way was split in advance, so there is guaranteed to be room here.'}`,
      `葉に着きました。${k} を大きさの順に入れると、葉は「${lab(x)}」になり、キーは ${x.keys.length} 個になりました（最大 ${cap} 個まで入ります）。${x === T.root ? '' : '途中の満杯のノードは先に分割してあるので、ここには必ず入ります。'}`),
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
    const ruleEn = `B-tree with t = ${t}: every node holds at most ${cap} keys (${2 * t} children), and every node except the root must have at least ${enCount(t - 1, 'key')}.`;
    const ruleJa = `t = ${t} の B 木です。どのノードもキーは最大 ${cap} 個（子は ${2 * t} 個）で、根以外のノードは少なくとも ${t - 1} 個のキーを持たなければなりません。`;
    if (!adds.length) {
      F.push({ tree: view(T.root, plain()), line: 0, msg: V.L(
        `這是一棵空的、${rule}在下面輸入一個數字，按「插入」就可以開始了。`,
        `This is an empty ${ruleEn} Type a number below and press "Insert" to get started.`,
        `これは空の ${ruleJa}下に数を入力して「挿入」を押すと始まります。`) });
      return { frames: F, tree: T };
    }
    if (!before.length) {
      F.push({ tree: null, line: 0, msg: V.L(
        `這是一棵空的、${rule}接下來依序插入 ${adds.join('、')}。`,
        `This is an empty ${ruleEn} Next, we'll insert ${adds.join(', ')} in that order.`,
        `これは空の ${ruleJa}これから ${adds.join('、')} を順に挿入します。`) });
    } else {
      F.push({ tree: view(T.root, plain()), line: 0, msg: V.L(
        `這是目前的樹，一棵 ${rule}接下來要插入 ${adds.join('、')}。`,
        `This is the current tree, a ${ruleEn} Next, we'll insert ${adds.join(', ')}.`,
        `これがいまの木で、${ruleJa}これから ${adds.join('、')} を挿入します。`) });
    }
    const added = adds.map((k) => insertKey(T, k, say));
    const s = stats(T);
    const dup = adds.length === 1 && added[0] === false;  // 重複的鍵沒有插入，結尾不能說「插入完成」
    const head = dup ? `${adds[0]} 本來就在樹裡，樹沒有改變。` : adds.length === 1 ? `${adds[0]} 插入完成。` : '全部插入完成。';
    F.push({
      tree: view(T.root, plain()),
      line: 0,
      msg: V.L(
        `${head}這棵樹現在有 ${s.keys} 個鍵、${s.nodes} 個節點，高度是 ${s.height}（從根走到葉子要經過 ${s.height} 條邊），而且所有葉子都在同一層。`,
        `${dup ? `${adds[0]} was already there, so the tree is unchanged.` : adds.length === 1 ? `${adds[0]} is in.` : 'All the insertions are done.'} The tree now has ${enCount(s.keys, 'key')} and ${enCount(s.nodes, 'node')}, and its height is ${s.height} (the path from the root to a leaf crosses ${enCount(s.height, 'edge')}). All the leaves are on the same level.`,
        `${dup ? `${adds[0]} はもともと木にあったので、木は変わっていません。` : adds.length === 1 ? `${adds[0]} の挿入が終わりました。` : 'すべての挿入が終わりました。'}この木にはいまキーが ${s.keys} 個、ノードが ${s.nodes} 個あり、高さは ${s.height}（根から葉までに通る辺は ${s.height} 本）です。葉はすべて同じ段にあります。`),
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
    snap(1, V.L(
      `要在這棵 t = ${t}、高度 ${h} 的 B 樹裡找 ${target}。想像每個節點都存在磁碟上的一個區塊裡：每走到一個節點，就要讀一次磁碟。我們來數數看總共要讀幾次。`,
      `We want to find ${target} in this B-tree with t = ${t} and height ${h}. Imagine every node is stored in its own block on disk: each time we reach a node, we have to read the disk once. Let's count how many reads it takes in total.`,
      `t = ${t}、高さ ${h} のこの B 木で ${target} を探します。各ノードはディスク上の 1 つのブロックに保存されていると考えてください。ノードに着くたびに、ディスクを 1 回読み込む必要があります。全部で何回読み込むか数えてみましょう。`));
    let x = T.root, reads = 0;
    while (x) {
      reads++;
      const i = slot(x.keys, target);
      const steps = [];
      for (let j = 0; j < i; j++) steps.push(`${target} > ${x.keys[j]}`);
      if (i < x.keys.length) steps.push(`${target} ${target === x.keys[i] ? '=' : '<'} ${x.keys[i]}`);
      cls[x.id] = 'current';
      sub[x.id] = V.L(`第 ${reads} 次讀取`, `read #${reads}`, `${reads} 回目の読み込み`);
      snap(3, V.L(
        `讀進節點「${lab(x)}」，這是第 ${reads} 次讀取磁碟。在記憶體裡由左往右比較：${steps.join('，')}${i === x.keys.length ? '，已經比完所有的鍵' : '，停下來'}。`,
        `Read in the node "${lab(x)}"; that's disk read #${reads}. Compare from left to right in memory: ${steps.join(', ')}${i === x.keys.length ? ', and that was the last key' : ', so stop here'}.`,
        `ノード「${lab(x)}」を読み込みました。ディスクの読み込みは ${reads} 回目です。メモリの中で左から順に比べます：${steps.join('、')}${i === x.keys.length ? '、これですべてのキーと比べ終わりました' : '、ここで止まります'}。`));
      if (i < x.keys.length && x.keys[i] === target) {
        cls[x.id] = 'found';
        snap(6, V.L(
          `找到了！${target} 就是這個節點的第 ${i + 1} 個鍵。總共只讀了 ${reads} 個區塊；節點裡的比較都在記憶體中進行，非常快。`,
          `Found it! ${target} is the ${ordinal(i + 1)} key in this node. We read only ${enCount(reads, 'block')} in total; the comparisons inside a node all happen in memory, which is very fast.`,
          `見つかりました！${target} はこのノードの ${i + 1} 番目のキーです。読み込んだブロックは全部で ${reads} 個だけです。ノードの中の比較はすべてメモリ上で行うので、とても速いです。`));
        return F;
      }
      if (x.leaf) {
        cls[x.id] = 'bad';
        snap(8, V.L(
          `這裡已經是葉子，沒有更下面的孩子可以找了，所以 ${target} 不在樹裡。我們讀了 ${reads} 個區塊就確定了這件事，剛好是樹高 ${h} 再加 1。`,
          `This is already a leaf, with no children below it to search, so ${target} isn't in the tree. Reading ${enCount(reads, 'block')} was enough to be sure, exactly the tree height ${h} plus 1.`,
          `ここはもう葉で、その下に探せる子はないので、${target} は木の中にありません。それを確かめるのに読んだブロックは ${reads} 個で、ちょうど木の高さ ${h} に 1 を足した数です。`));
        return F;
      }
      const c = x.kids[i];
      cls[x.id] = 'visited';
      edge[c.id] = 'path';
      snap(9, V.L(
        `${between(x.keys, target, i)}，所以如果 ${target} 在樹裡，它只可能在第 ${i + 1} 個孩子「${lab(c)}」底下。其他孩子整棵都不用看了。`,
        `${between(x.keys, target, i)}, so if ${target} is in the tree, it can only be under the ${ordinal(i + 1)} child, "${lab(c)}". None of the other children need to be looked at.`,
        `${between(x.keys, target, i)}ので、${target} が木の中にあるとすれば、${i + 1} 番目の子「${lab(c)}」の下にしかありえません。ほかの子は丸ごと見なくてかまいません。`), { [c.id]: 'compare' });
      x = c;
    }
    return F;
  }

  /* ------------------------------------------------------------------ */
  /* 高度計算器（純計算）                                                */
  /* ------------------------------------------------------------------ */
  const N_CHOICES = [1e3, 1e6, 1e9, 1e12];
  const N_NAMES = ['一千', '一百萬', '十億', '一兆'];
  const N_NAMES_EN = ['1,000', '1 million', '1 billion', '1 trillion'];
  const N_NAMES_JA = ['千', '百万', '十億', '一兆'];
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
    return v >= 1
      ? V.L(`約 ${Math.round(v * 10) / 10} 毫秒`, `about ${Math.round(v * 10) / 10} ms`, `約 ${Math.round(v * 10) / 10} ミリ秒`)
      : V.L(`約 ${Math.round(v * 1000)} 微秒`, `about ${Math.round(v * 1000)} µs`, `約 ${Math.round(v * 1000)} マイクロ秒`);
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
    return { sel, field: V.field(V.L('最小分支度', 'Minimum degree', '最小次数'), sel) };
  }

  function setupInsert(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { gapX: 50, gapY: 78, label: V.L('B 樹', 'B-tree', 'B 木'), empty: V.L('（空的 B 樹）', '(Empty B-tree)', '（空の B 木）') }), [
      ['current', V.L('目前所在的節點', 'Current node', 'いまいるノード')],
      ['compare', V.L('正在檢查的孩子', 'Child being checked', '調べている子')],
      ['swap', V.L('剛剛分裂出來的兩半', 'The two halves of a split', '分割でできた 2 つの半分')],
      ['key', V.L('剛剛放進鍵的節點', 'Node that just got a key', 'キーを入れたノード')],
    ]);
    const ts = tSelect(2);
    const num = numberField(V.L('要插入的數字', 'Number to insert', '挿入する数'), 42);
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
        player.load([{ tree: null, line: 0, msg: V.L(
          '請輸入 1 到 99 之間的整數，再按一次「插入」。',
          'Please enter a whole number from 1 to 99, then press "Insert" again.',
          '1 から 99 までの整数を入力してから、もう一度「挿入」を押してください。') }]);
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
      V.button(V.L('插入', 'Insert', '挿入'), insertOne),
      V.button(V.L('換一組隨機數字', 'New random numbers', 'ランダムな数に取り替える'), () => replay(randomKeys(count()))),
      V.button(V.L('由小到大依序插入', 'Insert in increasing order', '小さい順に挿入'), () => replay(V.span(1, count()).map((k) => k * 5))),
      V.button(V.L('清空', 'Clear', '空にする'), () => { keys = []; player.load(insertFrames(Number(ts.sel.value), [], []).frames); }),
    );
    replay([30, 10, 50, 20, 40, 60, 70, 25, 35, 80].slice(0, count()));
  }

  function setupSearch(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { gapX: 50, gapY: 80, label: V.L('B 樹的搜尋路徑', 'Search path in a B-tree', 'B 木の探索経路') }), [
      ['current', V.L('剛剛讀進來的節點', 'Node just read', 'いま読み込んだノード')],
      ['visited', V.L('已經讀過的節點', 'Nodes already read', '読み込み済みのノード')],
      ['compare', V.L('下一個要讀的節點', 'Next node to read', '次に読み込むノード')],
      ['found', V.L('找到了', 'Found', '見つかった')],
      ['bad', V.L('找到葉子還是沒有', 'Not there, even at a leaf', '葉まで探してもない')],
    ]);
    const ts = tSelect(2);
    const num = numberField(V.L('要找的數字', 'Number to find', '探す数'), 0);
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
      V.button(V.L('搜尋', 'Search', '探索'), run),
      V.button(V.L('換一棵樹', 'New tree', '木を取り替える'), () => { newTree(); num.input.value = String(keys[V.rand(0, keys.length - 1)]); run(); }),
      V.button(V.L('找一個不存在的數字', 'Find a number that isn\'t there', '木にない数を探す'), () => {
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
    N_CHOICES.forEach((n, k) => { const o = V.el('option', null, V.L(`${N_NAMES[k]}個鍵`, `${N_NAMES_EN[k]} keys`, `${N_NAMES_JA[k]}個のキー`)); o.value = String(k); nSel.append(o); });
    T_CHOICES.forEach((t) => { const o = V.el('option', null, `t = ${t}`); o.value = String(t); tSel.append(o); });
    nSel.value = '2';
    tSel.value = '512';
    const control = V.el('div', 'growth-control');
    control.append(V.field(V.L('資料量', 'Amount of data', 'データ量'), nSel), V.field(V.L('B 樹的最小分支度', 'B-tree minimum degree', 'B 木の最小次数'), tSel));
    const rows = [
      V.L('平衡二元樹', 'Balanced binary tree', '平衡二分木'),
      V.L('紅黑樹上限', 'Red-black tree (worst case)', '赤黒木の上限'),
      V.L('B 樹上限', 'B-tree (worst case)', 'B 木の上限'),
    ].map((name) => {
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
        rows[j].a.textContent = V.L(`最多讀 ${v} 次磁碟`, `At most ${enCount(v, 'disk read')}`, `ディスク読み込みは最大 ${v} 回`);
        rows[j].b.textContent = V.L(`傳統硬碟${readTime(v, 10)}，SSD ${readTime(v, 0.1)}`, `Hard drive: ${readTime(v, 10)}; SSD: ${readTime(v, 0.1)}`, `HDD で${readTime(v, 10)}、SSD で${readTime(v, 0.1)}`);
      });
      msg.textContent = heightMessage(k, t, r);
    };
    nSel.addEventListener('change', update);
    tSel.addEventListener('change', update);
    update();
  }

  /** k 是 N_CHOICES 的編號（0～3）。 */
  function heightMessage(k, t, r) {
    const name = N_NAMES[k];
    return V.L(
      `${name}個鍵時，完全平衡的二元搜尋樹也要走 ${r.perfect} 層；t = ${t} 的 B 樹高度最多是 ${r.h}，從根到葉子最多只讀 ${r.bReads} 個節點。` +
        (r.bReads <= 4 ? '實務上根節點和第二層通常一直放在記憶體裡，真正需要碰磁碟的次數還會更少。' : '試著把 t 調大，看看高度怎麼一下子變矮。'),
      `With ${N_NAMES_EN[k]} keys, even a perfectly balanced binary search tree needs ${r.perfect} levels; a B-tree with t = ${t} has a height of at most ${r.h}, so going from the root to a leaf reads at most ${enCount(r.bReads, 'node')}. ` +
        (r.bReads <= 4 ? 'In practice, the root and the second level usually stay in memory all the time, so the actual number of disk reads is even smaller.' : 'Try making t bigger and watch how quickly the height drops.'),
      `キーが${N_NAMES_JA[k]}個あると、完全に平衡な二分探索木でも ${r.perfect} 段たどる必要があります。t = ${t} の B 木なら高さは最大 ${r.h} で、根から葉まで読むノードは最大 ${r.bReads} 個だけです。` +
        (r.bReads <= 4 ? '実際には根と 2 段目はたいていずっとメモリに置かれているので、本当にディスクを読む回数はもっと少なくなります。' : 't を大きくして、高さが一気に低くなる様子を見てみましょう。'));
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
    const msgs = [heightMessage(2, 512, heightReport(1e9, 512)), heightMessage(0, 2, heightReport(1e3, 2))];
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
