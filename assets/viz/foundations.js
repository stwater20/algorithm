/*
 * 第一部「基礎」（第 1～3 章）的互動圖解
 *
 *   ch01-sorter               實例 → 演算法 → 輸出：自己餵一組數字，再用規格檢查輸出對不對
 *   ch01-race                 好演算法和快電腦賽跑：O(n²) 的快電腦 vs. O(n log n) 的舊筆電
 *   ch02-invariant-max        迴圈不變量：找最大值（初始化、維持、終止）
 *   ch02-insertion-invariant  迴圈不變量：插入排序
 *   ch02-cost-count           RAM 模型：數一數插入排序每一行被執行了幾次
 *   ch02-recursion-tree       分治法的遞迴樹：T(n) = T(⌈n/2⌉) + T(⌊n/2⌋) + n
 *   ch03-bounds               O、Ω、Θ 的「證人」c 與 n₀：挑兩個函數，調整 c，看從哪裡開始成立
 *
 * 規範請看 content/GUIDE.md。產生 frames 的函式都是純函式（不碰 DOM），可以離線檢查。
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具（純函式）                                              */
  /* ------------------------------------------------------------------ */
  const group3 = (x) => String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  const listText = (a) => '[' + a.join(', ') + ']';
  const round1 = (x) => Math.round(x * 10) / 10;
  const SUP = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '-': '⁻' };
  const SUB = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };
  const sup = (k) => String(k).split('').map((ch) => SUP[ch] || ch).join('');
  const sub = (k) => String(k).split('').map((ch) => SUB[ch] || ch).join('');
  const sum = (a) => a.reduce((s, x) => s + x, 0);

  /** 用「萬、億、兆」寫大數字，例如 23000000 → 2,300 萬。 */
  function zhCount(x) {
    const unit = (v, u) => (v >= 100 ? group3(Math.round(v)) : String(round1(v))) + ' ' + u;
    if (x < 1e4) return group3(Math.round(x));
    if (x < 1e8) return unit(x / 1e4, '萬');
    if (x < 1e12) return unit(x / 1e8, '億');
    if (x < 1e16) return unit(x / 1e12, '兆');
    return '約 10' + sup(Math.round(Math.log10(x)));
  }

  /** 把秒數寫成好讀的中文。 */
  function zhDuration(s) {
    if (s < 1e-6) return '不到 1 微秒';
    if (s < 1e-3) return `約 ${Math.max(1, Math.round(s * 1e6))} 微秒`;
    if (s < 1) return `約 ${Math.max(1, Math.round(s * 1e3))} 毫秒`;
    if (s < 60) return `約 ${s < 10 ? round1(s) : Math.round(s)} 秒`;
    if (s < 3600) return `約 ${round1(s / 60)} 分鐘`;
    if (s < 86400) return `約 ${round1(s / 3600)} 小時`;
    const days = s / 86400;
    if (days < 365.25) return `約 ${days < 10 ? round1(days) : Math.round(days)} 天`;
    const y = days / 365.25;
    if (y < 1e4) return `約 ${y < 10 ? round1(y) : group3(Math.round(y))} 年`;
    if (y < 1e8) return `約 ${group3(Math.round(y / 1e4))} 萬年`;
    if (y < 1.38e10) return `約 ${round1(y / 1e8)} 億年`;
    return '比宇宙目前的年齡還要久';
  }

  const pad = (a, n) => a.concat(Array(Math.max(0, n - a.length)).fill(null));

  /** 一排格子用的小容器：不依賴 .viz-stage.cells 的樣式，自己排成一列。 */
  function rowBox(stage, title) {
    const t = V.el('p', null, title);
    t.style.cssText = 'margin:0.5rem 0 0.15rem;font-size:0.8rem;color:var(--muted)';
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.1rem';
    stage.append(t, box);
    return box;
  }

  /** 迴圈不變量的說明框：上面一行是階段，下面一行是代入實際數值的不變量。 */
  function invariantPanel(stage) {
    const box = V.el('div');
    box.style.cssText = 'margin-top:0.7rem;padding:0.6rem 0.9rem;border:1px dashed var(--line-strong);border-radius:12px;font-size:0.9rem;line-height:1.7';
    const phase = V.el('strong');
    const text = V.el('span');
    box.append(phase, text);
    stage.append(box);
    return (f) => {
      phase.textContent = f.phase ? `【${f.phase}】` : '';
      text.textContent = f.inv || '';
    };
  }

  /** 沒有播放器的圖解，用 figure 裡現成的 .viz-msg（沒有就自己建一個）。 */
  function messageOf(fig) {
    let msg = fig.querySelector('.viz-msg');
    if (!msg) {
      msg = V.el('p', 'viz-msg');
      msg.setAttribute('aria-live', 'polite');
      fig.querySelector('.viz-stage').after(msg);
    }
    return msg;
  }

  const select = (options, value) => {
    const s = V.el('select');
    options.forEach(([v, label]) => {
      const o = V.el('option', null, label);
      o.value = String(v);
      s.append(o);
    });
    s.value = String(value);
    return s;
  };

  const flexRow = () => {
    const d = V.el('div');
    d.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:0.5rem 1rem;margin:0.2rem 0 0.5rem';
    return d;
  };

  /* ================================================================== */
  /* ch01-sorter：實例 → 演算法 → 輸出                                    */
  /* ================================================================== */
  function verifyFrames(inst, out, algo, F) {
    const n = out.length;
    const base = { inp: inst.slice(), out: out.slice(), line: 0 };
    const bad = [];
    for (let k = 0; k + 1 < n; k++) if (out[k] > out[k + 1]) bad.push(k);
    const st = {};
    for (let k = 0; k < n; k++) st[k] = 'good';
    bad.forEach((k) => { st[k] = 'bad'; st[k + 1] = 'bad'; });
    let first;
    if (n <= 1) first = `用排序問題的規格來檢查。第一個條件「每個數字都不大於右邊的鄰居」：輸出只有 ${n} 個數字，沒有鄰居可以比，自然成立。`;
    else if (bad.length) first = `用排序問題的規格來檢查。第一個條件「每個數字都不大於右邊的鄰居」：${out[bad[0]]} 卻比右邊的 ${out[bad[0] + 1]} 大${bad.length > 1 ? `，一共有 ${bad.length} 對鄰居順序反了` : ''}，不符合（紅色）。`;
    else first = `用排序問題的規格來檢查。第一個條件「每個數字都不大於右邊的鄰居」：${n - 1} 對鄰居全部符合（綠色）。`;
    F.push({ ...base, outStates: st, msg: first });
    const sortedIn = inst.slice().sort((x, y) => x - y), sortedOut = out.slice().sort((x, y) => x - y);
    const same = listText(sortedIn) === listText(sortedOut);
    F.push({
      ...base,
      outStates: st,
      msg: same
        ? `第二個條件「輸出用的正好是輸入的那些數字」：兩邊整理一下都是 ${listText(sortedIn)}，一個不多、一個不少，符合。`
        : `第二個條件「輸出用的正好是輸入的那些數字」：輸入是 ${listText(sortedIn)}，輸出卻是 ${listText(sortedOut)}，不符合。`,
    });
    const ok = !bad.length && same;
    let msg;
    if (algo === 'select') {
      msg = ok
        ? `兩個條件都符合，這個實例的輸出是正確的。而且不管你餵它哪一組數字，「每次挑最小的」都會停下來並給出正確的輸出，所以我們說它是一個正確的演算法。`
        : `輸出不符合規格，這個實例讓方法一出錯了。`;
    } else {
      msg = ok
        ? `兩個條件都符合，這一次碰巧答對了。不過「只掃一趟」並不是正確的演算法：正確的演算法必須對「每一個」實例都答對，換成 [3, 2, 1] 試試看，它就會出錯。`
        : `輸出不符合規格，所以 ${listText(inst)} 這個實例讓「只掃一趟」出錯了。只要找得到一個會出錯的實例，就足以說明這個方法不是正確的演算法。`;
    }
    F.push({ ...base, outStates: st, msg });
    return F;
  }

  function selectFrames(inst) {
    const n = inst.length, taken = new Set(), B = [], F = [];
    const dims = () => { const s = {}; taken.forEach((k) => { s[k] = 'dim'; }); return s; };
    const snap = (o) => F.push({ inp: inst.slice(), out: pad(B, n), ...o, inStates: { ...dims(), ...(o.inStates || {}) } });
    snap({ line: 1, msg: `${listText(inst)} 是排序問題的一個「實例」（instance）。演算法要把它變成一列由小到大的輸出，而且輸出必須正好用到這些數字。` });
    snap({ line: 2, msg: '方法一的想法很樸素：先準備一列空的輸出，然後每次從輸入裡挑出最小的數字，接到輸出的最後面。' });
    while (taken.size < n) {
      let m = -1;
      for (let k = 0; k < n; k++) if (!taken.has(k) && (m < 0 || inst[k] < inst[m])) m = k;
      const left = inst.filter((_, k) => !taken.has(k));
      snap({
        line: 4,
        inStates: { [m]: 'compare' },
        msg: left.length === 1 ? `輸入只剩下 ${inst[m]} 一個數字，它自然就是最小的。` : `輸入裡還剩 ${listText(left)}，其中最小的是 ${inst[m]}。`,
      });
      taken.add(m);
      B.push(inst[m]);
      snap({ line: 6, outStates: { [B.length - 1]: 'swap' }, msg: `把 ${inst[m]} 從輸入拿走，接到輸出的最後面。輸出現在是 ${listText(B)}。` });
    }
    snap({ line: 7, msg: `輸入已經拿空了，回傳輸出 ${listText(B)}。演算法說它做完了，但輸出到底對不對？接下來用規格檢查看看。` });
    return verifyFrames(inst, B, 'select', F);
  }

  function onePassFrames(inst) {
    const a = inst.slice(), n = a.length, F = [];
    const snap = (o) => F.push({ inp: inst.slice(), out: a.slice(), ...o });
    F.push({ inp: inst.slice(), out: pad([], n), line: 8, msg: `實例是 ${listText(inst)}。方法二想偷懶：把輸入抄一份到輸出，從左到右只走一趟，看到相鄰的兩個順序反了就交換。` });
    snap({ line: 9, msg: '先把輸入原封不動地抄到輸出，接下來只在輸出這一列上動手。' });
    for (let i = 0; i + 1 < n; i++) {
      if (a[i] > a[i + 1]) {
        snap({ line: 11, outStates: { [i]: 'compare', [i + 1]: 'compare' }, msg: `比較 ${a[i]} 和 ${a[i + 1]}：左邊比較大，順序反了，交換它們。` });
        [a[i], a[i + 1]] = [a[i + 1], a[i]];
        snap({ line: 12, outStates: { [i]: 'swap', [i + 1]: 'swap' }, msg: `交換好了，輸出現在是 ${listText(a)}。` });
      } else {
        snap({ line: 11, outStates: { [i]: 'compare', [i + 1]: 'compare' }, msg: `比較 ${a[i]} 和 ${a[i + 1]}：左邊沒有比較大，順序是對的，不用動。` });
      }
    }
    snap({ line: 13, msg: `走完一趟就停下來，回傳 ${listText(a)}。它真的排好了嗎？接下來用規格檢查看看。` });
    return verifyFrames(inst, a, 'onepass', F);
  }

  const sorterFrames = (inst, algo) => (algo === 'onepass' ? onePassFrames(inst) : selectFrames(inst));

  /** 把使用者輸入的文字變成數字陣列（最多 10 個，每個介於 −99 和 999 之間）。 */
  function parseNumbers(text) {
    const parts = String(text).split(/[\s,，、;；]+/).filter(Boolean);
    const nums = [];
    for (const p of parts) {
      if (!/^-?\d+$/.test(p)) return null;
      const v = parseInt(p, 10);
      if (v < -99 || v > 999) return null;
      nums.push(v);
    }
    return nums.length && nums.length <= 10 ? nums : null;
  }

  function setupSorter(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const r1 = V.cells(rowBox(stage, '輸入（這一次的實例）'));
    const r2 = V.cells(rowBox(stage, '輸出'));
    V.legend(fig, [['compare', '正在看的數字'], ['swap', '剛剛放進輸出'], ['dim', '已經從輸入拿走'], ['good', '符合規格'], ['bad', '違反規格']]);
    const player = new V.Player(fig, (f) => {
      r1({ cells: f.inp, states: f.inStates });
      r2({ cells: f.out, states: f.outStates });
    });
    const input = V.el('input');
    input.type = 'text';
    input.setAttribute('aria-label', '輸入幾個整數，用逗號或空白分開');
    const algo = select([['select', '方法一：每次挑最小的'], ['onepass', '方法二：只掃一趟']], 'select');
    const run = () => {
      const nums = parseNumbers(input.value);
      if (!nums) {
        player.load([{ inp: [], out: [], line: 0, msg: '看不太懂這組輸入。請輸入 1 到 10 個介於 −99 和 999 之間的整數，用逗號或空白分開，例如 5, 2, 9, 1。' }]);
        return;
      }
      player.load(sorterFrames(nums, algo.value));
    };
    const use = (nums) => { input.value = nums.join(', '); run(); };
    const randomInstance = () => Array.from({ length: V.narrow() ? 5 : 7 }, () => V.rand(1, 60));
    input.addEventListener('change', run);
    algo.addEventListener('change', run);
    player.extra.append(
      V.field('實例', input),
      V.field('演算法', algo),
      V.button('換一個隨機實例', () => use(randomInstance())),
      V.button('讓方法二出錯的實例', () => { algo.value = 'onepass'; use([3, 2, 1]); }),
      V.button('方法二碰巧答對的實例', () => { algo.value = 'onepass'; use([1, 2, 5, 4]); }),
    );
    use([5, 2, 9, 1, 7]);
  }

  /* ================================================================== */
  /* ch01-race：好演算法 vs. 快電腦                                       */
  /* ================================================================== */
  // 我們自己的設定：新的電競桌機每秒 300 億步，跑一個需要 n² 步的方法；
  // 十年前的舊筆電每秒只有 5,000 萬步，跑一個需要 60·n·log₂n 步的方法（常數故意給得很不利）。
  const RACE = { fast: 3e10, slow: 5e7, cSlow: 60 };
  const raceTimes = (n, boost) => ({
    fast: (n * n) / (RACE.fast * boost),
    slow: (RACE.cSlow * n * Math.log2(Math.max(n, 2))) / RACE.slow,
  });
  function raceCrossover(boost) {
    const K = (RACE.cSlow * RACE.fast * boost) / RACE.slow; // 打平時 n = K · log₂ n
    let n = K * 20;
    for (let k = 0; k < 60; k++) n = K * Math.log2(n);
    return n;
  }
  const sig2 = (x) => { const p = 10 ** (Math.floor(Math.log10(x)) - 1); return Math.round(x / p) * p; };

  /** 數字後面接單位：「35 筆」、「70 萬筆」。 */
  const withUnit = (x, u) => { const s = zhCount(x); return /\d$/.test(s) ? `${s} ${u}` : `${s}${u}`; };
  const timesText = (r) => (r >= 1e4 ? `${withUnit(r, '倍')}` : `${r < 10 ? round1(r) : group3(Math.round(r))} 倍`);

  function raceReport(n, boost) {
    const t = raceTimes(n, boost), cross = sig2(raceCrossover(boost));
    const pc = boost > 1 ? `速度再快 ${group3(boost)} 倍的電競桌機` : '電競桌機';
    const head = `要排好 ${withUnit(n, '筆')}資料：${pc}跑 n² 步的方法，需要${zhDuration(t.fast)}；十年前的舊筆電跑 n log n 等級的方法，需要${zhDuration(t.slow)}。`;
    const r = Math.max(t.fast, t.slow) / Math.min(t.fast, t.slow);
    let who;
    if (r < 1.15) who = '這時候兩台幾乎一樣快。';
    else if (t.fast < t.slow) who = `這時候桌機比較快，快了大約 ${timesText(r)}。`;
    else who = `這時候舊筆電反而比較快，快了大約 ${timesText(r)}。`;
    const tail = n < cross
      ? `兩者大約在 n ≈ ${withUnit(cross, '時')}打平；資料比這少的時候，硬體的優勢還看得出來。`
      : `兩者大約在 n ≈ ${withUnit(cross, '時')}就打平了；超過這個點之後，好演算法的領先只會越拉越大。`;
    return head + who + tail;
  }

  function setupRace(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = messageOf(fig);
    let n = 23000000, boost = 1;

    const control = flexRow();
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '10';
    slider.max = '90';
    slider.step = '1';
    slider.style.flex = '1 1 12rem';
    slider.setAttribute('aria-label', '資料量 n（對數刻度，從 10 到 10 億）');
    const out = V.el('output');
    out.style.cssText = 'font-weight:700;min-width:8em;font-variant-numeric:tabular-nums';
    control.append(V.el('span', null, '資料量'), slider, out);

    const makeRow = (name) => {
      const wrap = V.el('div');
      wrap.style.cssText = 'display:grid;grid-template-columns:5.2rem minmax(0,1fr);gap:0.25rem 0.9rem;align-items:center;padding:0.7rem 0;border-bottom:1px solid var(--line)';
      const label = V.el('strong', null, name);
      label.style.fontSize = '0.92rem';
      const track = V.el('div');
      track.style.cssText = 'height:0.65rem;border-radius:99px;background:var(--line);overflow:hidden';
      const fill = V.el('div');
      fill.style.cssText = 'height:100%;width:0;border-radius:99px;transition:width 0.3s ease';
      track.append(fill);
      const meta = V.el('div');
      meta.style.cssText = 'grid-column:2;display:flex;flex-wrap:wrap;justify-content:space-between;gap:0 1rem;font-size:0.82rem;color:var(--muted)';
      const info = V.el('span'), time = V.el('span');
      time.style.cssText = 'font-weight:700;color:var(--ink)';
      meta.append(info, time);
      wrap.append(label, track, meta);
      return { wrap, fill, info, time };
    };
    const A = makeRow('電競桌機'), B = makeRow('舊筆電');
    const note = V.el('p', null, '長條的長度是「需要的時間」，用對數刻度畫：每往右一大格，時間就多十倍。');
    note.style.cssText = 'margin:0.5rem 0 0;font-size:0.8rem;color:var(--muted)';
    stage.replaceChildren(control, A.wrap, B.wrap, note);
    V.legend(fig, [['good', '比較快的那一台'], ['bad', '比較慢的那一台']]);

    const pct = (s) => Math.max(1.5, Math.min(100, ((Math.log10(Math.max(s, 1e-7)) + 7) / 17) * 100));
    const update = () => {
      const t = raceTimes(n, boost);
      out.textContent = `n = ${zhCount(n)}`;
      A.info.textContent = `n² 步的方法 · 每秒 ${withUnit(RACE.fast * boost, '步')}`;
      B.info.textContent = `60 n log₂ n 步的方法 · 每秒 ${withUnit(RACE.slow, '步')}`;
      A.time.textContent = zhDuration(t.fast);
      B.time.textContent = zhDuration(t.slow);
      A.fill.style.width = pct(t.fast) + '%';
      B.fill.style.width = pct(t.slow) + '%';
      const aWins = t.fast <= t.slow;
      A.fill.style.background = aWins ? 'var(--c-good)' : 'var(--c-bad)';
      B.fill.style.background = aWins ? 'var(--c-bad)' : 'var(--c-good)';
      msg.textContent = raceReport(n, boost);
    };
    const setN = (v) => { n = v; slider.value = String(Math.round(10 * Math.log10(v))); update(); };
    slider.addEventListener('input', () => { n = Math.round(10 ** (+slider.value / 10)); update(); });

    const boostSel = select([[1, '原本的桌機'], [10, '桌機快 10 倍'], [100, '桌機快 100 倍'], [1000, '桌機快 1,000 倍']], 1);
    boostSel.addEventListener('change', () => { boost = +boostSel.value; update(); });
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.button('一個班級（35 人）', () => setN(35)),
      V.button('一所大學的學生（2 萬人）', () => setN(20000)),
      V.button('全台灣的人口（約 2,300 萬）', () => setN(23000000)),
      V.button('10 億筆網站紀錄', () => setN(1e9)),
      V.field('硬體升級', boostSel),
    );
    msg.after(extra);
    setN(n);
  }

  /* ================================================================== */
  /* ch02-invariant-max：找最大值的迴圈不變量                              */
  /* ================================================================== */
  function maxFrames(input) {
    const a = input.slice(), n = a.length, F = [];
    let best = a[0], bi = 0;
    const seen = (i) => listText(a.slice(0, i));
    const st = (i, extra) => {
      const s = {};
      for (let k = 0; k < i; k++) s[k] = 'visited';
      s[bi] = 'pivot';
      return Object.assign(s, extra || {});
    };
    const mk = (i) => (i === bi ? { [bi]: 'best' } : { [bi]: 'best', [i]: 'i' });
    const snap = (o) => F.push({ arr: a.slice(), ...o });
    snap({
      line: 1, states: {}, phase: '目標',
      inv: '不變量：每一輪開始前，best 都是 A[0..i−1]（已經看過的那一段）裡最大的數。',
      msg: `我們想找出這 ${n} 個數字裡最大的一個。整個迴圈靠一句話撐著：「每一輪開始前，best 都是已經看過的那一段裡最大的數。」這句話就叫做迴圈不變量（loop invariant）。`,
    });
    snap({
      line: 2, states: st(1), marks: { 0: 'best' }, phase: '初始化',
      inv: `best = ${best}，已經看過 A[0..0] = ${seen(1)}，其中最大的就是 ${best} ✓`,
      msg: `初始化：先讓 best = A[0] = ${best}。這時候只看過 A[0] 一個數字，best 當然是其中最大的，所以第一輪開始前，不變量就已經成立了。`,
    });
    for (let i = 1; i < n; i++) {
      snap({
        line: 4, states: st(i, { [i]: 'compare' }), marks: mk(i), phase: '維持',
        inv: `i = ${i}：best = ${best} 是 A[0..${i - 1}] = ${seen(i)} 裡最大的 ✓`,
        msg: `第 ${i} 輪開始前（i = ${i}）：已經看過 A[0..${i - 1}] = ${seen(i)}，best = ${best} 確實是其中最大的，不變量成立。`,
      });
      if (a[i] > best) {
        const old = best;
        snap({
          line: 5, states: st(i, { [i]: 'compare' }), marks: mk(i), phase: '維持',
          inv: `正在比較 A[${i}] = ${a[i]} 和 best = ${old}`,
          msg: `比較 A[${i}] = ${a[i]} 和 best = ${old}：${a[i]} 比較大，看過的數字裡出現了新的最大值。`,
        });
        best = a[i];
        bi = i;
        snap({
          line: 6, states: st(i + 1), marks: mk(i), phase: '維持',
          inv: `best = ${best} 是 A[0..${i}] = ${seen(i + 1)} 裡最大的 ✓`,
          msg: `把 best 改成 ${best}。現在看過的是 A[0..${i}]，best 依然是其中最大的，所以下一輪開始前，不變量照樣成立。這一步就是「維持」。`,
        });
      } else {
        snap({
          line: 5, states: st(i + 1, { [i]: 'compare' }), marks: mk(i), phase: '維持',
          inv: `best = ${best} 是 A[0..${i}] = ${seen(i + 1)} 裡最大的 ✓`,
          msg: `比較 A[${i}] = ${a[i]} 和 best = ${best}：${a[i]} 沒有比較大，best 不用改。${best} 依然是 A[0..${i}] 裡最大的，下一輪開始前不變量照樣成立。`,
        });
      }
    }
    snap({
      line: 7, states: st(n), marks: { [bi]: 'best' }, phase: '終止',
      inv: `i = ${n}：best = ${best} 是 A[0..${n - 1}]，也就是全部數字裡最大的 ✓`,
      msg: `終止：當 i 變成 n = ${n}，迴圈就停了。把 i = ${n} 代入不變量，得到「best 是 A[0..${n - 1}] 裡最大的數」，而 A[0..${n - 1}] 正是全部的數字，所以回傳的 ${best} 一定是正確答案。`,
    });
    snap({
      line: 0, states: st(n), marks: { [bi]: 'best' }, phase: '回顧',
      inv: '初始化讓它一開始就成立；維持讓它每一輪都不會壞掉；終止時把它和迴圈停下來的條件放在一起，就得到正確性。',
      msg: '回顧一下：這就像推倒一排骨牌。第一塊會倒（初始化），每一塊倒下都會推倒下一塊（維持），所以最後一塊一定會倒（終止）。迴圈不變量就是用這種方式，保證迴圈結束時答案是對的。',
    });
    return F;
  }

  function setupInvariantMax(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.1rem';
    stage.append(box);
    const r1 = V.cells(box);
    const r2 = invariantPanel(stage);
    V.legend(fig, [['visited', '已經看過的 A[0..i−1]'], ['pivot', '目前的 best'], ['compare', '正在看的 A[i]']]);
    const player = new V.Player(fig, (f) => { r1(f); r2(f); });
    const size = () => (V.narrow() ? 6 : 8);
    const run = (d) => player.load(maxFrames(d));
    const randomData = () => Array.from({ length: size() }, () => V.rand(1, 60));
    player.extra.append(
      V.button('換一組隨機數字', () => run(randomData())),
      V.button('最大的在最前面', () => run(randomData().sort((x, y) => y - x))),
      V.button('一個比一個大', () => run(randomData().sort((x, y) => x - y))),
    );
    run([23, 8, 41, 17, 56, 32, 9, 44].slice(0, size()));
  }

  /* ================================================================== */
  /* ch02-insertion-invariant：插入排序的迴圈不變量                        */
  /* ================================================================== */
  function insertionInvFrames(input) {
    const a = input.slice(), n = a.length, orig = input.slice(), F = [];
    const snap = (o) => F.push({ arr: a.slice(), ...o });
    const green = (hi, extra) => {
      const s = {};
      for (let k = 0; k <= hi; k++) s[k] = 'sorted';
      return Object.assign(s, extra || {});
    };
    const invText = (i) => `A[0..${i - 1}] = ${listText(a.slice(0, i))}，正是原本前 ${i} 個數 ${orig.slice(0, i).join('、')} 排好的樣子 ✓`;
    const moving = '搬移的途中，左邊這一段會暫時被打亂；不變量不需要每一刻都成立，只要在每一輪「開始前」成立就好。';
    snap({
      line: 1, states: {}, phase: '目標',
      inv: '不變量：每一輪開始前，A[0..i−1] 由原本的前 i 個數組成，而且已經由小到大排好。',
      msg: `插入排序的迴圈不變量是：「每一輪開始前，左邊的 A[0..i−1] 正好是原本的前 i 個數，而且已經排好。」綠色的區域就是這一段，我們一起看它怎麼一路成立到最後。`,
    });
    for (let i = 1; i < n; i++) {
      snap({
        line: 3, states: green(i - 1), marks: { [i]: 'i' }, phase: i === 1 ? '初始化' : '維持',
        inv: invText(i),
        msg: i === 1
          ? `初始化：i = 1 時，左邊的 A[0..0] = [${a[0]}] 只有一個數字。它就是原本的第一個數，而一個數字自己就算是排好的，所以不變量一開始就成立。`
          : `第 ${i} 輪開始前（i = ${i}）：綠色的 A[0..${i - 1}] = ${listText(a.slice(0, i))} 由原本前 ${i} 個數組成，而且已經排好，不變量成立。`,
      });
      const key = a[i];
      let j = i - 1, pos = i;
      snap({ line: 4, states: green(i - 1, { [i]: 'key' }), phase: '維持', inv: invText(i), msg: `拿起 key = A[${i}] = ${key}，讓 j 從 ${j} 開始往左找，準備在排好的那一段裡替它找一個位置。` });
      while (j >= 0 && a[j] > key) {
        snap({ line: 6, states: green(i, { [pos]: 'key', [j]: 'compare' }), phase: '搬移中', inv: moving, msg: `A[${j}] = ${a[j]} 比 key = ${key} 大，請它往右挪一格。` });
        a[j + 1] = a[j];
        a[j] = key;
        pos = j;
        j--;
        snap({ line: 7, states: green(i, { [pos]: 'key', [pos + 1]: 'swap' }), phase: '搬移中', inv: moving, msg: `${a[pos + 1]} 挪到了位置 ${pos + 1}，key 也跟著往左靠近一格。` });
      }
      const why = j < 0 ? `key = ${key} 一路走到了最前面，它比左邊所有的數都小。` : `A[${j}] = ${a[j]} 沒有比 key = ${key} 大，停下來。`;
      snap({
        line: 9, states: green(i, { [pos]: 'key' }), phase: '維持',
        inv: `A[0..${i}] = ${listText(a.slice(0, i + 1))}，是原本前 ${i + 1} 個數排好的樣子 ✓`,
        msg: `${why}把 ${key} 放在位置 ${pos}。現在 A[0..${i}] 是原本前 ${i + 1} 個數排好的樣子，下一輪開始前不變量依然成立，這就是「維持」。`,
      });
    }
    snap({
      line: 10, states: green(n - 1), phase: '終止',
      inv: `i = ${n}：A[0..${n - 1}] = ${listText(a)}，是原本全部 ${n} 個數排好的樣子 ✓`,
      msg: `終止：i 變成 n = ${n} 時迴圈結束。把 i = ${n} 代入不變量，就得到「A[0..${n - 1}]，也就是整個陣列，由原本的 ${n} 個數組成，而且排好了」。這正是排序問題要求的輸出。`,
    });
    return F;
  }

  function setupInsertionInvariant(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.1rem';
    stage.append(box);
    const r1 = V.cells(box);
    const r2 = invariantPanel(stage);
    V.legend(fig, [['sorted', '不變量說的那一段 A[0..i−1]'], ['key', '手上的 key'], ['compare', '正在比較'], ['swap', '剛剛往右挪']]);
    const player = new V.Player(fig, (f) => { r1(f); r2(f); });
    const size = () => (V.narrow() ? 5 : 7);
    const run = (d) => player.load(insertionInvFrames(d));
    const randomData = () => Array.from({ length: size() }, () => V.rand(1, 60));
    player.extra.append(
      V.button('換一組隨機數字', () => run(randomData())),
      V.button('已經排好的情況', () => run(randomData().sort((x, y) => x - y))),
      V.button('完全反過來的情況', () => run(randomData().sort((x, y) => y - x))),
    );
    run([31, 12, 45, 7, 26, 50, 19].slice(0, size()));
  }

  /* ================================================================== */
  /* ch02-cost-count：RAM 模型，數一數每一行執行了幾次                      */
  /* ================================================================== */
  const COST_ROWS = [
    ['第 2 行', 'for 的檢查'],
    ['第 3 行', 'key = a[i]'],
    ['第 4 行', 'j = i - 1'],
    ['第 5 行', 'while 的檢查'],
    ['第 6 行', 'a[j + 1] = a[j]'],
    ['第 7 行', 'j -= 1'],
    ['第 8 行', 'a[j + 1] = key'],
  ];

  /** 只數次數、不記錄過程：給「最好／最壞情況」比較用。 */
  function costCounts(input) {
    const a = input.slice(), n = a.length, cnt = [0, 0, 0, 0, 0, 0, 0];
    for (let i = 1; i < n; i++) {
      cnt[0]++; cnt[1]++; cnt[2]++;
      const key = a[i];
      let j = i - 1;
      for (;;) {
        cnt[3]++;
        if (!(j >= 0 && a[j] > key)) break;
        a[j + 1] = a[j];
        j--;
        cnt[4]++; cnt[5]++;
      }
      a[j + 1] = key;
      cnt[6]++;
    }
    cnt[0]++;
    return cnt;
  }

  function costFrames(input) {
    const a = input.slice(), n = a.length, F = [], cnt = [0, 0, 0, 0, 0, 0, 0];
    const green = (hi, extra) => {
      const s = {};
      for (let k = 0; k <= hi; k++) s[k] = 'sorted';
      return Object.assign(s, extra || {});
    };
    const snap = (rows, o) => {
      const mstates = {};
      rows.forEach((r) => { mstates[`${r},0`] = 'active'; mstates[`${r},1`] = 'changed'; });
      if (rows.length) mstates[`${COST_ROWS.length},1`] = 'changed';
      const grid = COST_ROWS.map((r, k) => [r[1], cnt[k]]).concat([['每一行的成本都當作 1', sum(cnt)]]);
      F.push({ arr: a.slice(), grid, mstates, ...o });
    };
    snap([], {
      line: 1, cellStates: {},
      msg: `用 RAM 模型來數步驟：假設每一行程式執行一次，都花固定的時間（這裡簡單當作 1）。這樣只要數清楚每一行「被執行了幾次」，加起來就是總步數。這個實例有 n = ${n} 個數字。`,
    });
    for (let i = 1; i < n; i++) {
      cnt[0]++;
      snap([0], { line: 2, cellStates: green(i - 1), msg: `第 2 行：檢查 i = ${i} ≤ n − 1 = ${n - 1}，成立，進入第 ${i} 輪。第 2 行目前執行了 ${cnt[0]} 次。` });
      const key = a[i];
      let j = i - 1, pos = i, t = 0;
      cnt[1]++; cnt[2]++;
      snap([1, 2], { line: 3, cellStates: green(i - 1, { [i]: 'key' }), msg: `第 3、4 行：拿起 key = ${key}，讓 j = ${j}。這兩行每一輪都剛好執行一次，不管輸入長什麼樣子。` });
      for (;;) {
        cnt[3]++;
        t++;
        const go = j >= 0 && a[j] > key;
        const look = j >= 0 ? { [j]: 'compare' } : {};
        let m;
        if (j < 0) m = `第 5 行：j = −1，已經走到最前面了，條件不成立，離開 while。這最後一次「不成立」的檢查也要算一步。`;
        else if (go) m = `第 5 行：A[${j}] = ${a[j]} 比 key = ${key} 大，條件成立，要再搬一次。第 5 行目前執行了 ${cnt[3]} 次。`;
        else m = `第 5 行：A[${j}] = ${a[j]} 沒有比 key = ${key} 大，條件不成立，離開 while。這最後一次「不成立」的檢查也要算一步。`;
        snap([3], { line: 5, cellStates: green(i, { [pos]: 'key', ...look }), msg: m });
        if (!go) break;
        a[j + 1] = a[j];
        a[j] = key;
        pos = j;
        j--;
        cnt[4]++; cnt[5]++;
        snap([4, 5], { line: 6, cellStates: green(i, { [pos]: 'key', [pos + 1]: 'swap' }), msg: `第 6、7 行：把 ${a[pos + 1]} 往右搬一格，j 變成 ${j < 0 ? '−' + (-j) : j}。這兩行要執行幾次，取決於 key 得往左走多遠。` });
      }
      cnt[6]++;
      snap([6], { line: 8, cellStates: green(i), msg: `第 8 行：把 key = ${key} 放進位置 ${pos}。這一輪第 5 行一共檢查了 ${t} 次，我們把它記成 t${sub(i)} = ${t}。` });
    }
    cnt[0]++;
    snap([0], { line: 2, cellStates: green(n - 1), msg: `第 2 行：i = ${n} 已經超過 n − 1 = ${n - 1}，迴圈結束。這最後一次失敗的檢查也算，所以第 2 行一共執行了 n = ${n} 次。` });
    const ascending = [], descending = [];
    for (let k = 0; k < n; k++) { ascending.push(k); descending.push(n - k); }
    const best = sum(costCounts(ascending)), worst = sum(costCounts(descending));
    snap([], {
      line: 0, cellStates: green(n - 1),
      msg: `完成！這個實例一共執行了 ${sum(cnt)} 步。同樣是 n = ${n}，已經排好的輸入只要 ${best} 步（最好情況），完全反過來的輸入要 ${worst} 步（最壞情況）。差別全部來自第 5～7 行：內層迴圈要跑幾次，取決於輸入長什麼樣子。`,
    });
    return F;
  }

  function setupCostCount(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const box = V.el('div');
    box.style.cssText = 'display:flex;gap:6px;overflow-x:auto;padding:0.3rem 0.1rem 0.6rem';
    const tableBox = V.el('div', 'matrix');
    stage.append(box, tableBox);
    const r1 = V.cells(box);
    const r2 = V.matrix(tableBox, { rowLabels: COST_ROWS.map((r) => r[0]).concat(['合計']), colLabels: ['這一行在做什麼', '執行次數'], corner: '行號' });
    V.legend(fig, [['key', '手上的 key'], ['compare', '正在比較'], ['swap', '剛剛往右搬'], ['changed', '剛剛加一的次數']]);
    const player = new V.Player(fig, (f) => {
      r1({ arr: f.arr, states: f.cellStates });
      r2({ grid: f.grid, states: f.mstates });
    });
    const size = () => (V.narrow() ? 5 : 7);
    const run = (d) => player.load(costFrames(d));
    const randomData = () => Array.from({ length: size() }, () => V.rand(1, 60));
    player.extra.append(
      V.button('換一組隨機數字', () => run(randomData())),
      V.button('最好情況：已經排好', () => run(randomData().sort((x, y) => x - y))),
      V.button('最壞情況：完全反過來', () => run(randomData().sort((x, y) => y - x))),
    );
    run([24, 9, 37, 15, 8, 42, 30].slice(0, size()));
  }

  /* ================================================================== */
  /* ch02-recursion-tree：合併排序的遞迴樹                                 */
  /* ================================================================== */
  function levelSizes(n) {
    const levels = [];
    let cur = [n];
    while (cur.length) {
      levels.push(cur);
      const next = [];
      cur.forEach((s) => { if (s > 1) next.push(Math.ceil(s / 2), Math.floor(s / 2)); });
      cur = next;
    }
    return levels;
  }
  const nodeCost = (s) => (s > 1 ? s : 1);

  function rtBuild(size, depth, maxDepth, cur) {
    const node = { label: String(size), sub: `花 ${nodeCost(size)}`, cls: cur < 0 ? 'done' : depth === cur ? 'current' : 'visited' };
    if (size > 1 && depth < maxDepth) node.children = [rtBuild(Math.ceil(size / 2), depth + 1, maxDepth, cur), rtBuild(Math.floor(size / 2), depth + 1, maxDepth, cur)];
    return node;
  }

  /** 把一層的大小整理成「2 個大小 3、2 個大小 2」以及「2 × 3 + 2 × 2」。 */
  function describeLevel(sizes) {
    const counts = new Map();
    sizes.forEach((s) => counts.set(s, (counts.get(s) || 0) + 1));
    const keys = [...counts.keys()].sort((x, y) => y - x);
    const words = keys.map((s) => `${counts.get(s)} 個大小 ${s} 的子問題`).join('、');
    const terms = keys.map((s) => (counts.get(s) === 1 ? `${nodeCost(s)}` : `${counts.get(s)} × ${nodeCost(s)}`));
    return { words, expr: terms.join(' + ') };
  }

  function rtFrames(n) {
    const levels = levelSizes(n), D = levels.length - 1, F = [];
    const costs = levels.map((ls) => sum(ls.map(nodeCost)));
    const T = sum(costs);
    const pow2 = (n & (n - 1)) === 0;
    F.push({
      tree: rtBuild(n, 0, 0, 0), line: n > 1 ? 1 : 2,
      msg: n === 1 ? '只有 1 個數字時不用再切，直接回傳，花 1 步：T(1) = 1。' : `要排好 n = ${n} 個數字，合併排序會切成兩半、各自排好，再花大約 ${n} 步把兩半合併。寫成遞迴式就是 T(${n}) = T(${Math.ceil(n / 2)}) + T(${Math.floor(n / 2)}) + ${n}。圓圈裡是子問題的大小，底下的小字是它「自己這一層」要花的步數。`,
    });
    for (let d = 1; d <= D; d++) {
      const sizes = levels[d];
      const allLeaves = sizes.every((s) => s === 1);
      const { words, expr } = describeLevel(sizes);
      const how = allLeaves
        ? '它們都只剩 1 個數字，不用再切，在第 2、3 行直接回傳，每個花 1 步。'
        : sizes.some((s) => s === 1)
          ? '大小 1 的直接回傳、花 1 步；其他的子問題合併時，要花和自己大小一樣多的步數。'
          : '每個子問題合併時，要花和自己大小一樣多的步數。';
      F.push({
        tree: rtBuild(n, 0, d, d), line: allLeaves ? 2 : 5,
        msg: `往下展開第 ${d} 層：這一層有 ${words}。${how}這一層加起來是 ${expr} = ${costs[d]}。`,
      });
    }
    const tail = pow2
      ? `n 是 2 的次方時，總共有 log₂ n + 1 = ${D + 1} 層，每一層剛好都是 n = ${n}，所以 T(n) = n log₂ n + n = ${T}。它成長的速度是 Θ(n log n)。`
      : `n 不是 2 的次方時，每一層最多是 n = ${n}，層數是 ⌈log₂ n⌉ + 1 = ${D + 1}，所以 T(n) 依然是 Θ(n log n) 的等級。`;
    F.push({ tree: rtBuild(n, 0, D, -1), line: 7, msg: `全部展開了，一共 ${D + 1} 層。把每一層的總和加起來：${costs.join(' + ')} = ${T}，這就是 T(${n})。${tail}` });
    return F;
  }

  function setupRecursionTree(fig) {
    const player = V.mount(fig, (stage) => V.tree(stage, { label: '合併排序的遞迴樹', gapX: 40, gapY: 70 }), [['current', '剛剛展開的這一層'], ['visited', '已經展開的層'], ['done', '全部加總完成']]);
    const options = V.narrow() ? [4, 6, 8] : [4, 6, 8, 11, 16];
    const sel = select(options.map((k) => [k, `n = ${k}`]), 8);
    sel.addEventListener('change', () => player.load(rtFrames(+sel.value)));
    player.extra.append(V.field('資料量', sel));
    player.load(rtFrames(8));
  }

  /* ================================================================== */
  /* ch03-bounds：O、Ω、Θ 的證人 c 與 n₀                                  */
  /* ================================================================== */
  const lg2 = (n) => Math.log2(n);
  // cls = [指數的底數 a, 多項式次方 b, log 的次方 k, 領頭係數]：函數大約是 係數 · aⁿ · nᵇ · (log n)ᵏ
  // exact：f 只有領頭那一項（沒有更小的項）。f 的其他項都是正的，所以常數剛好等於領頭係數時，答案可以直接判斷。
  const B_FUNCS = {
    f: [
      { label: '3n² + 5n + 20', v: (n) => 3 * n * n + 5 * n + 20, cls: [1, 2, 0, 3] },
      { label: 'n(n + 1) / 2', v: (n) => (n * (n + 1)) / 2, cls: [1, 2, 0, 0.5] },
      { label: '50n + 300', v: (n) => 50 * n + 300, cls: [1, 1, 0, 50] },
      { label: '4n log₂ n + 10', v: (n) => 4 * n * lg2(n) + 10, cls: [1, 1, 1, 4] },
      { label: '10√n', v: (n) => 10 * Math.sqrt(n), cls: [1, 0.5, 0, 10], exact: true },
      { label: 'n³ / 6', v: (n) => (n * n * n) / 6, cls: [1, 3, 0, 1 / 6], lead: '1/6', exact: true },
      { label: '2ⁿ', v: (n) => 2 ** n, ln: (n) => n * Math.LN2, cls: [2, 0, 0, 1], exact: true },
    ],
    g: [
      { label: '1', v: () => 1, cls: [1, 0, 0, 1] },
      { label: 'log₂ n', v: (n) => lg2(n), cls: [1, 0, 1, 1] },
      { label: '√n', v: (n) => Math.sqrt(n), cls: [1, 0.5, 0, 1] },
      { label: 'n', v: (n) => n, cls: [1, 1, 0, 1] },
      { label: 'n log₂ n', v: (n) => n * lg2(n), cls: [1, 1, 1, 1] },
      { label: 'n²', v: (n) => n * n, cls: [1, 2, 0, 1] },
      { label: 'n³', v: (n) => n * n * n, cls: [1, 3, 0, 1] },
      { label: '2ⁿ', v: (n) => 2 ** n, ln: (n) => n * Math.LN2, cls: [2, 0, 0, 1] },
    ],
  };
  const C_VALUES = [0.01, 0.02, 0.05, 0.1, 0.2, 0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 20, 28, 50, 100, 200, 500, 1000];
  const fmtC = (c) => (Number.isInteger(c) ? group3(c) : String(c));
  const fmtN = (n) => (n < 1e7 ? group3(n) : `約 10${sup(Math.round(Math.log10(n)))}`);

  const lnOf = (fn, n) => (fn.ln ? fn.ln(n) : Math.log(fn.v(n)));
  /** k1 · fn1(n) ≤ k2 · fn2(n)？數字太大時改用對數比較。 */
  function le(fn1, k1, fn2, k2, n) {
    const x = k1 * fn1.v(n), y = k2 * fn2.v(n);
    if (Number.isFinite(x) && Number.isFinite(y)) return x <= y;
    return Math.log(k1) + lnOf(fn1, n) <= Math.log(k2) + lnOf(fn2, n);
  }
  /**
   * 回傳一個 test(n)：這個 n 讓不等式成立嗎？
   * 常數剛好等於領頭係數時（例如 4n log₂ n + 10 和 4 · n log₂ n），差別只在很小的項，
   * n 很大時浮點數會把它們吃掉，所以直接用「f 的其他項都是正的」來判斷，不靠數值。
   */
  function makeTest(F, G, mode, c, c1) {
    const same = classCmp(F.cls, G.cls) === 0, L = F.cls[3] / G.cls[3];
    const upperK = c, lowerK = mode === 'Omega' ? c : c1;
    const upper = same && upperK === L ? () => !!F.exact : (n) => le(F, 1, G, upperK, n);
    const lower = same && lowerK === L ? () => true : (n) => le(G, lowerK, F, 1, n);
    if (mode === 'O') return upper;
    if (mode === 'Omega') return lower;
    return (n) => lower(n) && upper(n);
  }

  // 檢查的 n：1 到 2,000 每一個整數都看，之後每次放大 5%，一路看到 10¹⁵。
  const SCAN = (() => {
    const pts = [];
    for (let n = 1; n <= 2000; n++) pts.push(n);
    let x = 2000;
    while (x < 1e15) { x = Math.min(1e15, Math.floor(x * 1.05) + 1); pts.push(x); }
    return pts;
  })();

  /** n0：從這裡開始一直成立；failFrom：從這裡開始一直不成立。在 10¹⁵ 之內找不到就是 null。 */
  function scanBound(test) {
    let lastFail = -1, lastHold = -1;
    for (let k = 0; k < SCAN.length; k++) { if (test(SCAN[k])) lastHold = k; else lastFail = k; }
    const end = SCAN.length - 1;
    const refine = (k, want) => {
      let lo = SCAN[k], hi = SCAN[k + 1];
      while (hi - lo > 1) {
        const mid = Math.floor((lo + hi) / 2);
        if (test(mid) === want) hi = mid; else lo = mid;
      }
      return hi;
    };
    return {
      n0: lastFail === -1 ? 1 : lastFail === end ? null : refine(lastFail, true),
      failFrom: lastHold === -1 ? 1 : lastHold === end ? null : refine(lastHold, false),
    };
  }

  function classCmp(a, b) {
    for (let k = 0; k < 3; k++) if (a[k] !== b[k]) return a[k] < b[k] ? -1 : 1;
    return 0;
  }

  /** 純函式：算出 n₀ 與說明文字。 */
  function boundsReport(fi, gi, mode, c, c1, N) {
    const F = B_FUNCS.f[fi], G = B_FUNCS.g[gi];
    const fl = F.label, gl = G.label, cs = fmtC(c), c1s = fmtC(c1);
    const cmp = classCmp(F.cls, G.cls), L = F.cls[3] / G.cls[3], Ls = F.lead || fmtC(L);
    const test = makeTest(F, G, mode, c, c1);
    const scan = scanBound(test);
    let theory; // 'yes'：一定找得到 n₀；'no'：不可能；'tie'：常數剛好等於領頭係數，要看比較小的項
    if (mode === 'O') theory = cmp < 0 || (cmp === 0 && c > L) ? 'yes' : cmp > 0 || c < L ? 'no' : 'tie';
    else if (mode === 'Omega') theory = cmp > 0 || (cmp === 0 && c < L) ? 'yes' : cmp < 0 || c > L ? 'no' : 'tie';
    else theory = cmp !== 0 || c1 > L || c < L ? 'no' : c1 < L && c > L ? 'yes' : 'tie';

    const symName = mode === 'O' ? 'O' : mode === 'Omega' ? 'Ω' : 'Θ';
    const sym = `${fl} = ${symName}(${gl})`;
    const rel = mode === 'O' ? `${fl} ≤ ${cs} · ${gl}` : mode === 'Omega' ? `${fl} ≥ ${cs} · ${gl}` : `${c1s} · ${gl} ≤ ${fl} ≤ ${cs} · ${gl}`;
    const consts = mode === 'Theta' ? `c₁ = ${c1s}、c₂ = ${cs}` : `c = ${cs}`;

    const okMsg = (n0) => {
      const pair = mode === 'Theta' ? `(c₁, c₂, n₀) = (${c1s}, ${cs}, ${fmtN(n0)})` : `(c, n₀) = (${cs}, ${fmtN(n0)})`;
      let m = `${consts} 時，從 n₀ = ${fmtN(n0)} 開始，${rel} 就一直成立（綠色區域）。所以 ${pair} 是一組「證人」，說明了 ${sym}。`;
      m += n0 > 1 ? 'n₀ 之前不成立（紅色區域）也沒關係，定義只在乎夠大的 n。' : '這一組常數從 n = 1 就成立了。';
      if (n0 > N) m += '目前的 n₀ 在畫面的右邊，把「n 的範圍」調大一點就看得到。';
      return m;
    };
    const failTail = (ff) => {
      if (ff == null) return `以目前的 ${consts} 來說，這一天要到 10¹⁵ 之後才會來，但它終究會來。`;
      return `以目前的 ${consts} 來說，從 n = ${fmtN(ff)} 開始就一直不成立了${ff > N ? '（在畫面的右邊）' : '（紅色區域）'}。`;
    };

    let ok, n0 = null, msg;
    if (theory === 'yes') {
      ok = true;
      if (scan.n0 != null) { n0 = scan.n0; msg = okMsg(n0); }
      else {
        let why;
        if (mode === 'O') why = cmp < 0 ? `${gl} 成長得比 ${fl} 快` : `兩者是同一個等級，而 c = ${cs} 比 f 的領頭係數 ${Ls} 大`;
        else if (mode === 'Omega') why = cmp > 0 ? `${fl} 成長得比 ${gl} 快` : `兩者是同一個等級，而 c = ${cs} 比 f 的領頭係數 ${Ls} 小`;
        else why = `兩者是同一個等級，而且 f 的領頭係數 ${Ls} 落在 c₁ 和 c₂ 之間`;
        msg = `理論上一定找得到 n₀，因為${/^[A-Za-z0-9√]/.test(why) ? ' ' : ''}${why}；只是在 ${consts} 時，n₀ 比 10¹⁵ 還大，畫面放不下。所以 ${sym} 依然成立。`;
      }
    } else if (theory === 'no') {
      ok = false;
      if (mode === 'O') {
        msg = cmp > 0
          ? `${fl} 成長得比 ${gl} 快：不管 c 選多大，總有一天 f(n) 會超過 c · g(n)，所以 ${fl} 不是 O(${gl})。${failTail(scan.failFrom)}`
          : `兩者是同一個等級，但 f 的領頭係數是 ${Ls}，比 c = ${cs} 大，所以夠大的 n 都會讓 f(n) 超過 ${cs} · ${gl}。${failTail(scan.failFrom)}把 c 調到比 ${Ls} 大試試看：只要 c 選對，${fl} 確實是 O(${gl})。`;
      } else if (mode === 'Omega') {
        msg = cmp < 0
          ? `${fl} 成長得比 ${gl} 慢：不管 c 選得多小（只要大於 0），總有一天 c · g(n) 會超過 f(n)，所以 ${fl} 不是 Ω(${gl})。${failTail(scan.failFrom)}`
          : `兩者是同一個等級，但 c = ${cs} 比 f 的領頭係數 ${Ls} 大，所以夠大的 n 都會讓 ${cs} · ${gl} 超過 f(n)。${failTail(scan.failFrom)}把 c 調到比 ${Ls} 小試試看：只要 c 選對，${fl} 確實是 Ω(${gl})。`;
      } else if (cmp !== 0) {
        msg = `${fl} 和 ${gl} 不是同一個等級（f 成長得比較${cmp > 0 ? '快' : '慢'}），所以不管 c₁、c₂ 怎麼選，都不可能把 f 一直夾在中間：${fl} 不是 Θ(${gl})。`;
      } else {
        const which = c1 > c ? 'c₁ 比 c₂ 還大，中間根本沒有空間' : c1 > L ? `c₁ = ${c1s} 太大了` : `c₂ = ${cs} 太小了`;
        msg = `兩者是同一個等級，f 的領頭係數是 ${Ls}。要把 f 夾在中間，需要 c₁ < ${Ls} < c₂（剛好相等時要看後面比較小的項）；目前 ${which}。${failTail(scan.failFrom)}`;
      }
    } else {
      // 常數剛好等於領頭係數：交給數值檢查（後面比較小的項決定成不成立）
      ok = scan.n0 != null;
      if (ok) { n0 = scan.n0; msg = okMsg(n0) + `（這裡的常數剛好等於 f 的領頭係數 ${Ls}，能不能成立要看後面比較小的項，這一次剛好可以。）`; }
      else msg = `常數剛好等於 f 的領頭係數 ${Ls}，這時候要看後面比較小的項：在這裡它們讓 f(n) 永遠比 ${cs} · ${gl} 多出一點點，所以不管 n 多大都不成立。把 ${mode === 'Theta' ? 'c₂' : 'c'} 往上多調一格，就找得到 n₀ 了。`;
    }
    return { ok, n0, msg, test };
  }

  /** 縱軸刻度用的精簡寫法。 */
  function compact(v) {
    if (v === 0) return '0';
    const a = Math.abs(v);
    if (a < 1) return String(Math.round(v * 100) / 100);
    if (a < 1e4) return group3(Math.round(v));
    if (a < 1e8) return `${round1(v / 1e4)}萬`;
    if (a < 1e12) return `${round1(v / 1e8)}億`;
    return `10${sup(Math.round(Math.log10(a)))}`;
  }

  function drawBounds(svg, st) {
    const { F, G, mode, c, c1, N, logScale, n0, test } = st;
    const W = 560, H = 300, PL = 54, PR = 78, PT = 16, PB = 34;
    const xs = [];
    if (N <= 300) for (let n = 1; n <= N; n++) xs.push(n);
    else for (let k = 0; k <= 300; k++) xs.push(1 + ((N - 1) * k) / 300);
    const series = [{ fn: F, k: 1, name: 'f(n)', style: 'stroke:var(--c-key);stroke-width:3' }];
    series.push({ fn: G, k: c, name: `${fmtC(c)} · g(n)`, style: 'stroke:var(--c-pivot);stroke-width:2.5;stroke-dasharray:7 5' });
    if (mode === 'Theta') series.push({ fn: G, k: c1, name: `${fmtC(c1)} · g(n)`, style: 'stroke:var(--c-current);stroke-width:2.5;stroke-dasharray:3 4' });

    let useLog = logScale;
    const raw = series.map((s) => xs.map((x) => s.k * s.fn.v(x)));
    if (!useLog && raw.some((ys) => ys.some((y) => !Number.isFinite(y) || y > 1e300))) useLog = true;
    const val = (s, x) => (useLog ? (Math.log(s.k) + lnOf(s.fn, x)) / Math.LN10 : s.k * s.fn.v(x));
    const pts = series.map((s) => xs.map((x) => val(s, x)));
    const finite = pts.flat().filter(Number.isFinite);
    let ymin = useLog ? Math.floor(Math.min(...finite)) : 0;
    let ymax = Math.max(...finite);
    let ystep = 1;
    if (useLog) { ymin = Math.max(ymin, Math.ceil(ymax) - 30); ymax = Math.ceil(ymax); }
    else {
      // 好讀的刻度：每格是 1、2、5 乘上 10 的次方
      const raw = Math.max(ymax, 1e-9) / 4, p10 = 10 ** Math.floor(Math.log10(raw)), m = raw / p10;
      ystep = (m <= 1 ? 1 : m <= 2 ? 2 : m <= 5 ? 5 : 10) * p10;
      ymax = Math.ceil((ymax * 1.02) / ystep) * ystep;
    }
    if (!(ymax > ymin)) ymax = ymin + 1;
    const px = (x) => PL + ((x - 1) / Math.max(1, N - 1)) * (W - PL - PR);
    const py = (y) => PT + (1 - (Math.max(ymin, Math.min(ymax, Number.isFinite(y) ? y : ymin)) - ymin) / (ymax - ymin)) * (H - PT - PB);

    svg.replaceChildren();
    const g = (attrs) => V.svg('g', attrs || {}, svg);
    const text = (parent, x, y, s, attrs) => { const t = V.svg('text', { x, y, ...(attrs || {}) }, parent); t.textContent = s; return t; };

    // 成立／不成立的區域
    const bands = g();
    const step = N <= 1000 ? 1 : Math.ceil(N / 1000);
    let runStart = null, runKind = null;
    const flush = (end) => {
      if (runKind == null) return;
      const x1 = Math.max(PL, px(runStart - step / 2)), x2 = Math.min(W - PR, px(end + step / 2));
      const color = runKind === 'good' ? 'fill:var(--c-good);opacity:0.2' : 'fill:var(--c-bad);opacity:0.15';
      V.svg('rect', { x: x1, y: PT, width: Math.max(0, x2 - x1), height: H - PT - PB, style: color }, bands);
    };
    for (let n = 1; n <= N; n += step) {
      const ok = test(n);
      const kind = !ok ? 'bad' : n0 != null && n >= n0 ? 'good' : null;
      if (kind !== runKind) { flush(n - step); runStart = n; runKind = kind; }
    }
    flush(N);

    // 座標軸與刻度
    const axes = g({ style: 'stroke:var(--line-strong);stroke-width:1' });
    V.svg('line', { x1: PL, y1: H - PB, x2: W - PR, y2: H - PB }, axes);
    V.svg('line', { x1: PL, y1: PT, x2: PL, y2: H - PB }, axes);
    const labels = g({ style: 'fill:var(--muted);font-size:11px' });
    const xt = [...new Set([1, Math.round(N / 4), Math.round(N / 2), Math.round((3 * N) / 4), N])];
    xt.forEach((x) => {
      V.svg('line', { x1: px(x), y1: H - PB, x2: px(x), y2: H - PB + 4 }, axes);
      text(labels, px(x), H - PB + 17, group3(x), { 'text-anchor': 'middle' });
    });
    text(labels, W - PR + 8, H - PB + 4, 'n');
    if (useLog) {
      const span = ymax - ymin, every = Math.max(1, Math.ceil(span / 5));
      for (let k = Math.ceil(ymin); k <= ymax; k += every) {
        V.svg('line', { x1: PL - 4, y1: py(k), x2: PL, y2: py(k) }, axes);
        text(labels, PL - 7, py(k) + 4, `10${sup(k)}`, { 'text-anchor': 'end' });
      }
    } else {
      for (let y = 0; y <= ymax + ystep / 2; y += ystep) {
        V.svg('line', { x1: PL - 4, y1: py(y), x2: PL, y2: py(y) }, axes);
        text(labels, PL - 7, py(y) + 4, compact(y), { 'text-anchor': 'end' });
      }
    }
    if (useLog && !logScale) text(labels, PL + 6, PT + 12, '數字太大，自動改用對數刻度');

    // n₀ 的位置
    if (n0 != null && n0 <= N) {
      const x = px(n0);
      V.svg('line', { x1: x, y1: PT, x2: x, y2: H - PB, style: 'stroke:var(--ink);stroke-width:1.2;stroke-dasharray:4 4' }, svg);
      text(svg, Math.min(x + 5, W - PR - 40), PT + 26, `n₀ = ${group3(n0)}`, { style: 'fill:var(--ink);font-size:12px;font-weight:700' });
    }

    // 曲線與右端的名字
    const ends = [];
    series.forEach((s, k) => {
      const d = xs.map((x, i) => `${i ? 'L' : 'M'}${px(x).toFixed(1)},${py(pts[k][i]).toFixed(1)}`).join(' ');
      V.svg('path', { d, style: `fill:none;${s.style}` }, svg);
      ends.push({ y: py(pts[k][xs.length - 1]), name: s.name });
    });
    ends.sort((p, q) => p.y - q.y);
    for (let k = 1; k < ends.length; k++) if (ends[k].y - ends[k - 1].y < 14) ends[k].y = ends[k - 1].y + 14;
    ends.forEach((e) => text(svg, W - PR + 6, Math.min(H - PB, e.y + 4), e.name, { style: 'fill:var(--ink);font-size:11.5px' }));
  }

  function setupBounds(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msg = messageOf(fig);
    const selF = select(B_FUNCS.f.map((x, k) => [k, x.label]), 0);
    const selG = select(B_FUNCS.g.map((x, k) => [k, x.label]), 5);
    const selMode = select([['O', 'O：f(n) ≤ c · g(n)'], ['Omega', 'Ω：f(n) ≥ c · g(n)'], ['Theta', 'Θ：c₁ · g(n) ≤ f(n) ≤ c₂ · g(n)']], 'O');
    const selN = select([[10, '1～10'], [20, '1～20'], [50, '1～50'], [100, '1～100'], [1000, '1～1,000']], 20);
    const selScale = select([['lin', '一般刻度'], ['log', '對數刻度']], 'lin');
    const slider = (c) => {
      const s = V.el('input');
      s.type = 'range';
      s.min = '0';
      s.max = String(C_VALUES.length - 1);
      s.step = '1';
      s.value = String(C_VALUES.indexOf(c));
      return s;
    };
    const sC = slider(4), sC1 = slider(1);
    const oC = V.el('output'), oC1 = V.el('output');
    [oC, oC1].forEach((o) => { o.style.cssText = 'min-width:2.6em;font-weight:700;color:var(--ink)'; });
    const fC = V.field('c', sC);
    fC.append(oC);
    const fC1 = V.field('c₁（下方）', sC1);
    fC1.append(oC1);
    const row1 = flexRow(), row2 = flexRow();
    row1.append(V.field('f(n)', selF), V.field('g(n)', selG), V.field('關係', selMode));
    row2.append(fC, fC1, V.field('n 的範圍', selN), V.field('縱軸', selScale));
    const svg = V.svg('svg', { viewBox: '0 0 560 300', role: 'img', 'aria-label': 'f(n) 與 c·g(n) 兩條曲線，綠色區域表示從 n₀ 開始不等式一直成立' });
    svg.style.cssText = 'display:block;width:100%;height:auto;margin-top:0.3rem';
    const legend = V.el('ul', 'viz-legend');
    const item = (style, label) => {
      const li = V.el('li');
      const sw = V.el('span');
      sw.style.cssText = `display:inline-block;width:1.4rem;height:0;border-top:3px ${style};vertical-align:middle`;
      li.append(sw, document.createTextNode(label));
      return li;
    };
    const swatch = (cls, label) => { const li = V.el('li'); li.append(V.el('span', 'swatch ' + cls), document.createTextNode(label)); return li; };
    legend.append(item('solid var(--c-key)', 'f(n)'), item('dashed var(--c-pivot)', 'c · g(n)（Θ 時是 c₂）'), item('dotted var(--c-current)', 'c₁ · g(n)（只有 Θ）'), swatch('good', '從 n₀ 開始一直成立'), swatch('bad', '不成立的 n'));
    stage.replaceChildren(row1, row2, svg, legend);

    const update = () => {
      const fi = +selF.value, gi = +selG.value, mode = selMode.value, N = +selN.value;
      const c = C_VALUES[+sC.value], c1 = C_VALUES[+sC1.value];
      fC1.style.display = mode === 'Theta' ? '' : 'none';
      fC.firstChild.textContent = mode === 'Theta' ? 'c₂（上方）' : 'c';
      oC.textContent = fmtC(c);
      oC1.textContent = fmtC(c1);
      const rep = boundsReport(fi, gi, mode, c, c1, N);
      drawBounds(svg, { F: B_FUNCS.f[fi], G: B_FUNCS.g[gi], mode, c, c1, N, logScale: selScale.value === 'log', n0: rep.n0, test: rep.test });
      msg.textContent = rep.msg;
    };
    [selF, selG, selMode, selN, selScale].forEach((s) => s.addEventListener('change', update));
    [sC, sC1].forEach((s) => s.addEventListener('input', update));
    const preset = (fi, gi, mode, c, c1, N) => () => {
      selF.value = String(fi); selG.value = String(gi); selMode.value = mode; selN.value = String(N);
      sC.value = String(C_VALUES.indexOf(c)); sC1.value = String(C_VALUES.indexOf(c1));
      update();
    };
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.button('3n² + 5n + 20 = O(n²)', preset(0, 5, 'O', 4, 1, 20)),
      V.button('n³ / 6 不是 O(n²)', preset(5, 5, 'O', 10, 1, 100)),
      V.button('2ⁿ 終究會追過 n³', preset(6, 6, 'Omega', 1, 1, 20)),
      V.button('用 Θ 夾住 4n log₂ n + 10', preset(3, 4, 'Theta', 5, 4, 20)),
    );
    msg.after(extra);
    update();
  }

  /* ------------------------------------------------------------------ */
  /* 註冊（第三個參數是離線檢查用的 selftest）                            */
  /* ------------------------------------------------------------------ */
  V.register('ch01-sorter', setupSorter, () => [
    sorterFrames([5, 2, 9, 1, 7], 'select'), sorterFrames([3, 2, 1], 'onepass'), sorterFrames([1, 2, 5, 4], 'onepass'),
    sorterFrames([4], 'select'), sorterFrames([4], 'onepass'), sorterFrames([2, 2, 1], 'select'),
  ]);
  V.register('ch01-race', setupRace, () => [1, 10, 100, 1000].map((b) => [10, 35, 20000, 700000, 2300000, 23000000, 1e9].map((n) => ({ msg: raceReport(n, b) }))));
  V.register('ch02-invariant-max', setupInvariantMax, () => [maxFrames([23, 8, 41, 17, 56, 32, 9, 44]), maxFrames([9, 3, 3]), maxFrames([5])]);
  V.register('ch02-insertion-invariant', setupInsertionInvariant, () => [insertionInvFrames([31, 12, 45, 7, 26, 50, 19]), insertionInvFrames([3, 3, 1]), insertionInvFrames([1, 2, 3]), insertionInvFrames([7])]);
  V.register('ch02-cost-count', setupCostCount, () => [costFrames([24, 9, 37, 15, 8, 42, 30]), costFrames([1, 2, 3, 4]), costFrames([4, 3, 2, 1]), costFrames([5])]);
  V.register('ch02-recursion-tree', setupRecursionTree, () => [1, 2, 4, 6, 8, 11, 16].map(rtFrames));
  V.register('ch03-bounds', setupBounds, () => {
    const lists = [];
    ['O', 'Omega', 'Theta'].forEach((mode) => {
      [[4, 1], [0.5, 0.25], [1000, 0.01], [3, 3], [50, 4]].forEach(([c, c1]) => {
        const frames = [];
        B_FUNCS.f.forEach((_, fi) => B_FUNCS.g.forEach((__, gi) => frames.push({ msg: boundsReport(fi, gi, mode, c, c1, 20).msg })));
        lists.push(frames);
      });
    });
    return lists;
  });
})();
