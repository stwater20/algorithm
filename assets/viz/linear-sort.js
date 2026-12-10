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
      name: V.L('插入排序', 'insertion sort', '挿入ソート'),
      root: { c: ['a', 'b'],
        le: { c: ['b', 'c'], le: L('abc'), gt: { c: ['a', 'c'], le: L('acb'), gt: L('cab') } },
        gt: { c: ['a', 'c'], le: L('bac'), gt: { c: ['b', 'c'], le: L('bca'), gt: L('cba') } } },
    },
    selection: {
      name: V.L('選擇排序', 'selection sort', '選択ソート'),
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
    return { label: node.never ? V.L('不可能', 'impossible', '不可能') : node.order.split('').join(' '), cls: st[id] || (node.never ? 'dim' : ''), edgeCls: edge[id] || '',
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
    snap({ msg: V.L(`這是${T.name}排 3 個數字 a、b、c 時的決策樹。每個圓圈是一次比較，「≤」往左、「>」往右；最底下的葉子，是排好之後的順序（例如「b a c」代表 b ≤ a ≤ c）。這一次的輸入是 a = ${v.a}、b = ${v.b}、c = ${v.c}。`, `This is the decision tree for ${T.name} on three numbers a, b and c. Each circle is one comparison: go left for "≤" and right for ">". The leaves at the bottom are the sorted orders (for example, "b a c" means b ≤ a ≤ c). This time the input is a = ${v.a}, b = ${v.b}, c = ${v.c}.`, `これは${T.name}で 3 つの数 a、b、c を並べるときの決定木です。円ひとつが 1 回の比較で、「≤」なら左、「>」なら右へ進みます。いちばん下の葉は並べ終わった順番です（たとえば「b a c」は b ≤ a ≤ c という意味）。今回の入力は a = ${v.a}、b = ${v.b}、c = ${v.c} です。`) });
    let node = T.root, id = 'r', count = 0;
    while (node.c) {
      const [x, y] = node.c, le = v[x] <= v[y];
      count++;
      snap({ st: { [id]: 'current' }, msg: V.L(`第 ${count} 次比較：${x} 和 ${y}。${x} = ${v[x]}、${y} = ${v[y]}，${le ? `${v[x]} ≤ ${v[y]}，往左走。` : `${v[x]} > ${v[y]}，往右走。`}`, `Comparison ${count}: ${x} and ${y}. ${x} = ${v[x]} and ${y} = ${v[y]}, ${le ? `so ${v[x]} ≤ ${v[y]}: go left.` : `so ${v[x]} > ${v[y]}: go right.`}`, `${count} 回目の比較：${x} と ${y}。${x} = ${v[x]}、${y} = ${v[y]} なので、${le ? `${v[x]} ≤ ${v[y]}、左へ進みます。` : `${v[x]} > ${v[y]}、右へ進みます。`}`) });
      st[id] = 'visited';
      const next = le ? 'L' : 'G';
      edge[id + next] = 'path';
      node = le ? node.le : node.gt;
      id += next;
    }
    st[id] = 'found';
    const sortedVals = node.order.split('').map((k) => v[k]);
    subs[id] = sortedVals.join(', ');
    F.result = sortedVals.join(', ');
    snap({ msg: V.L(`到達葉子「${node.order.split('').join(' ')}」：排好的結果是 ${sortedVals.join(', ')}。這一組輸入總共比較了 ${count} 次，也就是從樹根走到這片葉子的路徑長度。`, `We've reached the leaf "${node.order.split('').join(' ')}": the sorted result is ${sortedVals.join(', ')}. This input took ${count} comparisons in total, which is the length of the path from the root to this leaf.`, `葉「${node.order.split('').join(' ')}」に着きました。並べた結果は ${sortedVals.join(', ')} です。この入力では比較が全部で ${count} 回で、これは根からこの葉までの道のりの長さです。`) });
    const extra = s.never ? V.L(`${T.name}的樹有 ${s.leaves + s.never} 片葉子，其中 ${s.never} 片標著「不可能」：走到那裡需要前後矛盾的比較結果，代表它問了一些答案其實早就知道的問題，所以不管輸入是什麼，都要比較 ${s.height} 次。`, `The tree for ${T.name} has ${s.leaves + s.never} leaves, and ${s.never} of them are labeled "impossible": reaching them would require contradictory comparison results. That means it asks some questions whose answers it already knows, so it needs ${s.height} comparisons no matter what the input is. `, `${T.name}の木には葉が ${s.leaves + s.never} 枚あり、そのうち ${s.never} 枚に「不可能」と書かれています。そこへ行くには矛盾した比較結果が必要です。つまり答えがすでにわかっている質問をしているので、入力が何であっても ${s.height} 回比較することになります。`) : V.L(`${T.name}的樹剛好有 ${s.leaves} 片葉子，對應 3! = 6 種排列，最長的路徑是 ${s.height} 次比較。`, `The tree for ${T.name} has exactly ${s.leaves} leaves, one for each of the 3! = 6 orders, and its longest path is ${s.height} comparisons. `, `${T.name}の木にはちょうど ${s.leaves} 枚の葉があり、3! = 6 通りの並びに対応しています。いちばん長い道のりは ${s.height} 回の比較です。`);
    snap({ msg: V.L(`${extra}任何只靠比較的排序法，樹都至少要有 6 片葉子；而高度 h 的二元樹最多只有 2^h 片葉子，2² = 4 不夠，所以最壞情況至少要比較 3 次。換成 n 個數字，就是至少 log₂(n!) ≈ n log₂ n 次。`, `${extra}For any sorting method that relies only on comparisons, the tree needs at least 6 leaves, and a binary tree of height h has at most 2^h leaves. 2² = 4 isn't enough, so the worst case needs at least 3 comparisons. With n numbers, that becomes at least log₂(n!) ≈ n log₂ n.`, `${extra}比較だけに頼る並べ方なら、木には少なくとも 6 枚の葉が必要です。高さ h の二分木の葉は多くても 2^h 枚で、2² = 4 では足りないので、最悪の場合は少なくとも 3 回の比較が要ります。n 個の数なら、少なくとも log₂(n!) ≈ n log₂ n 回です。`) });
    return F;
  }

  const TRIPLES = [[2, 5, 8], [2, 8, 5], [5, 2, 8], [5, 8, 2], [8, 2, 5], [8, 5, 2]];

  function setupDecision(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['current', V.L('正在比較', 'Comparing now', '比較中')], ['visited', V.L('已經走過的比較', 'Comparisons already made', '通り過ぎた比較')], ['path', V.L('走過的路', 'Path taken', '通った道')], ['found', V.L('到達的葉子', 'Leaf reached', 'たどり着いた葉')], ['dim', V.L('永遠到不了的葉子', 'Leaf that can never be reached', '決してたどり着けない葉')]]);
    const draw = V.tree(stage, { binary: true, gapX: 50, gapY: 64, label: V.L('比較排序的決策樹', 'Decision tree of a comparison sort', '比較ソートの決定木') });
    const player = new V.Player(fig, draw);
    const algo = V.el('select');
    [['insertion', V.L('插入排序', 'Insertion sort', '挿入ソート')], ['selection', V.L('選擇排序', 'Selection sort', '選択ソート')]].forEach(([k, t]) => { const o = V.el('option', null, t); o.value = k; algo.append(o); });
    const input = V.el('select');
    TRIPLES.forEach((t, k) => { const o = V.el('option', null, `a = ${t[0]}, b = ${t[1]}, c = ${t[2]}`); o.value = String(k); input.append(o); });
    input.value = '2';
    const run = () => player.load(decisionFrames(algo.value, TRIPLES[+input.value]));
    algo.addEventListener('change', run);
    input.addEventListener('change', run);
    player.extra.append(
      V.field(V.L('排序法', 'Algorithm', 'ソート法'), algo),
      V.field(V.L('輸入', 'Input', '入力'), input),
      V.button(V.L('隨機挑一組', 'Pick one at random', 'ランダムに選ぶ'), () => { input.value = String(V.rand(0, 5)); run(); }),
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
    snap({ line: 1, msg: V.L(`輸入 a 有 ${n} 個數字，都在 0 到 ${k} 之間。計數排序完全不比較大小，而是先數一數每個值出現幾次。${hasDup ? '數字右下角的小字（例如 3₁、3₂）只是用來分辨一樣大的數字原本誰先誰後。' : ''}`, `The input a has ${n} numbers, all between 0 and ${k}. Counting sort never compares sizes; instead, it first counts how many times each value appears.${hasDup ? ' The small subscripts (such as 3₁, 3₂) are only there to tell equal numbers apart and show which came first.' : ''}`, `入力 a には 0 から ${k} までの数が ${n} 個あります。計数ソートは大小をまったく比べず、まず各値が何回出てくるかを数えます。${hasDup ? '数の右下の小さな文字（たとえば 3₁、3₂）は、同じ大きさの数のもとの順番を見分けるためだけのものです。' : ''}`) });
    snap({ line: 2, msg: V.L(`準備一個長度 ${k + 1} 的計數陣列 count（位置 0 到 ${k}），全部先設成 0。count[v] 等一下會記錄「值 v 出現了幾次」。`, `Set up a counting array count of length ${k + 1} (positions 0 to ${k}), with every entry starting at 0. count[v] will record how many times the value v appears.`, `長さ ${k + 1} の数え上げ用配列 count（位置 0 から ${k}）を用意し、すべて 0 にしておきます。count[v] には、このあと「値 v が何回出てきたか」を記録します。`) });
    for (let j = 0; j < n; j++) {
      const x = input[j];
      C[x]++;
      snap({ line: 4, aS: { [j]: 'current' }, cS: { [x]: 'changed' }, msg: V.L(`a[${j}] = ${lab[j]}，所以 count[${x}] 加 1，變成 ${C[x]}。`, `a[${j}] = ${lab[j]}, so count[${x}] goes up by 1 to ${C[x]}.`, `a[${j}] = ${lab[j]} なので、count[${x}] に 1 を足して ${C[x]} にします。`) });
    }
    snap({ line: 5, msg: V.L(`數完了：count 記錄了每個值出現的次數。接下來把 count 改成「累加」的樣子，讓 count[v] 變成「小於或等於 v 的數字一共有幾個」。`, `Counting is done: count records how often each value appears. Next, turn count into running totals, so that count[v] becomes "how many numbers are less than or equal to v".`, `数え終わりました。count には各値の出現回数が入っています。次に count を「累積」の形に変えて、count[v] が「v 以下の数が全部でいくつあるか」になるようにします。`) });
    for (let x = 1; x <= k; x++) {
      const before = C[x];
      C[x] += C[x - 1];
      snap({ line: 6, cS: { [x]: 'changed', [x - 1]: 'compare' }, msg: V.L(`count[${x}] = ${before} + count[${x - 1}] = ${before} + ${C[x - 1]} = ${C[x]}：小於或等於 ${x} 的數字有 ${C[x]} 個${before ? `，所以最後一個 ${x} 應該坐在位置 ${C[x] - 1}` : `（沒有任何數字是 ${x}，所以和 count[${x - 1}] 一樣）`}。`, `count[${x}] = ${before} + count[${x - 1}] = ${before} + ${C[x - 1]} = ${C[x]}: ${C[x]} number${C[x] === 1 ? ' is' : 's are'} less than or equal to ${x}${before ? `, so the last ${x} should sit at position ${C[x] - 1}` : ` (no number equals ${x}, so it's the same as count[${x - 1}])`}.`, `count[${x}] = ${before} + count[${x - 1}] = ${before} + ${C[x - 1]} = ${C[x]}：${x} 以下の数は ${C[x]} 個${before ? `なので、最後の ${x} は位置 ${C[x] - 1} に座るべきです` : `です（${x} の数はひとつもないので、count[${x - 1}] と同じです）`}。`) });
    }
    snap({ line: 8, msg: V.L(`現在 count 就像一張「座位表」。我們從 a 的最後面往前看，每個數字都坐到它的值目前允許的最後一個座位。從後往前放，一樣大的數字才會保持原本的先後順序。`, `Now count works like a seating chart. We go through a from the back to the front, and each number takes the last seat its value still allows. Placing from back to front is what keeps equal numbers in their original order.`, `これで count は「座席表」のようになりました。a を後ろから前へ見ていき、各数はその値に今許されている最後の席に座ります。後ろから置くからこそ、同じ大きさの数がもとの順番を保てます。`) });
    const left = Object.assign({}, total);
    for (let j = n - 1; j >= 0; j--) {
      const x = input[j];
      C[x]--;
      B[C[x]] = lab[j];
      left[x]--;
      snap({ line: 10, aS: { [j]: 'current' }, cS: { [x]: 'changed' }, bS: { [C[x]]: 'swap' }, msg: V.L(`a[${j}] = ${lab[j]}：先把 count[${x}] 減 1 變成 ${C[x]}，再把 ${lab[j]} 放到 out[${C[x]}]。${left[x] ? `a 的前面還有 ${left[x]} 個 ${x}，${left[x] === 1 ? '它' : '它們'}等一下會坐在 ${lab[j]} 的左邊。` : ''}`, `a[${j}] = ${lab[j]}: first decrease count[${x}] by 1 to ${C[x]}, then put ${lab[j]} at out[${C[x]}].${left[x] ? ` Earlier in a there ${left[x] === 1 ? `is 1 more ${x}; it` : `are ${left[x]} more ${x}s; they`} will sit to the left of ${lab[j]}.` : ''}`, `a[${j}] = ${lab[j]}：まず count[${x}] を 1 減らして ${C[x]} にし、${lab[j]} を out[${C[x]}] に置きます。${left[x] ? `a の前のほうにはまだ ${x} が ${left[x]} 個あり、あとで ${lab[j]} の左側に座ります。` : ''}`) });
    }
    const dupNote = hasDup ? V.L('看看一樣大的數字：右下角的小字仍然是 ₁、₂、₃ 由左到右，它們原本的先後順序被保留了下來，這就是「穩定」。', 'Look at the equal numbers: their subscripts still read ₁, ₂, ₃ from left to right, so their original order has been preserved. That is what "stable" means. ', '同じ大きさの数を見てください。右下の小さな文字は左から ₁、₂、₃ の順のままで、もとの順番が保たれています。これが「安定」ということです。') : '';
    snap({ line: 11, bS: Object.fromEntries(V.span(0, n - 1).map((p) => [p, 'sorted'])), msg: V.L(`完成！out 就是排好的結果。${dupNote}整個過程把 a 看了兩遍、count 看了一遍，總共 O(n + k) = O(${n} + ${k})，一次大小比較都沒有做。`, `Done! out is the sorted result. ${dupNote}The whole process went through a twice and count once, for a total of O(n + k) = O(${n} + ${k}), without a single size comparison.`, `完成です！out が並べ終わった結果です。${dupNote}全体で a を 2 回、count を 1 回見ただけなので O(n + k) = O(${n} + ${k}) で、大小の比較は一度もしていません。`) });
    return F;
  }

  function setupCounting(fig) {
    const rows = stacked(fig, [
      { label: V.L('輸入 a（格子下面是位置）', 'Input a (positions under the cells)', '入力 a（マスの下は位置）'), kind: 'cells' },
      { label: V.L('計數 count（格子下面是「值」）', 'Counts count (the value under each cell)', '数え上げ count（マスの下は「値」）'), kind: 'cells' },
      { label: V.L('輸出 out', 'Output out', '出力 out'), kind: 'cells' },
    ], [['current', V.L('正在處理的數字', 'Number being handled', '処理中の数')], ['changed', V.L('剛剛更新', 'Just updated', '更新したところ')], ['compare', V.L('拿來累加的前一格', 'Previous cell being added', '足し込む前のマス')], ['swap', V.L('剛剛放進 B', 'Just placed in out', 'out に置いたところ')], ['sorted', V.L('排好了', 'Sorted', '並べ終わり')]]);
    const player = new V.Player(fig, (f) => {
      rows[0].draw({ cells: f.A, states: f.aS });
      rows[1].draw({ cells: f.C, states: f.cS, marks: f.cM });
      rows[2].draw({ cells: f.B, states: f.bS });
    });
    const size = () => (V.narrow() ? 8 : 11);
    const run = (data) => player.load(countingFrames(data, Math.max(...data)));
    const text = V.el('input');
    text.type = 'text';
    text.placeholder = V.L('例如 3, 1, 4, 1, 5', 'e.g. 3, 1, 4, 1, 5', '例：3, 1, 4, 1, 5');
    text.style.width = '11rem';
    const custom = () => {
      const parts = text.value.split(/[\s,，、]+/).filter(Boolean).map(Number);
      if (!parts.length || parts.length > 12 || parts.some((x) => !Number.isInteger(x) || x < 0 || x > 9)) {
        player.load([{ line: 0, A: [], C: [], B: [], aS: {}, cS: {}, bS: {}, cM: {}, msg: V.L('請輸入 1 到 12 個介於 0 到 9 的整數，用逗號或空白隔開，例如「3, 1, 4, 1, 5」。', 'Please enter 1 to 12 integers between 0 and 9, separated by commas or spaces, for example "3, 1, 4, 1, 5".', '0 から 9 までの整数を 1〜12 個、カンマか空白で区切って入力してください。例：「3, 1, 4, 1, 5」。') }]);
        return;
      }
      run(parts);
    };
    text.addEventListener('change', custom);
    player.extra.append(
      V.button(V.L('換一組隨機數字', 'New random numbers', '別の乱数にする'), () => run(Array.from({ length: size() }, () => V.rand(0, 7)))),
      V.button(V.L('很多重複', 'Lots of duplicates', '重複が多い'), () => run(Array.from({ length: size() }, () => V.rand(1, 3)))),
      V.field(V.L('自己輸入（0～9）', 'Your own (0–9)', '自分で入力（0〜9）'), text),
      V.button(V.L('排這一組', 'Sort these', 'これを並べる'), custom),
    );
    run(Array.from({ length: size() }, () => V.rand(0, 7)));
  }

  /* ------------------------------------------------------------------ */
  /* 3. 基數排序（從個位數開始）                                          */
  /* ------------------------------------------------------------------ */
  const PLACE = [V.L('個位數', 'ones digit', '一の位'), V.L('十位數', 'tens digit', '十の位'), V.L('百位數', 'hundreds digit', '百の位'), V.L('千位數', 'thousands digit', '千の位')];
  const pad = (x, d) => String(x).padStart(d, '0');

  function radixFrames(input, d) {
    let a = input.slice();
    const F = [], n = a.length;
    const snap = (o, buckets) => F.push({ line: o.line, msg: o.msg, arr: a.map((x) => pad(x, d)), aS: o.aS || {}, marks: o.marks || {},
      buckets: buckets ? buckets.map((b) => b.map((x) => pad(x, d))) : null, bS: o.bS || {} });
    snap({ line: 1, msg: V.L(`這 ${n} 個數字最多 ${d} 位（不足 ${d} 位的前面補 0）。基數排序從「最不重要」的${PLACE[0]}開始，一位一位往左，每一輪都依照那一位把數字分進 0～9 號桶子，再依序收回來。`, `These ${n} numbers have at most ${d} digit${d === 1 ? '' : 's'} (shorter ones are padded with leading zeros). Radix sort starts with the least significant digit, the ${PLACE[0]}, and moves left one digit at a time. Each round drops the numbers into buckets 0 to 9 by that digit, then collects them back in order.`, `この ${n} 個の数は最大 ${d} 桁です（${d} 桁に満たないものは前に 0 を補います）。基数ソートは「いちばん重要でない」${PLACE[0]}から始めて、1 桁ずつ左へ進みます。各ラウンドでその桁にしたがって数を 0〜9 番のバケツに分け、順に回収します。`) });
    for (let t = 0; t < d; t++) {
      const div = 10 ** t, digit = (x) => Math.floor(x / div) % 10;
      const buckets = Array.from({ length: 10 }, () => []);
      const marks = {};
      a.forEach((x, j) => { marks[j] = String(digit(x)); });
      snap({ line: 4, marks, msg: V.L(`第 ${t + 1} 輪：只看${PLACE[t]}（每個格子下面的小字）。準備 10 個空的桶子，編號 0 到 9。`, `Round ${t + 1}: look only at the ${PLACE[t]} (the small number under each cell). Set up 10 empty buckets, numbered 0 to 9.`, `${t + 1} ラウンド目：${PLACE[t]}だけを見ます（各マスの下の小さな数字）。0 から 9 までの番号をつけた空のバケツを 10 個用意します。`) }, buckets);
      a.forEach((x, j) => {
        const g = digit(x);
        buckets[g].push(x);
        snap({ line: 6, marks, aS: { [j]: 'current' }, bS: { [`${buckets[g].length - 1},${g}`]: 'swap' },
          msg: V.L(`${pad(x, d)} 的${PLACE[t]}是 ${g}，放到 ${g} 號桶子的最後面${buckets[g].length > 1 ? `，排在 ${pad(buckets[g][buckets[g].length - 2], d)} 的後面` : ''}。`, `The ${PLACE[t]} of ${pad(x, d)} is ${g}, so it goes at the end of bucket ${g}${buckets[g].length > 1 ? `, behind ${pad(buckets[g][buckets[g].length - 2], d)}` : ''}.`, `${pad(x, d)} の${PLACE[t]}は ${g} なので、${g} 番のバケツのいちばん後ろに入れます${buckets[g].length > 1 ? `（${pad(buckets[g][buckets[g].length - 2], d)} の後ろ）` : ''}。`) }, buckets);
      });
      a = [].concat(...buckets);
      const ok = {};
      a.forEach((_, j) => { ok[j] = 'changed'; });
      snap({ line: 7, aS: ok, msg: V.L(`從 0 號桶子到 9 號桶子，依序把數字收回來；同一個桶子裡，先放進去的先拿出來。現在的順序是 ${a.map((x) => pad(x, d)).join(', ')}。`, `Collect the numbers back from bucket 0 through bucket 9 in order; within a bucket, whatever went in first comes out first. The order is now ${a.map((x) => pad(x, d)).join(', ')}.`, `0 番から 9 番のバケツまで、順に数を回収します。同じバケツの中では、先に入れたものが先に出ます。今の順番は ${a.map((x) => pad(x, d)).join(', ')} です。`) }, buckets);
      if (t < d - 1) {
        snap({ line: 8, msg: t === 0
          ? V.L('如果只看個位數，這排數字已經排好了。下一輪換看十位數；十位數一樣的數字，因為分桶時是穩定的，會保留這一輪排好的個位數順序。', 'Looking only at the ones digit, this row is already sorted. Next round we look at the tens digit. Numbers with the same tens digit keep the ones-digit order from this round, because putting them into buckets is stable.', '一の位だけを見れば、この並びはもう整列しています。次のラウンドでは十の位を見ます。十の位が同じ数は、バケツへの分け方が安定なので、このラウンドで整えた一の位の順番を保ちます。')
          : V.L(`如果只看最後 ${t + 1} 位，這排數字已經排好了。繼續處理下一位。`, `Looking only at the last ${t + 1} digits, this row is already sorted. On to the next digit.`, `最後の ${t + 1} 桁だけを見れば、この並びはもう整列しています。次の桁へ進みましょう。`) });
      }
    }
    snap({ line: 9, aS: Object.fromEntries(V.span(0, n - 1).map((j) => [j, 'sorted'])), msg: V.L(`${d} 輪結束，全部排好了！每一輪都只把 ${n} 個數字分桶、收回一次，總共是 O(d · (n + 10))。關鍵在於每一輪都是穩定的：高位一樣時，低位已經排好的順序不會被打亂。`, `After ${d} round${d === 1 ? '' : 's'}, everything is sorted! Each round just drops the ${n} numbers into buckets and collects them once, for a total of O(d · (n + 10)). The key is that every round is stable: when the higher digits tie, the order already established by the lower digits isn't disturbed.`, `${d} ラウンドが終わり、すべて整列しました！各ラウンドでは ${n} 個の数をバケツに分けて回収するのを 1 回するだけなので、全体で O(d · (n + 10)) です。大事なのは各ラウンドが安定なことです。上の桁が同じなら、下の桁ですでに整えた順番は崩れません。`) });
    return F;
  }

  function setupRadix(fig) {
    const rows = stacked(fig, [
      { label: V.L('目前的陣列（格子下面的小字是這一輪看的那一位）', 'Current array (the small number under each cell is the digit used this round)', '今の配列（マスの下の小さな数字は、このラウンドで見る桁）'), kind: 'cells', opts: { index: false } },
      { label: V.L('0～9 號桶子', 'Buckets 0–9', '0〜9 番のバケツ'), kind: 'matrix', opts: { colLabels: V.span(0, 9).map(String) } },
    ], [['current', V.L('正在分桶的數字', 'Number being bucketed', 'バケツに分けている数')], ['swap', V.L('剛放進桶子', 'Just put in a bucket', 'バケツに入れたところ')], ['changed', V.L('剛收回來', 'Just collected', '回収したところ')], ['sorted', V.L('排好了', 'Sorted', '並べ終わり')]]);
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
      V.button(V.L('換一組三位數', 'New 3-digit numbers', '別の 3 桁の数にする'), () => run(Array.from({ length: size() }, () => V.rand(100, 999)))),
      V.button(V.L('位數長短不一', 'Mixed lengths', '桁数がばらばら'), () => run(Array.from({ length: size() }, () => (Math.random() < 0.5 ? V.rand(1, 99) : V.rand(100, 999))))),
      V.button(V.L('個位數都一樣', 'Same ones digit', '一の位が全部同じ'), () => { const u = V.rand(0, 9); run(Array.from({ length: size() }, () => V.rand(10, 99) * 10 + u)); }),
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
    snap({ line: 1, msg: V.L(`這 ${n} 個數字都在 0 和 1 之間。桶子排序把 [0, 1) 平均切成 ${n} 段，每一段是一個桶子：第 k 號桶子負責 k/${n} 到 (k+1)/${n} 之間的數字。`, `These ${n} numbers are all between 0 and 1. Bucket sort cuts [0, 1) into ${n} equal pieces, one bucket per piece: bucket k takes the numbers between k/${n} and (k+1)/${n}.`, `この ${n} 個の数はすべて 0 と 1 のあいだにあります。バケツソートは [0, 1) を ${n} 等分し、1 区間を 1 つのバケツにします。k 番のバケツは k/${n} から (k+1)/${n} のあいだの数を受け持ちます。`) });
    input.forEach((x, j) => {
      const g = Math.floor((n * x) / 100);
      buckets[g].push(x);
      snap({ line: 5, aS: { [j]: 'current' }, bS: { [`${buckets[g].length - 1},${g}`]: 'swap' }, msg: V.L(`${dec(x)} × ${n} = ${((n * x) / 100).toFixed(2)}，無條件捨去得到 ${g}，放進 ${g} 號桶子。`, `${dec(x)} × ${n} = ${((n * x) / 100).toFixed(2)}, which rounds down to ${g}, so it goes into bucket ${g}.`, `${dec(x)} × ${n} = ${((n * x) / 100).toFixed(2)} の小数点以下を切り捨てると ${g} なので、${g} 番のバケツに入れます。`) });
    });
    const sizes = buckets.map((b) => b.length);
    const maxB = Math.max(...sizes), empty = sizes.filter((s) => s === 0).length;
    snap({ line: 6, msg: V.L(`分完了。最擠的桶子有 ${maxB} 個數字，有 ${empty} 個桶子是空的。${maxB <= 3 ? '資料分布得很平均時，每個桶子裡都只有寥寥幾個數字。' : '資料都擠在一起的時候，少數幾個桶子會特別滿，這正是桶子排序最怕的情況。'}`, `All distributed. The fullest bucket holds ${maxB} number${maxB === 1 ? '' : 's'}, and ${empty} bucket${empty === 1 ? ' is' : 's are'} empty. ${maxB <= 3 ? 'When the data is spread evenly, every bucket holds only a few numbers.' : 'When the data is bunched together, a few buckets get especially full, and that is exactly what bucket sort fears most.'}`, `分け終わりました。いちばん混んでいるバケツには ${maxB} 個の数があり、空のバケツは ${empty} 個です。${maxB <= 3 ? 'データが均等に散らばっていれば、どのバケツにも数はほんの少ししか入りません。' : 'データが一か所に固まっていると、一部のバケツだけが特に混みます。これこそバケツソートがいちばん苦手な状況です。'}`) });
    buckets.forEach((b, g) => {
      if (b.length < 2) return;
      const before = b.map(dec).join('、'), beforeEn = b.map(dec).join(', ');
      b.sort((x, y) => x - y);
      const st = {};
      b.forEach((_, r) => { st[`${r},${g}`] = 'changed'; });
      snap({ line: 7, bS: st, msg: V.L(`${g} 號桶子裡有 ${b.length} 個數字（${before}），用插入排序排好：${b.map(dec).join('、')}。${b.length > 4 ? `桶子裡的數字一多，插入排序就要比較很多次。` : ''}`, `Bucket ${g} holds ${b.length} numbers (${beforeEn}); insertion sort puts them in order: ${b.map(dec).join(', ')}.${b.length > 4 ? ' Once a bucket holds many numbers, insertion sort has to make a lot of comparisons.' : ''}`, `${g} 番のバケツには ${b.length} 個の数（${before}）があり、挿入ソートで並べます：${b.map(dec).join('、')}。${b.length > 4 ? 'バケツの中の数が多くなると、挿入ソートの比較回数も多くなります。' : ''}`) });
    });
    out = [].concat(...buckets);
    snap({ line: 8, out: true, aS: Object.fromEntries(V.span(0, n - 1).map((j) => [j, 'sorted'])), msg: V.L(`從 0 號桶子到 ${n - 1} 號桶子依序接起來，就是排好的結果：${out.map(dec).join(', ')}。數字分布均勻時，每個桶子平均只有常數個數字，總時間的期望值是 O(n)。`, `Joining bucket 0 through bucket ${n - 1} in order gives the sorted result: ${out.map(dec).join(', ')}. When the numbers are spread evenly, each bucket holds only a constant number of them on average, so the expected total time is O(n).`, `0 番から ${n - 1} 番のバケツを順につなげれば、並べ終わった結果になります：${out.map(dec).join(', ')}。数が均等に散らばっていれば、各バケツに入る数は平均して定数個なので、全体の時間の期待値は O(n) です。`) });
    return F;
  }

  function setupBucket(fig) {
    const rows = stacked(fig, [
      { label: V.L('陣列（一開始是輸入，最後是排好的結果）', 'Array (the input at first, the sorted result at the end)', '配列（最初は入力、最後は並べ終わった結果）'), kind: 'cells', opts: { index: false } },
      { label: V.L('桶子（上面的數字是桶子的編號）', 'Buckets (the numbers on top are bucket numbers)', 'バケツ（上の数字はバケツの番号）'), kind: 'matrix', opts: {} },
    ], [['current', V.L('正在分配的數字', 'Number being distributed', '振り分け中の数')], ['swap', V.L('剛放進桶子', 'Just put in a bucket', 'バケツに入れたところ')], ['changed', V.L('剛排好的桶子', 'Bucket just sorted', '並べたばかりのバケツ')], ['sorted', V.L('最後的結果', 'Final result', '最終結果')]]);
    const player = new V.Player(fig, (f) => {
      rows[0].draw({ cells: f.arr, states: f.aS });
      const B = f.buckets, h = Math.max(1, ...B.map((b) => b.length));
      const grid = Array.from({ length: h }, (_, r) => B.map((b) => (r < b.length ? b[r] : null)));
      rows[1].draw({ grid, states: f.bS, colLabels: B.map((_, k) => String(k)) });
    });
    const size = () => (V.narrow() ? 7 : 10);
    const run = (data) => player.load(bucketFrames(data));
    player.extra.append(
      V.button(V.L('換一組（分布均勻）', 'New data (evenly spread)', '別のデータ（均等に散らばる）'), () => run(Array.from({ length: size() }, () => V.rand(0, 99)))),
      V.button(V.L('都擠在一起', 'All bunched together', '一か所に固まる'), () => { const base = V.rand(3, 6) * 10; run(Array.from({ length: size() }, () => base + V.rand(0, 9))); }),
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
      if (F.result !== [...t].sort((x, y) => x - y).join(', ')) throw new Error(`${k} 的決策樹走錯葉子：${t}`);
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
