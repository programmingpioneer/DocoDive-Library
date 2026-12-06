(() => {
  'use strict';
  const focusTarget = () => {
    const id = location.hash.slice(1);
    if (['selected-conversation','conversation-list-title','reply-history','official-inbox-reply'].includes(id)) {
      document.getElementById(id)?.focus({preventScroll:true});
    }
  };
  focusTarget();
  window.addEventListener('hashchange', focusTarget);
  document.getElementById('inbox-reply-error')?.focus();
  document.querySelectorAll('[data-inbox-compose]').forEach(form => {
    const button = form.querySelector('button[type=submit]');
    const progress = form.querySelector('[data-inbox-progress]');
    form.addEventListener('submit', event => {
      if (button.disabled) {
        event.preventDefault();
        return;
      }
      button.disabled = true;
      form.setAttribute('aria-busy', 'true');
      progress.textContent = 'Publishing your Official reply…';
      button.textContent = 'Sending…';
    });
    window.addEventListener('pageshow', event => {
      if (!event.persisted) return;
      button.disabled = false;
      form.removeAttribute('aria-busy');
      button.textContent = 'Send reply';
      progress.textContent = '';
    });
  });
})();
