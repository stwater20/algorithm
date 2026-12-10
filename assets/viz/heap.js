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
    const drawTree = V.tree(top, { binary: true, gapX: 44, gapY: 62, label: V.L('堆積畫成樹的樣子，每個圓圈下方的小字是它在陣列裡的位置', 'The heap drawn as a tree; the small number under each circle is its position in the array', 'ヒープを木の形で描いた図。各円の下の小さな数字は配列での位置です'), empty: emptyText });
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
      if (first) snap({ line: 8, states: { [i]: 'current' }, marks: { [i]: 'i' }, msg: V.L(`往下調整（sift_down）的規則只有一條：如果 ${a[i]} 比某個孩子小，就和「比較大的那個孩子」交換，然後在新的位置繼續檢查，直到不用再換為止。`, `Sift-down (sift_down) has just one rule: if ${a[i]} is smaller than one of its children, swap it with the larger child, then keep checking from the new position until no more swaps are needed.`, `下へ調整（sift_down）のルールはひとつだけです。${a[i]} がどちらかの子より小さければ「大きいほうの子」と交換し、新しい位置で同じ確認を続けます。交換が要らなくなったら終わりです。`) });
      while (2 * i + 1 < limit) {
        const l = 2 * i + 1, r = 2 * i + 2;
        const hasR = r < limit;
        const c = hasR && a[r] > a[l] ? r : l;
        const st = { [i]: 'current', [l]: 'compare' };
        const ed = { [l]: 'active' };
        if (hasR) { st[r] = 'compare'; ed[r] = 'active'; }
        const why = first && i === start ? V.L('只需要和比較大的那個比，因為換上來的數字，也必須當得起另一個孩子的父母。', ' We only compare with the larger one, because whichever number moves up must also be a fit parent for the other child.', '大きいほうとだけ比べれば十分です。上に来る数は、もう一方の子の親としてもふさわしくなければならないからです。') : '';
        snap({
          line: 11, states: st, edge: ed, marks: { [i]: 'i', [c]: 'c' },
          msg: hasR
            ? V.L(`${a[i]} 的兩個孩子是 ${a[l]}（位置 ${l}）和 ${a[r]}（位置 ${r}），比較大的是 ${a[c]}。${why}`, `The two children of ${a[i]} are ${a[l]} (position ${l}) and ${a[r]} (position ${r}); the larger is ${a[c]}.${why}`, `${a[i]} の 2 つの子は ${a[l]}（位置 ${l}）と ${a[r]}（位置 ${r}）で、大きいほうは ${a[c]} です。${why}`)
            : V.L(`${a[i]} 只有一個孩子 ${a[l]}（位置 ${l}），那就和它比較。`, `${a[i]} has only one child, ${a[l]} (position ${l}), so we compare with that one.`, `${a[i]} の子は ${a[l]}（位置 ${l}）だけなので、それと比べます。`),
        });
        if (a[c] <= a[i]) {
          snap({ line: 13, states: { [i]: 'good', [c]: 'good' }, msg: V.L(`${a[i]} 不比孩子 ${a[c]} 小，這裡已經符合最大堆積的規則，可以停下來了。${first ? '再下面的子樹本來就整理好了，不用再看。' : ''}`, `${a[i]} is not smaller than its child ${a[c]}, so the max-heap rule already holds here and we can stop.${first ? ' The subtrees further down were already in order, so there is no need to look at them.' : ''}`, `${a[i]} は子の ${a[c]} より小さくないので、ここはもう最大ヒープのルールを満たしています。ここで止めましょう。${first ? 'その下の部分木は最初から整っているので、見なくて大丈夫です。' : ''}`) });
          return;
        }
        const small = a[i], big = a[c];
        [a[i], a[c]] = [a[c], a[i]];
        swaps++;
        snap({ line: 15, states: { [i]: 'swap', [c]: 'swap' }, edge: { [c]: 'active' }, msg: V.L(`${small} 比它的孩子 ${big} 小，違反了最大堆積的規則，所以兩個交換：${big} 升上來當父母，${small} 往下移到位置 ${c}。`, `${small} is smaller than its child ${big}, which breaks the max-heap rule, so they swap: ${big} moves up to be the parent, and ${small} moves down to position ${c}.`, `${small} は子の ${big} より小さく、最大ヒープのルールに反しているので交換します。${big} が親に上がり、${small} は位置 ${c} へ下がります。`) });
        i = c;
      }
      snap({ line: 9, states: { [i]: 'good' }, msg: V.L(`${a[i]} 來到位置 ${i}，這裡已經沒有孩子了（它是一片葉子），就停在這裡。`, `${a[i]} has reached position ${i}. There are no children here (it is a leaf), so it stays put.`, `${a[i]} は位置 ${i} に来ました。ここにはもう子がない（葉です）ので、ここで止まります。`) });
    };

    const last = Math.floor(n / 2) - 1;
    snap({ line: 1, msg: V.L(`這是一排還沒整理過的 ${n} 個數字。上面是把它們看成一棵樹的樣子：位置 k 的孩子在 2k + 1 和 2k + 2，下面則是它們真正存放的陣列。`, `Here are ${n} numbers that haven't been organized yet. The top shows them viewed as a tree (the children of position k are at 2k + 1 and 2k + 2), and the bottom is the array where they are actually stored.`, `まだ整理していない ${n} 個の数が並んでいます。上はそれを木として見た姿（位置 k の子は 2k + 1 と 2k + 2）、下は実際に数を入れている配列です。`) });
    if (n <= 1) {
      size = 0;
      snap({ line: 0, msg: n ? V.L('只有一個數字，它自己就是一個最大堆積，也已經排好了。', 'There is only one number. On its own it is already a max-heap, and already sorted.', '数がひとつだけです。それだけで最大ヒープであり、もう並べ終わっています。') : V.L('沒有數字需要整理。', 'There are no numbers to organize.', '整理する数がありません。') });
      return F;
    }
    snap({ line: 3, marks: { [last]: V.L('起點', 'start', '開始') }, msg: V.L(`建堆要由下往上做。位置 ${last + 1} 以後的數字都是葉子，自己一個人就是合格的堆積，所以從最後一個有孩子的位置 ${last} 開始。`, `We build the heap from the bottom up. Every number from position ${last + 1} on is a leaf, which on its own is already a valid heap, so we start at the last position that has a child: ${last}.`, `ヒープは下から上へ作ります。位置 ${last + 1} 以降の数はすべて葉で、ひとつだけで立派なヒープです。だから子を持つ最後の位置 ${last} から始めます。`) });
    for (let i = last; i >= 0; i--) {
      snap({ line: 4, states: { [i]: 'current' }, marks: { [i]: 'i' }, msg: V.L(`輪到位置 ${i} 的 ${a[i]}。它下面的子樹都已經整理好了，現在只要把 ${a[i]} 往下調整到對的地方。`, `Now it's the turn of ${a[i]} at position ${i}. The subtrees below it are already in order, so we only need to sift ${a[i]} down to the right place.`, `位置 ${i} の ${a[i]} の番です。その下の部分木はもう整っているので、${a[i]} を正しい場所まで下へ調整するだけです。`) });
      siftDown(i, n);
    }
    snap({ line: 4, states: { 0: 'pivot' }, msg: V.L(`建堆完成，${swaps ? `總共只交換了 ${swaps} 次` : '一次交換都不需要'}。現在每個父母都不比自己的孩子小，最大的 ${a[0]} 站在樹根，也就是位置 0。`, `The heap is built, ${swaps ? `with only ${swaps} swap${swaps === 1 ? '' : 's'} in total` : 'without a single swap'}. Now no parent is smaller than its children, and the largest number, ${a[0]}, stands at the root, position 0.`, `ヒープができました。${swaps ? `交換は全部でたった ${swaps} 回です` : '交換は一度も要りませんでした'}。どの親も自分の子より小さくなく、最大の ${a[0]} が根、つまり位置 0 にいます。`) });
    if (!full) {
      snap({ line: 0, states: { 0: 'pivot' }, msg: V.L(`這就是一個最大堆積。注意它不一定完全排好（同一層的數字之間，或是兄弟之間，並沒有規定誰大誰小），但「誰最大」已經一眼就看得出來了。可以切換成「完整的堆積排序」，看看接下來怎麼用它排序。`, `This is a max-heap. Notice that it isn't necessarily fully sorted (there's no rule between numbers on the same level or between siblings), but you can tell at a glance which one is the largest. Switch to "Full heapsort" to see how it is then used for sorting.`, `これが最大ヒープです。完全に並んでいるとは限らないことに注意してください（同じ段の数どうしや兄弟どうしには大小の決まりがありません）。それでも「どれが最大か」はひと目でわかります。「ヒープソート全体」に切り替えると、これを使って並べる様子が見られます。`) });
      return F;
    }
    for (let end = n - 1; end >= 1; end--) {
      const top = a[0], low = a[end];
      snap({ line: 6, states: { 0: 'pivot', [end]: 'compare' }, msg: V.L(`堆積裡最大的是樹根的 ${top}。把它和堆積的最後一格（位置 ${end} 的 ${low}）交換，${top} 就能放到它最終的位置。`, `The largest number in the heap is ${top} at the root. Swap it with the heap's last slot (${low} at position ${end}), and ${top} lands in its final position.`, `ヒープで最大なのは根の ${top} です。ヒープの最後のマス（位置 ${end} の ${low}）と交換すれば、${top} は最終的な位置に収まります。`) });
      [a[0], a[end]] = [a[end], a[0]];
      size = end;
      snap({ line: 7, states: { 0: 'current' }, msg: end > 1 ? V.L(`${top} 已經就位，堆積縮小成 ${end} 個數字。新的樹根 ${low} 可能太小了，需要把它往下調整。`, `${top} is in place, and the heap shrinks to ${end} numbers. The new root, ${low}, is probably too small, so we need to sift it down.`, `${top} は位置が決まり、ヒープは ${end} 個に縮みました。新しい根の ${low} は小さすぎるかもしれないので、下へ調整します。`) : V.L(`${top} 已經就位。堆積只剩下 ${low} 一個數字，它就是最小的。`, `${top} is in place. Only ${low} is left in the heap, and it is the smallest.`, `${top} は位置が決まりました。ヒープに残ったのは ${low} ひとつだけで、これが最小です。`) });
      if (end > 1) siftDown(0, end);
    }
    size = 0;
    snap({ line: 0, msg: V.L(`排序完成！每一輪都把當下最大的數字從樹根拿出來，放到陣列後面，所以結果是由小到大：${a.join(', ')}。整個過程只用了原本的陣列，沒有借額外的空間。`, `Sorted! Each round took the current largest number from the root and put it at the back of the array, so the result runs from small to large: ${a.join(', ')}. The whole process used only the original array, with no extra space.`, `並べ終わりました！毎回、その時点で最大の数を根から取り出して配列の後ろへ置いたので、結果は小さい順です：${a.join(', ')}。最初の配列だけを使い、余分な場所は借りていません。`) });
    return F;
  }

  function distinctRandom(n, lo, hi) {
    const s = new Set();
    while (s.size < n) s.add(V.rand(lo, hi));
    return [...s];
  }

  function setupHeap(fig) {
    const render = heapView(fig, [
      ['current', V.L('正在往下調整的數字', 'Number being sifted down', '下へ調整中の数')], ['compare', V.L('正在比較的孩子', 'Children being compared', '比べている子')], ['swap', V.L('剛剛交換', 'Just swapped', '交換したところ')],
      ['good', V.L('符合規則，停下來', 'Rule holds, stop', 'ルールを満たすので止まる')], ['pivot', V.L('目前最大（樹根）', 'Current max (root)', '現在の最大（根）')], ['sorted', V.L('已經排好、離開堆積', 'Sorted, out of the heap', '並べ終わりヒープの外へ')],
    ], V.L('（堆積已經空了）', '(the heap is now empty)', '（ヒープは空になりました）'));
    const player = new V.Player(fig, render);
    const mode = V.el('select');
    [['full', V.L('完整的堆積排序', 'Full heapsort', 'ヒープソート全体')], ['build', V.L('只看建堆', 'Build the heap only', 'ヒープ作りだけ')]].forEach(([v, t]) => { const o = V.el('option', null, t); o.value = v; mode.append(o); });
    const size = () => (V.narrow() ? 7 : 10);
    let data = distinctRandom(size(), 1, 60);
    const run = () => player.load(heapSortFrames(data, mode.value === 'full'));
    mode.addEventListener('change', run);
    player.extra.append(
      V.field(V.L('想看', 'Show', '表示'), mode),
      V.button(V.L('換一組隨機數字', 'New random numbers', '別の乱数にする'), () => { data = distinctRandom(size(), 1, 60); run(); }),
      V.button(V.L('由小到大（建堆最辛苦）', 'Small to large (hardest to build)', '小さい順（ヒープ作りが一番大変）'), () => { data = distinctRandom(size(), 1, 60).sort((x, y) => x - y); run(); }),
      V.button(V.L('由大到小（本來就是堆積）', 'Large to small (already a heap)', '大きい順（もともとヒープ）'), () => { data = distinctRandom(size(), 1, 60).sort((x, y) => y - x); run(); }),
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
        snap({ line: 5, states: { [k]: 'good', [p]: 'good' }, edge: { [k]: 'active' }, msg: V.L(`${h[k]} 不比父母 ${h[p]}（位置 ${p}）大，已經站在對的位置上，不用再往上了。`, `${h[k]} is not larger than its parent ${h[p]} (position ${p}), so it's already in the right place and doesn't need to go any higher.`, `${h[k]} は親の ${h[p]}（位置 ${p}）より大きくないので、もう正しい場所にいます。これ以上上がる必要はありません。`) });
        return k;
      }
      snap({ line: 5, states: { [k]: 'key', [p]: 'compare' }, edge: { [k]: 'active' }, msg: V.L(`${h[k]} 比它的父母 ${h[p]}（位置 ${p}）大，違反了最大堆積的規則，要往上換。`, `${h[k]} is larger than its parent ${h[p]} (position ${p}), which breaks the max-heap rule, so it has to swap upward.`, `${h[k]} は親の ${h[p]}（位置 ${p}）より大きく、最大ヒープのルールに反しているので、上へ交換します。`) });
      const v = h[k];
      [h[k], h[p]] = [h[p], h[k]];
      snap({ line, states: { [p]: 'swap', [k]: 'swap' }, msg: V.L(`交換之後，${v} 升到位置 ${p}，${h[k]} 降到位置 ${k}。`, `After the swap, ${v} rises to position ${p} and ${h[k]} drops to position ${k}.`, `交換したので、${v} は位置 ${p} へ上がり、${h[k]} は位置 ${k} へ下がりました。`) });
      k = p;
    }
    snap({ line: 5, states: { 0: 'pivot' }, msg: V.L(`${h[0]} 一路升到了樹根，它就是目前最大的數字。`, `${h[0]} rose all the way to the root; it is now the largest number.`, `${h[0]} は根まで上がりきりました。これが現在いちばん大きな数です。`) });
    return 0;
  }

  function pqFrames(heap, op, x, pos) {
    const h = heap.slice(), F = [];
    const snap = (o) => F.push({ arr: h.slice(), size: h.length, line: o.line, msg: o.msg, states: o.states || {}, edge: o.edge || {}, marks: o.marks || {} });
    if (op === 'insert') {
      if (h.length >= CAP) {
        snap({ line: 1, msg: V.L(`為了讓畫面看得清楚，這裡最多放 ${CAP} 個數字。先取出幾個，再放新的進來吧。`, `To keep the picture readable, this heap holds at most ${CAP} numbers. Take a few out first, then add new ones.`, `図を見やすくするため、ここには最大 ${CAP} 個までしか入れられません。いくつか取り出してから、新しい数を入れてください。`) });
        return { frames: F, heap: h };
      }
      h.push(x);
      const k = h.length - 1;
      snap({ line: 2, states: { [k]: 'key' }, marks: { [k]: V.L('新', 'new', '新') }, msg: k === 0 ? V.L(`堆積原本是空的，${x} 放進位置 0，自己就是樹根。`, `The heap was empty, so ${x} goes into position 0 and is the root all by itself.`, `ヒープは空だったので、${x} は位置 0 に入り、それだけで根になります。`) : V.L(`先把 ${x} 放到陣列的最後面（位置 ${k}），也就是樹最底層、最左邊的空位。這樣樹的形狀還是完整的，只是大小關係可能不對。`, `First put ${x} at the very end of the array (position ${k}), which is the leftmost empty spot on the bottom level of the tree. The tree's shape stays complete; only the size order might be wrong.`, `まず ${x} を配列のいちばん後ろ（位置 ${k}）、つまり木の最下段でいちばん左の空きに置きます。これで木の形は保たれます。大小の関係だけが崩れているかもしれません。`) });
      if (k > 0) floatUp(h, k, F, snap, 7);
      snap({ line: 0, msg: V.L(`放好了！堆積裡現在有 ${h.length} 個數字，最大的是 ${h[0]}。往上浮最多只會經過樹的高度那麼多層，所以只要 O(log n)。`, `Done! The heap now holds ${h.length} numbers, and the largest is ${h[0]}. Floating up passes through at most as many levels as the tree is tall, so it takes only O(log n).`, `入りました！ヒープには今 ${h.length} 個の数があり、最大は ${h[0]} です。上へ浮かぶのは木の高さの段数までなので、O(log n) で済みます。`) });
      return { frames: F, heap: h };
    }
    if (op === 'extract') {
      if (!h.length) {
        snap({ line: 10, msg: V.L('堆積是空的，沒有東西可以取出。先放幾個數字進去吧。', 'The heap is empty, so there is nothing to take out. Add a few numbers first.', 'ヒープが空なので、取り出せるものがありません。まず数をいくつか入れてみましょう。') });
        return { frames: F, heap: h };
      }
      const top = h[0];
      snap({ line: 12, states: { 0: 'pivot' }, msg: V.L(`最大的數字一定在樹根：${top}。把它拿出來。`, `The largest number is always at the root: ${top}. Take it out.`, `最大の数は必ず根にあります：${top}。これを取り出します。`) });
      const last = h.pop();
      if (!h.length) {
        snap({ line: 17, msg: V.L(`拿走 ${top} 之後，堆積就空了。取出的最大值是 ${top}。`, `With ${top} gone, the heap is empty. The maximum we took out is ${top}.`, `${top} を取り出すと、ヒープは空になりました。取り出した最大値は ${top} です。`) });
        return { frames: F, heap: h };
      }
      h[0] = last;
      snap({ line: 15, states: { 0: 'current' }, msg: V.L(`樹根空出來了。把陣列最後一個數字 ${last} 搬到樹根，陣列縮短一格，樹的形狀就保持完整。不過 ${last} 多半太小，要往下調整。`, `The root is now empty. Move the array's last number, ${last}, to the root and shorten the array by one, so the tree keeps its complete shape. But ${last} is usually too small, so it needs to sift down.`, `根が空きました。配列の最後の数 ${last} を根へ移し、配列を 1 つ短くすれば、木の形は保たれます。ただし ${last} はたいてい小さすぎるので、下へ調整します。`) });
      let i = 0;
      const n = h.length;
      while (2 * i + 1 < n) {
        const l = 2 * i + 1, r = 2 * i + 2;
        const c = r < n && h[r] > h[l] ? r : l;
        const st = { [i]: 'current', [l]: 'compare' };
        if (r < n) st[r] = 'compare';
        if (h[c] <= h[i]) {
          snap({ line: 16, states: { [i]: 'good', [c]: 'good' }, msg: V.L(`${h[i]} 不比較大的孩子 ${h[c]} 小，已經符合規則，停下來。`, `${h[i]} is not smaller than its larger child ${h[c]}, so the rule holds. Stop here.`, `${h[i]} は大きいほうの子 ${h[c]} より小さくないので、ルールを満たしています。ここで止まります。`) });
          break;
        }
        snap({ line: 16, states: st, edge: { [c]: 'active' }, msg: V.L(`${h[i]} 的孩子裡比較大的是 ${h[c]}（位置 ${c}），而 ${h[i]} 比它小，所以要交換。`, `The larger child of ${h[i]} is ${h[c]} (position ${c}), and ${h[i]} is smaller than it, so they swap.`, `${h[i]} の子のうち大きいほうは ${h[c]}（位置 ${c}）で、${h[i]} はそれより小さいので交換します。`) });
        const v = h[i];
        [h[i], h[c]] = [h[c], h[i]];
        snap({ line: 16, states: { [i]: 'swap', [c]: 'swap' }, msg: V.L(`${v} 往下移到位置 ${c}，${h[i]} 升到位置 ${i}。`, `${v} moves down to position ${c}, and ${h[i]} rises to position ${i}.`, `${v} は位置 ${c} へ下がり、${h[i]} は位置 ${i} へ上がりました。`) });
        i = c;
      }
      snap({ line: 17, states: { 0: 'pivot' }, msg: V.L(`取出的最大值是 ${top}。堆積重新整理好了，現在最大的是 ${h[0]}，還剩 ${h.length} 個數字。`, `The maximum we took out is ${top}. The heap is back in order; the largest is now ${h[0]}, with ${h.length} numbers left.`, `取り出した最大値は ${top} です。ヒープは整い直し、今の最大は ${h[0]}、残りは ${h.length} 個です。`) });
      return { frames: F, heap: h };
    }
    // IncreaseKey
    if (!(pos >= 0 && pos < h.length)) {
      snap({ line: 18, msg: h.length ? V.L(`位置要在 0 到 ${h.length - 1} 之間喔。看看下面陣列格子底下的小數字，挑一個位置再試一次。`, `The position needs to be between 0 and ${h.length - 1}. Look at the small numbers under the array cells below, pick a position, and try again.`, `位置は 0 から ${h.length - 1} のあいだで指定してください。下の配列のマスの下にある小さな数字を見て、位置を選んでもう一度どうぞ。`) : V.L('堆積是空的，沒有位置可以調整。', 'The heap is empty, so there is no position to adjust.', 'ヒープが空なので、調整できる位置がありません。') });
      return { frames: F, heap: h };
    }
    const old = h[pos];
    if (x < old) {
      snap({ line: 18, states: { [pos]: 'bad' }, msg: V.L(`位置 ${pos} 原本是 ${old}，新的值 ${x} 比較小，這不是「調高」。調低的話要改成往下調整，這個按鈕只示範調高的情況。`, `Position ${pos} holds ${old}, and the new value ${x} is smaller, so this isn't an increase. Lowering a value would need a sift-down instead; this button only demonstrates increases.`, `位置 ${pos} はもともと ${old} で、新しい値 ${x} のほうが小さいので「上げる」ことになりません。下げる場合は下へ調整する必要があり、このボタンは上げる場合だけを見せます。`) });
      return { frames: F, heap: h };
    }
    h[pos] = x;
    snap({ line: 19, states: { [pos]: 'key' }, msg: V.L(`把位置 ${pos} 的 ${old} 調高成 ${x}。它下面的孩子本來就不比 ${old} 大，當然也不比 ${x} 大；唯一可能出問題的，是它和上面父母的關係。`, `Raise the ${old} at position ${pos} to ${x}. Its children were already no larger than ${old}, so they're certainly no larger than ${x}. The only thing that might break is its relationship with the parent above.`, `位置 ${pos} の ${old} を ${x} に上げます。下の子はもともと ${old} より大きくないので、${x} より大きいはずもありません。問題が起こりうるのは、上の親との関係だけです。`) });
    if (pos > 0) floatUp(h, pos, F, snap, 7);
    snap({ line: 0, msg: V.L(`調整完成！就像 heap_push 的後半段一樣，交給 float_up 往上浮就好，最多 O(log n) 步。現在最大的是 ${h[0]}。`, `Done! Just like the second half of heap_push, we let float_up do the work, taking at most O(log n) steps. The largest is now ${h[0]}.`, `調整できました！heap_push の後半と同じく、float_up に任せて上へ浮かせるだけで、最大 O(log n) ステップです。今の最大は ${h[0]} です。`) });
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
        ? V.L(`這是一個已經整理好的最大堆積，裡面有 ${h.length} 個數字，最大的 ${h[0]} 在樹根。試著放一個數字進去、取出最大值，或是把某個位置的值調高，看看它怎麼重新整理自己。`, `This is a max-heap that's already in order. It holds ${h.length} numbers, and the largest, ${h[0]}, is at the root. Try inserting a number, extracting the maximum, or raising the value at some position, and watch how it tidies itself up again.`, `これは整った最大ヒープで、${h.length} 個の数が入っており、最大の ${h[0]} が根にあります。数を入れる、最大値を取り出す、ある位置の値を上げる、などを試して、ヒープが自分を整え直す様子を見てみましょう。`)
        : V.L('堆積現在是空的。在「數字」欄填一個數字，按「放進去」試試看。', 'The heap is empty right now. Type a number in the "Number" box and press "Insert" to try it.', 'ヒープは今は空です。「数」の欄に数を入れて、「入れる」を押してみましょう。') }];
  }

  function setupPq(fig) {
    const render = heapView(fig, [
      ['key', V.L('剛放進來或剛調高的數字', 'Just inserted or just raised', '入れたばかり・上げたばかりの数')], ['compare', V.L('正在比較', 'Comparing', '比較中')], ['current', V.L('正在往下調整', 'Sifting down', '下へ調整中')],
      ['swap', V.L('剛剛交換', 'Just swapped', '交換したところ')], ['good', V.L('符合規則，停下來', 'Rule holds, stop', 'ルールを満たすので止まる')], ['pivot', V.L('目前最大（樹根）', 'Current max (root)', '現在の最大（根）')],
    ], V.L('（堆積是空的）', '(the heap is empty)', '（ヒープは空です）'));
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
      V.field(V.L('數字', 'Number', '数'), num),
      V.button(V.L('放進去（Insert）', 'Insert', '入れる（Insert）'), () => {
        const x = Math.max(1, Math.min(99, read(num, V.rand(1, 99))));
        num.value = String(x);
        act('insert', x);
      }),
      V.button(V.L('取出最大值（ExtractMax）', 'Extract max (ExtractMax)', '最大値を取り出す（ExtractMax）'), () => act('extract')),
      V.button(V.L('隨機放一個', 'Insert a random one', 'ランダムにひとつ入れる'), () => { const x = V.rand(1, 99); num.value = String(x); act('insert', x); }),
      V.field(V.L('位置', 'Position', '位置'), pos),
      V.button(V.L('把這個位置調高成上面的數字', 'Raise this position to the number above', 'この位置を上の数まで上げる'), () => act('increase', Math.max(1, Math.min(99, read(num, 50))), read(pos, -1))),
      V.button(V.L('換一個新的堆積', 'New heap', '新しいヒープにする'), () => { heap = heapify(distinctRandom(6, 10, 90)); player.load(introFrame(heap)); }),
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
