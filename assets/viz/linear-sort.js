/*
 * 第 8 章 線性時間排序：互動圖解
 *   ch08-decision-tree  3 個數字的決策樹：選一組輸入，看它沿著哪條路走到哪片葉子（插入排序／選擇排序）
 *   ch08-counting-sort  計數排序：輸入 a、計數 count、輸出 out 三排同步，累加與從後往前放
 *   ch08-radix-sort     基數排序（從個位數開始）：每一輪把數字分到 0～9 號桶子再收回來
 *   ch08-bucket-sort    桶子排序：[0, 1) 之間的數字分到 n 個桶子，各自排好再接起來
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* 共用：一個 figure 裡放好幾排，每排上面有一行小標題 */
  function stacked(fig, specs, legendItems) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const parts = specs.map((sp) => {
      const box = V.el('div');
      const cap = V.el('div', null, sp.label);
      cap.style.cssText = 'font-size:0.8rem;color:var(--muted);margin:0.7rem 0 0.25rem';
      const area = V.el('div');
      box.append(cap, area);
      const draw = sp.kind === 'matrix' ? V.matrix(area, sp.opts || {}) : sp.kind === 'tree' ? V.tree(area, sp.opts || {}) : V.cells(area, sp.opts || {});
      return { cap, draw };
    });
    stage.replaceChildren(...parts.map((p) => p.cap.parentNode));
    if (legendItems) V.legend(fig, legendItems);
    return parts;
  }

  const SUBS = '₀₁₂₃₄₅₆₇₈₉';

  /* ------------------------------------------------------------------ */
  /* 1. 決策樹                                                            */
  /* ------------------------------------------------------------------ */
  // 內部節點 { c: [x, y], le, gt }；葉子 { order: 'bac' } 或 { never: true }
  const L = (order) => ({ order });
  const NEVER = () => ({ never: true });
  const TREES = {
    insertion: {
      name: '插入排序',
      root: { c: ['a', 'b'],
        le: { c: ['b', 'c'], le: L('abc'), gt: { c: ['a', 'c'], le: L('acb'), gt: L('cab') } },
        gt: { c: ['a', 'c'], le: L('bac'), gt: { c: ['b', 'c'], le: L('bca'), gt: L('cba') } } },
    },
    selection: {
      name: '選擇排序',
      root: { c: ['a', 'b'],
        le: { c: ['a', 'c'], le: { c: ['b', 'c'], le: L('abc'), gt: L('acb') }, gt: { c: ['b', 'a'], le: NEVER(), gt: L('cab') } },
        gt: { c: ['b', 'c'], le: { c: ['a', 'c'], le: L('bac'), gt: L('bca') }, gt: { c: ['b', 'a'], le: L('cba'), gt: NEVER() } } },
    },
  };

  function treeShape(node, st, edge, subs, id) {
    if (node.c) {
      return { label: `${node.c[0]} : ${node.c[1]}`, cls: st[id] || '', edgeCls: edge[id] || '', edgeLabel: id === 'r' ? null : (id.endsWith('L') ? '≤' : '>'),
        children: [treeShape(node.le, st, edge, subs, id + 'L'), treeShape(node.gt, st, edge, subs, id + 'G')] };
    }
    return { label: node.never ? '不可能' : node.order.split('').join(' '), cls: st[id] || (node.never ? 'dim' : ''), edgeCls: edge[id] || '',
      edgeLabel: id.endsWith('L') ? '≤' : '>', sub: subs[id] || '', children: [] };
  }

  function stats(node, depth) {
    if (!node.c) return { leaves: node.never ? 0 : 1, never: node.never ? 1 : 0, height: depth };
    const a = stats(node.le, depth + 1), b = stats(node.gt, depth + 1);
    return { leaves: a.leaves + b.leaves, never: a.never + b.never, height: Math.max(a.height, b.height) };
  }

  function decisionFrames(kind, vals) {
    const T = TREES[kind], F = [], st = {}, edge = {}, subs = {};
    const v = { a: vals[0], b: vals[1], c: vals[2] };
    const snap = (o) => F.push({ line: 0, tree: treeShape(T.root, Object.assign({}, st, o.st || {}), Object.assign({}, edge), Object.assign({}, subs), 'r'), msg: o.msg });
    const s = stats(T.root, 0);
    snap({ msg: `這是${T.name}排 3 個數字 a、b、c 時的決策樹。每個圓圈是一次比較，「≤」往左、「>」往右；最底下的葉子，是排好之後的順序（例如「b a c」代表 b ≤ a ≤ c）。這一次的輸入是 a = ${v.a}、b = ${v.b}、c = ${v.c}。` });
    let node = T.root, id = 'r', count = 0;
    while (node.c) {
      const [x, y] = node.c, le = v[x] <= v[y];
      count++;
      snap({ st: { [id]: 'current' }, msg: `第 ${count} 次比較：${x} 和 ${y}。${x} = ${v[x]}、${y} = ${v[y]}，${le ? `${v[x]} ≤ ${v[y]}，往左走。` : `${v[x]} > ${v[y]}，往右走。`}` });
      st[id] = 'visited';
      const next = le ? 'L' : 'G';
      edge[id + next] = 'path';
      node = le ? node.le : node.gt;
      id += next;
    }
    st[id] = 'found';
    const sortedVals = node.order.split('').map((k) => v[k]);
    subs[id] = sortedVals.join(', ');
    snap({ msg: `到達葉子「${node.order.split('').join(' ')}」：排好的結果是 ${sortedVals.join(', ')}。這一組輸入總共比較了 ${count} 次，也就是從樹根走到這片葉子的路徑長度。` });
    const extra = s.never ? `${T.name}的樹有 ${s.leaves + s.never} 片葉子，其中 ${s.never} 片標著「不可能」：走到那裡需要前後矛盾的比較結果，代表它問了一些答案其實早就知道的問題，所以不管輸入是什麼，都要比較 ${s.height} 次。` : `${T.name}的樹剛好有 ${s.leaves} 片葉子，對應 3! = 6 種排列，最長的路徑是 ${s.height} 次比較。`;
    snap({ msg: `${extra}任何只靠比較的排序法，樹都至少要有 6 片葉子；而高度 h 的二元樹最多只有 2^h 片葉子，2² = 4 不夠，所以最壞情況至少要比較 3 次。換成 n 個數字，就是至少 log₂(n!) ≈ n log₂ n 次。` });
    return F;
  }

  const TRIPLES = [[2, 5, 8], [2, 8, 5], [5, 2, 8], [5, 8, 2], [8, 2, 5], [8, 5, 2]];

  function setupDecision(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['current', '正在比較'], ['visited', '已經走過的比較'], ['path', '走過的路'], ['found', '到達的葉子'], ['dim', '永遠到不了的葉子']]);
    const draw = V.tree(stage, { binary: true, gapX: 50, gapY: 64, label: '比較排序的決策樹' });
    const player = new V.Player(fig, draw);
    const algo = V.el('select');
    [['insertion', '插入排序'], ['selection', '選擇排序']].forEach(([k, t]) => { const o = V.el('option', null, t); o.value = k; algo.append(o); });
    const input = V.el('select');
    TRIPLES.forEach((t, k) => { const o = V.el('option', null, `a = ${t[0]}, b = ${t[1]}, c = ${t[2]}`); o.value = String(k); input.append(o); });
    input.value = '2';
    const run = () => player.load(decisionFrames(algo.value, TRIPLES[+input.value]));
    algo.addEventListener('change', run);
    input.addEventListener('change', run);
    player.extra.append(
      V.field('排序法', algo),
      V.field('輸入', input),
      V.button('隨機挑一組', () => { input.value = String(V.rand(0, 5)); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 計數排序                                                          */
  /* ------------------------------------------------------------------ */
  function countingFrames(input, k) {
    const n = input.length, C = Array(k + 1).fill(0), B = Array(n).fill(null), F = [];
    const total = {}, seen = {};
    input.forEach((x) => { total[x] = (total[x] || 0) + 1; });
    const lab = input.map((x) => { seen[x] = (seen[x] || 0) + 1; return total[x] > 1 ? `${x}${SUBS[seen[x] % 10]}` : String(x); });
    const snap = (o) => F.push({ line: o.line, msg: o.msg, A: lab.slice(), C: C.slice(), B: B.slice(), aS: o.aS || {}, cS: o.cS || {}, bS: o.bS || {}, cM: o.cM || {} });
    const hasDup = Object.values(total).some((c) => c > 1);
    snap({ line: 1, msg: `輸入 a 有 ${n} 個數字，都在 0 到 ${k} 之間。計數排序完全不比較大小，而是先數一數每個值出現幾次。${hasDup ? '數字右下角的小字（例如 3₁、3₂）只是用來分辨一樣大的數字原本誰先誰後。' : ''}` });
    snap({ line: 2, msg: `準備一個長度 ${k + 1} 的計數陣列 count（位置 0 到 ${k}），全部先設成 0。count[v] 等一下會記錄「值 v 出現了幾次」。` });
    for (let j = 0; j < n; j++) {
      const x = input[j];
      C[x]++;
      snap({ line: 4, aS: { [j]: 'current' }, cS: { [x]: 'changed' }, msg: `a[${j}] = ${lab[j]}，所以 count[${x}] 加 1，變成 ${C[x]}。` });
    }
    snap({ line: 5, msg: `數完了：count 記錄了每個值出現的次數。接下來把 count 改成「累加」的樣子，讓 count[v] 變成「小於或等於 v 的數字一共有幾個」。` });
    for (let x = 1; x <= k; x++) {
      const before = C[x];
      C[x] += C[x - 1];
      snap({ line: 6, cS: { [x]: 'changed', [x - 1]: 'compare' }, msg: `count[${x}] = ${before} + count[${x - 1}] = ${before} + ${C[x - 1]} = ${C[x]}：小於或等於 ${x} 的數字有 ${C[x]} 個${before ? `，所以最後一個 ${x} 應該坐在位置 ${C[x] - 1}` : `（沒有任何數字是 ${x}，所以和 count[${x - 1}] 一樣）`}。` });
    }
    snap({ line: 8, msg: `現在 count 就像一張「座位表」。我們從 a 的最後面往前看，每個數字都坐到它的值目前允許的最後一個座位。從後往前放，一樣大的數字才會保持原本的先後順序。` });
    const left = Object.assign({}, total);
    for (let j = n - 1; j >= 0; j--) {
      const x = input[j];
      C[x]--;
      B[C[x]] = lab[j];
      left[x]--;
      snap({ line: 10, aS: { [j]: 'current' }, cS: { [x]: 'changed' }, bS: { [C[x]]: 'swap' }, msg: `a[${j}] = ${lab[j]}：先把 count[${x}] 減 1 變成 ${C[x]}，再把 ${lab[j]} 放到 out[${C[x]}]。${left[x] ? `a 的前面還有 ${left[x]} 個 ${x}，${left[x] === 1 ? '它' : '它們'}等一下會坐在 ${lab[j]} 的左邊。` : ''}` });
    }
    const dupNote = hasDup ? '看看一樣大的數字：右下角的小字仍然是 ₁、₂、₃ 由左到右，它們原本的先後順序被保留了下來，這就是「穩定」。' : '';
    snap({ line: 11, bS: Object.fromEntries(V.span(0, n - 1).map((p) => [p, 'sorted'])), msg: `完成！out 就是排好的結果。${dupNote}整個過程把 a 看了兩遍、count 看了一遍，總共 O(n + k) = O(${n} + ${k})，一次大小比較都沒有做。` });
    return F;
  }

  function setupCounting(fig) {
    const rows = stacked(fig, [
      { label: '輸入 a（格子下面是位置）', kind: 'cells' },
      { label: '計數 count（格子下面是「值」）', kind: 'cells' },
      { label: '輸出 out', kind: 'cells' },
    ], [['current', '正在處理的數字'], ['changed', '剛剛更新'], ['compare', '拿來累加的前一格'], ['swap', '剛剛放進 B'], ['sorted', '排好了']]);
    const player = new V.Player(fig, (f) => {
      rows[0].draw({ cells: f.A, states: f.aS });
      rows[1].draw({ cells: f.C, states: f.cS, marks: f.cM });
      rows[2].draw({ cells: f.B, states: f.bS });
    });
    const size = () => (V.narrow() ? 8 : 11);
    const run = (data) => player.load(countingFrames(data, Math.max(...data)));
    const text = V.el('input');
    text.type = 'text';
    text.placeholder = '例如 3, 1, 4, 1, 5';
    text.style.width = '11rem';
    const custom = () => {
      const parts = text.value.split(/[\s,，、]+/).filter(Boolean).map(Number);
      if (!parts.length || parts.length > 12 || parts.some((x) => !Number.isInteger(x) || x < 0 || x > 9)) {
        player.load([{ line: 0, A: [], C: [], B: [], aS: {}, cS: {}, bS: {}, cM: {}, msg: '請輸入 1 到 12 個介於 0 到 9 的整數，用逗號或空白隔開，例如「3, 1, 4, 1, 5」。' }]);
        return;
      }
      run(parts);
    };
    text.addEventListener('change', custom);
    player.extra.append(
      V.button('換一組隨機數字', () => run(Array.from({ length: size() }, () => V.rand(0, 7)))),
      V.button('很多重複', () => run(Array.from({ length: size() }, () => V.rand(1, 3)))),
      V.field('自己輸入（0～9）', text),
      V.button('排這一組', custom),
    );
    run(Array.from({ length: size() }, () => V.rand(0, 7)));
  }

  /* ------------------------------------------------------------------ */
  /* 3. 基數排序（從個位數開始）                                          */
  /* ------------------------------------------------------------------ */
  const PLACE = ['個位數', '十位數', '百位數', '千位數'];
  const pad = (x, d) => String(x).padStart(d, '0');

  function radixFrames(input, d) {
    let a = input.slice();
    const F = [], n = a.length;
    const snap = (o, buckets) => F.push({ line: o.line, msg: o.msg, arr: a.map((x) => pad(x, d)), aS: o.aS || {}, marks: o.marks || {},
      buckets: buckets ? buckets.map((b) => b.map((x) => pad(x, d))) : null, bS: o.bS || {} });
    snap({ line: 1, msg: `這 ${n} 個數字最多 ${d} 位（不足 ${d} 位的前面補 0）。基數排序從「最不重要」的${PLACE[0]}開始，一位一位往左，每一輪都依照那一位把數字分進 0～9 號桶子，再依序收回來。` });
    for (let t = 0; t < d; t++) {
      const div = 10 ** t, digit = (x) => Math.floor(x / div) % 10;
      const buckets = Array.from({ length: 10 }, () => []);
      const marks = {};
      a.forEach((x, j) => { marks[j] = String(digit(x)); });
      snap({ line: 4, marks, msg: `第 ${t + 1} 輪：只看${PLACE[t]}（每個格子下面的小字）。準備 10 個空的桶子，編號 0 到 9。` }, buckets);
      a.forEach((x, j) => {
        const g = digit(x);
        buckets[g].push(x);
        snap({ line: 6, marks, aS: { [j]: 'current' }, bS: { [`${buckets[g].length - 1},${g}`]: 'swap' },
          msg: `${pad(x, d)} 的${PLACE[t]}是 ${g}，放到 ${g} 號桶子的最後面${buckets[g].length > 1 ? `，排在 ${pad(buckets[g][buckets[g].length - 2], d)} 的後面` : ''}。` }, buckets);
      });
      a = [].concat(...buckets);
      const ok = {};
      a.forEach((_, j) => { ok[j] = 'changed'; });
      snap({ line: 7, aS: ok, msg: `從 0 號桶子到 9 號桶子，依序把數字收回來；同一個桶子裡，先放進去的先拿出來。現在的順序是 ${a.map((x) => pad(x, d)).join(', ')}。` }, buckets);
      if (t < d - 1) {
        snap({ line: 8, msg: t === 0
          ? '如果只看個位數，這排數字已經排好了。下一輪換看十位數；十位數一樣的數字，因為分桶時是穩定的，會保留這一輪排好的個位數順序。'
          : `如果只看最後 ${t + 1} 位，這排數字已經排好了。繼續處理下一位。` });
      }
    }
    snap({ line: 9, aS: Object.fromEntries(V.span(0, n - 1).map((j) => [j, 'sorted'])), msg: `${d} 輪結束，全部排好了！每一輪都只把 ${n} 個數字分桶、收回一次，總共是 O(d · (n + 10))。關鍵在於每一輪都是穩定的：高位一樣時，低位已經排好的順序不會被打亂。` });
    return F;
  }

  function setupRadix(fig) {
    const rows = stacked(fig, [
      { label: '目前的陣列（格子下面的小字是這一輪看的那一位）', kind: 'cells', opts: { index: false } },
      { label: '0～9 號桶子', kind: 'matrix', opts: { colLabels: V.span(0, 9).map(String) } },
    ], [['current', '正在分桶的數字'], ['swap', '剛放進桶子'], ['changed', '剛收回來'], ['sorted', '排好了']]);
    const player = new V.Player(fig, (f) => {
      rows[0].draw({ cells: f.arr, states: f.aS, marks: f.marks });
      const B = f.buckets || Array.from({ length: 10 }, () => []);
      const h = Math.max(1, ...B.map((b) => b.length));
      const grid = Array.from({ length: h }, (_, r) => B.map((b) => (r < b.length ? b[r] : null)));
      rows[1].draw({ grid, states: f.bS });
    });
    const size = () => (V.narrow() ? 6 : 9);
    const run = (data) => player.load(radixFrames(data, String(Math.max(...data)).length));
    player.extra.append(
      V.button('換一組三位數', () => run(Array.from({ length: size() }, () => V.rand(100, 999)))),
      V.button('位數長短不一', () => run(Array.from({ length: size() }, () => (Math.random() < 0.5 ? V.rand(1, 99) : V.rand(100, 999))))),
      V.button('個位數都一樣', () => { const u = V.rand(0, 9); run(Array.from({ length: size() }, () => V.rand(10, 99) * 10 + u)); }),
    );
    run(Array.from({ length: size() }, () => V.rand(100, 999)));
  }

  /* ------------------------------------------------------------------ */
  /* 4. 桶子排序                                                          */
  /* ------------------------------------------------------------------ */
  const dec = (x) => (x / 100).toFixed(2);

  function bucketFrames(input) {
    const n = input.length, F = [];
    const buckets = Array.from({ length: n }, () => []);
    let out = [];
    const snap = (o) => F.push({ line: o.line, msg: o.msg, arr: (o.out ? out : input).map(dec), aS: o.aS || {}, buckets: buckets.map((b) => b.map(dec)), bS: o.bS || {}, colS: o.colS || {} });
    snap({ line: 1, msg: `這 ${n} 個數字都在 0 和 1 之間。桶子排序把 [0, 1) 平均切成 ${n} 段，每一段是一個桶子：第 k 號桶子負責 k/${n} 到 (k+1)/${n} 之間的數字。` });
    input.forEach((x, j) => {
      const g = Math.floor((n * x) / 100);
      buckets[g].push(x);
      snap({ line: 5, aS: { [j]: 'current' }, bS: { [`${buckets[g].length - 1},${g}`]: 'swap' }, msg: `${dec(x)} × ${n} = ${((n * x) / 100).toFixed(2)}，無條件捨去得到 ${g}，放進 ${g} 號桶子。` });
    });
    const sizes = buckets.map((b) => b.length);
    const maxB = Math.max(...sizes), empty = sizes.filter((s) => s === 0).length;
    snap({ line: 6, msg: `分完了。最擠的桶子有 ${maxB} 個數字，有 ${empty} 個桶子是空的。${maxB <= 3 ? '資料分布得很平均時，每個桶子裡都只有寥寥幾個數字。' : '資料都擠在一起的時候，少數幾個桶子會特別滿，這正是桶子排序最怕的情況。'}` });
    buckets.forEach((b, g) => {
      if (b.length < 2) return;
      const before = b.map(dec).join('、');
      b.sort((x, y) => x - y);
      const st = {};
      b.forEach((_, r) => { st[`${r},${g}`] = 'changed'; });
      snap({ line: 7, bS: st, msg: `${g} 號桶子裡有 ${b.length} 個數字（${before}），用插入排序排好：${b.map(dec).join('、')}。${b.length > 4 ? `桶子裡的數字一多，插入排序就要比較很多次。` : ''}` });
    });
    out = [].concat(...buckets);
    snap({ line: 8, out: true, aS: Object.fromEntries(V.span(0, n - 1).map((j) => [j, 'sorted'])), msg: `從 0 號桶子到 ${n - 1} 號桶子依序接起來，就是排好的結果：${out.map(dec).join(', ')}。數字分布均勻時，每個桶子平均只有常數個數字，總時間的期望值是 O(n)。` });
    return F;
  }

  function setupBucket(fig) {
    const rows = stacked(fig, [
      { label: '陣列（一開始是輸入，最後是排好的結果）', kind: 'cells', opts: { index: false } },
      { label: '桶子（上面的數字是桶子的編號）', kind: 'matrix', opts: {} },
    ], [['current', '正在分配的數字'], ['swap', '剛放進桶子'], ['changed', '剛排好的桶子'], ['sorted', '最後的結果']]);
    const player = new V.Player(fig, (f) => {
      rows[0].draw({ cells: f.arr, states: f.aS });
      const B = f.buckets, h = Math.max(1, ...B.map((b) => b.length));
      const grid = Array.from({ length: h }, (_, r) => B.map((b) => (r < b.length ? b[r] : null)));
      rows[1].draw({ grid, states: f.bS, colLabels: B.map((_, k) => String(k)) });
    });
    const size = () => (V.narrow() ? 7 : 10);
    const run = (data) => player.load(bucketFrames(data));
    player.extra.append(
      V.button('換一組（分布均勻）', () => run(Array.from({ length: size() }, () => V.rand(0, 99)))),
      V.button('都擠在一起', () => { const base = V.rand(3, 6) * 10; run(Array.from({ length: size() }, () => base + V.rand(0, 9))); }),
    );
    run(Array.from({ length: size() }, () => V.rand(0, 99)));
  }

  /* ------------------------------------------------------------------ */
  function lastSorted(F, key, label) {
    const last = F[F.length - 1][key].map((s) => parseFloat(String(s).replace(/[₀-₉]/g, '')));
    for (let k = 1; k < last.length; k++) if (last[k - 1] > last[k]) throw new Error(label + ' 的結果沒有排好：' + last.join());
    return F;
  }

  V.register('ch08-decision-tree', setupDecision, () => {
    const out = [];
    ['insertion', 'selection'].forEach((k) => TRIPLES.forEach((t) => {
      const F = decisionFrames(k, t);
      const m = F[F.length - 2].msg.match(/排好的結果是 ([\d, ]+)。/);
      if (!m || m[1] !== [...t].sort((x, y) => x - y).join(', ')) throw new Error(`${k} 的決策樹走錯葉子：${t}`);
      out.push(F);
    }));
    return out;
  });
  V.register('ch08-counting-sort', setupCounting, () => [
    lastSorted(countingFrames([3, 1, 4, 1, 5, 2, 6, 5, 3, 5], 6), 'B', '計數排序'),
    lastSorted(countingFrames([2, 2, 2], 2), 'B', '計數排序'),
    lastSorted(countingFrames([0], 0), 'B', '計數排序'),
    lastSorted(countingFrames([7, 0, 3], 7), 'B', '計數排序'),
  ]);
  V.register('ch08-radix-sort', setupRadix, () => [
    lastSorted(radixFrames([418, 237, 905, 162, 731, 594, 286], 3), 'arr', '基數排序'),
    lastSorted(radixFrames([5, 82, 301, 47, 9, 120], 3), 'arr', '基數排序'),
    lastSorted(radixFrames([7], 1), 'arr', '基數排序'),
  ]);
  V.register('ch08-bucket-sort', setupBucket, () => [
    lastSorted(bucketFrames([64, 13, 47, 88, 21, 59, 32, 95, 18, 43]), 'arr', '桶子排序'),
    lastSorted(bucketFrames([51, 55, 50, 58, 53, 57, 52]), 'arr', '桶子排序'),
    lastSorted(bucketFrames([40]), 'arr', '桶子排序'),
  ]);
})();
