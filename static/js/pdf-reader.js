/* Verify the authenticated PDF endpoint before handing it to the browser viewer. */
(() => {
  'use strict';
  const frame = document.getElementById('pdfIframe');
  if (!frame) return;
  const container = document.getElementById('readerContainer');
  const loading = document.getElementById('readerLoading');
  const panel = document.getElementById('readerStatus');
  const message = document.getElementById('readerMessage');
  const retry = document.getElementById('readerRetry');
  const signin = document.getElementById('readerSignin');
  const direct = document.getElementById('readerDirect');
  const fullscreen = document.getElementById('readerFullscreen');
  let phase = 'idle';
  let viewerTimer;

  function setBusy(busy) {
    loading.hidden = !busy;
    container.setAttribute('aria-busy', String(busy));
    fullscreen.disabled = phase !== 'ready';
  }

  function fail(text, needsLogin = false, offerDirect = false) {
    phase = 'failed';
    window.clearTimeout(viewerTimer);
    frame.hidden = true;
    frame.removeAttribute('src');
    message.textContent = text;
    panel.hidden = false;
    direct.hidden = !offerDirect;
    retry.hidden = false;
    signin.hidden = !needsLogin;
    signin.href = '/user/login?next=' + encodeURIComponent(location.pathname + location.search);
    setBusy(false);
  }

  async function load() {
    if (phase === 'checking' || phase === 'opening') return;
    phase = 'checking';
    frame.hidden = panel.hidden = direct.hidden = retry.hidden = signin.hidden = true;
    frame.removeAttribute('src');
    setBusy(true);
    let checkTimer;
    try {
      const url = new URL(frame.dataset.pdfUrl, location.href);
      if (url.origin !== location.origin || url.search || url.hash || !/^\/book\/(?:[^/]+\/)?\d+\/pdf$/.test(url.pathname)) {
        throw new Error('Invalid PDF endpoint');
      }
      const controller = new AbortController();
      checkTimer = window.setTimeout(() => controller.abort(), 40000);
      const response = await fetch(url.href, {
        method: 'HEAD', credentials: 'same-origin', cache: 'no-store', redirect: 'error',
        headers: {'X-Requested-With': 'XMLHttpRequest'}, signal: controller.signal
      });
      const type = (response.headers.get('Content-Type') || '').split(';')[0].trim().toLowerCase();
      if (response.status === 401 || response.status === 403) {
        fail('Please sign in again to read this book.', true);
      } else if (response.status === 404) {
        fail('This PDF file is unavailable. Try another book or contact support.');
      } else if (response.status === 503) {
        fail('Book storage is temporarily unavailable. Please retry in a moment.');
      } else if (!response.ok || response.redirected || response.type === 'opaqueredirect' || type !== 'application/pdf') {
        fail('The server did not return a PDF. Please retry or contact support.');
      } else {
        phase = 'opening';
        viewerTimer = window.setTimeout(() => {
          if (phase === 'opening') fail('The PDF viewer is taking too long. Try again or open the PDF in a new tab.', false, true);
        }, 40000);
        frame.setAttribute('src', url.pathname);
        frame.hidden = false;
        direct.hidden = false;
      }
    } catch (error) {
      fail('We could not open this PDF. Check your connection and try again.');
    } finally {
      window.clearTimeout(checkTimer);
    }
  }

  retry.addEventListener('click', load);
  frame.addEventListener('load', () => {
    if (phase !== 'opening' || !frame.getAttribute('src')) return;
    window.clearTimeout(viewerTimer);
    phase = 'ready';
    setBusy(false);
  });
  frame.addEventListener('error', () => {
    if (phase === 'opening' || phase === 'ready') {
      fail('The PDF viewer could not load. Try again or open the PDF in a new tab.', false, true);
    }
  });
  fullscreen.addEventListener('click', () => {
    if (phase !== 'ready') return;
    if (document.fullscreenElement) document.exitFullscreen?.().catch(() => {});
    else frame.requestFullscreen?.().catch(() => {});
  });
  load();
})();
