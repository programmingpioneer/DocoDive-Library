/* Standalone reader forms. Normal links and native POSTs also work without JS. */
(() => {
  'use strict';
  const root = document.querySelector('[data-reader-auth]');
  if (!root) return;
  const tabs = [...document.querySelectorAll('[data-auth-tab]')];
  const titles = {
    login: ['Welcome back', 'Sign in to pick up where you left off.', 'Sign in · DocoDive'],
    signup: ['Create your account', 'We’ll verify your email before creating your account.', 'Create an account · DocoDive']
  };
  function activate(mode, focus = false) {
    if (!titles[mode]) return;
    root.dataset.authMode = mode;
    tabs.forEach(tab => {
      const selected = tab.dataset.authTab === mode;
      tab.setAttribute('aria-selected', String(selected));
      tab.setAttribute('tabindex', selected ? '0' : '-1');
      document.getElementById(`${tab.dataset.authTab}-tab`).hidden = !selected;
      if (selected && focus) tab.focus();
    });
    document.getElementById('reader-auth-title').textContent = titles[mode][0];
    document.getElementById('reader-auth-description').textContent = titles[mode][1];
    document.title = titles[mode][2];
  }
  function ordinaryClick(event) {
    return !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey && (!event.button || event.button === 0);
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', event => {
      if (!ordinaryClick(event)) return;
      event.preventDefault();
      activate(tab.dataset.authTab);
    });
    tab.addEventListener('keydown', event => {
      let next;
      if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
      if (event.key === 'ArrowLeft') next = (index + tabs.length - 1) % tabs.length;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = tabs.length - 1;
      if (next === undefined) return;
      event.preventDefault();
      activate(tabs[next].dataset.authTab, true);
    });
  });
  document.querySelectorAll('[data-auth-switch]').forEach(link => {
    link.addEventListener('click', event => {
      if (!ordinaryClick(event)) return;
      event.preventDefault();
      activate(link.dataset.authSwitch, true);
    });
  });
  const resend = root.querySelector('[data-reader-resend]');
  if (resend) {
    const button = resend.querySelector('button');
    const time = resend.querySelector('[data-reader-resend-time]');
    const deadline = Date.now() + Number(resend.dataset.readerResend) * 1000;
    function tick() {
      const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
      button.disabled = remaining > 0;
      time.textContent = remaining ? `Available in ${remaining}s` : '';
      if (remaining) window.setTimeout(tick, 1000);
    }
    tick();
  }
})();
