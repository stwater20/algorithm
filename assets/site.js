/*
 * 演算法，慢慢來 — 全站互動
 * 搜尋（按 / 或 ⌘K）、手機版目錄、本頁閱讀路線與閱讀進度、已讀紀錄（只存在你的瀏覽器）、
 * 學習路線進度、複製程式碼、回到頂端。不依賴任何外部程式庫。
 */
(() => {
  'use strict';

  const body = document.body;
  const root = body.dataset.root || '/';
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
        if (done === 0) next.textContent = '從這裡開始';
        else if (nextLink) { next.textContent = `接著閱讀：${nextLink.textContent}`; next.href = nextLink.href; }
        else { next.textContent = '全部讀完了，再複習一次'; next.href = $('ol a', card).href; }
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
        b.textContent = '已還原 ✓';
      }).catch(() => { b.textContent = '這個檔案好像不太對，再試一次？'; });
    });
    input.click();
  }));
  $$('[data-reset]').forEach((b) => {
    const label = b.textContent;
    let armed = false;
    b.addEventListener('click', () => {
      if (!armed) {
        armed = true;
        b.textContent = '再按一次，確定清除';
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
    b.textContent = ok ? '已複製 ✓' : '請手動選取複製';
    b.classList.toggle('copied', ok);
    setTimeout(() => { b.textContent = '複製'; b.classList.remove('copied'); }, 1800);
  }));

  /* ---------------- 搜尋 ---------------- */
  let index = null;
  let overlay = null;
  let lastFocus = null;
  const loadIndex = () => index || (index = fetch(`${root}assets/search-index.json`).then((r) => r.json()).catch(() => []));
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
    overlay.innerHTML = `<div class="search-panel" role="dialog" aria-modal="true" aria-label="搜尋全站">
      <label class="search-field"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg>
      <input type="search" placeholder="搜尋章節、演算法或資料結構……" autocomplete="off" spellcheck="false" aria-label="搜尋關鍵字"><kbd data-close>Esc</kbd></label>
      <ul class="search-results" role="listbox"></ul>
      <div class="search-hint"><span>↑ ↓ 選擇</span><span>Enter 開啟</span><span>試試看：排序、最短路徑、DP、hash</span></div></div>`;
    document.body.append(overlay);
    const input = $('input', overlay);
    const list = $('.search-results', overlay);
    let results = [];
    let active = 0;
    const render = () => {
      const q = input.value.trim();
      const terms = norm(q).split(/\s+/).filter(Boolean);
      if (!q) {
        list.innerHTML = '<li class="search-empty">輸入你想找的主題，例如「堆積」、「動態規劃」或「Dijkstra」。</li>';
        return;
      }
      if (!results.length) {
        list.innerHTML = `<li class="search-empty">找不到「${escapeHtml(q)}」。換個說法試試看，或是到首頁的完整目錄慢慢逛。</li>`;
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
  top.setAttribute('aria-label', '回到頁面頂端');
  top.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
  top.addEventListener('click', () => window.scrollTo({ top: 0 }));
  document.body.append(top);
  const toggleTop = () => top.classList.toggle('show', window.scrollY > 700);
  window.addEventListener('scroll', toggleTop, { passive: true });
  toggleTop();
})();
