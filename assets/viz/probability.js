/*
 * 第 5 章：機率分析與隨機演算法
 *   ch05-hiring        搬家問題（雇用問題）：一間一間看房子，遇到更好的就搬，數一數搬了幾次
 *   ch05-fisher-yates  Fisher–Yates 洗牌，一步一步看
 *   ch05-shuffle-bias  天真的洗法 vs Fisher–Yates：每一種排列出現的機率
 *   ch05-birthday      生日問題模擬器
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ---------------- 共用的小工具 ---------------- */
  const css = (name, fallback) => `var(--${name}, ${fallback})`;
  const SUB = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };
  const sub = (k) => String(k).split('').map((c) => SUB[c] || c).join('');
  const pct = (x, d = 1) => `${(x * 100).toFixed(d)}%`;
  const seeded = (seed) => () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const randInt = (rnd, lo, hi) => lo + Math.floor(rnd() * (hi - lo + 1));
  const shuffleWith = (a, rnd) => {
    for (let i = a.length - 1; i > 0; i--) { const j = randInt(rnd, 0, i); const t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  };
  const harmonic = (n) => { let h = 0; for (let k = 1; k <= n; k++) h += 1 / k; return h; };
  const fact = (n) => (n <= 1 ? 1 : n * fact(n - 1));
  const sum = (a) => a.reduce((s, x) => s + x, 0);

  /** 在 SVG 裡寫字。 */
  const label = (svg, x, y, s, o = {}) => {
    const t = V.svg('text', { x, y, 'font-size': o.size || 12, 'text-anchor': o.anchor || 'middle', 'dominant-baseline': 'middle' }, svg);
    t.setAttribute('style', `fill: ${o.color || 'currentColor'}; font-weight: ${o.bold ? 600 : 400}`);
    t.textContent = s;
    return t;
  };
  const rect = (svg, x, y, w, h, fill, extra = '') => {
    const r = V.svg('rect', { x, y, width: Math.max(0, w), height: Math.max(0, h), rx: Math.min(3, w / 3) }, svg);
    r.setAttribute('style', `fill: ${fill}; ${extra}`);
    return r;
  };
  const newSvg = (stage, aria) => {
    const svg = V.svg('svg', { role: 'img', 'aria-label': aria });
    svg.style.display = 'block';
    svg.style.width = '100%';
    svg.style.height = 'auto';
    stage.append(svg);
    return svg;
  };
  const controlsRow = (fig) => {
    const row = V.el('div', 'viz-extra');
    const msg = fig.querySelector('.viz-msg');
    (msg || fig.querySelector('.viz-stage')).after(row);
    return row;
  };
  const msgOf = (fig) => {
    let m = fig.querySelector('.viz-msg');
    if (!m) {
      m = V.el('p', 'viz-msg');
      m.setAttribute('aria-live', 'polite');
      fig.querySelector('.viz-stage').after(m);
    }
    return m;
  };

  /** 簡單的直條圖：values 是數字陣列，labels 是底下的文字。 */
  function histogram(svg, values, labels, o = {}) {
    const W = o.width || 640, H = o.height || 170, padB = 26, padT = 18;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.replaceChildren();
    const max = Math.max(...values, o.ref || 0, 1e-12);
    const n = values.length, gw = W / n, bw = Math.min(46, gw * 0.7);
    values.forEach((v, k) => {
      const h = ((H - padB - padT) * v) / max;
      const x = k * gw + (gw - bw) / 2;
      rect(svg, x, H - padB - h, bw, h, (o.colorOf && o.colorOf(k)) || css('c-key', '#0a84ff'));
      if (o.top) label(svg, x + bw / 2, H - padB - h - 8, o.top(k), { size: 10.5 });
      label(svg, k * gw + gw / 2, H - padB + 13, labels[k], { size: 11, color: css('muted', '#666') });
    });
    if (o.ref != null) {
      const y = H - padB - ((H - padB - padT) * o.ref) / max;
      const ln = V.svg('line', { x1: 0, y1: y, x2: W, y2: y }, svg);
      ln.setAttribute('style', `stroke: ${css('ink', '#222')}; stroke-width: 1.2; stroke-dasharray: 5 4; opacity: 0.7`);
      if (o.refLabel) label(svg, W - 4, y - 9, o.refLabel, { size: 11, anchor: 'end' });
    }
  }

  /* ================================================================== */
  /* 1. 搬家問題                                                         */
  /* ================================================================== */
  function movingFrames(scores) {
    const n = scores.length, F = [];
    let best = -Infinity, home = -1, moves = 0;
    const movedAt = [];
    const view = (i) => scores.map((s, k) => (k <= i ? s : '?'));
    const states = (i, cur) => {
      const st = {};
      for (let k = i + 1; k < n; k++) st[k] = 'dim';
      movedAt.forEach((k) => { st[k] = 'visited'; });
      if (home >= 0) st[home] = 'found';
      if (cur != null && cur !== home) st[cur] = 'compare';
      return st;
    };
    const marks = () => { const m = {}; movedAt.forEach((k, t) => { m[k] = `搬 ${t + 1}`; }); return m; };
    F.push({
      cells: view(-1), states: states(-1), line: 2,
      msg: `接下來 ${n} 個週末，你每個週末會去看一間房子，看完當場決定要不要搬。格子裡的問號，會在看到房子之後變成你心裡的分數（越高越喜歡）。規則很單純：只要比現在住的好，就搬過去。`,
    });
    scores.forEach((s, i) => {
      let msg, line;
      if (s > best) {
        const prev = best;
        moves++;
        best = s;
        home = i;
        movedAt.push(i);
        line = 6;
        msg = i === 0
          ? `第 1 個週末看到 ${s} 分的房子。你現在還沒有地方住，所以先搬進來，這是第 1 次搬家。`
          : `第 ${i + 1} 個週末看到 ${s} 分的房子，比現在住的 ${prev} 分好，所以搬過去！這是第 ${moves} 次搬家。它是前 ${i + 1} 間裡最好的一間；如果順序是隨機的，這件事發生的機率剛好是 1/${i + 1}。`;
      } else {
        line = 5;
        msg = `第 ${i + 1} 個週末看到 ${s} 分的房子，沒有比現在住的 ${best} 分好，所以不用搬，繼續住著。`;
      }
      F.push({ cells: view(i), states: states(i, i), marks: marks(), line, msg });
    });
    const H = harmonic(n);
    F.push({
      cells: view(n - 1), states: states(n - 1), marks: marks(), line: 8,
      msg: `${n} 個週末看完了，一共搬了 ${moves} 次家。每次搬家，都是因為遇到了「到目前為止最好」的房子。如果房子出現的順序完全隨機，平均要搬 1 + 1/2 + … + 1/${n} = H${sub(n)} ≈ ${H.toFixed(2)} 次；最不走運的順序（一間比一間好）則要搬 ${n} 次。`,
    });
    return F;
  }

  function randomScores(n, rnd = Math.random) {
    const pool = V.span(30, 99);
    shuffleWith(pool, rnd);
    return pool.slice(0, n);
  }

  function simulateMoves(n, trials, rnd) {
    const counts = new Array(n + 1).fill(0);
    const p = V.span(1, n);
    for (let t = 0; t < trials; t++) {
      shuffleWith(p, rnd);
      let best = 0, moves = 0;
      for (let k = 0; k < n; k++) if (p[k] > best) { best = p[k]; moves++; }
      counts[moves]++;
    }
    return counts;
  }

  function simText(counts, n) {
    const trials = sum(counts);
    const avg = counts.reduce((s, c, k) => s + c * k, 0) / trials;
    let mode = 1;
    counts.forEach((c, k) => { if (c > counts[mode]) mode = k; });
    return `模擬了 ${trials} 種隨機的看房順序（每次 ${n} 間）。平均搬了 ${avg.toFixed(2)} 次，理論值 H${sub(n)} ≈ ${harmonic(n).toFixed(2)}，非常接近。最常見的是搬 ${mode} 次（${pct(counts[mode] / trials)}）；搬滿 ${n} 次的${counts[n] ? `只有 ${counts[n]} 次` : '一次也沒有出現'}，因為那需要 ${n} 間房子剛好一間比一間好，機率只有 ${n}! 分之 1。`;
  }

  function setupHiring(fig) {
    const player = V.mount(fig, (stage) => V.cells(stage), [['compare', '這週末看的房子'], ['found', '現在住的房子'], ['visited', '以前住過的房子'], ['dim', '還沒看到的房子']]);
    const n = V.narrow() ? 8 : 10;
    const run = (scores) => player.load(movingFrames(scores));
    const out = V.el('div');
    out.style.width = '100%';
    const simSvg = newSvg(out, '模擬結果：搬家次數的分布');
    const simMsg = V.el('p', null, '');
    simMsg.style.margin = '0.4rem 0 0';
    simMsg.style.fontSize = '0.9rem';
    out.append(simMsg);
    out.hidden = true;
    const simulate = () => {
      const counts = simulateMoves(n, 2000, Math.random);
      const shown = counts.slice(1);
      histogram(simSvg, shown, shown.map((_, k) => `${k + 1} 次`), { top: (k) => String(shown[k]), height: 160 });
      simMsg.textContent = simText(counts, n);
      out.hidden = false;
    };
    player.extra.append(
      V.button('換一組隨機順序', () => run(randomScores(n))),
      V.button('最不走運：一間比一間好', () => run(randomScores(n).sort((x, y) => x - y))),
      V.button('最幸運：第一間就最好', () => { const s = randomScores(n); const m = s.indexOf(Math.max(...s)); [s[0], s[m]] = [s[m], s[0]]; run(s); }),
      V.button('模擬 2000 種隨機順序', simulate),
      out,
    );
    run(randomScores(n));
  }

  V.register('ch05-hiring', setupHiring, () => [
    movingFrames([52, 71, 64, 88, 40, 93, 77, 60]),
    movingFrames([30, 40, 50, 60]),
    movingFrames([99, 10, 20]),
    movingFrames(randomScores(10, seeded(5))),
    [{ msg: simText(simulateMoves(10, 500, seeded(7)), 10) }],
  ]);

  /* ================================================================== */
  /* 2. Fisher–Yates 洗牌                                                */
  /* ================================================================== */
  function fyFrames(items, picks) {
    const a = items.slice(), n = a.length, F = [];
    const settled = (from) => { const st = {}; for (let k = from; k < n; k++) st[k] = 'sorted'; return st; };
    F.push({ cells: a.slice(), line: 2, msg: `桌上有 ${n} 張牌，順序是 ${a.join(' ')}。Fisher–Yates 洗牌法會從最右邊的位置開始，一次決定一個位置要放哪一張牌；決定好的位置會變成綠色，之後再也不會動。` });
    for (let i = n - 1, t = 0; i >= 1; i--, t++) {
      const j = picks[t];
      const st = settled(i + 1);
      st[i] = 'key';
      if (j !== i) st[j] = 'compare';
      const mk = j === i ? { [i]: 'i = j' } : { [i]: 'i', [j]: 'j' };
      F.push({ cells: a.slice(), states: st, marks: mk, line: 3, msg: `現在要決定位置 ${i}。從還沒定下來的位置 0～${i}（一共 ${i + 1} 個）裡公平地抽一個，每個被抽到的機會都是 1/${i + 1}。這次抽到了 ${j}。` });
      let msg;
      if (j === i) {
        msg = `抽到的剛好是位置 ${i} 自己，所以 ${a[i]} 留在原地，位置 ${i} 就這樣定下來了。「抽到自己」這個選項很重要：少了它，原本站在這裡的牌就永遠沒有機會留下來。`;
      } else {
        const x = a[j], y = a[i];
        a[i] = x;
        a[j] = y;
        msg = `把位置 ${j} 的 ${x} 和位置 ${i} 的 ${y} 交換。位置 ${i} 從此定下來，放的是 ${x}；${y} 換到了位置 ${j}，之後還有機會再被抽中。`;
      }
      const st2 = settled(i);
      if (j !== i) st2[j] = 'swap';
      F.push({ cells: a.slice(), states: st2, line: 4, msg });
    }
    F.push({
      cells: a.slice(), states: settled(0), line: 5,
      msg: `洗好了！最後的順序是 ${a.join(' ')}。一共抽了 ${n - 1} 次籤，所有可能的抽法有 ${n > 2 ? `${V.span(2, n).reverse().join('×')} = ` : ''}${fact(n)} 種，剛好和 ${n} 張牌的排列數 ${n}! 一樣多；而且不同的抽法一定洗出不同的順序，所以每一種順序出現的機會都是 1/${fact(n)}。`,
    });
    return F;
  }

  const randomPicks = (n, rnd = Math.random) => { const p = []; for (let i = n - 1; i >= 1; i--) p.push(randInt(rnd, 0, i)); return p; };
  const LETTERS = 'ABCDEFGHIJ'.split('');

  function setupFisherYates(fig) {
    const player = V.mount(fig, (stage) => V.cells(stage), [['key', '正在決定的位置 i'], ['compare', '抽中的位置 j'], ['swap', '剛剛換過去的牌'], ['sorted', '已經定下來的位置']]);
    const n = V.narrow() ? 6 : 8;
    const items = LETTERS.slice(0, n);
    const run = () => player.load(fyFrames(items, randomPicks(n)));
    player.extra.append(V.button('再洗一次', run));
    run();
  }

  V.register('ch05-fisher-yates', setupFisherYates, () => [
    fyFrames(LETTERS.slice(0, 8), [3, 6, 5, 0, 3, 1, 0]),
    fyFrames(LETTERS.slice(0, 3), [2, 1]),
    fyFrames(LETTERS.slice(0, 2), [0]),
    fyFrames(LETTERS.slice(0, 6), randomPicks(6, seeded(384))),
  ]);

  /* ================================================================== */
  /* 3. 天真的洗法為什麼不公平                                           */
  /* ================================================================== */
  function permutations(items) {
    if (items.length <= 1) return [items.slice()];
    const out = [];
    items.forEach((x, k) => {
      const rest = items.slice(0, k).concat(items.slice(k + 1));
      permutations(rest).forEach((p) => out.push([x].concat(p)));
    });
    return out;
  }

  /** 把所有可能的抽法都列出來，數每一種排列出現幾次。 */
  function exactCounts(n, method) {
    const items = LETTERS.slice(0, n);
    const perms = permutations(items).map((p) => p.join(''));
    const counts = {};
    perms.forEach((p) => { counts[p] = 0; });
    const rec = (a, step) => {
      if (method === 'naive') {
        if (step === n) { counts[a.join('')]++; return; }
        for (let j = 0; j < n; j++) { const b = a.slice(); const t = b[step]; b[step] = b[j]; b[j] = t; rec(b, step + 1); }
      } else {
        const i = n - 1 - step;
        if (i < 1) { counts[a.join('')]++; return; }
        for (let j = 0; j <= i; j++) { const b = a.slice(); const t = b[i]; b[i] = b[j]; b[j] = t; rec(b, step + 1); }
      }
    };
    rec(items.slice(), 0);
    return { perms, counts: perms.map((p) => counts[p]), total: method === 'naive' ? n ** n : fact(n) };
  }

  function simulateShuffles(n, method, trials, rnd) {
    const items = LETTERS.slice(0, n);
    const perms = permutations(items).map((p) => p.join(''));
    const idx = {};
    perms.forEach((p, k) => { idx[p] = k; });
    const counts = new Array(perms.length).fill(0);
    for (let t = 0; t < trials; t++) {
      const a = items.slice();
      if (method === 'naive') {
        for (let i = 0; i < n; i++) { const j = randInt(rnd, 0, n - 1); const x = a[i]; a[i] = a[j]; a[j] = x; }
      } else shuffleWith(a, rnd);
      counts[idx[a.join('')]]++;
    }
    return { perms, counts, total: trials };
  }

  function biasText(naive, fy, simulated) {
    const n = naive.perms[0].length, m = naive.perms.length;
    const mx = Math.max(...naive.counts), mn = Math.min(...naive.counts);
    const most = naive.perms.filter((_, k) => naive.counts[k] === mx);
    const least = naive.perms.filter((_, k) => naive.counts[k] === mn);
    const list = (ps) => (ps.length <= 3 ? ps.join('、') : `${ps.slice(0, 3).join('、')} 等 ${ps.length} 種`);
    if (!simulated) {
      return `天真的洗法讓每個位置都和「任何一個位置」交換，一共有 ${n}^${n} = ${naive.total} 種同樣可能的抽法，卻只有 ${n}! = ${m} 種排列。${naive.total} 不能被 ${m} 整除，所以不可能平均分配：${list(most)}${most.length > 1 ? ' 各' : ' '}佔 ${mx}/${naive.total} ≈ ${pct(mx / naive.total)}，${list(least)}${least.length > 1 ? ' 各' : ' '}只有 ${mn}/${naive.total} ≈ ${pct(mn / naive.total)}。Fisher–Yates 的 ${fy.total} 種抽法剛好一對一對應 ${m} 種排列，每一種都是 1/${m} ≈ ${pct(1 / m)}。`;
    }
    const fyMax = Math.max(...fy.counts), fyMin = Math.min(...fy.counts);
    return `兩種方法各實際洗了 ${naive.total} 次。天真的洗法裡，最常出現的 ${list(most)} 出現了 ${mx} 次（${pct(mx / naive.total)}），最少的 ${list(least)} 只有 ${mn} 次（${pct(mn / naive.total)}）；Fisher–Yates 的每一種排列都落在 ${fyMin}～${fyMax} 次之間，理想值是 ${Math.round(fy.total / m)} 次，差距只是隨機的小波動。`;
  }

  function setupShuffleBias(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const svg = newSvg(stage, '兩種洗牌方法下，每一種排列出現的機率');
    V.legend(fig, [['swap', '天真的洗法（和任何位置交換）'], ['sorted', 'Fisher–Yates（只和還沒定下來的位置交換）']]);
    const msg = msgOf(fig);
    const row = controlsRow(fig);
    const sel = V.el('select');
    [[3, '3 張牌'], [4, '4 張牌']].forEach(([v, t]) => { const o = V.el('option', null, t); o.value = String(v); sel.append(o); });
    let mode = 'exact';
    const draw = () => {
      const n = +sel.value;
      const A = mode === 'exact' ? exactCounts(n, 'naive') : simulateShuffles(n, 'naive', 30000, Math.random);
      const B = mode === 'exact' ? exactCounts(n, 'fy') : simulateShuffles(n, 'fy', 30000, Math.random);
      const m = A.perms.length, W = V.narrow() ? 420 : 660, H = 210, padB = 30, padT = 14;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      const pa = A.counts.map((c) => c / A.total), pb = B.counts.map((c) => c / B.total);
      const max = Math.max(...pa, ...pb) * 1.12;
      const gw = W / m, bw = Math.max(3, Math.min(20, gw * 0.36));
      const yOf = (p) => H - padB - ((H - padB - padT) * p) / max;
      for (let k = 0; k < m; k++) {
        const x0 = k * gw + gw / 2;
        rect(svg, x0 - bw - 1, yOf(pa[k]), bw, H - padB - yOf(pa[k]), css('c-swap', '#ff453a'));
        rect(svg, x0 + 1, yOf(pb[k]), bw, H - padB - yOf(pb[k]), css('c-sorted', '#30c35a'));
        label(svg, x0, H - padB + 14, A.perms[k], { size: m > 6 ? 8.5 : 12, color: css('muted', '#666') });
      }
      const y = yOf(1 / m);
      const ln = V.svg('line', { x1: 0, y1: y, x2: W, y2: y }, svg);
      ln.setAttribute('style', `stroke: ${css('ink', '#222')}; stroke-width: 1.2; stroke-dasharray: 5 4; opacity: 0.7`);
      label(svg, W - 4, y - 9, `公平的話，每種都是 1/${m}`, { size: 11, anchor: 'end' });
      msg.textContent = biasText(A, B, mode !== 'exact');
    };
    sel.addEventListener('change', draw);
    row.append(
      V.field('牌的數量', sel),
      V.button('看理論上的機率', () => { mode = 'exact'; draw(); }),
      V.button('實際各洗 30000 次', () => { mode = 'sim'; draw(); }),
    );
    draw();
  }

  V.register('ch05-shuffle-bias', setupShuffleBias, () => {
    const r = seeded(3);
    return [[
      { msg: biasText(exactCounts(3, 'naive'), exactCounts(3, 'fy'), false) },
      { msg: biasText(exactCounts(4, 'naive'), exactCounts(4, 'fy'), false) },
      { msg: biasText(simulateShuffles(3, 'naive', 3000, r), simulateShuffles(3, 'fy', 3000, r), true) },
    ]];
  });

  /* ================================================================== */
  /* 4. 生日問題                                                         */
  /* ================================================================== */
  const MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  const DAY_OF = []; // 0～364 → [月, 日]
  MONTH_DAYS.forEach((d, m) => { for (let k = 1; k <= d; k++) DAY_OF.push([m + 1, k]); });

  function birthdayProb(k, days = 365) {
    let q = 1;
    for (let i = 0; i < k; i++) q *= (days - i) / days;
    return 1 - q;
  }
  const probText = (p) => (p > 0.999 ? '超過 99.9%' : pct(p));
  const randomRoom = (k, rnd) => { const r = []; for (let i = 0; i < k; i++) r.push(randInt(rnd, 0, 364)); return r; };

  function roomText(k, room) {
    const P = birthdayProb(k);
    const cnt = {};
    room.forEach((d) => { cnt[d] = (cnt[d] || 0) + 1; });
    const shared = Object.keys(cnt).filter((d) => cnt[d] >= 2).map(Number).sort((x, y) => cnt[y] - cnt[x] || x - y);
    const pairs = k * (k - 1) / 2;
    let roomPart;
    if (!shared.length) roomPart = '這次抽到的房間裡，大家的生日剛好都不一樣。';
    else {
      const [m, d] = DAY_OF[shared[0]];
      roomPart = `這次抽到的房間裡，有 ${shared.length} 個日子不只一個人過生日，例如 ${m} 月 ${d} 日有 ${cnt[shared[0]]} 個人。`;
    }
    const e = pairs / 365;
    return `房間裡有 ${k} 個人時，至少兩個人同一天生日的機率是 ${probText(P)}。${roomPart}換個角度想：${k} 個人可以湊成 ${pairs} 對，每一對撞生日的機率是 1/365，所以平均會有 ${e.toFixed(e < 0.1 ? 3 : 2)} 對撞在一起。人數變成兩倍，配對數大約變成四倍，這就是機率爬得這麼快的原因。`;
  }

  function setupBirthday(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const curve = newSvg(stage, '人數與「至少兩人同一天生日」機率的關係');
    const cal = newSvg(stage, '一年 365 天的月曆，標出房間裡每個人的生日');
    cal.style.marginTop = '0.8rem';
    V.legend(fig, [['key', '有一個人在這天生日'], ['swap', '兩個人以上同一天生日'], ['compare', '目前的人數']]);
    const msg = msgOf(fig);
    const row = controlsRow(fig);
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '2';
    slider.max = '80';
    slider.value = '23';
    slider.style.width = '11rem';
    slider.setAttribute('aria-label', '房間裡的人數');
    const out = V.el('output', null, '');
    const simOut = V.el('p', null, '');
    simOut.style.margin = '0';
    simOut.style.width = '100%';
    simOut.style.fontSize = '0.9rem';
    let room = [];

    // 月曆的格子只建立一次
    const CW = 15, LW = 34, W = LW + 31 * CW + 4, H = 12 * CW + 4;
    cal.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const boxes = [];
    MONTH_DAYS.forEach((d, m) => {
      label(cal, LW - 6, m * CW + CW / 2 + 1, `${m + 1} 月`, { size: 9.5, anchor: 'end', color: css('muted', '#666') });
      for (let k = 0; k < d; k++) boxes.push(rect(cal, LW + k * CW + 1, m * CW + 1, CW - 2, CW - 2, css('cell', '#eef')));
    });

    const drawCurve = (k) => {
      const Wc = 660, Hc = 190, L = 40, R = 14, T = 14, B = 28;
      curve.setAttribute('viewBox', `0 0 ${Wc} ${Hc}`);
      curve.replaceChildren();
      const xOf = (x) => L + ((x - 1) / 79) * (Wc - L - R), yOf = (p) => Hc - B - p * (Hc - B - T);
      [0, 0.5, 1].forEach((p) => {
        const g = V.svg('line', { x1: L, y1: yOf(p), x2: Wc - R, y2: yOf(p) }, curve);
        g.setAttribute('style', `stroke: ${css('line-strong', '#ccd')}; stroke-width: 1; ${p === 0.5 ? 'stroke-dasharray: 4 4' : ''}`);
        label(curve, L - 6, yOf(p), `${p * 100}%`, { size: 10.5, anchor: 'end', color: css('muted', '#666') });
      });
      [1, 10, 23, 40, 57, 70, 80].forEach((x) => label(curve, xOf(x), Hc - B + 14, String(x), { size: 10.5, color: css('muted', '#666') }));
      let d = '';
      for (let x = 1; x <= 80; x++) d += `${x === 1 ? 'M' : 'L'}${xOf(x).toFixed(1)},${yOf(birthdayProb(x)).toFixed(1)} `;
      const path = V.svg('path', { d }, curve);
      path.setAttribute('style', `fill: none; stroke: ${css('c-key', '#0a84ff')}; stroke-width: 2.5`);
      const p = birthdayProb(k);
      const v = V.svg('line', { x1: xOf(k), y1: yOf(0), x2: xOf(k), y2: yOf(p) }, curve);
      v.setAttribute('style', `stroke: ${css('c-compare', '#ffc21a')}; stroke-width: 2`);
      const dot = V.svg('circle', { cx: xOf(k), cy: yOf(p), r: 6 }, curve);
      dot.setAttribute('style', `fill: ${css('c-compare', '#ffc21a')}; stroke: ${css('ink', '#222')}; stroke-width: 1`);
      label(curve, Math.min(xOf(k) + 10, Wc - 120), Math.max(yOf(p) - 12, T + 4), `${k} 人：${probText(p)}`, { size: 12, anchor: 'start', bold: true });
    };
    const drawRoom = () => {
      const cnt = new Array(365).fill(0);
      room.forEach((d) => { cnt[d]++; });
      boxes.forEach((b, d) => {
        const fill = cnt[d] >= 2 ? css('c-swap', '#ff453a') : cnt[d] === 1 ? css('c-key', '#0a84ff') : css('cell', '#eef');
        b.setAttribute('style', `fill: ${fill}`);
      });
    };
    const update = (newRoom) => {
      const k = +slider.value;
      out.textContent = `${k} 人`;
      if (newRoom) room = randomRoom(k, Math.random);
      drawCurve(k);
      drawRoom();
      msg.textContent = roomText(k, room);
    };
    slider.addEventListener('input', () => { simOut.textContent = ''; update(true); });
    const simulate = () => {
      const k = +slider.value, rooms = 2000;
      let hit = 0;
      for (let t = 0; t < rooms; t++) {
        const seen = new Set();
        for (let i = 0; i < k; i++) {
          const d = Math.floor(Math.random() * 365);
          if (seen.has(d)) { hit++; break; }
          seen.add(d);
        }
      }
      simOut.textContent = `模擬了 ${rooms} 個各有 ${k} 人的房間，其中 ${hit} 個有人撞生日（${pct(hit / rooms)}），理論值是 ${probText(birthdayProb(k))}。`;
    };
    row.append(V.field('房間裡的人數', slider), out, V.button('重新抽一個房間', () => update(true)), V.button('模擬 2000 個房間', simulate), simOut);
    update(true);
  }

  V.register('ch05-birthday', setupBirthday, () => {
    const r = seeded(23);
    return [[2, 10, 23, 41, 57, 80].map((k) => ({ msg: roomText(k, randomRoom(k, r)) }))];
  });
})();
