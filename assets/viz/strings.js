/*
 * 第 32 章 字串比對：互動圖解
 *   ch32-match        樸素法與 KMP：自己輸入文字和樣式，一邊比對一邊數比較次數
 *   ch32-prefix       一格一格建出 KMP 的 π 表（前綴函數）
 *   ch32-rabin-karp   Rabin–Karp：滾動雜湊與假警報
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                         */
  /* ------------------------------------------------------------------ */
  const chars = (text, max) => Array.from(String(text).replace(/\s+/g, '')).slice(0, max);
  const word = (arr) => arr.join('');
  const STATS_STYLE = 'margin:0.55rem 0 0;font-size:0.88rem;color:var(--muted, #6b7285);font-variant-numeric:tabular-nums;min-height:1.5em';
  const textInput = (value, maxLength) => {
    const input = V.el('input');
    input.type = 'text';
    input.value = value;
    input.maxLength = maxLength;
    input.spellcheck = false;
    input.setAttribute('autocomplete', 'off');
    return input;
  };
  const select = (options, value) => {
    const s = V.el('select');
    options.forEach(([v, label]) => { const o = V.el('option', null, label); o.value = String(v); s.append(o); });
    s.value = String(value);
    return s;
  };

  /** π[k]：P[0..k] 裡「既是開頭、也是結尾」（不含整段自己）的最長長度。 */
  function prefixTable(P) {
    const pi = P.length ? [0] : [];
    let k = 0;
    for (let i = 1; i < P.length; i++) {
      while (k > 0 && P[i] !== P[k]) k = pi[k - 1];
      if (P[i] === P[k]) k++;
      pi.push(k);
    }
    return pi;
  }

  function naiveCount(T, P) {
    let count = 0;
    for (let s = 0; s + P.length <= T.length; s++) {
      for (let j = 0; j < P.length; j++) {
        count++;
        if (T[s + j] !== P[j]) break;
      }
    }
    return count;
  }

  /** 把「樣式放在起點 s」畫成兩排格子需要的資料。o.good：前幾個字已經對上；o.at / o.atState：正在比的那一格。 */
  function alignView(T, P, s, o, count, found) {
    const n = T.length, m = P.length;
    const tStates = {}, pStates = {}, tMarks = {}, pMarks = {}, pCells = [], pIdx = [];
    found.forEach((f) => { tMarks[f] = '找到'; });
    for (let i = 0; i < n; i++) {
      const k = i - s;
      const inside = s >= 0 && k >= 0 && k < m;
      pCells.push(inside ? P[k] : '');
      pIdx.push(inside ? String(k) : '');
      if (!inside) pStates[i] = 'dim';
      else if (o.pi) pMarks[i] = `π=${o.pi[k]}`;
    }
    if (s >= 0) {
      for (let k = 0; k < (o.good || 0); k++) { tStates[s + k] = 'good'; pStates[s + k] = 'good'; }
      if (o.at != null) { tStates[s + o.at] = o.atState; pStates[s + o.at] = o.atState; }
      if (o.full) for (let k = 0; k < m; k++) { tStates[s + k] = 'found'; pStates[s + k] = 'found'; }
    }
    return { T, pCells, pIdx, tStates, pStates, tMarks, pMarks, count, found: found.slice(), line: o.line, msg: o.msg };
  }

  /* ------------------------------------------------------------------ */
  /* 1. 樸素法與 KMP                                                      */
  /* ------------------------------------------------------------------ */
  function badInput(T, P) {
    if (!P.length) return '樣式是空的。請在「樣式」欄輸入至少一個字。';
    if (!T.length) return '文字是空的。請在「文字」欄輸入一些字。';
    if (P.length > T.length) return `樣式有 ${P.length} 個字，比文字的 ${T.length} 個字還長，不可能找到。換一個短一點的樣式吧。`;
    return '';
  }

  // 程式碼行號（頁面上第二段 Python）：1 def naive_search、3 for s、4 j = 0、5 while 比較、6 j += 1、8 找到
  function naiveFrames(T, P) {
    const n = T.length, m = P.length, F = [], found = [];
    let count = 0;
    const snap = (s, o) => F.push(alignView(T, P, s, o, count, found));
    const bad = badInput(T, P);
    if (bad) { snap(-1, { line: 0, msg: bad }); return F; }
    snap(0, { line: 1, msg: `上面一排是文字 T（${n} 個字），下面一排是要找的樣式 P（${m} 個字）。樸素的方法很老實：把 P 放到每一個可能的起點上，從左到右一個字一個字比。` });
    for (let s = 0; s <= n - m; s++) {
      let j = 0;
      while (j < m) {
        count++;
        const ok = T[s + j] === P[j];
        const where = j === 0 ? `把樣式放到起點 ${s}。` : `起點 ${s}：`;
        let msg;
        if (ok) msg = `${where}T[${s + j}] = 「${T[s + j]}」和 P[${j}] = 「${P[j]}」一樣，${j === m - 1 ? '這是最後一個字了。' : '繼續比下一個字。'}`;
        else msg = `${where}T[${s + j}] = 「${T[s + j]}」和 P[${j}] = 「${P[j]}」不一樣，這個起點不行。` + (j > 0 ? `前面辛苦對上的 ${j} 個字也只好放棄，樣式往右移一格，從頭再比。` : '樣式往右移一格。');
        snap(s, { line: ok ? 6 : 5, good: j, at: j, atState: ok ? 'good' : 'bad', msg });
        if (!ok) break;
        j++;
      }
      if (j === m) {
        found.push(s);
        snap(s, { line: 8, full: true, msg: `全部 ${m} 個字都對上了，在位置 ${s} 找到一次！接著還是把樣式往右移一格，繼續找下一個。` });
      }
    }
    const where = found.length ? `在位置 ${found.join('、')} 找到樣式。` : '沒有找到樣式。';
    snap(-1, { line: 0, msg: `樸素法比完了：一共比較了 ${count} 次，${where}最壞的情況下，它要比大約 (n − m + 1) × m = ${(n - m + 1) * m} 次。同一組資料換成 KMP，只需要比 ${kmpCount(T, P)} 次，切換上面的選單看看。` });
    return F;
  }

  // 程式碼行號（頁面上第一段 Python）：1 def kmp_search、2 準備 π、4 for i、5 while 不一樣、6 q = pi[q - 1]、7 if 一樣、8 q += 1、10 找到、11 q = pi[q - 1]
  function kmpFrames(T, P) {
    const n = T.length, m = P.length, F = [], found = [];
    const pi = prefixTable(P);
    let count = 0;
    const snap = (s, o) => F.push(alignView(T, P, s, { ...o, pi }, count, found));
    const bad = badInput(T, P);
    if (bad) { snap(-1, { line: 0, msg: bad }); return F; }
    snap(0, { line: 2, msg: `KMP 先替樣式準備一張「π 表」，寫在樣式下方。π[k] 的意思是：只看樣式的前 k + 1 個字，「開頭和結尾一樣」的片段最長有多長。比對失敗時，就靠它決定樣式要往右滑多遠，而文字的指標 i 永遠不後退。` });
    let q = 0, stopped = false;
    for (let i = 0; i < n && !stopped; i++) {
      for (;;) {
        if (i - q > n - m) { stopped = true; break; }
        count++;
        const s = i - q;
        if (T[i] === P[q]) {
          q++;
          snap(s, { line: 8, good: q - 1, at: q - 1, atState: 'good', msg: `T[${i}] = 「${T[i]}」和 P[${q - 1}] = 「${P[q - 1]}」一樣，已經連續對上 ${q} 個字。${q < m ? 'i 往右走一格。' : ''}` });
          break;
        }
        if (q === 0) {
          snap(s, { line: 7, good: 0, at: 0, atState: 'bad', msg: `T[${i}] = 「${T[i]}」和 P[0] = 「${P[0]}」不一樣。一個字都還沒對上，樣式直接往右移一格，i 也往前走。` });
          break;
        }
        const k = pi[q - 1];
        snap(s, {
          line: 5, good: q, at: q, atState: 'bad',
          msg: `T[${i}] = 「${T[i]}」和 P[${q}] = 「${P[q]}」不一樣。不過前面已經對上的「${word(P.slice(0, q))}」裡，開頭和結尾相同的最長長度是 π[${q - 1}] = ${k}，` +
            (k ? `所以可以把樣式往右滑，讓開頭的 ${k} 個字直接對齊剛剛的結尾，這 ${k} 個字不用重新比。` : '沒有可以保留的部分，樣式要整個滑過去，從 T[' + i + '] 開始重新對。'),
        });
        q = k;
        if (i - q <= n - m) {
          snap(i - q, { line: 6, good: q, msg: `樣式滑到起點 ${i - q}。${q ? `前 ${q} 個字「${word(P.slice(0, q))}」已經保證對上了，` : ''}接下來拿 T[${i}] 和 P[${q}] 比較，i 一步都沒有後退。` });
        }
      }
      if (!stopped && q === m) {
        const s = i - m + 1;
        found.push(s);
        snap(s, { line: 10, full: true, msg: `連續對上 ${m} 個字，在位置 ${s} 找到一次！` });
        q = pi[m - 1];
        if (i + 1 < n && i + 1 - q <= n - m) {
          snap(i + 1 - q, { line: 11, good: q, msg: `為了繼續找下一個（有可能和這一次重疊），讓 q = π[${m - 1}] = ${q}：樣式滑到起點 ${i + 1 - q}，${q ? `保留已經對上的 ${q} 個字。` : '從頭開始比。'}` });
        }
      }
    }
    const where = found.length ? `在位置 ${found.join('、')} 找到樣式。` : '沒有找到樣式。';
    const early = stopped ? '（最後樣式再往右滑就會超出文字的尾巴，不可能再找到，所以提早結束。）' : '';
    snap(-1, { line: 0, msg: `KMP 比完了：一共比較了 ${count} 次，${where}${early}同一組資料，樸素法要比 ${naiveCount(T, P)} 次。KMP 的文字指標 i 從來不後退，所以比較次數最多大約 2n = ${2 * n} 次。` });
    return F;
  }

  function kmpCount(T, P) {
    const F = kmpFrames(T, P);
    return F[F.length - 1].count;
  }

  function setupMatch(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const rowT = V.el('div'), rowP = V.el('div'), stats = V.el('p');
    stats.setAttribute('style', STATS_STYLE);
    stage.replaceChildren(rowT, rowP, stats);
    V.legend(fig, [['compare', '正在比較'], ['good', '這個字對上了'], ['bad', '這個字不一樣'], ['found', '找到一次完整的樣式']]);
    const drawT = V.cells(rowT), drawP = V.cells(rowP);
    const player = new V.Player(fig, (f) => {
      drawT({ cells: f.T, states: f.tStates, marks: f.tMarks });
      drawP({ cells: f.pCells, states: f.pStates, marks: f.pMarks, indexLabels: f.pIdx });
      stats.textContent = `比較次數：${f.count}` + (f.found.length ? `　找到的位置：${f.found.join('、')}` : '');
    });

    // 頁面上依序有兩段 Python：第一段是 KMP，第二段是樸素法，一次只顯示目前選的那一段。
    // 播放器把圖解裡所有的 <li> 接成一串來數行號，所以樸素法的行號要加上第一段的行數。
    const codes = Array.from(fig.querySelectorAll('ol.code'));
    const firstLen = codes.length > 1 ? codes[0].querySelectorAll('li').length : 0;
    const showCode = (mode) => codes.forEach((ol, k) => {
      ol.style.display = codes.length > 1 && (k === 0) !== (mode === 'kmp') ? 'none' : '';
    });
    const shifted = (F) => F.map((f) => ({ ...f, line: f.line ? f.line + firstLen : 0 }));

    const maxT = V.narrow() ? 14 : 20;
    const it = textInput('abaabaababaab', maxT), ip = textInput('abaab', 8);
    const mode = select([['kmp', 'KMP'], ['naive', '樸素法']], 'kmp');
    const run = () => {
      const T = chars(it.value, maxT), P = chars(ip.value, 8);
      it.value = word(T);
      ip.value = word(P);
      showCode(mode.value);
      player.load(mode.value === 'kmp' ? kmpFrames(T, P) : shifted(naiveFrames(T, P)));
    };
    [it, ip, mode].forEach((x) => x.addEventListener('change', run));
    const set = (t, p) => { it.value = t; ip.value = p; run(); };
    player.extra.append(
      V.field('演算法', mode), V.field('文字', it), V.field('樣式', ip),
      V.button('換一組隨機文字', () => {
        const n = V.narrow() ? 12 : 16;
        const t = Array.from({ length: n }, () => (Math.random() < 0.6 ? 'a' : 'b')).join('');
        const s = V.rand(0, n - 5);
        set(t, t.slice(s, s + V.rand(3, 5)));
      }),
      V.button('樸素法的最壞情況', () => set('a'.repeat(V.narrow() ? 11 : 15) + 'b', 'aaab')),
      V.button('會重疊的樣式', () => set('abababababab', 'abab')),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 2. 建立 π 表                                                         */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（頁面上的 Python）：1 def prefix_function、2 pi = [0] * len(p)、3 k = 0、4 for i、5 while 不一樣、6 k = pi[k - 1]、7 if 一樣、8 k += 1、9 pi[i] = k
  function prefixFrames(P) {
    const m = P.length, pi = P.map(() => null), F = [];
    const snap = (o) => {
      const ps = {}, pm = {}, qs = {};
      (o.hl || []).forEach((t) => { ps[t] = 'visited'; });
      (o.cmp || []).forEach((t) => { ps[t] = o.cmpState; });
      if (o.i != null) pm[o.i] = 'i';
      if (o.k != null) pm[o.k] = pm[o.k] ? pm[o.k] + ' k' : 'k';
      if (o.set != null) qs[o.set] = 'changed';
      F.push({ P: P.slice(), pi: pi.slice(), pStates: ps, pMarks: pm, qStates: qs, line: o.line, msg: o.msg });
    };
    const range = (lo, hi) => { const r = []; for (let t = lo; t < hi; t++) r.push(t); return r; };
    const border = (len, end) => range(0, len).concat(range(end - len + 1, end + 1)); // 開頭 len 個字＋結束在 end 的 len 個字
    if (!m) { snap({ line: 0, msg: '樣式是空的。請輸入至少一個字。' }); return F; }
    snap({ line: 1, msg: `π[i] 的意思是：只看樣式的前 i + 1 個字，找一段「既是開頭、也是結尾」的片段（不能是整段自己），它最長有多長。我們會從左到右，一格一格把下面那排 π 填好。` });
    pi[0] = 0;
    snap({ line: 2, set: 0, msg: `只有一個字「${P[0]}」的時候，找不到比自己短、又同時是開頭和結尾的片段，所以 π[0] = 0。另外用 k 記住「目前最長的相同前後綴長度」，一開始 k = 0。` });
    let k = 0;
    for (let i = 1; i < m; i++) {
      while (k > 0 && P[i] !== P[k]) {
        snap({
          line: 5, i, k, hl: border(k, i - 1), cmp: [i, k], cmpState: 'bad',
          msg: `前面的「${word(P.slice(0, k))}」既是開頭也是結尾，想把它延長一個字，要比較 P[${i}] = 「${P[i]}」和 P[${k}] = 「${P[k]}」。兩個不一樣，延長失敗。`,
        });
        const old = k;
        k = pi[k - 1];
        snap({
          line: 6, i, k, hl: k ? border(k, i - 1) : [],
          msg: `退一步，改試比較短的候選：長度 π[${old - 1}] = ${k}。` +
            (k ? `「${word(P.slice(0, k))}」是「${word(P.slice(0, old))}」的結尾，所以它也是剛剛那段的結尾，可以拿來試試看。` : '已經沒有更短的候選了，只能從長度 0 重新開始。'),
        });
      }
      if (P[i] === P[k]) {
        k++;
        pi[i] = k;
        snap({
          line: 9, i, k: k - 1, hl: border(k, i), cmp: [i, k - 1], cmpState: 'good', set: i,
          msg: `比較 P[${i}] = 「${P[i]}」和 P[${k - 1}] = 「${P[k - 1]}」：一樣！相同的前後綴可以延長成 ${k} 個字「${word(P.slice(0, k))}」，所以 π[${i}] = ${k}。`,
        });
      } else {
        pi[i] = 0;
        snap({
          line: 9, i, k: 0, cmp: [i, 0], cmpState: 'bad', set: i,
          msg: `比較 P[${i}] = 「${P[i]}」和 P[0] = 「${P[0]}」：不一樣，而且已經沒有更短的候選，所以 π[${i}] = 0。`,
        });
      }
    }
    snap({ line: 0, msg: `π 表完成了：[${pi.join(', ')}]。看看 k 的變化：每一輪最多加 1，每次往回退至少減 1，而 k 不會小於 0，所以「退」的總次數不會超過「加」的總次數，整張表只要 O(m) 的時間。` });
    return F;
  }

  function setupPrefix(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const rowP = V.el('div'), rowPi = V.el('div');
    stage.replaceChildren(rowP, rowPi);
    V.legend(fig, [['visited', '相同的開頭與結尾'], ['good', '比較的結果一樣'], ['bad', '比較的結果不一樣'], ['changed', '剛剛填好的 π 值']]);
    const drawP = V.cells(rowP), drawPi = V.cells(rowPi);
    const player = new V.Player(fig, (f) => {
      drawP({ cells: f.P, states: f.pStates, marks: f.pMarks });
      drawPi({ cells: f.pi, states: f.qStates, indexLabels: f.P.map((_, k) => `π[${k}]`) });
    });
    const max = V.narrow() ? 10 : 14;
    const ip = textInput('abcabdabcabc', max);
    const run = () => {
      const P = chars(ip.value, max);
      ip.value = word(P);
      player.load(prefixFrames(P));
    };
    ip.addEventListener('change', run);
    const set = (p) => { ip.value = p; run(); };
    player.extra.append(
      V.field('樣式', ip),
      V.button('換一個隨機樣式', () => set(Array.from({ length: V.narrow() ? 9 : 12 }, () => 'ab'[V.rand(0, 1)]).join(''))),
      V.button('全部一樣', () => set('aaaaaaa')),
      V.button('需要退好幾次', () => set('aabaaabaaac')),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 3. Rabin–Karp                                                       */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（頁面上的 Python）：1 def rabin_karp、5 h、8 p 的指紋、9 第一個視窗的指紋、11 if p == t（逐字確認）、12 找到、14 滑動
  function rkFrames(T, P, q) {
    const n = T.length, m = P.length, F = [], found = [];
    const hashes = {};
    let count = 0, spurious = 0, t = 0, p = 0;
    const snap = (s, o) => {
      const tStates = {}, pStates = {}, pCells = [];
      for (let i = 0; i < n; i++) {
        const k = i - s;
        const inside = s >= 0 && k >= 0 && k < m;
        pCells.push(inside ? P[k] : '');
        if (!inside) pStates[i] = 'dim';
      }
      if (s >= 0) for (let k = 0; k < m; k++) { tStates[s + k] = o.win || 'compare'; if (o.win) pStates[s + k] = o.win; }
      Object.entries(o.chars || {}).forEach(([k, st]) => { tStates[s + +k] = st; pStates[s + +k] = st; });
      const tMarks = {};
      Object.keys(hashes).forEach((k) => { tMarks[k] = String(hashes[k]); });
      found.forEach((f) => { tMarks[f] = `${hashes[f]} 找到`; });
      F.push({ T, pCells, tStates, pStates, tMarks, p, t, count, spurious, found: found.slice(), line: o.line, msg: o.msg });
    };
    if (!m || !n || m > n) {
      snap(-1, { line: 0, msg: !m ? '樣式是空的，請輸入至少一個數字。' : !n ? '文字是空的，請輸入一些數字。' : `樣式有 ${m} 位，比文字的 ${n} 位還長，不可能找到。` });
      return F;
    }
    const pval = parseInt(word(P), 10);
    p = pval % q;
    let h = 1;
    for (let k = 1; k < m; k++) h = (h * 10) % q;
    snap(0, { line: 1, win: 'visited', msg: `我們把每一段 ${m} 個數字，直接看成一個 ${m} 位數，再除以 q = ${q} 取餘數，當作它的「指紋」（雜湊值）。指紋不同，內容一定不同；指紋相同，內容才「可能」相同。` });
    snap(0, { line: 8, win: 'visited', msg: `樣式 ${word(P)} 看成整數 ${pval}，${pval} mod ${q} = ${p}，這是樣式的指紋 p。另外先算好 h = 10 的 ${m - 1} 次方 mod ${q} = ${h}，等一下滑動視窗時會用到。` });
    const w0 = parseInt(word(T.slice(0, m)), 10);
    t = w0 % q;
    hashes[0] = t;
    snap(0, { line: 9, msg: `文字最前面的 ${m} 個數字是 ${word(T.slice(0, m))}，${w0} mod ${q} = ${t}。這是起點 0 的指紋，寫在那一格的下方。` });
    for (let s = 0; s <= n - m; s++) {
      if (t !== p) {
        snap(s, { line: 11, msg: `起點 ${s}：指紋 t = ${t}，和樣式的指紋 p = ${p} 不一樣，所以這裡一定不是答案，一個字都不用比，直接跳過。` });
      } else {
        const marks = {};
        let j = 0;
        while (j < m) {
          count++;
          if (T[s + j] !== P[j]) { marks[j] = 'bad'; break; }
          marks[j] = 'good';
          j++;
        }
        if (j === m) {
          found.push(s);
          snap(s, { line: 12, win: 'found', msg: `起點 ${s}：指紋 ${t} 和 p = ${p} 一樣！指紋相同只代表「可能」，所以要逐字確認：${m} 個數字全部相同，真的找到了。` });
        } else {
          spurious++;
          snap(s, { line: 11, chars: marks, msg: `起點 ${s}：指紋 ${t} 和 p = ${p} 一樣，可是逐字比對時，第 ${j + 1} 個數字 ${T[s + j]} 和 ${P[j]} 不同。這是一次「假警報」（spurious hit）：${word(T.slice(s, s + m))} 和 ${word(P)} 剛好除以 ${q} 的餘數相同。` });
        }
      }
      if (s < n - m) {
        const out = +T[s], inn = +T[s + m];
        const t2 = (((10 * (t - out * h)) % q + q) % q + inn) % q;
        const win = parseInt(word(T.slice(s + 1, s + 1 + m)), 10);
        t = t2;
        hashes[s + 1] = t;
        snap(s + 1, {
          line: 14, win: 'visited',
          msg: `滑到起點 ${s + 1}：去掉最左邊的 ${out}、補上右邊的 ${inn}。新的指紋 = (10 × (${hashes[s]} − ${out} × ${h}) + ${inn}) mod ${q} = ${t2}。只用了幾次加減乘，不必把 ${m} 個數字重新算一遍。（驗算：${win} mod ${q} 也是 ${win % q}。）`,
        });
      }
    }
    const where = found.length ? `（位置 ${found.join('、')}）` : '';
    snap(-1, { line: 0, msg: `完成了！一共檢查了 ${n - m + 1} 個起點，真正找到 ${found.length} 次${where}，假警報 ${spurious} 次，逐字比對了 ${count} 次。q 越大，兩段不同的數字撞在一起的機會就越小；實務上會選一個很大的質數。` });
    return F;
  }

  function setupRabinKarp(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const rowT = V.el('div'), rowP = V.el('div'), stats = V.el('p');
    stats.setAttribute('style', STATS_STYLE);
    stage.replaceChildren(rowT, rowP, stats);
    V.legend(fig, [['compare', '目前的視窗'], ['visited', '剛滑過來的視窗'], ['found', '真的找到'], ['bad', '假警報：逐字比對時發現不同']]);
    const drawT = V.cells(rowT), drawP = V.cells(rowP);
    const player = new V.Player(fig, (f) => {
      drawT({ cells: f.T, states: f.tStates, marks: f.tMarks });
      drawP({ cells: f.pCells, states: f.pStates, index: false });
      stats.textContent = `樣式的指紋 p = ${f.p}　目前視窗的指紋 t = ${f.t}　逐字比對 ${f.count} 次　假警報 ${f.spurious} 次`;
    });
    const maxT = V.narrow() ? 12 : 18;
    const digits = (s, max) => Array.from(String(s).replace(/\D+/g, '')).slice(0, max);
    const it = textInput('2718281828459045', maxT), ip = textInput('18', 5);
    const iq = select([[3, '3'], [7, '7'], [11, '11'], [13, '13'], [101, '101']], 11);
    const run = () => {
      const T = digits(it.value, maxT), P = digits(ip.value, 5);
      it.value = word(T);
      ip.value = word(P);
      player.load(rkFrames(T, P, +iq.value));
    };
    [it, ip, iq].forEach((x) => x.addEventListener('change', run));
    const randomText = () => {
      const n = V.narrow() ? 12 : 16;
      const pat = Array.from({ length: V.rand(2, 3) }, () => V.rand(0, 9)).join('');
      const t = Array.from({ length: n }, () => V.rand(0, 9));
      const s = V.rand(0, n - pat.length);
      Array.from(pat).forEach((c, k) => { t[s + k] = c; });
      return [t.join(''), pat];
    };
    player.extra.append(
      V.field('文字（數字）', it), V.field('樣式', ip), V.field('模數 q', iq),
      V.button('換一組隨機數字', () => { const [t, p] = randomText(); it.value = t; ip.value = p; run(); }),
      V.button('多一點假警報（q = 3）', () => { iq.value = '3'; run(); }),
    );
    run();
  }

  const sample = (s) => Array.from(s);
  V.register('ch32-match', setupMatch, () => [
    kmpFrames(sample('abaabaababaab'), sample('abaab')), naiveFrames(sample('abaabaababaab'), sample('abaab')),
    kmpFrames(sample('aaaaaaaaaaaaaaab'), sample('aaab')), naiveFrames(sample('aaaaaaaaaaaaaaab'), sample('aaab')),
    kmpFrames(sample('abababababab'), sample('abab')), kmpFrames(sample('abc'), sample('abcd')), naiveFrames([], sample('a')),
    kmpFrames(sample('xyz'), sample('q')), kmpFrames(sample('aaaa'), sample('a')),
  ]);
  V.register('ch32-prefix', setupPrefix, () => [prefixFrames(sample('abcabdabcabc')), prefixFrames(sample('aaaaaaa')), prefixFrames(sample('aabaaabaaac')), prefixFrames(sample('a')), prefixFrames([])]);
  V.register('ch32-rabin-karp', setupRabinKarp, () => [
    rkFrames(sample('2718281828459045'), sample('18'), 11), rkFrames(sample('2718281828459045'), sample('18'), 3), rkFrames(sample('4152698'), sample('26'), 11),
    rkFrames(sample('12'), sample('123'), 7), rkFrames(sample('0000'), sample('00'), 13), rkFrames(sample('5'), sample('5'), 101),
  ]);
})();
