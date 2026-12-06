// ================== DOCODIVE MAIN.JS ==================
document.addEventListener('DOMContentLoaded', function () {

  // ================== PASSIVE EVENT LISTENERS ==================
  try {
    (function () {
      var supportsPassive = false;
      try {
        var opts = Object.defineProperty({}, 'passive', {
          get: function () { supportsPassive = true; }
        });
        window.addEventListener('testPassive', null, opts);
        window.removeEventListener('testPassive', null, opts);
      } catch (e) { }
      if (supportsPassive) {
        var originalAddEventListener = EventTarget.prototype.addEventListener;
        EventTarget.prototype.addEventListener = function (type, listener, options) {
          var passiveEvents = ['scroll', 'touchstart', 'touchend', 'touchmove', 'wheel'];
          if (passiveEvents.indexOf(type) !== -1 && typeof options !== 'object') {
            options = { passive: true };
          } else if (passiveEvents.indexOf(type) !== -1 && typeof options === 'object' && options.passive === undefined) {
            options.passive = true;
          }
          originalAddEventListener.call(this, type, listener, options);
        };
      }
    })();
  } catch (e) { console.warn('Passive listeners setup failed:', e); }

  // ================== AOS INIT (Modern, Smooth & Responsive) ==================
  try {
    if (typeof AOS !== 'undefined') {
      AOS.init({
        duration: 600,
        once: true,
        mirror: false,
        offset: 80,
        easing: 'ease-out-cubic',
        throttleDelay: 50,
        anchorPlacement: 'top-bottom',
        disable: () => window.matchMedia('(prefers-reduced-motion: reduce)').matches,
        startEvent: 'DOMContentLoaded',
        disableMutationObserver: true
      });
    }
  } catch (e) { console.warn('AOS init failed:', e); }

  // ================== AUTH MODAL ==================
  window.authModal = null;
  window.pendingRedirectUrl = null;
  window.switchTab = () => {};

  const busyButtons = new WeakMap();
  window.setButtonLoading = function (btn) {
    if (!btn || btn.disabled) return;
    const original = btn.getAttribute('aria-busy');
    const stop = window.DocoDiveBusy?.start(btn);
    if (!stop) btn.setAttribute('aria-busy', 'true');
    busyButtons.set(btn, stop || (() => {
      if (original === null) btn.removeAttribute('aria-busy');
      else btn.setAttribute('aria-busy', original);
    }));
    btn.disabled = true;
  };

  window.resetButton = function (btn) {
    if (!btn || !busyButtons.has(btn)) return;
    busyButtons.get(btn)();
    busyButtons.delete(btn);
    btn.disabled = false;
  };

  const authModalEl = document.getElementById('authModal');
  let authTrigger;
  if (authModalEl && typeof bootstrap !== 'undefined') {
    window.authModal = new bootstrap.Modal(authModalEl);
    const titles = {
      login: ['Welcome back', 'Sign in to your DocoDive library.'],
      signup: ['Create your account', 'Start with your name, email and password.'],
      verify: ['Check your email', 'Enter your code to finish creating your account.']
    };
    const title = document.getElementById('authModalTitle');
    const description = document.getElementById('authModalDescription');
    const controls = authModalEl.querySelector('.auth-tabs');
    const tabs = [...controls.querySelectorAll('[data-tab]')];
    const forms = [...authModalEl.querySelectorAll('form[data-ajax]')];
    const body = authModalEl.querySelector('.modal-body');
    const alternateActions = authModalEl.querySelector('.modal-bottom-links');
    const status = authModalEl.querySelector('#modalFlash p');
    const code = document.getElementById('modalOtp');
    const verifyButton = authModalEl.querySelector('#modalVerifyForm .auth-primary');
    const emailHint = authModalEl.querySelector('[data-auth-email-hint]');
    const resend = document.getElementById('modalOtp-resend');
    const resendLabel = resend.querySelector('[data-auth-resend-label]');
    const signupPassword = document.getElementById('modalSignupPassword');
    const signupEmail = document.getElementById('modalEmail');
    let busy = false;
    let resumeOnSignup = authModalEl.dataset.authPending === 'true';
    let resendUntil = 0;
    let cooldownTimer;

    function notify(message, kind = 'notice', focus = false) {
      status.textContent = message;
      status.dataset.kind = kind;
      status.hidden = !message;
      if (message && focus && authModalEl.classList.contains('show')) status.focus();
    }

    function focusField() {
      const visibleForm = forms.find(form => !form.hidden);
      visibleForm?.querySelector('input:not([type="hidden"])')?.focus();
    }

    function activate(mode, focus = false) {
      authModalEl.dataset.authMode = mode;
      title.textContent = titles[mode][0];
      description.textContent = titles[mode][1];
      controls.hidden = alternateActions.hidden = mode === 'verify';
      forms.forEach(form => { form.hidden = form.dataset.form !== mode; });
      tabs.forEach(tab => {
        const active = tab.dataset.tab === mode;
        tab.classList.toggle('active', active);
        tab.setAttribute('aria-pressed', String(active));
      });
      notify('');
      body.scrollTop = 0;
      if (focus && authModalEl.classList.contains('show')) focusField();
    }

    function updateCooldown() {
      clearTimeout(cooldownTimer);
      const remaining = Math.max(0, Math.ceil((resendUntil - Date.now()) / 1000));
      resend.disabled = Boolean(remaining);
      resendLabel.textContent = remaining ? 'Resend in ' + remaining + 's' : 'Resend code';
      if (remaining) cooldownTimer = setTimeout(updateCooldown, 1000);
    }

    function updateVerification(data) {
      if (typeof data.email_hint === 'string') emailHint.textContent = data.email_hint;
      if (typeof data.sent === 'boolean') verifyButton.disabled = !data.sent;
      if (typeof data.resend_after === 'number' && Number.isFinite(data.resend_after)) {
        resendUntil = Date.now() + data.resend_after * 1000;
      }
      updateCooldown();
    }

    function localDestination(value, fallback) {
      if (!value) return fallback;
      try {
        const url = new URL(value, location.origin);
        return url.origin === location.origin ? url.pathname + url.search + url.hash : fallback;
      } catch (_) {
        return fallback;
      }
    }

    window.switchTab = async (mode, focus = false) => {
      if (busy || (mode !== 'login' && mode !== 'signup')) return;
      if (mode !== 'signup' || !resumeOnSignup) {
        activate(mode, focus);
        return;
      }
      busy = true;
      const tab = tabs.find(item => item.dataset.tab === 'signup');
      window.setButtonLoading(tab);
      try {
        const response = await fetch('/user/signup/verify', {
          headers: {'X-Requested-With': 'XMLHttpRequest'}
        });
        const data = await response.json();
        if (response.ok && data.step === 'verify') {
          activate('verify', true);
          updateVerification(data);
          if (!data.sent) notify('Use Resend code to request a verification email.');
        } else if (data.step === 'signup') {
          resumeOnSignup = false;
          activate('signup', focus);
          if (data.error) notify(data.error, 'error');
        } else if (response.ok && data.step === 'complete') {
          location.assign(localDestination(data.redirect, '/'));
        } else {
          notify(data.error || 'We could not reopen signup. Please try again.', 'error', true);
        }
      } catch (_) {
        notify('We could not reopen signup. Please try again.', 'error', true);
      } finally {
        window.resetButton(tab);
        busy = false;
      }
    };

    tabs.forEach(tab => tab.addEventListener('click', () => window.switchTab(tab.dataset.tab)));
    authModalEl.querySelectorAll('[data-modal-auth-switch]').forEach(link => {
      link.addEventListener('click', event => {
        if (event.button > 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        window.switchTab(link.dataset.modalAuthSwitch, true);
      });
    });
    code.addEventListener('input', () => code.removeAttribute('aria-invalid'));
    const viewport = window.visualViewport;
    function fitAuthViewport() {
      if (!viewport || viewport.scale > 1) {
        authModalEl.style.removeProperty('--auth-viewport');
        return;
      }
      authModalEl.style.setProperty('--auth-viewport', viewport.height + 'px');
    }
    authModalEl.addEventListener('show.bs.modal', () => {
      fitAuthViewport();
      viewport?.addEventListener('resize', fitAuthViewport);
    });
    authModalEl.addEventListener('shown.bs.modal', focusField);
    authModalEl.addEventListener('hidden.bs.modal', () => {
      viewport?.removeEventListener('resize', fitAuthViewport);
      authTrigger?.focus();
      authTrigger = null;
    });

    forms.forEach(form => {
      form.addEventListener('submit', async event => {
        event.preventDefault();
        const button = event.submitter || form.querySelector('button[type="submit"]');
        if (busy || button.disabled) return;
        const mode = form.dataset.form;
        const action = button.dataset.authOtpAction || mode;
        const endpoint = button.getAttribute('formaction') || form.action;
        const payload = new FormData(form);
        if (action === 'resend' || action === 'change-email') payload.delete('code');
        busy = true;
        notify('');
        window.setButtonLoading(button);
        let data, response;
        try {
          response = await fetch(endpoint, {
            method: 'POST',
            body: payload,
            headers: {'X-Requested-With': 'XMLHttpRequest'}
          });
          data = await response.json();
        } catch (_) {
          notify('We could not complete the request. Please try again.', 'error', true);
          return;
        } finally {
          window.resetButton(button);
          busy = false;
        }

        if (mode === 'verify' && data.step === 'login') {
          resumeOnSignup = false;
          const loginEmail = document.getElementById('modalLoginEmail');
          if (signupEmail.value) loginEmail.value = signupEmail.value;
          activate('login', true);
          if (data.error) notify(data.error, 'error');
          return;
        }
        if (data.restart || (mode === 'verify' && data.step === 'signup') ||
            (response.ok && data.success && action === 'change-email')) {
          resumeOnSignup = false;
          resendUntil = 0;
          updateCooldown();
          code.value = '';
          code.removeAttribute('aria-invalid');
          activate('signup');
          if (authModalEl.classList.contains('show')) signupEmail.focus();
          if (data.error) notify(data.error, 'error');
          return;
        }
        if (data.step === 'verify' || (mode === 'verify' && data.resend_after !== undefined)) {
          resumeOnSignup = true;
          if (authModalEl.dataset.authMode !== 'verify') {
            signupPassword.value = '';
            signupPassword.dispatchEvent(new Event('input'));
            signupPassword.dispatchEvent(new Event('auth-hide-password'));
            code.removeAttribute('aria-invalid');
            activate('verify', true);
          }
          updateVerification(data);
        }
        if (response.ok && data.success) {
          if (action === 'resend') {
            code.value = '';
            code.removeAttribute('aria-invalid');
            notify(data.message || 'If this address can be registered, a new code is on its way.');
            if (authModalEl.classList.contains('show')) code.focus();
          } else if ((mode !== 'signup' || data.step === 'complete') && data.redirect) {
            const next = localDestination(data.redirect, '/');
            const destination = mode === 'login' ? localDestination(window.pendingRedirectUrl, next) : next;
            authModalEl.querySelectorAll('input[name="password"]').forEach(input => { input.value = ''; });
            window.authModal.hide();
            location.assign(destination);
          }
          return;
        }

        const invalidCode = action === 'verify' && response.status === 400;
        notify(data.error || 'We could not complete the request. Please try again.', 'error', !invalidCode);
        if (invalidCode) {
          code.setAttribute('aria-invalid', 'true');
          if (authModalEl.classList.contains('show')) {
            code.focus();
            code.select();
          }
        }
      });
    });
  }

  window.showAuthModal = function (redirectUrl) {
    window.pendingRedirectUrl = redirectUrl || window.location.href;
    if (!window.authModal) {
      window.location.assign('/user/login');
      return;
    }
    authTrigger = document.activeElement;
    window.authModal.show();
  };
  document.querySelectorAll('[data-open-auth-modal]').forEach(link => {
    link.addEventListener('click', event => {
      if (!window.authModal || event.button > 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      window.showAuthModal(window.location.href);
    });
  });
  // ================== SERVICE WORKER ==================
  try {
    if ('serviceWorker' in navigator) {
      window.addEventListener('load', function () {
        navigator.serviceWorker.register('/static/sw.js').catch(function () { });
      });
    }
  } catch (e) { }

  // ================== PREVIEW MODAL + DOWNLOAD ==================
  try {
    var previewBtns = document.querySelectorAll('.preview-btn');
    previewBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        try {
          var title = this.getAttribute('data-title');
          var link = this.getAttribute('data-link');
          var author = this.getAttribute('data-author');
          var desc = this.getAttribute('data-desc');
          var img = this.getAttribute('data-img');
          var modalTitle = document.getElementById('modalTitle');
          if (modalTitle) modalTitle.textContent = title;
          var modalAuthor = document.getElementById('modalAuthor');
          if (modalAuthor) modalAuthor.textContent = (author && author !== 'None') ? author : 'Admin';
          var modalDesc = document.getElementById('modalDesc');
          if (modalDesc) modalDesc.textContent = (desc && desc !== 'None') ? desc : 'No description available.';
          var modalDownloadBtn = document.getElementById('modalDownloadBtn');
          if (modalDownloadBtn) modalDownloadBtn.setAttribute('data-file-url', link);
          var imgContainer = document.getElementById('modalImageContainer');
          if (imgContainer) {
            if (img && img !== 'None' && img.trim() !== '') {
              imgContainer.innerHTML = '<img src="' + window.safeURL(img) + '" class="img-fluid shadow-sm w-100" style="object-fit:cover;max-height:400px;border-radius:15px;">';
            } else {
              imgContainer.innerHTML = '<div class="bg-light d-flex justify-content-center align-items-center" style="height:350px;"><i class="bi bi-journal-code text-primary" style="font-size:6rem;"></i></div>';
            }
          }
          var pdfModalEl = document.getElementById('pdfPreviewModal');
          if (pdfModalEl && typeof bootstrap !== 'undefined') {
            new bootstrap.Modal(pdfModalEl).show();
          }
        } catch (e) { console.warn('Preview modal error:', e); }
      });
    });
  } catch (e) { console.warn('Preview buttons setup failed:', e); }

    // ================== SCROLL REVEAL (once + safe fallback) ==================
  try {
    var revealCards = document.querySelectorAll('.anim-card');

    function revealAllCards() {
      revealCards.forEach(function (card) {
        card.classList.add('revealed');
      });
    }

    if (revealCards.length && typeof IntersectionObserver !== 'undefined') {
      var observer = new IntersectionObserver(function (entries, obs) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('revealed');
            obs.unobserve(entry.target);
          }
        });
      }, { threshold: 0.1, rootMargin: '0px 0px -30px 0px' });

      revealCards.forEach(function (card) {
        observer.observe(card);
      });

      // SAFETY NET: jo cards miss ho jayen, 2 second baad sab force-reveal
      setTimeout(revealAllCards, 2000);
    } else {
      revealAllCards();
    }
  } catch (e) {
    document.querySelectorAll('.anim-card').forEach(function (c) {
      c.classList.add('revealed');
    });
    console.warn('Scroll reveal failed:', e);
  }

  // Scroll controls are managed by reading-controls.js.

  // ================== COUNT-UP ANIMATION ==================
  try {
    var countEls = document.querySelectorAll('[data-count]');
    if (countEls.length) {
      var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      function animateCount(el) {
        var target = parseInt(el.getAttribute('data-count'), 10) || 0;
        if (reduceMotion) {
          el.textContent = target.toLocaleString();
          return;
        }
        var start = null, duration = 1400;
        function step(ts) {
          if (!start) start = ts;
          var progress = Math.min((ts - start) / duration, 1);
          var eased = 1 - Math.pow(1 - progress, 3);
          el.textContent = Math.floor(eased * target).toLocaleString();
          if (progress < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      }
      if ('IntersectionObserver' in window) {
        var io = new IntersectionObserver(function (entries, obs) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              animateCount(entry.target);
              obs.unobserve(entry.target);
            }
          });
        }, { threshold: 0.3 });
        countEls.forEach(function (el) { io.observe(el); });
      } else {
        countEls.forEach(animateCount);
      }
    }
  } catch (e) { console.warn('Count-up failed:', e); }

  // ================== ACTIVE NAV LINK ==================
  try {
    var path = window.location.pathname;
    document.querySelectorAll('.navbar .nav-link').forEach(function (link) {
      var href = link.getAttribute('href');
      if (!href || href === '#') return;
      if (path === href) link.classList.add('active');
    });
  } catch (e) { console.warn('Active nav failed:', e); }

  // ================== IMAGE ERROR FALLBACK ==================
  try {
    document.addEventListener('error', function (e) {
      var img = e.target;
      if (!img || img.tagName !== 'IMG') return;
      var isCover = img.classList.contains('flat-book-cover') ||
        img.classList.contains('book-cover') ||
        img.alt === 'Cover';
      if (!isCover || img.dataset.fallbackHandled) return;
      img.dataset.fallbackHandled = '1';
      img.style.display = 'none';
      var wrapper = img.parentElement;
      if (wrapper) {
        var initials = (img.alt || 'Book').trim().substring(0, 2).toUpperCase() || '📚';
        var ph = document.createElement('div');
        ph.className = 'd-flex align-items-center justify-content-center';
        ph.style.cssText = 'width:100%;height:100%;min-height:120px;background:linear-gradient(135deg,#a5b4fc,#818cf8);color:#fff;border-radius:8px;font-weight:700;';
        ph.textContent = initials;
        wrapper.appendChild(ph);
      }
    }, true);
  } catch (e) { console.warn('Image fallback failed:', e); }

  // ================== TOAST HELPER ==================
  window.showToast = function (message, type) {
    try {
      type = type || 'success';
      var existing = document.getElementById('globalToast');
      if (existing) existing.remove();
      var toast = document.createElement('div');
      toast.id = 'globalToast';
      toast.style.cssText = 'position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:' +
        (type === 'error' || type === 'danger' ? '#dc3545' : '#198754') +
        ';color:#fff;padding:12px 20px;border-radius:50px;z-index:99999;font-weight:600;box-shadow:0 8px 24px rgba(0,0,0,.2);transition:opacity .3s;';
      toast.textContent = message;
      document.body.appendChild(toast);
      setTimeout(function () {
        toast.style.opacity = '0';
        setTimeout(function () { toast.remove(); }, 300);
      }, 3500);
    } catch (e) { console.warn('Toast failed:', e); }
  };

});
