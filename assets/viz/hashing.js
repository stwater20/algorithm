/*
 * 第 11 章 雜湊表 — 互動圖解
 *
 *   ch11-chaining          鏈結法：每個槽是一條鏈結串列，可以換槽的數量 m 和雜湊函數
 *   ch11-open-addressing   開放定址法：線性探查／雙重雜湊的探查序列，刪除時留下墓碑 DEL
 *   ch11-load-factor       負載因子實驗：把表一點一點填滿，量平均要看幾格，和理論值對照
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /* ------------------------------------------------------------------ */
  /* 共用的小工具                                                        */
  /* ------------------------------------------------------------------ */
  const subStage = (stage, caption) => {
    const cap = caption ? V.el('p', 'fine', caption) : null;
    if (cap) stage.append(cap);
    const d = V.el('div', 'viz-stage');
    stage.append(d);
    return { div: d, caption: cap };
  };
  const numberBox = (value) => {
    const box = V.el('input');
    box.type = 'number';
    box.min = '0';
    box.max = '999';
    box.value = String(value);
    return box;
  };
  const readNumber = (box) => {
    const v = parseInt(box.value, 10);
    const k = Number.isNaN(v) ? V.rand(1, 99) : Math.max(0, Math.min(999, v));
    box.value = String(k);
    return k;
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
  const playAll = (player, frames) => {
    player.load(frames);
    if (frames.length > 1) player.play();
  };
  /** 英文的單複數：pl(3, 'key', 'keys') → '3 keys'。 */
  const pl = (n, one, many) => `${n} ${n === 1 ? one : many}`;
  const randomKeys = (count, lo, hi) => {
    const s = new Set();
    while (s.size < count) s.add(V.rand(lo, hi));
    return [...s];
  };

  /* ------------------------------------------------------------------ */
  /* ch11-chaining：鏈結法                                                */
  /* ------------------------------------------------------------------ */
  const GOLDEN = (Math.sqrt(5) - 1) / 2; // 乘法雜湊常用的 A ≈ 0.618
  const hashOf = (k, m, fn) => (fn === 'mul' ? Math.floor(m * ((k * GOLDEN) % 1)) : k % m);
  const hashText = (k, m, fn) => {
    if (fn !== 'mul') return `h_div(${k}, ${m}) = ${k} % ${m} = ${k % m}`;
    const prod = k * GOLDEN, frac = prod % 1;
    return V.L(
      `h_mul(${k}, ${m})：${k} × 0.618… ≈ ${prod.toFixed(3)}，取小數部分 ${frac.toFixed(3)}，乘上 m = ${m} 得到 ${(m * frac).toFixed(2)}，無條件捨去是 ${Math.floor(m * frac)}`,
      `h_mul(${k}, ${m}): ${k} × 0.618… ≈ ${prod.toFixed(3)}; keep the fractional part ${frac.toFixed(3)}, multiply by m = ${m} to get ${(m * frac).toFixed(2)}, and round down to ${Math.floor(m * frac)}`,
      `h_mul(${k}, ${m})：${k} × 0.618… ≈ ${prod.toFixed(3)}、小数部分 ${frac.toFixed(3)} を取り出し、m = ${m} を掛けると ${(m * frac).toFixed(2)}、切り捨てて ${Math.floor(m * frac)}`);
  };
  const cloneTable = (t) => t.map((c) => c.slice());
  const countKeys = (t) => t.reduce((s, c) => s + c.length, 0);
  const chainAlpha = (t) => {
    const n = countKeys(t), m = t.length;
    return V.L(
      `表裡有 ${n} 個鍵、${m} 個槽，負載因子 α = ${n}/${m} ≈ ${(n / m).toFixed(2)}`,
      `the table holds ${pl(n, 'key', 'keys')} in ${m} slots, so the load factor is α = ${n}/${m} ≈ ${(n / m).toFixed(2)}`,
      `表にはキーが ${n} 個、スロットが ${m} 個あり、負荷率は α = ${n}/${m} ≈ ${(n / m).toFixed(2)}`);
  };

  function chainView(t, o) {
    const cols = Math.max(4, ...t.map((c) => c.length));
    const grid = t.map((chain) => V.span(0, cols - 1).map((j) => (j < chain.length ? `${chain[j]}${j < chain.length - 1 ? ' →' : ''}` : null)));
    return {
      line: o.line, msg: o.msg, grid,
      rowLabels: t.map((_, i) => V.L(`槽 ${i}`, `slot ${i}`, `スロット ${i}`)),
      states: o.states || {},
      rowStates: o.row == null ? {} : { [o.row]: 'active' },
    };
  }

  // 沿著槽 i 的串列一個一個比較；比較不到的那幾步會放進 F
  function chainScan(t, i, k, F, line) {
    const chain = t[i];
    for (let j = 0; j < chain.length; j++) {
      const states = {};
      for (let q = 0; q < j; q++) states[`${i},${q}`] = 'visited';
      if (chain[j] === k) {
        states[`${i},${j}`] = 'found';
        return { j, states };
      }
      states[`${i},${j}`] = 'compare';
      F.push(chainView(t, {
        line, row: i, states,
        msg: V.L(
          `槽 ${i} 的串列第 ${j + 1} 個是 ${chain[j]}，不是 ${k}，${j + 1 < chain.length ? '沿著指標看下一個。' : '而且這已經是串列的最後一個了。'}`,
          `Item ${j + 1} in slot ${i}'s list is ${chain[j]}, not ${k}. ${j + 1 < chain.length ? 'Follow the pointer to the next one.' : 'And that was the last item in the list.'}`,
          `スロット ${i} のリストの ${j + 1} 番目は ${chain[j]} で、${k} ではありません。${j + 1 < chain.length ? 'ポインタをたどって次を見ます。' : 'しかも、これがリストの最後でした。'}`),
      }));
    }
    return { j: -1 };
  }

  function chainInsert(t0, k, fn) {
    const t = cloneTable(t0), m = t.length, F = [], i = hashOf(k, m, fn);
    F.push(chainView(t, {
      line: 5, row: i,
      msg: V.L(
        `要放進 ${k}。先用 _bucket 算雜湊值：${hashText(k, m, fn)}，所以 ${k} 屬於槽 ${i}。${t[i].length ? `槽 ${i} 已經有 ${t[i].length} 個鍵了，先確認 ${k} 沒有重複。` : `槽 ${i} 目前是空的。`}`,
        `Let's add ${k}. First _bucket computes the hash value: ${hashText(k, m, fn)}, so ${k} belongs in slot ${i}. ${t[i].length ? `Slot ${i} already holds ${pl(t[i].length, 'key', 'keys')}, so first we make sure ${k} is not a duplicate.` : `Slot ${i} is empty right now.`}`,
        `${k} を入れます。まず _bucket でハッシュ値を計算します：${hashText(k, m, fn)}。なので ${k} はスロット ${i} に入ります。${t[i].length ? `スロット ${i} にはすでにキーが ${t[i].length} 個あるので、まず ${k} が重複していないか確かめます。` : `スロット ${i} はいま空です。`}`),
    }));
    const r = chainScan(t, i, k, F, 6);
    if (r.j >= 0) {
      F.push(chainView(t, {
        line: 7, row: i, states: r.states,
        msg: V.L(
          `${k} 已經在槽 ${i} 的串列裡了（第 ${r.j + 1} 個）。集合裡不放重複的鍵，所以 add 直接回傳 False，什麼都不改。`,
          `${k} is already in slot ${i}'s list (item ${r.j + 1}). A set never stores the same key twice, so add simply returns False and changes nothing.`,
          `${k} はすでにスロット ${i} のリストにあります（${r.j + 1} 番目）。集合には同じキーを二度入れないので、add はそのまま False を返し、何も変えません。`),
      }));
      return { F, t };
    }
    const had = t[i].length;
    t[i].push(k);
    F.push(chainView(t, {
      line: 8, row: i, states: { [`${i},${had}`]: 'key' },
      msg: V.L(
        `${had ? `槽 ${i} 原本的 ${had} 個鍵都不是 ${k}。不同的鍵算出同一個槽，這就叫做碰撞（collision）；鏈結法讓它們排在同一條串列裡。` : ''}把 ${k} 接到槽 ${i} 串列的尾端。剛剛檢查重複時已經走到尾端了，接上去只多花 O(1)。現在${chainAlpha(t)}。`,
        `${had ? `${had === 1 ? `The key already in slot ${i} is not ${k}.` : `None of the ${had} keys already in slot ${i} is ${k}.`} When different keys land in the same slot, that is called a collision; chaining simply lines them up in the same list. ` : ''}Attach ${k} to the end of slot ${i}'s list. The duplicate check already walked to the end, so attaching costs only O(1) more. Now ${chainAlpha(t)}.`,
        `${had ? `スロット ${i} にもともとある ${had} 個のキーは、どれも ${k} ではありません。違うキーが同じスロットに割り当てられることを衝突（collision）といいます。チェイン法では、それらを同じリストに並べます。` : ''}${k} をスロット ${i} のリストの末尾につなげます。重複を確かめたときにもう末尾まで来ているので、つなげる手間は O(1) だけです。いま、${chainAlpha(t)} です。`),
    }));
    return { F, t };
  }

  function chainSearch(t0, k, fn) {
    const t = cloneTable(t0), m = t.length, F = [], i = hashOf(k, m, fn);
    F.push(chainView(t, {
      line: 11, row: i,
      msg: V.L(
        `要找 ${k}。${hashText(k, m, fn)}，所以只需要看槽 ${i} 的串列，其他 ${m - 1} 個槽完全不用管。`,
        `Let's look for ${k}. ${hashText(k, m, fn)}, so we only need to check slot ${i}'s list and can ignore the other ${m - 1} slots entirely.`,
        `${k} を探します。${hashText(k, m, fn)} なので、スロット ${i} のリストだけを見ればよく、ほかの ${m - 1} 個のスロットはまったく気にしなくてかまいません。`),
    }));
    const r = chainScan(t, i, k, F, 11);
    if (r.j >= 0) {
      F.push(chainView(t, {
        line: 11, row: i, states: r.states,
        msg: V.L(
          `槽 ${i} 的第 ${r.j + 1} 個就是 ${k}，找到了，contains 回傳 True！一共比較了 ${r.j + 1} 次。`,
          `Item ${r.j + 1} in slot ${i} is ${k}. Found it, and contains returns True! That took ${pl(r.j + 1, 'comparison', 'comparisons')}.`,
          `スロット ${i} の ${r.j + 1} 番目が ${k} です。見つかりました。contains は True を返します！ 比較は全部で ${r.j + 1} 回でした。`),
      }));
    } else {
      F.push(chainView(t, {
        line: 11, row: i,
        msg: t[i].length
          ? V.L(
            `槽 ${i} 的 ${t[i].length} 個鍵都看完了，沒有 ${k}，所以 contains 回傳 False。要花多少時間，取決於這條串列有多長。`,
            `We checked ${t[i].length === 1 ? 'the only key' : `all ${t[i].length} keys`} in slot ${i}, and ${k} is not there, so contains returns False. How long this takes depends on how long the list is.`,
            `スロット ${i} の ${t[i].length} 個のキーをすべて見ましたが、${k} はありませんでした。なので contains は False を返します。かかる時間は、このリストの長さで決まります。`)
          : V.L(
            `槽 ${i} 是空的，所以 ${k} 不在表裡，一次比較都不用。`,
            `Slot ${i} is empty, so ${k} is not in the table, and we did not need a single comparison.`,
            `スロット ${i} は空なので、${k} は表にありません。比較は一度も必要ありませんでした。`),
      }));
    }
    return { F, t };
  }

  function chainDelete(t0, k, fn) {
    const t = cloneTable(t0), m = t.length, F = [], i = hashOf(k, m, fn);
    F.push(chainView(t, {
      line: 13, row: i,
      msg: V.L(
        `要刪除 ${k}。${hashText(k, m, fn)}，所以它只可能在槽 ${i} 的串列裡。`,
        `Let's delete ${k}. ${hashText(k, m, fn)}, so it can only be in slot ${i}'s list.`,
        `${k} を削除します。${hashText(k, m, fn)} なので、あるとすればスロット ${i} のリストの中だけです。`),
    }));
    const r = chainScan(t, i, k, F, 14);
    if (r.j < 0) {
      F.push(chainView(t, {
        line: 14, row: i,
        msg: V.L(
          `槽 ${i} 裡沒有 ${k}，if 的條件不成立。表裡本來就沒有它，不需要刪除。`,
          `${k} is not in slot ${i}, so the if condition is false. It was never in the table, so there is nothing to delete.`,
          `スロット ${i} に ${k} はないので、if の条件は成り立ちません。もともと表にないので、削除する必要はありません。`),
      }));
      return { F, t };
    }
    F.push(chainView(t, {
      line: 15, row: i, states: { ...r.states, [`${i},${r.j}`]: 'bad' },
      msg: V.L(
        `找到 ${k} 了（槽 ${i} 的第 ${r.j + 1} 個），用 bucket.remove 把它拿掉。如果槽裡放的是雙向鏈結串列，而且手上已經拿著這個節點，只要把前後兩個節點的指標接起來，O(1) 就能刪掉。`,
        `Found ${k} (item ${r.j + 1} in slot ${i}), and bucket.remove takes it out. If each slot held a doubly linked list and you already had this node in hand, you could delete it in O(1) just by linking its two neighbors to each other.`,
        `${k} が見つかりました（スロット ${i} の ${r.j + 1} 番目）。bucket.remove で取り除きます。もしスロットの中身が双方向連結リストで、しかもこのノードをすでに手にしているなら、前後のノードのポインタをつなぎ直すだけで、O(1) で削除できます。`),
    }));
    t[i].splice(r.j, 1);
    F.push(chainView(t, {
      line: 15, row: i,
      msg: V.L(
        `${k} 已經刪除，後面的鍵往前補上。現在${chainAlpha(t)}。`,
        `${k} is gone, and the keys after it move up. Now ${chainAlpha(t)}.`,
        `${k} を削除し、後ろのキーが前に詰めました。いま、${chainAlpha(t)} です。`),
    }));
    return { F, t };
  }

  function chainBuild(keys, m, fn) {
    const t = Array.from({ length: m }, () => []);
    keys.forEach((k) => {
      const i = hashOf(k, m, fn);
      if (!t[i].includes(k)) t[i].push(k);
    });
    return t;
  }

  function chainSummary(t, fn) {
    const n = countKeys(t), m = t.length;
    const fnName = fn === 'mul' ? V.L('乘法', 'the multiplication method', '乗算法') : V.L('除法', 'the division method', '除算法');
    if (!n) {
      return chainView(t, {
        line: 0,
        msg: V.L(
          `這是一個有 ${m} 個槽的雜湊表，用${fnName}雜湊。每一列是一個槽，槽裡是一條串列，新的鍵接在尾端。試著放幾個數字進去吧。`,
          `This is a hash table with ${m} slots, hashing with ${fnName}. Each row is a slot holding a list, and new keys are attached at the end. Try putting a few numbers in!`,
          `これはスロットが ${m} 個のハッシュ表で、${fnName}でハッシュします。一行が一つのスロットで、中にはリストが入っていて、新しいキーは末尾につながります。いくつか数を入れてみましょう。`),
      });
    }
    const longest = Math.max(...t.map((c) => c.length));
    const row = t.findIndex((c) => c.length === longest);
    const empty = t.filter((c) => !c.length).length;
    const crowded = longest >= 3 && longest >= n * 0.6;
    return chainView(t, {
      line: 0, row,
      msg: V.L(
        `用${fnName}雜湊、m = ${m} 放這 ${n} 個鍵：最長的串列在槽 ${row}，有 ${longest} 個鍵；空著的槽有 ${empty} 個。${chainAlpha(t)}。${crowded ? '大部分的鍵都擠進了同一個槽，搜尋會退化成走一條長長的串列。這就是雜湊函數和 m 沒有挑好的時候會發生的事，試著換一個 m 或換成乘法雜湊看看。' : '鍵分散得還不錯，每條串列都不長。'}`,
        `Putting these ${pl(n, 'key', 'keys')} in with ${fnName} and m = ${m}: the longest list is in slot ${row}, with ${pl(longest, 'key', 'keys')}, and ${pl(empty, 'slot is', 'slots are')} empty. Overall, ${chainAlpha(t)}. ${crowded ? 'Most of the keys are crammed into the same slot, so a search turns into walking one long list. This is what happens when the hash function and m are poorly chosen; try a different m, or switch to the multiplication method.' : 'The keys are spread out nicely, and no list is long.'}`,
        `${fnName}、m = ${m} でこの ${n} 個のキーを入れると、いちばん長いリストはスロット ${row} で、キーが ${longest} 個あります。空のスロットは ${empty} 個です。${chainAlpha(t)} です。${crowded ? 'ほとんどのキーが同じスロットに押し込まれていて、探索は長いリストを一本たどるのと同じになってしまいます。ハッシュ関数や m の選び方がよくないと、こういうことが起きます。m を変えるか、乗算法に切り替えてみましょう。' : 'キーはうまく散らばっていて、どのリストも短いです。'}`),
    });
  }

  function setupChaining(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, {}), [
      ['active', V.L('這次要看的槽', 'Slot being checked', '今回見るスロット')],
      ['compare', V.L('正在比較的鍵', 'Key being compared', '比較中のキー')],
      ['visited', V.L('已經比較過的鍵', 'Keys already compared', '比較済みのキー')],
      ['key', V.L('剛放進去的鍵', 'Key just added', 'いま入れたキー')],
      ['found', V.L('找到了', 'Found', '見つかった')],
      ['bad', V.L('要刪除的鍵', 'Key to delete', '削除するキー')],
    ]);
    let m = 7, fn = 'div', keys = [], table = chainBuild([], m, fn);
    const box = numberBox(V.rand(1, 99));
    const mSel = selectBox([['5', '5'], ['7', '7'], ['8', '8'], ['10', '10']], '7');
    const fnSel = selectBox([
      ['div', V.L('除法 k mod m', 'Division k mod m', '除算法 k mod m')],
      ['mul', V.L('乘法 ⌊m·(kA mod 1)⌋', 'Multiplication ⌊m·(kA mod 1)⌋', '乗算法 ⌊m·(kA mod 1)⌋')],
    ], 'div');
    const rebuild = () => {
      table = chainBuild(keys, m, fn);
      player.load([chainSummary(table, fn)]);
    };
    const apply = (res) => {
      table = res.t;
      keys = keys.filter((k) => table[hashOf(k, m, fn)].includes(k));
      table.forEach((c) => c.forEach((k) => { if (!keys.includes(k)) keys.push(k); }));
      playAll(player, res.F);
    };
    mSel.addEventListener('change', () => { m = +mSel.value; rebuild(); });
    fnSel.addEventListener('change', () => { fn = fnSel.value; rebuild(); });
    player.extra.append(
      V.field(V.L('數字', 'Number', '数'), box),
      V.button(V.L('放進去', 'Insert', '入れる'), () => { apply(chainInsert(table, readNumber(box), fn)); box.value = String(V.rand(1, 99)); }),
      V.button(V.L('搜尋', 'Search', '探索'), () => apply(chainSearch(table, readNumber(box), fn))),
      V.button(V.L('刪除', 'Delete', '削除'), () => apply(chainDelete(table, readNumber(box), fn))),
      V.field(V.L('槽數 m', 'Slots m', 'スロット数 m'), mSel),
      V.field(V.L('雜湊函數', 'Hash function', 'ハッシュ関数'), fnSel),
      V.button(V.L('隨機放 6 個', 'Add 6 at random', 'ランダムに 6 個'), () => { keys = randomKeys(6, 1, 99); rebuild(); }),
      V.button(V.L('全部都是 10 的倍數', 'All multiples of 10', 'すべて 10 の倍数'), () => { keys = [10, 20, 30, 40, 50, 60, 70]; rebuild(); }),
      V.button(V.L('清空', 'Clear', '空にする'), () => { keys = []; rebuild(); }),
    );
    keys = randomKeys(5, 1, 99);
    rebuild();
  }

  /* ------------------------------------------------------------------ */
  /* ch11-open-addressing：開放定址法                                     */
  /* ------------------------------------------------------------------ */
  const DEL = 'DEL';
  const h2Of = (k, m) => 1 + (k % (m - 1));
  const oaProbe = (k, i, m, strat) => (strat === 'double' ? (k % m + i * h2Of(k, m)) % m : (k % m + i) % m);
  const oaFormula = (k, i, m, strat) => (strat === 'double' ? `(${k % m} + ${i} × ${h2Of(k, m)}) % ${m}` : `(${k % m} + ${i}) % ${m}`);
  const oaPlan = (k, m, strat) => (strat === 'double'
    ? V.L(
      `${k} % ${m} = ${k % m}，step = 1 + ${k} % ${m - 1} = ${h2Of(k, m)}：從第 ${k % m} 格開始，每次往後跳 ${h2Of(k, m)} 格，超過最後一格就繞回開頭。`,
      `${k} % ${m} = ${k % m} and step = 1 + ${k} % ${m - 1} = ${h2Of(k, m)}: start at cell ${k % m} and jump ahead ${h2Of(k, m)} cells each time, wrapping around to the front after the last cell.`,
      `${k} % ${m} = ${k % m}、step = 1 + ${k} % ${m - 1} = ${h2Of(k, m)}：${k % m} 番のマスから始めて、毎回 ${h2Of(k, m)} マスずつ先へ跳び、最後のマスを越えたら先頭に戻ります。`)
    : V.L(
      `${k} % ${m} = ${k % m}：從第 ${k % m} 格開始，一格一格往後看，超過最後一格就繞回開頭。`,
      `${k} % ${m} = ${k % m}: start at cell ${k % m} and look ahead one cell at a time, wrapping around to the front after the last cell.`,
      `${k} % ${m} = ${k % m}：${k % m} 番のマスから始めて、一マスずつ先を見ていき、最後のマスを越えたら先頭に戻ります。`));
  const oaAlpha = (t) => {
    const n = t.filter((v) => v != null && v !== DEL).length, d = t.filter((v) => v === DEL).length;
    return V.L(
      `表裡有 ${n} 個鍵${d ? `（另外還有 ${d} 塊墓碑）` : ''}，負載因子 α = ${n}/${t.length} ≈ ${(n / t.length).toFixed(2)}`,
      `the table holds ${pl(n, 'key', 'keys')}${d ? ` (plus ${pl(d, 'tombstone', 'tombstones')})` : ''}, so the load factor is α = ${n}/${t.length} ≈ ${(n / t.length).toFixed(2)}`,
      `表にはキーが ${n} 個${d ? `（ほかに墓標が ${d} 個）` : ''}あり、負荷率は α = ${n}/${t.length} ≈ ${(n / t.length).toFixed(2)}`);
  };

  function oaView(t, o) {
    const states = {}, marks = {};
    t.forEach((v, j) => { if (v === DEL) states[j] = 'wall'; });
    (o.probes || []).forEach((j, idx) => {
      marks[j] = `#${idx + 1}`;
      if (states[j] !== 'wall') states[j] = 'visited';
    });
    return { line: o.line, msg: o.msg, cells: t.slice(), states: Object.assign(states, o.states), marks: Object.assign(marks, o.marks) };
  }

  // 搜尋：每一步放進 F，回傳找到的位置（找不到是 −1）
  function oaSearchCore(t, k, strat, F, line0, intro) {
    const m = t.length, probes = [];
    F.push(oaView(t, { line: line0, msg: `${intro}${oaPlan(k, m, strat)}` }));
    for (let i = 0; i < m; i++) {
      const j = oaProbe(k, i, m, strat), v = t[j];
      const here = V.L(`第 ${i + 1} 次探查：位置 ${oaFormula(k, i, m, strat)} = ${j}`, `Probe ${i + 1}: position ${oaFormula(k, i, m, strat)} = ${j}`, `${i + 1} 回目の探査：位置 ${oaFormula(k, i, m, strat)} = ${j}`);
      const mark = { [j]: `#${i + 1}` };
      if (v === k) {
        F.push(oaView(t, {
          line: 7, probes, states: { [j]: 'found' }, marks: mark,
          msg: V.L(
            `${here}，這裡就是 ${k}，找到了，_find 回傳 ${j}！一共探查了 ${i + 1} 次。`,
            `${here}. Here is ${k}: found it, and _find returns ${j}! That took ${pl(i + 1, 'probe', 'probes')}.`,
            `${here}。ここが ${k} です。見つかりました。_find は ${j} を返します！ 探査は全部で ${i + 1} 回でした。`),
        }));
        return j;
      }
      if (v == null) {
        F.push(oaView(t, {
          line: 5, probes, states: { [j]: 'bad' }, marks: mark,
          msg: V.L(
            `${here}，這一格是空的（None），_find 回傳 −1。如果 ${k} 在表裡，當初插入時一定會停在這一格或更早的位置，所以可以確定 ${k} 不在表裡。一共探查了 ${i + 1} 次。`,
            `${here}. This cell is empty (None), so _find returns −1. If ${k} were in the table, inserting it would have stopped at this cell or earlier, so we can be sure ${k} is not in the table. That took ${pl(i + 1, 'probe', 'probes')}.`,
            `${here}。このマスは空（None）なので、_find は −1 を返します。もし ${k} が表にあるなら、入れたときにこのマスかそれより前で止まっていたはずです。だから ${k} は表にないと言い切れます。探査は全部で ${i + 1} 回でした。`),
        }));
        return -1;
      }
      F.push(oaView(t, {
        line: 6, probes, states: { [j]: 'compare' }, marks: mark,
        msg: v === DEL
          ? V.L(
            `${here}，這一格是墓碑 DEL，它不等於任何鍵，所以 if 不成立。墓碑的意思是「這裡曾經有鍵住過」，說不定 ${k} 當初就是繞過這一格才放到後面的，所以不能停下來，要繼續找。`,
            `${here}. This cell holds the tombstone DEL, which equals no key, so the if is false. A tombstone means "a key used to live here," and ${k} may have been placed further along by stepping around this very cell, so we cannot stop; we keep looking.`,
            `${here}。このマスは墓標 DEL で、どのキーとも等しくないので、if は成り立ちません。墓標は「ここには以前キーがいた」という意味です。${k} はもともとこのマスを避けて先に置かれたのかもしれないので、ここで止まらずに探し続けます。`)
          : V.L(
            `${here}，這一格是 ${v}，不是 ${k}，繼續看探查序列的下一個位置。`,
            `${here}. This cell holds ${v}, not ${k}, so we move on to the next position in the probe sequence.`,
            `${here}。このマスは ${v} で、${k} ではないので、探査列の次の位置へ進みます。`),
      }));
      probes.push(j);
    }
    F.push(oaView(t, {
      line: 8, probes,
      msg: V.L(
        `探查了全部 ${m} 個位置，迴圈結束，回傳 −1：沒有找到 ${k}，也沒有遇到空格（表裡全是鍵或墓碑），所以 ${k} 不在表裡。墓碑一多，搜尋就會變慢，這時候應該把表重新整理一次。`,
        `We probed all ${m} positions, the loop ends, and we return −1: we never found ${k} and never hit an empty cell (the table is all keys and tombstones), so ${k} is not in the table. When tombstones pile up, searches slow down, and it is time to rebuild the table.`,
        `${m} 個の位置をすべて探査してループが終わり、−1 を返します。${k} は見つからず、空のマスにも出会いませんでした（表はキーと墓標で埋まっています）。なので ${k} は表にありません。墓標が増えると探索が遅くなるので、そのときは表を作り直すとよいでしょう。`),
    }));
    return -1;
  }

  function oaInsert(t0, k, strat) {
    const t = t0.slice(), m = t.length, F = [], probes = [];
    if (t.includes(k)) {
      const j = oaSearchCore(t, k, strat, F, 10, V.L(
        `要放進 ${k}。先用 _find 檢查它是不是已經在表裡。`,
        `Let's add ${k}. First, _find checks whether it is already in the table. `,
        `${k} を入れます。まず _find で、すでに表にあるかどうかを確かめます。`));
      F.push(oaView(t, {
        line: 11, states: { [j]: 'found' },
        msg: V.L(
          `${k} 已經在第 ${j} 格了。集合裡不放重複的鍵，所以 add 回傳 False，什麼都不改。`,
          `${k} is already in cell ${j}. A set never stores the same key twice, so add returns False and changes nothing.`,
          `${k} はすでに ${j} 番のマスにあります。集合には同じキーを二度入れないので、add は False を返し、何も変えません。`),
      }));
      return { F, t };
    }
    F.push(oaView(t, {
      line: 10,
      msg: V.L(
        `要放進 ${k}。先用 _find 確認它不在表裡（_find 會沿著同一條探查序列找，想看那段過程可以按「搜尋」）。${k} 不在表裡，接著找位置放它。${oaPlan(k, m, strat)}`,
        `Let's add ${k}. First _find confirms it is not already in the table (_find follows the same probe sequence; press "Search" if you want to watch that part). ${k} is not there, so next we find a place for it. ${oaPlan(k, m, strat)}`,
        `${k} を入れます。まず _find で、表にまだないことを確かめます（_find は同じ探査列をたどります。その様子を見たいときは「探索」を押してください）。${k} は表にないので、次は置き場所を探します。${oaPlan(k, m, strat)}`),
    }));
    for (let i = 0; i < m; i++) {
      const j = oaProbe(k, i, m, strat), v = t[j];
      const here = V.L(`第 ${i + 1} 次探查：位置 ${oaFormula(k, i, m, strat)} = ${j}`, `Probe ${i + 1}: position ${oaFormula(k, i, m, strat)} = ${j}`, `${i + 1} 回目の探査：位置 ${oaFormula(k, i, m, strat)} = ${j}`);
      if (v == null || v === DEL) {
        t[j] = k;
        F.push(oaView(t, {
          line: 15, probes, states: { [j]: 'key' }, marks: { [j]: `#${i + 1}` },
          msg: V.L(
            `${here}，${v === DEL ? '這一格是墓碑 DEL，可以直接重新使用' : '這一格是空的（None）'}，把 ${k} 放進去。這次一共探查了 ${i + 1} 次。現在${oaAlpha(t)}。`,
            `${here}. ${v === DEL ? 'This cell is the tombstone DEL, which can be reused right away' : 'This cell is empty (None)'}, so ${k} goes in. This insertion took ${pl(i + 1, 'probe', 'probes')}. Now ${oaAlpha(t)}.`,
            `${here}。${v === DEL ? 'このマスは墓標 DEL なので、そのまま再利用できます' : 'このマスは空（None）です'}。${k} をここに入れます。今回の探査は全部で ${i + 1} 回でした。いま、${oaAlpha(t)} です。`),
        }));
        return { F, t };
      }
      F.push(oaView(t, {
        line: 14, probes, states: { [j]: 'compare' }, marks: { [j]: `#${i + 1}` },
        msg: V.L(
          `${here}，這一格已經放了 ${v}，不是 None 也不是墓碑，只好繼續看探查序列的下一個位置。`,
          `${here}. This cell already holds ${v}; it is neither None nor a tombstone, so we have to move on to the next position in the probe sequence.`,
          `${here}。このマスにはもう ${v} が入っています。None でも墓標でもないので、探査列の次の位置を見るしかありません。`),
      }));
      probes.push(j);
    }
    F.push(oaView(t, {
      line: 17, probes,
      msg: V.L(
        `探查了全部 ${m} 個位置都沒有空位：表已經滿了，丟出 OverflowError，放不進 ${k}。開放定址法的 α 最多只能到 1；實務上在這麼擠之前，就應該先把表擴大。`,
        `We probed all ${m} positions and found no free spot: the table is full, so we raise OverflowError, and ${k} cannot go in. With open addressing, α can be at most 1; in practice you should grow the table well before it gets this crowded.`,
        `${m} 個の位置をすべて探査しても空きがありません。表はもう満杯なので OverflowError を送出し、${k} は入れられません。オープンアドレス法の α は最大でも 1 です。実際には、ここまで混み合う前に表を大きくしておくべきです。`),
    }));
    return { F, t };
  }

  function oaSearch(t0, k, strat) {
    const t = t0.slice(), F = [];
    oaSearchCore(t, k, strat, F, 3, V.L(`要找 ${k}。`, `Let's look for ${k}. `, `${k} を探します。`));
    return { F, t };
  }

  function oaDelete(t0, k, strat) {
    const t = t0.slice(), F = [];
    const j = oaSearchCore(t, k, strat, F, 19, V.L(`要刪除 ${k}，先用 _find 把它找出來。`, `Let's delete ${k}. First, _find locates it. `, `${k} を削除します。まず _find で見つけます。`));
    if (j < 0) {
      F.push(oaView(t, {
        line: 20,
        msg: V.L(
          `_find 回傳 −1，if 的條件不成立：表裡沒有 ${k}，不需要刪除。`,
          `_find returned −1, so the if condition is false: ${k} is not in the table, and there is nothing to delete.`,
          `_find が −1 を返したので、if の条件は成り立ちません。表に ${k} はないので、削除する必要はありません。`),
      }));
      return { F, t };
    }
    t[j] = DEL;
    F.push(oaView(t, {
      line: 21, states: { [j]: 'wall' },
      msg: V.L(
        `找到 ${k} 在第 ${j} 格。不能直接把這一格清成 None：如果後面有鍵當初是「繞過」這一格才放進去的，清空之後再找它們，搜尋會在這裡誤以為找不到。所以我們放一塊墓碑 DEL：搜尋時跳過它繼續找，插入時則可以重新使用這一格。`,
        `Found ${k} in cell ${j}. We cannot simply reset this cell to None: if some later key was placed by stepping around this cell, a search for it would stop here after the reset and wrongly conclude it is missing. So we leave a tombstone, DEL: searches skip over it and keep going, while insertions may reuse the cell.`,
        `${k} は ${j} 番のマスにありました。このマスを単純に None に戻すことはできません。もし後ろのキーが、このマスを「避けて」置かれていたなら、空にしたあとでそれを探すと、ここで「見つからない」と勘違いしてしまいます。そこで墓標 DEL を置きます。探索のときはそれを飛ばして探し続け、挿入のときはこのマスを再利用できます。`),
    }));
    return { F, t };
  }

  // 依序重做一串操作（不產生 frames），統計探查次數
  function oaReplay(m, strat, ops) {
    const t = Array(m).fill(null);
    let total = 0, worst = 0, inserted = 0;
    ops.forEach(([kind, k]) => {
      if (kind === 'ins') {
        if (t.includes(k)) return;
        for (let i = 0; i < m; i++) {
          const j = oaProbe(k, i, m, strat);
          if (t[j] == null || t[j] === DEL) {
            t[j] = k;
            total += i + 1;
            worst = Math.max(worst, i + 1);
            inserted++;
            return;
          }
        }
      } else {
        for (let i = 0; i < m; i++) {
          const j = oaProbe(k, i, m, strat);
          if (t[j] === k) { t[j] = DEL; return; }
          if (t[j] == null) return;
        }
      }
    });
    return { t, total, worst, inserted };
  }

  // 最長的一段連續被占用（有鍵或墓碑）的格子，頭尾相接也算
  function longestRun(t) {
    const m = t.length;
    if (t.every((v) => v != null)) return { start: 0, len: m };
    let best = { start: 0, len: 0 };
    for (let s = 0; s < m; s++) {
      if (t[s] == null || t[(s - 1 + m) % m] != null) continue;
      let len = 0;
      while (len < m && t[(s + len) % m] != null) len++;
      if (len > best.len) best = { start: s, len };
    }
    return best;
  }

  const OA_NAME = {
    linear: V.L('線性探查（linear probing）', 'linear probing', '線形探査（linear probing）'),
    double: V.L('雙重雜湊（double hashing）', 'double hashing', 'ダブルハッシュ法（double hashing）'),
  };

  function oaSummary(m, strat, ops) {
    const r = oaReplay(m, strat, ops), run = longestRun(r.t), states = {};
    if (run.len >= 3) for (let q = 0; q < run.len; q++) states[(run.start + q) % m] = 'frontier';
    r.t.forEach((v, j) => { if (v === DEL) states[j] = 'wall'; });
    const msg = r.inserted
      ? V.L(
        `用${OA_NAME[strat]}依序做一次這些操作：插入 ${r.inserted} 個鍵總共探查了 ${r.total} 次，最久的一次探查了 ${r.worst} 次。${run.len >= 3 ? `淡黃色是最長的一段連續被占用的格子，一共 ${run.len} 格。新的鍵只要落在這一段的任何一格，就得一路走到這段的尾端才放得進去，放進去之後又讓這段變得更長。這種越滾越大的現象叫做群聚（clustering）。` : '被占用的格子沒有連成很長的一段，探查都很短。'}`,
        `Replaying these operations in order with ${OA_NAME[strat]}: inserting ${pl(r.inserted, 'key', 'keys')} took ${pl(r.total, 'probe', 'probes')} in all, and the slowest single insertion took ${pl(r.worst, 'probe', 'probes')}. ${run.len >= 3 ? `The pale yellow cells are the longest run of occupied cells, ${run.len} in a row. A new key that lands anywhere in this run has to walk all the way to its end before it fits, and once it is in, the run is even longer. This snowballing effect is called clustering.` : 'The occupied cells do not form any long run, so every probe sequence is short.'}`,
        `${OA_NAME[strat]}で、これらの操作を順番にやり直しました。キー ${r.inserted} 個の挿入で探査は合計 ${r.total} 回、いちばん長くかかった一回は ${r.worst} 回でした。${run.len >= 3 ? `薄い黄色は、連続して埋まっているマスのいちばん長いかたまりで、${run.len} マスあります。新しいキーがこのかたまりのどこかに落ちると、かたまりの端まで歩かないと入れられず、入れたあとはかたまりがさらに長くなります。このように雪だるま式に大きくなる現象をクラスタ化（clustering）といいます。` : '埋まっているマスは長くつながっていないので、どの探査も短く済んでいます。'}`)
      : V.L(
        `這是一個有 ${m} 格的開放定址雜湊表，現在用${OA_NAME[strat]}。所有的鍵都直接放在表格裡；位置被占用時，就照著「探查序列」去看下一個位置。試著放幾個數字進去吧。`,
        `This is an open-addressing hash table with ${m} cells, currently using ${OA_NAME[strat]}. Every key is stored right in the table; when a position is taken, you follow the "probe sequence" to the next position. Try putting a few numbers in!`,
        `これはマスが ${m} 個あるオープンアドレス法のハッシュ表で、いまは${OA_NAME[strat]}を使っています。キーはすべて表の中に直接置きます。位置がふさがっているときは、「探査列」にしたがって次の位置を見ます。いくつか数を入れてみましょう。`);
    return { t: r.t, frame: oaView(r.t, { line: 0, states, msg }) };
  }

  // 一次放進好幾個鍵，把每一步都串起來，最後接上總結
  function oaBatch(m, strat, keys) {
    let t = Array(m).fill(null);
    const F = [];
    keys.forEach((k) => {
      const r = oaInsert(t, k, strat);
      t = r.t;
      F.push(...r.F);
    });
    const s = oaSummary(m, strat, keys.map((k) => ['ins', k]));
    F.push(s.frame);
    return { F, t };
  }

  function setupOpen(fig) {
    const m = V.narrow() ? 7 : 11;
    const player = V.mount(fig, (stage) => V.cells(stage), [
      ['compare', V.L('正在探查的格子', 'Cell being probed', '探査中のマス')],
      ['visited', V.L('這次已經探查過的格子', 'Cells already probed this time', '今回すでに探査したマス')],
      ['key', V.L('剛放進去的鍵', 'Key just added', 'いま入れたキー')],
      ['found', V.L('找到了', 'Found', '見つかった')],
      ['bad', V.L('遇到空格：確定找不到', 'Empty cell: definitely not here', '空のマス：ないと確定')],
      ['wall', V.L('墓碑 DEL', 'Tombstone DEL', '墓標 DEL')],
      ['frontier', V.L('最長的一段群聚', 'Longest cluster', 'いちばん長いクラスタ')],
    ]);
    let strat = 'linear', ops = [], table = Array(m).fill(null);
    const box = numberBox(V.rand(1, 99));
    const sel = selectBox([['linear', V.L('線性探查', 'Linear probing', '線形探査')], ['double', V.L('雙重雜湊', 'Double hashing', 'ダブルハッシュ法')]], 'linear');
    const summary = () => {
      const s = oaSummary(m, strat, ops);
      table = s.t;
      player.load([s.frame]);
    };
    const apply = (res, op) => {
      table = res.t;
      if (op) ops.push(op);
      playAll(player, res.F);
    };
    const clusterKeys = () => [1 + m, 1 + 2 * m, 1 + 3 * m, 2 + m, 1 + 4 * m, 2 + 2 * m];
    sel.addEventListener('change', () => { strat = sel.value; summary(); });
    player.extra.append(
      V.field(V.L('數字', 'Number', '数'), box),
      V.button(V.L('放進去', 'Insert', '入れる'), () => { const k = readNumber(box); apply(oaInsert(table, k, strat), ['ins', k]); box.value = String(V.rand(1, 99)); }),
      V.button(V.L('搜尋', 'Search', '探索'), () => apply(oaSearch(table, readNumber(box), strat))),
      V.button(V.L('刪除', 'Delete', '削除'), () => { const k = readNumber(box); apply(oaDelete(table, k, strat), ['del', k]); }),
      V.field(V.L('探查方式', 'Probing', '探査の方法'), sel),
      V.button(V.L('示範：製造群聚', 'Demo: build a cluster', 'デモ：クラスタを作る'), () => {
        const keys = clusterKeys();
        ops = keys.map((k) => ['ins', k]);
        const r = oaBatch(m, strat, keys);
        table = r.t;
        player.load(r.F);
      }),
      V.button(V.L('隨機放 6 個', 'Add 6 at random', 'ランダムに 6 個'), () => { ops = randomKeys(6, 1, 99).map((k) => ['ins', k]); summary(); }),
      V.button(V.L('清空', 'Clear', '空にする'), () => { ops = []; summary(); }),
    );
    ops = randomKeys(4, 1, 99).map((k) => ['ins', k]);
    summary();
  }

  /* ------------------------------------------------------------------ */
  /* ch11-load-factor：負載因子實驗                                       */
  /* ------------------------------------------------------------------ */
  const mulberry32 = (seed) => () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const LEVELS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95];
  const SCHEMES = ['chain', 'linear', 'double'];
  const LF_NAME = { chain: V.L('鏈結法', 'Chaining', 'チェイン法'), linear: V.L('線性探查', 'Linear probing', '線形探査'), double: V.L('雙重雜湊', 'Double hashing', 'ダブルハッシュ法') };
  const LF_UNIT = { chain: V.L('個鍵', 'key comparisons', '回の比較'), linear: V.L('格', 'cells', 'マス'), double: V.L('格', 'cells', 'マス') };
  // [成功的搜尋, 失敗的搜尋] 的理論平均值
  const THEORY = {
    chain: [(a) => 1 + a / 2, (a) => a],
    linear: [(a) => 0.5 * (1 + 1 / (1 - a)), (a) => 0.5 * (1 + 1 / ((1 - a) * (1 - a)))],
    double: [(a) => Math.log(1 / (1 - a)) / a, (a) => 1 / (1 - a)],
  };

  function lfExperiment(m, seed, samples) {
    const rnd = mulberry32(seed), used = new Set();
    const fresh = () => {
      let k;
      do { k = Math.floor(rnd() * 1e9); } while (used.has(k));
      used.add(k);
      return k;
    };
    const keys = Array.from({ length: Math.round(LEVELS[LEVELS.length - 1] * m) }, fresh);
    const absent = Array.from({ length: samples }, fresh);
    const res = {};
    // 鏈結法：成功的搜尋平均比較幾個鍵、失敗的搜尋平均比較幾個鍵
    const chains = Array.from({ length: m }, () => 0);
    let n = 0;
    res.chain = LEVELS.map((a) => {
      while (n < Math.round(a * m)) chains[keys[n++] % m]++;
      const succ = chains.reduce((s, len) => s + (len * (len + 1)) / 2, 0) / n;
      const fail = absent.reduce((s, k) => s + chains[k % m], 0) / samples;
      return { n, succ, fail };
    });
    // 開放定址：探查了幾格（包含最後那一格）
    ['linear', 'double'].forEach((strat) => {
      const t = new Array(m).fill(false);
      let cnt = 0, probeSum = 0;
      res[strat] = LEVELS.map((a) => {
        while (cnt < Math.round(a * m)) {
          const k = keys[cnt++];
          for (let i = 0; i < m; i++) {
            const j = oaProbe(k, i, m, strat);
            if (!t[j]) { t[j] = true; probeSum += i + 1; break; }
          }
        }
        let fail = 0;
        absent.forEach((k) => {
          for (let i = 0; i < m; i++) if (!t[oaProbe(k, i, m, strat)]) { fail += i + 1; break; }
        });
        return { n: cnt, succ: probeSum / cnt, fail: fail / samples };
      });
    });
    return res;
  }

  function lfFrames(res, scheme, m) {
    const F = [], f2 = (x) => x.toFixed(2), f1 = (x) => Math.round(x * 10) / 10;
    const rowOf = SCHEMES.indexOf(scheme);
    const grid = (idx) => SCHEMES.map((s) => {
      if (idx < 0) return [null, null, null, null];
      const r = res[s][idx], a = LEVELS[idx];
      return [f2(r.succ), f2(THEORY[s][0](a)), f2(r.fail), f2(THEORY[s][1](a))];
    });
    const frame = (idx, msg) => {
      const arr = LEVELS.slice(0, idx + 1).map((_, q) => f1(res[scheme][q].fail));
      const marks = {}, barStates = {};
      arr.forEach((_, q) => { marks[q] = String(LEVELS[q]); });
      if (idx >= 0) barStates[idx] = 'key';
      F.push({ arr, marks, barStates, grid: grid(idx), rowStates: { [rowOf]: 'active' }, msg });
    };
    frame(-1, V.L(
      `我們準備一個有 ${m} 個槽的表，隨機產生鍵，一點一點把表填滿，在負載因子 α = 0.1、0.2、…、0.95 的時候各量一次：「成功的搜尋」（找表裡有的鍵）和「失敗的搜尋」（找表裡沒有的鍵）平均要看幾格。長條圖畫的是${LF_NAME[scheme]}失敗的搜尋，下面的表格同時列出三種方法的實測值與理論值。按下「播放」開始。`,
      `We set up a table with ${m} slots, generate random keys, and fill the table up little by little. At load factors α = 0.1, 0.2, …, 0.95 we measure, on average, how many cells a "successful search" (looking for a key that is in the table) and an "unsuccessful search" (looking for a key that is not) have to look at. The bars show unsuccessful searches with ${LF_NAME[scheme].toLowerCase()}, and the table below lists the measured and theoretical values for all three methods side by side. Press "Play" to begin.`,
      `スロットが ${m} 個ある表を用意し、ランダムなキーを作って、少しずつ表を埋めていきます。負荷率 α = 0.1、0.2、…、0.95 のときにそれぞれ一度ずつ、「成功する探索」（表にあるキーを探す）と「失敗する探索」（表にないキーを探す）が平均で何マス見るかを測ります。棒グラフは${LF_NAME[scheme]}の失敗する探索で、下の表には三つの方法の実測値と理論値を並べています。「再生」を押して始めましょう。`));
    LEVELS.forEach((a, idx) => {
      const r = res[scheme][idx];
      const lin = res.linear[idx].fail, dbl = res.double[idx].fail, ch = res.chain[idx].fail;
      let note;
      if (a <= 0.5) {
        note = V.L(
          `表還很空：三種方法裡最慢的，失敗的搜尋平均也只要 ${f2(Math.max(lin, dbl, ch))} 格。`,
          `The table is still quite empty: even the slowest of the three methods needs only ${f2(Math.max(lin, dbl, ch))} cells on average for an unsuccessful search.`,
          `表はまだすいています。三つの方法のうちいちばん遅いものでも、失敗する探索は平均 ${f2(Math.max(lin, dbl, ch))} マスで済みます。`);
      } else if (a < 0.9) {
        note = V.L(
          `開始看得出差別了：同樣的 α，線性探查的失敗搜尋要 ${f2(lin)} 格，雙重雜湊是 ${f2(dbl)} 格，多出來的部分來自群聚。`,
          `Now the difference starts to show: at the same α, an unsuccessful search takes ${f2(lin)} cells with linear probing but ${f2(dbl)} with double hashing, and the extra comes from clustering.`,
          `差が見えはじめました。同じ α でも、失敗する探索は線形探査だと ${f2(lin)} マス、ダブルハッシュ法だと ${f2(dbl)} マスです。多い分はクラスタ化から来ています。`);
      } else {
        note = V.L(
          `表快滿了，開放定址法的成本一下子暴增：線性探查的失敗搜尋要 ${f2(lin)} 格、雙重雜湊要 ${f2(dbl)} 格；鏈結法卻只要比較 ${f2(ch)} 個鍵，因為它的成本跟著 α 慢慢長，不是跟著 1/(1 − α) 爆炸。`,
          `The table is nearly full, and the cost of open addressing shoots up: an unsuccessful search takes ${f2(lin)} cells with linear probing and ${f2(dbl)} with double hashing, while chaining compares only ${f2(ch)} keys, because its cost grows gently with α instead of blowing up like 1/(1 − α).`,
          `表がほぼ満杯になり、オープンアドレス法のコストが一気にはね上がりました。失敗する探索は線形探査で ${f2(lin)} マス、ダブルハッシュ法で ${f2(dbl)} マスです。ところがチェイン法で比較するキーは ${f2(ch)} 個だけです。チェイン法のコストは α に合わせてゆっくり増えるだけで、1/(1 − α) のように爆発しないからです。`);
      }
      const expect = THEORY[scheme][1](a);
      const wobble = scheme === 'linear' && a >= 0.8 && Math.abs(r.fail - expect) > 0.2 * expect
        ? V.L(
          '另外，線性探查在快滿的時候起伏特別大：群聚是隨機長出來的，每一次實驗都可能差很多，理論值描述的是在非常大的表上平均起來的結果。可以按「換一組隨機鍵再做一次」比較看看。',
          ' Also, linear probing swings a lot when the table is nearly full: clusters grow at random, so each run can differ quite a bit, and the theoretical value describes the average over a very large table. Press "New random keys, run again" to compare.',
          'なお、線形探査は表が満杯に近いと結果のぶれがとても大きくなります。クラスタはランダムに育つので、実験のたびにかなり違うことがあり、理論値はとても大きな表で平均したときの値を表しています。「ランダムなキーを変えてもう一度」を押して比べてみてください。')
        : '';
      frame(idx, V.L(
        `α = ${a}，表裡有 ${r.n} 個鍵。${LF_NAME[scheme]}：失敗的搜尋平均 ${f2(r.fail)} ${LF_UNIT[scheme]}（理論值約 ${f2(expect)}），成功的搜尋平均 ${f2(r.succ)} ${LF_UNIT[scheme]}（理論值約 ${f2(THEORY[scheme][0](a))}）。${note}${wobble}`,
        `α = ${a}, with ${r.n} keys in the table. ${LF_NAME[scheme]}: an unsuccessful search averages ${f2(r.fail)} ${LF_UNIT[scheme]} (theory: about ${f2(expect)}), and a successful search averages ${f2(r.succ)} ${LF_UNIT[scheme]} (theory: about ${f2(THEORY[scheme][0](a))}). ${note}${wobble}`,
        `α = ${a}、表にはキーが ${r.n} 個あります。${LF_NAME[scheme]}：失敗する探索は平均 ${f2(r.fail)} ${LF_UNIT[scheme]}（理論値はおよそ ${f2(expect)}）、成功する探索は平均 ${f2(r.succ)} ${LF_UNIT[scheme]}（理論値はおよそ ${f2(THEORY[scheme][0](a))}）です。${note}${wobble}`));
    });
    const last = LEVELS.length - 1;
    F.push({
      ...F[F.length - 1], barStates: {},
      msg: V.L(
        `做完了！三個規律值得記住：鏈結法的成本大約跟著 1 + α 成長，α 超過 1 也還能用；開放定址法的成本大約是 1/(1 − α)，α 接近 1 時會爆炸；線性探查因為群聚，比雙重雜湊更早變慢（α = ${LEVELS[last]} 時是 ${f2(res.linear[last].fail)} 對 ${f2(res.double[last].fail)}）。這就是實際的雜湊表會在 α 超過某個門檻時把表擴大的原因。`,
        `All done! Three patterns are worth remembering: the cost of chaining grows roughly like 1 + α and still works when α goes past 1; the cost of open addressing is roughly 1/(1 − α) and blows up as α nears 1; and because of clustering, linear probing slows down sooner than double hashing (${f2(res.linear[last].fail)} versus ${f2(res.double[last].fail)} at α = ${LEVELS[last]}). That is why real hash tables grow once α passes some threshold.`,
        `完了です！ 覚えておきたい規則は三つです。チェイン法のコストはおよそ 1 + α に比例して増え、α が 1 を超えても使えます。オープンアドレス法のコストはおよそ 1/(1 − α) で、α が 1 に近づくと爆発します。線形探査はクラスタ化のせいで、ダブルハッシュ法より早く遅くなります（α = ${LEVELS[last]} で ${f2(res.linear[last].fail)} 対 ${f2(res.double[last].fail)}）。実際のハッシュ表が、α がある値を超えると表を大きくするのは、このためです。`),
    });
    return F;
  }

  function setupLoadFactor(fig) {
    const m = 4001;
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    V.legend(fig, [
      ['key', V.L('剛量完的這一個 α', 'The α just measured', 'いま測った α')],
      ['active', V.L('長條圖畫的是表格裡這一列', 'The table row shown in the bars', '棒グラフに描いている表の行')],
    ]);
    const bars = subStage(stage, V.L('長條：失敗的搜尋平均要看幾格', 'Bars: average cells examined by an unsuccessful search', '棒グラフ：失敗する探索が平均で見るマスの数'));
    const table = subStage(stage, V.L(
      '表格：目前的 α 下，三種方法平均要看幾格（鏈結法數的是比較了幾個鍵）',
      'Table: average cells examined by each method at the current α (for chaining, the number of keys compared)',
      '表：いまの α で、三つの方法が平均で見るマスの数（チェイン法は比較したキーの数）'));
    const drawBars = V.bars(bars.div);
    const drawTable = V.matrix(table.div, {
      rowLabels: SCHEMES.map((s) => LF_NAME[s]),
      colLabels: [
        V.L('成功・實測', 'Success · measured', '成功・実測'), V.L('成功・理論', 'Success · theory', '成功・理論'),
        V.L('失敗・實測', 'Failure · measured', '失敗・実測'), V.L('失敗・理論', 'Failure · theory', '失敗・理論'),
      ],
      corner: V.L('平均次數', 'Average', '平均回数'),
    });
    const player = new V.Player(fig, (f) => {
      drawBars({ arr: f.arr, marks: f.marks, states: f.barStates });
      drawTable({ grid: f.grid, rowStates: f.rowStates });
    });
    let seed = 2026, res = lfExperiment(m, seed, 2000);
    const sel = selectBox(SCHEMES.map((s) => [s, LF_NAME[s]]), 'linear');
    const run = () => {
      bars.caption.textContent = V.L(
        `長條：${LF_NAME[sel.value]}「失敗的搜尋」平均要看幾格（下方小字是負載因子 α）`,
        `Bars: average cells examined by an unsuccessful search with ${LF_NAME[sel.value].toLowerCase()} (the small labels underneath are the load factor α)`,
        `棒グラフ：${LF_NAME[sel.value]}の「失敗する探索」が平均で見るマスの数（下の小さな数字は負荷率 α）`);
      player.load(lfFrames(res, sel.value, m));
    };
    sel.addEventListener('change', run);
    player.extra.append(
      V.field(V.L('長條圖要畫', 'Bars show', '棒グラフに描く方法'), sel),
      V.button(V.L('換一組隨機鍵再做一次', 'New random keys, run again', 'ランダムなキーを変えてもう一度'), () => { seed = V.rand(1, 1000000); res = lfExperiment(m, seed, 2000); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  V.register('ch11-chaining', setupChaining, () => {
    let t = chainBuild([], 7, 'div');
    const all = [[chainSummary(t, 'div')]];
    [3, 10, 17, 24, 10, 5].forEach((k) => { const r = chainInsert(t, k, 'div'); t = r.t; all.push(r.F); });
    all.push(chainSearch(t, 17, 'div').F, chainSearch(t, 31, 'div').F, chainSearch(t, 6, 'div').F);
    all.push(chainDelete(t, 10, 'div').F, chainDelete(t, 99, 'div').F);
    all.push([chainSummary(chainBuild([10, 20, 30, 40, 50], 10, 'div'), 'div')]);
    all.push(chainInsert(chainBuild([12, 33], 8, 'mul'), 41, 'mul').F);
    all.push([chainSummary(chainBuild([12, 33, 41, 57], 8, 'mul'), 'mul')]);
    return all;
  });
  V.register('ch11-open-addressing', setupOpen, () => {
    const all = [];
    ['linear', 'double'].forEach((s) => {
      const keys = [12, 23, 34, 13, 45, 24];
      const b = oaBatch(11, s, keys);
      all.push(b.F);
      let t = b.t;
      all.push(oaSearch(t, 45, s).F, oaSearch(t, 56, s).F);
      const d = oaDelete(t, 23, s);
      all.push(d.F);
      t = d.t;
      all.push(oaSearch(t, 34, s).F, oaInsert(t, 67, s).F, oaInsert(t, 34, s).F, oaDelete(t, 99, s).F);
      all.push([oaSummary(11, s, [['ins', 1], ['ins', 12], ['del', 1], ['ins', 23]]).frame, oaSummary(11, s, []).frame]);
      // 放滿之後再放一個
      all.push(oaInsert(V.span(0, 4).map((k) => k + 50), 99, s).F);
      all.push(oaSearch([1, DEL, 3, DEL, 5], 7, s).F);
    });
    return all;
  });
  V.register('ch11-load-factor', setupLoadFactor, () => {
    const res = lfExperiment(101, 7, 200);
    return SCHEMES.map((s) => lfFrames(res, s, 101));
  });
})();
