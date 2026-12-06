/* Visible, focused, nonidle signals only; server measures and caps elapsed time. */
(() => {
  'use strict';
  const endpoint = document.body.dataset.teamHeartbeat;
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content || '';
  const status = document.getElementById('team-session-status');
  let lastInput = 0;
  let inFlight = false;
  let stopped = false;
  const notify = (message, tone) => document.dispatchEvent(new CustomEvent('workspace-notice', { detail: { message, tone } }));
  // A monotonic wall-clock sequence survives navigation and avoids double counting
  // simultaneous tabs. The server rejects stale/replayed sequence numbers.
  let sequence = Math.floor(Date.now() / 1000);
  const noteInput = event => { if (event.isTrusted) lastInput = Date.now(); };
  ['pointerdown', 'keydown', 'scroll', 'touchstart'].forEach(name =>
    document.addEventListener(name, noteInput, { passive: true, capture: true }));
  async function pulse() {
    if (!endpoint || inFlight || stopped) return;
    inFlight = true;
    sequence = Math.max(sequence + 1, Math.floor(Date.now() / 1000));
    try {
      const response = await fetch(endpoint, {
        method: 'POST', credentials: 'same-origin', keepalive: true,
        headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
        body: JSON.stringify({ sequence, workspace: document.body.dataset.teamWorkspace || 'team', visible: document.visibilityState === 'visible',
          focused: document.hasFocus(), recent_input: Date.now() - lastInput < 60000 })
      });
      if (response.redirected || response.status === 401 || response.status === 403) {
        stopped = true;
        if (status) status.textContent = 'Your workspace session ended. Sign in again to continue.';
        notify('Your workspace session ended. Sign in again to continue.', 'danger');
      } else if (!response.ok && status) {
        status.textContent = 'Activity could not be saved. Check your connection before continuing.';
      }
    } catch (_) {
      if (status) status.textContent = 'Connection lost. Activity is not being recorded.';
    } finally { inFlight = false; }
  }
  if (endpoint) {
    pulse();
    window.setInterval(pulse, 15000);
    document.addEventListener('visibilitychange', pulse);
    window.addEventListener('blur', pulse);
    window.addEventListener('focus', pulse);
    window.addEventListener('pagehide', pulse);
  }
  function revealSuggestion() {
    const item = document.getElementById(location.hash.slice(1));
    if (item?.matches('details.team-message-card')) item.open = true;
  }
  revealSuggestion();
  window.addEventListener('hashchange', revealSuggestion);
  document.querySelectorAll('[data-team-reply]').forEach(form => {
    form.addEventListener('submit', async event => {
      event.preventDefault();
      const button = form.querySelector('button[type="submit"]');
      const feedback = form.querySelector('[data-reply-status]');
      if (button.disabled || !form.reportValidity()) return;
      const stop = window.DocoDiveBusy?.start(button);
      button.disabled = true;
      feedback.classList.remove('team-error');
      feedback.textContent = 'Publishing your Official reply…';
      try {
        const response = await fetch(form.action, {
          method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
          body: JSON.stringify({ reply: form.elements.reply.value,
            request_key: form.elements.request_key.value })
        });
        const data = await response.json().catch(() => ({}));
        if (response.redirected || !response.ok || !data.success) {
          throw new Error(data.error || 'Unable to publish. Check your session and try again.');
        }
        notify('Official reply published.', 'success');
        const reply = document.createElement('p');
        reply.className = 'team-reply';
        reply.setAttribute('role', 'status');
        reply.textContent = form.elements.reply.value;
        form.replaceWith(reply);
      } catch (error) {
        feedback.textContent = error.message;
        feedback.classList.add('team-error');
        button.disabled = false;
      } finally {
        stop?.();
      }
    });
  });
})();
