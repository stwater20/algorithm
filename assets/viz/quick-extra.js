/*
 * 第 7 章 快速排序（補充）：互動圖解
 *   ch07-three-way  三向分割的快速排序：小於、等於、大於基準點三群，重複的數字一次全部歸位
 *   ch07-hoare      Hoare 式分割：兩個指標從兩端往中間走，和 Lomuto 式分割比一比交換次數
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  // 對照組：本章一開始的 Lomuto 式快速排序（選最右邊當基準點），數「拿 A[j] 和基準點比」的次數
  function lomutoComparisons(input) {
    const a = input.slice();
    let comps = 0;
    const stack = [[0, a.length - 1]];
    while (stack.length) {
      const [lo, hi] = stack.pop();
      if (lo >= hi) continue;
      const p = a[hi];
      let i = lo;
      for (let j = lo; j < hi; j++) {
        comps++;
        if (a[j] < p) { [a[i], a[j]] = [a[j], a[i]]; i++; }
      }
      [a[i], a[hi]] = [a[hi], a[i]];
      stack.push([lo, i - 1], [i + 1, hi]);
    }
    return comps;
  }

  // 對照組：Lomuto 式分割做一次，實際交換了幾次（自己和自己交換不算）
  function lomutoSwaps(input) {
    const a = input.slice(), hi = a.length - 1, p = a[hi];
    let i = 0, swaps = 0;
    for (let j = 0; j < hi; j++) {
      if (a[j] < p) { if (i !== j) { [a[i], a[j]] = [a[j], a[i]]; swaps++; } i++; }
    }
    if (i !== hi) swaps++;
    return swaps;
  }

  const markOf = (pairs) => {
    const m = {};
    pairs.forEach(([k, name]) => { if (k == null || k < 0) return; m[k] = m[k] ? m[k] + ' ' + name : name; });
    return m;
  };

  /* ------------------------------------------------------------------ */
  /* 1. 三向分割                                                         */
  /* ------------------------------------------------------------------ */
  function threeWayFrames(input) {
    const a = input.slice(), n = a.length, F = [], fixed = new Set();
    let looks = 0;
    const snap = (o) => F.push({ arr: a.slice(), sorted: [...fixed], ...o });
    const regions = (lo, lt, i, gt, hi, extra) => {
      const st = {};
      for (let k = lo; k < lt; k++) st[k] = 'key';
      for (let k = lt; k < i; k++) st[k] = 'pivot';
      for (let k = gt + 1; k <= hi; k++) st[k] = 'visited';
      fixed.forEach((k) => { if (k < lo || k > hi) st[k] = 'sorted'; });
      return Object.assign(st, extra || {});
    };
    snap({ line: 1, msg: `這組 ${n} 個數字裡有不少重複的值。三向分割會把每一段分成三群：比基準點小（藍）、等於基準點（紫）、比基準點大（淡藍）。等於基準點的那一整群，分完就全部就位了。` });

    const sort = (lo, hi) => {
      if (lo >= hi) {
        if (lo === hi) {
          fixed.add(lo);
          snap({ line: 2, range: [lo, hi], states: regions(lo, lo, lo, hi, hi), msg: `這一段只剩下 ${a[lo]} 一個數字，它已經在正確的位置上了。` });
        }
        return;
      }
      const mid = (lo + hi) >> 1, p = a[mid];
      let lt = lo, i = lo, gt = hi;
      snap({ line: 4, range: [lo, hi], states: regions(lo, lt, i, gt, hi, { [mid]: 'compare' }), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
        msg: `處理第 ${lo} 到第 ${hi} 格。選中間位置的 ${p} 當基準點。lt 和 i 從最左邊出發，gt 在最右邊；i 和 gt 之間是還沒看過的數字。` });
      while (i <= gt) {
        const x = a[i];
        looks++;
        if (x < p) {
          const y = a[lt];
          [a[lt], a[i]] = [a[i], a[lt]];
          lt++; i++;
          snap({ line: 12, range: [lo, hi], states: regions(lo, lt, i, gt, hi, { [lt - 1]: 'swap' }), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
            msg: lt - 1 === i - 1 ? `${x} 比基準點 ${p} 小，它剛好就在「小」的那一群後面，不用移動；lt 和 i 都往右一格。` : `${x} 比基準點 ${p} 小，和 lt 位置的 ${y} 交換，加入左邊「小」的那一群；lt 和 i 都往右一格。` });
        } else if (x > p) {
          const y = a[gt];
          [a[i], a[gt]] = [a[gt], a[i]];
          gt--;
          snap({ line: 16, range: [lo, hi], states: regions(lo, lt, i, gt, hi, { [gt + 1]: 'swap' }), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
            msg: i === gt + 1 ? `${x} 比基準點 ${p} 大，它已經在最右邊的「大」區了；gt 往左一格。` : `${x} 比基準點 ${p} 大，和 gt 位置的 ${y} 交換，丟到最右邊；gt 往左一格。換過來的 ${y} 還沒看過，所以 i 先不動。` });
        } else {
          i++;
          snap({ line: 19, range: [lo, hi], states: regions(lo, lt, i, gt, hi), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
            msg: `${x} 和基準點一樣大，留在中間的「等於」區，i 往右一格就好，不用交換。` });
        }
      }
      for (let k = lt; k <= gt; k++) fixed.add(k);
      const nl = lt - lo, ne = gt - lt + 1, ng = hi - gt;
      snap({ line: 20, range: [lo, hi], states: regions(lo, lt, lt, gt, hi), marks: markOf([[lt, 'lt'], [gt, 'gt']]),
        msg: `這一段分好了：${nl} 個比 ${p} 小、${ne} 個等於 ${p}、${ng} 個比 ${p} 大。中間這 ${ne} 個 ${p} 一次全部就位，之後再也不用碰它們。` });
      if (nl > 1) snap({ line: 6, range: [lo, lt - 1], states: regions(lo, lo, lo, lt - 1, lt - 1), msg: `接著處理左邊比 ${p} 小的 ${nl} 個數字。` });
      sort(lo, lt - 1);
      if (ng > 1) snap({ line: 7, range: [gt + 1, hi], states: regions(gt + 1, gt + 1, gt + 1, hi, hi), msg: `再處理右邊比 ${p} 大的 ${ng} 個數字。` });
      sort(gt + 1, hi);
    };

    sort(0, n - 1);
    const two = lomutoComparisons(input);
    const verdict = looks < two
      ? `三向分割總共看了 ${looks} 次數字；同一組資料如果用本章一開始的兩路分割（選最右邊當基準點），要和基準點比較 ${two} 次。重複的數字越多，三向分割省下的就越多。`
      : `三向分割總共看了 ${looks} 次數字，本章一開始的兩路分割則要比較 ${two} 次。資料這麼少的時候，兩者差不多；按「全部都一樣」試試看：${n} 個一樣的數字，三向分割只要看 ${n} 次，兩路分割卻要 ${n * (n - 1) / 2} 次。`;
    snap({ line: 0, sorted: V.span(0, n - 1), msg: `排序完成！${verdict}` });
    return F;
  }

  function setupThreeWay(fig) {
    const player = V.mount(fig, (stage) => V.bars(stage), [
      ['key', '比基準點小'], ['pivot', '等於基準點'], ['visited', '比基準點大'], ['swap', '剛剛移動'], ['sorted', '已經就位'], ['dim', '目前不處理的部分'],
    ]);
    const size = () => (V.narrow() ? 9 : 13);
    const run = (d) => player.load(threeWayFrames(d));
    player.extra.append(
      V.button('換一組（很多重複）', () => run(Array.from({ length: size() }, () => V.rand(1, 4) * 10))),
      V.button('全部都一樣', () => { const v = V.rand(2, 6) * 10; run(Array.from({ length: size() }, () => v)); }),
      V.button('幾乎沒有重複', () => run(V.shuffle(V.span(1, size()).map((x) => x * 5)))),
    );
    run(Array.from({ length: size() }, () => V.rand(1, 4) * 10));
  }

  /* ------------------------------------------------------------------ */
  /* 2. Hoare 式分割                                                     */
  /* ------------------------------------------------------------------ */
  function hoareFrames(input) {
    const a = input.slice(), n = a.length, F = [], lo = 0, hi = n - 1;
    const p = a[lo];
    let i = lo - 1, j = hi + 1, swaps = 0, pv = lo;
    const snap = (o) => {
      const st = {};
      for (let k = lo; k <= Math.min(i, hi); k++) st[k] = 'key';
      for (let k = Math.max(j, lo); k <= hi; k++) st[k] = 'visited';
      if (pv >= 0) st[pv] = 'pivot';
      F.push({ arr: a.slice(), ...o, states: Object.assign(st, o.states || {}) });
    };
    const marks = () => markOf([[i >= lo && i <= hi ? i : null, 'i'], [j >= lo && j <= hi ? j : null, 'j']]);
    snap({ line: 1, msg: `Hoare 式分割用兩個指標，從兩端往中間走。這次拿最左邊的 ${p} 當基準點（紫色）。i 從左邊出發，找「不比 ${p} 小」的數字；j 從右邊出發，找「不比 ${p} 大」的數字。` });
    for (;;) {
      const i0 = i + 1;
      do { i++; } while (a[i] < p);
      const skippedI = i - i0;
      const whyI = a[i] > p ? `它比 ${p} 大，應該去右邊。` : `它和基準點一樣大。在 Hoare 式分割裡，一樣大的數字去哪一邊都可以，i 也會在這裡停下來。`;
      snap({ line: 6, states: { [i]: 'compare' }, marks: marks(), msg: `i 往右走${skippedI ? `，跳過 ${skippedI} 個比 ${p} 小的數字` : ''}，停在位置 ${i} 的 ${a[i]}：${whyI}` });
      const j0 = j - 1;
      do { j--; } while (a[j] > p);
      const skippedJ = j0 - j;
      const whyJ = a[j] < p ? `它比 ${p} 小，應該去左邊。` : `它和基準點一樣大，j 也在這裡停下來。`;
      snap({ line: 9, states: { [i]: 'compare', [j]: 'compare' }, marks: marks(), msg: `j 往左走${skippedJ ? `，跳過 ${skippedJ} 個比 ${p} 大的數字` : ''}，停在位置 ${j} 的 ${a[j]}：${whyJ}` });
      if (i >= j) {
        snap({ line: 12, range: [lo, hi], states: { [j]: 'compare' }, marks: marks(), msg: `i（${i}）已經追上或越過 j（${j}），表示兩邊都整理好了。分界就在 j：位置 0 到 ${j} 的數字都不比 ${p} 大，位置 ${j + 1} 到 ${hi} 的數字都不比 ${p} 小。` });
        break;
      }
      const x = a[i], y = a[j];
      [a[i], a[j]] = [a[j], a[i]];
      swaps++;
      if (pv === i) pv = j; else if (pv === j) pv = i;
      snap({ line: 13, states: { [i]: 'swap', [j]: 'swap' }, marks: marks(), msg: x === y ? `兩邊停下來的都是 ${x}，照樣交換。看起來白做工，但這能讓一樣大的數字平均分到兩邊，避免切得一邊大一邊小。` : `左邊的 ${x} 該去右邊，右邊的 ${y} 該去左邊，把它們交換。一次交換就同時解決了兩個數字的問題。` });
    }
    const left = a.slice(0, j + 1), right = a.slice(j + 1);
    const lom = lomutoSwaps(input);
    const allSame = input.every((v) => v === input[0]);
    const tail = allSame
      ? `全部一樣大的時候，Hoare 式分割會把它們切成 ${left.length} 和 ${right.length} 兩半，很平均；Lomuto 式分割則會讓其中一邊什麼都沒有，這正是兩者很大的差別。`
      : lom > swaps
        ? `同一組資料用 Lomuto 式分割（選最右邊當基準點）要交換 ${lom} 次，這裡只交換了 ${swaps} 次。`
        : lom === swaps
          ? `這一組資料剛好兩種分割都交換了 ${swaps} 次。多換幾組隨機數字試試看，Hoare 式分割平均交換得比較少；資料越多，它的交換次數越接近 Lomuto 式的三分之一。`
          : `這一組資料 Lomuto 式分割只要交換 ${lom} 次，Hoare 式交換了 ${swaps} 次；不過多試幾組就會發現，Hoare 式分割平均交換得比較少；資料越多，它的交換次數越接近 Lomuto 式的三分之一。`;
    snap({ line: 0, range: [lo, j], marks: { [j]: '分界' }, msg: `分割完成：左邊 [${left.join(', ')}]，右邊 [${right.join(', ')}]。注意基準點 ${p} 不一定剛好站在分界上，所以接下來要遞迴處理 0..${j} 和 ${j + 1}..${hi} 這兩段（不是跳過基準點）。${tail}` });
    return F;
  }

  function setupHoare(fig) {
    const player = V.mount(fig, (stage) => V.bars(stage), [
      ['pivot', '基準點'], ['compare', 'i、j 停下來的位置'], ['swap', '剛剛交換'], ['key', 'i 走過的區域（不比基準點大）'], ['visited', 'j 走過的區域（不比基準點小）'],
    ]);
    const size = () => (V.narrow() ? 8 : 11);
    const run = (d) => player.load(hoareFrames(d));
    player.extra.append(
      V.button('換一組隨機數字', () => run(Array.from({ length: size() }, () => V.rand(5, 60)))),
      V.button('全部都一樣', () => { const v = V.rand(20, 50); run(Array.from({ length: size() }, () => v)); }),
      V.button('由大到小', () => run(Array.from({ length: size() }, () => V.rand(5, 60)).sort((x, y) => y - x))),
    );
    run(Array.from({ length: size() }, () => V.rand(5, 60)));
  }

  /* ------------------------------------------------------------------ */
  function checkSorted(F) {
    const last = F[F.length - 1].arr;
    for (let k = 1; k < last.length; k++) if (last[k - 1] > last[k]) throw new Error('三向分割的結果沒有排好：' + last.join());
    return F;
  }
  function checkHoare(input) {
    const F = hoareFrames(input), last = F[F.length - 1];
    const j = last.range[1], a = last.arr, p = input[0];
    if (j < 0 || j >= a.length - 1 && a.length > 1) throw new Error('Hoare 分界不合理：' + j);
    for (let k = 0; k <= j; k++) if (a[k] > p) throw new Error('Hoare 左邊有比基準點大的數字');
    for (let k = j + 1; k < a.length; k++) if (a[k] < p) throw new Error('Hoare 右邊有比基準點小的數字');
    return F;
  }

  V.register('ch07-three-way', setupThreeWay, () => [
    checkSorted(threeWayFrames([30, 10, 30, 20, 40, 10, 30, 20, 20, 40, 30])),
    checkSorted(threeWayFrames([20, 20, 20, 20, 20])),
    checkSorted(threeWayFrames([5, 1, 4, 2, 8, 7, 3, 6])),
    checkSorted(threeWayFrames([7])),
    checkSorted(threeWayFrames([2, 1])),
  ]);
  V.register('ch07-hoare', setupHoare, () => [
    checkHoare([28, 9, 41, 15, 33, 5, 50, 22, 12, 37, 19]),
    checkHoare([30, 30, 30, 30, 30, 30]),
    checkHoare([50, 40, 30, 20, 10]),
    checkHoare([10, 20, 30, 40]),
    checkHoare([7, 3]),
  ]);
})();
