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

  /* ------------------------------------------------------------------ */
  /* 1. 同時找最小值和最大值                                               */
  /* ------------------------------------------------------------------ */
  function minMaxFrames(input) {
    const a = input, n = a.length, F = [];
    let mn, mx, comps = 0, i;
    const snap = (o) => F.push({ arr: a, line: o.line, msg: o.msg, states: Object.assign({}, o.states || {}, mn != null ? { [mn]: 'key' } : {}, mx != null ? { [mx]: 'pivot' } : {}, o.top || {}),
      marks: Object.assign({}, mn != null ? { [mn]: '最小' } : {}, mx != null ? { [mx]: mn === mx ? '最小 最大' : '最大' } : {}), answer: o.answer });
    snap({ line: 1, msg: `要在這 ${n} 個數字裡同時找出最小值和最大值。如果一個一個看，每個數字都要和「目前最小」、「目前最大」各比一次，大約 2n 次。成對處理可以省下大約四分之一。` });
    if (n % 2) {
      mn = mx = 0; i = 1;
      snap({ line: 4, msg: `${n} 是奇數，先讓第一個數字 ${a[0]} 同時當「目前最小」和「目前最大」，不用比較。剩下的數字剛好兩兩一對。` });
    } else {
      comps++;
      if (a[0] <= a[1]) { mn = 0; mx = 1; } else { mn = 1; mx = 0; }
      i = 2;
      snap({ line: 8, states: { 0: 'compare', 1: 'compare' }, top: { [mn]: 'key', [mx]: 'pivot' }, msg: `${n} 是偶數，先比較前兩個數字 ${a[0]} 和 ${a[1]}（第 ${comps} 次比較）：小的 ${a[mn]} 當目前最小，大的 ${a[mx]} 當目前最大。` });
    }
    for (; i + 1 < n; i += 2) {
      comps++;
      const s = a[i] <= a[i + 1] ? i : i + 1, b = s === i ? i + 1 : i;
      snap({ line: 13, states: { [i]: 'compare', [i + 1]: 'compare' }, msg: `看下一對：${a[i]} 和 ${a[i + 1]}。先讓它們自己比一次（第 ${comps} 次比較），小的是 ${a[s]}、大的是 ${a[b]}。` });
      const oldMn = a[mn], oldMx = a[mx];
      comps += 2;
      const newMin = a[s] < oldMn, newMax = a[b] > oldMx;
      if (newMin) mn = s;
      if (newMax) mx = b;
      snap({ line: newMax ? 18 : newMin ? 16 : 17, states: { [s]: 'compare', [b]: 'compare' },
        msg: `小的 ${a[s]} 只需要和目前最小 ${oldMn} 比，${newMin ? `更小，換它當最小` : '沒有更小'}；大的 ${a[b]} 只需要和目前最大 ${oldMx} 比，${newMax ? `更大，換它當最大` : '沒有更大'}。這一對總共只花了 3 次比較（目前累計 ${comps} 次）。` });
    }
    const naive = Math.max(0, 2 * (n - 1));
    snap({ line: 19, msg: `完成！最小值是 ${a[mn]}，最大值是 ${a[mx]}，總共比較了 ${comps} 次。一個一個看的做法需要 2(n − 1) = ${naive} 次；成對處理每兩個數字只花 3 次，大約 3n/2。` , answer: [a[mn], a[mx], comps] });
    return F;
  }

  function setupMinMax(fig) {
    const player = V.mount(fig, (stage) => V.cells(stage), [['compare', '正在看的一對'], ['key', '目前最小'], ['pivot', '目前最大']]);
    const size = () => (V.narrow() ? 9 : 12);
    const run = (d) => player.load(minMaxFrames(d));
    player.extra.append(
      V.button('換一組隨機數字（偶數個）', () => run(Array.from({ length: size() }, () => V.rand(1, 99)))),
      V.button('換一組隨機數字（奇數個）', () => run(Array.from({ length: size() - 1 }, () => V.rand(1, 99)))),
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
    snap({ line: 1, msg: `我們要找這 ${n} 個數字裡的${ord(k)}，也就是排好之後會站在位置 ${k}（標著 k）的那個數字。quickselect 和快速排序一樣先分割，但分割完只往答案所在的那一邊繼續找。` });
    for (;;) {
      if (lo === hi) {
        snap({ line: 13, states: { [lo]: 'found' }, answer: a[lo], msg: `範圍只剩下位置 ${lo} 這一格，它一定就是答案：${a[lo]}。` });
        break;
      }
      round++;
      const r = lo + Math.floor(rnd() * (hi - lo + 1)), v = a[r];
      snap({ line: 4, states: { [r]: 'pivot' }, msg: `第 ${round} 輪：在位置 ${lo} 到 ${hi} 之間隨機挑一個基準點，挑到位置 ${r} 的 ${v}。先把它換到這一段的最右邊。` });
      [a[r], a[hi]] = [a[hi], a[r]];
      let i = lo;
      for (let j = lo; j < hi; j++) { if (a[j] < v) { [a[i], a[j]] = [a[j], a[i]]; i++; } }
      [a[i], a[hi]] = [a[hi], a[i]];
      comps += hi - lo;
      const p = i, st = {};
      for (let t = lo; t < p; t++) st[t] = 'key';
      for (let t = p + 1; t <= hi; t++) st[t] = 'visited';
      st[p] = 'pivot';
      snap({ line: 6, states: st, marks: { [p]: p === k ? 'p k' : 'p' }, msg: `分割完成（這一輪比較了 ${hi - lo} 次）：基準點 ${v} 站到了位置 ${p}。左邊 ${p - lo} 個比它小，右邊 ${hi - p} 個不比它小。` });
      if (p === k) {
        snap({ line: 8, states: { [p]: 'found' }, answer: v, msg: `基準點剛好站在位置 ${k}，所以 ${v} 就是${ord(k)}的數字，找到了！` });
        break;
      }
      if (p < k) {
        const drop = p - lo + 1;
        lo = p + 1;
        snap({ line: 10, msg: `位置 ${p} 在 k = ${k} 的左邊，答案一定在右半邊。左邊這 ${drop} 個數字（包含基準點）可以整個放下，不用再管了。接下來只看位置 ${lo} 到 ${hi}。` });
      } else {
        const drop = hi - p + 1;
        hi = p - 1;
        snap({ line: 12, msg: `位置 ${p} 在 k = ${k} 的右邊，答案一定在左半邊。右邊這 ${drop} 個數字（包含基準點）可以整個放下。接下來只看位置 ${lo} 到 ${hi}。` });
      }
    }
    const ans = F[F.length - 1].answer;
    const sortCost = Math.round(n * Math.log2(n));
    snap({ line: 0, states: { [k]: 'found' }, answer: ans, msg: `${ord(k)}的數字是 ${ans}。整個過程比較了 ${comps} 次，大約是 n = ${n} 的 ${(comps / n).toFixed(1)} 倍；如果先把整排排好，大約要 n log₂ n ≈ ${sortCost} 次。按「同一組資料、重新挑基準點」，看看運氣不同時次數怎麼變。` });
    return F;
  }

  function setupQuickselect(fig) {
    const player = V.mount(fig, (stage) => V.bars(stage), [
      ['pivot', '基準點'], ['key', '比基準點小'], ['visited', '不比基準點小'], ['found', '答案'], ['dim', '已經放下、不用再找的部分'],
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
      V.field('要找第幾小', kIn),
      V.button('找中位數', () => { kIn.value = String(Math.ceil(data.length / 2)); run(); }),
      V.button('同一組資料、重新挑基準點', run),
      V.button('換一組隨機數字', () => { data = distinct(size(), 5, 60); run(); }),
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
    const labels = () => groups.map((G) => `第${G.id + 1}組`);
    const snap = (o) => F.push({ grid: gridOf(), colLabels: labels(), states: o.states || {}, colStates: o.colStates || {}, line: o.line, msg: o.msg, answer: o.answer });
    const last = n - 5 * (g - 1);
    snap({ line: 1, msg: `我們要在這 ${n} 個數字裡找${ord(k)}。median of medians 不靠運氣，而是花一點力氣，找出一個「保證不會太差」的基準點。` });
    snap({ line: 4, msg: `第一步：照原本的順序，每 5 個一組，直直地排成一欄，一共 ${g} 組${last < 5 ? `（最後一組只有 ${last} 個）` : ''}。` });
    groups.forEach((G, j) => {
      const before = G.vals.join(', ');
      G.vals.sort((x, y) => x - y);
      const m = lowMid(G.vals.length);
      snap({ line: 4, colStates: { [j]: 'compare' }, states: { [`${m},${j}`]: 'mid' }, msg: `把第 ${G.id + 1} 組（${before}）由小到大排好，它的中位數是 ${G.vals[m]}。${j === 0 ? '每組最多只有 5 個數字，排好一組只要常數時間，所以全部的組加起來是 O(n)。' : ''}` });
    });
    const medStates = () => { const s = {}; groups.forEach((G, j) => { s[`${lowMid(G.vals.length)},${j}`] = 'mid'; }); return s; };
    const meds = groups.map((G) => G.vals[lowMid(G.vals.length)]);
    snap({ line: 5, states: medStates(), msg: `每一組的中位數（黃色）是 ${meds.join(', ')}，一共 ${g} 個。` });
    const x = [...meds].sort((p, q) => p - q)[lowMid(g)];
    const xs = medStates();
    groups.forEach((G, j) => { if (G.vals[lowMid(G.vals.length)] === x) xs[`${lowMid(G.vals.length)},${j}`] = 'pivot'; });
    snap({ line: 6, states: xs, msg: `對這 ${g} 個中位數，再遞迴呼叫同一個演算法，找出它們的中位數 x = ${x}（紫色）。遞迴的過程一模一樣，只是資料少了五倍，這裡直接告訴你結果。` });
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
    snap({ line: 6, states: xs2, msg: `為了看清楚，把各組依照中位數由小到大重新排列（演算法本身不需要做這一步）。現在 x = ${x} 所在的那一組，左邊的組中位數都比較小，右邊的都比較大。` });
    snap({ line: 6, states: guard, msg: `看左上角（藍色）：這些組的中位數都 ≤ x，而組裡排在中位數上面的數字又都 ≤ 中位數，所以這 ${le} 個數字（包含 x）一定都 ≤ x。同理，右下角（淡藍色）的 ${ge} 個數字一定都 ≥ x。兩邊都保證有大約 3/10 的數字。` });
    const part = {};
    let L = 0, E = 0, Gt = 0;
    groups.forEach((G, j) => G.vals.forEach((v, r) => {
      if (v < x) { part[`${r},${j}`] = 'key'; L++; } else if (v > x) { part[`${r},${j}`] = 'visited'; Gt++; } else { part[`${r},${j}`] = 'pivot'; E++; }
    }));
    snap({ line: 7, states: part, msg: `用 x = ${x} 當基準點分割全部 ${n} 個數字：實際上有 ${L} 個比 x 小、${Gt} 個比 x 大。因為至少有 ${le} 個數字 ≤ x，比 x 大的最多只有 ${n - le} 個；同理，比 x 小的最多只有 ${n - ge} 個。不管接下來往哪一邊找，都不會超過大約 7n/10。` });
    let line, msg, answer = null;
    if (k < L) {
      line = 11; msg = `我們要的${ord(k)}，排在這 ${L} 個比 x 小的數字裡（因為 ${k + 1} ≤ ${L}）。接下來只要在這 ${L} 個數字裡，遞迴地找${ord(k)}。`;
    } else if (k < L + E) {
      line = 13; answer = x; msg = `比 x 小的剛好有 ${L} 個，所以 x = ${x} 本人就是${ord(k)}，找到了！`;
    } else {
      line = 14; msg = `比 x 小或等於 x 的一共 ${L + E} 個，${ord(k)}不在它們之中，而是在 ${Gt} 個比 x 大的數字裡。接下來在它們之中，遞迴地找${ord(k - L - E)}。`;
    }
    snap({ line, states: part, msg, answer });
    const sorted = input.slice().sort((p, q) => p - q);
    snap({ line: 0, states: part, answer: sorted[k], msg: `整理一下：每一層要做 O(n) 的分組與分割，再加上兩次遞迴：一次在大約 n/5 個中位數上，一次在最多大約 7n/10 個數字上。因為 1/5 + 7/10 = 9/10 < 1，每一層的工作量會一直縮小，總時間是 O(n)，而且這是最壞情況的保證。（這一組的答案是 ${sorted[k]}。）` });
    return F;
  }

  function setupMom(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['compare', '正在排序的這一組'], ['mid', '每組的中位數'], ['pivot', '中位數的中位數 x'], ['key', '比 x 小（或保證 ≤ x）'], ['visited', '比 x 大（或保證 ≥ x）']]);
    const draw = V.matrix(stage, { caption: '每一欄是一組，由上到下排好' });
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
      V.field('要找第幾小', kIn),
      V.button('找中位數', () => { kIn.value = String(Math.ceil(data.length / 2)); run(); }),
      V.button('換一組隨機數字', () => { data = distinct(size(), 1, 99); kIn.value = String(Math.ceil(data.length / 2)); run(); }),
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
