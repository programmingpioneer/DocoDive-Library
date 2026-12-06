(() => {
  'use strict';
  document.querySelector('[data-help-error]')?.focus();
  const filters = document.querySelector('[data-help-filters]');
  if (filters) {
    const wide = matchMedia('(min-width: 768px)');
    const expanded = filters.open;
    const update = () => {
      filters.toggleAttribute('data-expanded-desktop', wide.matches);
      filters.open = wide.matches || expanded;
    };
    update();
    wide.addEventListener('change', update);
  }
  document.querySelectorAll('[data-help-form]').forEach(form => {
    form.addEventListener('submit', event => {
      if (form.getAttribute('aria-busy') === 'true') {
        event.preventDefault();
        return;
      }
      form.setAttribute('aria-busy', 'true');
      // Keep the native submitter enabled so its action is included in the form data.
      const buttons = form.querySelectorAll('button[type=submit]');
      buttons.forEach(button => button.setAttribute('aria-disabled', 'true'));
      const status = form.querySelector('[data-help-status]');
      if (status) status.textContent = event.submitter?.value.endsWith('_submit')
        ? 'Submitting revision for review…' : 'Saving draft…';
    });
    window.addEventListener('pageshow', event => {
      if (!event.persisted) return;
      form.removeAttribute('aria-busy');
      form.querySelectorAll('button[aria-disabled]').forEach(button => button.removeAttribute('aria-disabled'));
      const status = form.querySelector('[data-help-status]');
      if (status) status.textContent = '';
    });
  });
})();
