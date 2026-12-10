/*
 * 第 16 章 攤銷分析的互動圖解
 *   ch16-counter        二進位計數器：每次加一翻了幾個位元？每個 1 身上都存著 1 元
 *   ch16-dynamic-table  動態表格：滿了就加倍、太空就縮小，下方長條圖記錄每次操作的實際成本
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  const range = (lo, hi) => { const r = []; for (let k = lo; k <= hi; k++) r.push(k); return r; };
  const fmt = (x) => (Number.isInteger(x) ? String(x) : x.toFixed(2));

  /** 上下兩個畫面：上面是格子（figure 原本的 .viz-stage），下面是成本長條圖。 */
  function cellsAndChart(fig, legendItems, cellOpts) {
    const top = fig.querySelector('.viz-stage');
    top.setAttribute('aria-hidden', 'true');
    V.legend(fig, legendItems);
    const bottom = V.el('div', 'viz-stage');
    bottom.setAttribute('aria-hidden', 'true');
    top.after(bottom);
    const drawCells = V.cells(top, cellOpts);
    const drawChart = costChart(bottom);
    return new V.Player(fig, (f) => { drawCells(f); drawChart(f); });
  }

  /**
   * 自己畫的成本長條圖。frame 需要：costs（到目前為止每次操作的實際成本）、maxOps（這一組總共幾次操作）、
   * yMax（縱軸上限）、ref（{ value, label }，攤銷成本的參考線，可省略）、note（圖上方的一行說明）。
   */
  function costChart(stage) {
    const svg = V.svg('svg', { role: 'img', 'aria-label': V.L('每次操作的實際成本長條圖', 'Bar chart of the actual cost of each operation', '各操作の実際のコストの棒グラフ') });
    svg.style.display = 'block';
    svg.style.width = '100%';
    svg.style.height = 'auto';
    stage.replaceChildren(svg);
    const text = (attrs, style, value) => {
      const e = V.svg('text', { ...attrs, style }, svg);
      e.textContent = value;
      return e;
    };
    return (f) => {
      const W = 620, H = 190, left = 34, right = 12, top = 40, bottom = 26;
      const plotH = H - top - bottom, plotW = W - left - right;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      const n = Math.max(1, f.maxOps), yMax = Math.max(1, f.yMax);
      const y = (v) => top + plotH - (v / yMax) * plotH;
      const slot = plotW / n, bw = Math.max(3, slot * 0.66);
      // 橫軸與刻度
      V.svg('line', { x1: left, y1: y(0), x2: W - right, y2: y(0), style: 'stroke: var(--line-strong, rgba(60, 60, 90, 0.24)); stroke-width: 1.5' }, svg);
      const step = yMax > 12 ? 5 : yMax > 6 ? 2 : 1;
      for (let v = step; v <= yMax; v += step) {
        V.svg('line', { x1: left, y1: y(v), x2: W - right, y2: y(v), style: 'stroke: var(--line, rgba(60, 60, 90, 0.12)); stroke-width: 1' }, svg);
        text({ x: left - 6, y: y(v) }, 'font-size: 11px; fill: var(--muted, #6b6b73); text-anchor: end; dominant-baseline: central', String(v));
      }
      text({ x: left, y: 14 }, 'font-size: 12.5px; font-weight: 700; fill: var(--ink, #1d1d1f)', f.note || '');
      // 長條：每次操作的實際成本
      const costs = f.costs || [];
      costs.forEach((c, k) => {
        const x = left + k * slot + (slot - bw) / 2;
        const last = k === costs.length - 1 && f.fresh;
        V.svg('rect', {
          x, y: y(c), width: bw, height: Math.max(1, y(0) - y(c)), rx: Math.min(4, bw / 3),
          style: `fill: ${last ? 'var(--c-compare, #ffc21a)' : 'var(--c-key, #0a84ff)'}; opacity: ${last ? 1 : 0.78}`,
        }, svg);
        if (slot >= 16) text({ x: x + bw / 2, y: y(c) - 6 }, 'font-size: 10.5px; fill: var(--muted, #6b6b73); text-anchor: middle', String(c));
      });
      // 到目前為止的平均成本
      if (costs.length) {
        let sum = 0;
        const pts = costs.map((c, k) => { sum += c; return `${left + k * slot + slot / 2},${y(sum / (k + 1))}`; });
        if (costs.length > 1) V.svg('polyline', { points: pts.join(' '), style: 'fill: none; stroke: var(--c-current, #ff9500); stroke-width: 2.5; stroke-linejoin: round' }, svg);
        const [px, py] = pts[pts.length - 1].split(',').map(Number);
        V.svg('circle', { cx: px, cy: py, r: 3.5, style: 'fill: var(--c-current, #ff9500)' }, svg);
      }
      // 攤銷成本的參考線
      if (f.ref) {
        V.svg('line', { x1: left, y1: y(f.ref.value), x2: W - right, y2: y(f.ref.value), style: 'stroke: var(--c-path, #5e5ce6); stroke-width: 2; stroke-dasharray: 6 4' }, svg);
        text({ x: W - right, y: y(f.ref.value) - 6 }, 'font-size: 11.5px; font-weight: 700; fill: var(--c-path, #5e5ce6); text-anchor: end', f.ref.label);
      }
      text({ x: left, y: 30 }, 'font-size: 11px; fill: var(--muted, #6b6b73)', V.L('藍色長條：每次操作的實際成本　橘色折線：到目前為止的平均成本', 'Blue bars: actual cost of each operation · Orange line: average cost so far', '青い棒：各操作の実際のコスト　オレンジの線：これまでの平均コスト'));
    };
  }

  /* ------------------------------------------------------------------ */
  /* 1. 二進位計數器                                                      */
  /* ------------------------------------------------------------------ */
  function counterFrames(k, start, ops) {
    const bits = range(0, k - 1).map((i) => (start >> i) & 1);   // bits[0] 是最低位
    const credits = ops.every((o) => o === '+');                 // 只有加一的時候，記帳法的存款才說得通
    const value = () => bits.reduce((v, b, i) => v + (b << i), 0);
    const bin = () => bits.slice().reverse().join('');
    const pos = (i) => k - 1 - i;                                 // 第 i 位畫在第幾格（最高位在左邊）
    const costs = [];
    const yMax = Math.max(k, 4);
    const F = [];
    let total = 0, fresh = false;
    const b0 = bits.filter(Boolean).length;                        // 一開始就有幾個 1（預存的錢）
    const marks = () => {
      const m = {};
      if (credits) bits.forEach((b, i) => { if (b) m[pos(i)] = V.L('存1', '$1', '¥1'); });
      return m;
    };
    const note = () => {
      const t = costs.length;
      if (!t) return V.L('還沒有任何操作', 'No operations yet', 'まだ操作していません');
      return credits
        ? V.L(
          `${t} 次加一，實際成本總和 ${total} ≤ 2 × ${t}${b0 ? ` + 預存的 ${b0}` : ''} = ${2 * t + b0}；存款（1 的個數）= ${bits.filter(Boolean).length}`,
          `${t} increments: total actual cost ${total} ≤ 2 × ${t}${b0 ? ` + ${b0} prepaid` : ''} = ${2 * t + b0}; credit (number of 1s) = ${bits.filter(Boolean).length}`,
          `${t} 回の加算：実際のコストの合計 ${total} ≤ 2 × ${t}${b0 ? ` + 前払いの ${b0}` : ''} = ${2 * t + b0}；貯金（1 の個数）= ${bits.filter(Boolean).length}`)
        : V.L(
          `${t} 次操作，實際成本總和 ${total}，平均每次 ${fmt(total / t)}`,
          `${t} operations: total actual cost ${total}, average ${fmt(total / t)} per operation`,
          `${t} 回の操作：実際のコストの合計 ${total}、1 回あたり平均 ${fmt(total / t)}`);
    };
    const snap = (o) => F.push({
      cells: bits.slice().reverse(), indexLabels: range(0, k - 1).map((i) => String(k - 1 - i)), marks: marks(),
      costs: costs.slice(), maxOps: ops.length, yMax, ref: credits ? { value: 2, label: V.L('攤銷成本 2', 'Amortized cost 2', '償却コスト 2') } : null, note: note(), fresh, ...o,
    });

    snap({
      line: 1,
      msg: credits
        ? V.L(
          `這是一個 ${k} 位元的二進位計數器，最右邊是第 0 位（最低位），現在的值是 ${value()}（${bin()}）。每次「加一」的成本，就是這次翻轉了幾個位元。${b0 ? `每個 1 底下的「存1」代表它身上存著 1 元。一開始就是 1 的那 ${b0} 個位元，我們先假設它們已經預存好了，等一下會把這 ${b0} 元算進帳裡。` : ''}`,
          `This is a ${k}-bit binary counter. The rightmost box is bit 0 (the lowest bit), and the current value is ${value()} (${bin()}). The cost of each "add one" is the number of bits it flips.${b0 ? ` The "$1" under each 1 means $1 of credit is stored on that bit. For the ${b0} ${b0 === 1 ? 'bit' : 'bits'} that start out as 1, we assume the money was prepaid, and we'll count that $${b0} in the books later.` : ''}`,
          `これは ${k} ビットの 2 進カウンターです。いちばん右が第 0 ビット（最下位）で、いまの値は ${value()}（${bin()}）です。「1 を足す」ときのコストは、そのとき反転したビットの数です。${b0 ? `各 1 の下の「¥1」は、そのビットに 1 円が貯金してあることを表します。最初から 1 になっている ${b0} 個のビットは、お金が前払いしてあるものとし、あとでこの ${b0} 円も帳簿に含めます。` : ''}`)
        : V.L(
          `這是一個 ${k} 位元的計數器，現在的值是 ${value()}（${bin()}）。這一次我們要讓「加一」和「減一」輪流發生，看看攤銷的保證會發生什麼事。`,
          `This is a ${k}-bit counter, currently at ${value()} (${bin()}). This time we'll alternate "add one" and "subtract one" and see what happens to the amortized guarantee.`,
          `これは ${k} ビットのカウンターで、いまの値は ${value()}（${bin()}）です。今回は「1 を足す」と「1 を引く」を交互に行い、償却の保証がどうなるか見てみます。`),
    });

    ops.forEach((op, t) => {
      fresh = false;
      if (op === '+') {
        let i = 0;
        while (i < k && bits[i] === 1) i++;
        const ones = i;
        const st = {};
        for (let j = 0; j < ones; j++) st[pos(j)] = 'compare';
        if (i < k) st[pos(i)] = 'key';
        snap({
          line: 3,
          states: st,
          msg: i === k
            ? V.L(`第 ${t + 1} 次操作是加一：${k} 個位元全部都是 1，每一個都要翻成 0，計數器會繞回 0（溢位）。`, `Operation ${t + 1} is "add one": all ${k} bits are 1, so every one of them flips to 0 and the counter wraps around to 0 (an overflow).`, `${t + 1} 回目の操作は 1 を足すことです。${k} 個のビットがすべて 1 なので、どれも 0 に反転し、カウンターは 0 に戻ります（オーバーフロー）。`)
            : ones
              ? V.L(`第 ${t + 1} 次操作是加一（現在是 ${value()}）：最右邊有 ${ones} 個連續的 1（黃色），它們都要進位翻成 0，接著把第 ${i} 位的 0（藍色）翻成 1。`, `Operation ${t + 1} is "add one" (currently ${value()}): the ${ones} trailing ${ones === 1 ? '1' : '1s'} at the right end (yellow) all carry and flip to 0, and then the 0 in bit ${i} (blue) flips to 1.`, `${t + 1} 回目の操作は 1 を足すことです（いまは ${value()}）。右端に 1 が ${ones} 個続いていて（黄色）、どれも繰り上がって 0 に反転します。続いて第 ${i} ビットの 0（青）を 1 に反転します。`)
              : V.L(`第 ${t + 1} 次操作是加一（現在是 ${value()}）：第 0 位就是 0，直接把它翻成 1 就好。`, `Operation ${t + 1} is "add one" (currently ${value()}): bit 0 is a 0, so we just flip it to 1.`, `${t + 1} 回目の操作は 1 を足すことです（いまは ${value()}）。第 0 ビットが 0 なので、それを 1 に反転するだけです。`),
        });
        for (let j = 0; j < ones; j++) bits[j] = 0;
        if (i < k) bits[i] = 1;
        const cost = ones + (i < k ? 1 : 0);
        costs.push(cost);
        total += cost;
        fresh = true;
        const done = {};
        for (let j = 0; j < ones; j++) done[pos(j)] = 'swap';
        if (i < k) done[pos(i)] = 'key';
        let msg;
        if (!credits) msg = V.L(`變成 ${value()}（${bin()}），翻了 ${cost} 個位元，實際成本 ${cost}。`, `Now it's ${value()} (${bin()}): ${cost} ${cost === 1 ? 'bit' : 'bits'} flipped, for an actual cost of ${cost}.`, `${value()}（${bin()}）になりました。${cost} ビットを反転したので、実際のコストは ${cost} です。`);
        else if (i === k) msg = V.L(`變成 ${value()}（${bin()}）。這次翻了 ${cost} 個位元，全部都用那些 1 身上的存款支付，我們付的 2 元一毛都沒用到。`, `Now it's ${value()} (${bin()}). This time ${cost} bits flipped, all paid for with the credit stored on those 1s, so the $2 we paid wasn't even touched.`, `${value()}（${bin()}）になりました。今回は ${cost} ビットを反転しましたが、すべてそれらの 1 に貯金してあったお金で払えたので、私たちが払った 2 円にはまったく手をつけていません。`);
        else if (ones) msg = V.L(`變成 ${value()}（${bin()}）。這次翻了 ${cost} 個位元，實際成本 ${cost}：翻成 0 的 ${ones} 個位元，用它們身上原本存的 ${ones} 元支付；新的 1 收 2 元，1 元付翻轉、1 元存在它身上。我們只付了 2 元。`, `Now it's ${value()} (${bin()}). This time ${cost} bits flipped, for an actual cost of ${cost}: the ${ones} ${ones === 1 ? 'bit' : 'bits'} that flipped to 0 paid with the $${ones} already stored on them, and the new 1 was charged $2, with $1 paying for its flip and $1 stored on it. We paid only $2.`, `${value()}（${bin()}）になりました。今回は ${cost} ビットを反転し、実際のコストは ${cost} です。0 に反転した ${ones} 個のビットは、もともと貯金してあった ${ones} 円で支払います。新しい 1 には 2 円を払い、1 円で反転を支払い、1 円をそこに貯金します。私たちが払ったのは 2 円だけです。`);
        else msg = V.L(`變成 ${value()}（${bin()}）。只翻了 1 個位元，實際成本 1。我們付 2 元：1 元付這次的翻轉，另外 1 元存在新的 1 身上。`, `Now it's ${value()} (${bin()}). Only 1 bit flipped, for an actual cost of 1. We pay $2: $1 for this flip, and the other $1 is stored on the new 1.`, `${value()}（${bin()}）になりました。反転したのは 1 ビットだけで、実際のコストは 1 です。2 円を払い、1 円でこの反転を支払い、残りの 1 円を新しい 1 に貯金します。`);
        snap({ line: i === k ? 9 : 7, states: done, msg });
      } else {
        let i = 0;
        while (i < k && bits[i] === 0) i++;
        const zeros = i;
        const st = {};
        for (let j = 0; j < zeros; j++) st[pos(j)] = 'compare';
        if (i < k) st[pos(i)] = 'key';
        snap({
          line: 0,
          states: st,
          msg: V.L(
            `第 ${t + 1} 次操作是減一（現在是 ${value()}）：最右邊有 ${zeros} 個連續的 0，它們都要借位翻成 1，${i < k ? `再把第 ${i} 位的 1 翻成 0。` : '計數器會繞回最大值。'}`,
            `Operation ${t + 1} is "subtract one" (currently ${value()}): the ${zeros} trailing ${zeros === 1 ? '0' : '0s'} at the right end all borrow and flip to 1, ${i < k ? `and then the 1 in bit ${i} flips to 0.` : 'and the counter wraps around to its largest value.'}`,
            `${t + 1} 回目の操作は 1 を引くことです（いまは ${value()}）。右端に 0 が ${zeros} 個続いていて、どれも繰り下がって 1 に反転します。${i < k ? `続いて第 ${i} ビットの 1 を 0 に反転します。` : 'カウンターは最大値に戻ります。'}`),
        });
        for (let j = 0; j < zeros; j++) bits[j] = 1;
        if (i < k) bits[i] = 0;
        const cost = zeros + (i < k ? 1 : 0);
        costs.push(cost);
        total += cost;
        fresh = true;
        const done = {};
        for (let j = 0; j < zeros; j++) done[pos(j)] = 'swap';
        if (i < k) done[pos(i)] = 'swap';
        snap({
          line: 0,
          states: done,
          msg: V.L(
            `變成 ${value()}（${bin()}），翻了 ${cost} 個位元。${ops[t + 1] === '+' ? '下一次加一又會把它們全部翻回來。' : ''}在這個位置來回，每一次都要付 ${cost} 左右的成本，平均起來完全沒有變便宜。`,
            `Now it's ${value()} (${bin()}): ${cost} bits flipped. ${ops[t + 1] === '+' ? 'The next "add one" will flip them all right back. ' : ''}Bouncing back and forth here costs about ${cost} every single time, so on average it doesn't get any cheaper.`,
            `${value()}（${bin()}）になり、${cost} ビットを反転しました。${ops[t + 1] === '+' ? '次に 1 を足すと、また全部が元に戻ります。' : ''}この位置を行ったり来たりすると毎回 ${cost} 前後のコストがかかり、平均してもまったく安くなりません。`),
        });
      }
    });

    fresh = false;
    const t = ops.length;
    snap({
      line: 0,
      msg: credits && !b0
        ? V.L(
          `${t} 次加一一共翻了 ${total} 個位元，平均每次 ${fmt(total / t)} 個，沒有超過 2。雖然偶爾會有一次翻很多位元，但那些位元身上早就存好了錢，所以每次加一的攤銷成本都是 2。`,
          `${t} increments flipped ${total} bits in all, an average of ${fmt(total / t)} per increment, which doesn't exceed 2. Now and then one increment flips many bits, but those bits had money saved up long before, so the amortized cost of every increment is 2.`,
          `${t} 回の加算で反転したビットは合計 ${total} 個、1 回あたり平均 ${fmt(total / t)} 個で、2 を超えていません。ときどき一度にたくさんのビットを反転しますが、それらのビットにはとっくにお金が貯金してあるので、どの加算も償却コストは 2 です。`)
        : credits
          ? V.L(
            `${t} 次加一一共翻了 ${total} 個位元。除了每次付的 2 元，一開始那 ${b0} 個 1 身上還有預存的 ${b0} 元，所以保證是：總成本 ≤ 2 × ${t} + ${b0} = ${2 * t + b0}。加一的次數越多，那筆預存的錢就越微不足道，平均每次仍然是 O(1)。`,
            `${t === 1 ? 'The 1 increment' : `${t} increments`} flipped ${total} bits in all. Besides the $2 paid each time, ${b0 === 1 ? 'the single 1 at the start carried' : `the ${b0} bits that started as 1 carried`} $${b0} of prepaid money, so the guarantee is: total cost ≤ 2 × ${t} + ${b0} = ${2 * t + b0}. The more increments you do, the less that prepaid money matters, and the average is still O(1) per increment.`,
            `${t} 回の加算で反転したビットは合計 ${total} 個です。毎回払う 2 円のほかに、最初からあった ${b0} 個の 1 には前払いの ${b0} 円があるので、保証は「合計コスト ≤ 2 × ${t} + ${b0} = ${2 * t + b0}」です。加算の回数が増えるほど、この前払い分は取るに足らなくなり、1 回あたりの平均はやはり O(1) です。`)
        : V.L(
          `${t} 次操作一共翻了 ${total} 個位元，平均每次 ${fmt(total / t)} 個，幾乎和位元數 ${k} 一樣多。只要允許減一，就可以一直卡在最貴的地方來回，「每次加一平均 O(1)」的保證就不成立了。`,
          `${t} operations flipped ${total} bits in all, an average of ${fmt(total / t)} each, almost as many as the number of bits, ${k}. Once subtracting one is allowed, you can keep bouncing back and forth at the most expensive spot, and the guarantee "each increment costs O(1) on average" no longer holds.`,
          `${t} 回の操作で反転したビットは合計 ${total} 個、1 回あたり平均 ${fmt(total / t)} 個で、ビット数 ${k} とほとんど同じです。1 を引く操作を許すと、いちばん高くつく場所でずっと行ったり来たりできるので、「1 を足すのは平均 O(1)」という保証は成り立たなくなります。`),
    });
    return F;
  }

  function setupCounter(fig) {
    const k = V.narrow() ? 6 : 8;
    const player = cellsAndChart(fig, [
      ['compare', V.L('準備翻轉的位元', 'Bits about to flip', 'これから反転するビット')],
      ['key', V.L('翻成 1 的位元', 'Bit flipped to 1', '1 に反転したビット')],
      ['swap', V.L('剛剛翻成 0 的位元', 'Bits just flipped to 0', 'いま 0 に反転したビット')],
    ], {});
    const startBox = V.el('input');
    startBox.type = 'number';
    startBox.min = '0';
    startBox.max = String(2 ** k - 1);
    startBox.value = '0';
    const plus = (n) => Array(n).fill('+');
    const run = (start, ops) => { startBox.value = String(start); player.load(counterFrames(k, start, ops)); };
    startBox.addEventListener('change', () => {
      const v = Math.max(0, Math.min(2 ** k - 1, parseInt(startBox.value, 10) || 0));
      run(v, plus(16));
    });
    player.extra.append(
      V.field(V.L('從哪個數字開始加 16 次', 'Start value (then add one 16 times)', '開始する数（ここから 16 回足す）'), startBox),
      V.button(V.L('從 0 開始', 'Start from 0', '0 から始める'), () => run(0, plus(16))),
      V.button(V.L('接近溢位的情況', 'Close to overflow', 'オーバーフロー直前'), () => run(2 ** k - 4, plus(8))),
      V.button(V.L('加一、減一輪流（保證會失效）', 'Alternate +1 and −1 (the guarantee breaks)', '+1 と −1 を交互に（保証が崩れる）'), () => run(2 ** (k - 1) - 1, ['+', '-', '+', '-', '+', '-', '+', '-'])),
    );
    run(0, plus(16));
  }

  /* ------------------------------------------------------------------ */
  /* 2. 動態表格                                                          */
  /* ------------------------------------------------------------------ */
  const SHRINK_OPS = ['pop', 'push', 'pop', 'push', 'pop', 'pop', 'pop', 'pop', 'pop', 'push'];

  /**
   * mode：'double'（滿了就加倍）、'plus1'（滿了只多一格）、'half'（剩一半就縮小，會抖動）、'quarter'（剩四分之一才縮成一半）
   * big：畫面上最大的容量（桌面 16、手機 8）
   */
  function tableFrames(mode, big) {
    let cap = 0;
    let items = [];
    let label = 0;
    const shrinking = mode === 'half' || mode === 'quarter';
    if (shrinking) {
      cap = big;
      items = range(1, big / 2 + 1);
      label = items.length;
    }
    const ops = shrinking ? SHRINK_OPS : Array(mode === 'plus1' ? Math.min(big, 12) : big).fill('push');
    const costs = [];
    const F = [];
    let fresh = false;
    const ref = mode === 'plus1' ? null : { value: 3, label: V.L('攤銷成本 3', 'Amortized cost 3', '償却コスト 3') };
    // 先跑一次算出最大成本，讓縱軸固定不動
    const yMax = Math.max(4, ...simulateCosts(mode, big, ops));
    const total = () => costs.reduce((a, b) => a + b, 0);
    const note = () => {
      const t = costs.length;
      return t
        ? V.L(`${t} 次操作，實際成本總和 ${total()}，平均每次 ${fmt(total() / t)}　｜　容量 ${cap}，裝了 ${items.length} 個`, `${t} operations: total actual cost ${total()}, average ${fmt(total() / t)} | capacity ${cap}, holding ${items.length}`, `${t} 回の操作：実際のコストの合計 ${total()}、平均 ${fmt(total() / t)}　｜　容量 ${cap}、要素 ${items.length} 個`)
        : V.L(`容量 ${cap}，裝了 ${items.length} 個`, `Capacity ${cap}, holding ${items.length}`, `容量 ${cap}、要素 ${items.length} 個`);
    };
    const slots = () => range(0, cap - 1).map((i) => (i < items.length ? items[i] : null));
    const snap = (o) => F.push({ cells: slots(), costs: costs.slice(), maxOps: ops.length, yMax, ref, note: note(), fresh, ...o });
    const allIdx = (n, cls) => Object.fromEntries(range(0, n - 1).map((i) => [i, cls]));

    const intro = {
      double: V.L(
        `一開始表格還沒有任何空間（容量 0）。我們要連續放進 ${ops.length} 個元素，每放一個的成本是 1；表格滿了就換一個「兩倍大」的新表格，把舊元素一個一個搬過去，搬一個的成本也是 1。`,
        `At first the table has no space at all (capacity 0). We'll insert ${ops.length} elements in a row, and putting in each one costs 1. When the table is full, we switch to a new table "twice as big" and move the old elements over one at a time; moving each one also costs 1.`,
        `最初、表には場所がまったくありません（容量 0）。要素を続けて ${ops.length} 個入れます。1 つ入れるコストは 1 です。表がいっぱいになったら「2 倍の大きさ」の新しい表に替え、古い要素を 1 つずつ移します。1 つ移すコストも 1 です。`),
      plus1: V.L(
        `這一次換成比較小氣的做法：表格滿了，只換一個「多一格」的新表格。一樣連續放進 ${ops.length} 個元素，看看搬家的成本會怎麼累積。`,
        `This time we try a stingier approach: when the table is full, we switch to a new table with just "one more slot." Again we insert ${ops.length} elements in a row; watch how the moving costs pile up.`,
        `今回はけちなやり方に変えます。表がいっぱいになったら、「1 マスだけ大きい」新しい表に替えます。同じように要素を続けて ${ops.length} 個入れて、引っ越しのコストがどう積み重なるか見てみましょう。`),
      half: V.L(
        `表格的容量是 ${cap}，裡面放了 ${items.length} 個元素。這次的規則是：滿了就加倍，只要裝的數量掉到一半，就馬上縮成一半。接下來會刪除、插入交錯進行。`,
        `The table has capacity ${cap} and holds ${items.length} elements. This time the rule is: double when full, and as soon as the number of elements drops to half, shrink to half right away. Next, deletes and inserts will take turns.`,
        `表の容量は ${cap} で、要素が ${items.length} 個入っています。今回のルールは「いっぱいになったら 2 倍にし、要素数が半分まで減ったらすぐに半分に縮める」です。このあと削除と挿入を交互に行います。`),
      quarter: V.L(
        `表格的容量是 ${cap}，裡面放了 ${items.length} 個元素。這次的規則是：滿了就加倍，但要等到裝的數量掉到四分之一，才縮成一半。操作順序和「一半就縮小」那一組完全一樣。`,
        `The table has capacity ${cap} and holds ${items.length} elements. This time the rule is: double when full, but wait until the number of elements drops to a quarter before shrinking to half. The sequence of operations is exactly the same as in the "shrink at half" run.`,
        `表の容量は ${cap} で、要素が ${items.length} 個入っています。今回のルールは「いっぱいになったら 2 倍にするが、要素数が 4 分の 1 まで減るのを待ってから半分に縮める」です。操作の順番は「半分で縮める」ときとまったく同じです。`),
    }[mode];
    snap({ line: shrinking ? 8 : 2, msg: intro });

    ops.forEach((op, t) => {
      fresh = false;
      if (op === 'push') {
        let copied = 0;
        if (items.length === cap) {
          const newCap = cap === 0 ? 1 : mode === 'plus1' ? cap + 1 : cap * 2;
          if (cap === 0) {
            snap({ line: 4, msg: V.L(`第 ${t + 1} 次操作：插入。表格還沒有任何空間，先配置一個容量 1 的表格。`, `Operation ${t + 1}: insert. The table has no space yet, so first allocate a table of capacity 1.`, `${t + 1} 回目の操作：挿入。表にはまだ場所がないので、まず容量 1 の表を用意します。`) });
          } else {
            snap({ line: 3, states: allIdx(cap, 'compare'), msg: V.L(`第 ${t + 1} 次操作：插入。可是表格已經滿了（${items.length} / ${cap}），要先搬家：配置一個容量 ${newCap} 的新表格。`, `Operation ${t + 1}: insert. But the table is already full (${items.length} / ${cap}), so we have to move first: allocate a new table of capacity ${newCap}.`, `${t + 1} 回目の操作：挿入。ところが表はもういっぱい（${items.length} / ${cap}）なので、先に引っ越しが必要です。容量 ${newCap} の新しい表を用意します。`) });
          }
          copied = items.length;
          cap = newCap;
          if (copied) snap({ line: 18, states: allIdx(copied, 'swap'), msg: V.L(`把舊表格的 ${copied} 個元素一個一個搬到新表格，光是搬家就花了 ${copied} 的成本。新表格的容量是 ${cap}。`, `Move the old table's ${copied} ${copied === 1 ? 'element' : 'elements'} into the new table one at a time; the move alone costs ${copied}. The new table has capacity ${cap}.`, `古い表の要素 ${copied} 個を 1 つずつ新しい表に移します。引っ越しだけで ${copied} のコストがかかりました。新しい表の容量は ${cap} です。`) });
        }
        label++;
        items.push(label);
        costs.push(1 + copied);
        fresh = true;
        snap({
          line: 5,
          states: { [items.length - 1]: 'key' },
          msg: copied
            ? V.L(
              `把新元素 ${label} 放進第 ${items.length - 1} 格，成本 1。這一次的實際成本是 1 + ${copied} = ${1 + copied}，比平常貴很多。${{
              double: '不過新表格多出了一大半空位，接下來會有一段很便宜的日子。',
              quarter: '不過新表格多出了一大半空位，接下來會有一段很便宜的日子。',
              plus1: '更糟的是新表格又滿了，下一次插入還得再搬一次家。',
              half: `可是表格現在裝了 ${items.length} 個、容量 ${cap}，只要再刪掉一個，就又回到一半了。`,
            }[mode]}`,
              `Put the new element ${label} into slot ${items.length - 1}, at a cost of 1. This operation's actual cost is 1 + ${copied} = ${1 + copied}, much more than usual. ${{
                double: 'But the new table has plenty of free slots, so a stretch of cheap days lies ahead.',
                quarter: 'But the new table has plenty of free slots, so a stretch of cheap days lies ahead.',
                plus1: 'Worse, the new table is full again, so the next insert will have to move all over again.',
                half: `But the table now holds ${items.length} with capacity ${cap}, so deleting just one more brings it right back to half.`,
              }[mode]}`,
              `新しい要素 ${label} を第 ${items.length - 1} マスに入れます。コストは 1 です。今回の実際のコストは 1 + ${copied} = ${1 + copied} で、ふだんよりずっと高くつきました。${{
                double: 'でも新しい表には空きがたっぷりあるので、しばらくは安い日々が続きます。',
                quarter: 'でも新しい表には空きがたっぷりあるので、しばらくは安い日々が続きます。',
                plus1: 'さらに悪いことに、新しい表はもういっぱいなので、次の挿入でもまた引っ越しです。',
                half: `でも表には今 ${items.length} 個入っていて容量は ${cap} なので、あと 1 つ削除すればまた半分に戻ってしまいます。`,
              }[mode]}`)
            : V.L(
              `${t === 0 || costs.length === 1 ? '' : `第 ${t + 1} 次操作：插入。`}還有空位，直接把 ${label} 放進第 ${items.length - 1} 格，成本只有 1。`,
              `${t === 0 || costs.length === 1 ? '' : `Operation ${t + 1}: insert. `}There's a free slot, so ${label} goes straight into slot ${items.length - 1}, at a cost of just 1.`,
              `${t === 0 || costs.length === 1 ? '' : `${t + 1} 回目の操作：挿入。`}空きがあるので、${label} をそのまま第 ${items.length - 1} マスに入れます。コストはたった 1 です。`),
        });
      } else {
        const gone = items.pop();
        let copied = 0;
        const limit = mode === 'half' ? cap / 2 : cap / 4;
        const shrink = cap > 1 && items.length <= limit;
        if (!shrink) {
          costs.push(1);
          fresh = true;
          snap({
            line: 9,
            states: { [items.length]: 'dim' },
            msg: V.L(
              `第 ${t + 1} 次操作：刪除最後一個元素 ${gone}，成本 1。現在裝了 ${items.length} 個，${mode === 'half' ? `還沒有掉到一半（${limit}）` : `還沒有掉到四分之一（${limit}）`}，不用縮小。`,
              `Operation ${t + 1}: delete the last element, ${gone}, at a cost of 1. It now holds ${items.length}, which ${mode === 'half' ? `hasn't dropped to half (${limit})` : `hasn't dropped to a quarter (${limit})`} yet, so there's no need to shrink.`,
              `${t + 1} 回目の操作：最後の要素 ${gone} を削除します。コストは 1 です。いまは ${items.length} 個で、${mode === 'half' ? `まだ半分（${limit}）まで減っていない` : `まだ 4 分の 1（${limit}）まで減っていない`}ので、縮める必要はありません。`),
          });
        } else {
          snap({
            line: 11,
            states: { ...allIdx(items.length, 'compare'), [items.length]: 'dim' },
            msg: V.L(
              `第 ${t + 1} 次操作：刪除最後一個元素 ${gone}。現在只裝了 ${items.length} 個，${mode === 'half' ? `等於容量 ${cap} 的一半` : `只剩容量 ${cap} 的四分之一`}，依照規則要縮成容量 ${cap / 2}。`,
              `Operation ${t + 1}: delete the last element, ${gone}. Now it holds only ${items.length}, ${mode === 'half' ? `exactly half of the capacity ${cap}` : `just a quarter of the capacity ${cap}`}, so by the rule it shrinks to capacity ${cap / 2}.`,
              `${t + 1} 回目の操作：最後の要素 ${gone} を削除します。いまは ${items.length} 個しかなく、${mode === 'half' ? `容量 ${cap} のちょうど半分な` : `容量 ${cap} の 4 分の 1 しかない`}ので、ルールにしたがって容量 ${cap / 2} に縮めます。`),
          });
          copied = items.length;
          cap /= 2;
          costs.push(1 + copied);
          fresh = true;
          snap({
            line: 18,
            states: allIdx(copied, 'swap'),
            msg: V.L(
              `把 ${copied} 個元素搬到容量 ${cap} 的新表格，這一次的實際成本是 1 + ${copied} = ${1 + copied}。${mode === 'half' ? '注意：新表格現在剛好是滿的！' : '縮小之後表格剛好半滿，不管接下來是插入還是刪除，都還有很多緩衝。'}`,
              `Move ${copied} ${copied === 1 ? 'element' : 'elements'} into a new table of capacity ${cap}; this operation's actual cost is 1 + ${copied} = ${1 + copied}. ${mode === 'half' ? 'Notice: the new table is now exactly full!' : 'After shrinking, the table is exactly half full, so whether the next operation is an insert or a delete, there is plenty of room to spare.'}`,
              `${copied} 個の要素を容量 ${cap} の新しい表に移します。今回の実際のコストは 1 + ${copied} = ${1 + copied} です。${mode === 'half' ? '注意：新しい表はちょうどいっぱいです！' : '縮めたあとの表はちょうど半分埋まっているので、次が挿入でも削除でも、まだ余裕がたっぷりあります。'}`),
          });
        }
      }
    });

    fresh = false;
    const t = ops.length, sum = total(), avg = fmt(sum / t);
    const outro = {
      double: V.L(
        `${t} 次插入的實際成本總和是 ${sum}，平均每次 ${avg}，沒有超過 3。搬家雖然偶爾很貴，但每次搬完，表格都多出一半的空位，之後很長一段時間都很便宜。`,
        `The ${t} inserts cost ${sum} in total, an average of ${avg} each, which doesn't exceed 3. Moving is occasionally expensive, but after every move half the table is free, so things stay cheap for a long while afterward.`,
        `${t} 回の挿入の実際のコストの合計は ${sum}、1 回あたり平均 ${avg} で、3 を超えていません。引っ越しはときどき高くつきますが、引っ越すたびに表の半分が空くので、そのあとは長いあいだ安く済みます。`),
      plus1: V.L(
        `${t} 次插入的實際成本總和是 ${sum}，平均每次 ${avg}，而且越來越貴：每次都要搬家，總成本大約是 n² / 2。只多一格實在太小氣了，倍數成長才是關鍵。`,
        `The ${t} inserts cost ${sum} in total, an average of ${avg} each, and it keeps getting more expensive: every insert has to move, so the total cost is about n² / 2. Adding one slot is far too stingy; growing by a multiple is the key.`,
        `${t} 回の挿入の実際のコストの合計は ${sum}、1 回あたり平均 ${avg} で、しかもどんどん高くなります。毎回引っ越しが必要なので、合計コストはおよそ n² / 2 です。1 マスだけ増やすのはけちすぎます。何倍かに増やすことが鍵です。`),
      half: V.L(
        `${t} 次操作的實際成本總和是 ${sum}，平均每次 ${avg}。在「剛好一半」的附近來回插入、刪除，每一次都要搬家，這種來回抖動就是不能在一半就縮小的原因。`,
        `The ${t} operations cost ${sum} in total, an average of ${avg} each. Inserting and deleting back and forth around "exactly half" forces a move every time; this thrashing is why you can't shrink at half.`,
        `${t} 回の操作の実際のコストの合計は ${sum}、1 回あたり平均 ${avg} です。「ちょうど半分」の付近で挿入と削除を繰り返すと、毎回引っ越しが起きます。このばたつき（スラッシング）こそ、半分で縮めてはいけない理由です。`),
      quarter: V.L(
        `${t} 次操作的實際成本總和是 ${sum}，平均每次 ${avg}。因為縮小之後表格是半滿的，要再插入或刪除很多次，才會碰到下一次搬家，所以攤銷成本仍然是常數。`,
        `The ${t} operations cost ${sum} in total, an average of ${avg} each. Since the table is half full after shrinking, it takes many more inserts or deletes to reach the next move, so the amortized cost is still a constant.`,
        `${t} 回の操作の実際のコストの合計は ${sum}、1 回あたり平均 ${avg} です。縮めたあとの表は半分埋まっているので、次の引っ越しまでには挿入や削除をたくさん行う必要があります。だから償却コストはやはり定数です。`),
    }[mode];
    snap({ line: 0, msg: outro });
    return F;
  }

  /** 只算出每次操作的成本（不產生 frames），用來決定圖表的縱軸。 */
  function simulateCosts(mode, big, ops) {
    let cap = 0, num = 0;
    const shrinking = mode === 'half' || mode === 'quarter';
    if (shrinking) { cap = big; num = big / 2 + 1; }
    return ops.map((op) => {
      if (op === 'push') {
        let c = 1;
        if (num === cap) { c += num; cap = cap === 0 ? 1 : mode === 'plus1' ? cap + 1 : cap * 2; }
        num++;
        return c;
      }
      num--;
      const limit = mode === 'half' ? cap / 2 : cap / 4;
      if (cap > 1 && num <= limit) { cap /= 2; return 1 + num; }
      return 1;
    });
  }

  function setupTable(fig) {
    const big = V.narrow() ? 8 : 16;
    const player = cellsAndChart(fig, [
      ['key', V.L('剛放進去的元素', 'Element just inserted', 'いま入れた要素')],
      ['compare', V.L('滿了／準備搬家', 'Full / about to move', 'いっぱい／引っ越し準備')],
      ['swap', V.L('搬到新表格的元素', 'Element moved to the new table', '新しい表に移した要素')],
      ['dim', V.L('剛被刪除的位置', 'Slot just emptied by a delete', 'いま削除した場所')],
    ], {});
    const modeSel = V.el('select');
    [
      ['double', V.L('滿了就加倍', 'Double when full', 'いっぱいなら 2 倍')],
      ['plus1', V.L('滿了只多一格', 'Add one slot when full', 'いっぱいなら 1 マス追加')],
      ['half', V.L('加倍＋剩一半就縮小', 'Double + shrink at half', '2 倍＋半分で縮小')],
      ['quarter', V.L('加倍＋剩四分之一才縮小', 'Double + shrink at a quarter', '2 倍＋4 分の 1 で縮小')],
    ].forEach(([v, l]) => {
      const o = V.el('option', null, l);
      o.value = v;
      modeSel.append(o);
    });
    const run = () => player.load(tableFrames(modeSel.value, big));
    modeSel.addEventListener('change', run);
    player.extra.append(V.field(V.L('成長與縮小的規則', 'Rule for growing and shrinking', '拡大と縮小のルール'), modeSel));
    run();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch16-counter', setupCounter, () => [
    counterFrames(8, 0, Array(16).fill('+')), counterFrames(8, 252, Array(8).fill('+')),
    counterFrames(8, 127, ['+', '-', '+', '-']), counterFrames(3, 7, ['+']),
  ]);
  V.register('ch16-dynamic-table', setupTable, () => [
    tableFrames('double', 16), tableFrames('plus1', 16), tableFrames('half', 16), tableFrames('quarter', 16),
    tableFrames('double', 8), tableFrames('half', 8), tableFrames('quarter', 8),
  ]);
})();
