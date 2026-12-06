/* Owner-scoped previews are requested only when the notification bell opens. */
(() => {
  'use strict';
  function setup() {
    const list = document.getElementById('notifList');
    const bell = document.getElementById('notificationBell');
    if (!list || !bell) return;
    const menu = document.getElementById('readerNotificationMenu');
    const status = document.getElementById('notifStatus');
    const badge = document.getElementById('notifBadge');
    const mark = document.getElementById('notifMarkAll');
    const close = document.getElementById('notifClose');
    let loadToken = 0, unread = 0, pending = false, preview = [];

    function make(tag, className, text) {
      const element = document.createElement(tag);
      element.className = className;
      if (text != null) element.textContent = text;
      return element;
    }
    function setCount(value) {
      if (!Number.isInteger(value) || value < 0) return;
      unread = value;
      badge.textContent = String(value);
      badge.hidden = value === 0;
      mark.disabled = pending || unread === 0;
      bell.setAttribute('aria-label', value ? `Open notifications, ${value} unread` : 'Open notifications');
    }
    function showStatus(message, retry) {
      status.replaceChildren(make('span', '', message));
      status.hidden = false;
      if (retry) {
        const button = make('button', 'notif-retry', 'Retry');
        button.type = 'button';
        button.addEventListener('click', () => {
          close?.focus();
          loadPreview();
        });
        status.append(button);
      }
    }
    function render() {
      const elements = [];
      for (const row of preview) {
        const id = String(row.id);
        if (!/^\d+$/.test(id)) continue;
        const link = make('a', 'notif-dd-row dropdown-item' + (row.is_read ? '' : ' is-unread'));
        link.href = '/user/notifications/' + id;
        const visual = make('span', 'notif-dd-fallback');
        visual.dataset.tone = row.tone || 'notice';
        const template = document.getElementById('notif-symbol-' + row.display_kind)
          || document.getElementById('notif-symbol-default');
        if (template) visual.append(template.content.cloneNode(true));
        const copy = make('span', 'notif-dd-body');
        copy.append(make('span', 'notif-dd-title', row.title || 'Notification'),
                    make('span', 'notif-dd-status', row.message));
        if (row.time_label) {
          const time = make('time', 'notif-dd-time', row.time_label);
          time.dateTime = row.created_at;
          copy.append(time);
        }
        link.append(visual, copy);
        if (!row.is_read) link.append(make('span', 'visually-hidden', 'Unread'));
        elements.push(link);
      }
      list.replaceChildren(...(elements.length ? elements : [make('p', 'notif-empty', 'No notifications yet.')]));
    }
    async function loadPreview() {
      const token = ++loadToken;
      list.setAttribute('aria-busy', 'true');
      status.hidden = true;
      if (!preview.length) list.replaceChildren(make('p', 'notif-empty', 'Loading notifications…'));
      try {
        const response = await fetch('/api/notifications?view=preview');
        if (token !== loadToken) return;
        if (response.status === 401 || response.redirected) {
          const signIn = make('a', 'notif-sign-in', 'Sign in to view notifications');
          signIn.href = '/user/login';
          list.replaceChildren(signIn);
          preview = [];
          setCount(0);
          return;
        }
        if (!response.ok) throw Error('Unable to load notifications.');
        const data = await response.json();
        if (token !== loadToken) return;
        if (!Array.isArray(data.items) || !Number.isInteger(data.unread)) throw Error('Unable to load notifications.');
        preview = data.items;
        setCount(data.unread);
        render();
      } catch (error) {
        if (token === loadToken) {
          if (!preview.length) list.replaceChildren(make('p', 'notif-empty', 'Notifications are unavailable.'));
          showStatus('Unable to load notifications. Try again.', true);
        }
      } finally {
        if (token === loadToken) list.setAttribute('aria-busy', 'false');
      }
    }
    async function refreshCount() {
      const token = ++loadToken;
      try {
        const response = await fetch('/api/notifications/unread-count');
        if (!response.ok || response.redirected) return;
        const data = await response.json();
        if (token === loadToken) setCount(data.count);
      } catch (_) { /* The bell can retry when opened. */ }
    }
    window.updateNotifications = function(committedCount) {
      if (Number.isInteger(committedCount) && committedCount >= 0) {
        loadToken++;
        setCount(committedCount);
        return;
      }
      return bell.getAttribute('aria-expanded') === 'true' ? loadPreview() : refreshCount();
    };
    async function markAllRead() {
      if (pending || !unread) return;
      pending = true;
      mark.disabled = true;
      const stop = window.DocoDiveBusy?.start(mark);
      try {
        const response = await fetch('/api/notifications/read-all', {
          method: 'POST',
          headers: {'X-CSRF-Token': document.querySelector('meta[name="csrf-token"]')?.content || '',
                    'X-Requested-With': 'XMLHttpRequest'}
        });
        if (!response.ok || response.redirected) throw Error('Mark read failed');
        const result = await response.json();
        if (result.success !== true || !Number.isInteger(result.unread)) throw Error('Mark read was not confirmed');
        window.updateNotifications(result.unread);
        for (const row of preview) row.is_read = true;
        render();
        showStatus('Notifications marked read.');
        document.dispatchEvent(new CustomEvent('docodive:notifications-read-all', {detail:result}));
        close?.focus();
      } catch (_) {
        showStatus('Could not mark notifications read. Try again.');
      } finally {
        stop?.();
        pending = false;
        mark.disabled = unread === 0;
      }
    }
    window.markAllRead = markAllRead;
    mark.addEventListener('click', markAllRead);
    bell.addEventListener('show.bs.dropdown', loadPreview);
    bell.addEventListener('shown.bs.dropdown', () => close?.focus());
    bell.addEventListener('hide.bs.dropdown', () => {
      loadToken++;
      list.setAttribute('aria-busy', 'false');
      if (menu?.contains(document.activeElement)) bell.focus();
    });
    close?.addEventListener('click', () => {
      window.bootstrap?.Dropdown.getOrCreateInstance(bell).hide();
      bell.focus();
    });
    const known = badge.dataset.unreadCount;
    if (known) setCount(Number(known));
    else refreshCount();
    window.addEventListener('pageshow', event => { if (event.persisted) refreshCount(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup, {once:true});
  else setup();
})();
