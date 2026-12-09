/*
 * 補充章節　van Emde Boas 樹（宇宙大小 u = 16）
 *   ext-veb-successor  位元向量、4 個叢集與 summary；一步一步找後繼（successor）
 *   ext-veb-insert     插入：最小值放在外面，讓每一層只需要一次真正的遞迴
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const U = 16, SQ = 4;

  /* ------------------------------------------------------------------ */
  /* 純資料結構：遞迴的 vEB 樹（u 是 2 的次方）                           */
  /* ------------------------------------------------------------------ */
  function makeVeb(u) {
    const T = { u, min: null, max: null };
    if (u > 2) {
      const k = Math.round(Math.log2(u));
      T.lower = 2 ** Math.floor(k / 2);   // 每個叢集的大小
      T.upper = 2 ** Math.ceil(k / 2);    // 叢集的個數，也是 summary 的大小
      T.summary = makeVeb(T.upper);
      T.cluster = Array.from({ length: T.upper }, () => makeVeb(T.lower));
    }
    return T;
  }
  const high = (T, x) => Math.floor(x / T.lower);
  const low = (T, x) => x % T.lower;
  const index = (T, h, l) => h * T.lower + l;

  function member(T, x) {
    if (x === T.min || x === T.max) return true;
    if (T.u === 2) return false;
    return member(T.cluster[high(T, x)], low(T, x));
  }

  function insert(T, x) {
    if (T.min === null) { T.min = x; T.max = x; return; }
    if (x < T.min) { const t = T.min; T.min = x; x = t; }
    if (T.u > 2) {
      const h = high(T, x), l = low(T, x);
      if (T.cluster[h].min === null) {
        insert(T.summary, h);
        T.cluster[h].min = l;
        T.cluster[h].max = l;
      } else {
        insert(T.cluster[h], l);
      }
    }
    if (x > T.max) T.max = x;
  }

  function successor(T, x) {
    if (T.u === 2) return x === 0 && T.max === 1 ? 1 : null;
    if (T.min !== null && x < T.min) return T.min;
    const h = high(T, x), l = low(T, x), ml = T.cluster[h].max;
    if (ml !== null && l < ml) return index(T, h, successor(T.cluster[h], l));
    const sc = successor(T.summary, h);
    return sc === null ? null : index(T, sc, T.cluster[sc].min);
  }

  const build = (set) => { const T = makeVeb(U); set.forEach((x) => insert(T, x)); return T; };
  const members = (T) => V.span(0, U - 1).filter((x) => member(T, x));
  const show = (v) => (v === null ? '—' : v);
  const braces = (list) => (list.length ? `{${list.join(', ')}}` : '空集合 ∅');

  /** 用一句話說明「在大小 4 的小結構 c 裡，找 y 的後繼」是怎麼得到答案的。 */
  function explainSmall(c, y) {
    const s = successor(c, y);
    if (c.min === null) return { s, text: '它是空的，裡面沒有任何數字' };
    if (y < c.min) return { s, text: `${y} 比它的 min ${c.min} 小，所以直接回答 ${c.min}` };
    const h = high(c, y), l = low(c, y);
    return {
      s,
      text: `它的 min 是 ${c.min}，${y} 不比它小；再把 ${y} 拆成 high = ${h}、low = ${l}，在更小的、大小 2 的結構裡套用同樣的規則，${s === null ? '找不到更大的數字' : `得到 ${s}`}`,
    };
  }

  /* ------------------------------------------------------------------ */
  /* 一個 frame = 位元向量 + 外面的 min/max + 叢集表格                    */
  /* ------------------------------------------------------------------ */
  function model(T, hl) {
    const bits = [], bitStates = {}, bitMarks = {}, grid = [];
    for (let i = 0; i < U; i++) {
      const on = member(T, i);
      bits.push(on ? 1 : 0);
      if (on) bitStates[i] = 'visited';
    }
    if (T.min !== null) bitMarks[T.min] = 'min';
    for (let h = 0; h < SQ; h++) {
      const c = T.cluster[h], row = [];
      for (let l = 0; l < SQ; l++) row.push(member(c, l) ? 1 : '');
      row.push(member(T.summary, h) ? 1 : 0, show(c.min), show(c.max));
      grid.push(row);
    }
    Object.assign(bitStates, hl.bits || {});
    Object.entries(hl.marks || {}).forEach(([i, m]) => { bitMarks[i] = bitMarks[i] ? `${m} ${bitMarks[i]}` : m; });
    return {
      bits, bitStates, bitMarks,
      top: [show(T.min), show(T.max)], topStates: hl.top || {},
      grid, gridStates: hl.cells || {}, rowStates: hl.rows || {},
    };
  }

  function successorFrames(set, x) {
    const T = build(set), F = [];
    const snap = (line, msg, hl = {}) => F.push(Object.assign(model(T, Object.assign({ marks: { [x]: 'x' } }, hl, { bits: Object.assign({ [x]: 'key' }, hl.bits || {}) })), { line, msg }));
    const list = members(T);
    snap(1, `要找 ${x} 的後繼（successor）：集合裡「比 ${x} 大」的數字中，最小的那一個。目前的集合是 ${braces(list)}。${T.min === null ? '' : `注意：最小值 ${T.min} 只記在上方的 min 欄位，叢集表格裡沒有它。`}`);
    const finish = (ans, how) => {
      snap(0, ans === null
        ? `${x} 沒有後繼。${how}`
        : `successor(${x}) = ${ans}。${how}`, ans === null ? {} : { bits: { [ans]: 'found' }, marks: { [ans]: '答案' } });
      return F;
    };
    const recap = '回頭看看：每一層最多只做「一次」真正的遞迴（不是進叢集、就是進 summary），其他都是讀 min、max 這種一步就完成的動作。大小從 u 變成 √u、再變成 √√u……所以只需要 O(log log u) 層。';
    if (T.min === null) {
      snap(4, '整個結構是空的（min 是空的），沒有任何數字，當然也就沒有後繼。', { top: { 0: 'compare' } });
      return finish(null, '在空集合裡找後繼，答案一定是「沒有」。');
    }
    if (x < T.min) {
      snap(5, `${x} 比整體的最小值 ${T.min} 還小，答案就是 ${T.min}。只看了一個欄位，連叢集都不用碰。`, { top: { 0: 'found' }, bits: { [T.min]: 'found' } });
      return finish(T.min, '這是最快的情況：一步就完成。');
    }
    snap(4, `${x} 不比整體的最小值 ${T.min} 小，所以答案不會是 min，要往叢集裡找。`, { top: { 0: 'compare' } });
    const h = high(T, x), l = low(T, x);
    snap(6, `把 ${x} 拆成兩半：high(${x}) = ⌊${x} / 4⌋ = ${h}，low(${x}) = ${x} mod 4 = ${l}。也就是說，${x} 住在叢集 ${h} 的第 ${l} 格。`, { rows: { [h]: 'current' }, cells: { [`${h},${l}`]: 'key' } });
    const c = T.cluster[h], ml = c.max;
    if (ml !== null && l < ml) {
      snap(8, `叢集 ${h} 的 max 是 ${ml}（代表 ${index(T, h, ml)}），比 ${l} 大，所以答案一定就在叢集 ${h} 裡面，而且只要往這個叢集遞迴一次就好。`, { rows: { [h]: 'current' }, cells: { [`${h},${l}`]: 'key', [`${h},6`]: 'compare' } });
      const inner = explainSmall(c, l), ans = index(T, h, inner.s);
      snap(9, `在叢集 ${h} 裡找 ${l} 的後繼（叢集本身也是一棵大小 4 的 vEB 樹）：${inner.text}。合回原本的編號：${h} × 4 + ${inner.s} = ${ans}。`, { rows: { [h]: 'current' }, cells: { [`${h},${l}`]: 'key', [`${h},${inner.s}`]: 'found' }, bits: { [ans]: 'found' } });
      return finish(ans, recap);
    }
    snap(8, ml === null
      ? `叢集 ${h} 是空的（它的 max 是空的），答案不會在這裡，要去後面的叢集找。`
      : `叢集 ${h} 的 max 只有 ${ml}，沒有比 ${l} 大的數字，所以答案不在這個叢集，要去後面的叢集找。`, { rows: { [h]: 'current' }, cells: { [`${h},${l}`]: 'key', [`${h},6`]: 'compare' } });
    const inner = explainSmall(T.summary, h), sc = inner.s;
    const sumCells = {};
    for (let r = h + 1; r < SQ; r++) sumCells[`${r},4`] = 'compare';
    if (sc !== null) sumCells[`${sc},4`] = 'found';
    snap(10, `在 summary 裡找 ${h} 的後繼，也就是「叢集 ${h} 後面，第一個不是空的叢集」。summary 也是一棵大小 4 的 vEB 樹：${inner.text}。這是這一層唯一一次真正的遞迴。`, { rows: { [h]: 'current' }, cells: sumCells });
    if (sc === null) {
      snap(12, `叢集 ${h} 後面的叢集全都是空的，所以比 ${x} 大的數字一個也沒有。`, { cells: sumCells });
      return finish(null, recap);
    }
    const cmin = T.cluster[sc].min, ans = index(T, sc, cmin);
    snap(13, `答案就是叢集 ${sc} 的最小值。它的 min 欄位寫著 ${cmin}，直接讀出來就好，不用再往下遞迴。合回原本的編號：${sc} × 4 + ${cmin} = ${ans}。`, { rows: { [sc]: 'current' }, cells: { [`${sc},4`]: 'found', [`${sc},5`]: 'found', [`${sc},${cmin}`]: 'found' }, bits: { [ans]: 'found' } });
    return finish(ans, recap);
  }

  function insertFrames(set, x) {
    const T = build(set), F = [];
    const snap = (line, msg, hl = {}) => F.push(Object.assign(model(T, hl), { line, msg }));
    if (member(T, x)) {
      snap(0, `${x} 已經在集合裡了，不需要再插入一次。點一下下方位元向量裡的 1，可以把它刪掉。`, { bits: { [x]: 'key' } });
      return F;
    }
    snap(1, `要把 ${x} 插入${members(T).length ? `集合 ${braces(members(T))}` : '一個空的集合'}。`, { bits: { [x]: 'key' }, marks: { [x]: 'x' } });
    if (T.min === null) {
      T.min = x;
      T.max = x;
      snap(3, `整個結構原本是空的：只要把 min 和 max 都設成 ${x} 就完成了，連叢集和 summary 都不用碰。這就是「最小值放在外面」的第一個好處。`, { top: { 0: 'found', 1: 'found' }, bits: { [x]: 'found' } });
      snap(0, `插入完成，集合變成 ${braces(members(T))}。`);
      return F;
    }
    let y = x;
    if (y < T.min) {
      const old = T.min;
      T.min = y;
      y = old;
      snap(6, `${x} 比目前的 min ${old} 還小：讓 ${x} 坐上 min 的位置，改成把舊的最小值 ${old} 往下放進叢集。`, { top: { 0: 'changed' }, bits: { [x]: 'found', [old]: 'key' } });
    } else {
      snap(5, `${x} 沒有比目前的 min ${T.min} 小，min 不用換，${x} 要往下放進叢集裡。`, { top: { 0: 'compare' }, bits: { [x]: 'key' } });
    }
    const h = high(T, y), l = low(T, y);
    snap(8, `high(${y}) = ${h}、low(${y}) = ${l}：${y} 要放進叢集 ${h} 的第 ${l} 格。`, { rows: { [h]: 'current' }, cells: { [`${h},${l}`]: 'key' }, bits: { [y]: 'key' } });
    if (T.cluster[h].min === null) {
      snap(9, `叢集 ${h} 目前是空的（它的 min 是空的）。`, { rows: { [h]: 'current' }, cells: { [`${h},5`]: 'compare' } });
      insert(T.summary, h);
      snap(10, `先在 summary 裡登記「叢集 ${h} 現在有東西了」：summary 的第 ${h} 格變成 1。這是這一層唯一一次真正的遞迴。`, { rows: { [h]: 'current' }, cells: { [`${h},4`]: 'changed' } });
      T.cluster[h].min = l;
      T.cluster[h].max = l;
      snap(11, `叢集 ${h} 原本是空的，所以只要把它的 min 和 max 都設成 ${l}，一步就完成，不需要再往下遞迴。`, { rows: { [h]: 'current' }, cells: { [`${h},5`]: 'changed', [`${h},6`]: 'changed', [`${h},${l}`]: 'found' } });
    } else {
      insert(T.cluster[h], l);
      snap(13, `叢集 ${h} 原本就有東西，summary 早就登記過了，不用動。只要遞迴地把 ${l} 插進叢集 ${h}，這是這一層唯一一次真正的遞迴。`, { rows: { [h]: 'current' }, cells: { [`${h},${l}`]: 'found' } });
    }
    if (y > T.max) {
      const old = T.max;
      T.max = y;
      snap(15, `${y} 比原本的 max ${old} 大，更新 max = ${y}。`, { top: { 1: 'changed' } });
    }
    snap(0, `插入完成，集合變成 ${braces(members(T))}。不管走哪一條路，每一層都只有一次真正的遞迴：叢集原本是空的，就遞迴進 summary、叢集本身一步搞定；叢集原本不空，就只遞迴進叢集。所以插入也是 O(log log u)。`, { bits: { [x]: 'found' } });
    return F;
  }

  /* ------------------------------------------------------------------ */
  /* 畫面                                                                */
  /* ------------------------------------------------------------------ */
  function layout(fig, legendItems) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const bitsDiv = V.el('div', 'viz-stage viz-sub');
    const topDiv = V.el('div', 'viz-stage viz-sub');
    const gridDiv = V.el('div', 'viz-stage viz-sub');
    stage.replaceChildren(
      V.el('p', 'viz-caption', '位元向量：16 個位置，1 代表這個數字在集合裡（點一下可以切換）'), bitsDiv,
      V.el('p', 'viz-caption', '放在最外面的 min 與 max'), topDiv,
      V.el('p', 'viz-caption', '4 個叢集（每個管 4 個數字）與 summary'), gridDiv,
    );
    const drawBits = V.cells(bitsDiv);
    const drawTop = V.cells(topDiv);
    const drawGrid = V.matrix(gridDiv, {
      rowLabels: ['叢集 0（0–3）', '叢集 1（4–7）', '叢集 2（8–11）', '叢集 3（12–15）'],
      colLabels: ['low 0', 'low 1', 'low 2', 'low 3', 'summary', '叢集 min', '叢集 max'],
    });
    V.legend(fig, legendItems);
    const player = new V.Player(fig, (f) => {
      drawBits({ cells: f.bits, states: f.bitStates, marks: f.bitMarks });
      drawTop({ cells: f.top, states: f.topStates, indexLabels: ['min', 'max'] });
      drawGrid({ grid: f.grid, states: f.gridStates, rowStates: f.rowStates });
    });
    return { player, bitsDiv };
  }

  function onBit(bitsDiv, handler) {
    bitsDiv.addEventListener('click', (e) => {
      const box = e.target.closest('.cellbox');
      if (box) handler([...bitsDiv.children].indexOf(box));
    });
  }

  function numberInput(value) {
    const input = V.el('input');
    input.type = 'number';
    input.min = '0';
    input.max = String(U - 1);
    input.value = String(value);
    return input;
  }

  const randomSet = () => V.shuffle(V.span(0, U - 1)).slice(0, V.rand(4, 7)).sort((a, b) => a - b);
  const SAMPLE = [1, 4, 6, 9, 11, 14];

  function setupSuccessor(fig) {
    const { player, bitsDiv } = layout(fig, [['visited', '在集合裡的數字'], ['key', '查詢的 x'], ['current', '正在看的叢集'], ['compare', '正在讀的欄位'], ['found', '答案'], ['changed', '剛剛改變的欄位']]);
    let set = SAMPLE.slice();
    const input = numberInput(6);
    const run = () => {
      const x = parseInt(input.value, 10);
      if (!Number.isInteger(x) || x < 0 || x >= U) {
        player.load([Object.assign(model(build(set), {}), { line: 0, msg: `請輸入 0 到 ${U - 1} 之間的整數。` })]);
        return;
      }
      player.load(successorFrames(set, x));
    };
    onBit(bitsDiv, (i) => {
      set = set.includes(i) ? set.filter((v) => v !== i) : set.concat([i]).sort((a, b) => a - b);
      run();
    });
    input.addEventListener('change', run);
    player.extra.append(
      V.field('x', input),
      V.button('找後繼', run),
      V.button('換一組隨機集合', () => { set = randomSet(); input.value = String(V.rand(0, U - 2)); run(); }),
      V.button('答案在同一個叢集', () => { set = SAMPLE.slice(); input.value = '4'; run(); }),
      V.button('要跳到後面的叢集', () => { set = SAMPLE.slice(); input.value = '6'; run(); }),
    );
    run();
  }

  function setupInsert(fig) {
    const { player, bitsDiv } = layout(fig, [['visited', '在集合裡的數字'], ['key', '要插入的數字'], ['current', '正在看的叢集'], ['compare', '正在讀的欄位'], ['changed', '剛剛改變的欄位'], ['found', '放好了']]);
    let set = [3, 9, 10];
    const input = numberInput(13);
    const run = (x) => {
      if (!Number.isInteger(x) || x < 0 || x >= U) {
        player.load([Object.assign(model(build(set), {}), { line: 0, msg: `請輸入 0 到 ${U - 1} 之間的整數。` })]);
        return;
      }
      const F = insertFrames(set, x);
      if (!set.includes(x)) set = set.concat([x]).sort((a, b) => a - b);
      player.load(F);
      player.play();
    };
    const intro = (msg) => player.load([Object.assign(model(build(set), {}), { line: 0, msg })]);
    onBit(bitsDiv, (i) => {
      if (set.includes(i)) {
        set = set.filter((v) => v !== i);
        intro(`把 ${i} 刪掉了，集合變成 ${braces(set)}。刪除的步驟比插入多一些（例如刪掉的是 min 時，要從第一個不是空的叢集借一個數字上來當新的 min），文章裡有說明；這裡直接顯示結果。`);
      } else {
        input.value = String(i);
        run(i);
      }
    });
    player.extra.append(
      V.field('x', input),
      V.button('插入', () => run(parseInt(input.value, 10))),
      V.button('插入新的最小值', () => {
        if (!set.length || set[0] === 0) set = [3, 9, 10];
        input.value = String(set[0] - 1 >= 0 ? V.rand(0, set[0] - 1) : 0);
        run(parseInt(input.value, 10));
      }),
      V.button('換一組隨機集合', () => { set = randomSet(); intro(`換了一組新的集合 ${braces(set)}。點一下位元向量裡的 0，或是在下面輸入數字，看看插入怎麼進行。`); }),
      V.button('清空', () => { set = []; intro('集合清空了。先插入一個數字看看，它會直接成為 min 和 max。'); }),
    );
    intro(`目前的集合是 ${braces(set)}。點一下位元向量裡的 0，或是輸入一個數字按「插入」，看看 vEB 樹怎麼放進新的數字。`);
  }

  /* ------------------------------------------------------------------ */
  /* 離線自我檢查                                                        */
  /* ------------------------------------------------------------------ */
  function check() {
    let seed = 2020;
    const rnd = (k) => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor((seed / 2147483648) * k); };
    for (let round = 0; round < 200; round++) {
      const set = V.span(0, U - 1).filter(() => rnd(3) === 0);
      const T = build(set);
      for (let x = 0; x < U; x++) {
        const want = set.find((v) => v > x);
        if (successor(T, x) !== (want === undefined ? null : want)) throw new Error(`successor(${x}) 不對`);
        if (member(T, x) !== set.includes(x)) throw new Error(`member(${x}) 不對`);
      }
    }
    // 更大的宇宙也測一下：u = 256
    const big = makeVeb(256), ref = [];
    for (let k = 0; k < 120; k++) {
      const x = rnd(256);
      if (!member(big, x)) { insert(big, x); ref.push(x); }
    }
    ref.sort((a, b) => a - b);
    for (let x = 0; x < 256; x++) {
      const want = ref.find((v) => v > x);
      if (successor(big, x) !== (want === undefined ? null : want)) throw new Error('u = 256 的 successor 不對');
    }
  }

  V.register('ext-veb-successor', setupSuccessor, () => {
    check();
    return [successorFrames(SAMPLE, 6), successorFrames(SAMPLE, 4), successorFrames(SAMPLE, 0), successorFrames(SAMPLE, 14), successorFrames([], 3), successorFrames([5], 5), successorFrames([2, 3], 2)];
  });
  V.register('ext-veb-insert', setupInsert, () => [
    insertFrames([3, 9, 10], 13), insertFrames([3, 9, 10], 11), insertFrames([3, 9, 10], 1), insertFrames([], 7), insertFrames([3, 9], 9), insertFrames([5], 2),
  ]);
})();
