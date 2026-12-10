/*
 * 附錄 B 集合、關係、函數、圖與樹 — 互動圖解
 *
 *   appB-relation     關係的四個性質：自反、對稱、反對稱、遞移（可以自己點格子）
 *   appB-graph        無向圖探索：度數、連通元件、環，判斷是不是樹或森林（可以自己加邊、拿掉邊）
 *   appB-rooted-tree  自由樹選一個根，一層一層變成有根樹：深度、高度、葉子
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  const subStage = (stage, caption) => {
    if (caption) stage.append(V.el('p', 'fine', caption));
    const d = V.el('div', 'viz-stage');
    stage.append(d);
    return d;
  };
  const selectBox = (pairs, value) => {
    const s = V.el('select');
    pairs.forEach(([v, label]) => {
      const o = V.el('option', null, label);
      o.value = v;
      s.append(o);
    });
    s.value = value;
    return s;
  };
  const letter = (k) => String.fromCharCode(65 + k);
  const listText = (arr) => arr.join('、');
  /** 英文的列舉：A、A and B、A, B, and C */
  const listEn = (arr) => (arr.length < 3 ? arr.join(' and ') : `${arr.slice(0, -1).join(', ')}, and ${arr[arr.length - 1]}`);
  /** 英文的序數：1st、2nd、3rd、4th…… */
  const ord = (k) => {
    const t = k % 100, d = k % 10;
    return k + (t >= 11 && t <= 13 ? 'th' : d === 1 ? 'st' : d === 2 ? 'nd' : d === 3 ? 'rd' : 'th');
  };

  /* ------------------------------------------------------------------ */
  /* appB-relation：關係的性質                                            */
  /* ------------------------------------------------------------------ */
  const RELATIONS = [
    ['mod3', V.L('a 和 b 除以 3 的餘數相同', 'a and b leave the same remainder when divided by 3', 'a と b を 3 で割った余りが等しい'), (a, b) => a % 3 === b % 3],
    ['parity', V.L('a + b 是偶數', 'a + b is even', 'a + b が偶数'), (a, b) => (a + b) % 2 === 0],
    ['divides', V.L('a 整除 b', 'a divides b', 'a が b を割り切る'), (a, b) => b % a === 0],
    ['le', 'a ≤ b', (a, b) => a <= b],
    ['lt', 'a < b', (a, b) => a < b],
    ['near', '|a − b| ≤ 1', (a, b) => Math.abs(a - b) <= 1],
    ['custom', V.L('自己點格子決定', 'Click cells to build your own', '自分でマスをクリックして決める'), null],
  ];
  const CLASS_COLORS = ['good', 'key', 'pivot', 'found', 'current', 'path'];

  function relationFrames(R, name) {
    const n = R.length, F = [];
    const grid = R.map((row) => row.map((x) => (x ? '✓' : '')));
    const cell = (a, b) => `(${a + 1},${b + 1})`;
    const snap = (line, states, msg) => F.push({ line, grid, states, msg });
    const checked = (cls, skipDiag) => {
      const s = {};
      R.forEach((row, a) => row.forEach((x, b) => { if (x && !(skipDiag && a === b)) s[`${a},${b}`] = cls; }));
      return s;
    };
    let count = 0;
    R.forEach((row) => row.forEach((x) => { if (x) count++; }));
    snap(2, {}, V.L(`這是集合 {${V.span(1, n).join(', ')}} 上的一個關係 R：「${name}」。第 a 列、第 b 行打勾，代表 a R b 成立，一共有 ${count} 對。接下來一項一項檢查它有哪些性質。`,
      `This is a relation R on the set {${V.span(1, n).join(', ')}}: "${name}". A check mark in row a, column b means a R b holds, and there ${count === 1 ? 'is 1 pair' : `are ${count} pairs`} in all. Next, let's check which properties it has, one at a time.`,
      `これは集合 {${V.span(1, n).join(', ')}} 上の関係 R：「${name}」です。a 行 b 列にチェックがあれば a R b が成り立つという意味で、全部で ${count} 組あります。これから、どんな性質をもつかを 1 つずつ確かめていきます。`));

    // 自反
    const diag = {};
    for (let a = 0; a < n; a++) diag[`${a},${a}`] = 'compare';
    snap(3, diag, V.L(`自反性（reflexive）：每個元素都要和自己有關係，也就是對角線上的 (1,1)、(2,2)、…、(${n},${n}) 要全部打勾。`,
      `Reflexive: every element must be related to itself. That means the diagonal cells (1,1), (2,2), …, (${n},${n}) must all be checked.`,
      `反射律（reflexive）：どの要素も自分自身と関係していなければなりません。つまり、対角線上の (1,1)、(2,2)、…、(${n},${n}) にすべてチェックが必要です。`));
    const missing = V.span(0, n - 1).filter((a) => !R[a][a]);
    const refl = missing.length === 0, irrefl = missing.length === n;
    const dres = {};
    for (let a = 0; a < n; a++) dres[`${a},${a}`] = R[a][a] ? 'good' : 'bad';
    snap(3, dres, refl
      ? V.L('對角線全部打勾，所以 R 是自反的。', 'Every diagonal cell is checked, so R is reflexive.', '対角線にすべてチェックが入っているので、R は反射的です。')
      : V.L(`對角線上的 ${listText(missing.map((a) => cell(a, a)))} 沒有打勾，所以 R 不是自反的。${irrefl ? '而且對角線一格都沒有勾：沒有任何元素和自己有關係，這叫做反自反（irreflexive）。' : ''}`,
        `The diagonal ${missing.length === 1 ? 'cell' : 'cells'} ${listEn(missing.map((a) => cell(a, a)))} ${missing.length === 1 ? 'is' : 'are'} not checked, so R is not reflexive.${irrefl ? ' In fact, not a single diagonal cell is checked: no element is related to itself. A relation like that is called irreflexive.' : ''}`,
        `対角線上の ${listText(missing.map((a) => cell(a, a)))} にチェックがないので、R は反射的ではありません。${irrefl ? 'しかも対角線には 1 つもチェックがありません。自分自身と関係している要素が 1 つもない関係を、非反射的（irreflexive）といいます。' : ''}`));

    // 對稱
    let symBad = null;
    for (let a = 0; a < n && !symBad; a++) for (let b = 0; b < n; b++) if (R[a][b] && !R[b][a]) { symBad = [a, b]; break; }
    snap(4, checked('compare'), V.L('對稱性（symmetric）：只要 a R b，就要有 b R a。在表格上的意思是：把對角線當成一面鏡子，每一個打勾的格子，鏡子另一邊的格子也要打勾。',
      'Symmetric: whenever a R b, you also need b R a. On the table, picture the diagonal as a mirror: for every checked cell, its mirror image on the other side must be checked too.',
      '対称律（symmetric）：a R b なら、必ず b R a でなければなりません。表の上では、対角線を鏡に見立てたとき、チェックの入ったマスの鏡の反対側のマスにもチェックが必要、という意味です。'));
    const sym = !symBad;
    if (symBad) {
      const [a, b] = symBad;
      snap(4, { [`${a},${b}`]: 'compare', [`${b},${a}`]: 'bad' }, V.L(`${cell(a, b)} 打勾了，但鏡子另一邊的 ${cell(b, a)} 沒有：${a + 1} R ${b + 1} 成立，${b + 1} R ${a + 1} 卻不成立，所以 R 不是對稱的。`,
        `${cell(a, b)} is checked, but its mirror image ${cell(b, a)} is not: ${a + 1} R ${b + 1} holds while ${b + 1} R ${a + 1} doesn't, so R is not symmetric.`,
        `${cell(a, b)} にはチェックがあるのに、鏡の反対側の ${cell(b, a)} にはありません。${a + 1} R ${b + 1} は成り立つのに ${b + 1} R ${a + 1} は成り立たないので、R は対称的ではありません。`));
    } else {
      snap(4, checked('good'), count
        ? V.L('每一個打勾的格子，鏡子另一邊也都打勾了，所以 R 是對稱的。', 'Every checked cell has its mirror image checked too, so R is symmetric.', 'チェックの入ったどのマスも、鏡の反対側にチェックが入っているので、R は対称的です。')
        : V.L('R 一對都沒有，所以找不到任何反例，R 是對稱的。這種「因為沒有反例而成立」的情況，叫做空虛地成立（vacuously true）。',
          'R contains no pairs at all, so there is no counterexample to be found, and R is symmetric. A statement that holds simply because there are no counterexamples is called vacuously true.',
          'R には組が 1 つもないので、反例が見つからず、R は対称的です。このように「反例がないから成り立つ」ことを、空虚に真（vacuously true）といいます。'));
    }

    // 反對稱
    let antiBad = null;
    for (let a = 0; a < n && !antiBad; a++) for (let b = a + 1; b < n; b++) if (R[a][b] && R[b][a]) { antiBad = [a, b]; break; }
    snap(5, checked('compare', true), V.L('反對稱性（antisymmetric）：兩個「不同」的元素，不能互相都有關係。在表格上，鏡子兩邊的格子（對角線不算）不能同時打勾。',
      "Antisymmetric: two different elements can't be related in both directions. On the table, a cell and its mirror image (not counting the diagonal) can't both be checked.",
      '反対称律（antisymmetric）：「異なる」2 つの要素が、互いに関係し合うことはできません。表の上では、鏡の両側のマス（対角線は除く）に同時にチェックが入ってはいけない、という意味です。'));
    const anti = !antiBad;
    if (antiBad) {
      const [a, b] = antiBad;
      snap(5, { [`${a},${b}`]: 'bad', [`${b},${a}`]: 'bad' }, V.L(`${cell(a, b)} 和 ${cell(b, a)} 都打勾了，但 ${a + 1} ≠ ${b + 1}，所以 R 不是反對稱的。`,
        `Both ${cell(a, b)} and ${cell(b, a)} are checked, but ${a + 1} ≠ ${b + 1}, so R is not antisymmetric.`,
        `${cell(a, b)} と ${cell(b, a)} の両方にチェックがありますが、${a + 1} ≠ ${b + 1} なので、R は反対称的ではありません。`));
    } else {
      snap(5, checked('good', true), V.L('沒有任何兩個不同的元素互相都有關係，所以 R 是反對稱的。注意「對稱」和「反對稱」並不是相反詞：一個關係可以兩個都是，也可以兩個都不是。',
        'No two different elements are related in both directions, so R is antisymmetric. Notice that "symmetric" and "antisymmetric" are not opposites: a relation can be both, or neither.',
        '互いに関係し合う異なる 2 つの要素はないので、R は反対称的です。「対称」と「反対称」は反対の意味ではないことに注意しましょう。関係は両方を満たすこともあれば、どちらも満たさないこともあります。'));
    }

    // 遞移
    let trBad = null;
    for (let a = 0; a < n && !trBad; a++) {
      for (let b = 0; b < n && !trBad; b++) {
        if (!R[a][b]) continue;
        for (let c = 0; c < n; c++) if (R[b][c] && !R[a][c]) { trBad = [a, b, c]; break; }
      }
    }
    snap(9, checked('compare'), V.L('遞移性（transitive）：只要 a R b 而且 b R c，就要有 a R c。像接力一樣：從 a 能到 b、從 b 能到 c，那 a 也要能直接到 c。程式先把每個元素「能直接到的點」收集成 after，再檢查：對每一個 a R b，b 能到的點，a 也都要能到，也就是 after[b] <= after[a]（子集合）。',
      'Transitive: whenever a R b and b R c, you also need a R c. Think of a relay: if a can get to b and b can get to c, then a must be able to get to c directly. The code first gathers, for each element, the elements it reaches directly into after. Then it checks that for every a R b, a reaches everything b reaches, that is, after[b] <= after[a] (a subset).',
      '推移律（transitive）：a R b かつ b R c なら、必ず a R c でなければなりません。リレーのようなものです。a から b へ行けて、b から c へ行けるなら、a から c へも直接行けなければなりません。プログラムはまず、各要素が「直接行ける点」を after に集めます。次に、すべての a R b について、b が行ける点には a も行けること、つまり after[b] <= after[a]（部分集合）を確かめます。'));
    const trans = !trBad;
    if (trBad) {
      const [a, b, c] = trBad;
      snap(9, { [`${a},${b}`]: 'compare', [`${b},${c}`]: 'compare', [`${a},${c}`]: 'bad' }, V.L(`${cell(a, b)} 和 ${cell(b, c)} 都打勾了，照理說 ${cell(a, c)} 也要打勾，但它沒有：${c + 1} 在 after[${b + 1}] 裡，卻不在 after[${a + 1}] 裡，所以 R 不是遞移的。`,
        `Both ${cell(a, b)} and ${cell(b, c)} are checked, so ${cell(a, c)} ought to be checked too, but it isn't: ${c + 1} is in after[${b + 1}] but not in after[${a + 1}], so R is not transitive.`,
        `${cell(a, b)} と ${cell(b, c)} の両方にチェックがあるので、本来なら ${cell(a, c)} にもチェックが必要ですが、ありません。${c + 1} は after[${b + 1}] に入っているのに after[${a + 1}] には入っていないので、R は推移的ではありません。`));
    } else {
      snap(9, checked('good'), V.L('把所有「a R b 而且 b R c」的組合都檢查過了，(a, c) 也都有打勾，所以 R 是遞移的。',
        'We checked every combination with a R b and b R c, and (a, c) is always checked as well, so R is transitive.',
        '「a R b かつ b R c」となる組み合わせをすべて確かめたところ、(a, c) にも必ずチェックが入っていたので、R は推移的です。'));
    }

    // 總結
    if (refl && sym && trans) {
      const seen = Array(n).fill(false), classes = [], states = {};
      for (let a = 0; a < n; a++) {
        if (seen[a]) continue;
        const cls = V.span(0, n - 1).filter((b) => R[a][b]);
        cls.forEach((b) => { seen[b] = true; });
        classes.push(cls);
      }
      classes.forEach((cls, k) => cls.forEach((a) => cls.forEach((b) => { states[`${a},${b}`] = CLASS_COLORS[k % CLASS_COLORS.length]; })));
      snap(10, states, V.L(`R 同時是自反、對稱、遞移的，所以它是等價關係（equivalence relation）。它把這 ${n} 個元素分成 ${classes.length} 個等價類：${listText(classes.map((c) => `{${c.map((a) => a + 1).join(', ')}}`))}（表格上用不同顏色標出）。同一類裡的元素兩兩都有關係，不同類之間完全沒有關係，而且每個元素剛好屬於一類。`,
        `R is reflexive, symmetric and transitive all at once, so it is an equivalence relation. It splits these ${n} elements into ${classes.length} equivalence ${classes.length === 1 ? 'class' : 'classes'}: ${listEn(classes.map((c) => `{${c.map((a) => a + 1).join(', ')}}`))} (shown in different colors on the table). Any two elements in the same class are related, elements in different classes are never related, and every element belongs to exactly one class.`,
        `R は反射的、対称的、推移的のすべてを満たすので、同値関係（equivalence relation）です。この ${n} 個の要素は、${classes.length} 個の同値類 ${listText(classes.map((c) => `{${c.map((a) => a + 1).join(', ')}}`))} に分かれます（表では色分けしています）。同じ類の要素どうしはすべて関係があり、異なる類の間にはまったく関係がなく、どの要素もちょうど 1 つの類に属します。`));
    } else if (refl && anti && trans) {
      let inc = null;
      for (let a = 0; a < n && !inc; a++) for (let b = a + 1; b < n; b++) if (!R[a][b] && !R[b][a]) { inc = [a, b]; break; }
      const states = checked('good');
      if (inc) { states[`${inc[0]},${inc[1]}`] = 'compare'; states[`${inc[1]},${inc[0]}`] = 'compare'; }
      snap(10, states, V.L(`R 是自反、反對稱、遞移的，所以它是偏序（partial order）。${inc ? `不過 ${inc[0] + 1} 和 ${inc[1] + 1} 互相都沒有關係（黃色的兩格都沒勾），這兩個元素「無法比較」，所以它不是全序。` : '而且任意兩個元素都能比較（不是 a R b 就是 b R a），所以它還是全序（total order），可以把所有元素排成一直線。'}`,
        `R is reflexive, antisymmetric and transitive, so it is a partial order. ${inc ? `But ${inc[0] + 1} and ${inc[1] + 1} aren't related in either direction (neither yellow cell is checked). These two elements are "incomparable," so it is not a total order.` : 'On top of that, any two elements can be compared (either a R b or b R a), so it is also a total order: you can line up all the elements in a single row.'}`,
        `R は反射的、反対称的、推移的なので、半順序（partial order）です。${inc ? `ただし ${inc[0] + 1} と ${inc[1] + 1} はどちら向きにも関係がありません（黄色の 2 マスはどちらもチェックなし）。この 2 つの要素は「比較できない」ので、全順序ではありません。` : 'しかも、どの 2 つの要素も比較できる（a R b か b R a のどちらかが成り立つ）ので、全順序（total order）でもあります。すべての要素を一直線に並べられます。'}`));
    } else if (irrefl && trans) {
      snap(10, checked('good'), V.L('R 是反自反、遞移的（這兩個性質加起來，自動保證了反對稱）。這種關係叫做嚴格偏序（strict partial order），「小於」就是最典型的例子：它和「小於或等於」只差在對角線。',
        'R is irreflexive and transitive (together, these two properties automatically guarantee antisymmetry). A relation like this is called a strict partial order. "Less than" is the classic example: it differs from "less than or equal to" only on the diagonal.',
        'R は非反射的かつ推移的です（この 2 つの性質がそろうと、反対称性も自動的に成り立ちます）。このような関係を狭義半順序（strict partial order）といいます。「より小さい」が典型的な例で、「以下」とは対角線だけが違います。'));
    } else {
      const props = [refl && '自反', sym && '對稱', anti && '反對稱', trans && '遞移'].filter(Boolean);
      const propsEn = [refl && 'reflexive', sym && 'symmetric', anti && 'antisymmetric', trans && 'transitive'].filter(Boolean);
      const propsJa = [refl && '反射律', sym && '対称律', anti && '反対称律', trans && '推移律'].filter(Boolean);
      snap(10, {}, V.L(`R ${props.length ? `有${listText(props)}這${props.length === 1 ? '個' : '幾個'}性質` : '這四個性質一個都沒有'}，但是湊不成等價關係（需要自反＋對稱＋遞移），也湊不成偏序（需要自反＋反對稱＋遞移）。試著在表格上點幾下，把它修成等價關係或偏序看看。`,
        `R ${propsEn.length ? `is ${listEn(propsEn)}` : 'has none of these four properties'}, but that isn't enough for an equivalence relation (which needs reflexive + symmetric + transitive) or for a partial order (which needs reflexive + antisymmetric + transitive). Try clicking a few cells on the table to repair it into an equivalence relation or a partial order.`,
        `R ${propsJa.length ? `は${listText(propsJa)}を満たしますが` : 'はこの 4 つの性質を 1 つも満たしませんが'}、同値関係（反射＋対称＋推移が必要）にも、半順序（反射＋反対称＋推移が必要）にもなりません。表のマスを何回かクリックして、同値関係か半順序に直してみましょう。`));
    }
    return F;
  }

  const relationMatrix = (n, rule) => V.span(1, n).map((a) => V.span(1, n).map((b) => rule(a, b)));

  function setupRelation(fig) {
    const n = 6;
    const player = V.mount(fig, (stage) => V.matrix(stage, {
      rowLabels: V.span(1, n).map(String), colLabels: V.span(1, n).map(String), corner: V.L('a ＼ b', 'a \\ b', 'a ＼ b'),
    }), [
      ['compare', V.L('正在檢查的格子', 'Cells being checked', '確認中のマス')],
      ['good', V.L('符合規則', 'Follows the rule', '規則を満たす')],
      ['bad', V.L('反例：違反規則的格子', 'Counterexample: a cell that breaks the rule', '反例：規則を破るマス')],
      ['key', V.L('等價類（不同顏色是不同的類）', 'Equivalence classes (one color per class)', '同値類（色ごとに別の類）')],
    ]);
    const sel = selectBox(RELATIONS.map(([k, label]) => [k, label]), 'mod3');
    let R = relationMatrix(n, RELATIONS[0][2]);
    const nameOf = () => (sel.value === 'custom' ? V.L('自己點出來的關係', 'the one you built by clicking', '自分でクリックして作った関係') : RELATIONS.find((r) => r[0] === sel.value)[1]);
    const run = (toEnd) => {
      const F = relationFrames(R, nameOf());
      player.load(F);
      if (toEnd) player.go(F.length - 1);
    };
    sel.addEventListener('change', () => {
      const rule = RELATIONS.find((r) => r[0] === sel.value)[2];
      if (rule) R = relationMatrix(n, rule);
      run(false);
    });
    const stage = fig.querySelector('.viz-stage');
    stage.addEventListener('click', (e) => {
      const td = e.target && e.target.closest ? e.target.closest('td') : null;
      if (!td) return;
      const tr = td.parentNode;
      const r = Array.from(tr.parentNode.children).indexOf(tr);
      const c = Array.from(tr.children).indexOf(td) - 1;
      if (r < 0 || c < 0 || r >= n || c >= n) return;
      R = R.map((row) => row.slice());
      R[r][c] = !R[r][c];
      sel.value = 'custom';
      run(true);
    });
    player.extra.append(
      V.field(V.L('關係', 'Relation', '関係'), sel),
      V.button(V.L('全部清掉', 'Clear all', 'すべて消す'), () => { R = relationMatrix(n, () => false); sel.value = 'custom'; run(true); }),
    );
    run(false);
  }

  /* ------------------------------------------------------------------ */
  /* appB-graph：無向圖探索                                               */
  /* ------------------------------------------------------------------ */
  const G_N = 7;
  const G_POS = V.span(0, G_N - 1).map((k) => {
    const ang = ((-90 + (360 * k) / G_N) * Math.PI) / 180;
    return { x: Math.round(250 + 175 * Math.cos(ang)), y: Math.round(150 + 112 * Math.sin(ang)) };
  });
  const G_PRESETS = {
    tree: [[0, 1], [0, 6], [1, 2], [1, 3], [6, 5], [6, 4]],
    cycle: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 0]],
    forest: [[0, 1], [1, 2], [3, 4], [4, 5]],
    mixed: [[0, 1], [1, 2], [2, 0], [2, 3], [4, 5], [5, 6]],
  };

  function graphSpec(edges) {
    return {
      width: 500, height: 300, r: 21,
      nodes: G_POS.map((p, k) => ({ id: letter(k), x: p.x, y: p.y, sub: p.y < 150 ? 'above' : 'below' })),
      edges: edges.map(([u, v]) => ({ u: letter(u), v: letter(v) })),
      label: V.L(`一張有 ${G_N} 個點、${edges.length} 條邊的無向圖`, `An undirected graph with ${G_N} vertices and ${edges.length} ${edges.length === 1 ? 'edge' : 'edges'}`, `${G_N} 個の頂点と ${edges.length} 本の辺をもつ無向グラフ`),
    };
  }

  function graphFrames(edges) {
    const n = G_N, m = edges.length, F = [], spec = graphSpec(edges);
    const adj = V.span(0, n - 1).map(() => []);
    edges.forEach(([u, v], e) => { adj[u].push([v, e]); adj[v].push([u, e]); });
    const deg = adj.map((a) => a.length);
    const degSub = {};
    deg.forEach((d, k) => { degSub[letter(k)] = V.L(`度數 ${d}`, `degree ${d}`, `次数 ${d}`); });
    const snap = (line, o, msg) => F.push({ line, spec, node: o.node || {}, edge: o.edge || {}, nodeSub: o.sub || {}, msg });

    snap(1, {}, V.L(`這張無向圖（undirected graph）有 ${n} 個點、${m} 條邊。點一下一個點、再點另一個點，就可以在它們之間加上或拿掉一條邊。`,
      `This undirected graph has ${n} vertices and ${m} ${m === 1 ? 'edge' : 'edges'}. Click one vertex and then another to add an edge between them, or to remove the edge if it's already there.`,
      `この無向グラフ（undirected graph）には、頂点が ${n} 個、辺が ${m} 本あります。頂点を 1 つクリックしてから別の頂点をクリックすると、その間に辺を加えたり、取り除いたりできます。`));
    const sum = deg.reduce((s, d) => s + d, 0);
    const odd = V.span(0, n - 1).filter((k) => deg[k] % 2);
    snap(3, { sub: degSub }, V.L(`for 迴圈跑過每一條邊，讓兩個端點的 deg 各加 1。每個點旁邊的小字就是它的度數（degree），也就是有幾條邊連著它。全部加起來：${deg.join(' + ')} = ${sum}，剛好是邊數 ${m} 的 2 倍，因為每條邊都會被它的兩個端點各算一次。${odd.length ? `度數是奇數的點有 ${odd.length} 個（${listText(odd.map(letter))}），奇數度的點一定是偶數個。` : '這張圖每個點的度數都是偶數。'}`,
      `The for loop goes over every edge and adds 1 to deg at both of its endpoints. The small label next to each vertex is its degree: how many edges touch it. Add them all up: ${deg.join(' + ')} = ${sum}, exactly twice the number of edges (${m}), because each edge is counted once by each of its two endpoints. ${odd.length ? `${odd.length} vertices have odd degree (${listEn(odd.map(letter))}); the number of odd-degree vertices is always even.` : 'Every vertex in this graph has even degree.'}`,
      `for ループですべての辺をたどり、両端の頂点の deg をそれぞれ 1 増やします。各頂点の横の小さな文字が、その次数（degree）、つまりその頂点につながっている辺の本数です。全部足すと ${deg.join(' + ')} = ${sum} で、ちょうど辺の数 ${m} の 2 倍です。どの辺も、両端の頂点で 1 回ずつ数えられるからです。${odd.length ? `次数が奇数の頂点は ${odd.length} 個（${listText(odd.map(letter))}）あります。次数が奇数の頂点は、必ず偶数個です。` : 'このグラフでは、どの頂点の次数も偶数です。'}`));

    // 連通元件：一個一個用 BFS 找
    const comp = Array(n).fill(-1);
    let comps = 0;
    for (let s = 0; s < n; s++) {
      if (comp[s] >= 0) continue;
      const members = [s], treeEdges = [];
      comp[s] = comps;
      for (let h = 0; h < members.length; h++) {
        adj[members[h]].forEach(([v, e]) => {
          if (comp[v] < 0) { comp[v] = comps; members.push(v); treeEdges.push(e); }
        });
      }
      const node = {}, edge = {};
      for (let k = 0; k < n; k++) if (comp[k] >= 0 && comp[k] < comps) node[letter(k)] = 'done';
      members.forEach((k) => { node[letter(k)] = 'current'; });
      treeEdges.forEach((e) => { edge[e] = 'tree'; });
      comps++;
      const names = members.map(letter).sort();
      snap(6, { node, edge, sub: degSub }, members.length === 1
        ? V.L(`count_components 繼續數：${letter(s)} 沒有連著任何邊，自己一個點就是第 ${comps} 個連通元件（connected component）。`,
          `count_components keeps counting: ${letter(s)} has no edges at all, so this vertex on its own forms the ${ord(comps)} connected component.`,
          `count_components は数え続けます。${letter(s)} にはどの辺もつながっていないので、この頂点 1 つだけで ${comps} 番目の連結成分（connected component）になります。`)
        : V.L(`count_components 從還沒見過的 ${letter(s)} 出發，沿著邊能走到的點是 ${listText(names)}，它們是第 ${comps} 個連通元件（connected component）。綠色的邊是我們一路走過來用到的邊。`,
          `count_components starts from ${letter(s)}, which it hasn't seen yet. The vertices it can reach by following edges are ${listEn(names)}, and together they form the ${ord(comps)} connected component. The green edges are the ones we used along the way.`,
          `count_components は、まだ見ていない ${letter(s)} から出発します。辺をたどって行ける頂点は ${listText(names)} で、これらが ${comps} 番目の連結成分（connected component）です。緑の辺は、たどる途中で使った辺です。`));
    }

    // 找環：DFS，遇到「不是父親的已拜訪鄰居」就找到一個環
    const parent = Array(n).fill(-2), parentEdge = Array(n).fill(-1), depth = Array(n).fill(0);
    let cycle = null;
    const dfs = (u) => {
      for (const [v, e] of adj[u]) {
        if (cycle) return;
        if (e === parentEdge[u]) continue;
        if (parent[v] !== -2) {
          if (depth[v] < depth[u]) {
            const nodes = [u], es = [e];
            let x = u;
            while (x !== v) { es.push(parentEdge[x]); x = parent[x]; nodes.push(x); }
            cycle = { nodes: nodes.reverse(), edges: es };
          }
          continue;
        }
        parent[v] = u;
        parentEdge[v] = e;
        depth[v] = depth[u] + 1;
        dfs(v);
      }
    };
    for (let s = 0; s < n && !cycle; s++) {
      if (parent[s] !== -2) continue;
      parent[s] = -1;
      dfs(s);
    }
    if (cycle) {
      const node = {}, edge = {};
      cycle.nodes.forEach((k) => { node[letter(k)] = 'path'; });
      cycle.edges.forEach((e) => { edge[e] = 'path'; });
      const walk = [...cycle.nodes, cycle.nodes[0]].map(letter).join(' – ');
      snap(7, { node, edge, sub: degSub }, V.L(`邊數 ${m} 比 n − c = ${n} − ${comps} = ${n - comps} 還多，所以 has_cycle 是 True：圖裡一定有環（cycle）。例如 ${walk}：從 ${letter(cycle.nodes[0])} 出發，每條邊只走一次，最後又回到了 ${letter(cycle.nodes[0])}。`,
        `The number of edges, ${m}, is more than n − c = ${n} − ${comps} = ${n - comps}, so has_cycle is True: the graph must contain a cycle. For example, ${walk}: start at ${letter(cycle.nodes[0])}, use each edge only once, and you end up back at ${letter(cycle.nodes[0])}.`,
        `辺の数 ${m} は n − c = ${n} − ${comps} = ${n - comps} より多いので、has_cycle は True です。グラフには必ず閉路（cycle）があります。たとえば ${walk} です。${letter(cycle.nodes[0])} から出発し、どの辺も 1 回しか通らずに、また ${letter(cycle.nodes[0])} に戻ってきます。`));
    } else {
      snap(7, { sub: degSub }, V.L(`邊數 ${m} 剛好等於 n − c = ${n} − ${comps}，所以 has_cycle 是 False：這張圖裡沒有環。沒有環的時候，同一個連通元件裡的任兩個點之間，剛好只有一條不重複經過點的路。`,
        `The number of edges, ${m}, is exactly n − c = ${n} − ${comps}, so has_cycle is False: this graph has no cycle. Without cycles, any two vertices in the same connected component are joined by exactly one path that never repeats a vertex.`,
        `辺の数 ${m} はちょうど n − c = ${n} − ${comps} なので、has_cycle は False です。このグラフには閉路がありません。閉路がないとき、同じ連結成分にある任意の 2 頂点の間には、同じ頂点を 2 度通らない道がちょうど 1 本だけあります。`));
    }

    // 判斷
    const node = {};
    for (let k = 0; k < n; k++) node[letter(k)] = 'done';
    const complete = m === (n * (n - 1)) / 2
      ? V.L(`每兩個點之間都有邊，它是完全圖 K${n}。`, ` Every pair of vertices is joined by an edge, so this is the complete graph K${n}.`, `どの 2 頂点の間にも辺があるので、これは完全グラフ K${n} です。`)
      : '';
    let msg;
    if (!cycle && comps === 1) {
      msg = V.L(`連通而且沒有環：這是一棵（自由）樹！數數看，${m} 條邊剛好比 ${n} 個點少 1。在樹裡，拿掉任何一條邊都會讓它斷成兩塊；加上任何一條新的邊，都會產生一個環。`,
        `Connected and without cycles: this is a (free) tree! Count them: the ${m} edges are exactly one fewer than the ${n} vertices. In a tree, removing any edge breaks it into two pieces, and adding any new edge creates a cycle.`,
        `連結で閉路がない：これは（自由）木です！数えてみると、辺 ${m} 本は頂点 ${n} 個よりちょうど 1 少ないですね。木では、どの辺を取り除いても 2 つに分かれてしまい、新しい辺をどれか加えると必ず閉路ができます。`);
    } else if (!cycle) {
      msg = m
        ? V.L(`沒有環，但是不連通：這是一座森林（forest），由 ${comps} 棵樹組成。邊數 ${m} = 點數 ${n} − 樹的數量 ${comps}。在兩棵樹之間加一條邊，就能把它們接成一棵。`,
          `No cycles, but not connected: this is a forest made up of ${comps} trees. Number of edges ${m} = number of vertices ${n} − number of trees ${comps}. Add an edge between two of the trees and they join into one.`,
          `閉路はないが連結ではない：これは ${comps} 本の木からなる森（forest）です。辺の数 ${m} = 頂点の数 ${n} − 木の数 ${comps} です。2 本の木の間に辺を 1 本加えると、つながって 1 本の木になります。`)
        : V.L(`一條邊都沒有：每個點自己就是一棵只有一個點的樹，整張圖是由 ${n} 棵小樹組成的森林。`,
          `No edges at all: each vertex is a one-vertex tree all by itself, and the whole graph is a forest of ${n} tiny trees.`,
          `辺が 1 本もありません。どの頂点も、それだけで頂点 1 個の木になっていて、グラフ全体は ${n} 本の小さな木からなる森です。`);
    } else if (comps === 1) {
      msg = V.L(`連通，但是有環，所以不是樹。邊數 ${m} 比 ${n - 1} 多了 ${m - n + 1}；每次從某個環上拿掉一條邊，圖還是連通的，拿掉 ${m - n + 1} 條之後就會剩下一棵樹，這叫做生成樹（spanning tree）。${complete}`,
        `Connected, but it has a cycle, so it is not a tree. It has ${m} edges, ${m - n + 1} more than ${n - 1}. Each time you remove an edge that lies on a cycle, the graph stays connected; after removing ${m - n + 1} ${m - n + 1 === 1 ? 'edge' : 'edges'}, what's left is a tree, called a spanning tree.${complete}`,
        `連結ですが閉路があるので、木ではありません。辺の数 ${m} は ${n - 1} より ${m - n + 1} 多いです。閉路上の辺を 1 本取り除いても、グラフは連結のままです。${m - n + 1} 本取り除くと木が残ります。これを全域木（spanning tree）といいます。${complete}`);
    } else {
      msg = V.L(`這張圖不連通（有 ${comps} 個連通元件），而且有環，所以它既不是樹，也不是森林。`,
        `This graph is not connected (it has ${comps} connected components), and it has a cycle, so it is neither a tree nor a forest.`,
        `このグラフは連結ではなく（連結成分が ${comps} 個）、しかも閉路があるので、木でも森でもありません。`);
    }
    snap(cycle ? 9 : 10, { node, sub: degSub }, msg);
    return F;
  }

  function setupGraph(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['current', V.L('正在找的連通元件', 'Component being found', '探索中の連結成分')],
      ['done', V.L('已經找完', 'Already found', '探索済み')],
      ['tree', V.L('找元件時走過的邊', 'Edges used to find components', '成分を探すときに通った辺')],
      ['path', V.L('找到的環', 'The cycle found', '見つかった閉路')],
      ['key', V.L('你剛點選的點', 'The vertex you just picked', 'クリックしたばかりの頂点')],
    ]);
    const sub = subStage(stage);
    let draw = null, lastSpec = '', pending = -1;
    const player = new V.Player(fig, (f) => {
      const spec = JSON.stringify(f.spec);
      if (spec !== lastSpec) {
        lastSpec = spec;
        draw = V.graph(sub, f.spec);
        const svg = sub.querySelector('svg');
        if (svg) svg.style.maxWidth = '560px';
      }
      if (pending >= 0) draw({ ...f, node: { ...f.node, [letter(pending)]: 'key' } });
      else draw(f);
    });
    let edges = G_PRESETS.tree.slice();
    const run = (toEnd) => {
      pending = -1;
      const F = graphFrames(edges);
      player.load(F);
      if (toEnd) player.go(F.length - 1);
    };
    sub.addEventListener('click', (e) => {
      const g = e.target && e.target.closest ? e.target.closest('g.node') : null;
      if (!g) return;
      const k = Array.from(sub.querySelectorAll('g.node')).indexOf(g);
      if (k < 0) return;
      if (pending < 0) {
        pending = k;
        player.go(player.i);
        player.msg.textContent = V.L(`選好了 ${letter(k)}。再點另一個點，就會在它們之間加上一條邊（如果已經有邊，就會拿掉它）；再點一次 ${letter(k)} 可以取消。`,
          `${letter(k)} is selected. Click another vertex to add an edge between them (or to remove it, if there's already one there). Click ${letter(k)} again to cancel.`,
          `${letter(k)} を選びました。別の頂点をクリックすると、その間に辺を加えます（すでに辺があれば取り除きます）。もう一度 ${letter(k)} をクリックすると取り消せます。`);
        return;
      }
      if (pending === k) {
        pending = -1;
        player.go(player.i);
        return;
      }
      const u = Math.min(pending, k), v = Math.max(pending, k);
      const idx = edges.findIndex(([a, b]) => a === u && b === v);
      if (idx >= 0) edges.splice(idx, 1);
      else edges.push([u, v]);
      run(true);
    });
    const preset = (name) => () => { edges = G_PRESETS[name].map((e) => e.slice()); run(false); };
    player.extra.append(
      V.button(V.L('一棵樹', 'A tree', '木'), preset('tree')),
      V.button(V.L('一個環', 'A cycle', '閉路'), preset('cycle')),
      V.button(V.L('森林', 'A forest', '森'), preset('forest')),
      V.button(V.L('有環也不連通', 'Cycle, disconnected', '閉路あり・非連結'), preset('mixed')),
      V.button(V.L('隨機一張圖', 'Random graph', 'ランダムなグラフ'), () => {
        edges = [];
        for (let u = 0; u < G_N; u++) for (let v = u + 1; v < G_N; v++) if (Math.random() < 0.28) edges.push([u, v]);
        run(false);
      }),
      V.button(V.L('拿掉所有邊', 'Remove all edges', '辺をすべて消す'), () => { edges = []; run(false); }),
    );
    run(false);
  }

  /* ------------------------------------------------------------------ */
  /* appB-rooted-tree：自由樹變成有根樹                                   */
  /* ------------------------------------------------------------------ */
  const FREE_TREES = [
    {
      width: 560, height: 280,
      pos: [[60, 70], [60, 210], [170, 140], [290, 140], [400, 70], [400, 210], [500, 70], [500, 210]],
      edges: [[0, 2], [1, 2], [2, 3], [3, 4], [3, 5], [4, 6], [5, 7]],
      root: 2,
    },
    {
      width: 560, height: 300,
      pos: [[60, 150], [170, 150], [290, 40], [290, 150], [410, 80], [410, 220], [520, 80], [190, 255]],
      edges: [[0, 1], [1, 3], [2, 3], [3, 4], [3, 5], [3, 7], [4, 6]],
      root: 3,
    },
    {
      width: 560, height: 290,
      pos: [[60, 70], [170, 70], [280, 70], [390, 70], [500, 70], [280, 180], [180, 250], [380, 250]],
      edges: [[0, 1], [1, 2], [2, 3], [3, 4], [2, 5], [5, 6], [5, 7]],
      root: 0,
    },
  ];

  function freeSpec(T) {
    return {
      width: T.width, height: T.height, r: 21,
      nodes: T.pos.map(([x, y], k) => ({ id: letter(k), x, y, sub: y < T.height / 2 ? 'above' : 'below' })),
      edges: T.edges.map(([u, v]) => ({ u: letter(u), v: letter(v) })),
      label: V.L(`一棵有 ${T.pos.length} 個點的自由樹`, `A free tree with ${T.pos.length} vertices`, `頂点 ${T.pos.length} 個の自由木`),
    };
  }

  function rootFrames(T, root) {
    const n = T.pos.length, F = [];
    const adj = V.span(0, n - 1).map(() => []);
    T.edges.forEach(([u, v], e) => { adj[u].push([v, e]); adj[v].push([u, e]); });
    const depth = Array(n).fill(-1), parent = Array(n).fill(-1), parentEdge = Array(n).fill(-1);
    const kids = V.span(0, n - 1).map(() => []);
    const levels = [[root]];
    depth[root] = 0;
    while (true) {
      const next = [];
      levels[levels.length - 1].forEach((u) => {
        adj[u].slice().sort((a, b) => a[0] - b[0]).forEach(([v, e]) => {
          if (depth[v] >= 0) return;
          depth[v] = depth[u] + 1;
          parent[v] = u;
          parentEdge[v] = e;
          kids[u].push(v);
          next.push(v);
        });
      });
      if (!next.length) break;
      levels.push(next);
    }
    const build = (u, maxD, hl) => ({
      label: letter(u),
      cls: hl[u] || '',
      children: kids[u].filter((v) => depth[v] <= maxD).map((v) => build(v, maxD, hl)),
    });
    const snap = (line, d, msg) => {
      const node = {}, edge = {}, nodeSub = {}, hl = {};
      for (let k = 0; k < n; k++) {
        if (depth[k] > d) continue;
        const cls = k === root ? 'pivot' : depth[k] === d ? 'current' : 'visited';
        node[letter(k)] = cls;
        hl[k] = cls;
        nodeSub[letter(k)] = V.L(`深度 ${depth[k]}`, `depth ${depth[k]}`, `深さ ${depth[k]}`);
        if (parentEdge[k] >= 0) edge[parentEdge[k]] = depth[k] === d ? 'active' : 'tree';
      }
      F.push({ line, node, edge, nodeSub, tree: d >= 0 ? build(root, d, hl) : null, msg });
    };
    const R = letter(root);
    snap(1, -1, V.L(`這是一棵自由樹（free tree）：${n} 個點、${n - 1} 條邊，連通而且沒有環。它沒有上下之分；只要挑一個點當根（root），把它「提起來」，就變成一棵有根樹（rooted tree）。這次選 ${R} 當根，點一下其他的點可以換根。`,
      `This is a free tree: ${n} vertices and ${n - 1} edges, connected and without cycles. It has no top or bottom. Pick any vertex as the root and "lift it up," and it becomes a rooted tree. This time we pick ${R} as the root; click any other vertex to change the root.`,
      `これは自由木（free tree）です。頂点 ${n} 個、辺 ${n - 1} 本で、連結で閉路がありません。上下の区別はありませんが、頂点を 1 つ根（root）に選んで「持ち上げる」と、根付き木（rooted tree）になります。今回は ${R} を根にします。ほかの頂点をクリックすると、根を変えられます。`));
    snap(3, 0, V.L(`${R} 是根，depth[${R}] = 0，第一層 level 只有 ${R} 自己。下面的樹會一層一層長出來。`,
      `${R} is the root, so depth[${R}] = 0, and the first level holds only ${R} itself. The tree below will grow one level at a time.`,
      `${R} が根なので depth[${R}] = 0 で、最初の層 level には ${R} だけがあります。下の木が 1 層ずつ伸びていきます。`));
    for (let d = 1; d < levels.length; d++) {
      const groups = levels[d - 1].filter((u) => kids[u].length).map((u) => `${letter(u)} 的孩子是 ${listText(kids[u].map(letter))}`);
      const groupsEn = levels[d - 1].filter((u) => kids[u].length).map((u) => `${letter(u)}'s ${kids[u].length === 1 ? 'child is' : 'children are'} ${listEn(kids[u].map(letter))}`);
      const groupsJa = levels[d - 1].filter((u) => kids[u].length).map((u) => `${letter(u)} の子は ${listText(kids[u].map(letter))}`);
      const one = levels[d].length === 1;
      snap(9, d, V.L(`和深度 ${d - 1} 的點相鄰、而且還不在 depth 裡的是 ${listText(levels[d].map(letter))}，它們的深度都是 ${d - 1} + 1 = ${d}：${listText(groups)}。`,
        `${one ? 'The only vertex' : 'The vertices'} next to a depth-${d - 1} vertex and not yet in depth ${one ? 'is' : 'are'} ${listEn(levels[d].map(letter))}. ${one ? 'It gets' : 'Each of them gets'} depth ${d - 1} + 1 = ${d}: ${groupsEn.join('; ')}.`,
        `深さ ${d - 1} の頂点に隣接していて、まだ depth に入っていないのは ${listText(levels[d].map(letter))} で、深さはどれも ${d - 1} + 1 = ${d} です。${groupsJa.join('。')}。`));
    }
    const h = levels.length - 1;
    const leaves = V.span(0, n - 1).filter((k) => !kids[k].length).map(letter);
    const internal = V.span(0, n - 1).filter((k) => kids[k].length).map(letter);
    snap(12, h, V.L(`下一層是空的，迴圈結束，回傳 depth。這棵有根樹的高度就是最大的深度 ${h}（最深的是 ${listText(levels[h].map(letter))}，深度 ${h}）。葉子（沒有孩子的點）有 ${leaves.length} 個：${listText(leaves)}；內部節點有 ${internal.length} 個：${listText(internal)}。邊還是那 ${n - 1} 條，但換一個點當根，父子關係、深度和高度都可能不一樣。`,
      `The next level is empty, so the loop ends and returns depth. The height of this rooted tree is its greatest depth, ${h} (the deepest ${levels[h].length === 1 ? 'vertex is' : 'vertices are'} ${listEn(levels[h].map(letter))}, at depth ${h}). Leaves (vertices with no children): ${listEn(leaves)}, ${leaves.length} in all. Internal nodes: ${listEn(internal)}, ${internal.length} in all. The edges are still the same ${n - 1}, but pick a different root and the parent-child relationships, the depths and the height may all change.`,
      `次の層は空なので、ループが終わり、depth を返します。この根付き木の高さは、いちばん大きい深さの ${h} です（いちばん深いのは ${listText(levels[h].map(letter))} で、深さ ${h}）。葉（子をもたない頂点）は ${leaves.length} 個で ${listText(leaves)}、内部節点は ${internal.length} 個で ${listText(internal)} です。辺は同じ ${n - 1} 本のままですが、根を変えると、親子関係も深さも高さも変わることがあります。`));
    return F;
  }

  function setupRootedTree(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['pivot', V.L('根', 'Root', '根')],
      ['current', V.L('這一層剛加進來的點', 'Vertices just added on this level', 'この層で加わった頂点')],
      ['visited', V.L('已經放進樹裡的點', 'Vertices already in the tree', 'すでに木に入った頂点')],
      ['active', V.L('這一層用到的邊', 'Edges used on this level', 'この層で使った辺')],
    ]);
    const top = subStage(stage, V.L('自由樹（點一下任何一個點，就選它當根）', 'Free tree (click any vertex to make it the root)', '自由木（頂点をクリックすると、それが根になります）'));
    const bottom = subStage(stage, V.L('提起來之後的有根樹', 'The rooted tree, after lifting', '持ち上げたあとの根付き木'));
    let which = 0, draw = null;
    const drawTree = V.tree(bottom, { gapX: 50, gapY: 60, label: V.L('有根樹', 'Rooted tree', '根付き木'), empty: V.L('（還沒選根）', '(no root chosen yet)', '（まだ根を選んでいません）') });
    const player = new V.Player(fig, (f) => {
      draw(f);
      drawTree({ tree: f.tree });
    });
    const sel = V.el('select');
    const mount = () => {
      const T = FREE_TREES[which];
      draw = V.graph(top, freeSpec(T));
      const svg = top.querySelector('svg');
      if (svg) svg.style.maxWidth = '560px';
      sel.replaceChildren(...T.pos.map((_, k) => {
        const o = V.el('option', null, letter(k));
        o.value = String(k);
        return o;
      }));
    };
    const run = (root) => {
      sel.value = String(root);
      player.load(rootFrames(FREE_TREES[which], root));
    };
    sel.addEventListener('change', () => run(+sel.value));
    top.addEventListener('click', (e) => {
      const g = e.target && e.target.closest ? e.target.closest('g.node') : null;
      if (!g) return;
      const k = Array.from(top.querySelectorAll('g.node')).indexOf(g);
      if (k >= 0) run(k);
    });
    player.extra.append(
      V.field(V.L('根', 'Root', '根'), sel),
      V.button(V.L('換一棵樹', 'Another tree', '別の木'), () => {
        which = (which + 1) % FREE_TREES.length;
        mount();
        run(FREE_TREES[which].root);
      }),
    );
    mount();
    run(FREE_TREES[0].root);
  }

  /* ------------------------------------------------------------------ */
  V.register('appB-relation', setupRelation, () => RELATIONS.filter((r) => r[2]).map(([, label, rule]) => relationFrames(relationMatrix(6, rule), label))
    .concat([relationFrames(relationMatrix(4, () => false), V.L('空關係', 'the empty relation', '空関係')), relationFrames(relationMatrix(3, (a, b) => a === 1 && b === 2), V.L('只有一對', 'just one pair', '1 組だけ'))]));
  V.register('appB-graph', setupGraph, () => Object.keys(G_PRESETS).map((k) => graphFrames(G_PRESETS[k]))
    .concat([graphFrames([]), graphFrames(V.span(0, G_N - 1).flatMap((u) => V.span(u + 1, G_N - 1).map((v) => [u, v])))]));
  V.register('appB-rooted-tree', setupRootedTree, () => FREE_TREES.flatMap((T) => T.pos.map((_, k) => rootFrames(T, k))));
})();
