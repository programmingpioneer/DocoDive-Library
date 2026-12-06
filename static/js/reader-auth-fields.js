(() => {
  'use strict';

  document.querySelectorAll('[data-auth-password]').forEach(button => {
    const input = document.getElementById(button.dataset.authPassword);
    if (!input) return;
    const showIcon = button.querySelector('[data-eye-open]');
    const hideIcon = button.querySelector('[data-eye-closed]');
    const label = button.dataset.passwordLabel || 'password';

    function setVisible(visible) {
      input.type = visible ? 'text' : 'password';
      button.setAttribute('aria-pressed', String(visible));
      button.setAttribute('aria-label', `${visible ? 'Hide' : 'Show'} ${label}`);
      showIcon.hidden = visible;
      hideIcon.hidden = !visible;
    }

    button.hidden = false;
    button.addEventListener('click', () => setVisible(input.type === 'password'));
    input.form?.addEventListener('reset', () => setVisible(false));
    input.addEventListener('auth-hide-password', () => setVisible(false));
  });

  document.querySelectorAll('[data-auth-new-password]').forEach(field => {
    const input = field.querySelector('input[autocomplete="new-password"]');
    const meter = field.querySelector('[data-auth-strength]');
    const status = meter?.querySelector('[data-auth-strength-text]');
    const suggest = field.querySelector('[data-auth-suggest]');
    if (!input || !status) return;

    function updateStrength() {
      const length = Array.from(input.value).length;
      let level = 'empty';
      let label = '';
      if (length && length < input.minLength) {
        level = 'short';
        label = 'Too short';
      } else if (length) {
        const diverse = new Set(input.value.toLowerCase()).size >= 8;
        level = length >= 20 && diverse ? 'strong' : 'fair';
        label = level === 'strong' ? 'Strength: strong' : 'Strength: fair';
      }
      meter.dataset.level = level;
      meter.hidden = !length;
      if (status.textContent !== label) status.textContent = label;
    }

    input.addEventListener('input', updateStrength);
    input.addEventListener('change', updateStrength);
    input.form?.addEventListener('reset', () => requestAnimationFrame(updateStrength));
    window.addEventListener('pageshow', updateStrength);
    updateStrength();

    if (suggest && window.isSecureContext && window.crypto?.getRandomValues) {
      suggest.hidden = false;
      suggest.addEventListener('click', () => {
        const bytes = window.crypto.getRandomValues(new Uint8Array(24));
        input.value = btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_');
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.focus();
      });
    }
  });
})();
