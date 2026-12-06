/* Local image recovery. Capture errors before legacy inline handlers; never retry a fallback. */
(() => {
  'use strict';
  const source = document.currentScript && document.currentScript.src;
  const base = source ? new URL('../images/', source) : new URL('/static/images/', location.href);
  const coverFallback = new URL('book-cover-fallback.svg', base).href;
  const avatarFallback = new URL('avatar-fallback.svg', base).href;
  const coverSelector = '.flat-book-cover,.book-detail-cover,.book-of-day-cover,.suggestion-img,[data-image-kind="book"],.book-cover-outer img,.shared-preview-cover img,#modalBookContent img[alt*="Cover"],#modalBookContent img[alt*="cover"]';
  const avatarSelector = '#navbarAvatar,img[class*="avatar"],img[class*="profile-pic"],img.rounded-circle,.studio-member-avatar img,.studio-avatar img,[data-image-kind="avatar"]';
  function kind(img) {
    if (img.matches(coverSelector)) return 'book';
    if (img.matches(avatarSelector)) return 'avatar';
    return null;
  }
  function recover(img, event) {
    if (!(img instanceof HTMLImageElement)) return;
    const type = kind(img);
    if (!type) return;
    if (event) event.stopImmediatePropagation();
    if (img.dataset.fallbackApplied) {
      // A missing local file must not generate a recursive request loop.
      img.dataset.fallbackFailed = 'true';
      img.style.visibility = 'hidden';
      return;
    }
    img.dataset.fallbackApplied = type;
    img.onerror = null;
    img.removeAttribute('onerror');
    img.removeAttribute('srcset');
    img.hidden = false;
    img.style.removeProperty('display');
    img.style.removeProperty('visibility');
    img.src = type === 'book' ? coverFallback : avatarFallback;
  }
  function inspect(img) {
    if (!kind(img)) return;
    // Existing CSS dimensions remain authoritative, including small circular avatars.
    if (!img.hasAttribute('width') && !img.hasAttribute('height')) {
      img.width = kind(img) === 'book' ? 240 : 96;
      img.height = kind(img) === 'book' ? 180 : 96;
    }
    if (img.complete && img.naturalWidth === 0 && img.getAttribute('src')) recover(img);
  }
  function scan(node) {
    if (node.nodeType !== 1) return;
    if (node.matches('img')) inspect(node);
    node.querySelectorAll('img').forEach(inspect);
  }
  document.addEventListener('error', event => recover(event.target, event), true);
  function start() {
    scan(document.body);
    new MutationObserver(records => records.forEach(record => {
      if (record.type === 'childList') record.addedNodes.forEach(scan);
    })).observe(document.body, {childList: true, subtree: true});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once:true});
  else start();
})();
