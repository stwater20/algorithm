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
    if (x === Infinity) return V.L('一直租下去', "Keep renting forever", 'ずっと借り続ける');
    if (x === 1) return V.L('第一天就買車', "Buy on day one", '初日に買う');
    if (x === BE) return V.L(`先租，第 ${BE} 天才買（打平策略）`, `Rent first, buy on day ${BE} (break-even)`, `まず借りて、${BE} 日目に買う（損益分岐戦略）`);
    return V.L(`先租，第 ${x} 天買車`, `Rent first, buy on day ${x}`, `まず借りて、${x} 日目に買う`);
  };
  const optCost = (t) => Math.min(RENT * t, BUY);
  const optHow = (t) => (RENT * t < BUY ? V.L('從頭租到尾', "rent every single day", '最後までずっと借りること')
    : RENT * t === BUY ? V.L('從頭租到尾或第一天就買（兩者剛好一樣）', "rent every day or buy on day one (both cost exactly the same)", '最後まで借りるか、初日に買うこと（どちらもちょうど同じ金額）')
    : V.L('第一天就買車', "buy on day one", '初日に買うこと'));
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
      msg: V.L(`你的策略是「${planName(x)}」。租一天 YouBike 要 ${RENT} 元，買一台二手腳踏車要 ${BUY} 元，可是你不知道自己會騎幾天：每天早上醒來，才知道今天還要不要騎。藍線是你實際的累積花費，綠線是「如果今天就是最後一天」事後看來最省的花費。`,
        `Your strategy: "${planName(x)}." A shared bike costs $${RENT} a day to rent, and a used bike costs $${BUY} to buy, but you don't know how many days you'll ride: only when you wake up each morning do you find out whether you're riding today. The blue line is what you have actually spent so far; the green line is the least you could have spent, looking back, if today were the last day.`,
        `あなたの戦略は「${planName(x)}」です。シェアサイクルは 1 日 ${RENT} ドルで借りられ、中古の自転車は ${BUY} ドルで買えます。でも、何日乗ることになるかは分かりません。毎朝目が覚めて、はじめて今日も乗るかどうかが分かります。青い線はあなたが実際に払った累計、緑の線は「今日が最後の日だったら」後から見て一番安く済んだ金額です。`),
    });
    for (let t = 1; t <= days; t++) {
      let line, msg;
      if (bought) {
        line = 5;
        msg = V.L(`第 ${t} 天：你已經有自己的車了，今天騎車不用再花錢，累積花費維持 ${spent} 元。`,
          `Day ${t}: you already have your own bike, so riding today is free. Your total stays at $${spent}.`,
          `${t} 日目：もう自分の自転車があるので、今日はお金がかかりません。累計は ${spent} ドルのままです。`);
      } else if (t === x) {
        spent += BUY;
        bought = t;
        line = 7;
        msg = V.L(`第 ${t} 天：到了預定買車的日子，花 ${BUY} 元買下一台二手腳踏車。到今天為止一共花了 ${spent} 元${t > 1 ? `（前面 ${t - 1} 天的租金 ${RENT * (t - 1)} 元，加上車子 ${BUY} 元）` : ''}。`,
          `Day ${t}: this is the day you planned to buy, so you pay $${BUY} for a used bike. You have spent $${spent} in total so far${t > 1 ? ` ($${RENT * (t - 1)} of rent for ${t - 1 === 1 ? 'the first day' : `the first ${t - 1} days`}, plus $${BUY} for the bike)` : ''}.`,
          `${t} 日目：予定していた買う日になったので、${BUY} ドルで中古の自転車を買います。今日までの合計は ${spent} ドルです${t > 1 ? `（最初の ${t - 1} 日間のレンタル代 ${RENT * (t - 1)} ドルと、自転車の ${BUY} ドル）` : ''}。`);
      } else {
        spent += RENT;
        line = 10;
        msg = V.L(`第 ${t} 天：還沒買車，${x === Infinity ? '而且你打算一直租' : `也還沒到預定的第 ${x} 天`}，所以租一台 YouBike，花 ${RENT} 元。到今天為止一共花了 ${spent} 元。`,
          `Day ${t}: you haven't bought a bike yet${x === Infinity ? ', and you plan to keep renting' : `, and your buy day (day ${x}) hasn't come`}, so you rent a shared bike for $${RENT}. You have spent $${spent} in total so far.`,
          `${t} 日目：まだ自転車を買っていません。${x === Infinity ? 'ずっと借り続けるつもりなので' : `予定の ${x} 日目にもなっていないので`}、シェアサイクルを ${RENT} ドルで借ります。今日までの合計は ${spent} ドルです。`);
      }
      online.push(spent);
      opt.push(optCost(t));
      const o = optCost(t);
      msg += V.L(`如果騎到今天就結束，事後最省的做法是${optHow(t)}，要 ${o} 元，目前的比值是 ${spent} ÷ ${o} ≈ ${ratioText(spent, o)}。`,
        ` If today turns out to be the last day, the cheapest choice in hindsight is to ${optHow(t)}, which costs $${o}, so the ratio right now is ${spent} ÷ ${o} ≈ ${ratioText(spent, o)}.`,
        `今日で最後になるとしたら、後から見て一番安いのは${optHow(t)}で、${o} ドルです。今の比は ${spent} ÷ ${o} ≈ ${ratioText(spent, o)} です。`);
      snap({ t, line, msg });
    }
    const o = optCost(days);
    const r = spent / o;
    let tail;
    if (x === BE) tail = V.L(`打平策略不管未來多長，比值都不會超過 2 − 1/${BE} = ${(2 - 1 / BE).toFixed(2)}，這就是它「2-競爭」的意思。`,
      `However long the future turns out to be, the break-even strategy's ratio never goes above 2 − 1/${BE} = ${(2 - 1 / BE).toFixed(2)}. That is exactly what "2-competitive" means.`,
      `損益分岐戦略は、未来がどれだけ長くても、比が 2 − 1/${BE} = ${(2 - 1 / BE).toFixed(2)} を超えません。これが「2-競合的」という意味です。`);
    else if (x === Infinity && days > BE) tail = V.L('一直租的策略，未來越長就越吃虧：騎得夠久，比值要多大就有多大，它沒有任何固定的競爭比。',
      "Renting forever gets worse the longer the future runs: ride long enough and the ratio grows as large as you like, so this strategy has no fixed competitive ratio at all.",
      'ずっと借りる戦略は、未来が長いほど損をします。十分長く乗れば比はいくらでも大きくなるので、決まった競合比がまったくありません。');
    else if (r > 2) tail = V.L('比值超過了 2，比打平策略的保證還要糟。對手只要挑對結束的日子，就能讓這個策略很難看。',
      "The ratio went above 2, which is worse than what the break-even strategy guarantees. An adversary only has to pick the right day to stop to make this strategy look bad.",
      '比が 2 を超えました。損益分岐戦略の保証よりも悪い結果です。敵対者は終わる日をうまく選ぶだけで、この戦略を苦しめることができます。');
    else if (r <= 1.0001) tail = V.L('這一次運氣很好，剛好和事後最佳一樣省。不過競爭比看的是「最壞的未來」，試試看「對這個策略最壞的未來」吧。',
      "You got lucky this time and spent exactly as little as the best plan in hindsight. But the competitive ratio is about the worst possible future, so try \"Worst future for this strategy\".",
      '今回は運がよく、後から見た最善とちょうど同じ金額で済みました。でも競合比が見るのは「最悪の未来」です。「この戦略に最悪の未来」を試してみてください。');
    else tail = V.L('試試看「對這個策略最壞的未來」，看看對手會怎麼刁難它。',
      "Try \"Worst future for this strategy\" to see how an adversary would make life hard for it.",
      '「この戦略に最悪の未来」を押して、敵対者がどう意地悪をするか見てみましょう。');
    snap({
      t: days,
      end: true,
      line: 11,
      msg: V.L(`第 ${days + 1} 天早上，你決定不騎了（這件事要到今天早上才知道）。策略「${planName(x)}」一共花了 ${spent} 元；如果一開始就知道只會騎 ${days} 天，最省的做法是${optHow(days)}，只要 ${o} 元。比值是 ${spent} ÷ ${o} ≈ ${ratioText(spent, o)}。${tail}`,
        `On the morning of day ${days + 1}, you decide you're done riding (and you only found that out this morning). The strategy "${planName(x)}" cost $${spent} in total. If you had known from the start that you would ride exactly ${days} day${days === 1 ? '' : 's'}, the cheapest plan would have been to ${optHow(days)}, for just $${o}. The ratio is ${spent} ÷ ${o} ≈ ${ratioText(spent, o)}. ${tail}`,
        `${days + 1} 日目の朝、もう乗らないことにしました（それは今朝になって初めて分かります）。戦略「${planName(x)}」の合計は ${spent} ドルです。もし最初から ${days} 日だけ乗ると分かっていたら、一番安いのは${optHow(days)}で、${o} ドルで済みました。比は ${spent} ÷ ${o} ≈ ${ratioText(spent, o)} です。${tail}`),
    });
    return F;
  }

  const TXT = 'fill: var(--muted, #6b6b73); font-size: 12px;';
  function rentBuyRenderer(stage) {
    stage.classList.add('graph');
    const W = 560, H = 300, L = 54, R = 20, T = 44, B = 40;
    const svg = V.svg('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': V.L('每天累積花費的折線圖：藍線是線上策略，綠線是事後最佳',
      "Line chart of the running total each day: blue is the online strategy, green is the best in hindsight",
      '毎日の累計支出の折れ線グラフ：青い線がオンライン戦略、緑の線が後から見た最善です') });
    stage.replaceChildren(svg);
    const text = (x, y, s, style) => { const e = V.svg('text', { x, y, style: TXT + (style || '') }, svg); e.textContent = s; return e; };
    return (f) => {
      svg.replaceChildren();
      const sx = (t) => L + ((W - L - R) * t) / f.D;
      const sy = (v) => H - B - ((H - B - T) * v) / f.ymax;
      // 還看不到的未來
      if (!f.end && f.t < f.D) {
        V.svg('rect', { x: sx(f.t), y: T, width: sx(f.D) - sx(f.t), height: H - B - T, style: 'fill: var(--line, #e6e8ef); opacity: 0.55' }, svg);
        text((sx(f.t) + sx(f.D)) / 2, T + 16, V.L('還看不到的未來', "The future you can't see yet", 'まだ見えない未来'), 'text-anchor: middle;');
      }
      for (let v = 0; v <= f.ymax; v += f.ystep) {
        V.svg('line', { x1: L, x2: W - R, y1: sy(v), y2: sy(v), style: 'stroke: var(--line, #e6e8ef); stroke-width: 1' }, svg);
        text(L - 8, sy(v) + 4, String(v), 'text-anchor: end;');
      }
      const tickStep = f.D <= 14 ? 1 : f.D <= 28 ? 2 : 5;
      for (let t = 0; t <= f.D; t += tickStep) text(sx(t), H - B + 18, String(t), 'text-anchor: middle;');
      text(W - R, H - 6, V.L('第幾天', "Day", '何日目'), 'text-anchor: end;');
      text(L - 8, T - 14, V.L('累積花費（元）', "Total spent ($)", '累計の支出（ドル）'), 'text-anchor: start;');
      V.svg('line', { x1: L, x2: W - R, y1: sy(0), y2: sy(0), style: 'stroke: var(--muted, #6b6b73); stroke-width: 1.2' }, svg);
      // 買車價的參考線
      V.svg('line', { x1: L, x2: W - R, y1: sy(BUY), y2: sy(BUY), style: 'stroke: var(--c-sorted, #30c35a); stroke-width: 1; stroke-dasharray: 3 4; opacity: 0.8' }, svg);
      text(W - R, sy(BUY) - 6, V.L(`買一台車 ${BUY} 元`, `Buy a bike: $${BUY}`, `自転車を買う：${BUY} ドル`), 'text-anchor: end;');
      if (f.bought) {
        V.svg('line', { x1: sx(f.bought), x2: sx(f.bought), y1: T, y2: H - B, style: 'stroke: var(--c-pivot, #b05de0); stroke-width: 2; stroke-dasharray: 5 4' }, svg);
        text(sx(f.bought) + 5, T + 34, V.L(`第 ${f.bought} 天買車`, `Bought on day ${f.bought}`, `${f.bought} 日目に購入`), 'fill: var(--c-pivot, #b05de0); font-weight: 600;');
      }
      const pts = (arr) => arr.map((v, t) => `${sx(t)},${sy(v)}`).join(' ');
      V.svg('polyline', { points: pts(f.opt), style: 'fill: none; stroke: var(--c-sorted, #30c35a); stroke-width: 3; stroke-linejoin: round' }, svg);
      V.svg('polyline', { points: pts(f.online), style: 'fill: none; stroke: var(--c-key, #0a84ff); stroke-width: 3; stroke-linejoin: round' }, svg);
      const t = f.online.length - 1;
      if (t > 0) {
        V.svg('circle', { cx: sx(t), cy: sy(f.opt[t]), r: 4.5, style: 'fill: var(--c-sorted, #30c35a)' }, svg);
        V.svg('circle', { cx: sx(t), cy: sy(f.online[t]), r: 4.5, style: 'fill: var(--c-key, #0a84ff)' }, svg);
        text(L, 16, V.L(`第 ${t} 天　你：${f.online[t]} 元　事後最佳：${f.opt[t]} 元　比值 ≈ ${ratioText(f.online[t], f.opt[t])}`,
          `Day ${t} · You: $${f.online[t]} · Best in hindsight: $${f.opt[t]} · Ratio ≈ ${ratioText(f.online[t], f.opt[t])}`,
          `${t} 日目　あなた：${f.online[t]} ドル　後から見た最善：${f.opt[t]} ドル　比 ≈ ${ratioText(f.online[t], f.opt[t])}`), 'fill: var(--ink, #1d1d1f); font-size: 13px; font-weight: 600;');
      } else {
        text(L, 16, V.L(`策略：${planName(f.x)}`, `Strategy: ${planName(f.x)}`, `戦略：${planName(f.x)}`), 'fill: var(--ink, #1d1d1f); font-size: 13px; font-weight: 600;');
      }
    };
  }

  function setupRentBuy(fig) {
    const player = V.mount(fig, rentBuyRenderer, [
      ['key', V.L('你的線上策略：累積花費', "Your online strategy: total spent", 'あなたのオンライン戦略：累計の支出')],
      ['sorted', V.L('事後最佳：如果今天就是最後一天', "Best in hindsight: if today were the last day", '後から見た最善：今日が最後の日なら')],
      ['pivot', V.L('買車的那一天', "The day you buy", '自転車を買った日')],
    ]);
    const plan = V.el('select');
    [
      ['be', V.L(`打平策略：先租，第 ${BE} 天買`, `Break-even: rent, then buy on day ${BE}`, `損益分岐戦略：借りて、${BE} 日目に買う`)],
      ['rent', V.L('一直租下去', "Keep renting forever", 'ずっと借り続ける')],
      ['buy', V.L('第一天就買', "Buy on day one", '初日に買う')],
      ['custom', V.L('自己決定第幾天買', "Choose your own buy day", '買う日を自分で決める')],
    ].forEach(([v, label]) => {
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
      V.field(V.L('策略', "Strategy", '戦略'), plan),
      V.field(V.L('自訂買車日', "Your buy day", '自分で決めた購入日'), custom),
      V.field(V.L('實際會騎幾天', "Days you actually ride", '実際に乗る日数'), days),
      V.button(V.L('隨機的未來', "Random future", 'ランダムな未来'), () => { days.value = String(V.rand(1, 30)); run(); }),
      V.button(V.L('對這個策略最壞的未來', "Worst future for this strategy", 'この戦略に最悪の未来'), () => { days.value = String(worstDays(getX())); run(); }),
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
      msg: V.L(`兩條串列一開始都是 ${items.join('、')}。每次有人要找一個東西，就從最前面一格一格往後找，找到第 i 個位置要花 i 的力氣。上面一列用 Move-to-Front（找到就搬到最前面），下面一列用 Transpose（找到就和前一個交換）。`,
        `Both lists start out as ${items.join(', ')}. Each time someone asks for an item, you scan from the front one cell at a time, and finding it in position i costs i. The top row uses Move-to-Front (once found, move it to the front); the bottom row uses Transpose (once found, swap it with the item just before it).`,
        `2 つのリストは、どちらも最初は ${items.join('、')} です。何かを探すたびに先頭から 1 つずつ見ていき、i 番目で見つかったらコストは i です。上の段は Move-to-Front（見つけたら先頭へ移す）、下の段は Transpose（見つけたら 1 つ前と入れ替える）を使います。`),
    });
    reqs.forEach((x, t) => {
      const i = a.indexOf(x), j = b.indexOf(x);
      ca += i + 1;
      cb += j + 1;
      snap(scan(i), scan(j), {
        line: 3,
        msg: V.L(`第 ${t + 1} 個請求要找「${x}」。上面的串列從頭找，在第 ${i + 1} 個位置找到，花 ${i + 1}；下面的串列在第 ${j + 1} 個位置找到，花 ${j + 1}。`,
          `Request ${t + 1} asks for "${x}". The top list scans from the front and finds it in position ${i + 1}, costing ${i + 1}; the bottom list finds it in position ${j + 1}, costing ${j + 1}.`,
          `${t + 1} 番目のリクエストは「${x}」です。上のリストは先頭から探して ${i + 1} 番目で見つけ、コストは ${i + 1}。下のリストは ${j + 1} 番目で見つけ、コストは ${j + 1} です。`),
      });
      const total = V.L(`累計花費：Move-to-Front ${ca}、Transpose ${cb}。`,
        `Running total: Move-to-Front ${ca}, Transpose ${cb}.`,
        `累計コスト：Move-to-Front ${ca}、Transpose ${cb}。`);
      if (i === 0 && j === 0) {
        snap({ 0: 'found' }, { 0: 'found' }, { line: 6, msg: V.L(`兩條串列的「${x}」都已經在最前面，不用移動，這次只花 1。${total}`,
          `"${x}" is already at the front of both lists, so nothing moves and this access costs just 1. ${total}`,
          `どちらのリストでも「${x}」はすでに先頭にあるので、動かす必要はなく、コストは 1 だけです。${total}`) });
        return;
      }
      if (i === 0) {
        snap({ 0: 'found' }, { [j]: 'found' }, { line: 6, msg: V.L(`上面（Move-to-Front）的「${x}」本來就在最前面，不用搬。`,
          `In the top list (Move-to-Front), "${x}" was already at the front, so it stays put.`,
          `上（Move-to-Front）の「${x}」はもともと先頭にあるので、移しません。`) });
      } else {
        a.splice(i, 1);
        a.unshift(x);
        snap({ 0: 'swap' }, { [j]: 'found' }, { line: 8, msg: V.L(`上面（Move-to-Front）把「${x}」搬到最前面，原本在它前面的 ${i} 個東西各往後退一格。`,
          `The top list (Move-to-Front) moves "${x}" to the front, and ${i === 1 ? 'the one item that was ahead of it shifts' : `the ${i} items that were ahead of it each shift`} back one place.`,
          `上（Move-to-Front）は「${x}」を先頭へ移します。その前にあった ${i} 個は、それぞれ 1 つずつ後ろへずれます。`) });
      }
      if (j === 0) {
        snap({ 0: 'found' }, { 0: 'found' }, { line: 6, msg: V.L(`下面（Transpose）的「${x}」已經在最前面，不用換。${total}`,
          `In the bottom list (Transpose), "${x}" is already at the front, so there is nothing to swap. ${total}`,
          `下（Transpose）の「${x}」はすでに先頭にあるので、入れ替えません。${total}`) });
      } else {
        const tmp = b[j - 1]; b[j - 1] = b[j]; b[j] = tmp;
        snap({ 0: 'found' }, { [j - 1]: 'swap' }, { line: 10, msg: V.L(`下面（Transpose）把「${x}」和前一個「${b[j]}」交換，只往前走一格。${total}`,
          `The bottom list (Transpose) swaps "${x}" with the item before it, "${b[j]}", so it moves up just one place. ${total}`,
          `下（Transpose）は「${x}」を 1 つ前の「${b[j]}」と入れ替え、1 つだけ前に進めます。${total}`) });
      }
    });
    let tail;
    if (cb > ca) tail = V.L('在這組請求裡，把剛找到的東西直接搬到最前面比較划算：最近用過的東西，很可能馬上又要用。',
      "For these requests, moving each item straight to the front paid off: something you just used is likely to be needed again soon.",
      'このリクエスト列では、見つけたものをすぐ先頭へ移すほうが得でした。最近使ったものは、またすぐ使われることが多いからです。');
    else if (cb < ca) tail = V.L('這一次 Transpose 比較省。沒有哪個線上策略每次都贏，重點是它在最壞的情況下會不會輸得太多。',
      "This time Transpose came out cheaper. No online strategy wins every time; what matters is whether it can lose by too much in the worst case.",
      '今回は Transpose のほうが安く済みました。毎回勝てるオンライン戦略はありません。大事なのは、最悪の場合に負けすぎないかどうかです。');
    else tail = V.L('兩種做法這一次剛好打平。', "This time the two methods came out exactly even.", '今回は 2 つのやり方がちょうど引き分けでした。');
    snap({}, {}, {
      line: 0,
      msg: V.L(`全部 ${reqs.length} 次存取結束：Move-to-Front 一共花了 ${ca}，Transpose 花了 ${cb}（如果完全不調整順序，每次最多要花 ${n}）。${tail}`,
        `${reqs.length === 1 ? 'The only access is done' : `All ${reqs.length} accesses are done`}: Move-to-Front spent ${ca} in total and Transpose spent ${cb} (if you never rearranged the list, each access could cost up to ${n}). ${tail}`,
        `${reqs.length} 回のアクセスがすべて終わりました。Move-to-Front の合計は ${ca}、Transpose は ${cb} です（並べ替えをまったくしなければ、1 回あたり最大 ${n} かかります）。${tail}`),
    });
    return F;
  }

  function setupMtf(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, {
      rowLabels: ['Move-to-Front', 'Transpose'],
      colLabels: ITEMS.map((_, k) => V.L(`第 ${k + 1} 位`, `#${k + 1}`, `${k + 1} 番目`)),
      corner: V.L('串列', "List", 'リスト'),
    }), [
      ['compare', V.L('找的時候經過的位置', "Positions passed while searching", '探す途中で通った位置')],
      ['found', V.L('找到了', "Found", '見つかった')],
      ['swap', V.L('剛剛移動到的位置', "Where an item just moved", 'いま移動した位置')],
    ]);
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
      V.field(V.L('請求（A～F）', "Requests (A–F)", 'リクエスト（A〜F）'), input),
      V.button(V.L('隨機請求', "Random requests", 'ランダムなリクエスト'), () => set(Array.from({ length: limit() }, () => ITEMS[V.rand(0, ITEMS.length - 1)]))),
      V.button(V.L('常常找同一個', "Ask for the same one often", '同じものをよく探す'), () => set(Array.from({ length: limit() }, (_, k) => (k % 3 === 2 ? ITEMS[V.rand(0, 4)] : 'F')))),
      V.button(V.L('對 Transpose 最不利', "Worst case for Transpose", 'Transpose に最も不利'), () => set(Array.from({ length: limit() }, (_, k) => (k % 2 ? 'E' : 'F')))),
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
    POLICIES.forEach((p) => { for (let s = 0; s < k; s++) rowLabels.push(V.L(`${p} 第 ${s + 1} 格`, `${p} slot ${s + 1}`, `${p} の ${s + 1} 枠目`)); });
    const snap = (o) => F.push({ grid: grid.map((r) => r.slice()), states: { ...states }, rowLabels, colLabels: reqs.slice(), ...o });
    const counts = () => V.L(`LRU ${S[0].misses} 次、FIFO ${S[1].misses} 次、OPT ${S[2].misses} 次`,
      `LRU ${S[0].misses}, FIFO ${S[1].misses}, OPT ${S[2].misses}`,
      `LRU ${S[0].misses} 回、FIFO ${S[1].misses} 回、OPT ${S[2].misses} 回`);

    snap({
      line: 2,
      msg: V.L(`快取一次只放得下 ${k} 頁。最上面一排是請求的順序，下面三組格子分別是 LRU、FIFO、OPT 三種策略在每個請求之後的快取內容。綠色代表命中（要的那一頁已經在快取裡），紅色代表沒命中（得從慢的地方搬進來）。`,
        `The cache holds only ${k} pages at a time. The top row is the order of the requests, and the three groups of cells below show what the LRU, FIFO, and OPT caches hold after each request. Green means a hit (the page you need is already in the cache); red means a miss (it has to be brought in from slower storage).`,
        `キャッシュには一度に ${k} ページしか入りません。一番上の行はリクエストの順番で、その下の 3 組のマスは、LRU、FIFO、OPT の 3 つの戦略で各リクエストのあとにキャッシュに入っているページです。緑はヒット（必要なページがすでにキャッシュにある）、赤はミス（遅い場所から運び込む必要がある）を表します。`),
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
          notes.push(V.L(`${name} 命中`, `${name} hits`, `${name} はヒット`));
        } else {
          st.misses++;
          anyMiss = true;
          slot = st.slots.indexOf(null);
          if (slot >= 0) {
            notes.push(V.L(`${name} 沒命中，放進空位`, `${name} misses and puts it in an empty slot`, `${name} はミスで、空いている枠に入れます`));
          } else {
            anyEvict = true;
            let why;
            if (name === 'LRU') {
              slot = 0;
              for (let s = 1; s < k; s++) if (st.last[s] < st.last[slot]) slot = s;
              why = V.L(`最久沒被用過（上次用是第 ${st.last[slot] + 1} 個請求）`,
                `has gone unused the longest (it was last used at request ${st.last[slot] + 1})`,
                `一番長く使われていない（最後に使われたのは ${st.last[slot] + 1} 番目のリクエスト）`);
            } else if (name === 'FIFO') {
              slot = 0;
              for (let s = 1; s < k; s++) if (st.loaded[s] < st.loaded[slot]) slot = s;
              why = V.L(`最早搬進來（第 ${st.loaded[slot] + 1} 個請求時進來）`,
                `was brought in earliest (it arrived at request ${st.loaded[slot] + 1})`,
                `一番早く入った（${st.loaded[slot] + 1} 番目のリクエストで入った）`);
            } else {
              const next = st.slots.map((q) => { const m = reqs.indexOf(q, t + 1); return m < 0 ? Infinity : m; });
              slot = 0;
              for (let s = 1; s < k; s++) if (next[s] > next[slot]) slot = s;
              why = next[slot] === Infinity ? V.L('之後再也不會被用到', "will never be used again", '今後二度と使われない') : V.L(`下一次要等到第 ${next[slot] + 1} 個請求才會用到，是最晚的`,
                `won't be needed until request ${next[slot] + 1}, the latest of them all`,
                `次に使われるのが ${next[slot] + 1} 番目のリクエストで、一番遅い`);
            }
            notes.push(V.L(`${name} 沒命中，踢掉「${st.slots[slot]}」，因為它${why}`,
              `${name} misses and evicts "${st.slots[slot]}" because it ${why}`,
              `${name} はミスで、「${st.slots[slot]}」を追い出します。${why}からです`));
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
        msg: V.L(`第 ${t + 1} 個請求是「${p}」。${notes.join('；')}。到目前為止沒命中的次數：${counts()}。`,
          `Request ${t + 1} is "${p}". ${notes.join('; ')}. Misses so far: ${counts()}.`,
          `${t + 1} 番目のリクエストは「${p}」です。${notes.join('。')}。ここまでのミスの回数：${counts()}。`),
      });
    }
    let tail;
    if (n && S[0].misses === n && S[2].misses < n) tail = V.L(`這組請求讓 LRU 每一次都沒命中：它剛把某一頁踢掉，對手就偏偏要那一頁。這正是線上演算法最怕的情況，也說明了為什麼確定性的策略，沒辦法保證比 ${k} 倍更好。`,
      `These requests make LRU miss every single time: the moment it evicts a page, the adversary asks for exactly that page. This is the situation online algorithms fear most, and it shows why no deterministic strategy can guarantee anything better than ${k} times OPT.`,
      `このリクエスト列では、LRU は毎回ミスします。あるページを追い出したとたん、敵対者はまさにそのページを要求してくるのです。これはオンラインアルゴリズムが一番恐れる状況で、決定的な戦略では ${k} 倍より良い保証ができない理由でもあります。`);
    else if (S[0].misses > S[2].misses || S[1].misses > S[2].misses) tail = V.L('OPT 偷看了未來，是誰都打不敗的下限；線上的策略看不到未來，和 OPT 差多少，就是競爭比要回答的問題。',
      "OPT peeks at the future, so it sets a floor nobody can beat. The online strategies can't see the future, and how far they fall behind OPT is exactly the question the competitive ratio answers.",
      'OPT は未来をのぞき見しているので、誰にも破れない下限です。未来が見えないオンライン戦略が OPT とどれだけ差がつくか、それに答えるのが競合比です。');
    else tail = V.L('這一次三種策略一樣好。請求很集中、快取又夠大時，選哪一頁踢出去就沒那麼要緊了。',
      "This time all three strategies did equally well. When requests stay among a few pages and the cache is big enough, which page you evict matters much less.",
      '今回は 3 つの戦略がどれも同じくらい良い結果でした。リクエストが少数のページに集中していて、キャッシュも十分大きいときは、どのページを追い出すかはそれほど重要ではありません。');
    snap({ line: 13, msg: V.L(`全部 ${n} 個請求都處理完了。沒命中的次數：${counts()}。${tail}`,
      `${n === 1 ? 'The only request has' : `All ${n} requests have`} been handled. Misses: ${counts()}. ${tail}`,
      `${n} 個のリクエストをすべて処理しました。ミスの回数：${counts()}。${tail}`) });
    return F;
  }

  function setupPaging(fig) {
    const player = V.mount(fig, (stage) => V.matrix(stage, { corner: V.L('請求 →', "Request →", 'リクエスト →') }), [
      ['good', V.L('命中：要的頁已經在快取裡', "Hit: the page is already in the cache", 'ヒット：必要なページがすでにキャッシュにある')],
      ['bad', V.L('沒命中：要搬進來，可能得踢掉一頁', "Miss: bring it in, maybe evicting a page", 'ミス：運び込む。1 ページ追い出すこともある')],
      ['compare', V.L('正在處理的請求', "Request being handled", '処理中のリクエスト')],
    ]);
    const input = V.el('input');
    input.type = 'text';
    const ksel = V.el('select');
    [2, 3, 4].forEach((k) => { const o = V.el('option', null, V.L(`${k} 頁`, `${k} pages`, `${k} ページ`)); o.value = String(k); ksel.append(o); });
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
      V.field(V.L('請求順序', "Requests", 'リクエストの順番'), input),
      V.field(V.L('快取大小', "Cache size", 'キャッシュの大きさ'), ksel),
      V.button(V.L('隨機請求', "Random requests", 'ランダムなリクエスト'), () => {
        const k = +ksel.value, reqs = [];
        for (let t = 0; t < limit(); t++) {
          // 一半的機會重複最近用過的頁，模擬真實程式的「區域性」
          if (reqs.length && Math.random() < 0.45) reqs.push(reqs[Math.max(0, reqs.length - V.rand(1, 3))]);
          else reqs.push(String(V.rand(1, k + 2)));
        }
        set(reqs);
      }),
      V.button(V.L('對 LRU 最不利的請求', "Worst requests for LRU", 'LRU に最も不利なリクエスト'), () => {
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
