/*
 * 第 6 章 堆積排序：互動圖解
 *   ch06-heap            樹＋陣列同步顯示：往下調整（sift-down）、由下往上建堆、堆積排序
 *   ch06-priority-queue  優先佇列遊樂場：自己放數字進去、取出最大值、調高某個位置的值
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用：把陣列的前 size 個數字畫成一棵完全二元樹，下面再畫一排格子     */
  /* ------------------------------------------------------------------ */
  function toTree(arr, size, states, edges) {
    const make = (i) => {
      if (i >= size) return null;
      const l = make(2 * i + 1), r = make(2 * i + 2);
      const node = { label: String(arr[i]), cls: states[i] || '', sub: String(i), children: l || r ? [l, r] : [] };
      if (edges && edges[i]) node.edgeCls = edges[i];
      return node;
    };
    return make(0);
  }

  function heapView(fig, legendItems, emptyText) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, bottom);
    V.legend(fig, legendItems);
    const drawTree = V.tree(top, { binary: true, gapX: 44, gapY: 62, label: '堆積畫成樹的樣子，每個圓圈下方的小字是它在陣列裡的位置', empty: emptyText });
    const drawCells = V.cells(bottom);
    return (f) => {
      drawTree({ tree: toTree(f.arr, f.size, f.states || {}, f.edge) });
      drawCells({ cells: f.arr, states: f.states || {}, marks: f.marks || {} });
    };
  }

  /* ------------------------------------------------------------------ */
  /* 1. 建堆與堆積排序                                                   */
  /* ------------------------------------------------------------------ */
  // 行號（對應頁面上的 Python）：1 heap_sort、3 建堆迴圈、4 sift_down(i)、6 交換、7 sift_down(0)、
  // 8 sift_down 開頭、9 while、11 挑大孩子、13 停下、15 交換往下
  function heapSortFrames(input, full) {
    const a = input.slice(), n = a.length, F = [];
    let size = n, swaps = 0;
    const snap = (o) => {
      const states = {};
      for (let k = size; k < n; k++) states[k] = 'sorted';
      Object.assign(states, o.states || {});
      F.push({ arr: a.slice(), size, line: o.line, msg: o.msg, states, edge: o.edge || {}, marks: o.marks || {} });
    };

    let explained = false;
    const siftDown = (start, limit) => {
      let i = start;
      const first = !explained;
      explained = true;
      if (first) snap({ line: 8, states: { [i]: 'current' }, marks: { [i]: 'i' }, msg: `往下調整（sift_down）的規則只有一條：如果 ${a[i]} 比某個孩子小，就和「比較大的那個孩子」交換，然後在新的位置繼續檢查，直到不用再換為止。` });
      while (2 * i + 1 < limit) {
        const l = 2 * i + 1, r = 2 * i + 2;
        const hasR = r < limit;
        const c = hasR && a[r] > a[l] ? r : l;
        const st = { [i]: 'current', [l]: 'compare' };
        const ed = { [l]: 'active' };
        if (hasR) { st[r] = 'compare'; ed[r] = 'active'; }
        const why = first && i === start ? '只需要和比較大的那個比，因為換上來的數字，也必須當得起另一個孩子的父母。' : '';
        snap({
          line: 11, states: st, edge: ed, marks: { [i]: 'i', [c]: 'c' },
          msg: hasR
            ? `${a[i]} 的兩個孩子是 ${a[l]}（位置 ${l}）和 ${a[r]}（位置 ${r}），比較大的是 ${a[c]}。${why}`
            : `${a[i]} 只有一個孩子 ${a[l]}（位置 ${l}），那就和它比較。`,
        });
        if (a[c] <= a[i]) {
          snap({ line: 13, states: { [i]: 'good', [c]: 'good' }, msg: `${a[i]} 不比孩子 ${a[c]} 小，這裡已經符合最大堆積的規則，可以停下來了。${first ? '再下面的子樹本來就整理好了，不用再看。' : ''}` });
          return;
        }
        const small = a[i], big = a[c];
        [a[i], a[c]] = [a[c], a[i]];
        swaps++;
        snap({ line: 15, states: { [i]: 'swap', [c]: 'swap' }, edge: { [c]: 'active' }, msg: `${small} 比它的孩子 ${big} 小，違反了最大堆積的規則，所以兩個交換：${big} 升上來當父母，${small} 往下移到位置 ${c}。` });
        i = c;
      }
      snap({ line: 9, states: { [i]: 'good' }, msg: `${a[i]} 來到位置 ${i}，這裡已經沒有孩子了（它是一片葉子），就停在這裡。` });
    };

    const last = Math.floor(n / 2) - 1;
    snap({ line: 1, msg: `這是一排還沒整理過的 ${n} 個數字。上面是把它們看成一棵樹的樣子：位置 k 的孩子在 2k + 1 和 2k + 2，下面則是它們真正存放的陣列。` });
    if (n <= 1) {
      size = 0;
      snap({ line: 0, msg: n ? '只有一個數字，它自己就是一個最大堆積，也已經排好了。' : '沒有數字需要整理。' });
      return F;
    }
    snap({ line: 3, marks: { [last]: '起點' }, msg: `建堆要由下往上做。位置 ${last + 1} 以後的數字都是葉子，自己一個人就是合格的堆積，所以從最後一個有孩子的位置 ${last} 開始。` });
    for (let i = last; i >= 0; i--) {
      snap({ line: 4, states: { [i]: 'current' }, marks: { [i]: 'i' }, msg: `輪到位置 ${i} 的 ${a[i]}。它下面的子樹都已經整理好了，現在只要把 ${a[i]} 往下調整到對的地方。` });
      siftDown(i, n);
    }
    snap({ line: 4, states: { 0: 'pivot' }, msg: `建堆完成，${swaps ? `總共只交換了 ${swaps} 次` : '一次交換都不需要'}。現在每個父母都不比自己的孩子小，最大的 ${a[0]} 站在樹根，也就是位置 0。` });
    if (!full) {
      snap({ line: 0, states: { 0: 'pivot' }, msg: `這就是一個最大堆積。注意它不一定完全排好（同一層的數字之間，或是兄弟之間，並沒有規定誰大誰小），但「誰最大」已經一眼就看得出來了。可以切換成「完整的堆積排序」，看看接下來怎麼用它排序。` });
      return F;
    }
    for (let end = n - 1; end >= 1; end--) {
      const top = a[0], low = a[end];
      snap({ line: 6, states: { 0: 'pivot', [end]: 'compare' }, msg: `堆積裡最大的是樹根的 ${top}。把它和堆積的最後一格（位置 ${end} 的 ${low}）交換，${top} 就能放到它最終的位置。` });
      [a[0], a[end]] = [a[end], a[0]];
      size = end;
      snap({ line: 7, states: { 0: 'current' }, msg: end > 1 ? `${top} 已經就位，堆積縮小成 ${end} 個數字。新的樹根 ${low} 可能太小了，需要把它往下調整。` : `${top} 已經就位。堆積只剩下 ${low} 一個數字，它就是最小的。` });
      if (end > 1) siftDown(0, end);
    }
    size = 0;
    snap({ line: 0, msg: `排序完成！每一輪都把當下最大的數字從樹根拿出來，放到陣列後面，所以結果是由小到大：${a.join(', ')}。整個過程只用了原本的陣列，沒有借額外的空間。` });
    return F;
  }

  function distinctRandom(n, lo, hi) {
    const s = new Set();
    while (s.size < n) s.add(V.rand(lo, hi));
    return [...s];
  }

  function setupHeap(fig) {
    const render = heapView(fig, [
      ['current', '正在往下調整的數字'], ['compare', '正在比較的孩子'], ['swap', '剛剛交換'],
      ['good', '符合規則，停下來'], ['pivot', '目前最大（樹根）'], ['sorted', '已經排好、離開堆積'],
    ], '（堆積已經空了）');
    const player = new V.Player(fig, render);
    const mode = V.el('select');
    [['full', '完整的堆積排序'], ['build', '只看建堆']].forEach(([v, t]) => { const o = V.el('option', null, t); o.value = v; mode.append(o); });
    const size = () => (V.narrow() ? 7 : 10);
    let data = distinctRandom(size(), 1, 60);
    const run = () => player.load(heapSortFrames(data, mode.value === 'full'));
    mode.addEventListener('change', run);
    player.extra.append(
      V.field('想看', mode),
      V.button('換一組隨機數字', () => { data = distinctRandom(size(), 1, 60); run(); }),
      V.button('由小到大（建堆最辛苦）', () => { data = distinctRandom(size(), 1, 60).sort((x, y) => x - y); run(); }),
      V.button('由大到小（本來就是堆積）', () => { data = distinctRandom(size(), 1, 60).sort((x, y) => y - x); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 優先佇列遊樂場                                                   */
  /* ------------------------------------------------------------------ */
  const CAP = 15;
  // 行號（對應頁面上的 Python）：1 heap_push、2 放到最後、5 float_up 的 while、7 往上換、10 空的、12 拿樹根、
  // 15 最後一個搬上來、16 sift_down、17 回傳、18 increase_key、19 改值
  function floatUp(h, k, F, snap, line) {
    while (k > 0) {
      const p = (k - 1) >> 1;
      if (h[k] <= h[p]) {
        snap({ line: 5, states: { [k]: 'good', [p]: 'good' }, edge: { [k]: 'active' }, msg: `${h[k]} 不比父母 ${h[p]}（位置 ${p}）大，已經站在對的位置上，不用再往上了。` });
        return k;
      }
      snap({ line: 5, states: { [k]: 'key', [p]: 'compare' }, edge: { [k]: 'active' }, msg: `${h[k]} 比它的父母 ${h[p]}（位置 ${p}）大，違反了最大堆積的規則，要往上換。` });
      const v = h[k];
      [h[k], h[p]] = [h[p], h[k]];
      snap({ line, states: { [p]: 'swap', [k]: 'swap' }, msg: `交換之後，${v} 升到位置 ${p}，${h[k]} 降到位置 ${k}。` });
      k = p;
    }
    snap({ line: 5, states: { 0: 'pivot' }, msg: `${h[0]} 一路升到了樹根，它就是目前最大的數字。` });
    return 0;
  }

  function pqFrames(heap, op, x, pos) {
    const h = heap.slice(), F = [];
    const snap = (o) => F.push({ arr: h.slice(), size: h.length, line: o.line, msg: o.msg, states: o.states || {}, edge: o.edge || {}, marks: o.marks || {} });
    if (op === 'insert') {
      if (h.length >= CAP) {
        snap({ line: 1, msg: `為了讓畫面看得清楚，這裡最多放 ${CAP} 個數字。先取出幾個，再放新的進來吧。` });
        return { frames: F, heap: h };
      }
      h.push(x);
      const k = h.length - 1;
      snap({ line: 2, states: { [k]: 'key' }, marks: { [k]: '新' }, msg: k === 0 ? `堆積原本是空的，${x} 放進位置 0，自己就是樹根。` : `先把 ${x} 放到陣列的最後面（位置 ${k}），也就是樹最底層、最左邊的空位。這樣樹的形狀還是完整的，只是大小關係可能不對。` });
      if (k > 0) floatUp(h, k, F, snap, 7);
      snap({ line: 0, msg: `放好了！堆積裡現在有 ${h.length} 個數字，最大的是 ${h[0]}。往上浮最多只會經過樹的高度那麼多層，所以只要 O(log n)。` });
      return { frames: F, heap: h };
    }
    if (op === 'extract') {
      if (!h.length) {
        snap({ line: 10, msg: '堆積是空的，沒有東西可以取出。先放幾個數字進去吧。' });
        return { frames: F, heap: h };
      }
      const top = h[0];
      snap({ line: 12, states: { 0: 'pivot' }, msg: `最大的數字一定在樹根：${top}。把它拿出來。` });
      const last = h.pop();
      if (!h.length) {
        snap({ line: 17, msg: `拿走 ${top} 之後，堆積就空了。取出的最大值是 ${top}。` });
        return { frames: F, heap: h };
      }
      h[0] = last;
      snap({ line: 15, states: { 0: 'current' }, msg: `樹根空出來了。把陣列最後一個數字 ${last} 搬到樹根，陣列縮短一格，樹的形狀就保持完整。不過 ${last} 多半太小，要往下調整。` });
      let i = 0;
      const n = h.length;
      while (2 * i + 1 < n) {
        const l = 2 * i + 1, r = 2 * i + 2;
        const c = r < n && h[r] > h[l] ? r : l;
        const st = { [i]: 'current', [l]: 'compare' };
        if (r < n) st[r] = 'compare';
        if (h[c] <= h[i]) {
          snap({ line: 16, states: { [i]: 'good', [c]: 'good' }, msg: `${h[i]} 不比較大的孩子 ${h[c]} 小，已經符合規則，停下來。` });
          break;
        }
        snap({ line: 16, states: st, edge: { [c]: 'active' }, msg: `${h[i]} 的孩子裡比較大的是 ${h[c]}（位置 ${c}），而 ${h[i]} 比它小，所以要交換。` });
        const v = h[i];
        [h[i], h[c]] = [h[c], h[i]];
        snap({ line: 16, states: { [i]: 'swap', [c]: 'swap' }, msg: `${v} 往下移到位置 ${c}，${h[i]} 升到位置 ${i}。` });
        i = c;
      }
      snap({ line: 17, states: { 0: 'pivot' }, msg: `取出的最大值是 ${top}。堆積重新整理好了，現在最大的是 ${h[0]}，還剩 ${h.length} 個數字。` });
      return { frames: F, heap: h };
    }
    // IncreaseKey
    if (!(pos >= 0 && pos < h.length)) {
      snap({ line: 18, msg: h.length ? `位置要在 0 到 ${h.length - 1} 之間喔。看看下面陣列格子底下的小數字，挑一個位置再試一次。` : '堆積是空的，沒有位置可以調整。' });
      return { frames: F, heap: h };
    }
    const old = h[pos];
    if (x < old) {
      snap({ line: 18, states: { [pos]: 'bad' }, msg: `位置 ${pos} 原本是 ${old}，新的值 ${x} 比較小，這不是「調高」。調低的話要改成往下調整，這個按鈕只示範調高的情況。` });
      return { frames: F, heap: h };
    }
    h[pos] = x;
    snap({ line: 19, states: { [pos]: 'key' }, msg: `把位置 ${pos} 的 ${old} 調高成 ${x}。它下面的孩子本來就不比 ${old} 大，當然也不比 ${x} 大；唯一可能出問題的，是它和上面父母的關係。` });
    if (pos > 0) floatUp(h, pos, F, snap, 7);
    snap({ line: 0, msg: `調整完成！就像 heap_push 的後半段一樣，交給 float_up 往上浮就好，最多 O(log n) 步。現在最大的是 ${h[0]}。` });
    return { frames: F, heap: h };
  }

  function heapify(list) {
    const h = list.slice(), n = h.length;
    for (let s = (n >> 1) - 1; s >= 0; s--) {
      let i = s;
      while (2 * i + 1 < n) {
        let c = 2 * i + 1;
        if (c + 1 < n && h[c + 1] > h[c]) c++;
        if (h[c] <= h[i]) break;
        [h[i], h[c]] = [h[c], h[i]];
        i = c;
      }
    }
    return h;
  }

  function introFrame(h) {
    return [{ arr: h.slice(), size: h.length, line: 0, states: h.length ? { 0: 'pivot' } : {}, edge: {}, marks: {},
      msg: h.length
        ? `這是一個已經整理好的最大堆積，裡面有 ${h.length} 個數字，最大的 ${h[0]} 在樹根。試著放一個數字進去、取出最大值，或是把某個位置的值調高，看看它怎麼重新整理自己。`
        : '堆積現在是空的。在「數字」欄填一個數字，按「放進去」試試看。' }];
  }

  function setupPq(fig) {
    const render = heapView(fig, [
      ['key', '剛放進來或剛調高的數字'], ['compare', '正在比較'], ['current', '正在往下調整'],
      ['swap', '剛剛交換'], ['good', '符合規則，停下來'], ['pivot', '目前最大（樹根）'],
    ], '（堆積是空的）');
    const player = new V.Player(fig, render, { speed: 2 });
    let heap = heapify(distinctRandom(6, 10, 90));
    const num = V.el('input');
    num.type = 'number'; num.min = '1'; num.max = '99'; num.value = String(V.rand(10, 99));
    const pos = V.el('input');
    pos.type = 'number'; pos.min = '0'; pos.max = String(CAP - 1); pos.value = '3';
    const read = (input, fallback) => { const v = parseInt(input.value, 10); return Number.isNaN(v) ? fallback : v; };
    const act = (op, x, p) => {
      const out = pqFrames(heap, op, x, p);
      heap = out.heap;
      player.load(out.frames);
      if (out.frames.length > 1) player.play();
    };
    player.extra.append(
      V.field('數字', num),
      V.button('放進去（Insert）', () => {
        const x = Math.max(1, Math.min(99, read(num, V.rand(1, 99))));
        num.value = String(x);
        act('insert', x);
      }),
      V.button('取出最大值（ExtractMax）', () => act('extract')),
      V.button('隨機放一個', () => { const x = V.rand(1, 99); num.value = String(x); act('insert', x); }),
      V.field('位置', pos),
      V.button('把這個位置調高成上面的數字', () => act('increase', Math.max(1, Math.min(99, read(num, 50))), read(pos, -1))),
      V.button('換一個新的堆積', () => { heap = heapify(distinctRandom(6, 10, 90)); player.load(introFrame(heap)); }),
    );
    player.load(introFrame(heap));
  }

  function pqSelftest() {
    const lists = [];
    let h = [];
    [40, 70, 20, 90, 65, 10, 85].forEach((x) => { const o = pqFrames(h, 'insert', x); h = o.heap; lists.push(o.frames); });
    let o = pqFrames(h, 'increase', 95, 5); h = o.heap; lists.push(o.frames);
    lists.push(pqFrames(h, 'increase', 1, 2).frames);
    lists.push(pqFrames(h, 'increase', 50, 99).frames);
    const out = [];
    while (h.length) { o = pqFrames(h, 'extract'); h = o.heap; lists.push(o.frames); out.push(o.frames[0].arr[0]); }
    if (out.join() !== [...out].sort((x, y) => y - x).join() || out.length !== 7 || out[0] !== 95) {
      throw new Error('ExtractMax 取出的順序不是由大到小：' + out.join());
    }
    lists.push(pqFrames([], 'extract').frames);
    const full = heapify([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]);
    lists.push(pqFrames(full, 'insert', 99).frames);
    lists.push(introFrame([]), introFrame(heapify([3, 9, 4])));
    return lists;
  }

  function heapSelftest() {
    const lists = [heapSortFrames([5, 13, 2, 25, 7, 17, 20, 8, 4], true), heapSortFrames([9, 8, 7, 6], false),
      heapSortFrames([1, 2, 3, 4, 5, 6, 7], true), heapSortFrames([3, 3, 1], true), heapSortFrames([4], true), heapSortFrames([2, 1], true)];
    lists.forEach((F) => {
      const last = F[F.length - 1];
      if (last.size === 0) {
        for (let k = 1; k < last.arr.length; k++) if (last.arr[k - 1] > last.arr[k]) throw new Error('堆積排序的結果沒有排好：' + last.arr.join());
      }
    });
    return lists;
  }

  V.register('ch06-heap', setupHeap, heapSelftest);
  V.register('ch06-priority-queue', setupPq, pqSelftest);
})();
