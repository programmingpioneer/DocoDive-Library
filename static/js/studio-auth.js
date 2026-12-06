/* Presentation only. Authentication and verification remain server-side. */
(() => {
  'use strict';
  document.querySelectorAll('[data-password-toggle]').forEach(button => {
    const field = document.getElementById(button.dataset.passwordToggle);
    if (!field) return;
    button.addEventListener('click', () => {
      const reveal = field.type === 'password';
      field.type = reveal ? 'text' : 'password';
      button.setAttribute('aria-pressed', String(reveal));
      button.setAttribute('aria-label', reveal ? 'Hide password' : 'Show password');
      button.querySelector('[data-eye-open]').hidden = reveal;
      button.querySelector('[data-eye-closed]').hidden = !reveal;
    });
    button.hidden = false;
  });
})();
