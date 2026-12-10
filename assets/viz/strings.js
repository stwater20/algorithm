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
    found.forEach((f) => { tMarks[f] = V.L('找到', 'found', '発見'); });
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
  const foundText = (found) => (found.length
    ? V.L(`在位置 ${found.join('、')} 找到樣式。`, `The pattern was found at position${found.length === 1 ? '' : 's'} ${found.join(', ')}. `, `位置 ${found.join('、')} でパターンが見つかりました。`)
    : V.L('沒有找到樣式。', 'The pattern was not found. ', 'パターンは見つかりませんでした。'));

  function badInput(T, P) {
    if (!P.length) return V.L('樣式是空的。請在「樣式」欄輸入至少一個字。', 'The pattern is empty. Please type at least one character in the "Pattern" box.', 'パターンが空です。「パターン」の欄に 1 文字以上入力してください。');
    if (!T.length) return V.L('文字是空的。請在「文字」欄輸入一些字。', 'The text is empty. Please type a few characters in the "Text" box.', 'テキストが空です。「テキスト」の欄に何文字か入力してください。');
    if (P.length > T.length) {
      return V.L(`樣式有 ${P.length} 個字，比文字的 ${T.length} 個字還長，不可能找到。換一個短一點的樣式吧。`,
        `The pattern has ${P.length} characters, more than the ${T.length} in the text, so it can't possibly be found. Try a shorter pattern.`,
        `パターンは ${P.length} 文字で、テキストの ${T.length} 文字より長いので、見つかるはずがありません。もっと短いパターンにしてみましょう。`);
    }
    return '';
  }

  // 程式碼行號（頁面上第二段 Python）：1 def naive_search、3 for s、4 j = 0、5 while 比較、6 j += 1、8 找到
  function naiveFrames(T, P) {
    const n = T.length, m = P.length, F = [], found = [];
    let count = 0;
    const snap = (s, o) => F.push(alignView(T, P, s, o, count, found));
    const bad = badInput(T, P);
    if (bad) { snap(-1, { line: 0, msg: bad }); return F; }
    snap(0, { line: 1, msg: V.L(`上面一排是文字 T（${n} 個字），下面一排是要找的樣式 P（${m} 個字）。樸素的方法很老實：把 P 放到每一個可能的起點上，從左到右一個字一個字比。`,
      `The top row is the text T (${n} characters), and the bottom row is the pattern P we're looking for (${m} character${m === 1 ? '' : 's'}). The naive method is very straightforward: put P at every possible starting position and compare one character at a time, from left to right.`,
      `上の列がテキスト T（${n} 文字）、下の列が探したいパターン P（${m} 文字）です。素朴な方法はとても正直です：P をありうるすべての開始位置に置いて、左から右へ 1 文字ずつ比べていきます。`) });
    for (let s = 0; s <= n - m; s++) {
      let j = 0;
      while (j < m) {
        count++;
        const ok = T[s + j] === P[j];
        const where = j === 0 ? V.L(`把樣式放到起點 ${s}。`, `Place the pattern at position ${s}. `, `パターンを位置 ${s} に置きます。`) : V.L(`起點 ${s}：`, `Position ${s}: `, `位置 ${s}：`);
        let msg;
        if (ok) {
          msg = V.L(`${where}T[${s + j}] = 「${T[s + j]}」和 P[${j}] = 「${P[j]}」一樣，${j === m - 1 ? '這是最後一個字了。' : '繼續比下一個字。'}`,
            `${where}T[${s + j}] = "${T[s + j]}" matches P[${j}] = "${P[j]}"; ${j === m - 1 ? 'that was the last character.' : 'on to the next character.'}`,
            `${where}T[${s + j}] = 「${T[s + j]}」と P[${j}] = 「${P[j]}」は同じです。${j === m - 1 ? 'これが最後の文字です。' : '次の文字を比べます。'}`);
        } else {
          msg = V.L(`${where}T[${s + j}] = 「${T[s + j]}」和 P[${j}] = 「${P[j]}」不一樣，這個起點不行。`,
            `${where}T[${s + j}] = "${T[s + j]}" differs from P[${j}] = "${P[j]}", so this position doesn't work.`,
            `${where}T[${s + j}] = 「${T[s + j]}」と P[${j}] = 「${P[j]}」は違うので、この開始位置はだめです。`) +
            (j > 0 ? V.L(`前面辛苦對上的 ${j} 個字也只好放棄，樣式往右移一格，從頭再比。`,
              ` The ${j === 1 ? 'character' : `${j} characters`} we worked hard to match must be given up too; the pattern moves one step right and starts over.`,
              `せっかく一致した ${j} 文字もあきらめて、パターンを 1 つ右へずらし、最初から比べ直します。`)
              : V.L('樣式往右移一格。', ' The pattern moves one step to the right.', 'パターンを 1 つ右へずらします。'));
        }
        snap(s, { line: ok ? 6 : 5, good: j, at: j, atState: ok ? 'good' : 'bad', msg });
        if (!ok) break;
        j++;
      }
      if (j === m) {
        found.push(s);
        snap(s, { line: 8, full: true, msg: V.L(`全部 ${m} 個字都對上了，在位置 ${s} 找到一次！接著還是把樣式往右移一格，繼續找下一個。`,
          `${m === 1 ? 'The character matches' : `All ${m} characters match`}: found one at position ${s}! Even so, the pattern still moves one step right to keep looking for the next one.`,
          `${m} 文字すべてが一致し、位置 ${s} で 1 回見つかりました！ それでもパターンを 1 つ右へずらして、次を探し続けます。`) });
      }
    }
    const where = foundText(found);
    const kc = kmpCount(T, P);
    snap(-1, { line: 0, msg: V.L(`樸素法比完了：一共比較了 ${count} 次，${where}最壞的情況下，它要比大約 (n − m + 1) × m = ${(n - m + 1) * m} 次。同一組資料換成 KMP，只需要比 ${kc} 次，切換上面的選單看看。`,
      `The naive method is done, with ${count} comparisons in all. ${where}In the worst case it needs about (n − m + 1) × m = ${(n - m + 1) * m} comparisons. On the same data, KMP needs only ${kc}; switch the Algorithm menu and see for yourself.`,
      `素朴法が終わりました。比較は全部で ${count} 回です。${where}最悪の場合は約 (n − m + 1) × m = ${(n - m + 1) * m} 回の比較が必要です。同じデータで KMP なら ${kc} 回で済みます。「アルゴリズム」のメニューで切り替えてみてください。`) });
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
    snap(0, { line: 2, msg: V.L(`KMP 先替樣式準備一張「π 表」，寫在樣式下方。π[k] 的意思是：只看樣式的前 k + 1 個字，「開頭和結尾一樣」的片段最長有多長。比對失敗時，就靠它決定樣式要往右滑多遠，而文字的指標 i 永遠不後退。`,
      `First, KMP prepares a "π table" for the pattern, written under the pattern. π[k] means: looking only at the first k + 1 characters of the pattern, how long is the longest piece that is the same at the start and at the end? When a comparison fails, this table decides how far the pattern slides to the right, and the text pointer i never moves backward.`,
      `KMP はまず、パターン用の「π 表」を用意します（パターンの下に書いてあります）。π[k] は、パターンの先頭 k + 1 文字だけを見たとき、「先頭と末尾が同じ」になる部分の最長の長さです。比較に失敗したら、この表でパターンを右へどれだけずらすかを決めます。テキストの位置 i は決して後ろに戻りません。`) });
    let q = 0, stopped = false;
    for (let i = 0; i < n && !stopped; i++) {
      for (;;) {
        if (i - q > n - m) { stopped = true; break; }
        count++;
        const s = i - q;
        if (T[i] === P[q]) {
          q++;
          snap(s, {
            line: 8, good: q - 1, at: q - 1, atState: 'good',
            msg: V.L(`T[${i}] = 「${T[i]}」和 P[${q - 1}] = 「${P[q - 1]}」一樣，已經連續對上 ${q} 個字。${q < m ? 'i 往右走一格。' : ''}`,
              `T[${i}] = "${T[i]}" matches P[${q - 1}] = "${P[q - 1]}", so ${q === 1 ? '1 character matches' : `${q} characters in a row match`} now.${q < m ? ' i moves one step right.' : ''}`,
              `T[${i}] = 「${T[i]}」と P[${q - 1}] = 「${P[q - 1]}」は同じで、${q} 文字連続で一致しました。${q < m ? 'i を 1 つ右へ進めます。' : ''}`),
          });
          break;
        }
        if (q === 0) {
          snap(s, {
            line: 7, good: 0, at: 0, atState: 'bad',
            msg: V.L(`T[${i}] = 「${T[i]}」和 P[0] = 「${P[0]}」不一樣。一個字都還沒對上，樣式直接往右移一格，i 也往前走。`,
              `T[${i}] = "${T[i]}" differs from P[0] = "${P[0]}". Nothing has matched yet, so the pattern simply moves one step right, and i moves forward too.`,
              `T[${i}] = 「${T[i]}」と P[0] = 「${P[0]}」は違います。まだ 1 文字も一致していないので、パターンをそのまま 1 つ右へずらし、i も進めます。`),
          });
          break;
        }
        const k = pi[q - 1];
        snap(s, {
          line: 5, good: q, at: q, atState: 'bad',
          msg: V.L(`T[${i}] = 「${T[i]}」和 P[${q}] = 「${P[q]}」不一樣。不過前面已經對上的「${word(P.slice(0, q))}」裡，開頭和結尾相同的最長長度是 π[${q - 1}] = ${k}，`,
            `T[${i}] = "${T[i]}" differs from P[${q}] = "${P[q]}". But in the part that already matched, "${word(P.slice(0, q))}", the longest piece that is the same at the start and the end has length π[${q - 1}] = ${k}, `,
            `T[${i}] = 「${T[i]}」と P[${q}] = 「${P[q]}」は違います。でも、すでに一致した「${word(P.slice(0, q))}」の中で、先頭と末尾が同じになる最長の長さは π[${q - 1}] = ${k} です。`) +
            (k ? V.L(`所以可以把樣式往右滑，讓開頭的 ${k} 個字直接對齊剛剛的結尾，這 ${k} 個字不用重新比。`,
              `so we can slide the pattern right and line up its first ${k === 1 ? 'character' : `${k} characters`} with the end of what just matched; ${k === 1 ? 'that character doesn\'t' : `those ${k} characters don't`} need to be compared again.`,
              `そこでパターンを右へずらし、先頭の ${k} 文字をさっきの末尾にそのまま合わせます。この ${k} 文字は比べ直さなくてかまいません。`)
              : V.L('沒有可以保留的部分，樣式要整個滑過去，從 T[' + i + '] 開始重新對。',
                'so nothing can be kept: the pattern slides all the way past, and matching starts again from T[' + i + '].',
                '残せる部分がないので、パターンを丸ごとずらして T[' + i + '] から比べ直します。')),
        });
        q = k;
        if (i - q <= n - m) {
          snap(i - q, {
            line: 6, good: q,
            msg: V.L(`樣式滑到起點 ${i - q}。${q ? `前 ${q} 個字「${word(P.slice(0, q))}」已經保證對上了，` : ''}接下來拿 T[${i}] 和 P[${q}] 比較，i 一步都沒有後退。`,
              `The pattern slides to position ${i - q}. ${q ? (q === 1 ? `Its first character "${word(P.slice(0, q))}" is already guaranteed to match. ` : `Its first ${q} characters "${word(P.slice(0, q))}" are already guaranteed to match. `) : ''}Next we compare T[${i}] with P[${q}]; i hasn't moved back a single step.`,
              `パターンが位置 ${i - q} までずれました。${q ? `先頭の ${q} 文字「${word(P.slice(0, q))}」は一致が保証されているので、` : ''}次は T[${i}] と P[${q}] を比べます。i は一歩も戻っていません。`),
          });
        }
      }
      if (!stopped && q === m) {
        const s = i - m + 1;
        found.push(s);
        snap(s, { line: 10, full: true, msg: V.L(`連續對上 ${m} 個字，在位置 ${s} 找到一次！`, `${m === 1 ? 'The character matches' : `${m} characters in a row match`}: found one at position ${s}!`, `${m} 文字連続で一致し、位置 ${s} で 1 回見つかりました！`) });
        q = pi[m - 1];
        if (i + 1 < n && i + 1 - q <= n - m) {
          snap(i + 1 - q, {
            line: 11, good: q,
            msg: V.L(`為了繼續找下一個（有可能和這一次重疊），讓 q = π[${m - 1}] = ${q}：樣式滑到起點 ${i + 1 - q}，${q ? `保留已經對上的 ${q} 個字。` : '從頭開始比。'}`,
              `To keep looking for the next one (which might overlap this one), set q = π[${m - 1}] = ${q}: the pattern slides to position ${i + 1 - q}${q ? `, keeping the ${q === 1 ? 'character' : `${q} characters`} that already match.` : ' and starts comparing from its beginning.'}`,
              `次を探し続けるため（今回と重なっているかもしれません）、q = π[${m - 1}] = ${q} とします。パターンは位置 ${i + 1 - q} までずれ、${q ? `すでに一致している ${q} 文字はそのまま残します。` : '最初から比べ直します。'}`),
          });
        }
      }
    }
    const where = foundText(found);
    const early = stopped ? V.L('（最後樣式再往右滑就會超出文字的尾巴，不可能再找到，所以提早結束。）',
      '(Sliding the pattern any further would run past the end of the text, so no more matches are possible and we stopped early.) ',
      '（パターンをこれ以上右へずらすとテキストの末尾からはみ出し、もう見つかることはないので、早めに終わりました。）') : '';
    const nc = naiveCount(T, P);
    snap(-1, { line: 0, msg: V.L(`KMP 比完了：一共比較了 ${count} 次，${where}${early}同一組資料，樸素法要比 ${nc} 次。KMP 的文字指標 i 從來不後退，所以比較次數最多大約 2n = ${2 * n} 次。`,
      `KMP is done, with ${count} comparisons in all. ${where}${early}On the same data, the naive method needs ${nc}. KMP's text pointer i never moves backward, so it makes at most about 2n = ${2 * n} comparisons.`,
      `KMP が終わりました。比較は全部で ${count} 回です。${where}${early}同じデータで素朴法なら ${nc} 回必要です。KMP ではテキストの位置 i が決して戻らないので、比較回数は多くても約 2n = ${2 * n} 回です。`) });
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
    V.legend(fig, [
      ['compare', V.L('正在比較', 'Comparing now', '比較中')], ['good', V.L('這個字對上了', 'This character matches', 'この文字は一致')],
      ['bad', V.L('這個字不一樣', 'This character differs', 'この文字は不一致')], ['found', V.L('找到一次完整的樣式', 'A complete match', 'パターン全体が一致')],
    ]);
    const drawT = V.cells(rowT), drawP = V.cells(rowP);
    const player = new V.Player(fig, (f) => {
      drawT({ cells: f.T, states: f.tStates, marks: f.tMarks });
      drawP({ cells: f.pCells, states: f.pStates, marks: f.pMarks, indexLabels: f.pIdx });
      stats.textContent = V.L(`比較次數：${f.count}`, `Comparisons: ${f.count}`, `比較回数：${f.count}`) +
        (f.found.length ? V.L(`　找到的位置：${f.found.join('、')}`, ` · Found at: ${f.found.join(', ')}`, `　見つかった位置：${f.found.join('、')}`) : '');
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
    const mode = select([['kmp', 'KMP'], ['naive', V.L('樸素法', 'Naive method', '素朴法')]], 'kmp');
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
      V.field(V.L('演算法', 'Algorithm', 'アルゴリズム'), mode), V.field(V.L('文字', 'Text', 'テキスト'), it), V.field(V.L('樣式', 'Pattern', 'パターン'), ip),
      V.button(V.L('換一組隨機文字', 'Random text', 'ランダムなテキスト'), () => {
        const n = V.narrow() ? 12 : 16;
        const t = Array.from({ length: n }, () => (Math.random() < 0.6 ? 'a' : 'b')).join('');
        const s = V.rand(0, n - 5);
        set(t, t.slice(s, s + V.rand(3, 5)));
      }),
      V.button(V.L('樸素法的最壞情況', 'Worst case for the naive method', '素朴法の最悪ケース'), () => set('a'.repeat(V.narrow() ? 11 : 15) + 'b', 'aaab')),
      V.button(V.L('會重疊的樣式', 'Overlapping matches', '重なり合うパターン'), () => set('abababababab', 'abab')),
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
    if (!m) { snap({ line: 0, msg: V.L('樣式是空的。請輸入至少一個字。', 'The pattern is empty. Please type at least one character.', 'パターンが空です。1 文字以上入力してください。') }); return F; }
    snap({ line: 1, msg: V.L(`π[i] 的意思是：只看樣式的前 i + 1 個字，找一段「既是開頭、也是結尾」的片段（不能是整段自己），它最長有多長。我們會從左到右，一格一格把下面那排 π 填好。`,
      `π[i] means: looking only at the first i + 1 characters of the pattern, find a piece that is "both a beginning and an ending" (it can't be the whole thing), and ask how long it can be. We'll fill in the row of π values below, one box at a time, from left to right.`,
      `π[i] は、パターンの先頭 i + 1 文字だけを見たときに、「先頭でもあり末尾でもある」部分（全体そのものは除きます）の最長の長さです。下の列の π を、左から右へ 1 マスずつ埋めていきます。`) });
    pi[0] = 0;
    snap({ line: 2, set: 0, msg: V.L(`只有一個字「${P[0]}」的時候，找不到比自己短、又同時是開頭和結尾的片段，所以 π[0] = 0。另外用 k 記住「目前最長的相同前後綴長度」，一開始 k = 0。`,
      `With just one character, "${P[0]}", there's no piece shorter than the whole that is both a beginning and an ending, so π[0] = 0. We also use k to remember "the length of the longest matching prefix and suffix so far"; it starts at k = 0.`,
      `1 文字「${P[0]}」だけのときは、自分より短くて先頭でも末尾でもある部分はないので、π[0] = 0 です。また、「いまの最長の共通な接頭辞・接尾辞の長さ」を k で覚えておきます。最初は k = 0 です。`) });
    let k = 0;
    for (let i = 1; i < m; i++) {
      while (k > 0 && P[i] !== P[k]) {
        snap({
          line: 5, i, k, hl: border(k, i - 1), cmp: [i, k], cmpState: 'bad',
          msg: V.L(`前面的「${word(P.slice(0, k))}」既是開頭也是結尾，想把它延長一個字，要比較 P[${i}] = 「${P[i]}」和 P[${k}] = 「${P[k]}」。兩個不一樣，延長失敗。`,
            `The earlier "${word(P.slice(0, k))}" is both a beginning and an ending. To extend it by one character, compare P[${i}] = "${P[i]}" with P[${k}] = "${P[k]}". They differ, so it can't be extended.`,
            `前の「${word(P.slice(0, k))}」は先頭でも末尾でもあります。これを 1 文字のばすには、P[${i}] = 「${P[i]}」と P[${k}] = 「${P[k]}」を比べます。2 つは違うので、のばせません。`),
        });
        const old = k;
        k = pi[k - 1];
        snap({
          line: 6, i, k, hl: k ? border(k, i - 1) : [],
          msg: V.L(`退一步，改試比較短的候選：長度 π[${old - 1}] = ${k}。`, `Step back and try a shorter candidate: length π[${old - 1}] = ${k}.`, `一歩戻って、より短い候補を試します：長さ π[${old - 1}] = ${k}。`) +
            (k ? V.L(`「${word(P.slice(0, k))}」是「${word(P.slice(0, old))}」的結尾，所以它也是剛剛那段的結尾，可以拿來試試看。`,
              ` "${word(P.slice(0, k))}" is an ending of "${word(P.slice(0, old))}", so it is also an ending of the piece we just looked at, and it's worth a try.`,
              `「${word(P.slice(0, k))}」は「${word(P.slice(0, old))}」の末尾なので、さっきの部分の末尾でもあり、試してみる価値があります。`)
              : V.L('已經沒有更短的候選了，只能從長度 0 重新開始。', ' There are no shorter candidates left, so we have to start over from length 0.', 'もう短い候補はないので、長さ 0 からやり直すしかありません。')),
        });
      }
      if (P[i] === P[k]) {
        k++;
        pi[i] = k;
        snap({
          line: 9, i, k: k - 1, hl: border(k, i), cmp: [i, k - 1], cmpState: 'good', set: i,
          msg: V.L(`比較 P[${i}] = 「${P[i]}」和 P[${k - 1}] = 「${P[k - 1]}」：一樣！相同的前後綴可以延長成 ${k} 個字「${word(P.slice(0, k))}」，所以 π[${i}] = ${k}。`,
            `Compare P[${i}] = "${P[i]}" with P[${k - 1}] = "${P[k - 1]}": they're the same! The matching prefix and suffix grows to ${k === 1 ? '1 character' : `${k} characters`}, "${word(P.slice(0, k))}", so π[${i}] = ${k}.`,
            `P[${i}] = 「${P[i]}」と P[${k - 1}] = 「${P[k - 1]}」を比べます：同じです！ 共通な接頭辞・接尾辞が ${k} 文字の「${word(P.slice(0, k))}」までのびるので、π[${i}] = ${k} です。`),
        });
      } else {
        pi[i] = 0;
        snap({
          line: 9, i, k: 0, cmp: [i, 0], cmpState: 'bad', set: i,
          msg: V.L(`比較 P[${i}] = 「${P[i]}」和 P[0] = 「${P[0]}」：不一樣，而且已經沒有更短的候選，所以 π[${i}] = 0。`,
            `Compare P[${i}] = "${P[i]}" with P[0] = "${P[0]}": they differ, and there are no shorter candidates left, so π[${i}] = 0.`,
            `P[${i}] = 「${P[i]}」と P[0] = 「${P[0]}」を比べます：違います。もう短い候補もないので、π[${i}] = 0 です。`),
        });
      }
    }
    snap({ line: 0, msg: V.L(`π 表完成了：[${pi.join(', ')}]。看看 k 的變化：每一輪最多加 1，每次往回退至少減 1，而 k 不會小於 0，所以「退」的總次數不會超過「加」的總次數，整張表只要 O(m) 的時間。`,
      `The π table is complete: [${pi.join(', ')}]. Look at how k changed: each round it goes up by at most 1, each step back lowers it by at least 1, and k never drops below 0. So the total number of step-backs can't exceed the total number of step-ups, and the whole table takes only O(m) time.`,
      `π 表が完成しました：[${pi.join(', ')}]。k の変化に注目しましょう。1 回ごとに増えるのは多くても 1、戻るたびに少なくとも 1 減り、k は 0 より小さくなりません。だから「戻る」回数の合計は「増える」回数の合計を超えず、表全体は O(m) の時間でできあがります。`) });
    return F;
  }

  function setupPrefix(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const rowP = V.el('div'), rowPi = V.el('div');
    stage.replaceChildren(rowP, rowPi);
    V.legend(fig, [
      ['visited', V.L('相同的開頭與結尾', 'Matching beginning and ending', '共通な先頭と末尾')], ['good', V.L('比較的結果一樣', 'Compared: same', '比較の結果が同じ')],
      ['bad', V.L('比較的結果不一樣', 'Compared: different', '比較の結果が違う')], ['changed', V.L('剛剛填好的 π 值', 'π value just filled in', 'いま埋めた π の値')],
    ]);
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
      V.field(V.L('樣式', 'Pattern', 'パターン'), ip),
      V.button(V.L('換一個隨機樣式', 'Random pattern', 'ランダムなパターン'), () => set(Array.from({ length: V.narrow() ? 9 : 12 }, () => 'ab'[V.rand(0, 1)]).join(''))),
      V.button(V.L('全部一樣', 'All the same', 'すべて同じ文字'), () => set('aaaaaaa')),
      V.button(V.L('需要退好幾次', 'Many step-backs', '何度も戻る例'), () => set('aabaaabaaac')),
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
      found.forEach((f) => { tMarks[f] = V.L(`${hashes[f]} 找到`, `${hashes[f]} found`, `${hashes[f]} 発見`); });
      F.push({ T, pCells, tStates, pStates, tMarks, p, t, count, spurious, found: found.slice(), line: o.line, msg: o.msg });
    };
    if (!m || !n || m > n) {
      snap(-1, {
        line: 0,
        msg: !m ? V.L('樣式是空的，請輸入至少一個數字。', 'The pattern is empty. Please enter at least one digit.', 'パターンが空です。数字を 1 つ以上入力してください。')
          : !n ? V.L('文字是空的，請輸入一些數字。', 'The text is empty. Please enter some digits.', 'テキストが空です。数字をいくつか入力してください。')
            : V.L(`樣式有 ${m} 位，比文字的 ${n} 位還長，不可能找到。`, `The pattern has ${m} digits, more than the ${n} in the text, so it can't possibly be found.`, `パターンは ${m} 桁で、テキストの ${n} 桁より長いので、見つかるはずがありません。`),
      });
      return F;
    }
    const pval = parseInt(word(P), 10);
    p = pval % q;
    let h = 1;
    for (let k = 1; k < m; k++) h = (h * 10) % q;
    snap(0, { line: 1, win: 'visited', msg: V.L(`我們把每一段 ${m} 個數字，直接看成一個 ${m} 位數，再除以 q = ${q} 取餘數，當作它的「指紋」（雜湊值）。指紋不同，內容一定不同；指紋相同，內容才「可能」相同。`,
      `We treat each block of ${m} digit${m === 1 ? '' : 's'} as a ${m}-digit number, divide it by q = ${q}, and keep the remainder as its "fingerprint" (hash value). If two fingerprints differ, the contents are definitely different; if they match, the contents only "might" be the same.`,
      `${m} 個の数字のまとまりをそのまま ${m} 桁の数とみなし、q = ${q} で割った余りをその「指紋」（ハッシュ値）にします。指紋が違えば中身も必ず違います。指紋が同じなら、中身は同じ「かもしれない」だけです。`) });
    snap(0, { line: 8, win: 'visited', msg: V.L(`樣式 ${word(P)} 看成整數 ${pval}，${pval} mod ${q} = ${p}，這是樣式的指紋 p。另外先算好 h = 10 的 ${m - 1} 次方 mod ${q} = ${h}，等一下滑動視窗時會用到。`,
      `Read as an integer, the pattern ${word(P)} is ${pval}, and ${pval} mod ${q} = ${p}. That's the pattern's fingerprint p. We also work out h = 10^${m - 1} mod ${q} = ${h} ahead of time; we'll need it when the window slides.`,
      `パターン ${word(P)} を整数 ${pval} とみなすと、${pval} mod ${q} = ${p} で、これがパターンの指紋 p です。また、h = 10 の ${m - 1} 乗 mod ${q} = ${h} を先に計算しておきます。あとでウィンドウをずらすときに使います。`) });
    const w0 = parseInt(word(T.slice(0, m)), 10);
    t = w0 % q;
    hashes[0] = t;
    snap(0, { line: 9, msg: V.L(`文字最前面的 ${m} 個數字是 ${word(T.slice(0, m))}，${w0} mod ${q} = ${t}。這是起點 0 的指紋，寫在那一格的下方。`,
      `${m === 1 ? 'The first digit of the text is' : `The first ${m} digits of the text are`} ${word(T.slice(0, m))}, and ${w0} mod ${q} = ${t}. That's the fingerprint for position 0, written under that box.`,
      `テキストの最初の ${m} 個の数字は ${word(T.slice(0, m))} で、${w0} mod ${q} = ${t} です。これが位置 0 の指紋で、そのマスの下に書いてあります。`) });
    for (let s = 0; s <= n - m; s++) {
      if (t !== p) {
        snap(s, { line: 11, msg: V.L(`起點 ${s}：指紋 t = ${t}，和樣式的指紋 p = ${p} 不一樣，所以這裡一定不是答案，一個字都不用比，直接跳過。`,
          `Position ${s}: the fingerprint t = ${t} differs from the pattern's fingerprint p = ${p}, so this definitely isn't a match. We skip it without comparing a single character.`,
          `位置 ${s}：指紋 t = ${t} はパターンの指紋 p = ${p} と違うので、ここは絶対に答えではありません。1 文字も比べずにスキップします。`) });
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
          snap(s, { line: 12, win: 'found', msg: V.L(`起點 ${s}：指紋 ${t} 和 p = ${p} 一樣！指紋相同只代表「可能」，所以要逐字確認：${m} 個數字全部相同，真的找到了。`,
            `Position ${s}: the fingerprint ${t} equals p = ${p}! Matching fingerprints only mean "maybe," so we check character by character: ${m === 1 ? 'the digit is' : `all ${m} digits are`} the same. It's a real match.`,
            `位置 ${s}：指紋 ${t} と p = ${p} が同じです！ 指紋が同じでも「かもしれない」だけなので、1 文字ずつ確かめます：${m} 個の数字がすべて同じで、本当に見つかりました。`) });
        } else {
          spurious++;
          snap(s, { line: 11, chars: marks, msg: V.L(`起點 ${s}：指紋 ${t} 和 p = ${p} 一樣，可是逐字比對時，第 ${j + 1} 個數字 ${T[s + j]} 和 ${P[j]} 不同。這是一次「假警報」（spurious hit）：${word(T.slice(s, s + m))} 和 ${word(P)} 剛好除以 ${q} 的餘數相同。`,
            `Position ${s}: the fingerprint ${t} equals p = ${p}, but when we check character by character, digit ${j + 1} (${T[s + j]}) differs from ${P[j]}. This is a "spurious hit": ${word(T.slice(s, s + m))} and ${word(P)} just happen to leave the same remainder when divided by ${q}.`,
            `位置 ${s}：指紋 ${t} と p = ${p} は同じですが、1 文字ずつ比べると ${j + 1} 番目の数字 ${T[s + j]} と ${P[j]} が違います。これが「偽ヒット」（spurious hit）です：${word(T.slice(s, s + m))} と ${word(P)} は、たまたま ${q} で割った余りが同じだったのです。`) });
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
          msg: V.L(`滑到起點 ${s + 1}：去掉最左邊的 ${out}、補上右邊的 ${inn}。新的指紋 = (10 × (${hashes[s]} − ${out} × ${h}) + ${inn}) mod ${q} = ${t2}。只用了幾次加減乘，不必把 ${m} 個數字重新算一遍。（驗算：${win} mod ${q} 也是 ${win % q}。）`,
            `Slide to position ${s + 1}: drop the ${out} on the left and bring in the ${inn} on the right. New fingerprint = (10 × (${hashes[s]} − ${out} × ${h}) + ${inn}) mod ${q} = ${t2}. That took just a few additions, subtractions and multiplications, with no need to recompute the whole window. (Check: ${win} mod ${q} is also ${win % q}.)`,
            `位置 ${s + 1} へずらします：左端の ${out} を取り除き、右に ${inn} を付け足します。新しい指紋 = (10 × (${hashes[s]} − ${out} × ${h}) + ${inn}) mod ${q} = ${t2}。足し算・引き算・掛け算を数回するだけで、${m} 個の数字を計算し直す必要はありません。（検算：${win} mod ${q} も ${win % q} です。）`),
        });
      }
    }
    const where = found.length ? V.L(`（位置 ${found.join('、')}）`, ` (at position${found.length === 1 ? '' : 's'} ${found.join(', ')})`, `（位置 ${found.join('、')}）`) : '';
    const starts = n - m + 1;
    snap(-1, { line: 0, msg: V.L(`完成了！一共檢查了 ${n - m + 1} 個起點，真正找到 ${found.length} 次${where}，假警報 ${spurious} 次，逐字比對了 ${count} 次。q 越大，兩段不同的數字撞在一起的機會就越小；實務上會選一個很大的質數。`,
      `Done! We checked ${starts} starting position${starts === 1 ? '' : 's'}, found ${found.length} real match${found.length === 1 ? '' : 'es'}${where}, ran into ${spurious} spurious hit${spurious === 1 ? '' : 's'}, and made ${count} character comparison${count === 1 ? '' : 's'}. The larger q is, the less likely two different digit strings are to collide; in practice, people pick a very large prime.`,
      `完了です！ 開始位置を ${starts} か所調べ、本当に見つかったのは ${found.length} 回${where}、偽ヒットは ${spurious} 回、1 文字ずつの比較は ${count} 回でした。q が大きいほど、違う数字の並びがぶつかる確率は小さくなります。実際にはとても大きな素数を選びます。`) });
    return F;
  }

  function setupRabinKarp(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const rowT = V.el('div'), rowP = V.el('div'), stats = V.el('p');
    stats.setAttribute('style', STATS_STYLE);
    stage.replaceChildren(rowT, rowP, stats);
    V.legend(fig, [
      ['compare', V.L('目前的視窗', 'Current window', '現在のウィンドウ')], ['visited', V.L('剛滑過來的視窗', 'Window that just slid in', 'ずらしてきたばかりのウィンドウ')],
      ['found', V.L('真的找到', 'Real match', '本当に一致')], ['bad', V.L('假警報：逐字比對時發現不同', 'Spurious hit: differs when checked character by character', '偽ヒット：1 文字ずつ比べたら違った')],
    ]);
    const drawT = V.cells(rowT), drawP = V.cells(rowP);
    const player = new V.Player(fig, (f) => {
      drawT({ cells: f.T, states: f.tStates, marks: f.tMarks });
      drawP({ cells: f.pCells, states: f.pStates, index: false });
      stats.textContent = V.L(`樣式的指紋 p = ${f.p}　目前視窗的指紋 t = ${f.t}　逐字比對 ${f.count} 次　假警報 ${f.spurious} 次`,
        `Pattern fingerprint p = ${f.p} · Window fingerprint t = ${f.t} · Character comparisons: ${f.count} · Spurious hits: ${f.spurious}`,
        `パターンの指紋 p = ${f.p}　ウィンドウの指紋 t = ${f.t}　1 文字ずつの比較 ${f.count} 回　偽ヒット ${f.spurious} 回`);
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
      V.field(V.L('文字（數字）', 'Text (digits)', 'テキスト（数字）'), it), V.field(V.L('樣式', 'Pattern', 'パターン'), ip), V.field(V.L('模數 q', 'Modulus q', '法 q'), iq),
      V.button(V.L('換一組隨機數字', 'Random digits', 'ランダムな数字'), () => { const [t, p] = randomText(); it.value = t; ip.value = p; run(); }),
      V.button(V.L('多一點假警報（q = 3）', 'More spurious hits (q = 3)', '偽ヒットを増やす（q = 3）'), () => { iq.value = '3'; run(); }),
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
