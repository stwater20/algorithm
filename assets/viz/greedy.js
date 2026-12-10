/*
 * 第 15 章 貪婪演算法的互動圖解
 *   ch15-activity  活動選擇：時間軸上一個一個考慮，可以換成不同的貪婪規則比較看看
 *   ch15-huffman   霍夫曼編碼：輸入一句話 → 數次數 → 每次合併最少的兩棵樹 → 得到編碼表
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  const range = (lo, hi) => { const r = []; for (let k = lo; k <= hi; k++) r.push(k); return r; };
  const cmpList = (a, b) => { for (let k = 0; k < a.length; k++) if (a[k] !== b[k]) return a[k] - b[k]; return 0; };

  function selectBox(options, value) {
    const s = V.el('select');
    options.forEach(([v, label]) => { const o = V.el('option', null, label); o.value = String(v); s.append(o); });
    s.value = String(value);
    return s;
  }

  /* ------------------------------------------------------------------ */
  /* 1. 活動選擇                                                          */
  /* ------------------------------------------------------------------ */
  // 我們自己設計的一組活動：[開始, 結束)，結束的那一刻教室就空出來了。
  const DEFAULT_ACTS = [[0, 2], [1, 5], [2, 7], [3, 4], [4, 6], [5, 11], [6, 9], [8, 10], [9, 14], [10, 13]];
  const START_FAILS = [[0, 10], [1, 3], [3, 5], [5, 7], [7, 9], [10, 12]];
  const SHORT_FAILS = [[0, 5], [4, 7], [6, 11], [11, 14], [12, 13]];
  const LETTERS = 'ABCDEFGHIJKL';

  /** 把 [開始, 結束] 的清單變成活動物件，名字依照開始時間排成 A、B、C…… */
  function makeActs(pairs) {
    return pairs
      .map(([s, f]) => ({ s, f }))
      .sort((a, b) => a.s - b.s || a.f - b.f)
      .map((a, k) => ({ name: LETTERS[k], s: a.s, f: a.f }));
  }

  const RULES = {
    finish: { key: (a) => [a.f, a.s], label: V.L('最早結束', 'Earliest finish', '終了がいちばん早い') },
    start: { key: (a) => [a.s, a.f], label: V.L('最早開始', 'Earliest start', '開始がいちばん早い') },
    short: { key: (a) => [a.f - a.s, a.f], label: V.L('最短的活動', 'Shortest activity', 'いちばん短い') },
  };

  function greedyPick(acts, rule) {
    const order = range(0, acts.length - 1).sort((x, y) => cmpList(RULES[rule].key(acts[x]), RULES[rule].key(acts[y])) || x - y);
    const chosen = [];
    order.forEach((k) => {
      if (chosen.every((c) => acts[c].f <= acts[k].s || acts[k].f <= acts[c].s)) chosen.push(k);
    });
    return { order, chosen };
  }

  function activityFrames(acts, rule) {
    const n = acts.length;
    const T = Math.max(...acts.map((a) => a.f));
    const { order } = greedyPick(acts, rule);
    const natural = range(0, n - 1);
    const state = Array(n).fill('');
    const chosen = [];
    const useLast = rule !== 'short';   // 依照開始或結束時間排序時，「最晚的結束時間」就足以判斷衝突
    let last = null;
    const F = [];
    const snap = (o) => F.push({ acts, T, order, state: state.slice(), last, ...o });
    const t = (a) => V.L(`${a.name}（${a.s} 到 ${a.f}）`, `${a.name} (${a.s} to ${a.f})`, `${a.name}（${a.s}〜${a.f}）`);
    const acts1 = (k) => (k === 1 ? 'activity' : 'activities');

    snap({
      line: 1,
      order: natural,
      msg: V.L(
        `這裡有 ${n} 個活動想借同一間教室，每一條橫槓是一個活動從開始到結束的時間（結束的那一刻教室就空出來）。同一時間只能辦一個活動，我們想讓辦成的活動越多越好。`,
        `${n === 1 ? 'Here is 1 activity that wants' : `Here are ${n} activities that all want`} to use the same classroom. Each bar shows an activity from its start to its finish (the room is free again the moment an activity finishes). Only one activity can happen at a time, and we want to fit in as many as possible.`,
        `同じ教室を使いたい活動が ${n} 個あります。横棒は 1 つの活動の開始から終了までの時間です（終了した瞬間に教室は空きます）。同時に開けるのは 1 つだけなので、できるだけ多くの活動を開けるようにしたいと思います。`),
    });
    const why = {
      finish: V.L('先把活動依照「結束時間」由早到晚排好。直覺是：越早結束的活動，留給後面的時間越多。', 'First, sort the activities by finish time, earliest first. The intuition: the earlier an activity finishes, the more time it leaves for the ones after it.', 'まず、活動を「終了時刻」の早い順に並べます。直感的には、早く終わる活動ほど、後ろに多くの時間を残してくれます。'),
      start: V.L('這次試試另一個規則：依照「開始時間」由早到晚排好，誰先開始就先考慮誰。', "This time, let's try another rule: sort by start time, earliest first, and consider whichever starts first.", '今回は別のルールを試します。「開始時刻」の早い順に並べ、先に始まるものから考えます。'),
      short: V.L('這次試試「越短的活動越先考慮」：依照活動的長度由短到長排好，短的活動看起來比較不佔位置。', 'This time, let\'s try "consider shorter activities first": sort by length, shortest first, since short activities seem to take up less room.', '今回は「短い活動から先に考える」を試します。長さの短い順に並べます。短い活動のほうが場所を取らないように見えるからです。'),
    }[rule];
    snap({ line: 2, msg: why });
    if (useLast) {
      last = 0;
      snap({ line: 4, msg: V.L('一開始還沒有選任何活動，所以「已選活動中最晚的結束時間」先當作 0，紫色虛線標出了它的位置。', 'Nothing has been chosen yet, so "the latest finish time among chosen activities" starts at 0. The purple dashed line marks where it is.', 'まだ何も選んでいないので、「選んだ活動の最も遅い終了時刻」はひとまず 0 とします。紫の点線がその位置を示しています。') });
    }

    order.forEach((k) => {
      const a = acts[k];
      state[k] = 'compare';
      snap({
        line: 5,
        msg: V.L(
          `接著考慮活動 ${t(a)}。${useLast ? `已選的活動最晚在 ${last} 結束。` : '看看它有沒有和已經選的活動撞期。'}`,
          `Next, consider activity ${t(a)}. ${useLast ? `The latest finish time so far is ${last}.` : "Let's see whether it clashes with any activity already chosen."}`,
          `次は活動 ${t(a)} を考えます。${useLast ? `選んだ活動は遅くとも ${last} に終わります。` : 'すでに選んだ活動と重ならないか確かめます。'}`),
      });
      const clash = chosen.find((c) => !(acts[c].f <= a.s || a.f <= acts[c].s));
      if (clash == null) {
        const before = last;
        chosen.push(k);
        state[k] = 'sorted';
        if (useLast) last = Math.max(last, a.f);
        const reason = useLast
          ? (chosen.length === 1
            ? V.L(`${a.name} 從 ${a.s} 開始，目前還沒有任何活動，當然不會衝突`, `${a.name} starts at ${a.s} and nothing has been chosen yet, so of course there's no clash`, `${a.name} は ${a.s} に始まり、まだ活動は 1 つもないので、もちろん重なりません`)
            : V.L(`${a.name} 從 ${a.s} 開始，不早於 ${before}，不會和已選的活動衝突`, `${a.name} starts at ${a.s}, which is not before ${before}, so it doesn't clash with the chosen activities`, `${a.name} は ${a.s} に始まり、${before} より早くないので、選んだ活動とは重なりません`))
          : V.L(`${a.name} 和已經選的活動都沒有重疊`, `${a.name} doesn't overlap any of the chosen activities`, `${a.name} は選んだどの活動とも重なりません`);
        snap({
          line: 7,
          msg: V.L(
            `${reason}，選它！${useLast ? `最晚的結束時間更新成 ${last}。` : ''}目前一共選了 ${chosen.length} 個活動。`,
            `${reason}. We pick it! ${useLast ? `The latest finish time becomes ${last}. ` : ''}That makes ${chosen.length} ${acts1(chosen.length)} chosen so far.`,
            `${reason}。これを選びます！${useLast ? `最も遅い終了時刻は ${last} に更新されます。` : ''}これまでに選んだ活動は ${chosen.length} 個です。`),
        });
      } else {
        const c = acts[clash];
        state[k] = 'bad';
        snap({
          line: 10,
          msg: V.L(
            `${a.name} 的時間是 ${a.s} 到 ${a.f}，和已經選的 ${t(c)}重疊了。教室同一時間只能給一個活動，只好跳過 ${a.name}。`,
            `${a.name} runs from ${a.s} to ${a.f}, which overlaps ${t(c)}, already chosen. The room can only host one activity at a time, so we have to skip ${a.name}.`,
            `${a.name} の時間は ${a.s} から ${a.f} で、すでに選んだ ${t(c)} と重なっています。教室は同時に 1 つの活動にしか使えないので、${a.name} はスキップします。`),
        });
        state[k] = 'dim';
      }
    });

    const names = chosen.slice().sort((x, y) => acts[x].s - acts[y].s).map((k) => acts[k].name).join(V.L('、', ', ', '、'));
    const best = greedyPick(acts, 'finish').chosen.length;
    let msg;
    if (rule === 'finish') {
      msg = V.L(
        `完成了！一共選到 ${chosen.length} 個活動：${names}。這就是最多能辦的數量。下面的文章會用「交換」的想法，說明這個貪婪的選法為什麼一定不吃虧。`,
        `Done! We chose ${chosen.length} ${acts1(chosen.length)}: ${names}. That's the most that can fit. The article below uses the idea of "swapping" to explain why this greedy choice never loses anything.`,
        `完成です！選べた活動は ${chosen.length} 個：${names}。これが開ける最大の数です。下の解説では「入れ替え」の考え方を使って、この貪欲な選び方がなぜ決して損をしないのかを説明します。`);
    } else if (chosen.length < best) {
      msg = V.L(
        `這個規則只選到 ${chosen.length} 個活動（${names}），可是改用「最早結束」的規則可以選到 ${best} 個。看起來很合理的貪婪規則，不一定就是對的。`,
        `This rule chose only ${chosen.length} ${acts1(chosen.length)} (${names}), but the "earliest finish" rule can choose ${best}. A greedy rule that looks reasonable isn't necessarily correct.`,
        `このルールでは ${chosen.length} 個（${names}）しか選べませんでしたが、「終了がいちばん早い」ルールなら ${best} 個選べます。もっともらしく見える貪欲ルールが正しいとは限りません。`);
    } else {
      msg = V.L(
        `這次「${RULES[rule].label}」的規則也選到了 ${chosen.length} 個（${names}），和最多的數量一樣。不過這只是這組資料剛好運氣好，按下面的按鈕看看讓它失敗的例子。`,
        `This time the "${RULES[rule].label}" rule also chose ${chosen.length} (${names}), the same as the maximum. But that's only luck with this particular data. Press the buttons below to see an example where it fails.`,
        `今回は「${RULES[rule].label}」のルールでも ${chosen.length} 個（${names}）選べて、最大の数と同じでした。でも、これはこのデータでたまたま運が良かっただけです。下のボタンで、失敗する例を見てみましょう。`);
    }
    snap({ line: 11, msg });
    return F;
  }

  const FILL = {
    '': 'var(--c-bar, #c9d6ee)',
    compare: 'var(--c-compare, #ffc21a)',
    sorted: 'var(--c-sorted, #30c35a)',
    bad: 'var(--c-swap, #ff453a)',
    dim: 'var(--c-bar, #c9d6ee)',
  };

  /** 自己畫的時間軸：每個活動一列，橫槓從開始畫到結束。 */
  function timelineRenderer(stage) {
    const svg = V.svg('svg', { role: 'img', 'aria-label': V.L('活動的時間軸', 'Timeline of the activities', '活動のタイムライン') });
    svg.style.display = 'block';
    svg.style.width = '100%';
    svg.style.height = 'auto';
    stage.replaceChildren(svg);
    const text = (attrs, style, value, parent) => {
      const e = V.svg('text', { ...attrs, style }, parent);
      e.textContent = value;
      return e;
    };
    return (f) => {
      const W = 620, left = 34, right = 16, top = 34, rowH = 30;
      const rows = f.order.length, bottom = top + rows * rowH;
      svg.setAttribute('viewBox', `0 0 ${W} ${bottom + 28}`);
      svg.replaceChildren();
      const x = (v) => left + (v * (W - left - right)) / f.T;
      for (let v = 0; v <= f.T; v++) {
        V.svg('line', { x1: x(v), y1: top - 4, x2: x(v), y2: bottom, style: 'stroke: var(--line, rgba(60, 60, 90, 0.12)); stroke-width: 1' }, svg);
        if (f.T <= 12 || v % 2 === 0) text({ x: x(v), y: bottom + 18 }, 'font-size: 12px; fill: var(--muted, #6b6b73); text-anchor: middle', String(v), svg);
      }
      f.order.forEach((k, row) => {
        const a = f.acts[k], st = f.state[k] || '';
        const y = top + row * rowH + 4, h = rowH - 8;
        const g = V.svg('g', st === 'dim' ? { style: 'opacity: 0.35' } : {}, svg);
        text({ x: left - 10, y: y + h / 2 }, 'font-size: 13px; font-weight: 700; fill: var(--ink, #1d1d1f); text-anchor: end; dominant-baseline: central', a.name, g);
        V.svg('rect', {
          x: x(a.s), y, width: Math.max(3, x(a.f) - x(a.s)), height: h, rx: 7,
          style: `fill: ${FILL[st]}; stroke: ${st === 'compare' ? '#e0a400' : 'none'}; stroke-width: 2`,
        }, g);
        const light = st === 'sorted' || st === 'bad';
        text({ x: (x(a.s) + x(a.f)) / 2, y: y + h / 2 }, `font-size: 12px; font-weight: 600; fill: ${light ? '#fff' : 'var(--ink, #1d1d1f)'}; text-anchor: middle; dominant-baseline: central`, `${a.s}–${a.f}`, g);
      });
      if (f.last != null) {
        const lx = x(f.last);
        V.svg('line', { x1: lx, y1: top - 12, x2: lx, y2: bottom, style: 'stroke: var(--c-path, #5e5ce6); stroke-width: 2.5; stroke-dasharray: 5 4' }, svg);
        const anchor = lx < 90 ? 'start' : lx > W - 90 ? 'end' : 'middle';
        text({ x: lx, y: top - 18 }, `font-size: 12px; font-weight: 700; fill: var(--c-path, #5e5ce6); text-anchor: ${anchor}`, V.L(`已選活動最晚結束：${f.last}`, `Latest finish so far: ${f.last}`, `選んだ活動の最も遅い終了：${f.last}`), svg);
      }
    };
  }

  function randomActs() {
    const n = V.narrow() ? 7 : 9;
    const pairs = [];
    for (let k = 0; k < n; k++) {
      const s = V.rand(0, 11), len = V.rand(1, 5);
      pairs.push([s, Math.min(14, s + len)]);
    }
    return pairs;
  }

  function setupActivity(fig) {
    const player = V.mount(fig, timelineRenderer, [
      ['compare', V.L('正在考慮的活動', 'Activity being considered', '検討中の活動')],
      ['sorted', V.L('選進來的活動', 'Chosen activity', '選んだ活動')],
      ['bad', V.L('和已選的活動衝突', 'Clashes with a chosen activity', '選んだ活動と重なる')],
      ['dim', V.L('跳過的活動', 'Skipped activity', 'スキップした活動')],
    ]);
    let pairs = DEFAULT_ACTS;
    const ruleSel = selectBox(Object.keys(RULES).map((k) => [k, RULES[k].label + (k === 'finish' ? V.L('（正確的規則）', ' (the correct rule)', '（正しいルール）') : '')]), 'finish');
    const run = () => player.load(activityFrames(makeActs(pairs), ruleSel.value));
    ruleSel.addEventListener('change', run);
    player.extra.append(
      V.field(V.L('貪婪規則', 'Greedy rule', '貪欲ルール'), ruleSel),
      V.button(V.L('換一組隨機活動', 'New random activities', 'ランダムな活動に変える'), () => { pairs = randomActs(); run(); }),
      V.button(V.L('讓「最早開始」失敗的例子', 'Example where "Earliest start" fails', '「開始がいちばん早い」が失敗する例'), () => { pairs = START_FAILS; ruleSel.value = 'start'; run(); }),
      V.button(V.L('讓「最短優先」失敗的例子', 'Example where "Shortest first" fails', '「短いもの優先」が失敗する例'), () => { pairs = SHORT_FAILS; ruleSel.value = 'short'; run(); }),
      V.button(V.L('恢復預設活動', 'Restore default activities', '元の活動に戻す'), () => { pairs = DEFAULT_ACTS; run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 霍夫曼編碼                                                        */
  /* ------------------------------------------------------------------ */
  const MAX_SYMBOLS = 10;
  const show = (ch) => (ch === ' ' ? '␣' : ch);

  function huffmanFrames(text) {
    const chars = Array.from(text);
    const F = [];
    const counts = new Map();
    chars.forEach((ch, k) => {
      if (!counts.has(ch)) counts.set(ch, { sym: ch, w: 0, first: k });
      counts.get(ch).w++;
    });
    let syms = [...counts.values()];
    if (!syms.length) {
      return [{ forest: [], grid: [], rowLabels: [], colLabels: [], line: 0, msg: V.L('輸入框是空的。打一句話進去（中文、英文、符號都可以），再看看它會被編成什麼樣的 0 和 1。', 'The box is empty. Type a sentence in (any language or symbols are fine), and see what 0s and 1s it turns into.', '入力欄が空です。文を入力して（日本語でも英語でも記号でも大丈夫です）、どんな 0 と 1 に符号化されるか見てみましょう。') }];
    }
    let note = '';
    if (syms.length > MAX_SYMBOLS) {
      syms.sort((a, b) => b.w - a.w || a.first - b.first);
      note = V.L(`這句話有 ${syms.length} 種不同的字元，畫面放不下，我們先只用出現最多次的 ${MAX_SYMBOLS} 種。`, `This sentence has ${syms.length} different characters, which won't fit on screen, so we'll use only the ${MAX_SYMBOLS} most frequent ones. `, `この文には ${syms.length} 種類の文字があり、画面に収まらないので、出現回数の多い ${MAX_SYMBOLS} 種類だけを使います。`);
      syms = syms.slice(0, MAX_SYMBOLS);
    }
    // 次數少的排前面；一樣多的話，先出現的排前面。這個順序也是優先佇列裡的先後。
    syms.sort((a, b) => a.w - b.w || a.first - b.first);
    const table = syms.slice().sort((a, b) => b.w - a.w || a.first - b.first);   // 編碼表：常用的放上面
    const code = new Map(syms.map((s) => [s.sym, '']));
    let nextId = 0;
    let forest = syms.map((s) => ({ id: nextId++, w: s.w, sym: s.sym, kids: null }));
    const order = (a, b) => a.w - b.w || a.id - b.id;
    const leavesOf = (nd) => (nd.kids ? [...leavesOf(nd.kids[0]), ...leavesOf(nd.kids[1])] : [nd.sym]);
    const desc = (nd) => (nd.kids
      ? V.L(`裝著${leavesOf(nd).map((c) => `「${show(c)}」`).join('')}的那棵樹`, `the tree holding ${leavesOf(nd).map((c) => `"${show(c)}"`).join(', ')}`, `${leavesOf(nd).map((c) => `「${show(c)}」`).join('')}を含む木`)
      : V.L(`「${show(nd.sym)}」`, `"${show(nd.sym)}"`, `「${show(nd.sym)}」`));
    let cost = 0;

    const view = (nd, cls, edge) => ({
      label: nd.kids ? String(nd.w) : show(nd.sym),
      sub: nd.kids ? '' : (cls && cls.final ? code.get(nd.sym) || '0' : V.L(`${nd.w} 次`, `${nd.w}×`, `${nd.w} 回`)),
      cls: (cls && cls[nd.id]) || (nd.kids ? '' : (cls && cls.final ? 'sorted' : 'visited')),
      edgeLabel: edge,
      children: nd.kids ? [view(nd.kids[0], cls, '0'), view(nd.kids[1], cls, '1')] : [],
    });
    const rowLabels = [...table.map((s) => show(s.sym)), V.L('合計', 'Total', '合計')];
    const colLabels = [V.L('次數', 'Count', '回数'), V.L('編碼', 'Code', '符号'), V.L('次數 × 長度', 'Count × length', '回数 × 長さ')];
    const grid = () => {
      const rows = table.map((s) => {
        const c = code.get(s.sym);
        return [s.w, c || null, c ? s.w * c.length : null];
      });
      rows.push([syms.reduce((t, s) => t + s.w, 0), null, cost]);
      return rows;
    };
    const snap = (o, cls) => F.push({ forest: forest.map((nd) => view(nd, cls, null)), grid: grid(), rowLabels, colLabels, ...o });
    const rowOf = (sym) => table.findIndex((s) => s.sym === sym);

    const listing = V.L(
      table.map((s) => `「${show(s.sym)}」${s.w} 次`).join('、'),
      table.map((s) => `"${show(s.sym)}" ${s.w} ${s.w === 1 ? 'time' : 'times'}`).join(', '),
      table.map((s) => `「${show(s.sym)}」${s.w} 回`).join('、'));
    snap({
      line: 8,
      msg: V.L(
        `${note}先數一數每個字元出現幾次：${listing}。每個字元先自己當成一棵只有一個節點的小樹，依照次數由少到多排好，就像放進一個優先佇列。`,
        `${note}First, count how often each character appears: ${listing}. Each character starts out as its own one-node tree, and they're lined up from smallest count to largest, just like putting them into a priority queue.`,
        `${note}まず、各文字が何回出てくるかを数えます：${listing}。各文字をそれぞれノード 1 つだけの小さな木とし、回数の少ない順に並べます。優先度付きキューに入れるのと同じです。`),
    });

    if (forest.length === 1) {
      code.set(forest[0].sym, '0');
      cost = forest[0].w;
      snap({ line: 5, states: { '0,1': 'changed', '1,2': 'changed' }, msg: V.L(`只有「${show(forest[0].sym)}」一種字元，不需要合併。習慣上直接給它一個位元的編碼 0，整句話一共需要 ${cost} 個位元。`, `There's only one kind of character, "${show(forest[0].sym)}", so no merging is needed. By convention it simply gets the one-bit code 0, and the whole sentence takes ${cost} bits.`, `文字は「${show(forest[0].sym)}」の 1 種類だけなので、まとめる必要はありません。慣例として 1 ビットの符号 0 を割り当てると、文全体で ${cost} ビットになります。`) }, { final: true });
      return F;
    }

    while (forest.length > 1) {
      forest.sort(order);
      const [a, b] = forest;
      snap({
        line: 11,
        rowStates: Object.fromEntries([...leavesOf(a), ...leavesOf(b)].map((c) => [rowOf(c), 'compare'])),
        msg: V.L(`佇列裡次數最少的兩棵樹是${desc(a)}（${a.w} 次）和${desc(b)}（${b.w} 次），把它們拿出來。`, `The two trees with the smallest counts in the queue are ${desc(a)} (count ${a.w}) and ${desc(b)} (count ${b.w}). Take them out.`, `キューの中で回数が最も少ない 2 本の木は、${desc(a)}（${a.w} 回）と${desc(b)}（${b.w} 回）です。これらを取り出します。`),
      }, { [a.id]: 'compare', [b.id]: 'compare' });
      const z = { id: nextId++, w: a.w + b.w, sym: null, kids: [a, b] };
      leavesOf(a).forEach((c) => code.set(c, '0' + code.get(c)));
      leavesOf(b).forEach((c) => code.set(c, '1' + code.get(c)));
      cost += z.w;
      forest = [z, ...forest.slice(2)];
      const touched = {};
      [...leavesOf(a), ...leavesOf(b)].forEach((c) => { touched[`${rowOf(c)},1`] = 'changed'; touched[`${rowOf(c)},2`] = 'changed'; });
      touched[`${table.length},2`] = 'changed';
      snap({
        line: 14,
        states: touched,
        msg: V.L(
          `把它們接在一個新節點底下：左邊的邊標 0、右邊的邊標 1，新節點的次數是 ${a.w} + ${b.w} = ${z.w}。被合併的每個字元，編碼前面都多了一個位元，所以總位元數增加了 ${z.w}，現在是 ${cost}。佇列裡還剩 ${forest.length} 棵樹。`,
          `Hang them under a new node: the left edge is labeled 0 and the right edge 1, and the new node's count is ${a.w} + ${b.w} = ${z.w}. Every merged character gains one more bit at the front of its code, so the total number of bits grows by ${z.w} and is now ${cost}. ${forest.length === 1 ? '1 tree is' : `${forest.length} trees are`} left in the queue.`,
          `これらを新しいノードの下につなぎます。左の辺に 0、右の辺に 1 を付け、新しいノードの回数は ${a.w} + ${b.w} = ${z.w} です。まとめられたどの文字も符号の先頭に 1 ビット増えるので、合計ビット数は ${z.w} 増えて ${cost} になりました。キューには木が ${forest.length} 本残っています。`),
      }, { [z.id]: 'key' });
    }

    const k = syms.length;
    const fixedBits = Math.ceil(Math.log2(k));
    const total = syms.reduce((t, s) => t + s.w, 0);
    const codes = V.L(
      table.map((s) => `「${show(s.sym)}」= ${code.get(s.sym)}`).join('、'),
      table.map((s) => `"${show(s.sym)}" = ${code.get(s.sym)}`).join(', '),
      table.map((s) => `「${show(s.sym)}」= ${code.get(s.sym)}`).join('、'));
    snap({
      line: 23,
      states: { [`${table.length},2`]: 'found' },
      msg: V.L(
        `只剩一棵樹，霍夫曼樹完成了！從樹根走到每個字元，沿路經過的 0 和 1 就是它的編碼：${codes}。整句話一共需要 ${cost} 個位元；如果每個字元都用固定的 ${fixedBits} 個位元，需要 ${fixedBits} × ${total} = ${fixedBits * total} 個位元。`,
        `Only one tree is left, so the Huffman tree is complete! Walking from the root to each character, the 0s and 1s along the way are its code: ${codes}. The whole sentence takes ${cost} bits; with a fixed ${fixedBits}-bit code for every character, it would take ${fixedBits} × ${total} = ${fixedBits * total} bits.`,
        `木が 1 本だけになり、ハフマン木の完成です！根から各文字まで歩いたときに通る 0 と 1 が、その文字の符号です：${codes}。文全体では ${cost} ビットです。どの文字にも固定の ${fixedBits} ビットを使うと、${fixedBits} × ${total} = ${fixedBits * total} ビット必要です。`),
    }, { final: true });
    return F;
  }

  /** 「一步一步慢慢來」那個按鈕的句子：中文版和英文版都用中文，日文版換成日文的例子。 */
  const slowPhrase = () => V.L('一步一步慢慢來', '一步一步慢慢來', '一歩一歩ゆっくりと');

  function setupHuffman(fig) {
    const top = fig.querySelector('.viz-stage');
    top.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['visited', V.L('還沒合併的字元', 'Character not merged yet', 'まだまとめていない文字')],
      ['compare', V.L('次數最少的兩棵樹', 'The two trees with the smallest counts', '回数が最も少ない 2 本の木')],
      ['key', V.L('剛合併出來的新節點', 'New node just made by merging', 'いままとめてできたノード')],
      ['changed', V.L('編碼剛多了一個位元', 'Code just gained a bit', '符号が 1 ビット増えた')],
      ['sorted', V.L('完成的編碼', 'Finished code', '完成した符号')],
    ]);
    const bottom = V.el('div', 'viz-stage');
    bottom.setAttribute('aria-hidden', 'true');
    top.after(bottom);
    const drawTree = V.tree(top, { gapX: 44, gapY: 64, label: V.L('霍夫曼樹', 'Huffman tree', 'ハフマン木'), empty: V.L('（還沒有輸入任何字）', '(nothing typed yet)', '（まだ何も入力されていません）') });
    const drawTable = V.matrix(bottom, { corner: V.L('字元', 'Character', '文字') });
    const player = new V.Player(fig, (f) => { drawTree(f); drawTable(f); });

    const box = V.el('input');
    box.type = 'text';
    box.maxLength = 40;
    box.spellcheck = false;
    box.setAttribute('autocomplete', 'off');
    box.value = 'she sells sea shells';
    const run = () => player.load(huffmanFrames(box.value));
    box.addEventListener('change', run);
    const set = (s) => { box.value = s; run(); };
    player.extra.append(
      V.field(V.L('一句話', 'A sentence', '文'), box),
      V.button(V.L('一步一步慢慢來', 'Chinese text works too', '日本語でもできます'), () => set(slowPhrase())),
      V.button('abracadabra', () => set('abracadabra')),
      V.button(V.L('每個字一樣多', 'Every letter equally often', 'どの文字も同じ回数'), () => set('abcdefgh')),
      V.button(V.L('很不平均的情況', 'Very uneven counts', 'とても偏った場合'), () => set('a'.repeat(16) + 'b'.repeat(8) + 'cccc' + 'dd' + 'e')),
      V.button(V.L('回到預設句子', 'Back to the default sentence', '元の文に戻す'), () => set('she sells sea shells')),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch15-activity', setupActivity, () => [
    activityFrames(makeActs(DEFAULT_ACTS), 'finish'), activityFrames(makeActs(DEFAULT_ACTS), 'start'),
    activityFrames(makeActs(START_FAILS), 'start'), activityFrames(makeActs(SHORT_FAILS), 'short'),
    activityFrames(makeActs([[2, 3]]), 'finish'),
  ]);
  // 中文句子那一組的說明裡一定會出現中文（是讀者輸入的資料），英文版的離線檢查就略過它；日文版跑的是日文的例子。
  V.register('ch15-huffman', setupHuffman, () => [
    huffmanFrames('she sells sea shells'), ...(V.lang === 'en' ? [] : [huffmanFrames(slowPhrase())]), huffmanFrames('aaaa'), huffmanFrames(''),
    huffmanFrames('the quick brown fox jumps over the lazy dog'),
  ]);
})();
