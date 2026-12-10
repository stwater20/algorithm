/*
 * 演算法，慢慢來 — 全站互動
 * 搜尋（按 / 或 ⌘K）、手機版目錄、本頁閱讀路線與閱讀進度、已讀紀錄（只存在你的瀏覽器）、
 * 學習路線進度、複製程式碼、回到頂端。不依賴任何外部程式庫。
 */
(() => {
  'use strict';

  const body = document.body;
  const root = body.dataset.root || '/';
  // 三種語言：繁體中文（zh）、英文（en）、日文（ja），由 <html lang> 決定
  const LANG = (document.documentElement.lang || 'zh').slice(0, 2);
  const TEXT = {
    zh: {
      start: '從這裡開始', next: (t) => `接著閱讀：${t}`, again: '全部讀完了，再複習一次',
      restored: '已還原 ✓', badFile: '這個檔案好像不太對，再試一次？', confirmReset: '再按一次，確定清除',
      copied: '已複製 ✓', copyFail: '請手動選取複製', copy: '複製',
      searchAria: '搜尋全站', searchPlaceholder: '搜尋章節、演算法或資料結構……', searchInput: '搜尋關鍵字',
      hintMove: '↑ ↓ 選擇', hintOpen: 'Enter 開啟', hintTry: '試試看：排序、最短路徑、DP、hash',
      empty: '輸入你想找的主題，例如「堆積」、「動態規劃」或「Dijkstra」。',
      none: (q) => `找不到「${q}」。換個說法試試看，或是到首頁的完整目錄慢慢逛。`,
      toTop: '回到頁面頂端',
    },
    en: {
      start: 'Start here', next: (t) => `Continue: ${t}`, again: 'All done. Review from the start',
      restored: 'Restored ✓', badFile: 'That file does not look right. Try another?', confirmReset: 'Press again to clear',
      copied: 'Copied ✓', copyFail: 'Please select and copy by hand', copy: 'Copy',
      searchAria: 'Search the site', searchPlaceholder: 'Search chapters, algorithms or data structures…', searchInput: 'Search terms',
      hintMove: '↑ ↓ to move', hintOpen: 'Enter to open', hintTry: 'Try: sorting, shortest path, DP, hash',
      empty: 'Type a topic you are looking for, such as “heap”, “dynamic programming” or “Dijkstra”.',
      none: (q) => `Nothing found for “${q}”. Try other words, or browse the full contents on the home page.`,
      toTop: 'Back to top',
    },
    ja: {
      start: 'ここから始める', next: (t) => `続きを読む：${t}`, again: '全部読み終えました。もう一度復習する',
      restored: '復元しました ✓', badFile: 'このファイルは読み込めないようです。もう一度試してみてください', confirmReset: 'もう一度押すと消去します',
      copied: 'コピーしました ✓', copyFail: '手動で選択してコピーしてください', copy: 'コピー',
      searchAria: 'サイト内検索', searchPlaceholder: '章、アルゴリズム、データ構造を検索…', searchInput: '検索キーワード',
      hintMove: '↑ ↓ で選択', hintOpen: 'Enter で開く', hintTry: '例：ソート、最短路、DP、hash',
      empty: '探したいテーマを入力してください。たとえば「ヒープ」「動的計画法」「Dijkstra」など。',
      none: (q) => `「${q}」は見つかりませんでした。言い方を変えるか、ホームの目次からゆっくり探してみてください。`,
      toTop: 'ページの先頭へ',
    },
  };
  const T = TEXT[LANG] || TEXT.zh;
  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));
  const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  /* ---------------- 已讀紀錄 ---------------- */
  const KEY = 'algo-read-v1';
  const load = () => {
    try { return new Set(JSON.parse(localStorage.getItem(KEY) || '[]')); } catch (e) { return new Set(); }
  };
  const save = (set) => {
    try { localStorage.setItem(KEY, JSON.stringify([...set])); } catch (e) { /* 無痕模式等情況就不記錄 */ }
  };
  let read = load();

  function paintRead() {
    $$('[data-page-id]').forEach((a) => a.classList.toggle('is-read', read.has(a.dataset.pageId)));
    $$('[data-mark-read]').forEach((b) => b.classList.toggle('is-read', read.has(b.dataset.markRead)));
    $$('[data-read-count]').forEach((b) => {
      const total = +b.dataset.total || 1;
      const known = new Set($$('[data-page-id]').map((a) => a.dataset.pageId));
      const n = [...read].filter((id) => known.size === 0 || known.has(id)).length;
      b.textContent = `${Math.min(n, total)} / ${total}`;
      const meter = b.closest('.progress, .record');
      const bar = meter && $('.meter i', meter);
      if (bar) bar.style.width = `${Math.min(100, (100 * n) / total)}%`;
      $$('[data-badge]').forEach((badge) => badge.classList.toggle('earned', n >= +badge.dataset.badge));
    });
    $$('[data-path]').forEach((card) => {
      const ids = card.dataset.path.split(' ');
      const done = ids.filter((id) => read.has(id)).length;
      const count = $('[data-path-count]', card);
      if (count) count.textContent = `${done} / ${ids.length}`;
      const bar = $('.meter i', card);
      if (bar) bar.style.width = `${(100 * done) / ids.length}%`;
      const next = $('[data-path-next]', card);
      if (next) {
        const nextLink = $$('ol a[data-page-id]', card).find((a) => !read.has(a.dataset.pageId));
        if (done === 0) next.textContent = T.start;
        else if (nextLink) { next.textContent = T.next(nextLink.textContent); next.href = nextLink.href; }
        else { next.textContent = T.again; next.href = $('ol a', card).href; }
      }
    });
  }

  $$('[data-mark-read]').forEach((b) => b.addEventListener('click', () => {
    const id = b.dataset.markRead;
    read.has(id) ? read.delete(id) : read.add(id);
    save(read);
    paintRead();
  }));

  // 備份與還原（首頁的學習紀錄區）
  $$('[data-export]').forEach((b) => b.addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ site: 'algorithm.sectools.tw', read: [...read], saved: new Date().toISOString() }, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'algorithm-progress.json';
    document.body.append(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 0);
  }));
  $$('[data-import]').forEach((b) => b.addEventListener('click', () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = 'application/json,.json';
    input.addEventListener('change', () => {
      const file = input.files && input.files[0];
      if (!file) return;
      file.text().then((text) => {
        const data = JSON.parse(text);
        (data.read || []).forEach((id) => typeof id === 'string' && read.add(id));
        save(read);
        paintRead();
        b.textContent = T.restored;
      }).catch(() => { b.textContent = T.badFile; });
    });
    input.click();
  }));
  $$('[data-reset]').forEach((b) => {
    const label = b.textContent;
    let armed = false;
    b.addEventListener('click', () => {
      if (!armed) {
        armed = true;
        b.textContent = T.confirmReset;
        setTimeout(() => { armed = false; b.textContent = label; }, 3500);
        return;
      }
      read = new Set();
      save(read);
      paintRead();
      armed = false;
      b.textContent = label;
    });
  });

  window.addEventListener('storage', (e) => { if (e.key === KEY) { read = load(); paintRead(); } });
  paintRead();

  /* ---------------- 手機版目錄 ---------------- */
  const menu = $('.menu-btn');
  const sidebar = $('#sidebar');
  const setNav = (open) => {
    body.classList.toggle('nav-open', open);
    if (menu) menu.setAttribute('aria-expanded', String(open));
  };
  if (menu && sidebar) {
    menu.addEventListener('click', (e) => { e.stopPropagation(); setNav(!body.classList.contains('nav-open')); });
    document.addEventListener('click', (e) => {
      if (body.classList.contains('nav-open') && !sidebar.contains(e.target)) setNav(false);
    });
    sidebar.addEventListener('click', (e) => { if (e.target.closest('a')) setNav(false); });
    // 讓目前這一頁在側欄裡看得到
    const cur = $('a[aria-current="page"]', sidebar);
    if (cur && sidebar.scrollHeight > sidebar.clientHeight) {
      const top = cur.offsetTop - sidebar.clientHeight / 3;
      if (top > 0) sidebar.scrollTop = top;
    }
  }

  /* ---------------- 本頁閱讀路線、閱讀進度 ---------------- */
  const article = $('.prose');
  const tocLinks = $$('.toc a[href^="#"]');
  if (article && tocLinks.length && 'IntersectionObserver' in window) {
    const byId = new Map(tocLinks.map((a) => [decodeURIComponent(a.getAttribute('href').slice(1)), a]));
    const heads = $$('h2[id]', article).filter((h) => byId.has(h.id));
    let current = null;
    const activate = (id) => {
      if (id === current) return;
      current = id;
      tocLinks.forEach((a) => a.classList.toggle('active', a === byId.get(id)));
      const link = byId.get(id);
      const list = link && link.closest('ol');
      if (list && list.scrollHeight > list.clientHeight) list.scrollTop = link.offsetTop - list.clientHeight / 2;
    };
    const onScroll = () => {
      const line = window.innerHeight * 0.3;
      let id = heads.length ? heads[0].id : null;
      for (const h of heads) { if (h.getBoundingClientRect().top <= line) id = h.id; else break; }
      if (heads.length && heads[0].getBoundingClientRect().top > line) id = null;
      activate(id);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }
  const progressText = $('[data-scroll-progress]');
  if (article && progressText) {
    const bar = $('.read-progress .meter i');
    const update = () => {
      const r = article.getBoundingClientRect();
      const total = r.height - window.innerHeight * 0.6;
      const pct = Math.max(0, Math.min(100, Math.round((100 * (window.innerHeight * 0.4 - r.top)) / Math.max(1, total))));
      progressText.textContent = `${pct}%`;
      if (bar) bar.style.width = `${pct}%`;
    };
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    update();
  }

  /* ---------------- 複製程式碼 ---------------- */
  $$('.cb-copy').forEach((b) => b.addEventListener('click', async () => {
    const code = b.closest('.codeblock').querySelector('code').textContent;
    let ok = false;
    try { await navigator.clipboard.writeText(code); ok = true; } catch (e) {
      const ta = document.createElement('textarea');
      ta.value = code;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.append(ta);
      ta.select();
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      ta.remove();
    }
    b.textContent = ok ? T.copied : T.copyFail;
    b.classList.toggle('copied', ok);
    setTimeout(() => { b.textContent = T.copy; b.classList.remove('copied'); }, 1800);
  }));

  /* ---------------- 搜尋 ---------------- */
  let index = null;
  let overlay = null;
  let lastFocus = null;
  const loadIndex = () => index || (index = fetch(`${root}assets/search-index${LANG === 'zh' ? '' : '.' + LANG}.json`).then((r) => r.json()).catch(() => []));
  const norm = (s) => String(s || '').toLowerCase();

  function highlight(text, terms) {
    let html = escapeHtml(text);
    terms.forEach((t) => {
      if (!t) return;
      const re = new RegExp(escapeHtml(t).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
      html = html.replace(re, (m) => `<mark>${m}</mark>`);
    });
    return html;
  }

  function search(items, query) {
    const terms = norm(query).split(/\s+/).filter(Boolean);
    if (!terms.length) return [];
    const scored = [];
    items.forEach((it) => {
      const fields = { t: norm(it.t), h: norm(it.h), en: norm(it.en), d: norm(it.d), s: norm((it.s || []).join(' ')), k: norm(it.k) };
      let score = 0;
      for (const term of terms) {
        let s = 0;
        if (fields.t.includes(term)) s += fields.t.startsWith(term) ? 12 : 9;
        if (fields.h.includes(term)) s += 6;
        if (fields.en.includes(term)) s += 5;
        if (fields.k.includes(term)) s += 4;
        if (fields.s.includes(term)) s += 3;
        if (fields.d.includes(term)) s += 2;
        if (!s) return;
        score += s;
      }
      scored.push([score, it]);
    });
    return scored.sort((a, b) => b[0] - a[0]).slice(0, 12).map(([, it]) => it);
  }

  function openSearch() {
    if (overlay) return;
    lastFocus = document.activeElement;
    overlay = document.createElement('div');
    overlay.className = 'search-overlay';
    overlay.innerHTML = `<div class="search-panel" role="dialog" aria-modal="true" aria-label="${T.searchAria}">
      <label class="search-field"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg>
      <input type="search" placeholder="${T.searchPlaceholder}" autocomplete="off" spellcheck="false" aria-label="${T.searchInput}"><kbd data-close>Esc</kbd></label>
      <ul class="search-results" role="listbox"></ul>
      <div class="search-hint"><span>${T.hintMove}</span><span>${T.hintOpen}</span><span>${T.hintTry}</span></div></div>`;
    document.body.append(overlay);
    const input = $('input', overlay);
    const list = $('.search-results', overlay);
    let results = [];
    let active = 0;
    const render = () => {
      const q = input.value.trim();
      const terms = norm(q).split(/\s+/).filter(Boolean);
      if (!q) {
        list.innerHTML = `<li class="search-empty">${T.empty}</li>`;
        return;
      }
      if (!results.length) {
        list.innerHTML = `<li class="search-empty">${T.none(escapeHtml(q))}</li>`;
        return;
      }
      list.innerHTML = results.map((it, k) => `<li><a href="${root}${it.u}" class="${k === active ? 'active' : ''}" role="option">
        <span class="r-top">${it.k ? `<span class="r-k">${escapeHtml(it.k)}</span>` : ''}<span class="r-t">${highlight(it.t, terms)}</span>${it.en ? `<span class="r-en">${highlight(it.en, terms)}</span>` : ''}</span>
        <span class="r-d">${highlight(it.d, terms)}</span></a></li>`).join('');
    };
    const update = () => loadIndex().then((items) => { results = search(items, input.value); active = 0; render(); });
    input.addEventListener('input', update);
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!results.length) return;
        active = (active + (e.key === 'ArrowDown' ? 1 : -1) + results.length) % results.length;
        render();
        const a = $$('a', list)[active];
        if (a) a.scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter') {
        const a = $$('a', list)[active];
        if (a) { e.preventDefault(); window.location.href = a.href; }
      }
    });
    overlay.addEventListener('click', (e) => { if (e.target === overlay || e.target.closest('[data-close]')) closeSearch(); });
    render();
    loadIndex();
    input.focus();
  }

  function closeSearch() {
    if (!overlay) return;
    overlay.remove();
    overlay = null;
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  $$('[data-search-open]').forEach((b) => b.addEventListener('click', openSearch));
  document.addEventListener('keydown', (e) => {
    const typing = e.target.closest && e.target.closest('input, textarea, select, [contenteditable="true"]');
    if (e.key === 'Escape') { closeSearch(); setNav(false); return; }
    if (overlay) return;
    if ((e.key === '/' && !typing) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) {
      e.preventDefault();
      openSearch();
    }
  });

  /* ---------------- 回到頂端 ---------------- */
  const top = document.createElement('button');
  top.type = 'button';
  top.className = 'to-top';
  top.setAttribute('aria-label', T.toTop);
  top.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
  top.addEventListener('click', () => window.scrollTo({ top: 0 }));
  document.body.append(top);
  const toggleTop = () => top.classList.toggle('show', window.scrollY > 700);
  window.addEventListener('scroll', toggleTop, { passive: true });
  toggleTop();
})();
