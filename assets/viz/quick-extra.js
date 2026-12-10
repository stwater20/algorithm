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
    snap({ line: 1, msg: V.L(`這組 ${n} 個數字裡有不少重複的值。三向分割會把每一段分成三群：比基準點小（藍）、等於基準點（紫）、比基準點大（淡藍）。等於基準點的那一整群，分完就全部就位了。`, `These ${n} numbers contain quite a few repeated values. Three-way partitioning splits each range into three groups: smaller than the pivot (blue), equal to the pivot (purple), and larger than the pivot (light blue). Once split, the whole group equal to the pivot is in place.`, `この ${n} 個の数には、同じ値がたくさん含まれています。3 分割では、各区間を 3 つのグループに分けます：ピボットより小さい（青）、ピボットと等しい（紫）、ピボットより大きい（水色）。ピボットと等しいグループは、分け終わった時点で全員が最終位置にいます。`) });

    const sort = (lo, hi) => {
      if (lo >= hi) {
        if (lo === hi) {
          fixed.add(lo);
          snap({ line: 2, range: [lo, hi], states: regions(lo, lo, lo, hi, hi), msg: V.L(`這一段只剩下 ${a[lo]} 一個數字，它已經在正確的位置上了。`, `This range holds just one number, ${a[lo]}, so it's already in the right place.`, `この区間には ${a[lo]} がひとつだけなので、もう正しい位置にいます。`) });
        }
        return;
      }
      const mid = (lo + hi) >> 1, p = a[mid];
      let lt = lo, i = lo, gt = hi;
      snap({ line: 4, range: [lo, hi], states: regions(lo, lt, i, gt, hi, { [mid]: 'compare' }), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
        msg: V.L(`處理第 ${lo} 到第 ${hi} 格。選中間位置的 ${p} 當基準點。lt 和 i 從最左邊出發，gt 在最右邊；i 和 gt 之間是還沒看過的數字。`, `Working on slots ${lo} to ${hi}. The number in the middle position, ${p}, is the pivot. lt and i start at the far left and gt at the far right; the numbers between i and gt haven't been examined yet.`, `${lo} 番目から ${hi} 番目のマスを扱います。真ん中の位置の ${p} をピボットにします。lt と i は左端から、gt は右端から出発し、i と gt のあいだはまだ見ていない数です。`) });
      while (i <= gt) {
        const x = a[i];
        looks++;
        if (x < p) {
          const y = a[lt];
          [a[lt], a[i]] = [a[i], a[lt]];
          lt++; i++;
          snap({ line: 12, range: [lo, hi], states: regions(lo, lt, i, gt, hi, { [lt - 1]: 'swap' }), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
            msg: lt - 1 === i - 1 ? V.L(`${x} 比基準點 ${p} 小，它剛好就在「小」的那一群後面，不用移動；lt 和 i 都往右一格。`, `${x} is smaller than the pivot ${p}, and it already sits right after the "smaller" group, so it doesn't need to move; lt and i both step right.`, `${x} はピボット ${p} より小さく、ちょうど「小さい」グループのすぐ後ろにいるので動かなくて大丈夫です。lt と i をどちらも右へ 1 つ進めます。`) : V.L(`${x} 比基準點 ${p} 小，和 lt 位置的 ${y} 交換，加入左邊「小」的那一群；lt 和 i 都往右一格。`, `${x} is smaller than the pivot ${p}, so it swaps with the ${y} at lt and joins the "smaller" group on the left; lt and i both step right.`, `${x} はピボット ${p} より小さいので、lt の位置の ${y} と交換して左の「小さい」グループに加わります。lt と i をどちらも右へ 1 つ進めます。`) });
        } else if (x > p) {
          const y = a[gt];
          [a[i], a[gt]] = [a[gt], a[i]];
          gt--;
          snap({ line: 16, range: [lo, hi], states: regions(lo, lt, i, gt, hi, { [gt + 1]: 'swap' }), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
            msg: i === gt + 1 ? V.L(`${x} 比基準點 ${p} 大，它已經在最右邊的「大」區了；gt 往左一格。`, `${x} is larger than the pivot ${p}, and it's already in the "larger" area on the far right; gt steps left.`, `${x} はピボット ${p} より大きく、すでに右端の「大きい」区域にいます。gt を左へ 1 つ進めます。`) : V.L(`${x} 比基準點 ${p} 大，和 gt 位置的 ${y} 交換，丟到最右邊；gt 往左一格。換過來的 ${y} 還沒看過，所以 i 先不動。`, `${x} is larger than the pivot ${p}, so it swaps with the ${y} at gt and goes to the far right; gt steps left. The ${y} that came over hasn't been examined yet, so i stays put for now.`, `${x} はピボット ${p} より大きいので、gt の位置の ${y} と交換して右端へ送ります。gt を左へ 1 つ進めます。やって来た ${y} はまだ見ていないので、i はいったんそのままです。`) });
        } else {
          i++;
          snap({ line: 19, range: [lo, hi], states: regions(lo, lt, i, gt, hi), marks: markOf([[lt, 'lt'], [i, 'i'], [gt, 'gt']]),
            msg: V.L(`${x} 和基準點一樣大，留在中間的「等於」區，i 往右一格就好，不用交換。`, `${x} equals the pivot, so it stays in the "equal" area in the middle. Just move i one step right; no swap needed.`, `${x} はピボットと同じ大きさなので、真ん中の「等しい」区域に残ります。i を右へ 1 つ進めるだけで、交換は要りません。`) });
        }
      }
      for (let k = lt; k <= gt; k++) fixed.add(k);
      const nl = lt - lo, ne = gt - lt + 1, ng = hi - gt;
      snap({ line: 20, range: [lo, hi], states: regions(lo, lt, lt, gt, hi), marks: markOf([[lt, 'lt'], [gt, 'gt']]),
        msg: V.L(`這一段分好了：${nl} 個比 ${p} 小、${ne} 個等於 ${p}、${ng} 個比 ${p} 大。中間這 ${ne} 個 ${p} 一次全部就位，之後再也不用碰它們。`, `This range is split: ${nl} smaller than ${p}, ${ne} equal to ${p}, and ${ng} larger than ${p}. ${ne === 1 ? `The single ${p} in the middle is now in place` : `The ${ne} copies of ${p} in the middle are all in place at once`}, and we never need to touch ${ne === 1 ? 'it' : 'them'} again.`, `この区間は分け終わりました：${p} より小さいものが ${nl} 個、${p} と等しいものが ${ne} 個、${p} より大きいものが ${ng} 個です。真ん中の ${ne} 個の ${p} は一度に全部が最終位置に収まり、もう触る必要はありません。`) });
      if (nl > 1) snap({ line: 6, range: [lo, lt - 1], states: regions(lo, lo, lo, lt - 1, lt - 1), msg: V.L(`接著處理左邊比 ${p} 小的 ${nl} 個數字。`, `Next, handle the ${nl} numbers on the left that are smaller than ${p}.`, `次は左側の、${p} より小さい ${nl} 個の数を扱います。`) });
      sort(lo, lt - 1);
      if (ng > 1) snap({ line: 7, range: [gt + 1, hi], states: regions(gt + 1, gt + 1, gt + 1, hi, hi), msg: V.L(`再處理右邊比 ${p} 大的 ${ng} 個數字。`, `Then handle the ${ng} numbers on the right that are larger than ${p}.`, `続いて右側の、${p} より大きい ${ng} 個の数を扱います。`) });
      sort(gt + 1, hi);
    };

    sort(0, n - 1);
    const two = lomutoComparisons(input);
    const verdict = looks < two
      ? V.L(`三向分割總共看了 ${looks} 次數字；同一組資料如果用本章一開始的兩路分割（選最右邊當基準點），要和基準點比較 ${two} 次。重複的數字越多，三向分割省下的就越多。`, `Three-way partitioning looked at numbers ${looks} times in total. On the same data, the two-way partition from the start of this chapter (rightmost number as pivot) would compare with the pivot ${two} times. The more duplicates there are, the more three-way partitioning saves.`, `3 分割で数を見た回数は全部で ${looks} 回です。同じデータを、この章の最初の 2 分割（右端をピボットにする方法）で処理すると、ピボットとの比較が ${two} 回必要です。重複が多いほど、3 分割の節約は大きくなります。`)
      : V.L(`三向分割總共看了 ${looks} 次數字，本章一開始的兩路分割則要比較 ${two} 次。資料這麼少的時候，兩者差不多；按「全部都一樣」試試看：${n} 個一樣的數字，三向分割只要看 ${n} 次，兩路分割卻要 ${n * (n - 1) / 2} 次。`, `Three-way partitioning looked at numbers ${looks} times in total, while the two-way partition from the start of this chapter would need ${two} comparisons. With this little data the two are about the same. Try "All the same": with ${n} identical numbers, three-way partitioning looks only ${n} times, but two-way partitioning needs ${n * (n - 1) / 2}.`, `3 分割で数を見た回数は全部で ${looks} 回、この章の最初の 2 分割では比較が ${two} 回です。データがこれだけ少ないと、両者はあまり変わりません。「全部同じ」を押してみてください：同じ数が ${n} 個なら、3 分割は ${n} 回見るだけですが、2 分割では ${n * (n - 1) / 2} 回かかります。`);
    snap({ line: 0, sorted: V.span(0, n - 1), msg: V.L(`排序完成！${verdict}`, `Sorted! ${verdict}`, `並べ終わりました！${verdict}`) });
    return F;
  }

  function setupThreeWay(fig) {
    const player = V.mount(fig, (stage) => V.bars(stage), [
      ['key', V.L('比基準點小', 'Smaller than pivot', 'ピボットより小さい')], ['pivot', V.L('等於基準點', 'Equal to pivot', 'ピボットと等しい')], ['visited', V.L('比基準點大', 'Larger than pivot', 'ピボットより大きい')], ['swap', V.L('剛剛移動', 'Just moved', '動かしたところ')], ['sorted', V.L('已經就位', 'In final place', '位置が確定')], ['dim', V.L('目前不處理的部分', 'Not being worked on', '今は扱わない部分')],
    ]);
    const size = () => (V.narrow() ? 9 : 13);
    const run = (d) => player.load(threeWayFrames(d));
    player.extra.append(
      V.button(V.L('換一組（很多重複）', 'New data (many duplicates)', '別のデータ（重複が多い）'), () => run(Array.from({ length: size() }, () => V.rand(1, 4) * 10))),
      V.button(V.L('全部都一樣', 'All the same', '全部同じ'), () => { const v = V.rand(2, 6) * 10; run(Array.from({ length: size() }, () => v)); }),
      V.button(V.L('幾乎沒有重複', 'Almost no duplicates', '重複ほぼなし'), () => run(V.shuffle(V.span(1, size()).map((x) => x * 5)))),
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
    snap({ line: 1, msg: V.L(`Hoare 式分割用兩個指標，從兩端往中間走。這次拿最左邊的 ${p} 當基準點（紫色）。i 從左邊出發，找「不比 ${p} 小」的數字；j 從右邊出發，找「不比 ${p} 大」的數字。`, `Hoare partitioning uses two pointers that walk from the two ends toward the middle. This time the leftmost number, ${p}, is the pivot (purple). i starts from the left looking for a number "not smaller than ${p}"; j starts from the right looking for a number "not larger than ${p}".`, `Hoare の分割では、2 つのポインタが両端から真ん中へ向かって歩きます。今回は左端の ${p} をピボット（紫）にします。i は左から「${p} より小さくない」数を探し、j は右から「${p} より大きくない」数を探します。`) });
    for (;;) {
      const i0 = i + 1;
      do { i++; } while (a[i] < p);
      const skippedI = i - i0;
      const whyI = a[i] > p ? V.L(`它比 ${p} 大，應該去右邊。`, `it's larger than ${p}, so it belongs on the right.`, `${p} より大きいので、右側へ行くべき数です。`) : V.L(`它和基準點一樣大。在 Hoare 式分割裡，一樣大的數字去哪一邊都可以，i 也會在這裡停下來。`, `it equals the pivot. In Hoare partitioning, equal numbers may go to either side, and i stops here too.`, `ピボットと同じ大きさです。Hoare の分割では、同じ大きさの数はどちら側へ行ってもかまわないので、i はここでも止まります。`);
      snap({ line: 6, states: { [i]: 'compare' }, marks: marks(), msg: V.L(`i 往右走${skippedI ? `，跳過 ${skippedI} 個比 ${p} 小的數字` : ''}，停在位置 ${i} 的 ${a[i]}：${whyI}`, `i moves right${skippedI ? `, skipping ${skippedI} number${skippedI === 1 ? '' : 's'} smaller than ${p},` : ''} and stops at ${a[i]} in position ${i}: ${whyI}`, `i は右へ進み${skippedI ? `、${p} より小さい数を ${skippedI} 個飛ばして` : ''}、位置 ${i} の ${a[i]} で止まります。${whyI}`) });
      const j0 = j - 1;
      do { j--; } while (a[j] > p);
      const skippedJ = j0 - j;
      const whyJ = a[j] < p ? V.L(`它比 ${p} 小，應該去左邊。`, `it's smaller than ${p}, so it belongs on the left.`, `${p} より小さいので、左側へ行くべき数です。`) : V.L(`它和基準點一樣大，j 也在這裡停下來。`, `it equals the pivot, so j stops here too.`, `ピボットと同じ大きさなので、j もここで止まります。`);
      snap({ line: 9, states: { [i]: 'compare', [j]: 'compare' }, marks: marks(), msg: V.L(`j 往左走${skippedJ ? `，跳過 ${skippedJ} 個比 ${p} 大的數字` : ''}，停在位置 ${j} 的 ${a[j]}：${whyJ}`, `j moves left${skippedJ ? `, skipping ${skippedJ} number${skippedJ === 1 ? '' : 's'} larger than ${p},` : ''} and stops at ${a[j]} in position ${j}: ${whyJ}`, `j は左へ進み${skippedJ ? `、${p} より大きい数を ${skippedJ} 個飛ばして` : ''}、位置 ${j} の ${a[j]} で止まります。${whyJ}`) });
      if (i >= j) {
        snap({ line: 12, range: [lo, hi], states: { [j]: 'compare' }, marks: marks(), msg: V.L(`i（${i}）已經追上或越過 j（${j}），表示兩邊都整理好了。分界就在 j：位置 0 到 ${j} 的數字都不比 ${p} 大，位置 ${j + 1} 到 ${hi} 的數字都不比 ${p} 小。`, `i (${i}) has caught up with or passed j (${j}), which means both sides are sorted out. The dividing point is j: nothing in positions 0 to ${j} is larger than ${p}, and nothing in positions ${j + 1} to ${hi} is smaller than ${p}.`, `i（${i}）が j（${j}）に追いついたか追い越したので、両側とも整いました。境目は j です：位置 0 から ${j} の数はどれも ${p} より大きくなく、位置 ${j + 1} から ${hi} の数はどれも ${p} より小さくありません。`) });
        break;
      }
      const x = a[i], y = a[j];
      [a[i], a[j]] = [a[j], a[i]];
      swaps++;
      if (pv === i) pv = j; else if (pv === j) pv = i;
      snap({ line: 13, states: { [i]: 'swap', [j]: 'swap' }, marks: marks(), msg: x === y ? V.L(`兩邊停下來的都是 ${x}，照樣交換。看起來白做工，但這能讓一樣大的數字平均分到兩邊，避免切得一邊大一邊小。`, `Both pointers stopped at ${x}, and we swap them anyway. It looks like wasted effort, but it spreads equal numbers evenly over both sides and keeps the split from being lopsided.`, `両側で止まったのはどちらも ${x} ですが、それでも交換します。無駄に見えますが、こうすると同じ大きさの数が両側に均等に分かれ、片側だけ大きくなる分け方を防げます。`) : V.L(`左邊的 ${x} 該去右邊，右邊的 ${y} 該去左邊，把它們交換。一次交換就同時解決了兩個數字的問題。`, `The ${x} on the left belongs on the right, and the ${y} on the right belongs on the left, so swap them. One swap fixes two numbers at once.`, `左の ${x} は右へ、右の ${y} は左へ行くべきなので、交換します。1 回の交換で 2 つの数の問題が同時に片づきます。`) });
    }
    const left = a.slice(0, j + 1), right = a.slice(j + 1);
    const lom = lomutoSwaps(input);
    const allSame = input.every((v) => v === input[0]);
    const tail = allSame
      ? V.L(`全部一樣大的時候，Hoare 式分割會把它們切成 ${left.length} 和 ${right.length} 兩半，很平均；Lomuto 式分割則會讓其中一邊什麼都沒有，這正是兩者很大的差別。`, `When every number is the same, Hoare partitioning splits them into halves of ${left.length} and ${right.length}, nicely even. Lomuto partitioning would leave one side completely empty, and that's a big difference between the two.`, `全部が同じ大きさのとき、Hoare の分割は ${left.length} 個と ${right.length} 個のほぼ半分ずつに分けます。Lomuto の分割では片側が空っぽになってしまうので、ここが両者の大きな違いです。`)
      : lom > swaps
        ? V.L(`同一組資料用 Lomuto 式分割（選最右邊當基準點）要交換 ${lom} 次，這裡只交換了 ${swaps} 次。`, `On the same data, Lomuto partitioning (rightmost number as pivot) would need ${lom} swaps; here we made only ${swaps}.`, `同じデータを Lomuto の分割（右端をピボットにする方法）で処理すると ${lom} 回の交換が必要ですが、ここではたった ${swaps} 回でした。`)
        : lom === swaps
          ? V.L(`這一組資料剛好兩種分割都交換了 ${swaps} 次。多換幾組隨機數字試試看，Hoare 式分割平均交換得比較少；資料越多，它的交換次數越接近 Lomuto 式的三分之一。`, `For this data, both methods happen to make ${swaps} swaps. Try a few more sets of random numbers: on average Hoare partitioning swaps less, and the more data there is, the closer it gets to a third of Lomuto's swaps.`, `このデータでは、たまたま両方とも交換が ${swaps} 回でした。乱数をいくつか変えて試してみてください。平均すると Hoare の分割のほうが交換が少なく、データが多いほど Lomuto の約 3 分の 1 に近づきます。`)
          : V.L(`這一組資料 Lomuto 式分割只要交換 ${lom} 次，Hoare 式交換了 ${swaps} 次；不過多試幾組就會發現，Hoare 式分割平均交換得比較少；資料越多，它的交換次數越接近 Lomuto 式的三分之一。`, `For this data, Lomuto partitioning needs only ${lom} swaps while Hoare made ${swaps}. But if you try a few more sets, you'll see that on average Hoare partitioning swaps less, and the more data there is, the closer it gets to a third of Lomuto's swaps.`, `このデータでは Lomuto の分割なら交換は ${lom} 回で済み、Hoare の分割は ${swaps} 回交換しました。でも何回か試すと、平均では Hoare の分割のほうが交換が少なく、データが多いほど Lomuto の約 3 分の 1 に近づくことがわかります。`);
    snap({ line: 0, range: [lo, j], marks: { [j]: V.L('分界', 'split', '境目') }, msg: V.L(`分割完成：左邊 [${left.join(', ')}]，右邊 [${right.join(', ')}]。注意基準點 ${p} 不一定剛好站在分界上，所以接下來要遞迴處理 0..${j} 和 ${j + 1}..${hi} 這兩段（不是跳過基準點）。${tail}`, `Partition done: left [${left.join(', ')}], right [${right.join(', ')}]. Notice that the pivot ${p} isn't necessarily on the dividing line, so next we recurse on the two pieces 0..${j} and ${j + 1}..${hi} (rather than skipping the pivot). ${tail}`, `分割が終わりました：左 [${left.join(', ')}]、右 [${right.join(', ')}]。ピボット ${p} がちょうど境目にいるとは限らないので、次は 0..${j} と ${j + 1}..${hi} の 2 つの区間を再帰的に処理します（ピボットを飛ばすのではありません）。${tail}`) });
    return F;
  }

  function setupHoare(fig) {
    const player = V.mount(fig, (stage) => V.bars(stage), [
      ['pivot', V.L('基準點', 'Pivot', 'ピボット')], ['compare', V.L('i、j 停下來的位置', 'Where i and j stopped', 'i と j が止まった位置')], ['swap', V.L('剛剛交換', 'Just swapped', '交換したところ')], ['key', V.L('i 走過的區域（不比基準點大）', 'Covered by i (not larger than pivot)', 'i が通った区域（ピボットより大きくない）')], ['visited', V.L('j 走過的區域（不比基準點小）', 'Covered by j (not smaller than pivot)', 'j が通った区域（ピボットより小さくない）')],
    ]);
    const size = () => (V.narrow() ? 8 : 11);
    const run = (d) => player.load(hoareFrames(d));
    player.extra.append(
      V.button(V.L('換一組隨機數字', 'New random numbers', '別の乱数にする'), () => run(Array.from({ length: size() }, () => V.rand(5, 60)))),
      V.button(V.L('全部都一樣', 'All the same', '全部同じ'), () => { const v = V.rand(20, 50); run(Array.from({ length: size() }, () => v)); }),
      V.button(V.L('由大到小', 'Large to small', '大きい順'), () => run(Array.from({ length: size() }, () => V.rand(5, 60)).sort((x, y) => y - x))),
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
