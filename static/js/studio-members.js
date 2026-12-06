(() => {
  'use strict';
  const filters = document.querySelector('[data-member-filters]');
  const compact = matchMedia('(max-width:1199px)');
  if (filters) {
    const sync = () => { filters.open = !compact.matches || filters.hasAttribute('data-refined'); };
    sync();
    compact.addEventListener('change', sync);
  }

  const menus = [...document.querySelectorAll('[data-member-actions]')];
  menus.forEach(menu => menu.addEventListener('toggle', () => {
    if (menu.open) menus.filter(other => other !== menu).forEach(other => { other.open = false; });
  }));
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const disclosure = event.target.closest('[data-member-actions][open], [data-member-filters][open]');
    if (!disclosure || (disclosure === filters && !compact.matches)) return;
    event.preventDefault();
    disclosure.open = false;
    disclosure.querySelector('summary').focus();
  });
})();
