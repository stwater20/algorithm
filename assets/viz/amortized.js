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
    const svg = V.svg('svg', { role: 'img', 'aria-label': '每次操作的實際成本長條圖' });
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
      text({ x: left, y: 30 }, 'font-size: 11px; fill: var(--muted, #6b6b73)', '藍色長條：每次操作的實際成本　橘色折線：到目前為止的平均成本');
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
      if (credits) bits.forEach((b, i) => { if (b) m[pos(i)] = '存1'; });
      return m;
    };
    const note = () => {
      const t = costs.length;
      if (!t) return '還沒有任何操作';
      return credits
        ? `${t} 次加一，實際成本總和 ${total} ≤ 2 × ${t}${b0 ? ` + 預存的 ${b0}` : ''} = ${2 * t + b0}；存款（1 的個數）= ${bits.filter(Boolean).length}`
        : `${t} 次操作，實際成本總和 ${total}，平均每次 ${fmt(total / t)}`;
    };
    const snap = (o) => F.push({
      cells: bits.slice().reverse(), indexLabels: range(0, k - 1).map((i) => String(k - 1 - i)), marks: marks(),
      costs: costs.slice(), maxOps: ops.length, yMax, ref: credits ? { value: 2, label: '攤銷成本 2' } : null, note: note(), fresh, ...o,
    });

    snap({
      line: 1,
      msg: credits
        ? `這是一個 ${k} 位元的二進位計數器，最右邊是第 0 位（最低位），現在的值是 ${value()}（${bin()}）。每次「加一」的成本，就是這次翻轉了幾個位元。${b0 ? `每個 1 底下的「存1」代表它身上存著 1 元。一開始就是 1 的那 ${b0} 個位元，我們先假設它們已經預存好了，等一下會把這 ${b0} 元算進帳裡。` : ''}`
        : `這是一個 ${k} 位元的計數器，現在的值是 ${value()}（${bin()}）。這一次我們要讓「加一」和「減一」輪流發生，看看攤銷的保證會發生什麼事。`,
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
            ? `第 ${t + 1} 次操作是加一：${k} 個位元全部都是 1，每一個都要翻成 0，計數器會繞回 0（溢位）。`
            : ones
              ? `第 ${t + 1} 次操作是加一（現在是 ${value()}）：最右邊有 ${ones} 個連續的 1（黃色），它們都要進位翻成 0，接著把第 ${i} 位的 0（藍色）翻成 1。`
              : `第 ${t + 1} 次操作是加一（現在是 ${value()}）：第 0 位就是 0，直接把它翻成 1 就好。`,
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
        if (!credits) msg = `變成 ${value()}（${bin()}），翻了 ${cost} 個位元，實際成本 ${cost}。`;
        else if (i === k) msg = `變成 ${value()}（${bin()}）。這次翻了 ${cost} 個位元，全部都用那些 1 身上的存款支付，我們付的 2 元一毛都沒用到。`;
        else if (ones) msg = `變成 ${value()}（${bin()}）。這次翻了 ${cost} 個位元，實際成本 ${cost}：翻成 0 的 ${ones} 個位元，用它們身上原本存的 ${ones} 元支付；新的 1 收 2 元，1 元付翻轉、1 元存在它身上。我們只付了 2 元。`;
        else msg = `變成 ${value()}（${bin()}）。只翻了 1 個位元，實際成本 1。我們付 2 元：1 元付這次的翻轉，另外 1 元存在新的 1 身上。`;
        snap({ line: i === k ? 9 : 7, states: done, msg });
      } else {
        let i = 0;
        while (i < k && bits[i] === 0) i++;
        const zeros = i;
        const st = {};
        for (let j = 0; j < zeros; j++) st[pos(j)] = 'compare';
        if (i < k) st[pos(i)] = 'key';
        snap({ line: 0, states: st, msg: `第 ${t + 1} 次操作是減一（現在是 ${value()}）：最右邊有 ${zeros} 個連續的 0，它們都要借位翻成 1，${i < k ? `再把第 ${i} 位的 1 翻成 0。` : '計數器會繞回最大值。'}` });
        for (let j = 0; j < zeros; j++) bits[j] = 1;
        if (i < k) bits[i] = 0;
        const cost = zeros + (i < k ? 1 : 0);
        costs.push(cost);
        total += cost;
        fresh = true;
        const done = {};
        for (let j = 0; j < zeros; j++) done[pos(j)] = 'swap';
        if (i < k) done[pos(i)] = 'swap';
        snap({ line: 0, states: done, msg: `變成 ${value()}（${bin()}），翻了 ${cost} 個位元。${ops[t + 1] === '+' ? '下一次加一又會把它們全部翻回來。' : ''}在這個位置來回，每一次都要付 ${cost} 左右的成本，平均起來完全沒有變便宜。` });
      }
    });

    fresh = false;
    const t = ops.length;
    snap({
      line: 0,
      msg: credits && !b0
        ? `${t} 次加一一共翻了 ${total} 個位元，平均每次 ${fmt(total / t)} 個，沒有超過 2。雖然偶爾會有一次翻很多位元，但那些位元身上早就存好了錢，所以每次加一的攤銷成本都是 2。`
        : credits
          ? `${t} 次加一一共翻了 ${total} 個位元。除了每次付的 2 元，一開始那 ${b0} 個 1 身上還有預存的 ${b0} 元，所以保證是：總成本 ≤ 2 × ${t} + ${b0} = ${2 * t + b0}。加一的次數越多，那筆預存的錢就越微不足道，平均每次仍然是 O(1)。`
        : `${t} 次操作一共翻了 ${total} 個位元，平均每次 ${fmt(total / t)} 個，幾乎和位元數 ${k} 一樣多。只要允許減一，就可以一直卡在最貴的地方來回，「每次加一平均 O(1)」的保證就不成立了。`,
    });
    return F;
  }

  function setupCounter(fig) {
    const k = V.narrow() ? 6 : 8;
    const player = cellsAndChart(fig, [['compare', '準備翻轉的位元'], ['key', '翻成 1 的位元'], ['swap', '剛剛翻成 0 的位元']], {});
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
      V.field('從哪個數字開始加 16 次', startBox),
      V.button('從 0 開始', () => run(0, plus(16))),
      V.button('接近溢位的情況', () => run(2 ** k - 4, plus(8))),
      V.button('加一、減一輪流（保證會失效）', () => run(2 ** (k - 1) - 1, ['+', '-', '+', '-', '+', '-', '+', '-'])),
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
    const ref = mode === 'plus1' ? null : { value: 3, label: '攤銷成本 3' };
    // 先跑一次算出最大成本，讓縱軸固定不動
    const yMax = Math.max(4, ...simulateCosts(mode, big, ops));
    const total = () => costs.reduce((a, b) => a + b, 0);
    const note = () => {
      const t = costs.length;
      return t ? `${t} 次操作，實際成本總和 ${total()}，平均每次 ${fmt(total() / t)}　｜　容量 ${cap}，裝了 ${items.length} 個` : `容量 ${cap}，裝了 ${items.length} 個`;
    };
    const slots = () => range(0, cap - 1).map((i) => (i < items.length ? items[i] : null));
    const snap = (o) => F.push({ cells: slots(), costs: costs.slice(), maxOps: ops.length, yMax, ref, note: note(), fresh, ...o });
    const allIdx = (n, cls) => Object.fromEntries(range(0, n - 1).map((i) => [i, cls]));

    const intro = {
      double: `一開始表格還沒有任何空間（容量 0）。我們要連續放進 ${ops.length} 個元素，每放一個的成本是 1；表格滿了就換一個「兩倍大」的新表格，把舊元素一個一個搬過去，搬一個的成本也是 1。`,
      plus1: `這一次換成比較小氣的做法：表格滿了，只換一個「多一格」的新表格。一樣連續放進 ${ops.length} 個元素，看看搬家的成本會怎麼累積。`,
      half: `表格的容量是 ${cap}，裡面放了 ${items.length} 個元素。這次的規則是：滿了就加倍，只要裝的數量掉到一半，就馬上縮成一半。接下來會刪除、插入交錯進行。`,
      quarter: `表格的容量是 ${cap}，裡面放了 ${items.length} 個元素。這次的規則是：滿了就加倍，但要等到裝的數量掉到四分之一，才縮成一半。操作順序和「一半就縮小」那一組完全一樣。`,
    }[mode];
    snap({ line: shrinking ? 8 : 2, msg: intro });

    ops.forEach((op, t) => {
      fresh = false;
      if (op === 'push') {
        let copied = 0;
        if (items.length === cap) {
          const newCap = cap === 0 ? 1 : mode === 'plus1' ? cap + 1 : cap * 2;
          if (cap === 0) {
            snap({ line: 4, msg: `第 ${t + 1} 次操作：插入。表格還沒有任何空間，先配置一個容量 1 的表格。` });
          } else {
            snap({ line: 3, states: allIdx(cap, 'compare'), msg: `第 ${t + 1} 次操作：插入。可是表格已經滿了（${items.length} / ${cap}），要先搬家：配置一個容量 ${newCap} 的新表格。` });
          }
          copied = items.length;
          cap = newCap;
          if (copied) snap({ line: 18, states: allIdx(copied, 'swap'), msg: `把舊表格的 ${copied} 個元素一個一個搬到新表格，光是搬家就花了 ${copied} 的成本。新表格的容量是 ${cap}。` });
        }
        label++;
        items.push(label);
        costs.push(1 + copied);
        fresh = true;
        snap({
          line: 5,
          states: { [items.length - 1]: 'key' },
          msg: copied
            ? `把新元素 ${label} 放進第 ${items.length - 1} 格，成本 1。這一次的實際成本是 1 + ${copied} = ${1 + copied}，比平常貴很多。${{
              double: '不過新表格多出了一大半空位，接下來會有一段很便宜的日子。',
              quarter: '不過新表格多出了一大半空位，接下來會有一段很便宜的日子。',
              plus1: '更糟的是新表格又滿了，下一次插入還得再搬一次家。',
              half: `可是表格現在裝了 ${items.length} 個、容量 ${cap}，只要再刪掉一個，就又回到一半了。`,
            }[mode]}`
            : `${t === 0 || costs.length === 1 ? '' : `第 ${t + 1} 次操作：插入。`}還有空位，直接把 ${label} 放進第 ${items.length - 1} 格，成本只有 1。`,
        });
      } else {
        const gone = items.pop();
        let copied = 0;
        const limit = mode === 'half' ? cap / 2 : cap / 4;
        const shrink = cap > 1 && items.length <= limit;
        if (!shrink) {
          costs.push(1);
          fresh = true;
          snap({ line: 9, states: { [items.length]: 'dim' }, msg: `第 ${t + 1} 次操作：刪除最後一個元素 ${gone}，成本 1。現在裝了 ${items.length} 個，${mode === 'half' ? `還沒有掉到一半（${limit}）` : `還沒有掉到四分之一（${limit}）`}，不用縮小。` });
        } else {
          snap({ line: 11, states: { ...allIdx(items.length, 'compare'), [items.length]: 'dim' }, msg: `第 ${t + 1} 次操作：刪除最後一個元素 ${gone}。現在只裝了 ${items.length} 個，${mode === 'half' ? `等於容量 ${cap} 的一半` : `只剩容量 ${cap} 的四分之一`}，依照規則要縮成容量 ${cap / 2}。` });
          copied = items.length;
          cap /= 2;
          costs.push(1 + copied);
          fresh = true;
          snap({ line: 18, states: allIdx(copied, 'swap'), msg: `把 ${copied} 個元素搬到容量 ${cap} 的新表格，這一次的實際成本是 1 + ${copied} = ${1 + copied}。${mode === 'half' ? '注意：新表格現在剛好是滿的！' : '縮小之後表格剛好半滿，不管接下來是插入還是刪除，都還有很多緩衝。'}` });
        }
      }
    });

    fresh = false;
    const t = ops.length, sum = total(), avg = fmt(sum / t);
    const outro = {
      double: `${t} 次插入的實際成本總和是 ${sum}，平均每次 ${avg}，沒有超過 3。搬家雖然偶爾很貴，但每次搬完，表格都多出一半的空位，之後很長一段時間都很便宜。`,
      plus1: `${t} 次插入的實際成本總和是 ${sum}，平均每次 ${avg}，而且越來越貴：每次都要搬家，總成本大約是 n² / 2。只多一格實在太小氣了，倍數成長才是關鍵。`,
      half: `${t} 次操作的實際成本總和是 ${sum}，平均每次 ${avg}。在「剛好一半」的附近來回插入、刪除，每一次都要搬家，這種來回抖動就是不能在一半就縮小的原因。`,
      quarter: `${t} 次操作的實際成本總和是 ${sum}，平均每次 ${avg}。因為縮小之後表格是半滿的，要再插入或刪除很多次，才會碰到下一次搬家，所以攤銷成本仍然是常數。`,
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
    const player = cellsAndChart(fig, [['key', '剛放進去的元素'], ['compare', '滿了／準備搬家'], ['swap', '搬到新表格的元素'], ['dim', '剛被刪除的位置']], {});
    const modeSel = V.el('select');
    [['double', '滿了就加倍'], ['plus1', '滿了只多一格'], ['half', '加倍＋剩一半就縮小'], ['quarter', '加倍＋剩四分之一才縮小']].forEach(([v, l]) => {
      const o = V.el('option', null, l);
      o.value = v;
      modeSel.append(o);
    });
    const run = () => player.load(tableFrames(modeSel.value, big));
    modeSel.addEventListener('change', run);
    player.extra.append(V.field('成長與縮小的規則', modeSel));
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
