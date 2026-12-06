(() => {
  const nativeActions = new Map();
  const pending = new WeakMap();

  function start(button) {
    if (!button) return () => {};
    let state = pending.get(button);
    if (!state) {
      state = {count: 0, original: button.getAttribute('aria-busy')};
      pending.set(button, state);
    }
    state.count += 1;
    button.setAttribute('aria-busy', 'true');
    let finished = false;
    return () => {
      if (finished) return;
      finished = true;
      if (--state.count > 0) return;
      pending.delete(button);
      if (state.original === null) button.removeAttribute('aria-busy');
      else button.setAttribute('aria-busy', state.original);
    };
  }

  function trackNative(action, button, releaseAfter = 0) {
    const stop = start(button);
    const release = () => {
      clearTimeout(timer);
      stop();
      nativeActions.delete(action);
    };
    // Some links return files and leave the original document visible.
    const timer = releaseAfter ? setTimeout(release, releaseAfter) : 0;
    nativeActions.set(action, release);
  }

  window.DocoDiveBusy = { start };

  window.addEventListener('submit', event => {
    const form = event.target;
    if (event.defaultPrevented || form.method === 'dialog' || form.target && form.target !== '_self') return;
    if (nativeActions.has(form)) {
      event.preventDefault();
      return;
    }
    // Leave native submitters enabled so their name/value is included in the request.
    const button = event.submitter || Array.from(form.elements).find(control =>
      control.matches('button, input') && control.type === 'submit' && !control.disabled);
    trackNative(form, button);
  });

  window.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest?.('a[href]');
    if (!link || ![...link.classList].some(name => name === 'btn' || name.endsWith('-button'))) return;
    if (link.matches('[download], [data-no-action-loading], [data-bs-toggle], [role="tab"]') || link.target && link.target !== '_self') return;
    const url = new URL(link.href);
    if (url.origin !== location.origin || (url.hash && url.pathname === location.pathname && url.search === location.search)) return;
    if (nativeActions.has(link)) {
      event.preventDefault();
      return;
    }
    trackNative(link, link, 10000);
  });

  window.addEventListener('pageshow', () => {
    nativeActions.forEach(stop => stop());
  });
})();
