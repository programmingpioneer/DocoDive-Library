/* Small shared helpers, independent of third-party animation libraries. */
window.escapeHTML = value => String(value == null ? '' : value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
window.safeURL = value => { try { const url=new URL(String(value||''),location.href); return ['https:','http:'].includes(url.protocol) ? escapeHTML(url.href) : ''; } catch (_) { return ''; } };
document.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('main img').forEach(image=>{image.decoding='async';if(!image.hasAttribute('loading')&&image.getBoundingClientRect().top>innerHeight)image.loading='lazy';});
  document.querySelectorAll('.ab-toolbar input[name=q]').forEach(e=>e.setAttribute('aria-label','Search books'));
  document.querySelectorAll('.ab-toolbar select[name=sort]').forEach(e=>e.setAttribute('aria-label','Sort books'));
});

// One preview for Home, the books catalogue and learning hubs.
let sharedPreviewRevision = 0;
let cancelSharedPreviewRequest;
const sharedPreviewScrollControllers = new WeakMap();
document.addEventListener('click',event=>{
  const button=event.target.closest('.shared-preview-trigger');
  if(button){event.preventDefault();window.openBookModal(button.dataset.bookId,button);}
});

// One native popup, inside an open preview's focus trap when there is one.
(() => {
  let popup, state, revision = 0;
  const watchedContainers = new WeakSet();
  const make = (tag, className, text) => {
    const element = document.createElement(tag);
    element.className = className || '';
    if (text != null) element.textContent = text;
    return element;
  };
  const close = () => { if (popup?.dialog.open) popup.dialog.close(); };
  window.closeBookQr = close;
  function loadImage() {
    const current = ++revision;
    const image = make('img', 'book-qr-image');
    image.alt = 'QR code to open ' + (state.title || 'this book');
    image.width = 232; image.height = 232; image.hidden = true;
    popup.dialog.setAttribute('aria-busy', 'true');
    popup.status.textContent = 'Loading QR code…';
    popup.retry.hidden = true;
    const ownsImage = () => current === revision && popup.dialog.open;
    image.addEventListener('load', () => {
      if (!ownsImage()) return;
      image.hidden = false;
      popup.status.textContent = 'Scan with your phone camera to open this book.';
      popup.dialog.setAttribute('aria-busy', 'false');
    });
    image.addEventListener('error', () => {
      if (!ownsImage()) return;
      popup.status.textContent = 'Unable to load the QR code. Please try again.';
      popup.retry.hidden = false;
      popup.dialog.setAttribute('aria-busy', 'false');
    });
    popup.frame.replaceChildren(image);
    image.src = '/book/' + state.id + '/qr';
  }
  function createPopup() {
    const dialog = make('dialog', 'book-qr-dialog');
    dialog.id = 'book-qr-dialog';
    dialog.setAttribute('aria-labelledby', 'book-qr-heading');
    dialog.setAttribute('aria-describedby', 'book-qr-book-title book-qr-status');
    const card = make('div', 'book-qr-card');
    const closeButton = make('button', 'book-qr-close', '×');
    closeButton.type = 'button'; closeButton.setAttribute('aria-label', 'Close QR code');
    const heading = make('h2', 'book-qr-heading', 'Open on your phone'); heading.id = 'book-qr-heading';
    const title = make('p', 'book-qr-book-title'); title.id = 'book-qr-book-title';
    const frame = make('div', 'book-qr-frame');
    const status = make('p', 'book-qr-status'); status.id = 'book-qr-status';
    status.setAttribute('role', 'status'); status.setAttribute('aria-live', 'polite');
    const retry = make('button', 'btn btn-outline-primary book-qr-retry', 'Try again'); retry.type = 'button'; retry.hidden = true;
    closeButton.addEventListener('click', close); retry.addEventListener('click', loadImage);
    dialog.addEventListener('keydown', event => {
      if (event.key !== 'Escape') return;
      event.preventDefault(); event.stopPropagation(); close();
    });
    dialog.addEventListener('cancel', event => { event.preventDefault(); close(); });
    dialog.addEventListener('click', event => { if (event.target === dialog) close(); });
    dialog.addEventListener('close', () => {
      if (dialog.open) return; // An earlier close event may arrive after another book opens.
      revision += 1;
      const opener = state?.opener; state = null;
      if (opener?.isConnected) opener.focus({preventScroll:true});
    });
    card.append(closeButton, heading, title, frame, status, retry); dialog.append(card);
    return {dialog, title, frame, status, retry, closeButton};
  }
  window.openBookQr = (id, options = {}) => {
    if (!/^\d+$/.test(String(id))) return false;
    popup ||= createPopup();
    const container = options.container || document.body;
    if (popup.dialog.open && popup.dialog.parentElement !== container) close();
    if (popup.dialog.parentElement !== container) container.append(popup.dialog);
    if (options.container && !watchedContainers.has(container)) {
      container.addEventListener('hide.bs.modal', () => { if (popup.dialog.parentElement === container) close(); });
      watchedContainers.add(container);
    }
    state = {id:String(id), title:options.title || 'This book', opener:options.opener || document.activeElement};
    popup.title.textContent = state.title;
    if (!popup.dialog.open) popup.dialog.showModal();
    loadImage(); popup.closeButton.focus({preventScroll:true});
    return true;
  };
})();

function sharedPreviewScrollController(modal, body) {
  if (sharedPreviewScrollControllers.has(modal)) return sharedPreviewScrollControllers.get(modal);
  const controls = modal.querySelector('.shared-preview-scroll-controls');
  if (!controls) return null;
  const up = controls.querySelector('[data-preview-scroll="up"]');
  const down = controls.querySelector('[data-preview-scroll="down"]');
  const refresh = () => {
    const focused = document.activeElement;
    // Check whether the content would fit if the scroll controls gave back their space.
    const needsControls = body.scrollHeight > body.clientHeight + controls.offsetHeight + 1;
    controls.hidden = !needsControls;
    const maximum = Math.max(0, body.scrollHeight - body.clientHeight);
    up.disabled = !needsControls || body.scrollTop <= 1;
    down.disabled = !needsControls || body.scrollTop >= maximum - 1;
    if ((focused === up && up.disabled) || (focused === down && down.disabled)) {
      body.focus({preventScroll:true});
    }
  };
  const step = direction => {
    const maximum = Math.max(0, body.scrollHeight - body.clientHeight);
    body.scrollTo({top:Math.max(0, Math.min(maximum, body.scrollTop + direction * Math.max(160, body.clientHeight * .7))),
      behavior:window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  };
  up.addEventListener('click', () => step(-1));
  down.addEventListener('click', () => step(1));
  body.addEventListener('scroll', refresh, {passive:true});
  body.addEventListener('load', refresh, true);
  modal.addEventListener('shown.bs.modal', refresh);
  window.addEventListener('resize', refresh);
  const observer = window.ResizeObserver ? new window.ResizeObserver(refresh) : null;
  observer?.observe(body);
  let content;
  const controller = {opener:null, refresh() {
    if (content !== body.firstElementChild) {
      if (content) observer?.unobserve(content);
      content = body.firstElementChild;
      if (content) observer?.observe(content);
    }
    refresh();
  }};
  modal.addEventListener('hidden.bs.modal', () => {
    if (controller.opener?.isConnected) controller.opener.focus({preventScroll:true});
  });
  sharedPreviewScrollControllers.set(modal, controller);
  return controller;
}

function renderSharedBookPreview(body, book, id, requestRevision) {
  const make = (tag, className, text) => {
    const element = document.createElement(tag);
    element.className = className || '';
    if (text != null) element.textContent = text;
    return element;
  };
  // Only repository-owned SVG paths enter this markup; API text uses textContent.
  const glyph = name => {
    const paths = {
      download:'<path d="M12 3v12m-4-4 4 4 4-4M4 16v4h16v-4"/>',
      read:'<path d="M12 5v15M3 4.5C6 3.5 9 4 12 5c3-1 6-1.5 9-.5v15c-3-1-6-.5-9 .5-3-1-6-1.5-9-.5Z"/>',
      qr:'<path d="M3 3h6v6H3ZM15 3h6v6h-6ZM3 15h6v6H3ZM15 15h2v2h-2ZM19 15h2v6h-6v-2"/>',
      share:'<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m9 10 6-4m-6 8 6 4"/>',
      favorite:'<path d="m12 3 9 5-9 5-9-5 9-5Zm-9 9 9 5 9-5m-18 4 9 5 9-5"/>',
      bolt:'<path d="m13 2-9 12h7l-1 8 10-12h-7l1-8Z"/>',
      info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/>',
      star:'<path d="m12 3 2.8 5.7 6.3.9-4.6 4.5 1.1 6.3-5.6-3-5.6 3 1.1-6.3-4.6-4.5 6.3-.9Z"/>',
      file:'<path d="M6 3h8l4 4v14H6zm8 0v5h4M9 12h6m-6 4h6"/>',
      calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v5m10-5v5M3 10h18"/>',
      globe:'<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
      check:'<path d="m5 12 4 4L19 6"/>',
      lock:'<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V6a4 4 0 0 1 8 0v4M12 14v3"/>'
    };
    const icon = make('span','shared-preview-glyph');
    icon.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'+(paths[name]||paths.read)+'</svg>';
    return icon;
  };
  const labelAction = (element,name,label) => {element.replaceChildren(glyph(name),make('span','',label));return element;};
  const bookPath = '/book/' + encodeURIComponent(book.slug || id) + '/' + id;
  const current = () => requestRevision === sharedPreviewRevision;
  const csrfHeaders = () => ({'X-Requested-With':'XMLHttpRequest',
    'X-CSRF-Token':document.querySelector('meta[name="csrf-token"]')?.content || ''});
  const gate = event => {
    if (!current()) { event.preventDefault(); return false; }
    if (book.is_logged_in) return true;
    event.preventDefault();
    if (window.showAuthModal) {
      const showAuth = () => { if (current()) window.showAuthModal(location.href); };
      const modal = document.getElementById('shared-book-preview');
      const preview = modal && window.bootstrap?.Modal.getInstance?.(modal);
      if (preview && modal.classList.contains('show')) {
        modal.addEventListener('hidden.bs.modal', showAuth, {once:true});
        if(modal.dataset.previewEntering==='true')
          modal.addEventListener('shown.bs.modal',()=>{if(current())preview.hide();},{once:true});
        else preview.hide();
      } else showAuth();
    } else location.href = '/user/login?next=' + encodeURIComponent(location.pathname + location.search);
    return false;
  };
  const layout = make('div', 'shared-preview-layout');
  const cover = make('div', 'shared-preview-cover');
  let coverURL = '';
  try {
    if (book.image_url && book.image_url !== 'None') {
      const url = new URL(String(book.image_url), location.href);
      if (['http:', 'https:'].includes(url.protocol)) coverURL = url.href;
    }
  } catch (_) {}
  const showCoverFallback = () => {
    cover.className = 'shared-preview-cover';
    cover.replaceChildren(make('span', 'shared-preview-monogram', (book.title || 'Book').slice(0,2).toUpperCase()),
      make('span', 'shared-preview-cover-title', book.title || 'Book'));
  };
  if (coverURL) {
    cover.className += ' shared-preview-cover-image';
    const image = make('img');
    image.addEventListener('error', showCoverFallback, {once:true});
    image.alt = 'Cover of ' + (book.title || 'this book');
    image.src = coverURL;
    image.decoding = 'async';
    cover.append(image);
  } else showCoverFallback();

  const content = make('div', 'shared-preview-content');
  const metadata = make('div', 'shared-preview-meta');
  if (book.level) metadata.append(make('span', 'shared-preview-badge shared-preview-category', book.level));
  if (book.subject && book.subject.toLowerCase() !== String(book.level || '').toLowerCase()) {
    metadata.append(make('span', 'shared-preview-badge', book.subject));
  }
  if (book.language) {
    const language = make('span', 'shared-preview-badge shared-preview-language');
    language.append(glyph('globe'), make('span', '', book.language));
    metadata.append(language);
  }
  const author = make('p', 'shared-preview-author', 'By ');
  author.append(make('span', '', book.author || 'Unknown author'));
  content.append(make('h3', 'shared-preview-book-title', book.title || 'Untitled book'), author, metadata);

  const score = Number(book.average_rating);
  const reviewCount = Number(book.review_count);
  if (reviewCount > 0 && score >= 1 && score <= 5) {
    const rating = make('p', 'shared-preview-rating-line');
    const stars = make('span', 'shared-preview-stars');
    stars.ariaHidden = 'true';
    for (let i=1; i<=5; i++) {
      const star = glyph('star');
      if (score >= i) star.className += ' is-filled';
      else if (score > i-1) star.className += ' is-partial';
      stars.append(star);
    }
    rating.append(stars, make('strong', '', score.toFixed(1)), make('span', '', '(' +
      reviewCount.toLocaleString() + ' ' + (reviewCount === 1 ? 'review' : 'reviews') + ')'));
    content.append(rating);
  }
  const description = String(book.description || book.about_text || '').trim();
  const concise = description.length > 380 ? description.slice(0, 378).replace(/\s+\S*$/, '') + '…' : description;
  content.append(make('p', 'shared-preview-description', concise || 'No description available.'));
  const facts = make('dl', 'shared-preview-publication');
  facts.ariaLabel = 'PDF facts';
  for (const [label, value, icon] of [
    ['Pages', book.page_count, 'file'], ['Size', book.display_file_size, 'download'],
    ['Language', book.language, 'globe'], ['Format', book.file_format, 'calendar'],
  ]) {
    const fact = make('div');
    fact.append(glyph(icon), make('dt', '', label), make('dd', '', value || 'Not recorded'));
    facts.append(fact);
  }
  content.append(facts);

  const lower = make('div', 'shared-preview-lower');
  const titled = (panel, icon, text) => {
    const title = make('h4', 'shared-preview-panel-title');
    title.append(glyph(icon), make('span', '', text));
    panel.append(title);
  };
  const highlights = make('section', 'shared-preview-highlights');
  titled(highlights, 'check', 'Why read this book?');
  const topics = Array.isArray(book.keywords) ? book.keywords.filter(value => typeof value === 'string' && value.trim()) : [];
  const points = [...new Set([book.subject, ...topics].filter(Boolean))].slice(0, 3);
  if (points.length) {
    const list = make('ul', 'shared-preview-highlight-list');
    for (const point of points) {
      const item = make('li');
      item.append(glyph('check'), make('span', '', point));
      list.append(item);
    }
    highlights.append(list);
  } else if (book.about_text && book.about_text !== concise) {
    highlights.append(make('p', '', String(book.about_text).slice(0,240)));
  } else {
    highlights.append(make('p', '', 'Book highlights are not recorded.'));
  }
  if (typeof book.level === 'string' && book.level.trim()) {
    const subjectSlug = book.level.trim().toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'');
    if (subjectSlug) {
      const hub = make('a', 'shared-preview-learning', book.level + ' Learning Hub →');
      hub.href = '/learn/' + encodeURIComponent(subjectSlug);
      highlights.append(hub);
    }
  }

  const actions = make('section', 'shared-preview-actions');
  titled(actions, 'bolt', 'Quick Actions');
  const tiles = make('div', 'shared-preview-tiles');
  const mainActions = make('div', 'shared-preview-main-actions');
  const actionLink = (name, label, path, className, requiresSignIn = true) => {
    const link = make('a', 'btn shared-preview-' + name + ' ' + className);
    labelAction(link,name,label);
    link.href = path;
    if (requiresSignIn) link.onclick = event => gate(event);
    return link;
  };
  const read = actionLink('read', 'Read Online', '/book/' + id + '/read', 'btn-primary');
  read.target = '_blank'; read.rel = 'noopener';
  const details = actionLink('info', 'View Details', bookPath, 'btn-outline-primary', false);
  mainActions.append(read, details, actionLink('download', 'Download', '/book/' + id + '/download', 'btn-outline-primary'));
  const qr = make('button', 'btn btn-outline-secondary shared-preview-tile shared-preview-qr');
  labelAction(qr,'qr','QR Code'); qr.type = 'button'; qr.ariaHasPopup = 'dialog';
  qr.onclick = event => {
    event.preventDefault();
    if (gate(event)) window.openBookQr(id, {title:book.title, opener:qr, container:document.getElementById('shared-book-preview')});
  };
  tiles.append(qr);
  const feedback = make('p', 'shared-preview-feedback'); feedback.role = 'status';
  const confirmedMutation = async (response, event, failureMessage) => {
    if (!current()) return false;
    let loginRedirect = false;
    try { loginRedirect = response.redirected && new URL(response.url, location.href).pathname === '/user/login'; } catch (_) {}
    if (response.status === 401 || loginRedirect) {
      book.is_logged_in = false;
      feedback.textContent = 'Your session expired. Sign in to try again.';
      gate(event); return false;
    }
    if (!response.ok || response.redirected) throw Error(failureMessage);
    let result;
    try { result = await response.json(); } catch (_) { throw Error(failureMessage); }
    if (!current()) return false;
    if (!result || result.success !== true) throw Error(failureMessage);
    return result;
  };
  const share = make('button', 'btn btn-outline-secondary shared-preview-tile shared-preview-share');
  labelAction(share,'share','Share');
  share.type = 'button';
  share.onclick = async event => {
    if (!gate(event)) return;
    const url = new URL(bookPath, location.href).href;
    try {
      if (navigator.share) await navigator.share({title:book.title || 'Book', url});
      else if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(url);
        if (current()) feedback.textContent = 'Book link copied.';
      } else if (current()) feedback.textContent = 'Open book details to copy the link from your address bar.';
    } catch (error) {
      if (current() && error.name !== 'AbortError') feedback.textContent = 'Unable to share. Open book details to copy the link.';
    }
  };
  tiles.append(share);
  {
    let favorited = Boolean(book.is_favorite);
    const favorite = make('button', 'btn btn-outline-secondary shared-preview-tile shared-preview-favorite');
    labelAction(favorite,'favorite',favorited ? 'Saved to Library' : 'Add to Library');
    favorite.type = 'button'; favorite.ariaPressed = String(favorited);
    favorite.onclick = async event => {
      if (!gate(event)) return;
      const hadFocus = document.activeElement === favorite;
      event.preventDefault(); favorite.disabled = true;
      const stop = window.DocoDiveBusy?.start(favorite);
      try {
        const response = await fetch('/user/favorite/' + id, {method:'POST', headers:csrfHeaders()});
        const result = await confirmedMutation(response, event, 'Unable to update your favorites. Please try again.');
        if (!result) return;
        favorited = typeof result.favorite === 'boolean' ? result.favorite : !favorited;
        favorite.ariaPressed = String(favorited);
        if (typeof window.CustomEvent === 'function') document.dispatchEvent(new window.CustomEvent('docodive:favorite', {detail: {id, favorite: favorited}}));
        labelAction(favorite,'favorite',favorited ? 'Saved to Library' : 'Add to Library');
        feedback.textContent = favorited ? 'Saved to your favorites.' : 'Removed from your favorites.';
      } catch (error) { if (current()) feedback.textContent = error.message; }
      finally {
        stop?.();
        if (current()) {
          favorite.disabled = false;
          if (hadFocus && [document.body, body, document.getElementById('shared-book-preview')].includes(document.activeElement)) {
            favorite.focus();
          }
        }
      }
    };
    tiles.append(favorite);
  }
  actions.append(tiles, mainActions, feedback);
  const notice = make('p', 'shared-preview-notice');
  const reviews = make('a', '', 'Read or write a review');
  reviews.href = bookPath + '#reviews';
  notice.append(glyph('info'), make('span', '', 'This is a quick preview. Read online, view the full details or download the book.'), reviews);
  lower.append(highlights, actions);
  layout.append(cover, content, lower, notice);
  body.append(layout);
}
window.openBookModal = async function (id, opener) {
  if (!/^\d+$/.test(String(id))) return;
  window.closeBookQr();
  if (!window.bootstrap?.Modal) { location.href='/book/'+id; return; }
  let modal=document.getElementById('shared-book-preview');
  if (!modal) {
    modal=document.createElement('div'); modal.id='shared-book-preview';modal.className='modal';modal.tabIndex=-1;
    modal.setAttribute('aria-labelledby','shared-preview-title');
    modal.innerHTML=`<div class="modal-dialog modal-dialog-centered modal-lg modal-dialog-scrollable"><div class="modal-content">
      <div class="modal-header"><h2 class="modal-title h5" id="shared-preview-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M12 5v15M3 4.5C6 3.5 9 4 12 5c3-1 6-1.5 9-.5v15c-3-1-6-1.5-9 .5-3-1-6-1.5-9-.5Z"/></svg> Book Quick Preview</h2>
      <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close book preview"></button></div>
      <div class="modal-body" id="shared-preview-body" tabindex="0" role="region" aria-label="Book preview content"></div>
      <div class="shared-preview-scroll-controls" role="group" aria-label="Scroll book preview" hidden>
        <button type="button" class="shared-preview-scroll-button" data-preview-scroll="up" aria-controls="shared-preview-body" aria-label="Scroll preview up" title="Scroll preview up" disabled><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 15 6-6 6 6"/></svg></button>
        <button type="button" class="shared-preview-scroll-button" data-preview-scroll="down" aria-controls="shared-preview-body" aria-label="Scroll preview down" title="Scroll preview down" disabled><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button>
      </div>
      </div></div>`;
    document.body.append(modal);
  }
  if(!modal.dataset.previewLifecycleBound){
    modal.dataset.previewLifecycleBound='true';
    modal.addEventListener('show.bs.modal',()=>{modal.dataset.previewEntering='true';});
    modal.addEventListener('shown.bs.modal',()=>{modal.dataset.previewEntering='false';});
    modal.addEventListener('hidden.bs.modal', () => {
      modal.dataset.previewOpen = 'false';
      if (!cancelSharedPreviewRequest) return;
      sharedPreviewRevision += 1;
      cancelSharedPreviewRequest(true);
      cancelSharedPreviewRequest = null;
    });
  }
  modal.dataset.previewOpen='true';
  const requestRevision=++sharedPreviewRevision;
  cancelSharedPreviewRequest?.();
  const stopTrigger = window.DocoDiveBusy?.start(opener);
  const body=modal.querySelector('.modal-body');
  const scrollController=sharedPreviewScrollController(modal,body);
  if(scrollController)scrollController.opener=opener||document.activeElement;
  body.scrollTop=0; body.ariaBusy='true';
  const stopLoading=window.DocoDiveLoading?window.DocoDiveLoading.fill(body,{layout:'book-preview'}):()=>{};
  if(!window.DocoDiveLoading)body.textContent='Loading book…';
  bootstrap.Modal.getOrCreateInstance(modal).show();
  modal.dataset.bookId=String(id);
  const request = window.AbortController ? new window.AbortController() : null;
  const timeout = request && window.setTimeout(() => request.abort(), 20000);
  cancelSharedPreviewRequest = clearLoading => {
    request?.abort();
    stopTrigger?.();
    if (clearLoading) { stopLoading(); body.ariaBusy = 'false'; }
  };
  try {
    const response=await fetch('/api/book/'+id, {signal:request?.signal});
    if(!response.ok)throw Error('Unable to load this book.');
    const book=await response.json();
    if(requestRevision!==sharedPreviewRevision)return;
    body.replaceChildren();
    renderSharedBookPreview(body, book, String(id), requestRevision);
  } catch (error) {
    if (requestRevision !== sharedPreviewRevision) return;
    const panel = document.createElement('div');
    panel.className = 'shared-preview-error';
    const message = document.createElement('p');
    message.setAttribute?.('role', 'status');
    message.textContent = error.name === 'AbortError' ? 'The book preview took too long to load.' : error.message || 'Unable to load this book.';
    const retry = document.createElement('button');
    retry.type = 'button';
    retry.className = 'btn btn-outline-primary rounded-pill';
    retry.textContent = 'Try again';
    retry.addEventListener('click', () => { body.focus?.(); window.openBookModal(id, opener); });
    panel.append(message, retry);
    body.replaceChildren(panel);
  } finally {
    if (timeout) window.clearTimeout(timeout);
    stopTrigger?.();
    if (requestRevision === sharedPreviewRevision) {
      cancelSharedPreviewRequest = null;
      stopLoading();
      body.ariaBusy = 'false';
      scrollController?.refresh();
    }
  }
};

document.addEventListener('DOMContentLoaded',()=>{
  if(!document.body.hasAttribute('data-public-site'))return;
  const banner=document.createElement('div');banner.className='connection-banner';banner.role='status';banner.hidden=navigator.onLine;banner.textContent='You are offline. Reconnect before submitting changes.';document.body.prepend(banner);
  window.addEventListener('online',()=>{banner.hidden=true;});window.addEventListener('offline',()=>{banner.hidden=false;});
  document.addEventListener('submit',async event=>{
    const form=event.target;if(!form.matches('form[data-confirm]')||form.dataset.confirmed||event.submitter?.hasAttribute('data-confirm-skip'))return;
    event.preventDefault();
    if(form.dataset.confirming)return;
    if(!navigator.onLine){window.toast?.error('You are offline. Reconnect and retry.');return;}
    form.dataset.confirming='true';
    const approved=window.toast?await toast.confirm(form.dataset.confirm,{type:'danger',confirmText:form.dataset.confirmLabel}):window.confirm(form.dataset.confirm);
    delete form.dataset.confirming;
    if(approved){form.dataset.confirmed='true';form.requestSubmit(event.submitter);}
  });
});
