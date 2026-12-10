/*
 * 第 28 章 矩陣運算 ＋ 附錄 D 矩陣：互動圖解
 *   ch28-lup            LUP 分解一步一步：找主元、換列、記下乘數、消去，再用前代與回代解出 x
 *   ch28-pivot-error    不換列會怎樣：一個很小的主元，讓浮點數算出離譜的答案
 *   ch28-least-squares  最小平方法：拖拉資料點，看最適合的直線（或拋物線）和殘差
 *   appD-transform      2 × 2 矩陣把單位正方形變成什麼形狀；行列式就是「有方向的面積」
 *   appD-row-echelon    用列運算化成階梯形：數出秩（rank），順便算出行列式
 */
(() => {
  'use strict';
  const V = window.AlgoViz;
  const MINUS = '−';
  const neg = (s) => String(s).replace(/-/g, MINUS);
  const range = (n) => Array.from({ length: n }, (_, i) => i);

  /* ------------------------------------------------------------------ */
  /* 共用：精確的分數（圖解裡的數字都很小，一般的整數就夠用）           */
  /* ------------------------------------------------------------------ */
  const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) { const t = a % b; a = b; b = t; } return a || 1; };
  const Q = (n, d = 1) => { if (d < 0) { n = -n; d = -d; } const g = gcd(n, d); return { n: n / g + 0, d: d / g }; };
  const qsub = (x, y) => Q(x.n * y.d - y.n * x.d, x.d * y.d);
  const qmul = (x, y) => Q(x.n * y.n, x.d * y.d);
  const qdiv = (x, y) => Q(x.n * y.d, x.d * y.n);
  const qabs = (x) => Q(Math.abs(x.n), x.d);
  const qcmp = (x, y) => x.n * y.d - y.n * x.d;
  const qzero = (x) => x.n === 0;
  const qstr = (x) => (x.n < 0 ? MINUS : '') + Math.abs(x.n) + (x.d === 1 ? '' : '/' + x.d);
  const qp = (x) => (x.n < 0 || x.d !== 1 ? `(${qstr(x)})` : qstr(x));
  const toQ = (M) => M.map((r) => r.map((v) => Q(v)));
  const ONE = Q(1), ZERO = Q(0);
  const rowText = (row) => `[${row.map(qstr).join(', ')}]`;

  /** 用分數做高斯消去，回傳行列式（給隨機題目檢查「不是奇異矩陣」用）。 */
  function detQ(M) {
    const A = toQ(M), n = A.length;
    let det = ONE;
    for (let k = 0; k < n; k++) {
      let p = k;
      while (p < n && qzero(A[p][k])) p++;
      if (p === n) return ZERO;
      if (p !== k) { [A[p], A[k]] = [A[k], A[p]]; det = Q(-det.n, det.d); }
      det = qmul(det, A[k][k]);
      for (let i = k + 1; i < n; i++) {
        const m = qdiv(A[i][k], A[k][k]);
        for (let j = k; j < n; j++) A[i][j] = qsub(A[i][j], qmul(m, A[k][j]));
      }
    }
    return det;
  }

  /* 給 SVG 用的小工具：顏色一律透過 style 使用 CSS 變數（附上備用色） */
  const S = (tag, attrs, style, parent) => {
    const e = V.svg(tag, attrs || {});
    if (style) e.setAttribute('style', style);
    if (parent) parent.append(e);
    return e;
  };
  const C = {
    ink: 'var(--ink, #2b221c)', muted: 'var(--muted, #7d6e63)', line: 'var(--line, rgba(130,90,50,.13))',
    strong: 'var(--line-strong, rgba(130,90,50,.25))', key: 'var(--c-key, #0a84ff)', swap: 'var(--c-swap, #ff453a)',
    compare: 'var(--c-compare, #ffc21a)', current: 'var(--c-current, #ff9500)', pivot: 'var(--c-pivot, #b05de0)',
    path: 'var(--c-path, #5e5ce6)', sorted: 'var(--c-sorted, #30c35a)',
  };
  let uid = 0;
  /** 把滑鼠／手指的位置換成 SVG 座標。 */
  const svgPoint = (svg, e) => {
    const m = svg.getScreenCTM();
    if (!m) return null;
    const pt = svg.createSVGPoint();
    pt.x = e.clientX;
    pt.y = e.clientY;
    return pt.matrixTransform(m.inverse());
  };
  const arrowHead = (x1, y1, x2, y2, size) => {
    const len = Math.hypot(x2 - x1, y2 - y1) || 1;
    const ux = (x2 - x1) / len, uy = (y2 - y1) / len;
    const bx = x2 - ux * size, by = y2 - uy * size, px = -uy * size * 0.5, py = ux * size * 0.5;
    return `${x2},${y2} ${bx + px},${by + py} ${bx - px},${by - py}`;
  };

  /* ------------------------------------------------------------------ */
  /* 1. ch28-lup：LUP 分解與解方程組                                     */
  /* ------------------------------------------------------------------ */
  function lupFrames(A0, b0) {
    const n = A0.length;
    const U = toQ(A0), b = b0.map((v) => Q(v));
    const L = range(n).map((i) => range(n).map((j) => (i === j ? ONE : j > i ? ZERO : null)));
    const perm = range(n), y = Array(n).fill(null), x = Array(n).fill(null);
    const labels = range(n).map(String);
    const F = [];
    let done = 0, maxDen = 1;
    const snap = (o) => {
      const us = {}, ls = {};
      for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {
          if (j < i && j < done) us[`${i},${j}`] = 'dim';
          if (j > i) ls[`${i},${j}`] = 'dim';
          maxDen = Math.max(maxDen, U[i][j].d, L[i][j] ? L[i][j].d : 1);
        }
      }
      Object.assign(us, o.us || {});
      Object.assign(ls, o.ls || {});
      F.push({
        line: o.line,
        msg: o.msg,
        u: { grid: U.map((r) => r.map(qstr)), states: us, rowStates: o.ur || {}, colStates: o.uc || {}, rowLabels: labels, colLabels: labels },
        l: { grid: L.map((r) => r.map((v) => (v ? qstr(v) : null))), states: ls, rowStates: o.lr || {}, colStates: o.lc || {}, rowLabels: labels, colLabels: labels },
        v: {
          grid: range(n).map((i) => [String(perm[i]), qstr(b[i]), y[i] ? qstr(y[i]) : null, x[i] ? qstr(x[i]) : null]),
          states: o.vs || {}, rowLabels: labels, colLabels: ['perm', 'Pb', 'y', 'x'],
        },
      });
    };

    snap({ line: 1, msg: V.L(
      `我們要解 ${n} 條方程式、${n} 個未知數的 Ax = b。左邊的表一開始就是 A，消去完會變成上三角的 U；中間的 L 先只有對角線上的 1，空格等著填乘數；右邊的 perm 記錄每一列原本是第幾列，Pb 是跟著一起換列的 b（也就是 b[perm[i]]）。`,
      `We want to solve Ax = b: ${n} equations in ${n} unknowns. The table on the left starts out as A and becomes the upper-triangular U once elimination is done. The L in the middle has only the 1s on its diagonal for now; its empty cells are waiting for multipliers. On the right, perm records which original row each row came from, and Pb is b with its rows swapped right along with A (that is, b[perm[i]]).`,
      `${n} 本の方程式、${n} 個の未知数をもつ Ax = b を解きます。左の表は最初は A そのもので、消去が終わると上三角行列 U になります。真ん中の L はいまは対角線の 1 だけで、空いたマスには乗数が入ります。右の perm は各行がもともと何行目だったかを記録し、Pb は A と一緒に行を入れ替えた b（つまり b[perm[i]]）です。`) });

    for (let k = 0; k < n; k++) {
      let r = k;
      for (let i = k + 1; i < n; i++) if (qcmp(qabs(U[i][k]), qabs(U[r][k])) > 0) r = i;
      const cand = {};
      for (let i = k; i < n; i++) cand[`${i},${k}`] = 'compare';
      const list = range(n).slice(k).map((i) => qstr(U[i][k])).join(V.L('、', ', ', '、'));
      if (qzero(U[r][k])) {
        snap({ line: 9, us: cand, uc: { [k]: 'compare' }, msg: V.L(
          `${k < n - 1 ? `行 ${k} 從列 ${k} 往下全都是 0（${list}）` : `最後一行只剩列 ${k} 這一格，而它是 0`}，找不到可以當主元的數字。這代表 A 是奇異（singular）矩陣：它的某一行可以由其他行組合出來，Ax = b 不會有唯一解，所以程式在這裡丟出 ValueError，誠實地回報「沒辦法」。`,
          `${k < n - 1 ? `In column ${k}, every entry from row ${k} down is 0 (${list})` : `The last column has just one cell left, in row ${k}, and it is 0`}, so there is no number we can use as a pivot. That means A is a singular matrix: one of its columns can be built from the others, so Ax = b has no unique solution. The code raises a ValueError here and honestly reports "this can't be done."`,
          `${k < n - 1 ? `列 ${k} は行 ${k} から下がすべて 0（${list}）` : `最後の列には行 ${k} のマスしか残っておらず、それが 0`}で、ピボットにできる数がありません。これは A が特異（singular）行列だということです。ある列がほかの列の組み合わせで作れてしまうので、Ax = b にはただ一つの解がありません。そこでプログラムはここで ValueError を投げ、「解けません」と正直に知らせます。`) });
        F.maxDen = maxDen;
        return F;
      }
      cand[`${r},${k}`] = 'pivot';
      const where = r === k
        ? V.L(`它剛好就在列 ${k}，不用換列。`, `It is already in row ${k}, so no swap is needed.`, `ちょうど行 ${k} にあるので、行の入れ替えはいりません。`)
        : V.L(`它在列 ${r}，等一下要把整列換到列 ${k}。`, `It is in row ${r}, so in a moment we will swap that whole row up to row ${k}.`, `行 ${r} にあるので、このあと行ごと行 ${k} へ入れ替えます。`);
      snap({
        line: 7, us: cand, uc: { [k]: 'compare' },
        msg: k < n - 1
          ? V.L(`現在處理行 ${k}。從列 ${k} 往下看這一行：${list}。絕對值最大的是 ${qstr(U[r][k])}，選它當主元（pivot）；${where}`,
            `Now we work on column ${k}. Reading down this column from row ${k}: ${list}. The one with the largest absolute value is ${qstr(U[r][k])}, so it becomes the pivot. ${where}`,
            `いまは列 ${k} を処理します。行 ${k} から下へこの列を見ると ${list} です。絶対値がいちばん大きいのは ${qstr(U[r][k])} なので、これをピボット（pivot）に選びます。${where}`)
          : V.L(`來到最後一行，只剩列 ${k} 了。它在對角線上的數字 ${qstr(U[k][k])} 不是 0，就是最後一個主元。`,
            `We have reached the last column, and only row ${k} is left. Its diagonal entry ${qstr(U[k][k])} is not 0, so it is the final pivot.`,
            `最後の列まで来ました。残っているのは行 ${k} だけです。対角線上の数 ${qstr(U[k][k])} は 0 ではないので、これが最後のピボットです。`),
      });
      if (r !== k) {
        [U[k], U[r]] = [U[r], U[k]];
        [perm[k], perm[r]] = [perm[r], perm[k]];
        [b[k], b[r]] = [b[r], b[k]];
        for (let j = 0; j < k; j++) [L[k][j], L[r][j]] = [L[r][j], L[k][j]];
        const us = {}, ls = {}, vs = {};
        for (let j = 0; j < n; j++) { us[`${k},${j}`] = 'swap'; us[`${r},${j}`] = 'swap'; }
        for (let j = 0; j < k; j++) { ls[`${k},${j}`] = 'swap'; ls[`${r},${j}`] = 'swap'; }
        [0, 1].forEach((j) => { vs[`${k},${j}`] = 'swap'; vs[`${r},${j}`] = 'swap'; });
        snap({
          line: 11, us, ls, vs,
          msg: V.L(`把列 ${k} 和列 ${r} 整列交換，主元 ${qstr(U[k][k])} 就站到對角線上了。perm 和 Pb 也跟著換` +
            (k ? `；L 裡已經記好的乘數（${k === 1 ? '行 0' : `行 0 到行 ${k - 1}`}）同樣一起搬家，紀錄才對得上。` : '。'),
          `Swap rows ${k} and ${r} as whole rows, and the pivot ${qstr(U[k][k])} now sits on the diagonal. perm and Pb are swapped too` +
            (k ? `, and the multipliers already recorded in L (${k === 1 ? 'column 0' : `columns 0 to ${k - 1}`}) move along with them so the records still line up.` : '.'),
          `行 ${k} と行 ${r} を丸ごと入れ替えると、ピボット ${qstr(U[k][k])} が対角線に来ます。perm と Pb も一緒に入れ替えます` +
            (k ? `。L にすでに記録した乗数（${k === 1 ? '列 0' : `列 0 から列 ${k - 1}`}）も一緒に引っ越すので、記録がずれません。` : '。')),
        });
      }
      for (let i = k + 1; i < n; i++) {
        const old = U[i][k];
        const m = qdiv(old, U[k][k]);
        L[i][k] = m;
        if (qzero(m)) {
          snap({ line: 13, us: { [`${k},${k}`]: 'pivot', [`${i},${k}`]: 'compare' }, ls: { [`${i},${k}`]: 'key' }, msg: V.L(
            `列 ${i} 在行 ${k} 本來就是 0，乘數是 0 ÷ ${qp(U[k][k])} = 0。這一列不用動，只要記下 L[${i}][${k}] = 0。`,
            `Row ${i} already has a 0 in column ${k}, so the multiplier is 0 ÷ ${qp(U[k][k])} = 0. This row stays as it is; we just record L[${i}][${k}] = 0.`,
            `行 ${i} の列 ${k} はもともと 0 なので、乗数は 0 ÷ ${qp(U[k][k])} = 0 です。この行は何もしなくてよく、L[${i}][${k}] = 0 と記録するだけです。`) });
          continue;
        }
        for (let j = k; j < n; j++) U[i][j] = qsub(U[i][j], qmul(m, U[k][j]));
        const us = { [`${k},${k}`]: 'pivot' };
        for (let j = k; j < n; j++) us[`${i},${j}`] = 'changed';
        snap({
          line: 15, us, ls: { [`${i},${k}`]: 'key' },
          msg: V.L(
            `列 ${i} 的乘數是 ${qstr(old)} ÷ ${qp(U[k][k])} = ${qstr(m)}。把列 ${i} 減掉列 ${k} 的 ${qstr(m)} 倍，行 ${k} 的 ${qstr(old)} 就被消成 0，這一列變成 ${rowText(U[i])}；乘數 ${qstr(m)} 記到 L[${i}][${k}]。`,
            `The multiplier for row ${i} is ${qstr(old)} ÷ ${qp(U[k][k])} = ${qstr(m)}. Subtract ${qstr(m)} times row ${k} from row ${i}: the ${qstr(old)} in column ${k} becomes 0, and the row turns into ${rowText(U[i])}. The multiplier ${qstr(m)} goes into L[${i}][${k}].`,
            `行 ${i} の乗数は ${qstr(old)} ÷ ${qp(U[k][k])} = ${qstr(m)} です。行 ${i} から行 ${k} の ${qstr(m)} 倍を引くと、列 ${k} の ${qstr(old)} が 0 に消え、この行は ${rowText(U[i])} になります。乗数 ${qstr(m)} は L[${i}][${k}] に記録します。`),
        });
      }
      done = k + 1;
    }

    const diag = {};
    for (let i = 0; i < n; i++) diag[`${i},${i}`] = 'pivot';
    snap({ line: 0, us: diag, msg: V.L(
      `分解完成！左邊的 U 是上三角矩陣（對角線上是主元），中間的 L 是對角線全是 1 的下三角矩陣，perm = [${perm.join(', ')}] 記錄了換列的方式，三者合起來就是 PA = LU。這一步是整個過程最花力氣的部分，但只要做一次，之後換任何一個 b 都能很快解出來。`,
      `The decomposition is done! The U on the left is upper triangular (the pivots sit on its diagonal), the L in the middle is lower triangular with 1s all along its diagonal, and perm = [${perm.join(', ')}] records how the rows were swapped. Together they say PA = LU. This was the most expensive part of the whole process, but you only do it once; after that, any new b can be solved quickly.`,
      `分解が完成しました！左の U は上三角行列（対角線にピボットが並びます）、真ん中の L は対角線がすべて 1 の下三角行列、perm = [${perm.join(', ')}] は行の入れ替え方を記録しています。三つを合わせると PA = LU です。ここが全体でいちばん手間のかかる部分ですが、一度やっておけば、あとはどんな b に変わってもすぐに解けます。`) });

    for (let i = 0; i < n; i++) {
      let s = b[i];
      const terms = [];
      for (let j = 0; j < i; j++) { s = qsub(s, qmul(L[i][j], y[j])); terms.push(`${qp(L[i][j])} × ${qp(y[j])}`); }
      y[i] = s;
      const ls = {}, vs = { [`${i},2`]: 'changed', [`${i},1`]: 'compare' };
      for (let j = 0; j < i; j++) { ls[`${i},${j}`] = 'compare'; vs[`${j},2`] = 'compare'; }
      snap({
        line: 19, ls, vs,
        msg: i
          ? V.L(`前代（forward substitution）：解 Ly = Pb。y[${i}] = ${qstr(b[i])} − (${terms.join(' + ')}) = ${qstr(s)}。L 是下三角，所以只會用到上面已經求好的 y。`,
            `Forward substitution: solve Ly = Pb. y[${i}] = ${qstr(b[i])} − (${terms.join(' + ')}) = ${qstr(s)}. L is lower triangular, so we only use y values we have already found above.`,
            `前進代入（forward substitution）：Ly = Pb を解きます。y[${i}] = ${qstr(b[i])} − (${terms.join(' + ')}) = ${qstr(s)}。L は下三角なので、上ですでに求めた y しか使いません。`)
          : V.L(`前代（forward substitution）：解 Ly = Pb。L 的第 0 列只有對角線上的 1，所以 y[0] 直接就是 Pb 的第一個數：y[0] = ${qstr(s)}。`,
            `Forward substitution: solve Ly = Pb. Row 0 of L has nothing but the 1 on its diagonal, so y[0] is simply the first number of Pb: y[0] = ${qstr(s)}.`,
            `前進代入（forward substitution）：Ly = Pb を解きます。L の 0 行目は対角線の 1 だけなので、y[0] は Pb の最初の数そのものです：y[0] = ${qstr(s)}。`),
      });
    }
    for (let i = n - 1; i >= 0; i--) {
      let s = y[i];
      const terms = [];
      for (let j = i + 1; j < n; j++) { s = qsub(s, qmul(U[i][j], x[j])); terms.push(`${qp(U[i][j])} × ${qp(x[j])}`); }
      x[i] = qdiv(s, U[i][i]);
      const us = { [`${i},${i}`]: 'pivot' }, vs = { [`${i},3`]: 'changed', [`${i},2`]: 'compare' };
      for (let j = i + 1; j < n; j++) { us[`${i},${j}`] = 'compare'; vs[`${j},3`] = 'compare'; }
      const top = terms.length ? `(${qstr(y[i])} − (${terms.join(' + ')}))` : qp(y[i]);
      snap({
        line: 23, us, vs,
        msg: V.L(`回代（back substitution）：解 Ux = y，從最下面往上。x[${i}] = ${top} ÷ ${qp(U[i][i])} = ${qstr(x[i])}。` +
          (i === n - 1 ? 'U 的最後一列只剩一個未知數，所以最先解出來。' : ''),
        `Back substitution: solve Ux = y, working from the bottom up. x[${i}] = ${top} ÷ ${qp(U[i][i])} = ${qstr(x[i])}.` +
          (i === n - 1 ? ' The last row of U has only one unknown, so it gets solved first.' : ''),
        `後退代入（back substitution）：Ux = y を下から上へ解きます。x[${i}] = ${top} ÷ ${qp(U[i][i])} = ${qstr(x[i])}。` +
          (i === n - 1 ? 'U の最後の行には未知数が一つしかないので、最初に解けます。' : '')),
      });
    }
    const vs = {};
    for (let i = 0; i < n; i++) vs[`${i},3`] = 'found';
    snap({ line: 24, vs, msg: V.L(
      `解出來了：x = (${x.map(qstr).join(', ')})。把它代回原本的 ${n} 條方程式，每一條都剛好成立。回頭看看，整個過程只有四個動作：找最大的主元並換列、消去並記下乘數、前代、回代。`,
      `Solved: x = (${x.map(qstr).join(', ')}). Plug it back into the original ${n} equations and every one of them holds exactly. Looking back, the whole process used just four moves: pick the largest pivot and swap rows, eliminate while recording the multipliers, forward substitution, and back substitution.`,
      `解けました：x = (${x.map(qstr).join(', ')})。もとの ${n} 本の方程式に代入すると、どれもぴったり成り立ちます。振り返ると、やったことは四つだけです。いちばん大きいピボットを選んで行を入れ替える、消去して乗数を記録する、前進代入、後退代入。`) });
    F.maxDen = maxDen;
    F.x = x;
    return F;
  }

  const LUP_PRESETS = {
    basic: { A: [[1, -1, -1], [-2, 5, 5], [-2, 2, 4]], b: [1, 4, 0] },
    zero: { A: [[0, 2, 1], [1, 1, 2], [2, 1, 1]], b: [3, 1, 3] },
    four: { A: [[2, 1, 0, 3], [4, 1, 1, 6], [-2, 3, 2, 1], [6, 2, 1, 4]], b: [7, 11, 3, 13] },
    singular: { A: [[1, 2, 3], [2, 4, 6], [1, 0, 1]], b: [1, 2, 3] },
  };

  function randomSystem(n) {
    for (let tries = 0; tries < 300; tries++) {
      const A = range(n).map(() => range(n).map(() => V.rand(-4, 6)));
      if (qzero(detQ(A))) continue;
      const x = range(n).map(() => V.rand(-3, 4));
      const b = A.map((row) => row.reduce((s, v, j) => s + v * x[j], 0));
      const F = lupFrames(A, b);
      if (F.maxDen <= 12) return { A, b, F };
    }
    const p = LUP_PRESETS.basic;
    return { A: p.A, b: p.b, F: lupFrames(p.A, p.b) };
  }

  function setupLup(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const box = V.el('div');
    box.setAttribute('style', 'display:flex;flex-wrap:wrap;gap:0.6rem 1.4rem;justify-content:center;align-items:flex-start');
    const parts = [V.el('div'), V.el('div'), V.el('div')];
    box.append(...parts);
    stage.replaceChildren(box);
    V.legend(fig, [
      ['pivot', V.L('主元（pivot）', 'Pivot', 'ピボット（pivot）')],
      ['compare', V.L('正在看的數字', 'Number being examined', '注目している数')],
      ['swap', V.L('剛剛交換的列', 'Rows just swapped', '入れ替えたばかりの行')],
      ['changed', V.L('剛剛更新的數字', 'Number just updated', '更新したばかりの数')],
      ['key', V.L('剛記下的乘數', 'Multiplier just recorded', '記録したばかりの乗数')],
      ['found', V.L('解出來的 x', 'Solved x', '求めた x')],
    ]);
    const rU = V.matrix(parts[0], { caption: V.L('U：消去中的矩陣（一開始是 A）', 'U: the matrix being eliminated (starts as A)', 'U：消去中の行列（最初は A）'), corner: 'U' });
    const rL = V.matrix(parts[1], { caption: V.L('L：記下來的乘數', 'L: the recorded multipliers', 'L：記録した乗数'), corner: 'L' });
    const rV = V.matrix(parts[2], { caption: V.L('換列紀錄與解', 'Row swaps and the solution', '行の入れ替えの記録と解'), corner: '' });
    const player = new V.Player(fig, (f) => { rU(f.u); rL(f.l); rV(f.v); });
    const run = (p) => player.load(lupFrames(p.A, p.b));
    player.extra.append(
      V.button(V.L('換一組隨機的 3 × 3', 'Random 3 × 3', 'ランダムな 3 × 3'), () => player.load(randomSystem(3).F)),
      V.button(V.L('左上角是 0 的情況', 'Zero in the top-left corner', '左上が 0 の場合'), () => run(LUP_PRESETS.zero)),
      V.button(V.L('4 × 4 的例子', 'A 4 × 4 example', '4 × 4 の例'), () => run(LUP_PRESETS.four)),
      V.button(V.L('奇異矩陣', 'Singular matrix', '特異行列'), () => run(LUP_PRESETS.singular)),
      V.button(V.L('回到正文的例子', 'Back to the example in the text', '本文の例に戻る'), () => run(LUP_PRESETS.basic)),
    );
    run(LUP_PRESETS.basic);
  }

  function lupSelftest() {
    const out = [];
    Object.values(LUP_PRESETS).forEach((p) => {
      const F = lupFrames(p.A, p.b);
      if (F.x) {
        // 把解代回去檢查：A x 一定要等於 b
        p.A.forEach((row, i) => {
          let s = ZERO;
          row.forEach((v, j) => { s = qsub(s, qmul(Q(-v), F.x[j])); });
          if (qcmp(s, Q(p.b[i])) !== 0) throw new Error(`LUP 解錯了：第 ${i} 條方程式不成立`);
        });
      }
      out.push(F);
    });
    out.push(lupFrames([[3]], [6]));
    return out;
  }

  /* ------------------------------------------------------------------ */
  /* 2. ch28-pivot-error：很小的主元會出什麼事                           */
  /* ------------------------------------------------------------------ */
  const SUP = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
  const sup = (k) => [...String(k)].map((ch) => SUP[ch]).join('');
  function fmtNum(v) {
    if (v === 0) return '0';
    const a = Math.abs(v);
    if (Number.isInteger(v) && a < 1e16) return neg(String(v));
    if (a >= 1e-4 && a < 1e7) return neg(String(Number(v.toPrecision(15))));
    const [m, e] = v.toExponential(14).split('e');
    return neg(`${Number(m)} × 10${sup(+e)}`);
  }

  /** 解 εx + y = 1、x + y = 2：不換列與換列各算一次（都用一般的浮點數）。 */
  function pivotDemo(k) {
    const eps = Math.pow(10, -k);
    const m1 = 1 / eps, u1 = 1 - m1, c1 = 2 - m1, y1 = c1 / u1, x1 = (1 - y1) / eps;
    const m2 = eps, u2 = 1 - eps, c2 = 1 - 2 * eps, y2 = c2 / u2, x2 = 2 - y2;
    const tx = 1 / (1 - eps);
    const e1 = Math.abs(x1 - tx) / tx, e2 = Math.abs(x2 - tx) / tx;
    const pct = (e) => (e === 0 ? '0' : e >= 0.01 ? `${Number((e * 100).toPrecision(3))}%` : fmtNum(Number(e.toPrecision(2))));
    const E = `10${sup(-k)}`;
    let msg;
    if (e1 < 1e-9) {
      msg = V.L(
        `ε = ${E} 還不算太小，不換列的答案 x = ${fmtNum(x1)} 和換列的 ${fmtNum(x2)} 幾乎一樣，相對誤差只有 ${pct(e1)}。不過請注意，不換列時的乘數已經是 ${fmtNum(m1)} 了。把滑桿往右拉，讓 ε 變得更小看看。`,
        `At ε = ${E}, ε is not that small yet. Without a row swap the answer is x = ${fmtNum(x1)}, almost the same as the ${fmtNum(x2)} you get with a swap; the relative error is only ${pct(e1)}. Notice, though, that the multiplier without a swap is already ${fmtNum(m1)}. Drag the slider to the right and make ε even smaller.`,
        `ε = ${E} はまだそれほど小さくありません。行を入れ替えない答え x = ${fmtNum(x1)} は、入れ替えた場合の ${fmtNum(x2)} とほぼ同じで、相対誤差はわずか ${pct(e1)} です。ただし、入れ替えないときの乗数がもう ${fmtNum(m1)} になっていることに注目してください。スライダーを右へ動かして、ε をもっと小さくしてみましょう。`);
    } else if (e1 < 0.01) {
      msg = V.L(
        `ε = ${E} 時，不換列算出 x = ${fmtNum(x1)}，可是正確答案是 ${fmtNum(tx)}，相對誤差已經到了 ${pct(e1)}。原因是乘數 ${fmtNum(m1)} 太大，1 − ${fmtNum(m1)} 和 2 − ${fmtNum(m1)} 這兩個減法把 1 和 2 的細節擠掉了一部分。換列之後乘數只有 ${E}，相對誤差是 ${pct(e2)}。`,
        `At ε = ${E}, skipping the row swap gives x = ${fmtNum(x1)}, but the correct answer is ${fmtNum(tx)}: the relative error has already grown to ${pct(e1)}. The reason is that the multiplier ${fmtNum(m1)} is huge, and the two subtractions 1 − ${fmtNum(m1)} and 2 − ${fmtNum(m1)} squeeze out part of the detail in 1 and 2. With the swap, the multiplier is only ${E}, and the relative error is ${pct(e2)}.`,
        `ε = ${E} のとき、行を入れ替えないと x = ${fmtNum(x1)} になりますが、正しい答えは ${fmtNum(tx)} で、相対誤差はもう ${pct(e1)} に達しています。原因は乗数 ${fmtNum(m1)} が大きすぎることです。1 − ${fmtNum(m1)} と 2 − ${fmtNum(m1)} という二つの引き算で、1 と 2 の細かい情報の一部が押し出されてしまいました。行を入れ替えれば乗数は ${E} だけで、相対誤差は ${pct(e2)} です。`);
    } else {
      msg = V.L(
        `ε = ${E} 時，不換列的答案完全錯了：x = ${fmtNum(x1)}，但正確答案幾乎就是 1，相對誤差 ${pct(e1)}。電腦裡的 1 − ${fmtNum(m1)} 和 2 − ${fmtNum(m1)} 變得${u1 === c1 ? '一模一樣' : '幾乎分不出差別'}，「1 和 2 不同」這個資訊在消去的那一刻就不見了。換列（部分主元）之後，乘數只有 ${E}，所有數字都停在 1 附近，答案 x = ${fmtNum(x2)} 依然正確。`,
        `At ε = ${E}, the answer without a row swap is completely wrong: x = ${fmtNum(x1)}, while the correct answer is almost exactly 1, a relative error of ${pct(e1)}. Inside the computer, 1 − ${fmtNum(m1)} and 2 − ${fmtNum(m1)} have become ${u1 === c1 ? 'exactly the same number' : 'nearly impossible to tell apart'}, so the fact that "1 and 2 are different" vanished the moment we eliminated. With a row swap (partial pivoting), the multiplier is only ${E}, every number stays near 1, and the answer x = ${fmtNum(x2)} is still correct.`,
        `ε = ${E} のとき、行を入れ替えない答えは完全に間違っています。x = ${fmtNum(x1)} ですが、正しい答えはほぼ 1 で、相対誤差は ${pct(e1)} です。コンピュータの中では 1 − ${fmtNum(m1)} と 2 − ${fmtNum(m1)} が${u1 === c1 ? 'まったく同じ数' : 'ほとんど区別できない数'}になり、「1 と 2 は違う」という情報が消去した瞬間に失われました。行を入れ替える（部分ピボット選択）と乗数は ${E} だけになり、すべての数が 1 の近くにとどまるので、答え x = ${fmtNum(x2)} は正しいままです。`);
    }
    return {
      k, msg,
      grid: [[fmtNum(m1), fmtNum(m2)], [fmtNum(u1), fmtNum(u2)], [fmtNum(c1), fmtNum(c2)], [fmtNum(y1), fmtNum(y2)], [fmtNum(x1), fmtNum(x2)], [pct(e1), pct(e2)]],
      bad: e1 >= 1e-9,
    };
  }

  function setupPivotError(fig) {
    const stage = fig.querySelector('.viz-stage');
    const msgEl = fig.querySelector('.viz-msg');
    const control = V.el('label', 'growth-control');
    const slider = V.el('input');
    slider.type = 'range';
    slider.min = '1';
    slider.max = '20';
    slider.step = '1';
    slider.value = '4';
    slider.setAttribute('aria-label', V.L('ε 的大小：10 的負幾次方', 'Size of ε: which negative power of 10', 'ε の大きさ：10 のマイナス何乗か'));
    const out = V.el('output');
    control.append(V.el('span', null, V.L('ε 有多小', 'How small ε is', 'ε の小ささ')), slider, out);
    const sys = V.el('p', null, V.L('方程組：ε·x + y = 1，x + y = 2。正確答案非常接近 x = 1、y = 1。',
      'The system: ε·x + y = 1 and x + y = 2. The correct answer is very close to x = 1, y = 1.',
      '連立方程式：ε·x + y = 1、x + y = 2。正しい答えは x = 1、y = 1 にとても近い値です。'));
    sys.setAttribute('style', 'margin:0.3rem 0 0.6rem;font-size:0.9rem;color:var(--muted, #7d6e63);text-align:center');
    const tableBox = V.el('div');
    stage.replaceChildren(control, sys, tableBox);
    const render = V.matrix(tableBox, { caption: V.L('同一組方程式，兩種消去方式（都用一般的浮點數計算）',
      'The same system, eliminated two ways (both with ordinary floating-point numbers)',
      '同じ連立方程式を二通りの方法で消去（どちらも普通の浮動小数点数で計算）'), corner: '' });
    const rows = [V.L('乘數 m', 'Multiplier m', '乗数 m'), V.L('U 右下角', 'Bottom-right of U', 'U の右下'),
      V.L('消去後的右手邊', 'Right-hand side after elimination', '消去後の右辺'), 'y', 'x', V.L('x 的相對誤差', 'Relative error in x', 'x の相対誤差')];
    const update = () => {
      const d = pivotDemo(+slider.value);
      out.textContent = `ε = 10${sup(-d.k)}`;
      const states = { '4,1': 'good', '5,1': 'good' };
      states['4,0'] = d.bad ? 'bad' : 'good';
      states['5,0'] = d.bad ? 'bad' : 'good';
      render({ grid: d.grid, states, rowLabels: rows, colLabels: [
        V.L('不換列（直接用 ε 當主元）', 'No swap (ε as the pivot)', '入れ替えなし（ε をそのままピボットに）'),
        V.L('換列（用 1 當主元）', 'Swap first (1 as the pivot)', '入れ替えあり（1 をピボットに）')] });
      msgEl.textContent = d.msg;
    };
    slider.addEventListener('input', update);
    const buttons = V.el('div', 'viz-extra');
    buttons.append(
      V.button('ε = 10⁻⁸', () => { slider.value = '8'; update(); }),
      V.button('ε = 10⁻¹²', () => { slider.value = '12'; update(); }),
      V.button('ε = 10⁻²⁰', () => { slider.value = '20'; update(); }),
    );
    msgEl.after(buttons);
    update();
  }

  /* ------------------------------------------------------------------ */
  /* 3. ch28-least-squares：最小平方法                                   */
  /* ------------------------------------------------------------------ */
  /** 用部分主元高斯消去解小小的浮點數方程組；奇異時回傳 null。 */
  function solveSmall(M, rhs) {
    const n = M.length, A = M.map((r, i) => r.concat([rhs[i]]));
    for (let k = 0; k < n; k++) {
      let p = k;
      for (let i = k + 1; i < n; i++) if (Math.abs(A[i][k]) > Math.abs(A[p][k])) p = i;
      if (Math.abs(A[p][k]) < 1e-12) return null;
      [A[p], A[k]] = [A[k], A[p]];
      for (let i = k + 1; i < n; i++) {
        const m = A[i][k] / A[k][k];
        for (let j = k; j <= n; j++) A[i][j] -= m * A[k][j];
      }
    }
    const x = Array(n).fill(0);
    for (let i = n - 1; i >= 0; i--) {
      let s = A[i][n];
      for (let j = i + 1; j < n; j++) s -= A[i][j] * x[j];
      x[i] = s / A[i][i];
    }
    return x;
  }

  function fitPoly(points, deg) {
    const k = deg + 1;
    const xs = new Set(points.map((p) => Math.round(p.x * 1000)));
    if (xs.size < k) return null;
    const G = range(k).map((i) => range(k).map((j) => points.reduce((s, p) => s + Math.pow(p.x, i + j), 0)));
    const h = range(k).map((i) => points.reduce((s, p) => s + Math.pow(p.x, i) * p.y, 0));
    const c = solveSmall(G, h);
    if (!c) return null;
    const pred = (x) => c.reduce((s, ci, i) => s + ci * Math.pow(x, i), 0);
    const res = points.map((p) => p.y - pred(p.x));
    return { c, G, h, pred, res, sse: res.reduce((s, r) => s + r * r, 0), sum: res.reduce((s, r) => s + r, 0) };
  }

  const f2 = (v) => { const s = (Math.abs(v) < 0.005 ? 0 : v).toFixed(2); return neg(s); };
  function equation(c) {
    const terms = c.map((v, i) => ({ v, t: i === 0 ? '' : i === 1 ? 'x' : 'x²' })).reverse();
    let s = '';
    terms.forEach(({ v, t }, k) => {
      const a = Math.abs(v).toFixed(2);
      if (k === 0) s += (v < 0 && a !== '0.00' ? MINUS : '') + a + t;
      else s += (v < 0 && a !== '0.00' ? ' − ' : ' + ') + a + t;
    });
    return `y = ${s}`;
  }

  function describeFit(points, deg) {
    const shape = deg === 1 ? V.L('直線', 'line', '直線') : V.L('拋物線', 'parabola', '放物線');
    if (!points.length) {
      return V.L('畫面上還沒有資料點。在方格裡點一下就能新增一個點，按住它可以拖著走。',
        'There are no data points yet. Click anywhere on the grid to add a point; press and hold a point to drag it around.',
        'まだデータ点がありません。方眼をクリックすると点を追加でき、点を押したままにするとドラッグして動かせます。');
    }
    const fit = fitPoly(points, deg);
    if (!fit) {
      return deg === 1
        ? V.L(`要決定一條直線，至少需要兩個 x 座標不同的點。現在只有 ${points.length} 個點${points.length > 1 ? '，而且它們都在同一條直立的線上' : ''}，這時候「最適合的直線」不只一條（正規方程式的矩陣是奇異的）。再多加一個點看看。`,
          `To pin down a line you need at least two points with different x-coordinates. Right now there ${points.length === 1 ? 'is only 1 point' : `are only ${points.length} points`}${points.length > 1 ? ', and they all sit on the same vertical line' : ''}, so there is more than one "best-fitting line" (the matrix in the normal equations is singular). Try adding another point.`,
          `直線を一つに決めるには、x 座標の異なる点が少なくとも二つ必要です。いまは点が ${points.length} 個しかなく${points.length > 1 ? '、しかもすべて同じ縦の線の上にあり' : ''}、「いちばん合う直線」が一つに決まりません（正規方程式の行列が特異です）。もう一つ点を加えてみましょう。`)
        : V.L(`要決定一條拋物線，至少需要三個 x 座標不同的點。現在的點還不夠，正規方程式的 3 × 3 矩陣是奇異的，答案不唯一。再多加幾個點看看。`,
          `To pin down a parabola you need at least three points with different x-coordinates. There aren't enough yet, so the 3 × 3 matrix in the normal equations is singular and the answer isn't unique. Try adding a few more points.`,
          `放物線を一つに決めるには、x 座標の異なる点が少なくとも三つ必要です。いまの点ではまだ足りず、正規方程式の 3 × 3 行列が特異なので、答えが一つに決まりません。点をもう少し加えてみましょう。`);
    }
    const exact = fit.sse < 1e-9;
    return V.L(`最適合的${shape}是 ${equation(fit.c)}。每個資料點到${shape}的直立紅線就是殘差（residual），它們的平方加起來是 ${f2(fit.sse)}` +
      (exact ? `，也就是每個點都剛好落在${shape}上。` : `；換成任何其他的${shape}，這個總和只會更大。`) +
      `另外，殘差全部加起來是 ${f2(fit.sum)}：這不是巧合，正規方程式的第一條就是在說「殘差的總和等於 0」。`,
    `The best-fitting ${shape} is ${equation(fit.c)}. The vertical red line from each data point to the ${shape} is that point's residual, and the squares of the residuals add up to ${f2(fit.sse)}` +
      (exact ? `, which means every point lies exactly on the ${shape}.` : `; any other ${shape} would only make this total larger.`) +
      ` Also, the residuals themselves add up to ${f2(fit.sum)}. That is no coincidence: the first normal equation says exactly that "the residuals sum to 0."`,
    `いちばん合う${shape}は ${equation(fit.c)} です。各データ点から${shape}へ下ろした縦の赤い線が残差（residual）で、その二乗の合計は ${f2(fit.sse)} です` +
      (exact ? `。つまり、どの点もぴったり${shape}の上にあります。` : `。ほかのどんな${shape}に変えても、この合計は大きくなるだけです。`) +
      `また、残差を全部足すと ${f2(fit.sum)} になります。これは偶然ではありません。正規方程式の 1 本目が、まさに「残差の合計は 0」と言っているのです。`);
  }

  const LS_START = [{ x: 1, y: 2 }, { x: 2, y: 3 }, { x: 3, y: 5 }, { x: 4, y: 6 }];

  function setupLeastSquares(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    const msgEl = fig.querySelector('.viz-msg');
    const W = 440, H = 432, X0 = 36, Y0 = 410, SC = 38, MAX = 14;
    const px = (x) => X0 + x * SC, py = (y) => Y0 - y * SC;
    const svg = S('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': V.L('最小平方法：可以新增與拖曳資料點的座標平面', 'Least squares: a coordinate grid where you can add and drag data points', '最小二乗法：データ点を追加・ドラッグできる座標平面') },
      'display:block;width:100%;height:auto;max-width:520px;margin:0 auto;touch-action:none;user-select:none;-webkit-user-select:none');
    const clipId = `ls-clip-${++uid}`;
    const defs = S('defs', {}, null, svg);
    const clip = S('clipPath', { id: clipId }, null, defs);
    S('rect', { x: px(0), y: py(10), width: 10 * SC, height: 10 * SC }, null, clip);
    S('rect', { x: px(0), y: py(10), width: 10 * SC, height: 10 * SC }, 'fill:transparent;stroke:none;cursor:crosshair', svg);
    for (let i = 0; i <= 10; i++) {
      const st = `stroke:${i === 0 ? C.strong : C.line};stroke-width:${i === 0 ? 1.5 : 1}`;
      S('line', { x1: px(i), y1: py(0), x2: px(i), y2: py(10) }, st, svg);
      S('line', { x1: px(0), y1: py(i), x2: px(10), y2: py(i) }, st, svg);
      if (i % 2 === 0) {
        S('text', { x: px(i), y: py(0) + 16 }, `fill:${C.muted};font-size:12px;text-anchor:middle`, svg).textContent = i;
        if (i) S('text', { x: px(0) - 8, y: py(i) + 4 }, `fill:${C.muted};font-size:12px;text-anchor:end`, svg).textContent = i;
      }
    }
    const sqLayer = S('g', { 'clip-path': `url(#${clipId})` }, null, svg);
    const resLayer = S('g', {}, null, svg);
    const curve = S('path', { d: '', 'clip-path': `url(#${clipId})` }, `fill:none;stroke:${C.path};stroke-width:3;stroke-linecap:round`, svg);
    const ptLayer = S('g', {}, null, svg);

    const tableBox = V.el('div');
    tableBox.setAttribute('style', 'margin-top:0.6rem');
    stage.replaceChildren(svg, tableBox);
    const renderTable = V.matrix(tableBox, { caption: V.L('正規方程式 AᵀA · 係數 = Aᵀy（數字是目前這些點算出來的）',
      'Normal equations AᵀA · coefficients = Aᵀy (computed from the current points)',
      '正規方程式 AᵀA · 係数 = Aᵀy（数値はいまの点から計算したもの）'), corner: '' });

    let pts = LS_START.map((p) => ({ ...p }));
    let deg = 1, showSquares = false, drag = -1;

    const update = () => {
      const fit = fitPoly(pts, deg);
      sqLayer.replaceChildren();
      resLayer.replaceChildren();
      if (ptLayer.children.length !== pts.length) {
        ptLayer.replaceChildren(...pts.map((_, i) => {
          const c = S('circle', { r: 8, tabindex: '0', role: 'button' }, `fill:${C.key};stroke:var(--surface, #fff);stroke-width:2.5;cursor:grab`);
          c.addEventListener('keydown', (e) => {
            const step = e.shiftKey ? 1 : 0.1, p = pts[i];
            const moves = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
            if (moves[e.key]) {
              e.preventDefault();
              pts[i] = clampPt({ x: p.x + moves[e.key][0], y: p.y + moves[e.key][1] });
              update();
            } else if (e.key === 'Delete' || e.key === 'Backspace') {
              e.preventDefault();
              pts.splice(i, 1);
              update();
            }
          });
          return c;
        }));
      }
      pts.forEach((p, i) => {
        const c = ptLayer.children[i];
        c.setAttribute('cx', px(p.x));
        c.setAttribute('cy', py(p.y));
        c.setAttribute('aria-label', V.L(`資料點 (${f2(p.x)}, ${f2(p.y)})，可以用方向鍵移動，Delete 鍵刪除`,
          `Data point (${f2(p.x)}, ${f2(p.y)}): move it with the arrow keys, remove it with the Delete key`,
          `データ点 (${f2(p.x)}, ${f2(p.y)})。矢印キーで移動、Delete キーで削除できます`));
      });
      if (fit) {
        const d = range(101).map((t) => {
          const x = t / 10, y = Math.max(-5, Math.min(15, fit.pred(x)));
          return `${t ? 'L' : 'M'}${px(x).toFixed(1)},${py(y).toFixed(1)}`;
        }).join(' ');
        curve.setAttribute('d', d);
        pts.forEach((p, i) => {
          const yh = fit.pred(p.x), r = fit.res[i];
          if (showSquares && Math.abs(r) > 1e-6) {
            const side = Math.abs(r) * SC;
            S('rect', { x: px(p.x), y: py(Math.max(p.y, yh)), width: side, height: side },
              `fill:${C.compare};fill-opacity:0.28;stroke:${C.current};stroke-width:1`, sqLayer);
          }
          S('line', { x1: px(p.x), y1: py(p.y), x2: px(p.x), y2: py(Math.max(-0.3, Math.min(10.3, yh))) },
            `stroke:${C.swap};stroke-width:2;stroke-dasharray:4 3`, resLayer);
        });
        const names = deg === 1 ? [V.L('c（截距）', 'c (intercept)', 'c（切片）'), V.L('m（斜率）', 'm (slope)', 'm（傾き）')] : ['c', 'b', 'a'];
        renderTable({
          grid: fit.G.map((row, i) => row.map(f2).concat([f2(fit.h[i]), f2(fit.c[i])])),
          rowLabels: names.map((_, i) => V.L(`第 ${i} 條`, `Eq. ${i}`, `${i} 本目`)),
          colLabels: names.map((nm) => `× ${nm}`).concat(['= Aᵀy', V.L('解出來的係數', 'Solved coefficient', '求めた係数')]),
          states: Object.fromEntries(range(names.length).map((i) => [`${i},${names.length + 1}`, 'found'])),
        });
      } else {
        curve.setAttribute('d', '');
        renderTable({ grid: [[V.L('（點還不夠，暫時沒有唯一解）', '(Not enough points yet, so there is no unique solution)', '（点がまだ足りず、解が一つに決まりません）')]], rowLabels: [''], colLabels: [''] });
      }
      msgEl.textContent = describeFit(pts, deg);
    };
    function clampPt(p) {
      const r = (v) => Math.round(Math.max(0, Math.min(10, v)) * 10) / 10;
      return { x: r(p.x), y: r(p.y) };
    }
    const toData = (e) => {
      const q = svgPoint(svg, e);
      return q ? { x: (q.x - X0) / SC, y: (Y0 - q.y) / SC } : null;
    };
    svg.addEventListener('pointerdown', (e) => {
      const p = toData(e);
      if (!p) return;
      let best = -1, bd = 0.45;
      pts.forEach((q, i) => { const d = Math.hypot(q.x - p.x, q.y - p.y); if (d < bd) { bd = d; best = i; } });
      if (best < 0) {
        if (p.x < 0 || p.x > 10 || p.y < 0 || p.y > 10) return;
        if (pts.length >= MAX) {
          msgEl.textContent = V.L(`點已經有 ${MAX} 個了，畫面會太擠。可以先按「刪掉最後一點」，或是拖曳現有的點。`,
            `There are already ${MAX} points, and more would crowd the picture. Press "Remove last point" first, or drag the points you already have.`,
            `点はもう ${MAX} 個あり、これ以上は画面が窮屈になります。先に「最後の点を消す」を押すか、いまある点をドラッグしてください。`);
          return;
        }
        pts.push(clampPt(p));
        best = pts.length - 1;
      }
      drag = best;
      svg.setPointerCapture(e.pointerId);
      e.preventDefault();
      update();
    });
    svg.addEventListener('pointermove', (e) => {
      if (drag < 0) return;
      const p = toData(e);
      if (p) { pts[drag] = clampPt(p); update(); }
    });
    const stop = () => { drag = -1; };
    svg.addEventListener('pointerup', stop);
    svg.addEventListener('pointercancel', stop);

    const model = V.el('select');
    [['1', V.L('直線 y = mx + c', 'Line y = mx + c', '直線 y = mx + c')], ['2', V.L('拋物線 y = ax² + bx + c', 'Parabola y = ax² + bx + c', '放物線 y = ax² + bx + c')]].forEach(([v, t]) => { const o = V.el('option', null, t); o.value = v; model.append(o); });
    model.addEventListener('change', () => { deg = +model.value; update(); });
    const sq = V.el('input');
    sq.type = 'checkbox';
    sq.addEventListener('change', () => { showSquares = sq.checked; update(); });
    const sqLabel = V.el('label', 'viz-field');
    sqLabel.append(sq, V.el('span', null, V.L('畫出殘差的平方', 'Draw the squared residuals', '残差の二乗を描く')));
    const noisy = () => {
      const m = V.rand(3, 9) / 10, c = V.rand(5, 25) / 10;
      pts = range(V.narrow() ? 6 : 8).map(() => {
        const x = V.rand(5, 95) / 10;
        return clampPt({ x, y: m * x + c + (Math.random() - 0.5) * 2 });
      });
    };
    const extra = V.el('div', 'viz-extra');
    extra.append(
      V.field(V.L('模型', 'Model', 'モデル'), model), sqLabel,
      V.button(V.L('幾乎在一直線上', 'Nearly on a line', 'ほぼ一直線上'), () => { noisy(); update(); }),
      V.button(V.L('加入一個離群值', 'Add an outlier', '外れ値を一つ加える'), () => { if (pts.length < MAX) pts.push({ x: 9, y: 0.5 }); update(); }),
      V.button(V.L('刪掉最後一點', 'Remove last point', '最後の点を消す'), () => { pts.pop(); update(); }),
      V.button(V.L('全部清空', 'Clear all', 'すべて消す'), () => { pts = []; update(); }),
      V.button(V.L('回到正文的四個點', 'Back to the four points in the text', '本文の四つの点に戻る'), () => { pts = LS_START.map((p) => ({ ...p })); update(); }),
    );
    msgEl.after(extra);
    update();
  }

  /* ------------------------------------------------------------------ */
  /* 4. appD-transform：2 × 2 矩陣是一種變形                             */
  /* ------------------------------------------------------------------ */
  const g2 = (v) => { const r = Math.round(v * 100) / 100; return neg(String(Math.abs(r) < 1e-9 ? 0 : r)); };
  const gp = (v) => (v < -1e-9 ? `(${g2(v)})` : g2(v));

  function describeTransform(a, b, c, d) {
    const det = a * d - b * c;
    const intro = V.L(
      `A = [[${g2(a)}, ${g2(b)}], [${g2(c)}, ${g2(d)}]] 把 x 方向的單位向量 e₀ 送到 (${g2(a)}, ${g2(c)})（橘色箭頭），把 y 方向的 e₁ 送到 (${g2(b)}, ${g2(d)})（紫色箭頭）；虛線的單位正方形，就變成這兩個向量撐開的平行四邊形。`,
      `A = [[${g2(a)}, ${g2(b)}], [${g2(c)}, ${g2(d)}]] sends the x-direction unit vector e₀ to (${g2(a)}, ${g2(c)}) (orange arrow) and the y-direction e₁ to (${g2(b)}, ${g2(d)}) (purple arrow), so the dashed unit square becomes the parallelogram spanned by these two vectors. `,
      `A = [[${g2(a)}, ${g2(b)}], [${g2(c)}, ${g2(d)}]] は x 方向の単位ベクトル e₀ を (${g2(a)}, ${g2(c)})（オレンジの矢印）へ、y 方向の e₁ を (${g2(b)}, ${g2(d)})（紫の矢印）へ移します。点線の単位正方形は、この二つのベクトルが張る平行四辺形になります。`);
    const rough = [a, b, c, d].some((v) => Math.abs(v * 100 - Math.round(v * 100)) > 1e-6);
    const calc = `det A = ${gp(a)} × ${gp(d)} − ${gp(b)} × ${gp(c)} ${rough ? '≈' : '='} ${g2(det)}`;
    if (Math.abs(det) < 1e-9) {
      const rank = [a, b, c, d].every((v) => Math.abs(v) < 1e-9) ? 0 : 1;
      return V.L(
        `${intro}${calc}：兩個箭頭落在同一條直線上，整個平面被壓扁成${rank ? '一條直線' : '一個點'}，面積變成 0。不同的點會被壓到同一個位置，原本的樣子再也找不回來，所以 A 沒有反矩陣，它的秩（rank）是 ${rank}。`,
        `${intro}${calc}: the two arrows lie on the same line, so the whole plane is flattened into ${rank ? 'a line' : 'a single point'} and the area becomes 0. Different points get squashed onto the same spot, and there is no way to tell where they came from. That is why A has no inverse; its rank is ${rank}.`,
        `${intro}${calc}：二つの矢印が同じ直線上にあり、平面全体が${rank ? '一本の直線' : '一つの点'}につぶれて面積が 0 になります。違う点が同じ場所に押しつぶされ、もとの姿は二度と取り戻せません。だから A には逆行列がなく、階数（rank）は ${rank} です。`);
    }
    const flip = det < 0
      ? V.L(`；負號代表方向翻轉了，你可以看到 F 字變成了鏡子裡的樣子，平行四邊形也改用紅色標示`,
        `. The minus sign means the orientation has flipped: you can see the F has turned into its mirror image, and the parallelogram is now drawn in red`,
        `、マイナスの符号は向きが裏返ったことを表します。F の字が鏡に映った形になり、平行四辺形も赤で示しています`)
      : V.L(`，F 字的方向沒有翻轉`, `, and the F has not been flipped`, `、F の字の向きは裏返っていません`);
    const inv = [d / det, -b / det, -c / det, a / det].map(g2);
    const area = Math.abs(Math.abs(det) - 1) < 1e-9
      ? V.L('所以面積和原來一樣', 'so the area stays the same', '面積はもとと同じで')
      : V.L(`所以面積變成原來的 ${g2(Math.abs(det))} 倍`, `so the area becomes ${g2(Math.abs(det))} times the original`, `面積はもとの ${g2(Math.abs(det))} 倍になり`);
    return V.L(
      `${intro}${calc}，${area}${flip}。因為 det A ≠ 0，A 有反矩陣 A⁻¹ = (1/det A) × [[d, −b], [−c, a]] ≈ [[${inv[0]}, ${inv[1]}], [${inv[2]}, ${inv[3]}]]，它會把平行四邊形變回原本的正方形。`,
      `${intro}${calc}, ${area}${flip}. Because det A ≠ 0, A has an inverse A⁻¹ = (1/det A) × [[d, −b], [−c, a]] ≈ [[${inv[0]}, ${inv[1]}], [${inv[2]}, ${inv[3]}]], which turns the parallelogram back into the original square.`,
      `${intro}${calc} です。${area}${flip}。det A ≠ 0 なので、A には逆行列 A⁻¹ = (1/det A) × [[d, −b], [−c, a]] ≈ [[${inv[0]}, ${inv[1]}], [${inv[2]}, ${inv[3]}]] があり、平行四辺形をもとの正方形に戻してくれます。`);
  }

  const c30 = Math.cos(Math.PI / 6), s30 = Math.sin(Math.PI / 6);
  const TRANSFORM_PRESETS = [
    [V.L('單位矩陣', 'Identity', '単位行列'), [1, 0, 0, 1]],
    [V.L('放大 2 倍', 'Scale by 2', '2 倍に拡大'), [2, 0, 0, 2]],
    [V.L('旋轉 30°', 'Rotate 30°', '30° 回転'), [c30, -s30, s30, c30]],
    [V.L('水平剪切', 'Horizontal shear', '水平方向のせん断'), [1, 1, 0, 1]],
    [V.L('左右鏡射', 'Mirror left–right', '左右反転'), [-1, 0, 0, 1]],
    [V.L('交換 x 與 y', 'Swap x and y', 'x と y を交換'), [0, 1, 1, 0]],
    [V.L('壓扁成一條線', 'Squash onto a line', '一本の線につぶす'), [1, 2, 0.5, 1]],
  ];

  function setupTransform(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.classList.add('graph');
    const msgEl = fig.querySelector('.viz-msg');
    const W = 420, O = 210, SC = 56, R = 3.5;
    const px = (x) => O + x * SC, py = (y) => O - y * SC;
    const svg = S('svg', { viewBox: `0 0 ${W} ${W}`, role: 'img', 'aria-label': V.L('2 × 2 矩陣把單位正方形變成平行四邊形的示意圖，可以拖曳兩個箭頭的尖端', 'A 2 × 2 matrix turning the unit square into a parallelogram; you can drag the tips of the two arrows', '2 × 2 行列が単位正方形を平行四辺形に変える図。二本の矢印の先端をドラッグできます') },
      'display:block;width:100%;height:auto;max-width:460px;margin:0 auto;touch-action:none;user-select:none;-webkit-user-select:none');
    const clipId = `tf-clip-${++uid}`;
    const clip = S('clipPath', { id: clipId }, null, S('defs', {}, null, svg));
    S('rect', { x: 0, y: 0, width: W, height: W }, null, clip);
    for (let i = -3; i <= 3; i++) {
      const st = `stroke:${i === 0 ? C.strong : C.line};stroke-width:${i === 0 ? 1.6 : 1}`;
      S('line', { x1: px(i), y1: 0, x2: px(i), y2: W }, st, svg);
      S('line', { x1: 0, y1: py(i), x2: W, y2: py(i) }, st, svg);
    }
    const warp = S('g', { 'clip-path': `url(#${clipId})` }, null, svg);
    const para = S('polygon', {}, null, svg);
    S('polygon', { points: [[0, 0], [1, 0], [1, 1], [0, 1]].map(([x, y]) => `${px(x)},${py(y)}`).join(' ') },
      `fill:none;stroke:${C.muted};stroke-width:1.5;stroke-dasharray:5 4`, svg);
    const F_SHAPE = [[[0.25, 0.15], [0.25, 0.85], [0.7, 0.85]], [[0.25, 0.5], [0.55, 0.5]]];
    F_SHAPE.forEach((pl) => S('polyline', { points: pl.map(([x, y]) => `${px(x)},${py(y)}`).join(' ') }, `fill:none;stroke:${C.muted};stroke-width:2;opacity:0.45`, svg));
    const fLines = F_SHAPE.map(() => S('polyline', {}, `fill:none;stroke:${C.ink};stroke-width:3;stroke-linecap:round;stroke-linejoin:round`, svg));
    const arrows = [C.current, C.pivot].map((col) => {
      const g = S('g', {}, null, svg);
      const line = S('line', { x1: px(0), y1: py(0) }, `stroke:${col};stroke-width:3.5;stroke-linecap:round`, g);
      const head = S('polygon', {}, `fill:${col}`, g);
      const handle = S('circle', { r: 11, tabindex: '0', role: 'button' }, `fill:${col};fill-opacity:0.25;stroke:${col};stroke-width:2;cursor:grab`, g);
      const label = S('text', {}, `fill:${col};font-size:13px;font-weight:700;paint-order:stroke;stroke:var(--surface, #fff);stroke-width:4px`, g);
      return { line, head, handle, label };
    });
    stage.replaceChildren(svg);

    let M = [1, 0, 0, 1]; // a, b, c, d
    const inputs = ['a', 'b', 'c', 'd'].map((name) => {
      const inp = V.el('input');
      inp.type = 'number';
      inp.step = '0.1';
      inp.min = String(-R);
      inp.max = String(R);
      inp.setAttribute('aria-label', V.L(`矩陣的 ${name}`, `Matrix entry ${name}`, `行列の ${name}`));
      inp.addEventListener('input', () => {
        const v = parseFloat(inp.value);
        if (Number.isNaN(v)) return;
        M[['a', 'b', 'c', 'd'].indexOf(name)] = Math.max(-R, Math.min(R, v));
        draw(false);
      });
      return inp;
    });
    const T = (x, y) => [M[0] * x + M[1] * y, M[2] * x + M[3] * y];
    const pts = (list) => list.map(([x, y]) => { const [u, v] = T(x, y); return `${px(u).toFixed(1)},${py(v).toFixed(1)}`; }).join(' ');

    function draw(syncInputs = true) {
      const [a, b, c, d] = M, det = a * d - b * c;
      warp.replaceChildren();
      for (let i = -6; i <= 6; i++) {
        const st = `stroke:${C.key};stroke-width:1;opacity:0.28`;
        const p1 = T(i, -8), p2 = T(i, 8), q1 = T(-8, i), q2 = T(8, i);
        S('line', { x1: px(p1[0]), y1: py(p1[1]), x2: px(p2[0]), y2: py(p2[1]) }, st, warp);
        S('line', { x1: px(q1[0]), y1: py(q1[1]), x2: px(q2[0]), y2: py(q2[1]) }, st, warp);
      }
      const flat = Math.abs(det) < 1e-9;
      const col = det < 0 ? C.swap : C.key;
      para.setAttribute('points', pts([[0, 0], [1, 0], [1, 1], [0, 1]]));
      para.setAttribute('style', flat ? `fill:none;stroke:${C.swap};stroke-width:4` : `fill:${col};fill-opacity:0.2;stroke:${col};stroke-width:2`);
      F_SHAPE.forEach((pl, k) => fLines[k].setAttribute('points', pts(pl)));
      [[a, c, 'Ae₀'], [b, d, 'Ae₁']].forEach(([x, y, name], k) => {
        const A = arrows[k], tx = px(x), ty = py(y);
        A.line.setAttribute('x2', tx);
        A.line.setAttribute('y2', ty);
        const len = Math.hypot(tx - px(0), ty - py(0));
        A.head.setAttribute('points', len > 4 ? arrowHead(px(0), py(0), tx, ty, 12) : '');
        A.handle.setAttribute('cx', tx);
        A.handle.setAttribute('cy', ty);
        A.handle.setAttribute('aria-label', V.L(`${name} 的尖端，目前在 (${g2(x)}, ${g2(y)})，可以用方向鍵移動`,
          `Tip of ${name}, now at (${g2(x)}, ${g2(y)}); move it with the arrow keys`,
          `${name} の先端。いまは (${g2(x)}, ${g2(y)}) にあり、矢印キーで動かせます`));
        A.label.setAttribute('x', tx + (x >= 0 ? 14 : -14));
        A.label.setAttribute('y', ty + (y >= 0 ? -12 : 20));
        A.label.setAttribute('text-anchor', x >= 0 ? 'start' : 'end');
        A.label.textContent = `${name} = (${g2(x)}, ${g2(y)})`;
      });
      if (syncInputs) inputs.forEach((inp, k) => { inp.value = String(Math.round(M[k] * 100) / 100); });
      msgEl.textContent = describeTransform(a, b, c, d);
    }

    const snapV = (v) => {
      const r = Math.max(-R, Math.min(R, Math.round(v * 10) / 10));
      return Math.abs(r - Math.round(r)) < 0.15 ? Math.round(r) : r;
    };
    let drag = -1;
    svg.addEventListener('pointerdown', (e) => {
      const q = svgPoint(svg, e);
      if (!q) return;
      const x = (q.x - O) / SC, y = (O - q.y) / SC;
      const d1 = Math.hypot(x - M[0], y - M[2]), d2 = Math.hypot(x - M[1], y - M[3]);
      if (Math.min(d1, d2) > 0.5) return;
      drag = d1 <= d2 ? 0 : 1;
      svg.setPointerCapture(e.pointerId);
      e.preventDefault();
    });
    svg.addEventListener('pointermove', (e) => {
      if (drag < 0) return;
      const q = svgPoint(svg, e);
      if (!q) return;
      M[drag] = snapV((q.x - O) / SC);
      M[drag + 2] = snapV((O - q.y) / SC);
      draw();
    });
    const stop = () => { drag = -1; };
    svg.addEventListener('pointerup', stop);
    svg.addEventListener('pointercancel', stop);
    arrows.forEach((A, k) => A.handle.addEventListener('keydown', (e) => {
      const moves = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, 0.1], ArrowDown: [0, -0.1] };
      if (!moves[e.key]) return;
      e.preventDefault();
      M[k] = snapV(M[k] + moves[e.key][0]);
      M[k + 2] = snapV(M[k + 2] + moves[e.key][1]);
      draw();
    }));

    const grid = V.el('div');
    grid.setAttribute('style', 'display:inline-grid;grid-template-columns:auto auto;gap:0.35rem 0.6rem;align-items:center');
    inputs.forEach((inp, k) => grid.append(V.field('abcd'[k], inp)));
    const matLabel = V.el('span', null, 'A =');
    matLabel.setAttribute('style', 'font-weight:700;color:var(--ink-2, #4d4038)');
    const extra = V.el('div', 'viz-extra');
    extra.append(matLabel, grid, ...TRANSFORM_PRESETS.map(([name, vals]) => V.button(name, () => { M = vals.slice(); draw(); })));
    msgEl.after(extra);
    draw();
  }

  /* ------------------------------------------------------------------ */
  /* 5. appD-row-echelon：化成階梯形，數出秩                             */
  /* ------------------------------------------------------------------ */
  function echelonFrames(A0) {
    const m = A0.length, n = A0[0].length, A = toQ(A0);
    const F = [], pivots = [];
    let r = 0, swaps = 0;
    const rowLabels = range(m).map((i) => V.L(`列 ${i}`, `row ${i}`, `行 ${i}`)), colLabels = range(n).map((j) => V.L(`行 ${j}`, `col ${j}`, `列 ${j}`));
    const snap = (o) => {
      const states = {};
      pivots.forEach(([i, j]) => { states[`${i},${j}`] = 'pivot'; });
      Object.assign(states, o.st || {});
      F.push({ line: o.line, msg: o.msg, grid: A.map((row) => row.map(qstr)), states, rowStates: o.rs || {}, colStates: o.cs || {}, rowLabels, colLabels });
    };
    snap({ line: 1, msg: V.L(
      `這是一個 ${m} × ${n} 的矩陣。我們只用兩種「不會改變秩」的列運算——交換兩列，以及把某一列的倍數加到另一列——把它整理成像樓梯一樣的形狀，然後數一數有幾個主元。`,
      `This is a ${m} × ${n} matrix. Using only two row operations that never change the rank (swapping two rows, and adding a multiple of one row to another), we will tidy it into a staircase shape and then count the pivots.`,
      `これは ${m} × ${n} の行列です。「階数を変えない」二つの行基本変形、つまり二つの行の入れ替えと、ある行の定数倍を別の行に足すことだけを使って階段のような形に整え、ピボットがいくつあるか数えます。`) });
    for (let c = 0; c < n && r < m; c++) {
      let p = r;
      while (p < m && qzero(A[p][c])) p++;
      const scan = {};
      for (let i = r; i < m; i++) scan[`${i},${c}`] = 'compare';
      if (p === m) {
        snap({ line: 10, st: scan, cs: { [c]: 'compare' }, msg: V.L(
          `行 ${c} 從列 ${r} 往下全都是 0，這一行沒有主元。這表示行 ${c} 可以由前面有主元的那些行組合出來，它不會讓秩增加，我們直接去看下一行。`,
          `In column ${c}, everything from row ${r} down is 0, so this column has no pivot. That means column ${c} can be built from the earlier pivot columns; it does not add to the rank, so we move straight on to the next column.`,
          `列 ${c} は行 ${r} から下がすべて 0 なので、この列にはピボットがありません。つまり列 ${c} は、前にあるピボットをもつ列の組み合わせで作れます。階数は増えないので、そのまま次の列へ進みます。`) });
        continue;
      }
      scan[`${p},${c}`] = 'pivot';
      snap({ line: 7, st: scan, cs: { [c]: 'compare' }, msg: V.L(
        `看行 ${c}：從列 ${r} 往下，第一個不是 0 的數是 ${qstr(A[p][c])}（在列 ${p}），它就是這一行的主元。`,
        `Look at column ${c}: going down from row ${r}, the first nonzero number is ${qstr(A[p][c])} (in row ${p}). That is this column's pivot.`,
        `列 ${c} を見ます。行 ${r} から下へ、最初の 0 でない数は ${qstr(A[p][c])}（行 ${p}）で、これがこの列のピボットです。`) });
      if (p !== r) {
        [A[p], A[r]] = [A[r], A[p]];
        swaps++;
        const st = {};
        for (let j = 0; j < n; j++) { st[`${p},${j}`] = 'swap'; st[`${r},${j}`] = 'swap'; }
        snap({ line: 11, st, msg: V.L(
          `把列 ${r} 和列 ${p} 交換，讓主元站到列 ${r}。交換兩列不會改變秩，但會讓行列式變號；到目前為止一共交換了 ${swaps} 次。`,
          `Swap rows ${r} and ${p} so the pivot moves up to row ${r}. Swapping two rows doesn't change the rank, but it flips the sign of the determinant. So far we have made ${swaps} swap${swaps === 1 ? '' : 's'}.`,
          `行 ${r} と行 ${p} を入れ替えて、ピボットを行 ${r} に持ってきます。二つの行を入れ替えても階数は変わりませんが、行列式の符号が反転します。ここまでの入れ替えは全部で ${swaps} 回です。`) });
      }
      const piv = A[r][c];
      for (let i = r + 1; i < m; i++) {
        if (qzero(A[i][c])) continue;
        const old = A[i][c], f = qdiv(old, piv);
        for (let j = c; j < n; j++) A[i][j] = qsub(A[i][j], qmul(f, A[r][j]));
        const st = { [`${r},${c}`]: 'pivot' };
        for (let j = c; j < n; j++) st[`${i},${j}`] = 'changed';
        const zero = A[i].every(qzero);
        snap({
          line: 15, st,
          msg: V.L(`列 ${i} 減掉列 ${r} 的 ${qstr(f)} 倍（${qstr(old)} ÷ ${qp(piv)} = ${qstr(f)}），行 ${c} 的位置就變成 0，列 ${i} 變成 ${rowText(A[i])}。` +
            (zero ? '整列都變成 0 了：這一列原來是上面幾列的線性組合，它沒有帶來新的資訊。' : '這種「加上另一列的倍數」的動作，秩和行列式都不會變。'),
          `Subtract ${qstr(f)} times row ${r} from row ${i} (${qstr(old)} ÷ ${qp(piv)} = ${qstr(f)}). The entry in column ${c} becomes 0, and row ${i} turns into ${rowText(A[i])}.` +
            (zero ? ' The whole row is now 0: it was a linear combination of the rows above, so it brought no new information.' : ' Adding a multiple of another row like this changes neither the rank nor the determinant.'),
          `行 ${i} から行 ${r} の ${qstr(f)} 倍を引くと（${qstr(old)} ÷ ${qp(piv)} = ${qstr(f)}）、列 ${c} の位置が 0 になり、行 ${i} は ${rowText(A[i])} になります。` +
            (zero ? '行全体が 0 になりました。この行はもともと上の行たちの一次結合で、新しい情報を持っていなかったのです。' : 'このように「別の行の定数倍を足す」操作では、階数も行列式も変わりません。')),
        });
      }
      pivots.push([r, c]);
      r++;
    }
    const rank = r, st = {};
    for (let i = rank; i < m; i++) for (let j = 0; j < n; j++) st[`${i},${j}`] = 'dim';
    const pivCols = pivots.map(([, j]) => j).join(V.L('、', ', ', '、'));
    let msg = V.L(`整理完成！一共有 ${rank} 個主元（紫色），所以這個矩陣的秩（rank）是 ${rank}。`,
      `All tidied up! There ${rank === 1 ? 'is 1 pivot' : `are ${rank} pivots`} (purple), so the rank of this matrix is ${rank}. `,
      `整理できました！ピボットは全部で ${rank} 個（紫）なので、この行列の階数（rank）は ${rank} です。`);
    if (m === n) {
      if (rank === n) {
        let prod = ONE;
        pivots.forEach(([i, j]) => { prod = qmul(prod, A[i][j]); });
        const det = swaps % 2 ? Q(-prod.n, prod.d) : prod;
        msg += V.L(`這是滿秩的方陣，所以它可逆。行列式等於主元相乘（${pivots.map(([i, j]) => qp(A[i][j])).join(' × ')} = ${qstr(prod)}），再乘上 (−1) 的交換次數（${swaps} 次）方：det = ${qstr(det)}。`,
          `It is a square matrix with full rank, so it is invertible. The determinant is the product of the pivots (${pivots.map(([i, j]) => qp(A[i][j])).join(' × ')} = ${qstr(prod)}) times (−1) raised to the number of swaps (${swaps}): det = ${qstr(det)}.`,
          `フルランクの正方行列なので、逆行列をもちます。行列式はピボットの積（${pivots.map(([i, j]) => qp(A[i][j])).join(' × ')} = ${qstr(prod)}）に、(−1) の入れ替え回数（${swaps} 回）乗を掛けたもので、det = ${qstr(det)} です。`);
      } else {
        msg += V.L(`秩比 ${n} 小，下面有 ${m - rank} 列整列變成 0：有些列是其他列的線性組合，所以行列式是 0，這個方陣沒有反矩陣。`,
          `The rank is less than ${n}, and ${m - rank === 1 ? 'the bottom row has' : `the bottom ${m - rank} rows have`} become all zeros: some rows are linear combinations of others, so the determinant is 0 and this square matrix has no inverse.`,
          `階数が ${n} より小さく、下の ${m - rank} 行がまるごと 0 になりました。ほかの行の一次結合になっている行があるので、行列式は 0 で、この正方行列には逆行列がありません。`);
      }
    } else {
      msg += V.L(`有主元的是行 ${pivCols}；其他的行都能由這幾行組合出來。不管數列還是數行，「真正獨立」的個數都是 ${rank}。`,
        `${pivots.length === 1 ? 'The only pivot column is' : 'The pivot columns are'} ${pivCols}. Every other column can be built from ${pivots.length === 1 ? 'that one' : 'these'}. Whether you count rows or columns, the number of "truly independent" ones is ${rank}.`,
        `ピボットがあるのは列 ${pivCols} で、ほかの列はこれらの列の組み合わせで作れます。行で数えても列で数えても、「本当に独立」なものの個数は ${rank} です。`);
    }
    snap({ line: 17, st, msg });
    F.rank = rank;
    return F;
  }

  const ECH_PRESETS = {
    full: [[2, 4, -2], [1, 2, 3], [3, 7, 1]],
    singular: [[1, 2, 1], [2, 1, -1], [3, 3, 0]],
    wide: [[1, 2, 0, 3], [2, 4, 1, 7], [3, 6, 1, 10]],
    four: [[1, 1, 0, 2], [2, 2, 1, 5], [0, 1, 1, 1], [1, 2, 1, 3]],
  };

  function setupEchelon(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: '' }), [
      ['pivot', V.L('主元', 'Pivot', 'ピボット')],
      ['compare', V.L('正在找主元的那一行', 'Column being searched for a pivot', 'ピボットを探している列')],
      ['swap', V.L('剛剛交換的列', 'Rows just swapped', '入れ替えたばかりの行')],
      ['changed', V.L('剛剛更新的列', 'Row just updated', '更新したばかりの行')],
      ['dim', V.L('整列都是 0', 'Row of all zeros', 'すべて 0 の行')],
    ]);
    const run = (A) => player.load(echelonFrames(A));
    const randomMatrix = () => {
      const rows = 3, cols = V.rand(0, 1) ? 3 : 4;
      const A = range(rows).map(() => range(cols).map(() => V.rand(-3, 4)));
      if (V.rand(0, 1)) {
        // 一半的機會：讓最後一列等於前兩列的組合，秩就會變小
        const s = V.rand(1, 2), t = V.rand(-1, 1) || 1;
        A[2] = A[0].map((v, j) => s * v + t * A[1][j]);
      }
      return A;
    };
    player.extra.append(
      V.button(V.L('可逆的 3 × 3', 'Invertible 3 × 3', '逆行列をもつ 3 × 3'), () => run(ECH_PRESETS.full)),
      V.button(V.L('秩是 2 的 3 × 3', '3 × 3 with rank 2', '階数 2 の 3 × 3'), () => run(ECH_PRESETS.singular)),
      V.button(V.L('3 × 4 的矩陣', 'A 3 × 4 matrix', '3 × 4 の行列'), () => run(ECH_PRESETS.wide)),
      V.button(V.L('秩是 3 的 4 × 4', '4 × 4 with rank 3', '階数 3 の 4 × 4'), () => run(ECH_PRESETS.four)),
      V.button(V.L('換一個隨機矩陣', 'Random matrix', 'ランダムな行列'), () => run(randomMatrix())),
    );
    run(ECH_PRESETS.full);
  }

  /* ------------------------------------------------------------------ */
  V.register('ch28-lup', setupLup, lupSelftest);
  V.register('ch28-pivot-error', setupPivotError, () => [range(20).map((k) => ({ msg: pivotDemo(k + 1).msg }))]);
  V.register('ch28-least-squares', setupLeastSquares, () => [[
    { msg: describeFit(LS_START, 1) },
    { msg: describeFit(LS_START, 2) },
    { msg: describeFit([], 1) },
    { msg: describeFit([{ x: 2, y: 3 }], 1) },
    { msg: describeFit([{ x: 2, y: 3 }, { x: 2, y: 5 }], 1) },
    { msg: describeFit([{ x: 1, y: 1 }, { x: 2, y: 2 }, { x: 3, y: 3 }], 1) },
    { msg: describeFit([{ x: 1, y: 1 }, { x: 2, y: 4 }, { x: 3, y: 9 }, { x: 9, y: 0.5 }], 2) },
  ]]);
  V.register('appD-transform', setupTransform, () => [TRANSFORM_PRESETS.map(([, m]) => ({ msg: describeTransform(...m) })).concat([{ msg: describeTransform(0, 0, 0, 0) }])]);
  V.register('appD-row-echelon', setupEchelon, () => {
    const out = Object.values(ECH_PRESETS).map(echelonFrames);
    const expect = [3, 2, 2, 3];
    out.forEach((F, k) => { if (F.rank !== expect[k]) throw new Error(`秩算錯了：預期 ${expect[k]}，得到 ${F.rank}`); });
    out.push(echelonFrames([[0, 0], [0, 0]]), echelonFrames([[5]]));
    return out;
  });
})();
