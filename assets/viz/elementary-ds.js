/*
 * 第 10 章 基本資料結構 — 互動圖解
 *
 *   ch10-matrix-layout  矩陣在記憶體裡怎麼排：列優先與行優先
 *   ch10-stack          用陣列做的堆疊：push、pop、上溢與下溢
 *   ch10-queue          用環狀陣列做的佇列：head、tail 繞回開頭
 *   ch10-linked-list    有哨兵的雙向鏈結串列：插入、搜尋、刪除時每個指標怎麼改
 *   ch10-lcrs           左孩子右兄弟：把孩子數量不固定的樹，改成每個節點只有兩個指標
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                        */
  /* ------------------------------------------------------------------ */
  // 在 .viz-stage 裡再放一個子舞台（同一個圖解放兩種畫法時使用）
  const subStage = (stage, caption) => {
    if (caption) stage.append(V.el('p', 'fine', caption));
    const d = V.el('div', 'viz-stage');
    stage.append(d);
    return d;
  };
  const numberBox = (value) => {
    const box = V.el('input');
    box.type = 'number';
    box.min = '0';
    box.max = '99';
    box.value = String(value);
    return box;
  };
  const readNumber = (box) => {
    const v = parseInt(box.value, 10);
    return Number.isNaN(v) ? V.rand(1, 99) : Math.max(0, Math.min(99, v));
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
  // 載入整段操作紀錄，跳到「這一次操作」的第一步，然後自動播放
  const playFrom = (player, frames, start) => {
    player.load(frames);
    if (start > 0) player.go(start);
    if (start >= 0 && start < frames.length - 1) player.play();
  };
  // 英文說明用的小工具：單複數、句首大寫
  const pl = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
  const kidsEn = (n) => `${n} ${n === 1 ? 'child' : 'children'}`;
  const upper1 = (t) => t.charAt(0).toUpperCase() + t.slice(1);

  /* ------------------------------------------------------------------ */
  /* ch10-matrix-layout：列優先與行優先                                   */
  /* ------------------------------------------------------------------ */
  function layoutFrames(grid, mode) {
    const R = grid.length, C = grid[0].length, N = R * C, F = [];
    const rowMajor = mode === 'row';
    const line = rowMajor ? 2 : 4;
    const where = (k) => (rowMajor ? [Math.floor(k / C), k % C] : [k % R, Math.floor(k / R)]);
    const mem = Array(N).fill(null);
    const snap = (upto, hot, msg) => {
      const states = {}, memStates = {}, memMarks = {};
      for (let t = 0; t <= upto; t++) {
        const [r, c] = where(t);
        const s = t === upto && hot ? 'key' : 'visited';
        states[`${r},${c}`] = s;
        memStates[t] = s;
        memMarks[t] = `${r},${c}`;
      }
      F.push({ line, grid, mem: mem.slice(), states, memStates, memMarks, msg });
    };

    snap(-1, false, rowMajor
      ? V.L(`上面是一個 ${R} 列 × ${C} 行的矩陣 A，下面是一整排連續的記憶體。記憶體只有「一排」，所以要先決定二維的格子用什麼順序排進去。這裡用列優先（row-major）：先把第 0 列從左到右放完，再放第 1 列，依此類推。`, `Above is a matrix A with ${pl(R, 'row')} × ${pl(C, 'column')}, and below is one long row of contiguous memory. Memory is just "one row," so first we have to decide in what order the boxes of the two-dimensional grid go in. Here we use row-major order: all of row 0 goes in from left to right, then row 1, and so on.`, `上は ${R} 行 × ${C} 列の行列 A、下はひと続きのメモリです。メモリは「一直線」に並んでいるだけなので、2 次元のマスをどの順番で入れるかを先に決める必要があります。ここでは行優先（row-major）を使います。まず 0 行目を左から右へ入れ終え、次に 1 行目、という順です。`)
      : V.L(`上面是一個 ${R} 列 × ${C} 行的矩陣 A，下面是一整排連續的記憶體。這次改用行優先（column-major）：先把第 0 行由上到下放完，再放第 1 行，依此類推。`, `Above is a matrix A with ${pl(R, 'row')} × ${pl(C, 'column')}, and below is one long row of contiguous memory. This time we use column-major order: all of column 0 goes in from top to bottom, then column 1, and so on.`, `上は ${R} 行 × ${C} 列の行列 A、下はひと続きのメモリです。今回は列優先（column-major）を使います。まず 0 列目を上から下へ入れ終え、次に 1 列目、という順です。`));
    for (let k = 0; k < N; k++) {
      const [r, c] = where(k);
      const v = grid[r][c];
      mem[k] = v;
      let msg;
      if (k === 0) {
        msg = V.L(`A[0][0] = ${v} 是第一個元素，放在記憶體的最開頭，也就是第 0 格。`, `A[0][0] = ${v} is the first element, so it goes at the very start of memory, in box 0.`, `A[0][0] = ${v} は最初の要素なので、メモリの先頭、つまり 0 番目のマスに入ります。`);
      } else if (rowMajor) {
        const turn = c === 0 ? V.L(`第 ${r - 1} 列放完了，換第 ${r} 列。`, `Row ${r - 1} is done; on to row ${r}. `, `${r - 1} 行目が終わったので、${r} 行目に移ります。`) : '';
        msg = V.L(`${turn}A[${r}][${c}] = ${v} 放進記憶體的第 ${k} 格：它前面有 ${r} 整列（每列 ${C} 個），再加上同一列左邊的 ${c} 個，所以位置是 ${r} × ${C} + ${c} = ${k}。`, `${turn}A[${r}][${c}] = ${v} goes into box ${k} of memory: it comes after ${pl(r, 'full row')} (${C} each) plus ${c} to its left in the same row, so its position is ${r} × ${C} + ${c} = ${k}.`, `${turn}A[${r}][${c}] = ${v} をメモリの ${k} 番目のマスに入れます。前には ${r} 行分（1 行に ${C} 個）と、同じ行の左側の ${c} 個があるので、位置は ${r} × ${C} + ${c} = ${k} です。`);
      } else {
        const turn = r === 0 ? V.L(`第 ${c - 1} 行放完了，換第 ${c} 行。`, `Column ${c - 1} is done; on to column ${c}. `, `${c - 1} 列目が終わったので、${c} 列目に移ります。`) : '';
        msg = V.L(`${turn}A[${r}][${c}] = ${v} 放進記憶體的第 ${k} 格：它前面有 ${c} 整行（每行 ${R} 個），再加上同一行上面的 ${r} 個，所以位置是 ${c} × ${R} + ${r} = ${k}。`, `${turn}A[${r}][${c}] = ${v} goes into box ${k} of memory: it comes after ${pl(c, 'full column')} (${R} each) plus ${r} above it in the same column, so its position is ${c} × ${R} + ${r} = ${k}.`, `${turn}A[${r}][${c}] = ${v} をメモリの ${k} 番目のマスに入れます。前には ${c} 列分（1 列に ${R} 個）と、同じ列の上側の ${r} 個があるので、位置は ${c} × ${R} + ${r} = ${k} です。`);
      }
      snap(k, true, msg);
    }
    // 最後示範反過來「用公式直接找到位置」
    const tr = R - 1, tc = Math.min(1, C - 1);
    const pos = rowMajor ? tr * C + tc : tc * R + tr;
    const states = {}, memStates = {}, memMarks = {};
    for (let t = 0; t < N; t++) {
      const [r, c] = where(t);
      states[`${r},${c}`] = 'visited';
      memStates[t] = 'visited';
      memMarks[t] = `${r},${c}`;
    }
    states[`${tr},${tc}`] = 'found';
    memStates[pos] = 'found';
    const formula = rowMajor ? `${tr} × ${C} + ${tc} = ${pos}` : `${tc} × ${R} + ${tr} = ${pos}`;
    F.push({
      line, grid, mem: mem.slice(), states, memStates, memMarks,
      msg: V.L(`全部 ${N} 個數字都排好了。反過來，想讀 A[${tr}][${tc}] 的時候不需要一格一格找，只要算 ${formula}，就能直接跳到第 ${pos} 格拿到 ${grid[tr][tc]}。這就是陣列能在 O(1) 時間讀取任何位置的原因。`, `${N === 1 ? 'The only number is' : `All ${N} numbers are`} in place. Now go the other way: to read A[${tr}][${tc}], you don't need to search box by box. Just compute ${formula} and jump straight to box ${pos} to get ${grid[tr][tc]}. That's why an array can read any position in O(1) time.`, `${N} 個の数がすべて並びました。逆に A[${tr}][${tc}] を読みたいときは、1 マスずつ探す必要はありません。${formula} を計算するだけで ${pos} 番目のマスへ直接跳び、${grid[tr][tc]} を取り出せます。これが、配列がどの位置でも O(1) 時間で読める理由です。`),
    });
    return F;
  }

  function setupLayout(fig) {
    const R = 3, C = 4;
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['key', V.L('正在搬進記憶體的元素', 'Element being moved into memory', 'メモリへ移している要素')], ['visited', V.L('已經搬好的元素', 'Already moved', '移し終えた要素')], ['found', V.L('用公式直接找到的位置', 'Found directly with the formula', '公式で直接見つけた位置')]]);
    const top = subStage(stage, V.L(`矩陣 A（${R} 列 × ${C} 行）`, `Matrix A (${pl(R, 'row')} × ${pl(C, 'column')})`, `行列 A（${R} 行 × ${C} 列）`));
    const bottom = subStage(stage, V.L('記憶體（一整排連續的格子；格子下方的小字，是它來自矩陣的第幾列、第幾行）', 'Memory (one long row of contiguous boxes; the small text under each box shows the row and column of the matrix it came from)', 'メモリ（ひと続きに並んだマス。マスの下の小さな字は、行列の何行目・何列目から来たかを表します）'));
    const drawGrid = V.matrix(top, {
      rowLabels: V.span(0, R - 1).map((r) => V.L(`第 ${r} 列`, `row ${r}`, `${r} 行目`)),
      colLabels: V.span(0, C - 1).map((c) => V.L(`第 ${c} 行`, `col ${c}`, `${c} 列目`)),
      corner: 'A',
    });
    const drawMem = V.cells(bottom);
    const player = new V.Player(fig, (f) => {
      drawGrid(f);
      drawMem({ cells: f.mem, states: f.memStates, marks: f.memMarks });
    });
    let grid = [];
    const mode = selectBox([['row', V.L('列優先（row-major）', 'Row-major', '行優先（row-major）')], ['col', V.L('行優先（column-major）', 'Column-major', '列優先（column-major）')]], 'row');
    const newGrid = () => { grid = V.span(1, R).map(() => V.span(1, C).map(() => V.rand(10, 99))); };
    const run = () => player.load(layoutFrames(grid, mode.value));
    mode.addEventListener('change', run);
    player.extra.append(V.field(V.L('排法', 'Layout', '並べ方'), mode), V.button(V.L('換一組數字', 'New numbers', '別の数にする'), () => { newGrid(); run(); }));
    newGrid();
    run();
  }

  /* ------------------------------------------------------------------ */
  /* ch10-stack：用陣列做的堆疊                                           */
  /* ------------------------------------------------------------------ */
  // ops：[['push', x], ['pop'], ...]。top 是最上面那個元素的位置，空的時候是 −1。
  function stackFrames(cap, ops) {
    const data = Array(cap).fill(null), F = [];
    let top = -1;
    const snap = (o) => {
      const states = {}, marks = {};
      for (let k = top + 1; k < cap; k++) if (data[k] != null) states[k] = 'dim';
      if (top >= 0) marks[top] = 'top';
      F.push({ op: o.op, line: o.line, msg: o.msg, cells: data.slice(), states: Object.assign(states, o.states), marks });
    };
    snap({ op: -1, line: 0, msg: V.L(`這是一個最多可以放 ${cap} 個數字的堆疊（stack），底下用一個長度 ${cap} 的陣列來存。top 記錄「最上面那個元素」在第幾格；現在堆疊是空的，所以 top = −1，還沒有指著任何一格。試著放幾個數字進去吧。`, `This is a stack that can hold up to ${pl(cap, 'number')}, stored underneath in an array of length ${cap}. top records which box holds "the top element." Right now the stack is empty, so top = −1 and doesn't point to any box yet. Try pushing a few numbers in.`, `これは最大 ${cap} 個の数を入れられるスタック（stack）で、中身は長さ ${cap} の配列に保存されます。top は「いちばん上の要素」が何番目のマスにあるかを記録します。今スタックは空なので top = −1 で、まだどのマスも指していません。いくつか数を入れてみましょう。`) });
    ops.forEach(([kind, x], op) => {
      if (kind === 'push') {
        if (top === cap - 1) {
          snap({ op, line: 3, states: { [cap - 1]: 'bad' }, msg: V.L(`想放進 ${x}，但 top = ${top}，已經是陣列的最後一格 len(self.data) − 1 了。堆疊滿了，這種情況叫做上溢（overflow），程式丟出 OverflowError，堆疊本身什麼都沒變。實際的程式也可以改成換一個更大的陣列再繼續。`, `We want to push ${x}, but top = ${top}, which is already the last box of the array, len(self.data) − 1. The stack is full. This is called overflow: the program raises OverflowError, and the stack itself doesn't change at all. A real program could instead switch to a bigger array and carry on.`, `${x} を入れたいのですが、top = ${top} はもう配列の最後のマス len(self.data) − 1 です。スタックは満杯で、この状況をオーバーフロー（overflow）と呼びます。プログラムは OverflowError を投げ、スタック自体は何も変わりません。実際のプログラムでは、もっと大きな配列に取り替えて続けることもできます。`) });
          return;
        }
        snap({ op, line: 2, msg: V.L(`準備放進 ${x}。先檢查還有沒有空位：top = ${top}，還不等於最後一格的位置 ${cap - 1}，可以放。`, `Getting ready to push ${x}. First check whether there's still room: top = ${top}, which isn't the last box's position, ${cap - 1}, yet, so it fits.`, `${x} を入れる準備です。まず空きがあるか確認します。top = ${top} はまだ最後のマスの位置 ${cap - 1} ではないので、入れられます。`) });
        top++;
        const old = data[top];
        snap({ op, line: 4, states: { [top]: 'compare' }, msg: V.L(`top 加一，變成 ${top}，指著下一個空位。${old != null ? `這一格裡還留著之前被拿出去的 ${old}，等一下會直接被蓋掉，不需要先清乾淨。` : ''}`, `Add one to top, making it ${top}, which points to the next free box.${old != null ? ` This box still holds ${old}, which was popped earlier. It's about to be overwritten, so there's no need to clear it first.` : ''}`, `top を 1 増やして ${top} にし、次の空きマスを指します。${old != null ? `このマスには前に取り出した ${old} がまだ残っていますが、すぐに上書きされるので、先に消しておく必要はありません。` : ''}`) });
        data[top] = x;
        snap({ op, line: 5, states: { [top]: 'key' }, msg: V.L(`把 ${x} 寫進第 ${top} 格。現在堆疊裡有 ${top + 1} 個數字，最上面的是 ${x}。整個過程只動了 top 和一格陣列，不管堆疊裡有多少東西，都是 O(1)。`, `Write ${x} into box ${top}. The stack now holds ${pl(top + 1, 'number')}, and the top one is ${x}. The whole thing touched only top and one box of the array, so no matter how much is in the stack, it's O(1).`, `${x} を ${top} 番目のマスに書き込みます。スタックには今 ${top + 1} 個の数があり、いちばん上は ${x} です。動かしたのは top と配列の 1 マスだけなので、スタックに何個入っていても O(1) です。`) });
      } else {
        if (top === -1) {
          snap({ op, line: 8, states: { 0: 'bad' }, msg: V.L('想拿出一個數字，但 top = −1，堆疊是空的。這種情況叫做下溢（underflow）。沒有東西可以拿，所以程式丟出 IndexError，而不是把陣列裡殘留的舊值當成答案。', 'We want to pop a number, but top = −1: the stack is empty. This is called underflow. There is nothing to take, so the program raises IndexError instead of handing back a leftover old value from the array as the answer.', '1 つ取り出したいのですが、top = −1 でスタックは空です。この状況をアンダーフロー（underflow）と呼びます。取り出せるものがないので、プログラムは配列に残った古い値を答えにするのではなく、IndexError を投げます。') });
          return;
        }
        snap({ op, line: 7, msg: V.L(`準備拿出最上面的數字。top = ${top}，不是 −1，堆疊裡有東西。`, `Getting ready to pop the top number. top = ${top}, not −1, so the stack has something in it.`, `いちばん上の数を取り出す準備です。top = ${top} で −1 ではないので、スタックには中身があります。`) });
        const y = data[top];
        top--;
        snap({ op, line: 9, states: { [top + 1]: 'found' }, msg: V.L(`top 減一，變成 ${top}。原本最上面的 ${y} 在第 ${top + 1} 格，也就是現在的 top + 1，它就是這次要拿出去的數字。`, `Subtract one from top, making it ${top}. The old top value, ${y}, is in box ${top + 1}, which is now top + 1, and it's the number being popped this time.`, `top を 1 減らして ${top} にします。もともといちばん上だった ${y} は ${top + 1} 番目のマス、つまり今の top + 1 にあり、これが今回取り出す数です。`) });
        snap({ op, line: 10, msg: V.L(`回傳 self.data[${top} + 1]，也就是 ${y}。最後放進去的最先出來，這就是「後進先出（LIFO）」。${y} 其實還留在陣列裡（淡淡的那一格），但它已經不屬於堆疊，下一次 push 會直接把它蓋掉。${top >= 0 ? `現在最上面的是 ${data[top]}。` : '堆疊又變成空的了。'}`, `Return self.data[${top} + 1], which is ${y}. The last one in is the first one out: that's "last-in, first-out (LIFO)." ${y} is actually still in the array (the faded box), but it no longer belongs to the stack, and the next push will simply overwrite it. ${top >= 0 ? `The top is now ${data[top]}.` : 'The stack is empty again.'}`, `self.data[${top} + 1]、つまり ${y} を返します。最後に入れたものが最初に出てくる、これが「後入れ先出し（LIFO）」です。${y} は実はまだ配列に残っています（薄い色のマス）が、もうスタックの一部ではなく、次の push でそのまま上書きされます。${top >= 0 ? `今いちばん上にあるのは ${data[top]} です。` : 'スタックはまた空になりました。'}`) });
      }
    });
    return F;
  }

  function setupStack(fig) {
    const cap = V.narrow() ? 5 : 6;
    const player = V.mount(fig, (stage) => V.cells(stage), [
      ['key', V.L('剛放進去的數字', 'Just pushed', '入れたばかりの数')], ['found', V.L('正要被拿出來的數字', 'About to be popped', 'これから取り出す数')], ['bad', V.L('上溢或下溢', 'Overflow or underflow', 'オーバーフローまたはアンダーフロー')], ['dim', V.L('已經拿出去、只是還沒被蓋掉的舊值', 'Old value already popped, not yet overwritten', '取り出し済みで、まだ上書きされていない古い値')],
    ]);
    let ops = [];
    const box = numberBox(V.rand(1, 99));
    const run = (fromStart) => {
      const F = stackFrames(cap, ops);
      playFrom(player, F, fromStart ? 0 : F.findIndex((f) => f.op === ops.length - 1));
    };
    const demo = () => {
      ops = [];
      for (let k = 0; k <= cap; k++) ops.push(['push', V.rand(1, 99)]);
      for (let k = 0; k <= cap; k++) ops.push(['pop']);
      run(true);
    };
    player.extra.append(
      V.field(V.L('數字', 'Number', '数'), box),
      V.button(V.L('放進（push）', 'Push', '入れる（push）'), () => { ops.push(['push', readNumber(box)]); box.value = String(V.rand(1, 99)); run(false); }),
      V.button(V.L('拿出（pop）', 'Pop', '取り出す（pop）'), () => { ops.push(['pop']); run(false); }),
      V.button(V.L('清空重來', 'Start over', '最初からやり直す'), () => { ops = []; run(true); }),
      V.button(V.L('示範：上溢與下溢', 'Demo: overflow and underflow', 'デモ：オーバーフローとアンダーフロー'), demo),
    );
    run(true);
  }

  /* ------------------------------------------------------------------ */
  /* ch10-queue：環狀陣列做的佇列                                         */
  /* ------------------------------------------------------------------ */
  // ops：[['enq', x], ['deq'], ...]。head 是最前面的元素，tail 是下一個空位，size 是目前的個數。
  function queueFrames(cap, ops) {
    const data = Array(cap).fill(null), F = [];
    let head = 0, tail = 0, size = 0;
    const list = () => V.span(0, size - 1).map((k) => data[(head + k) % cap]);
    const snap = (o) => {
      const states = {}, marks = {};
      for (let k = 0; k < cap; k++) {
        if ((k - head + cap) % cap < size) states[k] = 'visited';
        else if (data[k] != null) states[k] = 'dim';
      }
      marks[head] = 'head';
      marks[tail] = tail === head ? 'head tail' : 'tail';
      F.push({ op: o.op, line: o.line, msg: o.msg, cells: data.slice(), states: Object.assign(states, o.states), marks, edge: o.edge || {} });
    };
    snap({ op: -1, line: 0, msg: V.L(`這是一個用環狀陣列（circular array）做成的佇列（queue），一共有 ${cap} 格，最後一格的下一格就是第 0 格。head 指著排在最前面、下一個要離開的元素；tail 指著下一個新元素要放進去的空位。現在佇列是空的，head 和 tail 都在第 0 格。`, `This is a queue built on a circular array with ${cap} boxes; the box after the last one is box 0. head points to the element at the front, the next one to leave. tail points to the free box where the next new element will go. The queue is empty right now, so head and tail are both at box 0.`, `これは環状配列（circular array）で作ったキュー（queue）で、全部で ${cap} マスあり、最後のマスの次は 0 番目のマスです。head は先頭にいて次に出ていく要素を、tail は次の新しい要素を入れる空きマスを指します。今キューは空なので、head と tail はどちらも 0 番目のマスにあります。`) });
    ops.forEach(([kind, x], op) => {
      if (kind === 'enq') {
        if (size === cap) {
          snap({ op, line: 3, states: { [tail]: 'bad' }, msg: V.L(`想放進 ${x}，但 size = ${cap}，每一格都滿了（tail 繞了一圈，追上了 head）。這是上溢（overflow），程式丟出 OverflowError，佇列本身什麼都沒變。`, `We want to enqueue ${x}, but size = ${cap}: every box is full (tail has gone all the way around and caught up with head). This is overflow: the program raises OverflowError, and the queue itself doesn't change at all.`, `${x} を入れたいのですが、size = ${cap} ですべてのマスが埋まっています（tail が一周して head に追いつきました）。これはオーバーフロー（overflow）で、プログラムは OverflowError を投げ、キュー自体は何も変わりません。`) });
          return;
        }
        snap({ op, line: 2, msg: V.L(`準備把 ${x} 排進佇列。先檢查：size = ${size}，還沒到陣列長度 ${cap}，可以放。`, `Getting ready to enqueue ${x}. First check: size = ${size}, which hasn't reached the array length ${cap}, so it fits.`, `${x} をキューに並べる準備です。まず確認：size = ${size} はまだ配列の長さ ${cap} に達していないので、入れられます。`) });
        const old = data[tail];
        data[tail] = x;
        snap({ op, line: 4, states: { [tail]: 'key' }, msg: V.L(`把 ${x} 放進 tail 指著的第 ${tail} 格。${old != null ? `這格原本留著已經離開佇列的 ${old}，直接蓋掉就好。` : ''}`, `Put ${x} into box ${tail}, where tail points.${old != null ? ` This box still held ${old}, which already left the queue; just overwrite it.` : ''}`, `${x} を tail が指す ${tail} 番目のマスに入れます。${old != null ? `このマスにはすでにキューを出た ${old} が残っていましたが、そのまま上書きすれば大丈夫です。` : ''}`) });
        const from = tail;
        tail = (tail + 1) % cap;
        snap({
          op, line: 5, states: { [from]: 'key' }, edge: { [from]: 'active' },
          msg: tail === 0
            ? V.L(`tail 往前走一格：(${from} + 1) % ${cap} = 0。tail 從最後一格繞回了第 0 格，陣列的頭和尾就這樣接成一個圈，這正是 % 的用處。`, `tail moves ahead one box: (${from} + 1) % ${cap} = 0. tail has wrapped from the last box back to box 0. That's how the two ends of the array join into a ring, and it's exactly what % is for.`, `tail を 1 マス進めます：(${from} + 1) % ${cap} = 0。tail は最後のマスから 0 番目のマスへ戻りました。こうして配列の先頭と末尾がつながって輪になります。これがまさに % の役目です。`)
            : V.L(`tail 往前走一格，變成 (${from} + 1) % ${cap} = ${tail}，指著下一個新元素要放的空位。`, `tail moves ahead one box, becoming (${from} + 1) % ${cap} = ${tail}, the free box for the next new element.`, `tail を 1 マス進めて (${from} + 1) % ${cap} = ${tail} にします。次の新しい要素を入れる空きマスです。`),
        });
        size++;
        snap({ op, line: 6, states: { [from]: 'key' }, msg: V.L(`size 加一，變成 ${size}。佇列裡從前到後是 ${list().join('、')}。整個 enqueue 只動了一格陣列和兩個數字，是 O(1)。`, `Add one to size, making it ${size}. From front to back, the queue holds ${list().join(', ')}. The whole enqueue touched only one box of the array and two numbers, so it's O(1).`, `size を 1 増やして ${size} にします。キューの中身は前から順に ${list().join('、')} です。enqueue 全体で動かしたのは配列の 1 マスと 2 つの数だけなので、O(1) です。`) });
      } else {
        if (size === 0) {
          snap({ op, line: 9, states: { [head]: 'bad' }, msg: V.L('想從佇列拿出一個元素，但 size = 0，佇列是空的。這是下溢（underflow），沒有東西可以拿，程式丟出 IndexError。', 'We want to dequeue an element, but size = 0: the queue is empty. This is underflow. There is nothing to take, so the program raises IndexError.', 'キューから要素を 1 つ取り出したいのですが、size = 0 でキューは空です。これはアンダーフロー（underflow）で、取り出せるものがないので、プログラムは IndexError を投げます。') });
          return;
        }
        snap({ op, line: 8, msg: V.L(`準備從佇列的最前面拿出一個元素。先檢查：size = ${size}，不是 0，可以拿。`, `Getting ready to take the element at the front of the queue. First check: size = ${size}, not 0, so there's something to take.`, `キューの先頭から要素を 1 つ取り出す準備です。まず確認：size = ${size} で 0 ではないので、取り出せます。`) });
        const y = data[head];
        snap({ op, line: 10, states: { [head]: 'found' }, msg: V.L(`排在最前面的是 head 指著的第 ${head} 格：${y}。先把它記在 x 裡。`, `The front of the line is box ${head}, where head points: ${y}. First save it in x.`, `先頭にいるのは head が指す ${head} 番目のマスの ${y} です。まずこれを x に覚えておきます。`) });
        const from = head;
        head = (head + 1) % cap;
        snap({
          op, line: 11, states: { [from]: 'found' }, edge: { [from]: 'active' },
          msg: head === 0
            ? V.L(`head 往前走一格：(${from} + 1) % ${cap} = 0，也從最後一格繞回了第 0 格。`, `head moves ahead one box: (${from} + 1) % ${cap} = 0, so it too wraps from the last box back to box 0.`, `head を 1 マス進めます：(${from} + 1) % ${cap} = 0。head も最後のマスから 0 番目のマスへ戻りました。`)
            : V.L(`head 往前走一格，變成 (${from} + 1) % ${cap} = ${head}，指著新的排頭。`, `head moves ahead one box, becoming (${from} + 1) % ${cap} = ${head}, the new front of the line.`, `head を 1 マス進めて (${from} + 1) % ${cap} = ${head} にします。ここが新しい先頭です。`),
        });
        size--;
        snap({ op, line: 12, states: { [from]: 'found' }, msg: V.L(`size 減一，變成 ${size}。`, `Subtract one from size, making it ${size}.`, `size を 1 減らして ${size} にします。`) });
        snap({ op, line: 13, msg: V.L(`回傳 x = ${y}。最早進來的最先離開，這就是「先進先出（FIFO）」。${size ? `佇列裡還有 ${size} 個：${list().join('、')}。` : '佇列又變成空的了，head 和 tail 指著同一格。'}注意我們完全沒有搬動其他元素，只是讓 head 往前走，所以是 O(1)。`, `Return x = ${y}. The first one in is the first one out: that's "first-in, first-out (FIFO)." ${size ? `${size === 1 ? 'One element is' : `${size} elements are`} still in the queue: ${list().join(', ')}. ` : 'The queue is empty again, and head and tail point to the same box. '}Notice that we didn't move any other element at all; we only moved head forward, so it's O(1).`, `x = ${y} を返します。最初に入ったものが最初に出ていく、これが「先入れ先出し（FIFO）」です。${size ? `キューにはまだ ${size} 個あります：${list().join('、')}。` : 'キューはまた空になり、head と tail は同じマスを指しています。'}ほかの要素はまったく動かさず、head を進めただけなので O(1) です。`) });
      }
    });
    return F;
  }

  function ringSpec(cap) {
    const cx = 180, cy = 150, rad = 108, nodes = [];
    for (let k = 0; k < cap; k++) {
      const ang = ((-90 - 180 / cap + (360 * k) / cap) * Math.PI) / 180;
      const x = Math.round(cx + rad * Math.cos(ang)), y = Math.round(cy + rad * Math.sin(ang));
      nodes.push({ id: 's' + k, x, y, label: '', sub: y < cy ? 'above' : 'below' });
    }
    const edges = nodes.map((_, k) => ({ u: 's' + k, v: 's' + ((k + 1) % cap), directed: true }));
    return { width: 360, height: 300, nodes, edges, r: 21, label: V.L(`由 ${cap} 格排成一圈的陣列，每一格的箭頭指向下一格，最後一格指回第 0 格`, `An array of ${cap} boxes arranged in a ring; each box's arrow points to the next box, and the last box points back to box 0`, `${cap} マスを輪の形に並べた配列。各マスの矢印は次のマスを指し、最後のマスは 0 番目のマスを指し返します`) };
  }

  function setupQueue(fig) {
    const cap = 8;
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['visited', V.L('在佇列裡的元素', 'In the queue', 'キューの中の要素')], ['key', V.L('剛放進來的元素', 'Just enqueued', '入れたばかりの要素')], ['found', V.L('正要離開的元素', 'About to leave', 'これから出ていく要素')],
      ['bad', V.L('上溢或下溢', 'Overflow or underflow', 'オーバーフローまたはアンダーフロー')], ['active', V.L('head 或 tail 剛剛走過的箭頭', 'Arrow head or tail just moved along', 'head か tail が今たどった矢印')], ['dim', V.L('已經離開、只是還沒被蓋掉的舊值', 'Old value that already left, not yet overwritten', 'すでに出ていき、まだ上書きされていない古い値')],
    ]);
    const ringStage = subStage(stage, V.L('把陣列的頭尾接起來，看成一個圈：', 'Join the two ends of the array and picture it as a ring:', '配列の先頭と末尾をつなげて、輪として見ると：'));
    const cellStage = subStage(stage, V.L('實際在記憶體裡，它還是一排普通的陣列：', 'In actual memory, it is still an ordinary array in one row:', '実際のメモリの中では、ふつうに一直線に並んだ配列のままです：'));
    const drawRing = V.graph(ringStage, ringSpec(cap));
    const svg = ringStage.querySelector('svg');
    if (svg) svg.style.maxWidth = '360px';
    const drawCells = V.cells(cellStage);
    const player = new V.Player(fig, (f) => {
      const node = {}, nodeLabel = {}, nodeSub = {};
      for (let k = 0; k < cap; k++) {
        node['s' + k] = f.states[k] || '';
        nodeLabel['s' + k] = f.cells[k] == null ? '' : String(f.cells[k]);
        nodeSub['s' + k] = f.marks[k] ? V.L(`${k}・${f.marks[k]}`, `${k} · ${f.marks[k]}`, `${k}・${f.marks[k]}`) : String(k);
      }
      drawRing({ node, nodeLabel, nodeSub, edge: f.edge });
      drawCells(f);
    });
    let ops = [];
    const box = numberBox(V.rand(1, 99));
    const run = (fromStart) => {
      const F = queueFrames(cap, ops);
      playFrom(player, F, fromStart ? 0 : F.findIndex((f) => f.op === ops.length - 1));
    };
    const demo = () => {
      ops = [];
      for (let k = 0; k < 5; k++) ops.push(['enq', V.rand(1, 99)]);
      for (let k = 0; k < 3; k++) ops.push(['deq']);
      for (let k = 0; k < 7; k++) ops.push(['enq', V.rand(1, 99)]);
      run(true);
    };
    player.extra.append(
      V.field(V.L('數字', 'Number', '数'), box),
      V.button(V.L('排進佇列（enqueue）', 'Enqueue', 'キューに入れる（enqueue）'), () => { ops.push(['enq', readNumber(box)]); box.value = String(V.rand(1, 99)); run(false); }),
      V.button(V.L('離開佇列（dequeue）', 'Dequeue', 'キューから出す（dequeue）'), () => { ops.push(['deq']); run(false); }),
      V.button(V.L('清空重來', 'Start over', '最初からやり直す'), () => { ops = []; run(true); }),
      V.button(V.L('示範：繞一圈直到上溢', 'Demo: go around until overflow', 'デモ：一周してオーバーフローまで'), demo),
    );
    run(true);
  }

  /* ------------------------------------------------------------------ */
  /* ch10-linked-list：有哨兵的雙向鏈結串列                               */
  /* ------------------------------------------------------------------ */
  const LL = { gap: 88, y: 112, x0: 44, floatY: 210, h: 262 };

  // 把串列（不含哨兵）變成「指標表」：row 是畫在同一排的節點，float 是暫時懸空的節點
  function llState(list) {
    const row = ['S', ...list.map((e) => e.id)];
    const label = { S: 'S' }, next = {}, prev = {};
    list.forEach((e) => { label[e.id] = String(e.key); });
    row.forEach((id, k) => {
      next[id] = row[(k + 1) % row.length];
      prev[id] = row[(k - 1 + row.length) % row.length];
    });
    return { row, label, next, prev, float: {} };
  }

  // 依照目前的指標產生一個 frame（包含圖的形狀 spec）
  function llView(st, o) {
    const pos = {};
    st.row.forEach((id, k) => { pos[id] = { x: LL.x0 + LL.gap * k, y: LL.y }; });
    Object.keys(st.float).forEach((id) => { pos[id] = st.float[id]; });
    const ids = Object.keys(pos);
    const width = Math.max(420, Math.max(...ids.map((id) => pos[id].x)) + 56);
    const nodes = ids.map((id) => ({ id, x: pos[id].x, y: pos[id].y, label: st.label[id], sub: pos[id].y > LL.y ? 'below' : 'above' }));
    const edges = [], edge = {};
    ids.forEach((u) => {
      ['next', 'prev'].forEach((kind) => {
        const v = st[kind][u];
        if (v == null || v === u || !pos[v]) return;
        const a = pos[u], b = pos[v];
        const dx = b.x - a.x, dy = b.y - a.y;
        const steps = Math.round(Math.abs(dx) / LL.gap);
        const forward = kind === 'next' ? dx > 0 : dx < 0;
        let mag;
        if (dy !== 0) mag = 14;
        else if (steps >= 2) mag = Math.min(124, (14 * steps * steps) / (steps - 1));
        else mag = forward ? 16 : 44;
        // next 一律畫在上方、prev 一律畫在下方
        const sgn = dx < 0 ? -1 : 1;
        const bend = Math.round(kind === 'next' ? -sgn * mag : sgn * mag);
        const key = `${u}>${v}:${kind}`;
        if (o.edge && o.edge[key]) edge[edges.length] = o.edge[key];
        else if (o.dimNode === u) edge[edges.length] = 'dim';
        edges.push({ u, v, directed: true, bend });
      });
    });
    const nodeSub = { S: V.L('哨兵', 'sentinel', '番兵') };
    if (st.next.S === 'S') nodeSub.S = V.L('哨兵（指向自己）', 'sentinel (points to itself)', '番兵（自分を指す）');
    return {
      line: o.line,
      msg: o.msg,
      spec: { width, height: LL.h, nodes, edges, r: 20, label: V.L('雙向鏈結串列：上方的弧線是 next 指標，下方的弧線是 prev 指標', 'Doubly linked list: the arcs above are next pointers and the arcs below are prev pointers', '双方向連結リスト：上の弧は next ポインタ、下の弧は prev ポインタ') },
      node: o.node || {},
      edge,
      nodeSub,
    };
  }

  const llKeys = (st) => st.row.slice(1).map((id) => st.label[id]);
  const llName = (st, id) => (id === 'S' ? V.L('哨兵 S', 'sentinel S', '番兵 S') : V.L(`節點 ${st.label[id]}`, `node ${st.label[id]}`, `ノード ${st.label[id]}`));

  function llIntro(list) {
    const st = llState(list);
    const keys = llKeys(st);
    return [llView(st, {
      line: 0,
      msg: V.L(`S 是哨兵（sentinel）：一個不放資料、永遠都在的節點。它的 next 指向第一個節點、prev 指向最後一個節點，讓整個串列接成一個圈。上方的弧線是 next，下方的弧線是 prev。${keys.length ? `現在串列從頭到尾是 ${keys.join(' → ')}。` : '現在串列是空的。'}`, `S is the sentinel: a node that holds no data and is always there. Its next points to the first node and its prev to the last node, so the whole list closes into a loop. The arcs above are next and the arcs below are prev. ${keys.length ? `Right now the list, from front to back, is ${keys.join(' → ')}.` : 'Right now the list is empty.'}`, `S は番兵（sentinel）です。データを持たず、いつも存在するノードです。next は最初のノードを、prev は最後のノードを指し、リスト全体が輪になります。上の弧が next、下の弧が prev です。${keys.length ? `今のリストは先頭から順に ${keys.join(' → ')} です。` : '今リストは空です。'}`),
    })];
  }

  function llInsertFrames(list, key, atFront, x) {
    const F = [], st = llState(list), n = list.length;
    const nm = (id) => llName(st, id);
    const p = atFront ? 'S' : st.prev.S, s = st.next[p];
    st.label[x] = String(key);
    // 接在最後面時，新節點直接放在它最後的位置；否則先懸空放在 p 和 s 的中間下方
    st.float[x] = s === 'S' ? { x: LL.x0 + LL.gap * (n + 1), y: LL.y } : { x: LL.x0 + LL.gap * (st.row.indexOf(p) + 0.5), y: LL.floatY };
    const hot = { [x]: 'key' };
    F.push(llView(st, { line: 2, node: hot, msg: V.L(`x = Node(${key})：準備一個新的節點，裡面放 ${key}，要把它接在 ${nm(p)} 的後面，也就是串列的${atFront ? '最前面' : '最後面'}。${n === 0 ? '現在串列是空的，只有哨兵 S，它的 next 和 prev 都指向自己。' : ''}新節點的 next 和 prev 都還沒有指向任何地方。`, `x = Node(${key}): make a new node holding ${key}. It will go right after ${nm(p)}, which puts it at the ${atFront ? 'very front' : 'very back'} of the list. ${n === 0 ? 'The list is empty right now: there is only the sentinel S, whose next and prev both point to itself. ' : ''}The new node's next and prev don't point anywhere yet.`, `x = Node(${key})：${key} を入れた新しいノードを用意します。これを ${nm(p)} の後ろ、つまりリストの${atFront ? '先頭' : '末尾'}につなぎます。${n === 0 ? '今リストは空で、番兵 S しかなく、その next と prev はどちらも自分自身を指しています。' : ''}新しいノードの next と prev は、まだどこも指していません。`) }));
    st.next[x] = s;
    F.push(llView(st, { line: 3, node: hot, edge: { [`${x}>${s}:next`]: 'active' }, msg: V.L(`第一步：新節點的 next 指向 ${nm(p)} 原本的下一個，也就是 ${nm(s)}。到目前為止，原本的串列一個指標都還沒改，就算在這裡停下來，串列也還是完好的。`, `Step 1: the new node's next points to whatever used to come after ${nm(p)}, which is ${nm(s)}. So far not a single pointer of the original list has changed; even if we stopped right here, the list would still be intact.`, `ステップ 1：新しいノードの next を、${nm(p)} のもともとの次、つまり ${nm(s)} に向けます。ここまで元のリストのポインタは 1 つも変えていないので、ここで止まってもリストは壊れていません。`) }));
    st.prev[x] = p;
    F.push(llView(st, { line: 4, node: hot, edge: { [`${x}>${p}:prev`]: 'active' }, msg: V.L(`第二步：新節點的 prev 指向 ${nm(p)}。新節點已經知道自己的前後鄰居是誰了，接下來換鄰居們認識它。`, `Step 2: the new node's prev points to ${nm(p)}. The new node now knows its neighbors on both sides; next, the neighbors get to know it.`, `ステップ 2：新しいノードの prev を ${nm(p)} に向けます。新しいノードは前後の隣が誰かをもう知っています。次は隣のノードたちが新しいノードを知る番です。`) }));
    const before = st.prev[s];
    st.prev[s] = x;
    F.push(llView(st, { line: 5, node: hot, edge: { [`${s}>${x}:prev`]: 'active' }, msg: V.L(`第三步：p.next 是 ${nm(s)}，它的 prev 原本指著 ${nm(before)}${s === before ? '（也就是自己）' : ''}，現在改成指向新節點 ${key}。`, `Step 3: p.next is ${nm(s)}. Its prev used to point to ${nm(before)}${s === before ? ' (that is, itself)' : ''}, and now it points to the new node ${key}.`, `ステップ 3：p.next は ${nm(s)} です。その prev はもともと ${nm(before)}${s === before ? '（つまり自分自身）' : ''}を指していましたが、新しいノード ${key} を指すように変えます。`) }));
    st.next[p] = x;
    F.push(llView(st, { line: 6, node: hot, edge: { [`${p}>${x}:next`]: 'active' }, msg: V.L(`第四步：${nm(p)} 的 next 改成指向新節點 ${key}。從哨兵出發往後走的人，現在會${atFront ? '第一個就' : '在最後'}遇到 ${key}。`, `Step 4: ${nm(p)}'s next now points to the new node ${key}. Anyone walking forward from the sentinel will now meet ${key} ${atFront ? 'first' : 'last'}.`, `ステップ 4：${nm(p)} の next を新しいノード ${key} に向けます。番兵から後ろへたどる人は、今度は${atFront ? '最初に' : '最後に'} ${key} に出会います。`) }));
    st.row.splice(st.row.indexOf(p) + 1, 0, x);
    delete st.float[x];
    F.push(llView(st, { line: 7, node: hot, msg: V.L(`完成，回傳新節點！不管串列原本有多長，插入都只改了 4 個指標，所以是 O(1)。現在從頭到尾是 ${llKeys(st).join(' → ')}。因為有哨兵，插在最前面、最後面，或是插進空的串列，用的都是同一段程式碼，不必另外處理「串列是空的」這種邊界情況。`, `Done: return the new node! However long the list was, inserting changed only 4 pointers, so it's O(1). From front to back the list is now ${llKeys(st).join(' → ')}. Thanks to the sentinel, inserting at the front, at the back or into an empty list all use the same code, with no separate handling for edge cases like "the list is empty."`, `完成です。新しいノードを返します！リストがどれだけ長くても、挿入で変えたポインタは 4 つだけなので O(1) です。今のリストは先頭から順に ${llKeys(st).join(' → ')} です。番兵があるおかげで、先頭への挿入も、末尾への挿入も、空のリストへの挿入も同じコードで済み、「リストが空」のような境界のケースを別に扱う必要はありません。`) }));
    return F;
  }

  // 搜尋：把每一步加進 F，回傳找到的節點 id（找不到回傳 null）
  function llSearch(st, key, F) {
    const nm = (id) => llName(st, id);
    let x = st.next.S;
    if (x === 'S') {
      F.push(llView(st, { line: 10, node: { S: 'bad' }, msg: V.L(`要找 ${key}。串列是空的，x = self.nil.next 一開始就是哨兵自己，while 的條件不成立，馬上就知道 ${key} 不在串列裡。`, `Looking for ${key}. The list is empty, so x = self.nil.next is the sentinel itself from the start. The while condition fails, and we know right away that ${key} isn't in the list.`, `${key} を探します。リストは空なので、x = self.nil.next は最初から番兵自身です。while の条件が成り立たず、${key} がリストにないことがすぐにわかります。`) }));
      return null;
    }
    F.push(llView(st, { line: 9, node: { [x]: 'compare' }, msg: V.L(`要找 ${key}。x = self.nil.next：從哨兵的下一個，也就是 ${nm(x)} 開始，沿著 next 一個一個往後看。`, `Looking for ${key}. x = self.nil.next: start from the node after the sentinel, ${nm(x)}, and look at the nodes one by one along next.`, `${key} を探します。x = self.nil.next：番兵の次、つまり ${nm(x)} から始めて、next に沿って 1 つずつ見ていきます。`) }));
    const seen = [];
    let count = 0;
    while (x !== 'S') {
      count++;
      const node = {};
      seen.forEach((id) => { node[id] = 'visited'; });
      if (st.label[x] === String(key)) {
        node[x] = 'found';
        F.push(llView(st, { line: 12, node, msg: V.L(`${nm(x)} 的 key 就是 ${key}，while 停下來，回傳這個節點：找到了！從前面數過來，一共看了 ${count} 個節點。最壞的情況要把整個串列看完，所以搜尋是 O(n)。`, `${upper1(nm(x))}'s key is ${key}, so the while loop stops and returns this node: found it! Counting from the front, we looked at ${pl(count, 'node')} in total. In the worst case the whole list has to be checked, so searching is O(n).`, `${nm(x)} の key がちょうど ${key} なので、while が止まり、このノードを返します。見つかりました！先頭から数えて、全部で ${count} 個のノードを見ました。最悪の場合はリスト全体を見なければならないので、探索は O(n) です。`) }));
        return x;
      }
      node[x] = 'compare';
      const nx = st.next[x];
      F.push(llView(st, { line: 11, node, msg: V.L(`${nm(x)} 的 key 是 ${st.label[x]}，不是 ${key}，執行 x = x.next 走到下一個${nx === 'S' ? '，下一個已經是哨兵 S 了' : `：${nm(nx)}`}。`, `${upper1(nm(x))}'s key is ${st.label[x]}, not ${key}, so run x = x.next to move on${nx === 'S' ? '. The next one is already the sentinel S.' : ` to ${nm(nx)}.`}`, `${nm(x)} の key は ${st.label[x]} で、${key} ではないので、x = x.next を実行して次へ進みます${nx === 'S' ? '。次はもう番兵 S です' : `：${nm(nx)}`}。`) }));
      seen.push(x);
      x = nx;
    }
    const node = { S: 'bad' };
    seen.forEach((id) => { node[id] = 'visited'; });
    F.push(llView(st, { line: 12, node, msg: V.L(`x 又回到了哨兵 S，代表 ${count} 個節點全部看過了，${key} 不在串列裡，所以 search 回傳 self.nil（也就是 S），意思就是「找不到」。有了哨兵，迴圈只要檢查「是不是回到 S」，不必另外擔心走到空指標。`, `x is back at the sentinel S, which means ${count === 1 ? 'the only node has' : `all ${count} nodes have`} been checked and ${key} isn't in the list. So search returns self.nil (that is, S), meaning "not found." With a sentinel, the loop only has to check "are we back at S?" and never has to worry about running into a null pointer.`, `x が番兵 S に戻ってきました。${count} 個のノードをすべて見たので、${key} はリストにありません。そこで search は self.nil（つまり S）を返し、これが「見つからない」という意味になります。番兵があれば、ループは「S に戻ったか」を確かめるだけでよく、空ポインタに行き当たる心配をしなくて済みます。`) }));
    return null;
  }

  function llSearchFrames(list, key) {
    const F = [];
    llSearch(llState(list), key, F);
    return F;
  }

  function llDeleteFrames(list, key) {
    const F = [], st = llState(list);
    const nm = (id) => llName(st, id);
    const x = llSearch(st, key, F);
    if (!x) return F;
    const p = st.prev[x], s = st.next[x];
    st.next[p] = s;
    F.push(llView(st, { line: 14, node: { [x]: 'current' }, edge: { [`${p}>${s}:next`]: 'active' }, msg: V.L(`要刪掉 ${key}。第一步 x.prev.next = x.next：讓它前面的 ${nm(p)} 的 next 跳過它，直接指向後面的 ${nm(s)}${p === s ? '，也就是指回自己' : ''}。`, `Now delete ${key}. Step 1, x.prev.next = x.next: the next of ${nm(p)}, the node before it, skips over it and points straight to ${nm(s)}, the node after it${p === s ? ', which means pointing back to itself' : ''}.`, `${key} を削除します。ステップ 1：x.prev.next = x.next。前にある ${nm(p)} の next がこのノードを飛ばして、後ろの ${nm(s)} を直接指すようにします${p === s ? '（つまり自分自身を指し返します）' : ''}。`) }));
    st.prev[s] = p;
    F.push(llView(st, { line: 15, node: { [x]: 'current' }, edge: { [`${s}>${p}:prev`]: 'active' }, msg: V.L(`第二步 x.next.prev = x.prev：讓後面的 ${nm(s)} 的 prev 指回 ${nm(p)}。現在不論從前面還是從後面走，都不會再經過 ${key} 了。`, `Step 2, x.next.prev = x.prev: the prev of ${nm(s)}, the node after it, points back to ${nm(p)}. Now, walking from either direction, nobody passes through ${key} anymore.`, `ステップ 2：x.next.prev = x.prev。後ろにある ${nm(s)} の prev を ${nm(p)} に向け直します。これで前からたどっても後ろからたどっても、もう ${key} を通ることはありません。`) }));
    const idx = st.row.indexOf(x);
    st.row.splice(idx, 1);
    st.float[x] = { x: LL.x0 + LL.gap * (idx - 0.5), y: LL.floatY };
    const keys = llKeys(st);
    F.push(llView(st, { line: 0, node: { [x]: 'dim' }, dimNode: x, msg: V.L(`${key} 已經離開串列了。它自己的 next、prev 其實還指著舊鄰居，但已經沒有任何節點指向它；在 Python 這種會自動回收記憶體的語言裡，它很快就會被清掉。刪除本身只改了 2 個指標，是 O(1)，真正花時間的是前面的搜尋。現在串列是 ${keys.length ? keys.join(' → ') : '空的'}。`, `${key} has left the list. Its own next and prev still point to its old neighbors, but no node points to it anymore; in a language like Python that reclaims memory automatically, it will soon be cleaned up. The deletion itself changed only 2 pointers, so it's O(1); the real time goes into the search before it. The list is now ${keys.length ? keys.join(' → ') : 'empty'}.`, `${key} はリストから外れました。自分の next と prev はまだ古い隣を指していますが、もうどのノードからも指されていません。Python のようにメモリを自動で回収する言語なら、すぐに片付けられます。削除そのもので変えたポインタは 2 つだけなので O(1) で、本当に時間がかかるのはその前の探索です。${keys.length ? `今のリストは ${keys.join(' → ')} です。` : 'リストは空になりました。'}`) }));
    return F;
  }

  function setupLinkedList(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['key', V.L('新的節點', 'New node', '新しいノード')], ['compare', V.L('搜尋時正在看的節點', 'Node being checked by the search', '探索中に見ているノード')], ['visited', V.L('已經看過的節點', 'Already checked', '見終わったノード')], ['found', V.L('找到了', 'Found', '見つかった')], ['current', V.L('正要被刪除的節點', 'Node about to be deleted', 'これから削除するノード')], ['active', V.L('剛剛改過的指標', 'Pointer just changed', '今変えたポインタ')]]);
    const sub = subStage(stage);
    let draw = null, lastSpec = '';
    const player = new V.Player(fig, (f) => {
      const spec = JSON.stringify(f.spec);
      if (spec !== lastSpec) {
        lastSpec = spec;
        draw = V.graph(sub, f.spec);
        const svg = sub.querySelector('svg');
        if (svg) svg.style.maxWidth = '660px';
      }
      draw(f);
    });
    const maxLen = V.narrow() ? 5 : 7;
    let list = [], uid = 0;
    const box = numberBox(V.rand(1, 99));
    const fresh = () => {
      list = [];
      const used = new Set();
      while (list.length < 4) {
        const k = V.rand(1, 99);
        if (!used.has(k)) { used.add(k); list.push({ id: 'n' + ++uid, key: k }); }
      }
      player.load(llIntro(list));
    };
    const insert = (front) => {
      if (list.length >= maxLen) {
        player.load([llView(llState(list), { line: 0, msg: V.L(`畫面已經放不下更多節點了（最多 ${maxLen} 個）。先刪除幾個，再來插入吧。`, `There's no room on screen for more nodes (at most ${maxLen}). Delete a few first, then insert again.`, `画面にはもうノードを置けません（最大 ${maxLen} 個）。いくつか削除してから、また挿入してください。`) })]);
        return;
      }
      const e = { id: 'n' + ++uid, key: readNumber(box) };
      const F = llInsertFrames(list, e.key, front, e.id);
      list = front ? [e, ...list] : [...list, e];
      box.value = String(V.rand(1, 99));
      playFrom(player, F, 0);
    };
    const pickKey = () => {
      const k = readNumber(box);
      box.value = String(k);
      return k;
    };
    player.extra.append(
      V.field(V.L('數字', 'Number', '数'), box),
      V.button(V.L('從前面插入', 'Insert at front', '先頭に挿入'), () => insert(true)),
      V.button(V.L('從後面插入', 'Insert at back', '末尾に挿入'), () => insert(false)),
      V.button(V.L('搜尋', 'Search', '探索'), () => playFrom(player, llSearchFrames(list, pickKey()), 0)),
      V.button(V.L('刪除', 'Delete', '削除'), () => {
        const k = pickKey();
        const F = llDeleteFrames(list, k);
        const idx = list.findIndex((e) => e.key === k);
        if (idx >= 0) list.splice(idx, 1);
        playFrom(player, F, 0);
      }),
      V.button(V.L('換一串新的', 'New list', '新しいリストにする'), fresh),
    );
    fresh();
    box.value = String(list[2].key);
  }

  /* ------------------------------------------------------------------ */
  /* ch10-lcrs：左孩子右兄弟                                              */
  /* ------------------------------------------------------------------ */
  const LCRS_SAMPLE = {
    label: 'A',
    children: [
      { label: 'B', children: [{ label: 'E' }, { label: 'F' }] },
      { label: 'C' },
      { label: 'D', children: [{ label: 'G' }, { label: 'H' }, { label: 'I' }] },
    ],
  };

  function lcrsFrames(root) {
    const nodes = [];
    const flat = (t, parent) => {
      const id = nodes.length;
      nodes.push({ label: t.label, kids: [], parent });
      (t.children || []).forEach((c) => { nodes[id].kids.push(flat(c, id)); });
      return id;
    };
    flat(root, -1);
    const n = nodes.length, left = Array(n).fill(-1), right = Array(n).fill(-1), F = [];
    const L = (id) => nodes[id].label;

    const general = (hl) => {
      const linkedBySibling = Array(n).fill(false);
      right.forEach((r) => { if (r >= 0) linkedBySibling[r] = true; });
      const build = (id) => {
        const v = nodes[id];
        const t = { label: v.label, cls: hl[id] || '', children: v.kids.map(build) };
        if (v.parent >= 0) {
          if (left[v.parent] === id) t.edgeCls = 'tree';
          else if (linkedBySibling[id]) t.edgeCls = 'dim';
        }
        return t;
      };
      return build(0);
    };
    const forest = (hl) => {
      const incoming = Array(n).fill(false);
      for (let k = 0; k < n; k++) {
        if (left[k] >= 0) incoming[left[k]] = true;
        if (right[k] >= 0) incoming[right[k]] = true;
      }
      const build = (id, cls) => (id < 0 ? null : {
        label: L(id), cls: hl[id] || '', edgeCls: cls,
        children: [build(left[id], 'tree'), build(right[id], 'path')],
      });
      const roots = [];
      for (let k = 0; k < n; k++) if (!incoming[k]) roots.push(build(k, ''));
      return roots;
    };
    const snap = (line, hl, msg) => F.push({ line, msg, gen: general(hl), bin: forest(hl) });

    const parents = nodes.map((v, id) => id).filter((id) => nodes[id].kids.length);
    const leaves = n - parents.length;
    const summary = parents.length
      ? V.L(`${parents.map((id) => `${L(id)} 有 ${nodes[id].kids.length} 個孩子`).join('、')}，其他 ${leaves} 個節點沒有孩子`, `${parents.map((id) => `${L(id)} has ${kidsEn(nodes[id].kids.length)}`).join(', ')}, and ${leaves === 1 ? 'the remaining node has' : `the other ${leaves} nodes have`} no children`, `${parents.map((id) => `${L(id)} には子が ${nodes[id].kids.length} 個`).join('、')}あり、ほかの ${leaves} 個のノードには子がありません`)
      : V.L(`只有一個節點 ${L(0)}，它沒有孩子`, `there is only one node, ${L(0)}, and it has no children`, `ノードは ${L(0)} の 1 つだけで、子はありません`);
    snap(3, {}, V.L(`上面是一棵一般的有根樹，每個節點的孩子數量都不一樣：${summary}。如果每個節點都準備一個「孩子陣列」，就得先猜要開多大。下面要把它改寫成每個節點只有兩個指標：left 指向第一個孩子，right 指向下一個兄弟。一開始只把樹根 ${L(0)} 放進堆疊（樹根沒有兄弟，right[${L(0)}] = None），下面的節點都還沒有連起來。`, `Above is an ordinary rooted tree, where nodes have different numbers of children: ${summary}. If every node kept a "child array," you'd have to guess how big to make it. Below, we'll rewrite it so that every node has just two pointers: left points to the first child and right points to the next sibling. To start, only the root ${L(0)} goes onto the stack (the root has no siblings, so right[${L(0)}] = None), and none of the nodes below are connected yet.`, `上は一般的な根付き木で、ノードごとに子の数がばらばらです：${summary}。ノードごとに「子の配列」を用意すると、どれくらいの大きさにするか先に見当をつけなければなりません。下では、各ノードがポインタを 2 つだけ持つ形に書き換えます。left は最初の子を、right は次の兄弟を指します。はじめは根 ${L(0)} だけをスタックに入れ（根には兄弟がないので right[${L(0)}] = None）、下のノードはまだどれもつながっていません。`));

    // 和 Python 的 to_lcrs 一樣，用一個堆疊記住「還沒處理孩子的節點」
    const stack = [0];
    const done = new Set();
    const names = (arr) => (arr.length ? `[${arr.map(L).join(', ')}]` : '[]');
    while (stack.length) {
      const before = stack.slice();
      const u = stack.pop();
      const ks = nodes[u].kids;
      left[u] = ks.length ? ks[0] : -1;
      const hl = {};
      done.forEach((id) => { hl[id] = 'visited'; });
      hl[u] = 'current';
      if (ks.length) hl[ks[0]] = 'key';
      const head = V.L(`堆疊裡是 ${names(before)}，拿出最上面的 ${L(u)}。`, `The stack holds ${names(before)}; pop the top one, ${L(u)}. `, `スタックの中身は ${names(before)} で、いちばん上の ${L(u)} を取り出します。`);
      snap(8, hl, ks.length
        ? V.L(`${head}${L(u)} 有 ${ks.length} 個孩子（${ks.map(L).join('、')}），但它只需要記住第一個：left[${L(u)}] = ${L(ks[0])}。${ks.length > 1 ? `其他孩子等一下會從 ${L(ks[0])} 開始，用 right 一個接一個串起來。` : ''}`, `${head}${L(u)} has ${kidsEn(ks.length)} (${ks.map(L).join(', ')}), ${ks.length > 1 ? 'but it only needs to remember the first' : 'and that one is its first child'}: left[${L(u)}] = ${L(ks[0])}.${ks.length > 1 ? ` The other children will be strung together one after another with right, starting from ${L(ks[0])}.` : ''}`, `${head}${L(u)} には子が ${ks.length} 個（${ks.map(L).join('、')}）ありますが、覚えておくのは最初の 1 つだけです：left[${L(u)}] = ${L(ks[0])}。${ks.length > 1 ? `ほかの子は、このあと ${L(ks[0])} から始めて right で 1 つずつつないでいきます。` : ''}`)
        : V.L(`${head}${L(u)} 沒有孩子，所以 left[${L(u)}] = None，也沒有孩子要放進堆疊。`, `${head}${L(u)} has no children, so left[${L(u)}] = None, and there are no children to push onto the stack.`, `${head}${L(u)} には子がないので left[${L(u)}] = None で、スタックに入れる子もありません。`));
      for (let i = 0; i < ks.length; i++) {
        const c = ks[i], nx = i + 1 < ks.length ? ks[i + 1] : -1;
        right[c] = nx;
        stack.push(c);
        const h2 = {};
        done.forEach((id) => { h2[id] = 'visited'; });
        h2[u] = 'current';
        h2[c] = 'key';
        if (nx >= 0) h2[nx] = 'compare';
        snap(10, h2, nx >= 0
          ? V.L(`${L(c)} 的下一個兄弟是 ${L(nx)}，所以 right[${L(c)}] = ${L(nx)}，然後把 ${L(c)} 放進堆疊，等一下再處理它自己的孩子。`, `${L(c)}'s next sibling is ${L(nx)}, so right[${L(c)}] = ${L(nx)}. Then push ${L(c)} onto the stack; its own children will be handled later.`, `${L(c)} の次の兄弟は ${L(nx)} なので right[${L(c)}] = ${L(nx)} です。それから ${L(c)} をスタックに入れ、その子はあとで処理します。`)
          : V.L(`${L(c)} 是 ${L(u)} 的最後一個孩子，right[${L(c)}] = None。${L(c)} 也放進堆疊，現在堆疊是 ${names(stack)}。`, `${L(c)} is ${L(u)}'s last child, so right[${L(c)}] = None. ${L(c)} goes onto the stack too, and the stack is now ${names(stack)}.`, `${L(c)} は ${L(u)} の最後の子なので right[${L(c)}] = None です。${L(c)} もスタックに入れ、今のスタックは ${names(stack)} です。`));
      }
      done.add(u);
    }

    if (parents.length) {
      const best = parents.reduce((a, b) => (nodes[b].kids.length > nodes[a].kids.length ? b : a));
      const chain = nodes[best].kids.map(L).join(' → ');
      snap(12, { [best]: 'current' }, V.L(`堆疊空了，回傳 left 和 right，全部連好了！下面這棵二元樹裡，往左下的邊是 left（第一個孩子），往右下的邊是 right（下一個兄弟）。想列出 ${L(best)} 的所有孩子，就先走一次 left，再沿著 right 一路走到底：${chain}。每個節點固定只用兩個指標，${n} 個節點只需要 O(n) 的空間，不管孩子有多少個。`, `The stack is empty, so return left and right: everything is connected! In the binary tree below, edges going down to the left are left (first child) and edges going down to the right are right (next sibling). To list all of ${L(best)}'s children, take left once, then follow right all the way to the end: ${chain}. Every node uses exactly two pointers, so ${n} nodes need only O(n) space, no matter how many children there are.`, `スタックが空になったので、left と right を返します。全部つながりました！下の二分木では、左下へ向かう辺が left（最初の子）、右下へ向かう辺が right（次の兄弟）です。${L(best)} の子をすべて並べたいときは、left を 1 回たどってから right を最後までたどります：${chain}。どのノードも使うポインタは 2 つだけなので、子がいくつあっても、${n} 個のノードに必要な領域は O(n) です。`));
    } else {
      snap(12, {}, V.L(`只有一個節點時，left 和 right 都是 None，轉換之後還是同一個節點。`, `With only one node, left and right are both None, and after the conversion it's still that same single node.`, `ノードが 1 つだけのときは left も right も None で、変換したあとも同じ 1 つのノードのままです。`));
    }
    return F;
  }

  function randomTree(n) {
    const kids = [[]];
    for (let i = 1; i < n; i++) {
      let p;
      do { p = V.rand(0, i - 1); } while (kids[p].length >= 3);
      kids.push([]);
      kids[p].push(i);
    }
    // 依照「一層一層」的順序重新命名，讓兄弟由左到右按字母排列
    const order = [], q = [0];
    while (q.length) {
      const u = q.shift();
      order.push(u);
      kids[u].forEach((c) => q.push(c));
    }
    const name = {};
    order.forEach((u, k) => { name[u] = String.fromCharCode(65 + k); });
    const build = (u) => ({ label: name[u], children: kids[u].map(build) });
    return build(0);
  }

  function setupLcrs(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [['current', V.L('正在處理的節點', 'Node being processed', '処理中のノード')], ['key', V.L('剛被連上的節點', 'Node just connected', 'つないだばかりのノード')], ['tree', V.L('left：第一個孩子', 'left: first child', 'left：最初の子')], ['path', V.L('right：下一個兄弟', 'right: next sibling', 'right：次の兄弟')], ['dim', V.L('改由兄弟串起來的邊', 'Edge replaced by a sibling link', '兄弟のつながりに置き換わった辺')]]);
    const top = subStage(stage, V.L('原本的有根樹（孩子數量不固定）', 'The original rooted tree (any number of children)', '元の根付き木（子の数は決まっていない）'));
    const bottom = subStage(stage, V.L('左孩子右兄弟（left-child, right-sibling）：每個節點只有兩個指標', 'Left-child, right-sibling: every node has just two pointers', '左の子・右の兄弟（left-child, right-sibling）：各ノードはポインタを 2 つだけ持つ'));
    const drawGen = V.tree(top, { gapX: 46, gapY: 62, label: V.L('原本的有根樹', 'Original rooted tree', '元の根付き木') });
    const drawBin = V.tree(bottom, { binary: true, gapX: 40, gapY: 54, label: V.L('轉換後的二元樹', 'Binary tree after conversion', '変換後の二分木') });
    const player = new V.Player(fig, (f) => {
      drawGen({ tree: f.gen });
      drawBin({ forest: f.bin });
    });
    player.extra.append(
      V.button(V.L('換一棵隨機的樹', 'New random tree', '別のランダムな木にする'), () => player.load(lcrsFrames(randomTree(V.rand(7, V.narrow() ? 8 : 10))))),
      V.button(V.L('回到範例樹', 'Back to the sample tree', 'サンプルの木に戻す'), () => player.load(lcrsFrames(LCRS_SAMPLE))),
    );
    player.load(lcrsFrames(LCRS_SAMPLE));
  }

  /* ------------------------------------------------------------------ */
  V.register('ch10-matrix-layout', setupLayout, () => [
    layoutFrames([[11, 12, 13, 14], [21, 22, 23, 24], [31, 32, 33, 34]], 'row'),
    layoutFrames([[11, 12, 13, 14], [21, 22, 23, 24], [31, 32, 33, 34]], 'col'),
    layoutFrames([[5]], 'row'),
  ]);
  V.register('ch10-stack', setupStack, () => [
    stackFrames(3, [['push', 4], ['push', 9], ['push', 2], ['push', 7], ['pop'], ['push', 5], ['pop'], ['pop'], ['pop'], ['pop']]),
    stackFrames(2, []),
  ]);
  V.register('ch10-queue', setupQueue, () => [
    queueFrames(4, [['enq', 1], ['enq', 2], ['enq', 3], ['deq'], ['deq'], ['enq', 4], ['enq', 5], ['enq', 6], ['enq', 7], ['deq'], ['deq'], ['deq'], ['deq'], ['deq']]),
  ]);
  V.register('ch10-linked-list', setupLinkedList, () => {
    const list = [{ id: 'n1', key: 12 }, { id: 'n2', key: 47 }, { id: 'n3', key: 8 }];
    return [
      llIntro(list),
      llInsertFrames(list, 30, true, 'n9'),
      llInsertFrames(list, 30, false, 'n9'),
      llInsertFrames([], 5, true, 'n9'),
      llInsertFrames([], 5, false, 'n9'),
      llSearchFrames(list, 8),
      llSearchFrames(list, 99),
      llSearchFrames([], 3),
      llDeleteFrames(list, 47),
      llDeleteFrames(list, 12),
      llDeleteFrames(list, 8),
      llDeleteFrames([{ id: 'n1', key: 6 }], 6),
      llDeleteFrames(list, 50),
    ];
  });
  V.register('ch10-lcrs', setupLcrs, () => [
    lcrsFrames(LCRS_SAMPLE),
    lcrsFrames({ label: 'A' }),
    lcrsFrames({ label: 'A', children: [{ label: 'B', children: [{ label: 'C' }] }] }),
  ]);
})();
