/* Native modal keeps the subject chooser on the current page. */
(() => {
  'use strict';
  function init() {
    const panel = document.getElementById('learning-subject-panel');
    if (!panel) return;
    let opener;
    const navTrigger = document.getElementById('learningDropdown');
    if (navTrigger) {
      const openFromNavigation = event => {
        if (!matchMedia('(max-width:991px)').matches) return;
        if (event.type === 'keydown' && !['Enter', ' '].includes(event.key)) return;
        event.preventDefault();
        event.stopImmediatePropagation();
        if (typeof panel.showModal !== 'function') { location.href = '/learn'; return; }
        window.bootstrap?.Dropdown.getInstance(navTrigger)?.hide();
        opener = navTrigger;
        if (!panel.open) panel.showModal();
      };
      navTrigger.addEventListener('click', openFromNavigation, true);
      navTrigger.addEventListener('keydown', openFromNavigation, true);
    }
    document.querySelectorAll('[data-open-learning-panel]').forEach(button => {
      button.addEventListener('click', () => {
        if (typeof panel.showModal !== 'function') { location.href = '/learn'; return; }
        opener = button;
        if (!panel.open) panel.showModal();
      });
    });
    panel.querySelector('[data-close-learning-panel]').addEventListener('click', () => panel.close());
    panel.addEventListener('click', event => {
      const box = panel.getBoundingClientRect();
      if (event.target === panel && (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom)) panel.close();
    });
    panel.addEventListener('close', () => { if (opener?.isConnected) opener.focus(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true});
  else init();
})();
