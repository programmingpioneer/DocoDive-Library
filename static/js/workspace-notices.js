(() => {
  'use strict';

  function prepare(notice) {
    const dismiss = notice.querySelector('[data-dismiss-workspace-notice]');
    if (!dismiss) return;
    dismiss.hidden = false;
    dismiss.addEventListener('click', () => {
      const main = notice.closest('main');
      const target = main?.querySelector('h1[tabindex]') || main;
      notice.hidden = true;
      target?.focus({ preventScroll: true });
    });
  }

  document.querySelectorAll('[data-workspace-notice]').forEach(prepare);

  document.addEventListener('workspace-notice', event => {
    const region = document.querySelector('[data-workspace-feedback]');
    if (!region || !event.detail?.message) return;
    const tone = event.detail.tone === 'danger' ? 'danger' : 'success';
    const notice = region.querySelector(`[data-workspace-tone="${tone}"]`);
    if (!notice) return;
    for (const item of region.children) item.hidden = item !== notice;
    notice.querySelector('[data-notice-message]').textContent = event.detail.message;
  });
})();
