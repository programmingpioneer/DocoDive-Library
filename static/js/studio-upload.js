(() => {
  'use strict';
  const form = document.querySelector('#studio-upload');
  if (!form) return;
  const pdf = form.elements.pdf_file;
  const cover = form.elements.cover_image;
  const drop = form.querySelector('[data-pdf-drop]');
  const retry = form.querySelector('[data-analyze-again]');
  const analysisStatus = form.querySelector('[data-analysis-status]');
  const analysisProgress = form.querySelector('[data-analysis-progress]');
  const submit = form.querySelector('[type=submit]');
  const message = form.querySelector('[data-upload-message]');
  const result = form.querySelector('[data-upload-result]');
  const restart = form.querySelector('[data-upload-restart]');
  const next = form.querySelector('[data-upload-next]');
  const back = form.querySelector('[data-upload-back]');
  const analysisFields = form.querySelector('[data-analysis-fields]');
  const transfer = form.querySelector('[data-upload-progress]');
  const bar = transfer.querySelector('progress');
  const percent = transfer.querySelector('[data-upload-percent]');
  const image = form.querySelector('[data-cover-image]');
  const titleSource = form.querySelector('#studio-title-source');
  const authorSource = form.querySelector('#studio-author-source');
  const categorySource = form.querySelector('#studio-category-source');
  const coverSource = form.querySelector('[data-cover-source]');
  const removeCover = form.querySelector('[data-remove-cover]');
  const fileDetail = form.querySelector('#studio-pdf-detail');
  const metalabels = ['title', 'author', 'category', 'description', 'language'];
  const mib = 1024 * 1024;
  const max = 500 * mib;
  const filled = new Map();
  const edited = new Set(metalabels.filter(field => form.elements[field].value));
  let analysis;
  let extractedCover = '';
  let coverPage = null;
  let customCover = '';
  let sending = false;

  function step(number, focus = false) {
    form.dataset.step = number;
    form.querySelectorAll('[data-upload-step]').forEach(item => {
      if (Number(item.dataset.uploadStep) === number) item.setAttribute('aria-current', 'step');
      else item.removeAttribute('aria-current');
    });
    if (focus) form.querySelector(number === 1 ? '#upload-file-heading' : '#upload-details-heading').focus();
  }

  function displaySize(bytes) {
    return bytes < mib ? Math.max(1, Math.ceil(bytes / 1024)) + ' KiB'
      : (bytes / mib).toLocaleString(undefined, {maximumFractionDigits: 2}) + ' MiB';
  }

  function updateAnalysis(items) {
    analysisFields.replaceChildren();
    for (const [label, value] of items) {
      const term = document.createElement('dt');
      const detail = document.createElement('dd');
      term.textContent = label;
      detail.textContent = value;
      analysisFields.append(term, detail);
    }
    analysisFields.hidden = !items.length;
  }

  step(1);
  next.hidden = back.hidden = false;
  next.addEventListener('click', () => { if (pdf.reportValidity()) step(2, true); });
  back.addEventListener('click', () => step(1, true));

  function show(messageText, state) {
    message.textContent = messageText;
    message.dataset.status = state;
    message.hidden = false;
    if (state === 'danger') message.focus();
  }

  function updatePreview() {
    const category = form.elements.category;
    form.querySelector('[data-preview-title]').textContent = form.elements.title.value.trim() || 'Book title';
    form.querySelector('[data-preview-author]').textContent = form.elements.author.value.trim() || 'Author not available';
    form.querySelector('[data-preview-category]').textContent = category.value || 'Category pending';
    const source = customCover || extractedCover;
    if (source) image.src = source;
    else image.removeAttribute('src');
    image.hidden = !source;
    image.previousElementSibling.hidden = Boolean(source);
    coverSource.textContent = customCover ? cover.files[0].name
      : coverPage ? 'Extracted from PDF page ' + coverPage
      : 'No cover preview available.';
    removeCover.hidden = !customCover;
  }

  function setAnalyzing(active) {
    analysisProgress.hidden = !active;
    submit.disabled = active || sending;
    next.disabled = active || sending;
  }

  async function analyze(file) {
    analysis?.abort();
    const controller = new AbortController();
    analysis = controller;
    retry.hidden = true;
    updateAnalysis([]);
    if (!file || file.size > 20 * mib) {
      analysisStatus.textContent = file
        ? 'This PDF is over the preview limit. You can edit the fields now or let the server detect them on submission.'
        : 'Files up to 20 MiB are analyzed here. Larger files are analyzed during submission.';
      setAnalyzing(false);
      return;
    }
    setAnalyzing(true);
    analysisStatus.textContent = 'Analyzing PDF…';
    const body = new FormData();
    body.append('pdf_file', file);
    const timer = setTimeout(() => controller.abort(), 45000);
    try {
      const response = await fetch(form.dataset.inspect, {method: 'POST', signal: controller.signal, body,
        headers: {'X-CSRF-Token': form.elements._csrf_token.value}});
      if (response.redirected) throw new Error('Your Studio session expired. Sign in again to analyze this PDF.');
      const data = await response.json().catch(() => ({}));
      if (!response.ok || !data.pages) throw new Error(data.error || (response.status === 429
        ? 'Too many analysis requests. Wait a minute, then try again.' : 'Analysis is unavailable. Enter the details or retry.'));
      if (analysis !== controller) return;
      for (const field of metalabels) {
        const input = form.elements[field];
        if (edited.has(field) || (input.value && input.value !== filled.get(field))) continue;
        if (data[field] == null || (field === 'category' && !Array.from(input.options).some(option => option.value === data[field]))) continue;
        input.value = data[field];
        filled.set(field, input.value);
      }
      titleSource.textContent = {metadata:'From PDF metadata.', filename:'From the file name. Check before submitting.',
        page_text:'From text on a PDF page. Check before submitting.'}[data.title_source] || 'No reliable title found. Enter a title.';
      authorSource.textContent = data.author ? 'From PDF metadata.' : 'No reliable author found. Leave blank if unknown.';
      categorySource.textContent = data.category_suggested ? 'Suggested from the PDF. Check before submitting.'
        : 'No strong catalogue match. Choose the closest category.';
      extractedCover = data.cover_png ? 'data:image/png;base64,' + data.cover_png : '';
      coverPage = data.cover_page;
      const labels = {publisher:'Publisher', isbn:'ISBN', publication_date:'Declared publication date',
        original_publication_date:'Original publication date', language:'Language', subject:'Subject', keywords:'Embedded keywords'};
      const facts = Array.isArray(data.facts) ? data.facts.filter(([key]) => Object.hasOwn(labels, key))
        .map(([key, value, source]) => [labels[key], value + ' · ' + source]) : [];
      updateAnalysis([
        ['Title', data.title ? 'Found' : 'Check manually'],
        ['Author', data.author ? 'Found' : 'Unavailable'],
        ['Pages', data.pages], ['File size', displaySize(data.file_size)], ['Format', data.file_format || 'PDF'],
        ['PDF text', data.has_text ? 'Found in sampled pages' : 'None in sampled pages'],
        ...facts,
        ...(data.topics?.length ? [['Suggested topics', data.topics.join(', ')]] : []),
        ...(data.reading_minutes ? [['Estimated reading time', data.reading_minutes + ' min']] : []),
      ]);
      analysisStatus.textContent = data.pages + (data.pages === 1 ? ' page analyzed. ' : ' pages in PDF. ')
        + (extractedCover ? 'Review the extracted details and cover.' : 'No usable cover was found. Add a custom cover if needed.');
      updatePreview();
    } catch (error) {
      if (analysis !== controller) return;
      analysisStatus.textContent = error.name === 'AbortError' ? 'Analysis timed out. Retry or enter the details manually.' : error.message;
      retry.hidden = false;
    } finally {
      clearTimeout(timer);
      if (analysis === controller) setAnalyzing(false);
    }
  }

  function selectionChanged() {
    analysis?.abort();
    for (const [field, value] of filled) {
      if (!edited.has(field) && form.elements[field].value === value) form.elements[field].value = '';
    }
    filled.clear();
    extractedCover = '';
    coverPage = null;
    titleSource.textContent = 'Detected from the PDF when available.';
    authorSource.textContent = 'Optional if the PDF has no reliable author.';
    categorySource.textContent = 'Uses the existing catalogue categories.';
    message.hidden = true;
    result.hidden = true;
    restart.hidden = true;
    const file = pdf.files[0];
    const valid = file && /\.pdf$/i.test(file.name) && file.size > 0 && file.size < max;
    if (file && !valid) {
      pdf.value = '';
      fileDetail.textContent = 'Choose a nonempty PDF under 500 MiB.';
      show(fileDetail.textContent, 'danger');
    } else {
      if (file) {
        fileDetail.textContent = file.name + ' · ' + displaySize(file.size);
      } else fileDetail.textContent = 'Choose one PDF to get started.';
    }
    updatePreview();
    analyze(valid ? file : null);
  }

  function changeCover() {
    if (customCover) URL.revokeObjectURL(customCover);
    customCover = '';
    const file = cover.files[0];
    if (file && (!/\.(jpe?g|png|gif|webp)$/i.test(file.name) || !file.size || file.size > 10 * mib)) {
      cover.value = '';
      show('Choose a valid JPG, PNG, GIF or WebP cover up to 10 MiB.', 'danger');
    } else if (file) {
      customCover = URL.createObjectURL(file);
      message.hidden = true;
    }
    updatePreview();
  }

  for (const field of metalabels) {
    form.elements[field].addEventListener('input', () => {
      edited.add(field);
      if (field === 'language') form.elements.language_override.value = '1';
      updatePreview();
    });
  }
  pdf.addEventListener('change', selectionChanged);
  cover.addEventListener('change', changeCover);
  image.addEventListener('error', () => {
    if (!customCover) return;
    cover.value = '';
    changeCover();
    show('This cover image could not be decoded. Choose another image.', 'danger');
  });
  removeCover.addEventListener('click', () => { cover.value = ''; changeCover(); cover.focus(); });
  retry.addEventListener('click', () => analyze(pdf.files[0]));
  drop.addEventListener('dragover', event => {
    if (event.dataTransfer.types.includes('Files')) { event.preventDefault(); drop.dataset.dragging = 'true'; }
  });
  drop.addEventListener('dragleave', event => { if (!drop.contains(event.relatedTarget)) delete drop.dataset.dragging; });
  drop.addEventListener('drop', event => {
    event.preventDefault();
    delete drop.dataset.dragging;
    if (sending || !event.dataTransfer.files.length) return;
    if (event.dataTransfer.files.length !== 1) { show('Choose one PDF at a time.', 'danger'); return; }
    pdf.files = event.dataTransfer.files;
    selectionChanged();
  });

  form.addEventListener('submit', event => {
    event.preventDefault();
    if (sending || !analysisProgress.hidden) return;
    const file = pdf.files[0];
    if (!file || file.size + (cover.files[0]?.size || 0) + 4096 > max) {
      show('Keep the PDF and optional cover below 500 MiB combined.', 'danger');
      return;
    }
    const body = new FormData(form);
    const stop = window.DocoDiveBusy?.start(event.submitter);
    sending = true;
    for (const field of form.querySelectorAll('input, select, textarea, button')) field.disabled = true;
    result.hidden = true;
    transfer.hidden = false;
    bar.value = 0;
    percent.textContent = '0%';
    show('Transferring PDF…', 'info');
    const xhr = new XMLHttpRequest();
    xhr.open('POST', form.action);
    xhr.timeout = 15 * 60 * 1000;
    xhr.setRequestHeader('Accept', 'application/json');
    xhr.setRequestHeader('X-CSRF-Token', String(body.get('_csrf_token')));
    function finish() {
      stop?.();
      sending = false;
      transfer.hidden = true;
      for (const field of form.querySelectorAll('input, select, textarea, button')) field.disabled = false;
    }
    xhr.upload.onprogress = event => {
      if (!event.lengthComputable) return;
      bar.value = Math.floor(100 * event.loaded / event.total);
      percent.textContent = bar.value + '%';
    };
    xhr.upload.onload = () => {
      bar.removeAttribute('value');
      percent.textContent = '';
      show('Transfer complete. The server is validating and saving the book…', 'info');
    };
    xhr.onload = () => {
      let data;
      try { data = JSON.parse(xhr.responseText); } catch { data = null; }
      finish();
      if (xhr.status >= 200 && xhr.status < 300 && data?.success === true) {
        form.reset();
        form.elements.submission_id.value = data.next_submission_id;
        edited.clear();
        selectionChanged();
        changeCover();
        step(3);
        show(data.message, 'success');
        if (data.review_url?.startsWith('/admin-studio/edit/')) {
          result.href = data.review_url;
          result.hidden = false;
          restart.hidden = false;
          result.focus();
        }
      } else {
        const fallback = xhr.status === 413 ? 'The combined upload exceeded 500 MiB.'
          : xhr.responseURL && !xhr.responseURL.endsWith('/upload') ? 'Sign in to Studio and check the approval queue.'
          : 'Upload could not be confirmed. Retry with the same files and details.';
        show(data?.error || fallback, 'danger');
      }
    };
    xhr.onerror = xhr.ontimeout = () => {
      finish();
      show('The connection ended before confirmation. Retry with the same files and details.', 'danger');
    };
    xhr.send(body);
  });
})();
