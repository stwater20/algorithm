/*
 * 第 27 章 線上演算法的互動圖解
 *   ch27-rent-or-buy      租 YouBike 還是買腳踏車：線上策略與事後最佳的花費比較
 *   ch27-move-to-front    搜尋串列：Move-to-Front 和 Transpose 並排比較
 *   ch27-paging           快取（分頁）模擬器：LRU、FIFO、OPT 同一串請求一起跑
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 1. 租車還是買車                                                     */
  /* ------------------------------------------------------------------ */
  const RENT = 50;          // 租一天 YouBike 的花費（元）
  const BUY = 500;          // 買一台二手腳踏車的花費（元）
  const BE = BUY / RENT;    // 打平策略：先租，到第 10 天才買
  const MAXD = 40;

  const planName = (x) => {
    if (x === Infinity) return '一直租下去';
    if (x === 1) return '第一天就買車';
    if (x === BE) return `先租，第 ${BE} 天才買（打平策略）`;
    return `先租，第 ${x} 天買車`;
  };
  const optCost = (t) => Math.min(RENT * t, BUY);
  const optHow = (t) => (RENT * t < BUY ? '從頭租到尾' : RENT * t === BUY ? '從頭租到尾或第一天就買（兩者剛好一樣）' : '第一天就買車');
  const ratioText = (a, b) => (a / b).toFixed(2);
  const worstDays = (x) => (x === Infinity ? MAXD : Math.min(x, MAXD));

  function rentBuyFrames(x, days) {
    const F = [];
    const online = [0], opt = [0];
    let spent = 0, bought = 0;
    // 座標軸在這一串 frames 裡固定不變，畫面才不會跳動
    const D = Math.max(days, 12);
    let top = 0;
    for (let t = 1, s = 0; t <= days; t++) { s += t >= x ? (t === x ? BUY : 0) : RENT; top = Math.max(top, s, optCost(t)); }
    top = Math.max(top, BUY) * 1.08;
    const ystep = [100, 200, 250, 500, 1000].find((s) => top / s <= 6) || 1000;
    const ymax = Math.ceil(top / ystep) * ystep;
    const snap = (o) => F.push({ x, days, D, ymax, ystep, online: online.slice(), opt: opt.slice(), bought, ...o });

    snap({
      t: 0,
      line: 2,
      msg: `你的策略是「${planName(x)}」。租一天 YouBike 要 ${RENT} 元，買一台二手腳踏車要 ${BUY} 元，可是你不知道自己會騎幾天：每天早上醒來，才知道今天還要不要騎。藍線是你實際的累積花費，綠線是「如果今天就是最後一天」事後看來最省的花費。`,
    });
    for (let t = 1; t <= days; t++) {
      let line, msg;
      if (bought) {
        line = 5;
        msg = `第 ${t} 天：你已經有自己的車了，今天騎車不用再花錢，累積花費維持 ${spent} 元。`;
      } else if (t === x) {
        spent += BUY;
        bought = t;
        line = 7;
        msg = `第 ${t} 天：到了預定買車的日子，花 ${BUY} 元買下一台二手腳踏車。到今天為止一共花了 ${spent} 元${t > 1 ? `（前面 ${t - 1} 天的租金 ${RENT * (t - 1)} 元，加上車子 ${BUY} 元）` : ''}。`;
      } else {
        spent += RENT;
        line = 10;
        msg = `第 ${t} 天：還沒買車，${x === Infinity ? '而且你打算一直租' : `也還沒到預定的第 ${x} 天`}，所以租一台 YouBike，花 ${RENT} 元。到今天為止一共花了 ${spent} 元。`;
      }
      online.push(spent);
      opt.push(optCost(t));
      const o = optCost(t);
      msg += `如果騎到今天就結束，事後最省的做法是${optHow(t)}，要 ${o} 元，目前的比值是 ${spent} ÷ ${o} ≈ ${ratioText(spent, o)}。`;
      snap({ t, line, msg });
    }
    const o = optCost(days);
    const r = spent / o;
    let tail;
    if (x === BE) tail = `打平策略不管未來多長，比值都不會超過 2 − 1/${BE} = ${(2 - 1 / BE).toFixed(2)}，這就是它「2-競爭」的意思。`;
    else if (x === Infinity && days > BE) tail = '一直租的策略，未來越長就越吃虧：騎得夠久，比值要多大就有多大，它沒有任何固定的競爭比。';
    else if (r > 2) tail = '比值超過了 2，比打平策略的保證還要糟。對手只要挑對結束的日子，就能讓這個策略很難看。';
    else if (r <= 1.0001) tail = '這一次運氣很好，剛好和事後最佳一樣省。不過競爭比看的是「最壞的未來」，試試看「對這個策略最壞的未來」吧。';
    else tail = '試試看「對這個策略最壞的未來」，看看對手會怎麼刁難它。';
    snap({
      t: days,
      end: true,
      line: 11,
      msg: `第 ${days + 1} 天早上，你決定不騎了（這件事要到今天早上才知道）。策略「${planName(x)}」一共花了 ${spent} 元；如果一開始就知道只會騎 ${days} 天，最省的做法是${optHow(days)}，只要 ${o} 元。比值是 ${spent} ÷ ${o} ≈ ${ratioText(spent, o)}。${tail}`,
    });
    return F;
  }

  const TXT = 'fill: var(--muted, #6b6b73); font-size: 12px;';
  function rentBuyRenderer(stage) {
    stage.classList.add('graph');
    const W = 560, H = 300, L = 54, R = 20, T = 44, B = 40;
    const svg = V.svg('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': '每天累積花費的折線圖：藍線是線上策略，綠線是事後最佳' });
    stage.replaceChildren(svg);
    const text = (x, y, s, style) => { const e = V.svg('text', { x, y, style: TXT + (style || '') }, svg); e.textContent = s; return e; };
    return (f) => {
      svg.replaceChildren();
      const sx = (t) => L + ((W - L - R) * t) / f.D;
      const sy = (v) => H - B - ((H - B - T) * v) / f.ymax;
      // 還看不到的未來
      if (!f.end && f.t < f.D) {
        V.svg('rect', { x: sx(f.t), y: T, width: sx(f.D) - sx(f.t), height: H - B - T, style: 'fill: var(--line, #e6e8ef); opacity: 0.55' }, svg);
        text((sx(f.t) + sx(f.D)) / 2, T + 16, '還看不到的未來', 'text-anchor: middle;');
      }
      for (let v = 0; v <= f.ymax; v += f.ystep) {
        V.svg('line', { x1: L, x2: W - R, y1: sy(v), y2: sy(v), style: 'stroke: var(--line, #e6e8ef); stroke-width: 1' }, svg);
        text(L - 8, sy(v) + 4, String(v), 'text-anchor: end;');
      }
      const tickStep = f.D <= 14 ? 1 : f.D <= 28 ? 2 : 5;
      for (let t = 0; t <= f.D; t += tickStep) text(sx(t), H - B + 18, String(t), 'text-anchor: middle;');
      text(W - R, H - 6, '第幾天', 'text-anchor: end;');
      text(L - 8, T - 14, '累積花費（元）', 'text-anchor: start;');
      V.svg('line', { x1: L, x2: W - R, y1: sy(0), y2: sy(0), style: 'stroke: var(--muted, #6b6b73); stroke-width: 1.2' }, svg);
      // 買車價的參考線
      V.svg('line', { x1: L, x2: W - R, y1: sy(BUY), y2: sy(BUY), style: 'stroke: var(--c-sorted, #30c35a); stroke-width: 1; stroke-dasharray: 3 4; opacity: 0.8' }, svg);
      text(W - R, sy(BUY) - 6, `買一台車 ${BUY} 元`, 'text-anchor: end;');
      if (f.bought) {
        V.svg('line', { x1: sx(f.bought), x2: sx(f.bought), y1: T, y2: H - B, style: 'stroke: var(--c-pivot, #b05de0); stroke-width: 2; stroke-dasharray: 5 4' }, svg);
        text(sx(f.bought) + 5, T + 34, `第 ${f.bought} 天買車`, 'fill: var(--c-pivot, #b05de0); font-weight: 600;');
      }
      const pts = (arr) => arr.map((v, t) => `${sx(t)},${sy(v)}`).join(' ');
      V.svg('polyline', { points: pts(f.opt), style: 'fill: none; stroke: var(--c-sorted, #30c35a); stroke-width: 3; stroke-linejoin: round' }, svg);
      V.svg('polyline', { points: pts(f.online), style: 'fill: none; stroke: var(--c-key, #0a84ff); stroke-width: 3; stroke-linejoin: round' }, svg);
      const t = f.online.length - 1;
      if (t > 0) {
        V.svg('circle', { cx: sx(t), cy: sy(f.opt[t]), r: 4.5, style: 'fill: var(--c-sorted, #30c35a)' }, svg);
        V.svg('circle', { cx: sx(t), cy: sy(f.online[t]), r: 4.5, style: 'fill: var(--c-key, #0a84ff)' }, svg);
        text(L, 16, `第 ${t} 天　你：${f.online[t]} 元　事後最佳：${f.opt[t]} 元　比值 ≈ ${ratioText(f.online[t], f.opt[t])}`, 'fill: var(--ink, #1d1d1f); font-size: 13px; font-weight: 600;');
      } else {
        text(L, 16, `策略：${planName(f.x)}`, 'fill: var(--ink, #1d1d1f); font-size: 13px; font-weight: 600;');
      }
    };
  }

  function setupRentBuy(fig) {
    const player = V.mount(fig, rentBuyRenderer, [['key', '你的線上策略：累積花費'], ['sorted', '事後最佳：如果今天就是最後一天'], ['pivot', '買車的那一天']]);
    const plan = V.el('select');
    [['be', `打平策略：先租，第 ${BE} 天買`], ['rent', '一直租下去'], ['buy', '第一天就買'], ['custom', '自己決定第幾天買']].forEach(([v, label]) => {
      const o = V.el('option', null, label);
      o.value = v;
      plan.append(o);
    });
    const num = (value) => { const e = V.el('input'); e.type = 'number'; e.min = '1'; e.max = String(MAXD); e.value = String(value); return e; };
    const custom = num(5), days = num(13);
    const read = (input, fallback) => {
      const n = parseInt(input.value, 10);
      if (Number.isNaN(n)) return fallback;
      return Math.max(1, Math.min(MAXD, n));
    };
    const getX = () => ({ be: BE, rent: Infinity, buy: 1 })[plan.value] || read(custom, 5);
    const run = () => player.load(rentBuyFrames(getX(), read(days, 13)));
    plan.addEventListener('change', run);
    custom.addEventListener('change', () => { plan.value = 'custom'; run(); });
    days.addEventListener('change', run);
    player.extra.append(
      V.field('策略', plan),
      V.field('自訂買車日', custom),
      V.field('實際會騎幾天', days),
      V.button('隨機的未來', () => { days.value = String(V.rand(1, 30)); run(); }),
      V.button('對這個策略最壞的未來', () => { days.value = String(worstDays(getX())); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 搜尋串列：Move-to-Front 與 Transpose                             */
  /* ------------------------------------------------------------------ */
  const ITEMS = ['A', 'B', 'C', 'D', 'E', 'F'];

  function mtfFrames(items, reqs) {
    const a = items.slice(), b = items.slice(), F = [];
    let ca = 0, cb = 0;
    const n = items.length;
    const snap = (sa, sb, o) => {
      const states = {};
      Object.keys(sa).forEach((k) => { states[`0,${k}`] = sa[k]; });
      Object.keys(sb).forEach((k) => { states[`1,${k}`] = sb[k]; });
      F.push({ grid: [a.slice(), b.slice()], states, ...o });
    };
    const scan = (i) => { const s = {}; for (let k = 0; k < i; k++) s[k] = 'compare'; s[i] = 'found'; return s; };
    snap({}, {}, {
      line: 1,
      msg: `兩條串列一開始都是 ${items.join('、')}。每次有人要找一個東西，就從最前面一格一格往後找，找到第 i 個位置要花 i 的力氣。上面一列用 Move-to-Front（找到就搬到最前面），下面一列用 Transpose（找到就和前一個交換）。`,
    });
    reqs.forEach((x, t) => {
      const i = a.indexOf(x), j = b.indexOf(x);
      ca += i + 1;
      cb += j + 1;
      snap(scan(i), scan(j), {
        line: 3,
        msg: `第 ${t + 1} 個請求要找「${x}」。上面的串列從頭找，在第 ${i + 1} 個位置找到，花 ${i + 1}；下面的串列在第 ${j + 1} 個位置找到，花 ${j + 1}。`,
      });
      const total = `累計花費：Move-to-Front ${ca}、Transpose ${cb}。`;
      if (i === 0 && j === 0) {
        snap({ 0: 'found' }, { 0: 'found' }, { line: 6, msg: `兩條串列的「${x}」都已經在最前面，不用移動，這次只花 1。${total}` });
        return;
      }
      if (i === 0) {
        snap({ 0: 'found' }, { [j]: 'found' }, { line: 6, msg: `上面（Move-to-Front）的「${x}」本來就在最前面，不用搬。` });
      } else {
        a.splice(i, 1);
        a.unshift(x);
        snap({ 0: 'swap' }, { [j]: 'found' }, { line: 8, msg: `上面（Move-to-Front）把「${x}」搬到最前面，原本在它前面的 ${i} 個東西各往後退一格。` });
      }
      if (j === 0) {
        snap({ 0: 'found' }, { 0: 'found' }, { line: 6, msg: `下面（Transpose）的「${x}」已經在最前面，不用換。${total}` });
      } else {
        const tmp = b[j - 1]; b[j - 1] = b[j]; b[j] = tmp;
        snap({ 0: 'found' }, { [j - 1]: 'swap' }, { line: 10, msg: `下面（Transpose）把「${x}」和前一個「${b[j]}」交換，只往前走一格。${total}` });
      }
    });
    let tail;
    if (cb > ca) tail = '在這組請求裡，把剛找到的東西直接搬到最前面比較划算：最近用過的東西，很可能馬上又要用。';
    else if (cb < ca) tail = '這一次 Transpose 比較省。沒有哪個線上策略每次都贏，重點是它在最壞的情況下會不會輸得太多。';
    else tail = '兩種做法這一次剛好打平。';
    snap({}, {}, {
      line: 0,
      msg: `全部 ${reqs.length} 次存取結束：Move-to-Front 一共花了 ${ca}，Transpose 花了 ${cb}（如果完全不調整順序，每次最多要花 ${n}）。${tail}`,
    });
    return F;
  }

  function setupMtf(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, {
      rowLabels: ['Move-to-Front', 'Transpose'],
      colLabels: ITEMS.map((_, k) => `第 ${k + 1} 位`),
      corner: '串列',
    }), [['compare', '找的時候經過的位置'], ['found', '找到了'], ['swap', '剛剛移動到的位置']]);
    const input = V.el('input');
    input.type = 'text';
    const limit = () => (V.narrow() ? 8 : 12);
    const parse = (s) => String(s).toUpperCase().split(/[\s,，、]+/).filter((x) => ITEMS.includes(x)).slice(0, limit());
    const run = () => {
      let reqs = parse(input.value);
      if (!reqs.length) { reqs = ['C', 'E', 'C', 'F', 'C', 'E']; input.value = reqs.join(' '); }
      player.load(mtfFrames(ITEMS, reqs));
    };
    input.addEventListener('change', run);
    const set = (reqs) => { input.value = reqs.join(' '); run(); };
    player.extra.append(
      V.field('請求（A～F）', input),
      V.button('隨機請求', () => set(Array.from({ length: limit() }, () => ITEMS[V.rand(0, ITEMS.length - 1)]))),
      V.button('常常找同一個', () => set(Array.from({ length: limit() }, (_, k) => (k % 3 === 2 ? ITEMS[V.rand(0, 4)] : 'F')))),
      V.button('對 Transpose 最不利', () => set(Array.from({ length: limit() }, (_, k) => (k % 2 ? 'E' : 'F')))),
    );
    input.value = 'C E C F C E';
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. 快取（分頁）模擬器：LRU、FIFO、OPT                               */
  /* ------------------------------------------------------------------ */
  const POLICIES = ['LRU', 'FIFO', 'OPT'];

  function parseRequests(text, limit) {
    return String(text).split(/[\s,，、]+/).map((s) => s.trim()).filter(Boolean).slice(0, limit).map((s) => s.slice(0, 3));
  }

  function pagingFrames(reqs, k) {
    const n = reqs.length, F = [];
    const S = POLICIES.map(() => ({ slots: Array(k).fill(null), last: Array(k).fill(-1), loaded: Array(k).fill(-1), misses: 0 }));
    const grid = [];
    for (let r = 0; r < 3 * k; r++) grid.push(Array(n).fill(null));
    const states = {};
    const rowLabels = [];
    POLICIES.forEach((p) => { for (let s = 0; s < k; s++) rowLabels.push(`${p} 第 ${s + 1} 格`); });
    const snap = (o) => F.push({ grid: grid.map((r) => r.slice()), states: { ...states }, rowLabels, colLabels: reqs.slice(), ...o });
    const counts = () => `LRU ${S[0].misses} 次、FIFO ${S[1].misses} 次、OPT ${S[2].misses} 次`;

    snap({
      line: 2,
      msg: `快取一次只放得下 ${k} 頁。最上面一排是請求的順序，下面三組格子分別是 LRU、FIFO、OPT 三種策略在每個請求之後的快取內容。綠色代表命中（要的那一頁已經在快取裡），紅色代表沒命中（得從慢的地方搬進來）。`,
    });
    for (let t = 0; t < n; t++) {
      const p = reqs[t];
      const notes = [];
      let anyMiss = false, anyEvict = false;
      S.forEach((st, pi) => {
        const name = POLICIES[pi];
        let slot = st.slots.indexOf(p);
        const hit = slot >= 0;
        if (hit) {
          st.last[slot] = t;
          notes.push(`${name} 命中`);
        } else {
          st.misses++;
          anyMiss = true;
          slot = st.slots.indexOf(null);
          if (slot >= 0) {
            notes.push(`${name} 沒命中，放進空位`);
          } else {
            anyEvict = true;
            let why;
            if (name === 'LRU') {
              slot = 0;
              for (let s = 1; s < k; s++) if (st.last[s] < st.last[slot]) slot = s;
              why = `最久沒被用過（上次用是第 ${st.last[slot] + 1} 個請求）`;
            } else if (name === 'FIFO') {
              slot = 0;
              for (let s = 1; s < k; s++) if (st.loaded[s] < st.loaded[slot]) slot = s;
              why = `最早搬進來（第 ${st.loaded[slot] + 1} 個請求時進來）`;
            } else {
              const next = st.slots.map((q) => { const m = reqs.indexOf(q, t + 1); return m < 0 ? Infinity : m; });
              slot = 0;
              for (let s = 1; s < k; s++) if (next[s] > next[slot]) slot = s;
              why = next[slot] === Infinity ? '之後再也不會被用到' : `下一次要等到第 ${next[slot] + 1} 個請求才會用到，是最晚的`;
            }
            notes.push(`${name} 沒命中，踢掉「${st.slots[slot]}」，因為它${why}`);
          }
          st.slots[slot] = p;
          st.last[slot] = t;
          st.loaded[slot] = t;
        }
        for (let s = 0; s < k; s++) grid[pi * k + s][t] = st.slots[s];
        states[`${pi * k + slot},${t}`] = hit ? 'good' : 'bad';
      });
      snap({
        line: anyEvict ? 11 : anyMiss ? 6 : 5,
        colStates: { [t]: 'compare' },
        msg: `第 ${t + 1} 個請求是「${p}」。${notes.join('；')}。到目前為止沒命中的次數：${counts()}。`,
      });
    }
    let tail;
    if (n && S[0].misses === n && S[2].misses < n) tail = `這組請求讓 LRU 每一次都沒命中：它剛把某一頁踢掉，對手就偏偏要那一頁。這正是線上演算法最怕的情況，也說明了為什麼確定性的策略，沒辦法保證比 ${k} 倍更好。`;
    else if (S[0].misses > S[2].misses || S[1].misses > S[2].misses) tail = 'OPT 偷看了未來，是誰都打不敗的下限；線上的策略看不到未來，和 OPT 差多少，就是競爭比要回答的問題。';
    else tail = '這一次三種策略一樣好。請求很集中、快取又夠大時，選哪一頁踢出去就沒那麼要緊了。';
    snap({ line: 13, msg: `全部 ${n} 個請求都處理完了。沒命中的次數：${counts()}。${tail}` });
    return F;
  }

  function setupPaging(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: '請求 →' }), [
      ['good', '命中：要的頁已經在快取裡'], ['bad', '沒命中：要搬進來，可能得踢掉一頁'], ['compare', '正在處理的請求'],
    ]);
    const input = V.el('input');
    input.type = 'text';
    const ksel = V.el('select');
    [2, 3, 4].forEach((k) => { const o = V.el('option', null, `${k} 頁`); o.value = String(k); ksel.append(o); });
    ksel.value = '3';
    const limit = () => (V.narrow() ? 10 : 16);
    const run = () => {
      let reqs = parseRequests(input.value, limit());
      if (!reqs.length) { reqs = ['1', '2', '3', '4', '1', '2', '5', '1', '2', '3', '4', '5']; input.value = reqs.join(' '); }
      player.load(pagingFrames(reqs, +ksel.value));
    };
    input.addEventListener('change', run);
    ksel.addEventListener('change', run);
    const set = (reqs) => { input.value = reqs.join(' '); run(); };
    player.extra.append(
      V.field('請求順序', input),
      V.field('快取大小', ksel),
      V.button('隨機請求', () => {
        const k = +ksel.value, reqs = [];
        for (let t = 0; t < limit(); t++) {
          // 一半的機會重複最近用過的頁，模擬真實程式的「區域性」
          if (reqs.length && Math.random() < 0.45) reqs.push(reqs[Math.max(0, reqs.length - V.rand(1, 3))]);
          else reqs.push(String(V.rand(1, k + 2)));
        }
        set(reqs);
      }),
      V.button('對 LRU 最不利的請求', () => {
        const k = +ksel.value;
        set(Array.from({ length: limit() }, (_, t) => String((t % (k + 1)) + 1)));
      }),
    );
    input.value = '1 2 3 4 1 2 5 1 2 3 4 5';
    run();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch27-rent-or-buy', setupRentBuy, () => [
    rentBuyFrames(BE, 13), rentBuyFrames(Infinity, 25), rentBuyFrames(1, 3), rentBuyFrames(5, 5), rentBuyFrames(BE, 1), rentBuyFrames(40, 40),
  ]);
  V.register('ch27-move-to-front', setupMtf, () => [
    mtfFrames(ITEMS, ['C', 'E', 'C', 'F', 'C', 'E']), mtfFrames(ITEMS, ['F', 'E', 'F', 'E', 'F', 'E']), mtfFrames(ITEMS, ['A']),
  ]);
  V.register('ch27-paging', setupPaging, () => [
    pagingFrames(parseRequests('1 2 3 4 1 2 5 1 2 3 4 5', 16), 3),
    pagingFrames(parseRequests('1 2 3 4 1 2 3 4 1 2 3 4', 16), 3),
    pagingFrames(parseRequests('a, b, a, b', 16), 2),
    pagingFrames(['x'], 4),
  ]);
})();
