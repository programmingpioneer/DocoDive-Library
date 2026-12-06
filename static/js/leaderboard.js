/* Keep each member's disclosure independent, including older browsers. */
(() => {
  'use strict';
  const panels=[...document.querySelectorAll('.leaderboard-page .leader-details')];
  panels.forEach(panel=>panel.addEventListener('toggle',()=>{
    panel.querySelector('summary')?.setAttribute('aria-expanded',String(panel.open));
    if(panel.open)panels.forEach(other=>{if(other!==panel)other.open=false;});
  }));
})();
