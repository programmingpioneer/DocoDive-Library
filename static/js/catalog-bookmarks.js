(() => {
  'use strict';
  const status = document.querySelector('[data-catalog-save-status]');
  if (!status) return;
  for (const button of document.querySelectorAll('[data-shelf-remove]')) button.hidden = false;

  document.addEventListener('docodive:favorite', ({detail}) => {
    for (const button of document.querySelectorAll('button[data-catalog-save]')) {
      if (button.dataset.catalogSave === String(detail.id)) button.setAttribute('aria-pressed', String(detail.favorite));
    }
  });

  document.addEventListener('click', async event => {
    const button = event.target.closest('button[data-catalog-save]');
    if (!button || button.getAttribute('aria-busy') === 'true') return;

    const favorite = button.getAttribute('aria-pressed') !== 'true';
    button.setAttribute('aria-busy', 'true');
    try {
      const response = await fetch('/user/favorite/' + button.dataset.catalogSave, {
        method: 'POST',
        headers: {'X-CSRF-Token': document.querySelector('meta[name="csrf-token"]')?.content || '', 'X-Requested-With': 'XMLHttpRequest'},
        body: new URLSearchParams({favorite: String(favorite)}),
      });
      if (response.status === 401) throw Error('Your session expired. Sign in to update your favorites.');
      if (!response.ok || response.redirected) throw Error('Could not update your favorites. Please try again.');
      const data = await response.json();
      if (!data.success || typeof data.favorite !== 'boolean') throw Error('Could not update your favorites. Please try again.');
      button.setAttribute('aria-pressed', String(data.favorite));
      status.textContent = data.favorite ? 'Book saved to favorites.' : 'Book removed from favorites.';
      if (!data.favorite && button.hasAttribute('data-shelf-remove')) window.location.reload();
    } catch (error) {
      status.textContent = error.message || 'Could not update your favorites.';
      window.toast?.error(status.textContent);
    } finally {
      button.removeAttribute('aria-busy');
    }
  });
})();
