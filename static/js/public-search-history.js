(() => {
  'use strict';
  const section = document.getElementById('recent-searches');
  if (!section) return;
  const key = 'docodive-recent-searches';
  const list = section.querySelector('[data-recent-search-links]');
  const template = section.querySelector('[data-recent-search-template]');
  const clear = section.querySelector('[data-clear-searches]');
  let history = [];
  try {
    const saved = JSON.parse(sessionStorage.getItem(key));
    if (Array.isArray(saved)) history = saved.filter(value => typeof value === 'string' && value.length > 0 && value.length <= 200).slice(0, 5);
  } catch (_) { /* Search works when browser storage is unavailable. */ }
  const current = section.dataset.query;
  if (current) {
    history = [current, ...history.filter(term => term.toLowerCase() !== current.toLowerCase())].slice(0, 5);
    try { sessionStorage.setItem(key, JSON.stringify(history)); } catch (_) { /* Keep the page usable. */ }
  }
  list.replaceChildren();
  for (const term of history) {
    const link = template.content.firstElementChild.cloneNode(true);
    const url = new URL('/search', location.origin);
    url.searchParams.set('q', term);
    if (section.dataset.resultType !== 'all') url.searchParams.set('type', section.dataset.resultType);
    link.href = url.pathname + url.search;
    link.querySelector('span').textContent = term;
    list.append(link);
  }
  section.hidden = history.length === 0;
  clear.hidden = false;
  clear.addEventListener('click', () => {
    try { sessionStorage.removeItem(key); } catch (_) { /* Still clear the visible history. */ }
    document.getElementById('public-search-query').focus();
    list.replaceChildren();
    section.hidden = true;
  });
})();
