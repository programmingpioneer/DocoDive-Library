/* Load bounded, authenticated counts and committed records once, with an explicit retry. */
(() => {
  'use strict';
  const root = document.querySelector('[data-studio-overview]');
  if (!root) return;
  const find = selector => root.querySelector(selector);
  const fields = [...root.querySelectorAll('[data-overview-value]')];
  const queues = [...root.querySelectorAll('[data-overview-queue]')];
  const status = find('[data-overview-status]');
  const retry = find('[data-overview-retry]');
  const recent = find('[data-overview-recent]');
  const audit = find('[data-overview-audit]');
  const signIn = find('[data-overview-sign-in]');
  const ring = find('[data-publication-ring]');
  const note = find('[data-publication-note]');
  const breakdown = find('[data-publication-breakdown]');
  const number = new Intl.NumberFormat();
  const percent = new Intl.NumberFormat(undefined, { style: 'percent', maximumFractionDigits: 1 });
  const states = { approved: 'Published', pending: 'Pending review', rejected: 'Rejected', other: 'Other' };
  const count = value => Number.isSafeInteger(value) && value >= 0;
  const utc = value => value ? String(value).slice(0, 16).replace('T', ' ') : 'Unavailable';
  let busy = false;

  function element(tag, content, className) {
    const node = document.createElement(tag);
    if (content instanceof Node) node.append(content);
    else if (content != null) node.textContent = content;
    if (className) node.className = className;
    return node;
  }

  function recordLink(label, url) {
    if (typeof url !== 'string' || !/^\/admin-studio\/edit\/[1-9]\d*$/.test(url)) return element('span', label);
    const link = element('a', label);
    link.href = url;
    return link;
  }

  function cells(body, contents) {
    const row = element('tr');
    row.setAttribute('role', 'row');
    contents.forEach(([label, content]) => {
      const cell = element('td', content);
      cell.dataset.label = label;
      cell.setAttribute('role', 'cell');
      row.append(cell);
    });
    body.append(row);
  }

  function message(body, text) {
    const row = element('tr');
    const cell = element('td', text);
    row.setAttribute('role', 'row');
    cell.setAttribute('role', 'cell');
    cell.colSpan = 4;
    row.append(cell);
    body.replaceChildren(row);
  }

  function publication(data) {
    const available = Boolean(data && data.total_books > 0 && data.published_books <= data.total_books);
    ring.hidden = !available;
    breakdown.hidden = true;
    if (!available) {
      note.textContent = data?.total_books === 0 ? 'No books in the catalogue yet.' : 'Publication totals are unavailable.';
      return;
    }
    const share = data.published_books / data.total_books;
    ring.style.setProperty('--published-share', (share * 100) + '%');
    ring.querySelector('strong').textContent = percent.format(share);
    note.replaceChildren(
      element('strong', number.format(data.published_books) + ' / ' + number.format(data.total_books)),
      document.createTextNode(' catalogue books published (' + percent.format(share) + ').')
    );
    const statuses = [[data.queues?.books, 'pending'], [data.rejected_books, 'rejected'], [data.other_books, 'other']];
    if (statuses.every(([value]) => count(value))) {
      breakdown.textContent = statuses.map(([value, label]) => number.format(value) + ' ' + label).join(' · ');
      breakdown.hidden = false;
    }
  }

  function render(data) {
    fields.forEach(field => {
      field.textContent = number.format(data[field.dataset.overviewValue]);
      field.removeAttribute('aria-label');
    });
    queues.forEach(field => {
      const value = data.queues?.[field.dataset.overviewQueue];
      field.textContent = count(value) ? number.format(value) : '—';
      if (count(value)) field.removeAttribute('aria-label');
      else field.setAttribute('aria-label', 'Count unavailable');
    });
    signIn.textContent = utc(data.latest_sign_in);
    if (data.latest_sign_in) signIn.append(' UTC');
    recent.replaceChildren();
    data.recent_uploads.slice(0, 5).forEach(book => {
      const bookCell = element('div', null, 'studio-dashboard-book');
      const cover = element('span', 'PDF', 'studio-dashboard-cover');
      cover.setAttribute('aria-hidden', 'true');
      if (typeof book.cover === 'string' && /^\/book-cover\/[1-9]\d*\/[\w.-]+\.(png|jpe?g|gif|webp)$/i.test(book.cover)) {
        const img = element('img', null, cover.className);
        img.alt = '';
        img.loading = 'lazy';
        img.addEventListener('error', () => img.replaceWith(cover), { once: true });
        img.src = book.cover;
        bookCell.append(img);
      } else bookCell.append(cover);
      bookCell.append(recordLink(book.title || 'Untitled book', book.url));
      const state = Object.hasOwn(states, book.status) ? book.status : 'other';
      const badge = element('span', states[state], 'studio-dashboard-badge');
      badge.dataset.state = state;
      cells(recent, [['Book title', bookCell], ['Category', book.level || 'Uncategorised'],
        ['Added (UTC)', utc(book.created_at)], ['Status', badge]]);
    });
    if (!recent.children.length) message(recent, 'No books have been added yet.');
    audit.replaceChildren();
    data.recent_audit?.slice(0, 5).forEach(event => {
      cells(audit, [['Action', event.action], ['Book', recordLink('#' + event.book_id, event.url)],
        ['Actor', event.actor || 'Unavailable'], ['Recorded (UTC)', utc(event.created_at)]]);
    });
    if (!audit.children.length) message(audit, Array.isArray(data.recent_audit)
      ? 'No recorded book changes in the past 30 days.' : 'Recent audit events are unavailable.');
    publication(data);
  }

  async function load() {
    if (busy) return;
    busy = true;
    const returnFocus = document.activeElement === retry;
    retry.disabled = true;
    root.setAttribute('aria-busy', 'true');
    status.textContent = 'Loading recorded totals…';
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetch(root.dataset.studioOverview, {
        credentials: 'same-origin', signal: controller.signal, headers: { Accept: 'application/json' },
      });
      if (response.redirected || response.status === 401 || response.status === 403) {
        throw Error('Your Studio session is unavailable. Sign in again to view totals.');
      }
      if (!response.ok) throw Error('Overview is temporarily unavailable. Please retry.');
      const data = await response.json();
      if (!data || !Array.isArray(data.recent_uploads) || fields.some(field => !count(data[field.dataset.overviewValue]))) {
        throw Error('Overview data could not be read. Please retry.');
      }
      render(data);
      status.textContent = returnFocus ? 'Overview updated.' : '';
      if (returnFocus) status.focus();
      retry.hidden = true;
    } catch (error) {
      publication(null);
      [...fields, ...queues].forEach(field => {
        field.textContent = '—';
        field.setAttribute('aria-label', 'Unavailable');
      });
      signIn.textContent = 'Unavailable';
      message(recent, 'Recent additions are unavailable.');
      message(audit, 'Recent audit events are unavailable.');
      status.textContent = error.name === 'AbortError' ? 'Overview took too long to respond. Please retry.'
        : 'Overview is unavailable. Retry or sign in again if your session has expired.';
      retry.hidden = false;
    } finally {
      clearTimeout(timer);
      busy = retry.disabled = false;
      root.setAttribute('aria-busy', 'false');
      if (returnFocus && !retry.hidden) retry.focus();
    }
  }

  retry.addEventListener('click', load);
  load();
})();
