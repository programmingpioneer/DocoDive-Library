(() => {
  'use strict';

  const layout = matchMedia('(max-width: 900px)');
  const disclosures = [...document.querySelectorAll('[data-official-disclosure]')];
  const syncLayout = () => disclosures.forEach(panel => { panel.open = !layout.matches; });
  syncLayout();
  if (disclosures.length) layout.addEventListener('change', syncLayout);

  const records = document.querySelector('[data-official-stats]');
  if (records) {
    const status = records.querySelector('[data-stat-status]');
    const retry = records.querySelector('[data-stat-retry]');
    const fields = [...records.querySelectorAll('[data-stat]')];
    async function load() {
      retry.hidden = true;
      delete status.dataset.loaded;
      status.textContent = 'Loading account records…';
      try {
        const response = await fetch(records.dataset.officialStats, {cache: 'no-store'});
        if (response.redirected || !response.ok) throw new Error();
        const data = await response.json();
        if (fields.some(field => !['number', 'string'].includes(typeof data[field.dataset.stat])
          || !String(data[field.dataset.stat]).trim() || !Number.isFinite(Number(data[field.dataset.stat])))) throw new Error();
        fields.forEach(field => { field.textContent = Number(data[field.dataset.stat]).toLocaleString(); });
        status.textContent = 'Account records updated.';
        status.dataset.loaded = 'true';
      } catch {
        fields.forEach(field => { field.textContent = 'Unavailable'; });
        status.textContent = 'Account records could not be loaded. Try again.';
        retry.hidden = false;
      }
    }
    retry.addEventListener('click', load);
    load();
  }

  const form = document.querySelector('[data-official-edit]');
  if (!form) return;
  const bio = form.elements.bio;
  const avatar = form.elements.avatar;
  const name = form.elements.display_name;
  const count = form.querySelector('[data-bio-count]');
  const preview = form.querySelector('[data-avatar-preview]');
  const avatarStatus = form.querySelector('[data-avatar-status]');
  const originalImage = preview.src;
  const dialog = document.querySelector('[data-profile-discard]');
  let saving = false;
  let leave;
  let latestPreview = 0;
  const dirty = () => name.value !== form.dataset.savedName || bio.value !== form.dataset.savedBio || avatar.files.length > 0;

  document.querySelector('.studio-official-error')?.focus();
  bio.addEventListener('input', () => { count.textContent = bio.value.length + ' / 500'; });
  avatar.addEventListener('change', () => {
    const file = avatar.files[0];
    const requestId = ++latestPreview;
    avatar.setCustomValidity('');
    preview.src = originalImage;
    avatarStatus.textContent = '';
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) {
      const message = 'Choose an image of 10 MB or less.';
      avatarStatus.textContent = message;
      avatar.setCustomValidity(message);
      return;
    }
    avatarStatus.textContent = 'Selected ' + file.name;
    if (!/^image\/(jpeg|png|gif|webp)$/.test(file.type)) return;
    const reader = new FileReader();
    reader.addEventListener('load', () => {
      if (requestId === latestPreview) preview.src = reader.result;
    });
    reader.readAsDataURL(file);
  });

  function warn(event) {
    if (!saving && dirty()) {
      event.preventDefault();
      event.returnValue = '';
    }
  }
  window.addEventListener('beforeunload', warn);
  window.addEventListener('pageshow', event => {
    if (event.persisted && saving) {
      saving = false;
      const submit = form.querySelector('[type="submit"]');
      submit.disabled = false;
      submit.removeAttribute('aria-busy');
    }
  });
  form.addEventListener('submit', event => {
    if (saving) {
      event.preventDefault();
      return;
    }
    saving = true;
    const submit = event.submitter;
    if (submit) {
      submit.disabled = true;
      submit.setAttribute('aria-busy', 'true');
    }
  });
  document.querySelectorAll('[data-profile-leave]').forEach(link => link.addEventListener('click', event => {
    if (!dirty() || !dialog?.showModal || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    leave = link;
    dialog.returnValue = 'keep';
    dialog.showModal();
  }));
  dialog?.addEventListener('close', () => {
    if (dialog.returnValue === 'discard' && leave) {
      window.removeEventListener('beforeunload', warn);
      window.location.assign(leave.href);
    } else {
      leave?.focus();
    }
  });
})();
