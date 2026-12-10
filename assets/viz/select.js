/*
 * 第 9 章 中位數與順序統計量：互動圖解
 *   ch09-min-max            成對比較，同時找出最小值和最大值（大約 3n/2 次比較）
 *   ch09-quickselect        隨機選基準點的 quickselect：分割之後只往答案那一邊找
 *   ch09-median-of-medians  中位數的中位數：每 5 個一組，找出一個「保證不太差」的基準點
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  // 可以重現的亂數（selftest 需要固定的結果）
  function lcg(seed) {
    let s = (seed >>> 0) || 1;
    return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
  }
  const distinct = (n, lo, hi) => { const s = new Set(); while (s.size < n) s.add(V.rand(lo, hi)); return [...s]; };
  const ord = (k) => `第 ${k + 1} 小`;
  // 英文序數（1st、2nd、3rd、4th……）與日文的說法
  const nth = (k) => { const m = k + 1, t = m % 100; return m + (t >= 11 && t <= 13 ? 'th' : ({ 1: 'st', 2: 'nd', 3: 'rd' })[m % 10] || 'th'); };
  const ordEn = (k) => `the ${nth(k)} smallest`;
  const ordJa = (k) => `${k + 1} 番目に小さい数`;

  /* ------------------------------------------------------------------ */
  /* 1. 同時找最小值和最大值                                               */
  /* ------------------------------------------------------------------ */
  function minMaxFrames(input) {
    const a = input, n = a.length, F = [];
    let mn, mx, comps = 0, i;
    const snap = (o) => F.push({ arr: a, line: o.line, msg: o.msg, states: Object.assign({}, o.states || {}, mn != null ? { [mn]: 'key' } : {}, mx != null ? { [mx]: 'pivot' } : {}, o.top || {}),
      marks: Object.assign({}, mn != null ? { [mn]: V.L('最小', 'min', '最小') } : {}, mx != null ? { [mx]: mn === mx ? V.L('最小 最大', 'min max', '最小 最大') : V.L('最大', 'max', '最大') } : {}), answer: o.answer });
    snap({ line: 1, msg: V.L(`要在這 ${n} 個數字裡同時找出最小值和最大值。如果一個一個看，每個數字都要和「目前最小」、「目前最大」各比一次，大約 2n 次。成對處理可以省下大約四分之一。`, `We want to find both the minimum and the maximum of these ${n} numbers. Going one by one, each number is compared once with the "current min" and once with the "current max", about 2n comparisons. Handling them in pairs saves about a quarter.`, `この ${n} 個の数から、最小値と最大値を同時に見つけます。1 つずつ見ていくと、各数を「今の最小」と「今の最大」の両方と比べるので、約 2n 回かかります。ペアで扱えば約 4 分の 1 を節約できます。`) });
    if (n % 2) {
      mn = mx = 0; i = 1;
      snap({ line: 4, msg: V.L(`${n} 是奇數，先讓第一個數字 ${a[0]} 同時當「目前最小」和「目前最大」，不用比較。剩下的數字剛好兩兩一對。`, `${n} is odd, so the first number, ${a[0]}, becomes both the "current min" and the "current max" with no comparison. The rest pair up exactly.`, `${n} は奇数なので、最初の数 ${a[0]} を「今の最小」と「今の最大」の両方にします。比較は要りません。残りの数はちょうど 2 つずつのペアになります。`) });
    } else {
      comps++;
      if (a[0] <= a[1]) { mn = 0; mx = 1; } else { mn = 1; mx = 0; }
      i = 2;
      snap({ line: 8, states: { 0: 'compare', 1: 'compare' }, top: { [mn]: 'key', [mx]: 'pivot' }, msg: V.L(`${n} 是偶數，先比較前兩個數字 ${a[0]} 和 ${a[1]}（第 ${comps} 次比較）：小的 ${a[mn]} 當目前最小，大的 ${a[mx]} 當目前最大。`, `${n} is even, so first compare the first two numbers, ${a[0]} and ${a[1]} (comparison ${comps}): the smaller, ${a[mn]}, becomes the current min and the larger, ${a[mx]}, the current max.`, `${n} は偶数なので、まず最初の 2 つ ${a[0]} と ${a[1]} を比べます（${comps} 回目の比較）。小さい ${a[mn]} が今の最小、大きい ${a[mx]} が今の最大です。`) });
    }
    for (; i + 1 < n; i += 2) {
      comps++;
      const s = a[i] <= a[i + 1] ? i : i + 1, b = s === i ? i + 1 : i;
      snap({ line: 13, states: { [i]: 'compare', [i + 1]: 'compare' }, msg: V.L(`看下一對：${a[i]} 和 ${a[i + 1]}。先讓它們自己比一次（第 ${comps} 次比較），小的是 ${a[s]}、大的是 ${a[b]}。`, `Next pair: ${a[i]} and ${a[i + 1]}. First they're compared with each other (comparison ${comps}): the smaller is ${a[s]} and the larger is ${a[b]}.`, `次のペア：${a[i]} と ${a[i + 1]}。まずこの 2 つどうしを比べます（${comps} 回目の比較）。小さいほうは ${a[s]}、大きいほうは ${a[b]} です。`) });
      const oldMn = a[mn], oldMx = a[mx];
      comps += 2;
      const newMin = a[s] < oldMn, newMax = a[b] > oldMx;
      if (newMin) mn = s;
      if (newMax) mx = b;
      snap({ line: newMax ? 18 : newMin ? 16 : 17, states: { [s]: 'compare', [b]: 'compare' },
        msg: V.L(`小的 ${a[s]} 只需要和目前最小 ${oldMn} 比，${newMin ? `更小，換它當最小` : '沒有更小'}；大的 ${a[b]} 只需要和目前最大 ${oldMx} 比，${newMax ? `更大，換它當最大` : '沒有更大'}。這一對總共只花了 3 次比較（目前累計 ${comps} 次）。`, `The smaller, ${a[s]}, only needs to be compared with the current min ${oldMn}: ${newMin ? 'it is smaller, so it becomes the new min' : 'it is not smaller'}. The larger, ${a[b]}, only needs to be compared with the current max ${oldMx}: ${newMax ? 'it is larger, so it becomes the new max' : 'it is not larger'}. This pair took just 3 comparisons (${comps} so far).`, `小さい ${a[s]} は今の最小 ${oldMn} とだけ比べればよく、${newMin ? 'より小さいので新しい最小になります' : 'より小さくはありません'}。大きい ${a[b]} は今の最大 ${oldMx} とだけ比べればよく、${newMax ? 'より大きいので新しい最大になります' : 'より大きくはありません'}。このペアにかかった比較は 3 回だけです（ここまでの合計 ${comps} 回）。`) });
    }
    const naive = Math.max(0, 2 * (n - 1));
    snap({ line: 19, msg: V.L(`完成！最小值是 ${a[mn]}，最大值是 ${a[mx]}，總共比較了 ${comps} 次。一個一個看的做法需要 2(n − 1) = ${naive} 次；成對處理每兩個數字只花 3 次，大約 3n/2。`, `Done! The minimum is ${a[mn]} and the maximum is ${a[mx]}, after ${comps} comparison${comps === 1 ? '' : 's'} in total. Going one by one would take 2(n − 1) = ${naive}; in pairs, every two numbers cost only 3, about 3n/2.`, `完成です！最小値は ${a[mn]}、最大値は ${a[mx]} で、比較は全部で ${comps} 回でした。1 つずつ見る方法では 2(n − 1) = ${naive} 回かかります。ペアで扱えば 2 つの数につき 3 回だけなので、約 3n/2 です。`) , answer: [a[mn], a[mx], comps] });
    return F;
  }

  function setupMinMax(fig) {
    const player = V.mount(fig, (stage) => V.cells(stage), [['compare', V.L('正在看的一對', 'Pair being examined', '見ているペア')], ['key', V.L('目前最小', 'Current min', '今の最小')], ['pivot', V.L('目前最大', 'Current max', '今の最大')]]);
    const size = () => (V.narrow() ? 9 : 12);
    const run = (d) => player.load(minMaxFrames(d));
    player.extra.append(
      V.button(V.L('換一組隨機數字（偶數個）', 'New random numbers (even count)', '別の乱数にする（偶数個）'), () => run(Array.from({ length: size() }, () => V.rand(1, 99)))),
      V.button(V.L('換一組隨機數字（奇數個）', 'New random numbers (odd count)', '別の乱数にする（奇数個）'), () => run(Array.from({ length: size() - 1 }, () => V.rand(1, 99)))),
    );
    run(Array.from({ length: size() }, () => V.rand(1, 99)));
  }

  /* ------------------------------------------------------------------ */
  /* 2. quickselect                                                     */
  /* ------------------------------------------------------------------ */
  function quickselectFrames(input, k, seed) {
    const a = input.slice(), n = a.length, F = [], rnd = lcg(seed);
    let lo = 0, hi = n - 1, comps = 0, round = 0;
    const snap = (o) => F.push({ arr: a.slice(), range: [lo, hi], line: o.line, msg: o.msg, states: o.states || {}, marks: Object.assign({ [k]: 'k' }, o.marks || {}), answer: o.answer });
    snap({ line: 1, msg: V.L(`我們要找這 ${n} 個數字裡的${ord(k)}，也就是排好之後會站在位置 ${k}（標著 k）的那個數字。quickselect 和快速排序一樣先分割，但分割完只往答案所在的那一邊繼續找。`, `We want ${ordEn(k)} of these ${n} numbers, the one that would stand at position ${k} (marked k) after sorting. Like quicksort, quickselect partitions first, but afterward it keeps searching only on the side where the answer is.`, `この ${n} 個の数の中から${ordJa(k)}、つまり並べたあと位置 ${k}（k の印）に立つ数を探します。quickselect はクイックソートと同じようにまず分割しますが、分割のあとは答えがある側だけを探し続けます。`) });
    for (;;) {
      if (lo === hi) {
        snap({ line: 13, states: { [lo]: 'found' }, answer: a[lo], msg: V.L(`範圍只剩下位置 ${lo} 這一格，它一定就是答案：${a[lo]}。`, `Only position ${lo} is left in the range, so it must be the answer: ${a[lo]}.`, `範囲に残ったのは位置 ${lo} の 1 マスだけなので、これが答えです：${a[lo]}。`) });
        break;
      }
      round++;
      const r = lo + Math.floor(rnd() * (hi - lo + 1)), v = a[r];
      snap({ line: 4, states: { [r]: 'pivot' }, msg: V.L(`第 ${round} 輪：在位置 ${lo} 到 ${hi} 之間隨機挑一個基準點，挑到位置 ${r} 的 ${v}。先把它換到這一段的最右邊。`, `Round ${round}: pick a random pivot between positions ${lo} and ${hi}. We got ${v} at position ${r}. First, swap it to the far right of this range.`, `${round} ラウンド目：位置 ${lo} から ${hi} のあいだでピボットをランダムに選ぶと、位置 ${r} の ${v} になりました。まずこれを区間の右端へ移します。`) });
      [a[r], a[hi]] = [a[hi], a[r]];
      let i = lo;
      for (let j = lo; j < hi; j++) { if (a[j] < v) { [a[i], a[j]] = [a[j], a[i]]; i++; } }
      [a[i], a[hi]] = [a[hi], a[i]];
      comps += hi - lo;
      const p = i, st = {};
      for (let t = lo; t < p; t++) st[t] = 'key';
      for (let t = p + 1; t <= hi; t++) st[t] = 'visited';
      st[p] = 'pivot';
      snap({ line: 6, states: st, marks: { [p]: p === k ? 'p k' : 'p' }, msg: V.L(`分割完成（這一輪比較了 ${hi - lo} 次）：基準點 ${v} 站到了位置 ${p}。左邊 ${p - lo} 個比它小，右邊 ${hi - p} 個不比它小。`, `Partition done (${hi - lo} comparison${hi - lo === 1 ? '' : 's'} this round): the pivot ${v} now stands at position ${p}, with ${p - lo} smaller number${p - lo === 1 ? '' : 's'} on its left and ${hi - p} number${hi - p === 1 ? '' : 's'} that ${hi - p === 1 ? 'is' : 'are'} not smaller on its right.`, `分割が終わりました（このラウンドの比較は ${hi - lo} 回）。ピボット ${v} は位置 ${p} に立ちました。左の ${p - lo} 個はそれより小さく、右の ${hi - p} 個はそれより小さくありません。`) });
      if (p === k) {
        snap({ line: 8, states: { [p]: 'found' }, answer: v, msg: V.L(`基準點剛好站在位置 ${k}，所以 ${v} 就是${ord(k)}的數字，找到了！`, `The pivot landed exactly at position ${k}, so ${v} is ${ordEn(k)} number. Found it!`, `ピボットがちょうど位置 ${k} に立ったので、${v} が${ordJa(k)}です。見つかりました！`) });
        break;
      }
      if (p < k) {
        const drop = p - lo + 1;
        lo = p + 1;
        snap({ line: 10, msg: V.L(`位置 ${p} 在 k = ${k} 的左邊，答案一定在右半邊。左邊這 ${drop} 個數字（包含基準點）可以整個放下，不用再管了。接下來只看位置 ${lo} 到 ${hi}。`, `Position ${p} is to the left of k = ${k}, so the answer must be on the right. The ${drop} number${drop === 1 ? '' : 's'} on the left (including the pivot) can be set aside entirely. From now on we only look at positions ${lo} to ${hi}.`, `位置 ${p} は k = ${k} より左なので、答えは必ず右側にあります。左の ${drop} 個（ピボットを含む）はまるごと脇に置いてかまいません。ここからは位置 ${lo} から ${hi} だけを見ます。`) });
      } else {
        const drop = hi - p + 1;
        hi = p - 1;
        snap({ line: 12, msg: V.L(`位置 ${p} 在 k = ${k} 的右邊，答案一定在左半邊。右邊這 ${drop} 個數字（包含基準點）可以整個放下。接下來只看位置 ${lo} 到 ${hi}。`, `Position ${p} is to the right of k = ${k}, so the answer must be on the left. The ${drop} number${drop === 1 ? '' : 's'} on the right (including the pivot) can be set aside entirely. From now on we only look at positions ${lo} to ${hi}.`, `位置 ${p} は k = ${k} より右なので、答えは必ず左側にあります。右の ${drop} 個（ピボットを含む）はまるごと脇に置けます。ここからは位置 ${lo} から ${hi} だけを見ます。`) });
      }
    }
    const ans = F[F.length - 1].answer;
    const sortCost = Math.round(n * Math.log2(n));
    snap({ line: 0, states: { [k]: 'found' }, answer: ans, msg: V.L(`${ord(k)}的數字是 ${ans}。整個過程比較了 ${comps} 次，大約是 n = ${n} 的 ${(comps / n).toFixed(1)} 倍；如果先把整排排好，大約要 n log₂ n ≈ ${sortCost} 次。按「同一組資料、重新挑基準點」，看看運氣不同時次數怎麼變。`, `The ${nth(k)} smallest number is ${ans}. The whole process took ${comps} comparisons, about ${(comps / n).toFixed(1)} times n = ${n}; sorting the whole row first would take about n log₂ n ≈ ${sortCost}. Press "Same data, new pivots" to see how the count changes with different luck.`, `${ordJa(k)}は ${ans} です。全体の比較は ${comps} 回で、n = ${n} の約 ${(comps / n).toFixed(1)} 倍です。先に全体を並べると、約 n log₂ n ≈ ${sortCost} 回かかります。「同じデータでピボットを選び直す」を押して、運が違うと回数がどう変わるか見てみましょう。`) });
    return F;
  }

  function setupQuickselect(fig) {
    const player = V.mount(fig, (stage) => V.bars(stage), [
      ['pivot', V.L('基準點', 'Pivot', 'ピボット')], ['key', V.L('比基準點小', 'Smaller than pivot', 'ピボットより小さい')], ['visited', V.L('不比基準點小', 'Not smaller than pivot', 'ピボットより小さくない')], ['found', V.L('答案', 'Answer', '答え')], ['dim', V.L('已經放下、不用再找的部分', 'Set aside, no longer searched', '脇に置いた、もう探さない部分')],
    ]);
    const size = () => (V.narrow() ? 9 : 13);
    let data = distinct(size(), 5, 60);
    const kIn = V.el('input');
    kIn.type = 'number'; kIn.min = '1';
    const run = () => {
      kIn.max = String(data.length);
      let k = parseInt(kIn.value, 10);
      if (Number.isNaN(k)) k = Math.ceil(data.length / 2);
      k = Math.max(1, Math.min(data.length, k));
      kIn.value = String(k);
      player.load(quickselectFrames(data, k - 1, V.rand(1, 1e9)));
    };
    kIn.addEventListener('change', run);
    kIn.value = String(Math.ceil(data.length / 2));
    player.extra.append(
      V.field(V.L('要找第幾小', 'Find the k-th smallest, k =', '何番目に小さい数？'), kIn),
      V.button(V.L('找中位數', 'Find the median', '中央値を探す'), () => { kIn.value = String(Math.ceil(data.length / 2)); run(); }),
      V.button(V.L('同一組資料、重新挑基準點', 'Same data, new pivots', '同じデータでピボットを選び直す'), run),
      V.button(V.L('換一組隨機數字', 'New random numbers', '別の乱数にする'), () => { data = distinct(size(), 5, 60); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. 中位數的中位數                                                    */
  /* ------------------------------------------------------------------ */
  const lowMid = (len) => Math.floor((len - 1) / 2);

  function momFrames(input, k) {
    const n = input.length, F = [];
    const g = Math.ceil(n / 5);
    // groups[j]：第 j 組（照輸入順序），id 是原本的組別編號
    let groups = Array.from({ length: g }, (_, j) => ({ id: j, vals: input.slice(5 * j, 5 * j + 5) }));
    const gridOf = () => Array.from({ length: 5 }, (_, r) => groups.map((G) => (r < G.vals.length ? G.vals[r] : null)));
    const labels = () => groups.map((G) => V.L(`第${G.id + 1}組`, `Group ${G.id + 1}`, `第${G.id + 1}組`));
    const snap = (o) => F.push({ grid: gridOf(), colLabels: labels(), states: o.states || {}, colStates: o.colStates || {}, line: o.line, msg: o.msg, answer: o.answer });
    const last = n - 5 * (g - 1);
    snap({ line: 1, msg: V.L(`我們要在這 ${n} 個數字裡找${ord(k)}。median of medians 不靠運氣，而是花一點力氣，找出一個「保證不會太差」的基準點。`, `We want ${ordEn(k)} of these ${n} numbers. The median of medians doesn't rely on luck; it puts in a little effort to find a pivot that is "guaranteed not to be too bad".`, `この ${n} 個の数の中から${ordJa(k)}を探します。median of medians は運に頼らず、少し手間をかけて「悪すぎないことが保証された」ピボットを見つけます。`) });
    snap({ line: 4, msg: V.L(`第一步：照原本的順序，每 5 個一組，直直地排成一欄，一共 ${g} 組${last < 5 ? `（最後一組只有 ${last} 個）` : ''}。`, `Step one: in the original order, put every 5 numbers into a group and stand each group up as a column, for ${g} groups in all${last < 5 ? ` (the last group has only ${last})` : ''}.`, `第一歩：もとの順番のまま 5 個ずつグループにして、縦 1 列に並べます。全部で ${g} グループです${last < 5 ? `（最後のグループは ${last} 個だけ）` : ''}。`) });
    groups.forEach((G, j) => {
      const before = G.vals.join(', ');
      G.vals.sort((x, y) => x - y);
      const m = lowMid(G.vals.length);
      snap({ line: 4, colStates: { [j]: 'compare' }, states: { [`${m},${j}`]: 'mid' }, msg: V.L(`把第 ${G.id + 1} 組（${before}）由小到大排好，它的中位數是 ${G.vals[m]}。${j === 0 ? '每組最多只有 5 個數字，排好一組只要常數時間，所以全部的組加起來是 O(n)。' : ''}`, `Sort group ${G.id + 1} (${before}) from small to large; its median is ${G.vals[m]}.${j === 0 ? ' Each group has at most 5 numbers, so sorting one takes constant time, and all the groups together take O(n).' : ''}`, `グループ ${G.id + 1}（${before}）を小さい順に並べると、中央値は ${G.vals[m]} です。${j === 0 ? '各グループは多くても 5 個なので、1 グループを並べるのは定数時間で済み、全グループ合わせても O(n) です。' : ''}`) });
    });
    const medStates = () => { const s = {}; groups.forEach((G, j) => { s[`${lowMid(G.vals.length)},${j}`] = 'mid'; }); return s; };
    const meds = groups.map((G) => G.vals[lowMid(G.vals.length)]);
    snap({ line: 5, states: medStates(), msg: V.L(`每一組的中位數（黃色）是 ${meds.join(', ')}，一共 ${g} 個。`, `The medians of the groups (yellow) are ${meds.join(', ')}, ${g} in all.`, `各グループの中央値（黄色）は ${meds.join(', ')} で、全部で ${g} 個です。`) });
    const x = [...meds].sort((p, q) => p - q)[lowMid(g)];
    const xs = medStates();
    groups.forEach((G, j) => { if (G.vals[lowMid(G.vals.length)] === x) xs[`${lowMid(G.vals.length)},${j}`] = 'pivot'; });
    snap({ line: 6, states: xs, msg: V.L(`對這 ${g} 個中位數，再遞迴呼叫同一個演算法，找出它們的中位數 x = ${x}（紫色）。遞迴的過程一模一樣，只是資料少了五倍，這裡直接告訴你結果。`, `Call the same algorithm recursively on these ${g} medians to find their median, x = ${x} (purple). The recursion works exactly the same way, just on five times less data, so here we simply show you the result.`, `この ${g} 個の中央値に対して同じアルゴリズムを再帰的に呼び出し、その中央値 x = ${x}（紫）を求めます。再帰の中身はまったく同じで、データが 5 分の 1 になるだけなので、ここでは結果だけをお見せします。`) });
    groups = groups.slice().sort((p, q) => p.vals[lowMid(p.vals.length)] - q.vals[lowMid(q.vals.length)]);
    const c = groups.findIndex((G) => G.vals[lowMid(G.vals.length)] === x);
    const guard = {};
    let le = 0, ge = 0;
    groups.forEach((G, j) => {
      const m = lowMid(G.vals.length);
      if (j <= c) for (let r = 0; r <= m; r++) { guard[`${r},${j}`] = 'key'; le++; }
      if (j >= c) for (let r = m; r < G.vals.length; r++) { guard[`${r},${j}`] = 'visited'; ge++; }
    });
    guard[`${lowMid(groups[c].vals.length)},${c}`] = 'pivot';
    const xs2 = {};
    groups.forEach((G, j) => { xs2[`${lowMid(G.vals.length)},${j}`] = j === c ? 'pivot' : 'mid'; });
    snap({ line: 6, states: xs2, msg: V.L(`為了看清楚，把各組依照中位數由小到大重新排列（演算法本身不需要做這一步）。現在 x = ${x} 所在的那一組，左邊的組中位數都比較小，右邊的都比較大。`, `To make it easier to see, rearrange the groups by their medians from small to large (the algorithm itself doesn't need this step). Now the groups to the left of the one holding x = ${x} all have smaller medians, and the groups to its right all have larger ones.`, `見やすくするため、各グループを中央値の小さい順に並べ替えます（アルゴリズム自体にはこの手順は要りません）。これで x = ${x} のあるグループより左のグループは中央値がどれも小さく、右のグループはどれも大きくなりました。`) });
    snap({ line: 6, states: guard, msg: V.L(`看左上角（藍色）：這些組的中位數都 ≤ x，而組裡排在中位數上面的數字又都 ≤ 中位數，所以這 ${le} 個數字（包含 x）一定都 ≤ x。同理，右下角（淡藍色）的 ${ge} 個數字一定都 ≥ x。兩邊都保證有大約 3/10 的數字。`, `Look at the upper left (blue): these groups' medians are all ≤ x, and the numbers above the median in each group are all ≤ that median, so these ${le} numbers (including x) are all guaranteed to be ≤ x. Likewise, the ${ge} numbers in the lower right (light blue) are all guaranteed to be ≥ x. Each side is guaranteed about 3/10 of the numbers.`, `左上（青）を見てください。これらのグループの中央値はどれも ≤ x で、グループ内で中央値より上にある数はどれも ≤ 中央値です。だからこの ${le} 個の数（x を含む）は必ず ≤ x です。同じように、右下（水色）の ${ge} 個の数は必ず ≥ x です。どちら側にも約 3/10 の数があることが保証されます。`) });
    const part = {};
    let L = 0, E = 0, Gt = 0;
    groups.forEach((G, j) => G.vals.forEach((v, r) => {
      if (v < x) { part[`${r},${j}`] = 'key'; L++; } else if (v > x) { part[`${r},${j}`] = 'visited'; Gt++; } else { part[`${r},${j}`] = 'pivot'; E++; }
    }));
    snap({ line: 7, states: part, msg: V.L(`用 x = ${x} 當基準點分割全部 ${n} 個數字：實際上有 ${L} 個比 x 小、${Gt} 個比 x 大。因為至少有 ${le} 個數字 ≤ x，比 x 大的最多只有 ${n - le} 個；同理，比 x 小的最多只有 ${n - ge} 個。不管接下來往哪一邊找，都不會超過大約 7n/10。`, `Partition all ${n} numbers around the pivot x = ${x}: in fact ${L} are smaller than x and ${Gt} are larger. Since at least ${le} numbers are ≤ x, at most ${n - le} can be larger than x; likewise, at most ${n - ge} can be smaller. Whichever side we search next, it won't exceed about 7n/10.`, `x = ${x} をピボットにして ${n} 個すべてを分割します。実際には x より小さいものが ${L} 個、大きいものが ${Gt} 個でした。≤ x の数が少なくとも ${le} 個あるので、x より大きい数は多くても ${n - le} 個です。同じく、x より小さい数は多くても ${n - ge} 個です。次にどちら側を探すとしても、約 7n/10 を超えることはありません。`) });
    let line, msg, answer = null;
    if (k < L) {
      line = 11; msg = V.L(`我們要的${ord(k)}，排在這 ${L} 個比 x 小的數字裡（因為 ${k + 1} ≤ ${L}）。接下來只要在這 ${L} 個數字裡，遞迴地找${ord(k)}。`, `The ${nth(k)} smallest that we want is among these ${L} numbers smaller than x (because ${k + 1} ≤ ${L}). Next we just recursively look for ${ordEn(k)} among these ${L} numbers.`, `探している${ordJa(k)}は、x より小さいこの ${L} 個の中にあります（${k + 1} ≤ ${L} だから）。次はこの ${L} 個の中で、再帰的に${ordJa(k)}を探すだけです。`);
    } else if (k < L + E) {
      line = 13; answer = x; msg = V.L(`比 x 小的剛好有 ${L} 個，所以 x = ${x} 本人就是${ord(k)}，找到了！`, `Exactly ${L} number${L === 1 ? ' is' : 's are'} smaller than x, so x = ${x} itself is ${ordEn(k)}. Found it!`, `x より小さい数はちょうど ${L} 個なので、x = ${x} 自身が${ordJa(k)}です。見つかりました！`);
    } else {
      line = 14; msg = V.L(`比 x 小或等於 x 的一共 ${L + E} 個，${ord(k)}不在它們之中，而是在 ${Gt} 個比 x 大的數字裡。接下來在它們之中，遞迴地找${ord(k - L - E)}。`, `${L + E} numbers are smaller than or equal to x, so the ${nth(k)} smallest isn't among them; it's among the ${Gt} numbers larger than x. Next we recursively look for ${ordEn(k - L - E)} among those.`, `x 以下の数は全部で ${L + E} 個なので、${ordJa(k)}はその中にはなく、x より大きい ${Gt} 個の中にあります。次はその中で、再帰的に${ordJa(k - L - E)}を探します。`);
    }
    snap({ line, states: part, msg, answer });
    const sorted = input.slice().sort((p, q) => p - q);
    snap({ line: 0, states: part, answer: sorted[k], msg: V.L(`整理一下：每一層要做 O(n) 的分組與分割，再加上兩次遞迴：一次在大約 n/5 個中位數上，一次在最多大約 7n/10 個數字上。因為 1/5 + 7/10 = 9/10 < 1，每一層的工作量會一直縮小，總時間是 O(n)，而且這是最壞情況的保證。（這一組的答案是 ${sorted[k]}。）`, `To sum up: each level does O(n) work for grouping and partitioning, plus two recursive calls, one on about n/5 medians and one on at most about 7n/10 numbers. Since 1/5 + 7/10 = 9/10 < 1, the work keeps shrinking level by level, the total time is O(n), and that's a worst-case guarantee. (The answer for this data is ${sorted[k]}.)`, `まとめましょう。各レベルでは O(n) のグループ分けと分割をして、さらに再帰を 2 回行います。1 回は約 n/5 個の中央値に対して、もう 1 回は多くても約 7n/10 個の数に対してです。1/5 + 7/10 = 9/10 < 1 なので、各レベルの仕事量はどんどん小さくなり、全体の時間は O(n) です。しかもこれは最悪の場合の保証です。（このデータの答えは ${sorted[k]} です。）`) });
    return F;
  }

  function setupMom(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['compare', V.L('正在排序的這一組', 'Group being sorted', '並べているグループ')], ['mid', V.L('每組的中位數', 'Median of each group', '各グループの中央値')], ['pivot', V.L('中位數的中位數 x', 'Median of medians x', '中央値の中央値 x')], ['key', V.L('比 x 小（或保證 ≤ x）', 'Smaller than x (or guaranteed ≤ x)', 'x より小さい（または ≤ x が保証）')], ['visited', V.L('比 x 大（或保證 ≥ x）', 'Larger than x (or guaranteed ≥ x)', 'x より大きい（または ≥ x が保証）')]]);
    const draw = V.matrix(stage, { caption: V.L('每一欄是一組，由上到下排好', 'Each column is one group, sorted from top to bottom', '1 列が 1 グループで、上から下へ並べてあります') });
    const player = new V.Player(fig, draw);
    const size = () => (V.narrow() ? V.rand(16, 20) : V.rand(26, 34));
    let data = distinct(size(), 1, 99);
    const kIn = V.el('input');
    kIn.type = 'number'; kIn.min = '1';
    const run = () => {
      kIn.max = String(data.length);
      let k = parseInt(kIn.value, 10);
      if (Number.isNaN(k)) k = Math.ceil(data.length / 2);
      k = Math.max(1, Math.min(data.length, k));
      kIn.value = String(k);
      player.load(momFrames(data, k - 1));
    };
    kIn.addEventListener('change', run);
    kIn.value = String(Math.ceil(data.length / 2));
    player.extra.append(
      V.field(V.L('要找第幾小', 'Find the k-th smallest, k =', '何番目に小さい数？'), kIn),
      V.button(V.L('找中位數', 'Find the median', '中央値を探す'), () => { kIn.value = String(Math.ceil(data.length / 2)); run(); }),
      V.button(V.L('換一組隨機數字', 'New random numbers', '別の乱数にする'), () => { data = distinct(size(), 1, 99); kIn.value = String(Math.ceil(data.length / 2)); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  function expect(F, want, label) {
    const got = F[F.length - 1].answer;
    if (String(got) !== String(want)) throw new Error(`${label}：答案應該是 ${want}，卻得到 ${got}`);
    return F;
  }

  V.register('ch09-min-max', setupMinMax, () => [
    expect(minMaxFrames([31, 7, 58, 22, 90, 14, 66, 3, 45, 72]), [3, 90, 13], 'min-max（偶數）'),
    expect(minMaxFrames([31, 7, 58, 22, 90, 14, 66, 3, 45]), [3, 90, 12], 'min-max（奇數）'),
    expect(minMaxFrames([5]), [5, 5, 0], 'min-max（一個）'),
    expect(minMaxFrames([8, 8]), [8, 8, 1], 'min-max（兩個一樣）'),
  ]);
  V.register('ch09-quickselect', setupQuickselect, () => {
    const data = [33, 8, 51, 19, 42, 5, 27, 60, 14, 38, 23, 47, 11];
    const sorted = data.slice().sort((x, y) => x - y);
    const out = [];
    [0, 6, 12, 3].forEach((k) => [1, 7, 2026].forEach((seed) => out.push(expect(quickselectFrames(data, k, seed), sorted[k], 'quickselect'))));
    out.push(expect(quickselectFrames([9], 0, 5), 9, 'quickselect（一個）'));
    return out;
  });
  V.register('ch09-median-of-medians', setupMom, () => {
    const data = [41, 7, 88, 23, 64, 12, 95, 36, 70, 3, 57, 29, 81, 16, 49, 92, 5, 68, 33, 77, 20, 59, 86, 11, 44, 98, 26, 63];
    const sorted = data.slice().sort((x, y) => x - y);
    return [0, 5, 13, 14, 20, 27].map((k) => expect(momFrames(data, k), sorted[k], 'median of medians'))
      .concat([expect(momFrames([4, 9, 1, 7, 3, 8, 2], 3), 4, 'median of medians（7 個）')]);
  });
})();
