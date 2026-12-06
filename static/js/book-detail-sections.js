(() => {
  'use strict';
  const sections = document.querySelector('[data-book-sections]');
  if (!sections) return;
  const links = [...sections.querySelectorAll('a')];
  const panels = [...document.querySelectorAll('[data-book-panel]')];

  function syncSections(moveFocus = false) {
    const fragment = location.hash.slice(1);
    const requestedId = fragment.startsWith('review-') ? 'reviews' : fragment;
    const requestedPanel = panels.find(panel => panel.id === requestedId);
    const id = requestedPanel?.id || 'book-about';
    links.forEach(link => {
      if (link.hash === '#' + id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    panels.forEach(panel => { panel.hidden = panel.id !== id; });

    if (!moveFocus || !requestedPanel) return;
    const fragmentTarget = document.getElementById(fragment);
    const nestedTarget = fragmentTarget && fragmentTarget !== requestedPanel &&
      requestedPanel.contains(fragmentTarget);
    const heading = nestedTarget ? fragmentTarget : requestedPanel.querySelector('h2');
    if (!heading) return;
    heading.tabIndex = -1;
    heading.focus({preventScroll: true});
    const destination = nestedTarget ? heading : requestedPanel;
    destination.scrollIntoView({block: nestedTarget ? 'center' : 'start', behavior: 'instant'});
  }

  window.addEventListener('hashchange', () => syncSections(true));
  sections.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link || link.hash !== location.hash || event.button ||
        event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    syncSections(true);
  });
  syncSections(true);

  const dialog = document.getElementById('write-review');
  const trigger = document.querySelector('[data-review-open]');
  if (!dialog || !trigger) return;
  const viewport = window.visualViewport;
  function fitReviewDialog() {
    if (!dialog.open || !viewport) return;
    if (viewport.scale !== 1) {
      dialog.style.removeProperty('--review-visible-height');
      dialog.style.removeProperty('--review-top-inset');
      dialog.style.removeProperty('--review-bottom-inset');
      return;
    }
    const bottomInset = Math.max(0, document.documentElement.clientHeight - viewport.height - viewport.offsetTop);
    dialog.style.setProperty('--review-visible-height', viewport.height + 'px');
    dialog.style.setProperty('--review-top-inset', Math.max(0, viewport.offsetTop) + 'px');
    dialog.style.setProperty('--review-bottom-inset', bottomInset + 'px');
  }
  trigger.addEventListener('click', () => {
    dialog.showModal();
    fitReviewDialog();
    viewport?.addEventListener('resize', fitReviewDialog);
    viewport?.addEventListener('scroll', fitReviewDialog);
  });
  dialog.addEventListener('close', () => {
    viewport?.removeEventListener('resize', fitReviewDialog);
    viewport?.removeEventListener('scroll', fitReviewDialog);
    trigger.focus();
  });
})();
