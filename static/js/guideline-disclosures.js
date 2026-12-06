(() => {
  'use strict';
  const panels = [...document.querySelectorAll('.guideline-disclosure')];
  if (!panels.length) return;

  function openLinkedSection() {
    const section = document.getElementById(location.hash.slice(1));
    const panel = section?.querySelector('.guideline-disclosure');
    if (panel) panel.open = true;
  }

  if (matchMedia('(max-width: 767px)').matches) panels.forEach(panel => { panel.open = false; });
  openLinkedSection();
  window.addEventListener('hashchange', openLinkedSection);
})();
