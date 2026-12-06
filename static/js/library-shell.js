(() => {
  'use strict';

  const disclosureGroups = document.querySelectorAll('.library-footer-group, [data-compact-disclosure]');
  const compactLayout = matchMedia('(max-width: 767.98px)');

  function setDisclosureLayout() {
    for (const group of disclosureGroups) {
      group.open = !compactLayout.matches || group.contains(document.activeElement);
    }
  }

  compactLayout.addEventListener('change', setDisclosureLayout);
  setDisclosureLayout();

  const dock = document.querySelector('.public-bottom-nav');
  if (!dock) return;
  const narrow = matchMedia('(max-width: 575.98px)');
  const viewport = window.visualViewport;

  function resizeDock() {
    if (narrow.matches && dock.offsetHeight) {
      document.documentElement.style.setProperty('--public-dock-height', `${dock.offsetHeight}px`);
    } else {
      document.documentElement.style.removeProperty('--public-dock-height');
    }
  }

  function keyboardState() {
    const editing = document.activeElement?.matches('input:not([type=button]):not([type=checkbox]):not([type=radio]), textarea, [contenteditable="true"]');
    const keyboardOpen = viewport && Math.abs(viewport.scale - 1) < 0.05 && innerHeight - viewport.height > 120;
    document.body.toggleAttribute('data-dock-keyboard', Boolean(narrow.matches && editing && keyboardOpen));
  }

  document.addEventListener('focusin', event => {
    keyboardState();
    const target = event.target;
    if (!narrow.matches || dock.contains(target) || target.closest('dialog, .modal, [role="dialog"]')) return;
    requestAnimationFrame(() => {
      if (document.activeElement !== target || document.body.hasAttribute('data-dock-keyboard')) return;
      const bounds = target.getBoundingClientRect();
      const edge = dock.getBoundingClientRect().top;
      if (bounds.bottom > edge - 8 && bounds.top < innerHeight) {
        window.scrollBy({top: bounds.bottom - edge + 8, behavior: 'instant'});
      }
    });
  });

  document.addEventListener('focusout', () => requestAnimationFrame(keyboardState));
  viewport?.addEventListener('resize', keyboardState);
  narrow.addEventListener('change', resizeDock);
  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(resizeDock).observe(dock);
  resizeDock();
})();
