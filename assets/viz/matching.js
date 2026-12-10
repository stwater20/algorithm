/*
 * 第 25 章 二分圖匹配：互動圖解
 *   ch25-augmenting      一位一位同學找增廣路徑（交錯路徑），找到就沿路翻轉；最後用「點覆蓋」證明已經是最多
 *   ch25-hopcroft-karp   Hopcroft–Karp：每個階段先用 BFS 分層，再一次找出好幾條不共用點的最短增廣路徑
 *   ch25-gale-shapley    穩定配對：學生（或實驗室）依照志願序提出申請，對方暫時答應或婉拒
 *   ch25-hungarian       指派問題的匈牙利演算法：列與行減去最小值、用最少的直線蓋住所有的 0、調整，直到選得出 n 個 0
 */
(() => {
  'use strict';
  const V = window.AlgoViz;

  /** 固定種子的亂數，讓離線檢查每次都一樣。 */
  function seeded(seed) {
    let x = seed >>> 0;
    return (lo, hi) => {
      x = (x * 1664525 + 1013904223) >>> 0;
      return lo + (x % (hi - lo + 1));
    };
  }

  /* ------------------------------------------------------------------ */
  /* 共用：左邊 5 位同學、右邊 5 個攤位的二分圖                           */
  /* ------------------------------------------------------------------ */
  const LN = ['A', 'B', 'C', 'D', 'E'];
  const RN = ['1', '2', '3', '4', '5'];
  const BIP = {
    basic: { title: V.L('園遊會排班', 'School fair schedule', '文化祭のシフト'), adj: [[0, 1], [0, 2], [1], [2, 3, 4], [3]] },
    short: { title: V.L('有人一定排不到', 'Someone is left out', 'だれかが必ずあぶれる'), adj: [[0], [0, 1], [0], [1, 2], [2, 3]] },
    chain: { title: V.L('一條長長的增廣路徑', 'One long augmenting path', '長い増加パス'), adj: [[1, 0], [2, 1], [3, 2], [4, 3], [4]] },
  };

  function randomBip(rand) {
    const adj = LN.map(() => {
      const k = rand(1, 3), set = [];
      while (set.length < k) { const v = rand(0, 4); if (!set.includes(v)) set.push(v); }
      return set;
    });
    return { title: V.L('隨機產生的排班表', 'A random schedule', 'ランダムなシフト表'), adj };
  }

  const bipSpec = (inst) => ({
    width: 560, height: 330, r: 20,
    nodes: [
      ...LN.map((id, i) => ({ id: 'L' + i, label: id, x: 150, y: 42 + 62 * i, sub: 'above' })),
      ...RN.map((id, i) => ({ id: 'R' + i, label: id, x: 410, y: 42 + 62 * i, sub: 'above' })),
    ],
    edges: inst.adj.flatMap((vs, u) => vs.map((v) => ({ u: 'L' + u, v: 'R' + v }))),
    label: V.L(`${inst.title}：左邊是同學 A 到 E，右邊是攤位 1 到 5，連線代表這位同學會顧這個攤位`,
      `${inst.title}: students A to E on the left, booths 1 to 5 on the right; a line means that student can run that booth`,
      `${inst.title}：左は生徒 A〜E、右はブース 1〜5 です。線は、その生徒がそのブースを担当できることを表します`),
  });

  /** 二分圖的共用小工具：邊的編號、目前配對的畫法。 */
  function bipTools(inst) {
    const eid = {};
    let k = 0;
    inst.adj.forEach((vs, u) => vs.forEach((v) => { eid[`${u},${v}`] = k++; }));
    const mL = LN.map(() => -1), mR = RN.map(() => -1);
    const base = () => {
      const node = {}, edge = {};
      mL.forEach((v, u) => {
        if (v >= 0) { node['L' + u] = 'done'; node['R' + v] = 'done'; edge[eid[`${u},${v}`]] = 'tree'; }
      });
      return { node, edge };
    };
    const size = () => mL.filter((v) => v >= 0).length;
    const pairs = () => mL.map((v, u) => (v >= 0 ? `${LN[u]}–${RN[v]}` : null)).filter(Boolean).join(V.L('、', ', ', '、'));
    return { eid, mL, mR, base, size, pairs };
  }

  /** 沿著一條增廣路徑翻轉。path：[[u, v, 已配對?], ...]，從沒配對的同學開始、在沒配對的攤位結束。 */
  function flip(T, path) {
    path.forEach(([u, v, matched]) => { if (!matched) { T.mL[u] = v; T.mR[v] = u; } });
  }

  /** 把路徑寫成「C → 2 → A → 1 → B → 3」：沒配對的邊走到攤位，配對的邊從攤位回到同學。 */
  function pathText(path) {
    const names = [LN[path[0][0]]];
    path.forEach(([u, v, matched]) => names.push(matched ? LN[u] : RN[v]));
    return names.join(' → ');
  }

  function describePath(path) {
    const free = path.filter((e) => !e[2]).map(([u, v]) => `${LN[u]}–${RN[v]}`);
    const used = path.filter((e) => e[2]).map(([u, v]) => `${LN[u]}–${RN[v]}`);
    return used.length
      ? V.L(`路上還沒配對的邊有 ${free.length} 條（${free.join('、')}），已經配對的邊有 ${used.length} 條（${used.join('、')}），兩種邊一條接一條交錯出現，頭尾兩端都還沒有配對。`,
        `It has ${free.length} unmatched edges (${free.join(', ')}) and ${used.length} matched edge${used.length > 1 ? 's' : ''} (${used.join(', ')}). The two kinds take turns all the way along, and both ends are still unmatched.`,
        `まだマッチしていない辺が ${free.length} 本（${free.join('、')}）、マッチ済みの辺が ${used.length} 本（${used.join('、')}）あり、2 種類の辺が交互に並んでいます。両端はどちらもまだペアがいません。`)
      : V.L(`這條路只有一條邊 ${free[0]}，兩端都還沒有配對。`,
        `This path is just one edge, ${free[0]}, and both of its ends are still unmatched.`,
        `この道は辺 ${free[0]} の 1 本だけで、両端ともまだペアがいません。`);
  }

  /** König：從沒配對的同學出發，沿著「沒配對的邊到攤位、配對的邊回同學」走得到的點 Z。覆蓋 =（左邊不在 Z）∪（右邊在 Z）。 */
  function konigCover(inst, mL, mR) {
    const zL = LN.map(() => false), zR = RN.map(() => false);
    const q = [];
    mL.forEach((v, u) => { if (v < 0) { zL[u] = true; q.push(u); } });
    for (let h = 0; h < q.length; h++) {
      const u = q[h];
      inst.adj[u].forEach((v) => {
        if (mL[u] === v || zR[v]) return;
        zR[v] = true;
        const w = mR[v];
        if (w >= 0 && !zL[w]) { zL[w] = true; q.push(w); }
      });
    }
    const cover = [];
    LN.forEach((_, u) => { if (!zL[u]) cover.push('L' + u); });
    RN.forEach((_, v) => { if (zR[v]) cover.push('R' + v); });
    return cover;
  }

  function coverFrame(inst, T, line) {
    const cover = konigCover(inst, T.mL, T.mR);
    const b = T.base();
    const label = (id) => (id[0] === 'L' ? LN[+id.slice(1)] : RN[+id.slice(1)]);
    if (T.size() === LN.length) {
      return { line, ...b, msg: V.L(`完成了！五位同學都排到了攤位：${T.pairs()}。每一位同學都有配對，這叫做「完美匹配」，當然不可能再更多了。`,
        `Done! All five students have a booth: ${T.pairs()}. When everyone has a partner, it's called a "perfect matching," and of course you can't do better than that.`,
        `完成です！5 人の生徒全員にブースが決まりました：${T.pairs()}。全員にペアがいるので、これを「完全マッチング」といいます。もちろん、これ以上は増やせません。`) };
    }
    cover.forEach((id) => { b.node[id] = 'pivot'; });
    const many = cover.length > 1;
    return {
      line, ...b,
      msg: V.L(`完成了！最大匹配有 ${T.size()} 組：${T.pairs()}。為什麼不可能更多？看看紫色的 ${cover.length} 個點 ${cover.map(label).join('、')}：每一條連線至少有一端是紫色的。每一組配對都得用掉一個紫色的點，而且不同的配對用的是不同的點，所以配對最多只有 ${cover.length} 組。`,
        `Done! The maximum matching has ${T.size()} pair${T.size() > 1 ? 's' : ''}: ${T.pairs()}. Why can't there be more? Look at the purple ${many ? `vertices ${cover.map(label).join(', ')}` : `vertex ${label(cover[0])}`}: every line has at least one purple end. Each pair uses up a purple vertex, and different pairs use different ones, so there can be at most ${cover.length} pair${many ? 's' : ''}.`,
        `完成です！最大マッチングは ${T.size()} 組です：${T.pairs()}。なぜこれ以上増やせないのでしょう？紫色の ${cover.length} 個の頂点 ${cover.map(label).join('、')} を見てください。どの線も、少なくとも片方の端が紫色です。ペアを 1 組作るたびに紫色の頂点を 1 つ使い、違うペアは違う頂点を使うので、ペアは多くても ${cover.length} 組しか作れません。`),
    };
  }

  /* ------------------------------------------------------------------ */
  /* 1. 一位一位找增廣路徑                                                */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（max_matching）：1 def、4 for v、9 沒配對或遞迴成功、10 沿路翻轉、12 失敗、14 for u、15 呼叫 try_augment
  function augFrames(inst) {
    const T = bipTools(inst), F = [];
    const snap = (o) => {
      const b = T.base();
      F.push({ line: o.line, msg: o.msg, node: { ...b.node, ...(o.node || {}) }, edge: { ...b.edge, ...(o.edge || {}) }, nodeSub: o.sub || {} });
    };
    snap({ line: 1, msg: V.L(`「${inst.title}」：左邊是同學 A 到 E，右邊是攤位 1 到 5，連線代表這位同學會顧這個攤位。每位同學最多顧一個攤位，每個攤位也只需要一位同學。綠色的粗線是目前的配對，一開始一組都沒有。`,
      `"${inst.title}": students A to E are on the left and booths 1 to 5 on the right. A line means that student can run that booth. Each student runs at most one booth, and each booth needs only one student. Thick green lines show the current matching, and at the start there are none.`,
      `「${inst.title}」：左が生徒 A〜E、右がブース 1〜5 です。線は、その生徒がそのブースを担当できることを表します。生徒は 1 人につきブース 1 つまで、ブースも 1 つにつき生徒 1 人で足ります。緑の太い線がいまのマッチングで、最初は 1 組もありません。`) });

    let seen;
    const trail = [];
    const overlay = (cur) => {
      const node = {}, edge = {};
      seen.forEach((s, v) => { if (s) node['R' + v] = 'visited'; });
      trail.forEach(([u, v, matched]) => { edge[T.eid[`${u},${v}`]] = matched ? 'swap' : 'compare'; node['L' + u] = 'visited'; });
      if (cur != null) node['L' + cur] = 'current';
      return { node, edge };
    };
    const tryAug = (u) => {
      for (const v of inst.adj[u]) {
        if (seen[v]) continue;
        seen[v] = true;
        trail.push([u, v, false]);
        if (T.mR[v] < 0) {
          const o = overlay(u);
          snap({ line: 9, ...o, msg: V.L(`${LN[u]} 看看攤位 ${RN[v]}：這個攤位還沒有人顧！從 ${LN[trail[0][0]]} 一路走到這裡的路，就是一條增廣路徑。`,
            `${LN[u]} checks booth ${RN[v]}: nobody is running it yet! The path from ${LN[trail[0][0]]} all the way here is an augmenting path.`,
            `${LN[u]} がブース ${RN[v]} を見ます。このブースはまだ空いています！${LN[trail[0][0]]} からここまでたどってきた道が、増加パスです。`) });
          return true;
        }
        const w = T.mR[v];
        trail.push([w, v, true]);
        const o = overlay(w);
        o.node['L' + u] = 'visited';
        snap({ line: 9, ...o, msg: V.L(`${LN[u]} 看看攤位 ${RN[v]}：已經由 ${LN[w]} 顧著了。那就沿著配對的邊去問 ${LN[w]}：「你能不能換到別的攤位？」如果 ${LN[w]} 換得走，${LN[u]} 就能接手攤位 ${RN[v]}。`,
          `${LN[u]} checks booth ${RN[v]}: ${LN[w]} is already running it. So follow the matched edge and ask ${LN[w]}, "Could you switch to another booth?" If ${LN[w]} can move, ${LN[u]} can take over booth ${RN[v]}.`,
          `${LN[u]} がブース ${RN[v]} を見ます。すでに ${LN[w]} が担当しています。そこで、マッチした辺をたどって ${LN[w]} に「別のブースに移れますか？」と聞いてみます。${LN[w]} が移れれば、${LN[u]} がブース ${RN[v]} を引き継げます。`) });
        if (tryAug(w)) return true;
        trail.pop();
        trail.pop();
        const back = overlay(u);
        snap({ line: 4, ...back, msg: V.L(`${LN[w]} 沒辦法換，所以 ${LN[u]} 也拿不到攤位 ${RN[v]}。回到 ${LN[u]}，看看下一個還沒問過的攤位。`,
          `${LN[w]} can't switch, so ${LN[u]} can't get booth ${RN[v]} either. Back to ${LN[u]}, to look at the next booth nobody has asked about yet.`,
          `${LN[w]} は移れないので、${LN[u]} もブース ${RN[v]} はもらえません。${LN[u]} に戻って、まだ聞いていない次のブースを見てみます。`) });
      }
      const o = overlay(u);
      snap({ line: 12, ...o, msg: V.L(`${LN[u]} 會顧的攤位，不是已經在這一輪問過，就是對方換不走。從 ${LN[u]} 出發，此路不通。`,
        `Every booth ${LN[u]} can run has either been asked about already this round, or its student can't move. Starting from ${LN[u]}, there's no way through.`,
        `${LN[u]} が担当できるブースは、この回ですでに聞いたか、担当者が移れないかのどちらかです。${LN[u]} から出発する道は行き止まりです。`) });
      return false;
    };

    inst.adj.forEach((vs, u) => {
      seen = RN.map(() => false);
      trail.length = 0;
      const before = T.size();
      if (!vs.length) {
        snap({ line: 14, node: { ['L' + u]: 'current' }, msg: V.L(`輪到 ${LN[u]}：${LN[u]} 沒有會顧的攤位，只好先跳過。`,
          `${LN[u]}'s turn: there's no booth ${LN[u]} can run, so we skip ${LN[u]} for now.`,
          `${LN[u]} の番です。${LN[u]} が担当できるブースはないので、ひとまず飛ばします。`) });
        return;
      }
      snap({ line: 15, node: { ['L' + u]: 'current' }, msg: V.L(`輪到 ${LN[u]}。${LN[u]} 還沒有攤位，從 ${LN[u]} 出發找一條增廣路徑：先清空「這一輪問過的攤位」的記錄。`,
        `${LN[u]}'s turn. ${LN[u]} has no booth yet, so we look for an augmenting path starting from ${LN[u]}. First, clear the record of "booths asked about this round."`,
        `${LN[u]} の番です。${LN[u]} にはまだブースがないので、${LN[u]} から増加パスを探します。まず「この回で聞いたブース」の記録を空にします。`) });
      if (tryAug(u)) {
        const path = trail.slice();
        const node = {}, edge = {};
        path.forEach(([a, v, matched]) => { node['L' + a] = 'path'; node['R' + v] = 'path'; edge[T.eid[`${a},${v}`]] = matched ? 'swap' : 'path'; });
        snap({ line: 9, node, edge, msg: V.L(`增廣路徑是 ${pathText(path)}。${describePath(path)}`,
          `The augmenting path is ${pathText(path)}. ${describePath(path)}`,
          `増加パスは ${pathText(path)} です。${describePath(path)}`) });
        flip(T, path);
        const changed = {};
        path.forEach(([a, v, matched]) => { if (!matched) changed[T.eid[`${a},${v}`]] = 'path'; });
        snap({ line: 10, edge: changed, msg: V.L(`把這條路上的邊全部翻轉：沒配對的變成配對，原本配對的拆開。${path.length > 1 ? '原本就有攤位的同學只是換了一個，沒有人被丟下，' : ''}配對數從 ${before} 變成 ${T.size()}。`,
          `Flip every edge on this path: unmatched edges become matched, and matched ones are split up. ${path.length > 1 ? 'Students who already had a booth just switch to a different one, and nobody is left behind. ' : ''}The number of pairs goes from ${before} to ${T.size()}.`,
          `この道の辺をすべて反転します。マッチしていない辺はマッチに、マッチしていた辺は解消されます。${path.length > 1 ? 'もともとブースがあった生徒は別のブースに移るだけで、だれも取り残されません。' : ''}ペアの数は ${before} から ${T.size()} になりました。`) });
      } else {
        snap({ line: 15, node: { ['L' + u]: 'current' }, msg: V.L(`從 ${LN[u]} 出發找不到增廣路徑，${LN[u]} 這次排不到攤位。可以證明：之後的同學加入後，${LN[u]} 也不會再找到增廣路徑，所以不需要回頭重試。`,
          `There's no augmenting path from ${LN[u]}, so ${LN[u]} doesn't get a booth this time. It can be proved that even after later students join, ${LN[u]} still won't find an augmenting path, so there's no need to come back and try again.`,
          `${LN[u]} から出発する増加パスは見つからないので、今回 ${LN[u]} はブースに入れません。このあとほかの生徒が加わっても、${LN[u]} から増加パスが見つかることはないと証明できます。なので、あとで戻ってやり直す必要はありません。`) });
      }
    });
    F.push(coverFrame(inst, T, 0));
    return F;
  }

  const AUG_LEGEND = [
    ['current', V.L('正在找路的同學', 'Student looking for a path', '道を探している生徒')],
    ['visited', V.L('這一輪問過的點', 'Asked about this round', 'この回で聞いた頂点')],
    ['compare', V.L('正在嘗試的邊（還沒配對）', 'Edge being tried (unmatched)', '試している辺（未マッチ）')],
    ['swap', V.L('已配對、正要拆開的邊', 'Matched edge about to be split', 'マッチ済みで、これから外す辺')],
    ['path', V.L('增廣路徑', 'Augmenting path', '増加パス')],
    ['tree', V.L('目前的配對', 'Current matching', 'いまのマッチング')],
    ['done', V.L('已經有配對的點', 'Matched vertex', 'ペアがいる頂点')],
    ['pivot', V.L('點覆蓋（最後的證明）', 'Vertex cover (the final proof)', '頂点被覆（最後の証明）')],
  ];

  function setupBipPlayer(fig, framesOf, legend) {
    let stage = null, draw = null;
    const player = V.mount(fig, (st) => { stage = st; return (f) => { if (draw) draw(f); }; }, legend);
    const run = (inst) => { draw = V.graph(stage, bipSpec(inst)); player.load(framesOf(inst)); };
    player.extra.append(
      V.button(V.L('園遊會排班', 'School fair schedule', '文化祭のシフト'), () => run(BIP.basic)),
      V.button(V.L('有人一定排不到', 'Someone is left out', 'だれかが必ずあぶれる'), () => run(BIP.short)),
      V.button(V.L('一條長長的增廣路徑', 'One long augmenting path', '長い増加パス'), () => run(BIP.chain)),
      V.button(V.L('隨機產生排班表', 'Random schedule', 'ランダムなシフト表'), () => run(randomBip(V.rand))),
    );
    run(BIP.basic);
  }

  /* ------------------------------------------------------------------ */
  /* 2. Hopcroft–Karp                                                    */
  /* ------------------------------------------------------------------ */
  // 程式碼行號（hopcroft_karp）：1 def、10 翻轉、11 找到一條、13 走不通、17 bfs_layers 分層、19 結束
  function hkFrames(inst) {
    const T = bipTools(inst), F = [];
    const snap = (o) => {
      const b = T.base();
      F.push({ line: o.line, msg: o.msg, node: { ...b.node, ...(o.node || {}) }, edge: { ...b.edge, ...(o.edge || {}) }, nodeSub: o.sub || {} });
    };
    snap({ line: 1, msg: V.L(`「${inst.title}」：Hopcroft–Karp 不是一次只幫一位同學找路，而是分成好幾個「階段」。每個階段先從所有還沒配對的同學同時出發做 BFS，量出最短的增廣路徑有多長，再一口氣找出好幾條這種長度、彼此不共用點的路，一起翻轉。`,
      `"${inst.title}": instead of finding a path for one student at a time, Hopcroft–Karp works in "phases." Each phase starts a BFS from all unmatched students at once to measure how long the shortest augmenting path is, then finds several paths of exactly that length that share no vertices, and flips them all together.`,
      `「${inst.title}」：Hopcroft–Karp は、1 人ずつ道を探すのではなく、いくつかの「フェーズ」に分けて進みます。各フェーズでは、まだペアのいない生徒全員から同時に BFS を始めて、最短の増加パスの長さを測ります。そして、その長さで互いに頂点を共有しない道をまとめていくつも見つけ、いっしょに反転します。`) });

    for (let phase = 1; phase <= 10; phase++) {
      const layL = LN.map(() => Infinity), layR = RN.map(() => Infinity);
      const sub = () => {
        const o = {};
        layL.forEach((d, u) => { if (d < Infinity) o['L' + u] = V.L(`第 ${d} 層`, `layer ${d}`, `第 ${d} 層`); });
        layR.forEach((d, v) => { if (d < Infinity) o['R' + v] = V.L(`第 ${d} 層`, `layer ${d}`, `第 ${d} 層`); });
        return o;
      };
      const lit = () => {
        const node = {};
        layL.forEach((d, u) => { if (d < Infinity) node['L' + u] = 'frontier'; });
        layR.forEach((d, v) => { if (d < Infinity) node['R' + v] = 'frontier'; });
        return node;
      };
      let frontier = [];
      LN.forEach((_, u) => { if (T.mL[u] < 0 && inst.adj[u].length) { layL[u] = 0; frontier.push(u); } });
      const freeNames = frontier.map((u) => LN[u]);
      if (!frontier.length) {
        snap({ line: 19, msg: V.L(`第 ${phase} 個階段：每一位會顧攤位的同學都已經有配對了，沒有人需要找路，演算法結束。`,
          `Phase ${phase}: every student who can run a booth already has a partner. Nobody needs a path, so the algorithm stops.`,
          `フェーズ ${phase}：ブースを担当できる生徒には、全員もうペアがいます。道を探す人はいないので、アルゴリズムは終了です。`) });
        break;
      }
      const pairsSoFar = T.size() === 1 ? '1 pair' : `${T.size()} pairs`;
      snap({ line: 17, node: lit(), sub: sub(), msg: freeNames.length > 1
        ? V.L(`第 ${phase} 個階段開始，目前有 ${T.size()} 組配對。還沒配對的同學 ${freeNames.join('、')} 一起站在第 0 層，同時出發做 BFS。`,
          `Phase ${phase} begins, with ${pairsSoFar} so far. The unmatched students ${freeNames.join(', ')} all stand on layer 0 and start the BFS together.`,
          `フェーズ ${phase} の始まりです。いまペアは ${T.size()} 組あります。まだペアのいない生徒 ${freeNames.join('、')} がそろって第 0 層に立ち、同時に BFS を始めます。`)
        : V.L(`第 ${phase} 個階段開始，目前有 ${T.size()} 組配對。還沒配對的同學只剩 ${freeNames[0]}，讓 ${freeNames[0]} 站在第 0 層，出發做 BFS。`,
          `Phase ${phase} begins, with ${pairsSoFar} so far. Only ${freeNames[0]} is still unmatched, so ${freeNames[0]} stands on layer 0 and starts the BFS.`,
          `フェーズ ${phase} の始まりです。いまペアは ${T.size()} 組あります。まだペアのいない生徒は ${freeNames[0]} だけなので、${freeNames[0]} が第 0 層に立って BFS を始めます。`) });

      let target = Infinity, depth = 0;
      while (frontier.length && target === Infinity) {
        const rights = [];
        frontier.forEach((u) => inst.adj[u].forEach((v) => {
          if (T.mL[u] !== v && layR[v] === Infinity) { layR[v] = depth + 1; rights.push(v); }
        }));
        if (!rights.length) break;
        rights.sort((a, b) => a - b);
        const freeR = rights.filter((v) => T.mR[v] < 0);
        if (freeR.length) {
          target = depth + 1;
          const which = freeR.length === rights.length
            ? (rights.length > 1 ? V.L('這些攤位都還沒有人顧', 'None of these booths has anyone yet', 'これらのブースはどれもまだ空いています') : V.L('這個攤位還沒有人顧', 'This booth has nobody yet', 'このブースはまだ空いています'))
            : V.L(`其中攤位 ${freeR.map((v) => RN[v]).join('、')} 還沒有人顧`,
              `Booth${freeR.length > 1 ? 's' : ''} ${freeR.map((v) => RN[v]).join(', ')} ${freeR.length > 1 ? 'are' : 'is'} still free`,
              `そのうちブース ${freeR.map((v) => RN[v]).join('、')} はまだ空いています`);
          snap({ line: 17, node: lit(), sub: sub(), msg: V.L(`第 ${depth + 1} 層：沿著還沒配對的邊，走到攤位 ${rights.map((v) => RN[v]).join('、')}。${which}，所以最短的增廣路徑有 ${target} 條邊，BFS 就停在這一層。`,
            `Layer ${depth + 1}: following unmatched edges, we reach booth${rights.length > 1 ? 's' : ''} ${rights.map((v) => RN[v]).join(', ')}. ${which}, so the shortest augmenting path has ${target} edge${target > 1 ? 's' : ''}, and the BFS stops at this layer.`,
            `第 ${depth + 1} 層：まだマッチしていない辺をたどって、ブース ${rights.map((v) => RN[v]).join('、')} に着きました。${which}。なので最短の増加パスは辺 ${target} 本で、BFS はこの層で止まります。`) });
          break;
        }
        const next = [];
        rights.forEach((v) => { const w = T.mR[v]; if (layL[w] === Infinity) { layL[w] = depth + 2; next.push(w); } });
        const they = rights.length > 1 ? V.L('它們都', 'all of them already have', 'どのブースにも') : V.L('它', 'it already has', 'そのブースには');
        snap({ line: 17, node: lit(), sub: sub(), msg: V.L(`第 ${depth + 1} 層：沿著還沒配對的邊走到攤位 ${rights.map((v) => RN[v]).join('、')}，${they}已經有人顧了。第 ${depth + 2} 層：沿著配對的邊，回到顧著${rights.length > 1 ? '它們' : '它'}的同學 ${next.map((w) => LN[w]).join('、')}。`,
          `Layer ${depth + 1}: following unmatched edges, we reach booth${rights.length > 1 ? 's' : ''} ${rights.map((v) => RN[v]).join(', ')}, and ${they} someone. Layer ${depth + 2}: following matched edges back, we reach the student${next.length > 1 ? 's' : ''} running ${rights.length > 1 ? 'them' : 'it'}: ${next.map((w) => LN[w]).join(', ')}.`,
          `第 ${depth + 1} 層：まだマッチしていない辺をたどって、ブース ${rights.map((v) => RN[v]).join('、')} に着きましたが、${they}すでに担当者がいます。第 ${depth + 2} 層：マッチした辺をたどって、そこを担当している生徒 ${next.map((w) => LN[w]).join('、')} に戻ります。`) });
        frontier = next;
        depth += 2;
      }
      if (target === Infinity) {
        snap({ line: 19, node: lit(), sub: sub(), msg: V.L(`BFS 一層一層走完，都沒有碰到空著的攤位。這代表已經沒有任何增廣路徑，演算法在第 ${phase} 個階段結束，一共做了 ${phase - 1} 個有找到路的階段。`,
          `The BFS went through every layer without reaching a free booth. That means there are no augmenting paths left, so the algorithm ends in phase ${phase}, after ${phase - 1} phase${phase - 1 === 1 ? '' : 's'} that found paths.`,
          `BFS で層を最後までたどっても、空いているブースには着きませんでした。つまり、増加パスはもう 1 本もありません。アルゴリズムはフェーズ ${phase} で終了します。道が見つかったフェーズは全部で ${phase - 1} 回でした。`) });
        break;
      }

      // ---- DFS：沿著層次往下，找不共用點的最短增廣路徑 ----
      const usedL = LN.map(() => false), usedR = RN.map(() => false), dead = LN.map(() => false);
      const dfs = (u) => {
        for (const v of inst.adj[u]) {
          if (T.mL[u] === v || layR[v] !== layL[u] + 1 || usedR[v]) continue;
          if (T.mR[v] < 0) {
            if (layR[v] !== target) continue;
            usedR[v] = true; usedL[u] = true;
            return [[u, v, false]];
          }
          const w = T.mR[v];
          if (layL[w] !== layR[v] + 1 || usedL[w] || dead[w]) continue;
          const rest = dfs(w);
          if (rest) { usedR[v] = true; usedL[u] = true; return [[u, v, false], [w, v, true], ...rest]; }
        }
        dead[u] = true;
        return null;
      };
      const found = [];
      LN.forEach((_, u) => {
        if (layL[u] !== 0) return;
        const p = dfs(u);
        const node = lit(), edge = {};
        found.forEach((q) => q.forEach(([a, v, m]) => { node['L' + a] = 'path'; node['R' + v] = 'path'; edge[T.eid[`${a},${v}`]] = m ? 'swap' : 'path'; }));
        if (p) {
          found.push(p);
          p.forEach(([a, v, m]) => { node['L' + a] = 'path'; node['R' + v] = 'path'; edge[T.eid[`${a},${v}`]] = m ? 'swap' : 'path'; });
          node['L' + u] = 'current';
          snap({ line: 11, node, edge, sub: sub(), msg: V.L(`從 ${LN[u]} 沿著層次一層一層往下找：${pathText(p)}，這是一條最短的增廣路徑（${p.length} 條邊）。它用到的點，在這個階段都不能再借給別的路徑。`,
            `From ${LN[u]}, go down one layer at a time: ${pathText(p)}. This is a shortest augmenting path (${p.length} edge${p.length > 1 ? 's' : ''}). The vertices it uses can't be lent to any other path during this phase.`,
            `${LN[u]} から層を 1 つずつ下っていきます：${pathText(p)}。これが最短の増加パスです（辺は ${p.length} 本）。この道が使った頂点は、このフェーズのあいだ、ほかの道には貸せません。`) });
        } else {
          node['L' + u] = 'current';
          snap({ line: 13, node, edge, sub: sub(), msg: V.L(`從 ${LN[u]} 往下找不到可以用的路：需要經過的點已經被這個階段的其他路徑占走了，或是根本走不到空著的攤位。這個階段先讓 ${LN[u]} 等一等。`,
            `Going down from ${LN[u]}, there's no usable path: the vertices it would need are already taken by other paths in this phase, or it can't reach a free booth at all. ${LN[u]} sits this phase out.`,
            `${LN[u]} から下っても、使える道が見つかりません。通るはずの頂点がこのフェーズのほかの道にもう使われているか、そもそも空いているブースまで届かないからです。このフェーズでは、${LN[u]} には少し待ってもらいます。`) });
        }
      });
      const before = T.size();
      found.forEach((p) => flip(T, p));
      snap({ line: 10, msg: found.length > 1
        ? V.L(`把這個階段找到的 ${found.length} 條增廣路徑全部翻轉。程式其實在 DFS 找到每一條的當下就沿路翻轉了；因為它們不共用任何點，先翻哪一條結果都一樣，圖上就等到最後一起畫出來。配對數從 ${before} 變成 ${T.size()}。`,
          `Flip all ${found.length} augmenting paths found in this phase. The code actually flips each one the moment the DFS finds it; since they share no vertices, the order makes no difference, so the picture waits and draws them all at the end. The number of pairs goes from ${before} to ${T.size()}.`,
          `このフェーズで見つけた ${found.length} 本の増加パスを、すべて反転します。実はプログラムでは、DFS で見つけたその場で 1 本ずつ反転しています。どの道も頂点を共有しないので、どれから反転しても結果は同じです。そこで図では、最後にまとめて描いています。ペアの数は ${before} から ${T.size()} になりました。`)
        : V.L(`這個階段只找到 1 條增廣路徑，把它翻轉（程式在 DFS 找到它的當下就沿路翻轉了），配對數從 ${before} 變成 ${T.size()}。`,
          `Only 1 augmenting path was found in this phase. Flip it (the code flips it the moment the DFS finds it). The number of pairs goes from ${before} to ${T.size()}.`,
          `このフェーズで見つかった増加パスは 1 本だけです。それを反転します（プログラムでは、DFS で見つけたその場で反転しています）。ペアの数は ${before} から ${T.size()} になりました。`) });
    }
    F.push(coverFrame(inst, T, 0));
    return F;
  }

  const HK_LEGEND = [
    ['frontier', V.L('BFS 分好層的點', 'Placed in a BFS layer', 'BFS で層が決まった頂点')],
    ['current', V.L('正在出發的同學', 'Student setting out', '出発する生徒')],
    ['path', V.L('這個階段找到的增廣路徑', 'Augmenting paths found this phase', 'このフェーズで見つけた増加パス')],
    ['swap', V.L('路徑上已配對、即將拆開的邊', 'Matched edge on a path, about to be split', '道の上のマッチ済みで、これから外す辺')],
    ['tree', V.L('目前的配對', 'Current matching', 'いまのマッチング')],
    ['done', V.L('已經有配對的點', 'Matched vertex', 'ペアがいる頂点')],
    ['pivot', V.L('點覆蓋（最後的證明）', 'Vertex cover (the final proof)', '頂点被覆（最後の証明）')],
  ];

  /* ------------------------------------------------------------------ */
  /* 3. Gale–Shapley 穩定配對                                            */
  /* ------------------------------------------------------------------ */
  const STU = [V.L('小安', 'Ann', 'アン'), V.L('小博', 'Ben', 'ヒロ'), V.L('小晴', 'Cleo', 'ハル'), V.L('小德', 'Dev', 'ダイ')];
  const LAB = [V.L('甲', 'W', 'W'), V.L('乙', 'X', 'X'), V.L('丙', 'Y', 'Y'), V.L('丁', 'Z', 'Z')];
  const labName = (i) => V.L(`實驗室${LAB[i]}`, `Lab ${LAB[i]}`, `${LAB[i]} 研究室`);
  /** 英文的序數：1st、2nd、3rd、4th。 */
  const ord = (k) => `${k}${['th', 'st', 'nd', 'rd'][k] || 'th'}`;
  const GS = {
    // sp[學生] = 由最想去到最不想去的實驗室；lp[實驗室] = 由最想收到最不想收的學生
    basic: { sp: [[1, 3, 2, 0], [2, 1, 0, 3], [3, 2, 0, 1], [1, 2, 3, 0]], lp: [[1, 2, 3, 0], [2, 1, 0, 3], [0, 3, 1, 2], [3, 0, 2, 1]] },
    same: { sp: [[0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3]], lp: [[3, 2, 1, 0], [3, 2, 1, 0], [3, 2, 1, 0], [3, 2, 1, 0]] },
  };

  function randomGs(rand) {
    const perm = () => { const a = [0, 1, 2, 3]; for (let k = 3; k > 0; k--) { const j = rand(0, k); [a[k], a[j]] = [a[j], a[k]]; } return a; };
    return { sp: STU.map(perm), lp: LAB.map(perm) };
  }

  /** studentsPropose = true：學生提出申請；false：實驗室提出邀請。 */
  function gsFrames(inst, studentsPropose) {
    const n = 4, F = [];
    const P = studentsPropose ? inst.sp : inst.lp, R = studentsPropose ? inst.lp : inst.sp;
    const pName = (i) => (studentsPropose ? STU[i] : labName(i));
    const rName = (i) => (studentsPropose ? labName(i) : STU[i]);
    const rank = R.map((list) => { const o = []; list.forEach((p, k) => { o[p] = k; }); return o; });
    const next = P.map(() => 0), mine = P.map(() => -1), holder = R.map(() => -1);
    const refused = P.map(() => []); // refused[p]：p 被拒絕過的對象
    let proposals = 0;
    const nextWord = studentsPropose
      ? V.L('下一個志願', 'the next choice on their list', '次の志望')
      : V.L('排在下一位的學生', 'the next student on its list', '次の順位の学生');

    const snap = (o) => {
      // 上面的表格永遠是學生的志願，下面是實驗室的偏好
      const sGrid = inst.sp.map((list) => list.map((l) => LAB[l]));
      const lGrid = inst.lp.map((list) => list.map((s) => STU[s]));
      const sStates = {}, lStates = {};
      const markP = (p, r, cls) => {
        if (studentsPropose) sStates[`${p},${inst.sp[p].indexOf(r)}`] = cls; else lStates[`${p},${inst.lp[p].indexOf(r)}`] = cls;
      };
      const markR = (r, p, cls) => {
        if (studentsPropose) lStates[`${r},${inst.lp[r].indexOf(p)}`] = cls; else sStates[`${r},${inst.sp[r].indexOf(p)}`] = cls;
      };
      refused.forEach((list, p) => list.forEach((r) => { markP(p, r, 'bad'); markR(r, p, 'bad'); }));
      mine.forEach((r, p) => { if (r >= 0) { markP(p, r, 'good'); markR(r, p, 'good'); } });
      if (o.ask) { markP(o.ask[0], o.ask[1], 'compare'); markR(o.ask[1], o.ask[0], 'compare'); }
      const pairOfStudent = STU.map((_, s) => {
        const l = studentsPropose ? mine[s] : holder[s];
        return l >= 0 ? LAB[l] : '—';
      });
      const cellStates = {};
      if (o.ask) cellStates[studentsPropose ? o.ask[0] : o.ask[1]] = 'compare';
      F.push({
        line: o.line, msg: o.msg, proposals,
        s: { grid: sGrid, states: sStates },
        l: { grid: lGrid, states: lStates },
        c: { cells: pairOfStudent, states: cellStates },
      });
    };

    snap({
      line: 1,
      msg: studentsPropose
        ? V.L('四位學生要分到四間實驗室，每間實驗室收一位。上面的表格是每位學生的志願序，下面是每間實驗室心中的排序。這次由學生依照志願序，一間一間提出申請。',
          "Four students need to be placed in four labs, one student per lab. The top table lists each student's choices in order, and the bottom table shows how each lab ranks the students. This time the students apply, one lab at a time, in order of preference.",
          '4 人の学生を 4 つの研究室に割り当てます。どの研究室も 1 人ずつ受け入れます。上の表は各学生の志望順位、下の表は各研究室が心の中でつけている順位です。今回は、学生が志望の順に 1 つずつ研究室に申し込みます。')
        : V.L('這次換成由實驗室主動邀請學生：每間實驗室依照自己心中的排序，一位一位發出邀請，學生則暫時答應目前最喜歡的那一間。',
          'This time the labs take the lead and invite students. Each lab sends invitations one at a time, following its own ranking, and each student tentatively accepts the lab they like best so far.',
          '今回は、研究室のほうから学生を誘います。各研究室は自分の順位にしたがって 1 人ずつ声をかけ、学生はその時点でいちばん気に入っている研究室に仮の OK を出します。'),
    });
    for (let guard = 0; guard < 40; guard++) {
      const p = mine.findIndex((r, i) => r < 0 && next[i] < n);
      if (p < 0) break;
      const r = P[p][next[p]];
      const k = next[p] + 1;
      next[p]++;
      proposals++;
      snap({
        line: 13, ask: [p, r],
        msg: studentsPropose
          ? V.L(`${pName(p)}目前還沒有實驗室，向還沒申請過的志願裡排最前面的${rName(r)}（第 ${k} 志願）提出申請。`,
            `${pName(p)} has no lab yet, so ${pName(p)} applies to ${rName(r)}, the highest choice not tried yet (${ord(k)} choice).`,
            `${pName(p)}はまだ研究室が決まっていないので、まだ申し込んでいない志望のうちいちばん上の${rName(r)}（第 ${k} 志望）に申し込みます。`)
          : V.L(`${pName(p)}目前還沒有學生，邀請還沒邀請過的學生裡排最前面的${rName(r)}（第 ${k} 順位）。`,
            `${pName(p)} has no student yet, so it invites ${rName(r)}, the highest-ranked student it hasn't invited yet (${ord(k)} on its list).`,
            `${pName(p)}にはまだ学生がいないので、まだ声をかけていない学生のうちいちばん上の${rName(r)}（第 ${k} 位）を誘います。`),
      });
      const q = holder[r];
      if (q < 0) {
        holder[r] = p; mine[p] = r;
        snap({ line: 17, msg: V.L(`${rName(r)}目前還沒有對象，先暫時答應${pName(p)}。「暫時」的意思是：之後如果來了${rName(r)}更喜歡的對象，還可以改變心意。`,
          `${rName(r)} has no match yet, so ${rName(r)} tentatively says yes to ${pName(p)}. "Tentatively" means the answer can still change if someone ${rName(r)} likes better shows up later.`,
          `${rName(r)}にはまだ相手がいないので、ひとまず${pName(p)}に仮の OK を出します。「仮」というのは、あとで${rName(r)}がもっと気に入る相手が来たら、考えを変えてもよいという意味です。`) });
      } else if (rank[r][p] < rank[r][q]) {
        holder[r] = p; mine[p] = r; mine[q] = -1; refused[q].push(r);
        snap({ line: 19, msg: V.L(`${rName(r)}比較喜歡${pName(p)}（排第 ${rank[r][p] + 1}），勝過目前暫時答應的${pName(q)}（排第 ${rank[r][q] + 1}）。於是${rName(r)}改成答應${pName(p)}，婉拒${pName(q)}。${pName(q)}回到「還沒有對象」的狀態，之後會繼續往${nextWord}嘗試。`,
          `${rName(r)} prefers ${pName(p)} (ranked ${ord(rank[r][p] + 1)}) over the current tentative pick, ${pName(q)} (ranked ${ord(rank[r][q] + 1)}). So ${rName(r)} switches to ${pName(p)} and turns ${pName(q)} down. ${pName(q)} is unmatched again and will move on to ${nextWord}.`,
          `${rName(r)}は、いま仮の OK を出している${pName(q)}（第 ${rank[r][q] + 1} 位）よりも${pName(p)}（第 ${rank[r][p] + 1} 位）のほうが好きです。そこで${rName(r)}は${pName(p)}に乗り換え、${pName(q)}にはお断りを伝えます。${pName(q)}は「相手がいない」状態に戻り、このあと${nextWord}に進みます。`) });
      } else {
        refused[p].push(r);
        snap({ line: 22, msg: V.L(`${rName(r)}比較喜歡目前的${pName(q)}（排第 ${rank[r][q] + 1}），勝過${pName(p)}（排第 ${rank[r][p] + 1}），所以婉拒了${pName(p)}。${pName(p)}下一次會往${nextWord}嘗試。`,
          `${rName(r)} prefers the current pick, ${pName(q)} (ranked ${ord(rank[r][q] + 1)}), over ${pName(p)} (ranked ${ord(rank[r][p] + 1)}), so ${pName(p)} is turned down. Next time, ${pName(p)} will try ${nextWord}.`,
          `${rName(r)}は${pName(p)}（第 ${rank[r][p] + 1} 位）よりも、いまの${pName(q)}（第 ${rank[r][q] + 1} 位）のほうが好きなので、${pName(p)}にはお断りを伝えます。${pName(p)}はこのあと${nextWord}に進みます。`) });
      }
    }
    const studentLab = STU.map((_, s) => (studentsPropose ? mine[s] : holder[s]));
    const desc = studentLab.map((l, s) => V.L(`${STU[s]}–${LAB[l]}（第 ${inst.sp[s].indexOf(l) + 1} 志願）`,
      `${STU[s]}–${LAB[l]} (${ord(inst.sp[s].indexOf(l) + 1)} choice)`,
      `${STU[s]}–${LAB[l]}（第 ${inst.sp[s].indexOf(l) + 1} 志望）`)).join(V.L('、', ', ', '、'));
    snap({
      line: 23,
      msg: V.L(`每一位都有對象了，一共提出 ${proposals} 次${studentsPropose ? '申請' : '邀請'}。結果是 ${desc}。這個配對是穩定的：找不到任何一位學生和一間實驗室，彼此都更喜歡對方勝過現在的安排。${studentsPropose ? '而且由學生提出時，每位學生拿到的，都是所有穩定配對裡自己能拿到最好的那一間。試試換成「由實驗室提出」，比較看看。' : '和由學生提出的結果比較看看：由實驗室提出時，每間實驗室拿到的是所有穩定配對裡最好的學生，學生這一邊則是最差的。'}`,
        `Everyone has a match now, after ${proposals} ${studentsPropose ? 'applications' : 'invitations'} in all. The result is ${desc}. This matching is stable: there is no student and lab who would both rather be with each other than keep what they have. ${studentsPropose ? 'And when the students apply, each student ends up with the best lab they could get in any stable matching. Try switching to "Labs invite" and compare.' : 'Compare this with the result when the students apply: when the labs invite, each lab gets the best student it could have in any stable matching, while the students get their worst.'}`,
        `全員に相手が決まりました。${studentsPropose ? '申し込み' : '誘い'}は全部で ${proposals} 回でした。結果は${desc}です。このマッチングは安定しています。いまの組み合わせよりもお互いを選びたい、という学生と研究室の組はどこにもありません。${studentsPropose ? 'しかも学生から申し込むと、どの学生も、すべての安定マッチングの中で自分が得られるいちばんよい研究室に入れます。「研究室から誘う」に切り替えて、比べてみてください。' : '学生から申し込んだときの結果と比べてみてください。研究室から誘うと、どの研究室も安定マッチングの中で最もよい学生を得る一方、学生の側は最もよくない結果になります。'}`),
    });
    return F;
  }

  function setupGs(fig) {
    const stage = fig.querySelector('.viz-stage');
    stage.setAttribute('aria-hidden', 'true');
    const top = V.el('div'), mid = V.el('div'), bottom = V.el('div');
    stage.replaceChildren(top, mid, bottom);
    V.legend(fig, [
      ['compare', V.L('正在提出申請（或邀請）', 'Applying (or inviting) now', '申し込み中（または誘っている）')],
      ['good', V.L('暫時答應', 'Tentative yes', '仮の OK')],
      ['bad', V.L('已經被婉拒', 'Turned down', 'お断りされた')],
    ]);
    const drawS = V.matrix(top, {
      rowLabels: STU,
      colLabels: [V.L('第 1 志願', '1st choice', '第 1 志望'), V.L('第 2 志願', '2nd choice', '第 2 志望'), V.L('第 3 志願', '3rd choice', '第 3 志望'), V.L('第 4 志願', '4th choice', '第 4 志望')],
      corner: V.L('學生', 'Student', '学生'),
      caption: V.L('學生的志願序', "Each student's choices, in order", '学生の志望順位'),
    });
    const drawL = V.matrix(mid, {
      rowLabels: LAB.map(labName),
      colLabels: [V.L('第 1 順位', 'Rank 1', '第 1 位'), V.L('第 2 順位', 'Rank 2', '第 2 位'), V.L('第 3 順位', 'Rank 3', '第 3 位'), V.L('第 4 順位', 'Rank 4', '第 4 位')],
      corner: V.L('實驗室', 'Lab', '研究室'),
      caption: V.L('實驗室心中的排序', 'How each lab ranks the students', '研究室がつけている順位'),
    });
    const drawC = V.cells(bottom, { index: true });
    const player = new V.Player(fig, (f) => {
      drawS(f.s);
      drawL(f.l);
      drawC({ ...f.c, indexLabels: STU.map((s) => V.L(`${s}的實驗室`, `${s}'s lab`, `${s}の研究室`)) });
    });
    let inst = GS.basic, studentsFirst = true;
    const run = () => player.load(gsFrames(inst, studentsFirst));
    const select = V.el('select');
    [['s', V.L('由學生提出申請', 'Students apply', '学生から申し込む')], ['l', V.L('由實驗室提出邀請', 'Labs invite', '研究室から誘う')]].forEach(([v, t]) => { const o = V.el('option', null, t); o.value = v; select.append(o); });
    select.addEventListener('change', () => { studentsFirst = select.value === 's'; run(); });
    player.extra.append(
      V.field(V.L('誰來提出', 'Who makes the offers', 'どちらから申し込むか'), select),
      V.button(V.L('回到預設的志願', 'Back to the default preferences', '最初の志望に戻す'), () => { inst = GS.basic; run(); }),
      V.button(V.L('大家的第一志願都一樣', 'Everyone wants the same lab first', '全員の第 1 志望が同じ'), () => { inst = GS.same; run(); }),
      V.button(V.L('換一組隨機志願', 'Random preferences', 'ランダムな志望にする'), () => { inst = randomGs(V.rand); run(); }),
    );
    run();
  }

  /* ------------------------------------------------------------------ */
  /* 4. 匈牙利演算法                                                     */
  /* ------------------------------------------------------------------ */
  const WORKERS = [V.L('甲', 'A', 'A'), V.L('乙', 'B', 'B'), V.L('丙', 'C', 'C'), V.L('丁', 'D', 'D')];
  const ORDERS = [V.L('訂單 1', 'Order 1', '注文 1'), V.L('訂單 2', 'Order 2', '注文 2'), V.L('訂單 3', 'Order 3', '注文 3'), V.L('訂單 4', 'Order 4', '注文 4')];
  const HUNG = [[10, 18, 17, 6], [15, 17, 6, 15], [7, 12, 18, 20], [13, 12, 6, 8]];

  /** 在「是 0 的格子」上做二分匹配，回傳 matchRow[r] = 選到的行（沒有就是 -1）。 */
  function zeroMatching(M) {
    const n = M.length, matchCol = Array(n).fill(-1);
    const tryRow = (r, seen) => {
      for (let c = 0; c < n; c++) {
        if (M[r][c] !== 0 || seen[c]) continue;
        seen[c] = true;
        if (matchCol[c] < 0 || tryRow(matchCol[c], seen)) { matchCol[c] = r; return true; }
      }
      return false;
    };
    for (let r = 0; r < n; r++) tryRow(r, Array(n).fill(false));
    const matchRow = Array(n).fill(-1);
    matchCol.forEach((r, c) => { if (r >= 0) matchRow[r] = c; });
    return { matchRow, matchCol };
  }

  /** 用最少的直線蓋住所有的 0（König 定理的做法）。回傳 rows[r]、cols[c] 是否被蓋住。 */
  function coverZeros(M) {
    const n = M.length, { matchRow, matchCol } = zeroMatching(M);
    const markR = matchRow.map((c) => c < 0), markC = Array(n).fill(false);
    let changed = true;
    while (changed) {
      changed = false;
      for (let r = 0; r < n; r++) {
        if (!markR[r]) continue;
        for (let c = 0; c < n; c++) if (M[r][c] === 0 && !markC[c]) { markC[c] = true; changed = true; }
      }
      for (let c = 0; c < n; c++) if (markC[c] && matchCol[c] >= 0 && !markR[matchCol[c]]) { markR[matchCol[c]] = true; changed = true; }
    }
    const rows = markR.map((m) => !m), cols = markC;
    return { rows, cols, count: rows.filter(Boolean).length + cols.filter(Boolean).length, matchRow };
  }

  // 程式碼行號（min_cost_assignment）：1 def、5 列的最小值、6 列減、8 行的最小值、10 行減、12 蓋線、13 線夠了、14 選出答案、17 找最小、18 調整
  function hungFrames(C) {
    const n = C.length, F = [];
    let M = C.map((row) => row.slice());
    const snap = (o) => F.push({
      line: o.line, msg: o.msg,
      grid: (o.grid || M).map((row) => row.slice()),
      states: o.states || {}, rowStates: o.rowStates || {}, colStates: o.colStates || {},
    });
    const zeroStates = () => {
      const s = {};
      M.forEach((row, r) => row.forEach((v, c) => { if (v === 0) s[`${r},${c}`] = 'found'; }));
      return s;
    };
    snap({ line: 1, msg: V.L('四位外送員（甲、乙、丙、丁）要各送一張訂單，表格是每個人送每張訂單需要的分鐘數。我們想讓四張訂單的總時間最少。',
      'Four couriers (A, B, C, D) will each deliver one order. The table shows how many minutes each courier needs for each order. We want the total time for all four orders to be as small as possible.',
      '4 人の配達員（A、B、C、D）が、注文を 1 件ずつ届けます。表は、各配達員がそれぞれの注文を届けるのにかかる分数です。4 件の合計時間をできるだけ短くしたいと考えます。') });

    // ---- 列 ----
    const rowMin = M.map((row) => Math.min(...row));
    const rs = {};
    M.forEach((row, r) => { rs[`${r},${row.indexOf(rowMin[r])}`] = 'compare'; });
    snap({ line: 5, states: rs, msg: V.L(`先看每一列（每一位外送員）的最小值：${WORKERS.map((w, r) => `${w} ${rowMin[r]}`).join('、')}。`,
      `First, find the smallest number in each row (each courier): ${WORKERS.map((w, r) => `${w} ${rowMin[r]}`).join(', ')}.`,
      `まず、各行（各配達員）の最小値を見ます：${WORKERS.map((w, r) => `${w} ${rowMin[r]}`).join('、')}。`) });
    M = M.map((row, r) => row.map((v) => v - rowMin[r]));
    const ch1 = {};
    M.forEach((row, r) => row.forEach((v, c) => { ch1[`${r},${c}`] = v === 0 ? 'found' : 'changed'; }));
    snap({ line: 6, states: ch1, msg: V.L('每一列都減掉自己的最小值。這不會改變「誰送哪一張最好」：不管甲最後送哪一張，至少都得花這幾分鐘，把這段共同的「底價」扣掉，比較起來還是一樣。現在每一列都至少有一個 0。',
      'Subtract each row\'s minimum from every number in that row. This doesn\'t change who should deliver which order: whichever order A ends up with, A needs at least those minutes anyway, so taking away this shared "base price" leaves every comparison the same. Now every row has at least one 0.',
      '各行から、その行の最小値を引きます。これで「だれがどの注文を届けるのが最善か」は変わりません。A が最終的にどの注文を届けるにしても、少なくともその分数はかかるので、共通の「基本料金」を差し引いても、比べた結果は同じだからです。これで、どの行にも 0 が少なくとも 1 つできました。') });

    // ---- 行 ----
    const colMin = M[0].map((_, c) => Math.min(...M.map((row) => row[c])));
    const cs = {};
    colMin.forEach((m, c) => { if (m > 0) { const r = M.findIndex((row) => row[c] === m); cs[`${r},${c}`] = 'compare'; } });
    const positive = colMin.map((m, c) => [m, c]).filter(([m]) => m > 0);
    snap({ line: 8, states: { ...zeroStates(), ...cs }, msg: positive.length
      ? V.L(`再看每一行（每一張訂單）：${positive.map(([m, c]) => `${ORDERS[c]} 的最小值是 ${m}`).join('、')}，其他行已經有 0 了。`,
        `Next, look at each column (each order): ${positive.map(([m, c]) => `the smallest in ${ORDERS[c]} is ${m}`).join(', ')}, and the other columns already have a 0.`,
        `次に、各列（各注文）を見ます：${positive.map(([m, c]) => `${ORDERS[c]} の最小値は ${m}`).join('、')}。ほかの列にはもう 0 があります。`)
      : V.L('再看每一行（每一張訂單）：每一行都已經有 0 了，不用再減。',
        'Next, look at each column (each order): every column already has a 0, so there is nothing more to subtract.',
        '次に、各列（各注文）を見ます。どの列にもすでに 0 があるので、これ以上引く必要はありません。') });
    if (positive.length) {
      M = M.map((row) => row.map((v, c) => v - colMin[c]));
      const ch2 = {};
      positive.forEach(([, c]) => M.forEach((row, r) => { ch2[`${r},${c}`] = row[c] === 0 ? 'found' : 'changed'; }));
      snap({ line: 10, states: { ...zeroStates(), ...ch2 }, msg: V.L('有最小值不是 0 的行，就整行減掉它，理由和列一樣。現在每一列、每一行都至少有一個 0。',
        "If a column's minimum isn't 0, subtract it from the whole column, for the same reason as with the rows. Now every row and every column has at least one 0.",
        '最小値が 0 でない列は、列全体からその値を引きます。理由は行のときと同じです。これで、どの行にもどの列にも 0 が少なくとも 1 つあります。') });
    }

    // ---- 蓋線與調整 ----
    for (let round = 1; round <= 12; round++) {
      const cv = coverZeros(M);
      const st = zeroStates();
      M.forEach((row, r) => row.forEach((v, c) => {
        if (cv.rows[r] || cv.cols[c]) st[`${r},${c}`] = v === 0 ? 'found dim' : 'dim';
      }));
      const rowStates = {}, colStates = {};
      cv.rows.forEach((b, r) => { if (b) rowStates[r] = 'current'; });
      cv.cols.forEach((b, c) => { if (b) colStates[c] = 'current'; });
      const lines = [...WORKERS.filter((_, r) => cv.rows[r]).map((w) => V.L(`${w}那一列`, `row ${w}`, `${w} の行`)), ...ORDERS.filter((_, c) => cv.cols[c]).map((o) => V.L(`${o} 那一行`, `the ${o} column`, `${o} の列`))];
      if (cv.count >= n) {
        snap({ line: 13, states: st, rowStates, colStates, msg: V.L(`要蓋住所有的 0，最少需要 ${cv.count} 條直線（${lines.join('、')}）。線的數量等於 ${n}，代表可以在 0 的位置上，選出 ${n} 個彼此不同列、不同行的格子了。`,
          `Covering every 0 takes at least ${cv.count} lines (${lines.join(', ')}). That equals ${n}, which means we can now pick ${n} zero cells with no two in the same row or column.`,
          `すべての 0 を覆うには、最少で ${cv.count} 本の直線が必要です（${lines.join('、')}）。線の数が ${n} と等しいので、0 のマスの中から、行も列も互いに違う ${n} 個を選べるということです。`) });
        // ---- 選出答案 ----
        const pick = {};
        cv.matchRow.forEach((c, r) => { pick[`${r},${c}`] = 'path'; });
        snap({ line: 14, states: { ...zeroStates(), ...pick }, msg: V.L(`在 0 的位置上選出 ${n} 個不同列、不同行的格子：${cv.matchRow.map((c, r) => `${WORKERS[r]}送${ORDERS[c]}`).join('、')}。`,
          `Pick ${n} zero cells in different rows and columns: ${cv.matchRow.map((c, r) => `${WORKERS[r]} takes ${ORDERS[c]}`).join(', ')}.`,
          `0 のマスから、行も列も違う ${n} 個を選びます：${cv.matchRow.map((c, r) => `${WORKERS[r]} が ${ORDERS[c]}`).join('、')}。`) });
        const total = cv.matchRow.reduce((a, c, r) => a + C[r][c], 0);
        snap({ line: 14, grid: C, states: pick, msg: V.L(`回到原本的表格：${cv.matchRow.map((c, r) => `${WORKERS[r]}送${ORDERS[c]}（${C[r][c]} 分鐘）`).join('、')}，總共 ${total} 分鐘，這就是最少的總時間。我們一路上只做「整列或整行加減同一個數」，從來沒有改變哪一種分配最好，而最後選到的格子在調整後的表格裡都是 0，不可能更便宜了。`,
          `Back to the original table: ${cv.matchRow.map((c, r) => `${WORKERS[r]} takes ${ORDERS[c]} (${C[r][c]} min)`).join(', ')}, ${total} minutes in total. That's the smallest possible total time. All along, we only added or subtracted the same number across a whole row or column, which never changes which assignment is best, and every cell we picked is 0 in the adjusted table, so nothing can be cheaper.`,
          `元の表に戻ると：${cv.matchRow.map((c, r) => `${WORKERS[r]} が ${ORDERS[c]}（${C[r][c]} 分）`).join('、')}で、合計 ${total} 分。これが最も短い合計時間です。ここまで「行全体または列全体に同じ数を足し引きする」ことしかしていないので、どの割り当てが最善かは一度も変わっていません。そして選んだマスは、調整後の表ではすべて 0 なので、これより安くはなりません。`) });
        return F;
      }
      snap({ line: 12, states: st, rowStates, colStates, msg: V.L(`要蓋住所有的 0，最少需要 ${cv.count} 條直線（${lines.join('、')}）。${cv.count} 條少於 ${n} 條，代表還選不出 ${n} 個彼此不同列、不同行的 0，需要再調整。`,
        `Covering every 0 takes at least ${cv.count} line${cv.count === 1 ? '' : 's'} (${lines.join(', ')}). ${cv.count} is fewer than ${n}, so we can't yet pick ${n} zeros with no two in the same row or column. We need to adjust.`,
        `すべての 0 を覆うには、最少で ${cv.count} 本の直線が必要です（${lines.join('、')}）。${cv.count} 本は ${n} 本より少ないので、行も列も互いに違う 0 を ${n} 個選ぶことは、まだできません。もう少し調整が必要です。`) });
      let m = Infinity;
      M.forEach((row, r) => row.forEach((v, c) => { if (!cv.rows[r] && !cv.cols[c]) m = Math.min(m, v); }));
      const st2 = { ...st };
      M.forEach((row, r) => row.forEach((v, c) => { if (!cv.rows[r] && !cv.cols[c] && v === m) st2[`${r},${c}`] = 'compare'; }));
      snap({ line: 17, states: st2, rowStates, colStates, msg: V.L(`沒有被線蓋住的格子裡，最小的數是 ${m}。`,
        `Among the cells no line covers, the smallest number is ${m}.`,
        `線で覆われていないマスの中で、いちばん小さい数は ${m} です。`) });
      const ch = {};
      const twice = [];
      M = M.map((row, r) => row.map((v, c) => {
        if (!cv.rows[r] && !cv.cols[c]) { ch[`${r},${c}`] = v - m === 0 ? 'found' : 'changed'; return v - m; }
        if (cv.rows[r] && cv.cols[c]) { ch[`${r},${c}`] = 'changed'; twice.push(V.L(`${WORKERS[r]}的${ORDERS[c]}`, `${WORKERS[r]}'s ${ORDERS[c]}`, `${WORKERS[r]} の${ORDERS[c]}`)); return v + m; }
        return v;
      }));
      snap({
        line: 18, states: { ...zeroStates(), ...ch },
        msg: V.L(`沒有被蓋住的格子都減 ${m}${twice.length ? `，被兩條線同時蓋住的格子（${twice.join('、')}）都加 ${m}` : ''}。這其實等於「沒被蓋住的每一列減 ${m}、被蓋住的每一行加 ${m}」，仍然只是整列整行的加減，不會改變最好的分配，卻能在沒被蓋住的地方生出新的 0。`,
          `Subtract ${m} from every uncovered cell${twice.length ? `, and add ${m} to every cell covered by two lines (${twice.join(', ')})` : ''}. This is really the same as "subtract ${m} from each uncovered row and add ${m} to each covered column." It's still just whole-row and whole-column arithmetic, so the best assignment doesn't change, yet new 0s appear in the uncovered area.`,
          `覆われていないマスからはすべて ${m} を引き${twice.length ? `、2 本の線で同時に覆われているマス（${twice.join('、')}）にはすべて ${m} を足し` : ''}ます。これは「覆われていない各行から ${m} を引き、覆われている各列に ${m} を足す」のと同じことです。行全体・列全体の足し引きにすぎないので最善の割り当ては変わりませんが、覆われていなかったところに新しい 0 が生まれます。`),
      });
    }
    return F;
  }

  function setupHung(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { rowLabels: WORKERS.map((w) => V.L(`外送員${w}`, `Courier ${w}`, `配達員 ${w}`)), colLabels: ORDERS, corner: V.L('分鐘', 'Minutes', '分') }), [
      ['compare', V.L('正在看的最小值', 'Minimum being looked at', '注目している最小値')],
      ['changed', V.L('剛剛被改變的數字', 'Just changed', 'いま変わった数')],
      ['found', V.L('0（可以選的位置）', '0 (a cell you can pick)', '0（選べるマス）')],
      ['dim', V.L('被直線蓋住', 'Covered by a line', '直線で覆われている')],
      ['path', V.L('選出來的分配', 'Chosen assignment', '選んだ割り当て')],
    ]);
    const run = (C) => player.load(hungFrames(C));
    player.extra.append(
      V.button(V.L('回到預設的表格', 'Back to the default table', '最初の表に戻す'), () => run(HUNG)),
      V.button(V.L('換一組隨機的分鐘數', 'Random minutes', 'ランダムな分数にする'), () => run(WORKERS.map(() => ORDERS.map(() => V.rand(3, 20))))),
    );
    run(HUNG);
  }

  /* ------------------------------------------------------------------ */
  /* 離線檢查                                                             */
  /* ------------------------------------------------------------------ */
  /** 暴力：枚舉所有配對方式，回傳最大匹配的大小。 */
  function bruteMatching(adj) {
    let best = 0;
    const used = RN.map(() => false);
    const go = (u, k) => {
      if (u === adj.length) { best = Math.max(best, k); return; }
      go(u + 1, k);
      adj[u].forEach((v) => { if (!used[v]) { used[v] = true; go(u + 1, k + 1); used[v] = false; } });
    };
    go(0, 0);
    return best;
  }
  const finalSize = (F) => {
    const last = F[F.length - 1];
    return Object.values(last.edge).filter((c) => c === 'tree').length;
  };

  function bipSelftest(framesOf) {
    return () => {
      const insts = [BIP.basic, BIP.short, BIP.chain];
      for (let k = 1; k <= 30; k++) insts.push(randomBip(seeded(k * 31337)));
      return insts.map((inst) => {
        const F = framesOf(inst);
        if (finalSize(F) !== bruteMatching(inst.adj)) throw new Error(V.L(`${inst.title} 的配對數不是最大的`, `${inst.title}: the matching is not maximum`, `${inst.title}：マッチングが最大になっていません`));
        return F;
      });
    };
  }

  function gsSelftest() {
    const out = [];
    const insts = [GS.basic, GS.same];
    for (let k = 1; k <= 10; k++) insts.push(randomGs(seeded(k * 7777)));
    insts.forEach((inst) => { out.push(gsFrames(inst, true)); out.push(gsFrames(inst, false)); });
    const last = out[0][out[0].length - 1];
    if (last.c.cells.join('') !== V.L('丁乙甲丙', 'ZXWY', 'ZXWY')) {
      throw new Error(V.L('預設志願由學生提出時，結果應該是 丁乙甲丙', 'With the default preferences and students applying, the result should be ZXWY', '最初の志望で学生から申し込むと、結果は ZXWY になるはずです'));
    }
    return out;
  }

  function hungSelftest() {
    const out = [hungFrames(HUNG)];
    const rand = seeded(2026);
    const perms = [];
    const permute = (a, k) => { if (k === a.length) { perms.push(a.slice()); return; } for (let i = k; i < a.length; i++) { [a[k], a[i]] = [a[i], a[k]]; permute(a, k + 1); [a[k], a[i]] = [a[i], a[k]]; } };
    permute([0, 1, 2, 3], 0);
    for (let k = 0; k < 40; k++) {
      const C = WORKERS.map(() => ORDERS.map(() => rand(3, 20)));
      const F = hungFrames(C);
      const best = Math.min(...perms.map((p) => p.reduce((a, c, r) => a + C[r][c], 0)));
      if (!F[F.length - 1].msg.includes(V.L(`總共 ${best} 分鐘`, `, ${best} minutes in total`, `合計 ${best} 分。`))) {
        throw new Error(V.L('匈牙利演算法的答案不是最小值', 'The Hungarian algorithm did not find the minimum', 'ハンガリー法の答えが最小値になっていません'));
      }
      out.push(F);
    }
    return out;
  }

  V.register('ch25-augmenting', (fig) => setupBipPlayer(fig, augFrames, AUG_LEGEND), bipSelftest(augFrames));
  V.register('ch25-hopcroft-karp', (fig) => setupBipPlayer(fig, hkFrames, HK_LEGEND), bipSelftest(hkFrames));
  V.register('ch25-gale-shapley', setupGs, gsSelftest);
  V.register('ch25-hungarian', setupHung, hungSelftest);
})();
