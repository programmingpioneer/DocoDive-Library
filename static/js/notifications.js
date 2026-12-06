/* Scoped inbox state: failed requests must never clear an unread indicator. */
(() => {
  'use strict';
  async function changeReadState(path) {
    const response = await fetch(path, {
      method: 'POST', credentials: 'same-origin',
      headers: {'X-Requested-With': 'XMLHttpRequest', 'X-CSRF-Token': document.querySelector('meta[name="csrf-token"]')?.content || ''}
    });
    if (!response.ok || response.redirected) throw new Error('Request failed');
    const result = await response.json();
    if (result.success !== true) throw new Error('Update was not confirmed');
    return result;
  }

  function initDetail(detail) {
    const button = detail.querySelector('[data-detail-mark-read]');
    if (!button) return;
    const status = detail.querySelector('[data-detail-status]');
    const state = detail.querySelector('[data-detail-state]');
    button.addEventListener('click', async () => {
      button.disabled = true;
      const stop = window.DocoDiveBusy?.start(button);
      try {
        const result = await changeReadState('/api/notifications/' + button.dataset.detailMarkRead + '/read');
        state.textContent = 'Read';
        status.textContent = 'Notification marked read.';
        status.dataset.tone = 'success';
        button.hidden = true;
        window.updateNotifications?.(result.unread);
      } catch (_) {
        status.textContent = 'Could not mark this notification read. Try again.';
        status.dataset.tone = 'error';
        button.disabled = false;
      } finally {
        stop?.();
        status.hidden = false;
        if (button.hidden) {
          status.setAttribute('tabindex', '-1');
          status.focus();
        }
      }
    });
  }

  function init() {
    const inbox = document.querySelector('[data-notification-inbox]');
    const detail = document.querySelector('[data-notification-detail]');
    if (detail) initDetail(detail);
    if (!inbox) return;
    const status = inbox.querySelector('[data-inbox-status]');
    const empty = inbox.querySelector('[data-inbox-empty]');
    const bulk = inbox.querySelector('[data-notification-action="read-all"]');
    let filter = inbox.dataset.inboxFilter || 'all';
    const summary = inbox.dataset.inboxPage ? {
      total: Number(inbox.dataset.inboxStartTotal), unread: Number(inbox.dataset.inboxStartUnread),
      library: Number(inbox.dataset.inboxStartLibrary || 0), community: Number(inbox.dataset.inboxStartCommunity || 0),
      system: Number(inbox.dataset.inboxStartSystem || 0),
    } : null;
    let pending = false;
    const rows = () => [...inbox.querySelectorAll('[data-notification-row]')];
    function refresh() {
      const list = rows();
      const unread = summary ? summary.unread : list.filter(row => row.classList.contains('is-unread')).length;
      inbox.querySelector('[data-inbox-unread]').textContent = String(unread);
      inbox.querySelector('[data-inbox-total]').textContent = String(summary ? summary.total : list.length);
      if (summary) {
        for (const badge of inbox.querySelectorAll('[data-inbox-count]')) {
          const key = badge.dataset.inboxCount;
          badge.textContent = String(key === 'all' ? summary.total : summary[key]);
        }
      }
      bulk.disabled = pending || !unread;
      let visible = 0;
      for (const row of list) {
        row.hidden = !(filter === 'all' || (filter === 'unread' ? row.classList.contains('is-unread') : row.dataset.category === filter));
        if (!row.hidden) visible++;
      }
      empty.hidden = visible !== 0;
      for (const button of inbox.querySelectorAll('[data-notification-filter]')) {
        button.setAttribute('aria-pressed', String(button.dataset.notificationFilter === filter));
      }
    }
    function markRead(row) {
      if (summary && row.classList.contains('is-unread')) summary.unread = Math.max(0, summary.unread - 1);
      row.classList.remove('is-unread');
      row.querySelector('[data-unread-label]').hidden = true;
      row.querySelector('[data-read-button]').hidden = true;
    }
    inbox.addEventListener('keydown', event => {
      const menu = event.target.closest('.inbox-actions[open]');
      if (event.key === 'Escape' && menu) {
        menu.open = false;
        menu.querySelector('summary').focus();
      }
    });
    inbox.addEventListener('click', async event => {
      const tab = event.target.closest('[data-notification-filter]');
      if (tab) {filter = tab.dataset.notificationFilter; refresh(); return;}
      const button = event.target.closest('[data-notification-action]');
      if (!button || button.disabled || pending) return;
      event.preventDefault();
      const action = button.dataset.notificationAction;
      if (!['read-all', 'read', 'delete'].includes(action)) return;
      const row = button.closest('[data-notification-row]');
      if (action !== 'read-all' && (!row || !/^\d+$/.test(row.dataset.id))) return;
      pending = true; button.disabled = true; refresh(); status.hidden = true;
      inbox.setAttribute('aria-busy', 'true');
      let stop;
      try {
        if (action === 'delete') {
          const confirmed = window.toast?.confirm
            ? await window.toast.confirm('Delete this notification?', {title: 'Delete notification', confirmText: 'Delete', type: 'danger'})
            : window.confirm('Delete this notification?');
          if (!confirmed) return;
        }
        stop = window.DocoDiveBusy?.start(button);
        const path = action === 'read-all' ? '/api/notifications/read-all' : `/api/notifications/${row.dataset.id}/${action === 'delete' ? 'delete' : 'read'}`;
        const result = await changeReadState(path);
        if (action === 'delete') {
          if (summary) {
            markRead(row);
            summary.total = Math.max(0, summary.total - 1);
            const category = row.dataset.category;
            if (['library', 'community', 'system'].includes(category)) summary[category] = Math.max(0, summary[category] - 1);
          }
          row.remove();
        } else if (action === 'read-all') {
          rows().forEach(markRead);
          if (summary) summary.unread = 0;
        }
        else markRead(row);
        if (summary && Number.isInteger(result.unread)) summary.unread = result.unread;
        status.textContent = action === 'delete' ? 'Notification deleted.' : 'Notifications marked read.';
        status.dataset.tone = 'success';
        status.hidden = false;
        window.updateNotifications?.(result.unread);
        const menu = button.closest('.inbox-actions');
        if (menu) menu.open = false;
        if (menu && action === 'read' && filter !== 'unread') menu.querySelector('summary').focus();
        else if (status.focus) {
          status.setAttribute('tabindex', '-1');
          status.focus();
        }
      } catch (_) {
        status.textContent = 'Could not update notifications. Check your connection and try again.';
        status.dataset.tone = 'error';
        status.hidden = false;
      } finally {
        stop?.();
        pending = false; button.disabled = false; refresh();
        inbox.setAttribute('aria-busy', 'false');
      }
    });
    document.addEventListener('docodive:notifications-read-all',event=>{
      rows().forEach(markRead);
      if (summary) summary.unread = event?.detail?.unread ?? 0;
      status.textContent='Notifications marked read.';
      status.dataset.tone='success';status.hidden=false;
      refresh();
    });
    refresh();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once: true});
  else init();
})();
