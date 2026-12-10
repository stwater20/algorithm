/*
 * 離線檢查互動圖解：不開瀏覽器，直接執行每個圖解的 selftest()，
 * 確認產生的每一步（frame）都是合理的物件，說明文字裡沒有 undefined 或 NaN。
 *
 * 請用 tools/check_viz.py 執行（它會自動找到 macOS 內建的 JavaScriptCore 或 Node.js）。
 */
var ARGS = typeof process !== 'undefined' && process.argv ? process.argv.slice(2) : arguments;
// 第一個參數可以是 --lang=en，讓 AlgoViz.L 產生那個語言的文字
if (ARGS.length && String(ARGS[0]).indexOf('--lang=') === 0) {
  globalThis.ALGO_LANG = String(ARGS[0]).slice(7);
  ARGS = Array.prototype.slice.call(ARGS, 1);
}
// --dump：把每個圖解每一步的說明文字印出來（用來確認改寫前後內容一樣）
var DUMP = false;
if (ARGS.length && String(ARGS[0]) === '--dump') {
  DUMP = true;
  ARGS = Array.prototype.slice.call(ARGS, 1);
}
var out = typeof print === 'function' ? print : console.log.bind(console);
var loadFile = typeof load === 'function' ? load : function (p) {
  require('vm').runInThisContext(require('fs').readFileSync(p, 'utf8'), { filename: p });
};
var noDom = function () { throw new Error('selftest 只能產生 frames，不能使用 DOM'); };
globalThis.window = globalThis;
globalThis.document = {
  readyState: 'loading',
  addEventListener: function () {},
  querySelectorAll: function () { return []; },
  createElement: noDom,
  createElementNS: noDom,
};
globalThis.matchMedia = function () { return { matches: false }; };

var failed = 0;
var count = 0;
for (var i = 0; i < ARGS.length; i++) {
  try {
    loadFile(ARGS[i]);
  } catch (e) {
    failed++;
    out('FAIL 載入 ' + ARGS[i] + '：' + e + (e.stack ? '\n' + e.stack : ''));
  }
}
var registry = (globalThis.AlgoViz && globalThis.AlgoViz._registry) || {};
Object.keys(registry).forEach(function (name) {
  count++;
  var test = registry[name].selftest;
  if (typeof test !== 'function') {
    failed++;
    out('FAIL ' + name + '：沒有提供 selftest');
    return;
  }
  try {
    var result = test();
    var lists = Array.isArray(result) && result.length && Array.isArray(result[0]) ? result : [result];
    var total = 0, maxLine = 0;
    lists.forEach(function (F, k) {
      if (!Array.isArray(F) || !F.length) throw new Error('第 ' + (k + 1) + ' 組 frames 是空的');
      F.forEach(function (f, j) {
        if (!f || typeof f !== 'object') throw new Error('第 ' + (k + 1) + ' 組的 frame ' + j + ' 不是物件');
        if (f.msg != null && typeof f.msg !== 'string') throw new Error('frame ' + j + ' 的 msg 不是字串');
        if (typeof f.line === 'number' && f.line > maxLine) maxLine = f.line;
        if (globalThis.ALGO_LANG === 'en' && typeof f.msg === 'string' && /[\u3040-\u30ff\u3400-\u9fff]/.test(f.msg)) {
          throw new Error('frame ' + j + ' 的英文說明裡還有中日文（請用 V.L 提供三種語言）：' + f.msg);
        }
        if (typeof f.msg === 'string' && /undefined|NaN|\[object Object\]/.test(f.msg)) {
          throw new Error('frame ' + j + ' 的說明文字有問題：' + f.msg);
        }
      });
      total += F.length;
      if (DUMP) out('DUMP ' + name + ' ' + k + ' ' + JSON.stringify(F.map(function (f) { return [f.line || 0, f.msg || '']; })));
    });
    out('ok   ' + name + '（' + lists.length + ' 組，共 ' + total + ' 步）' + (maxLine ? ' [line ' + maxLine + ']' : ''));
  } catch (e) {
    failed++;
    out('FAIL ' + name + '：' + e + (e.stack ? '\n' + e.stack : ''));
  }
});
out(count + ' 個圖解，' + failed + ' 個失敗');
if (failed) {
  if (typeof process !== 'undefined' && process.exit) process.exit(1);
  throw new Error('vizcheck failed');
}
