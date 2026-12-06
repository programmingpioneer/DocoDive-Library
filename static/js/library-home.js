(() => {
  'use strict';

  function updateCategoryCounts() {
    const cards = [...document.querySelectorAll('.home-category-tile')];
    if (!cards.length || document.hidden) return;
    fetch('/api/categories/live-counts').then(response => response.ok ? response.json() : null).then(rows => {
      if (!Array.isArray(rows)) return;
      const counts = new Map(rows.map(item => [item.level, item.count]));
      for (const card of cards) {
        const count = counts.get(card.dataset.category);
        if (Number.isSafeInteger(count) && count >= 0) {
          card.querySelector('[data-category-count]').textContent = count + (count === 1 ? ' book' : ' books');
        }
      }
    }).catch(() => {});
  }

  function bindSearch(form) {
    const input = form.elements.search_query;
    const box = document.getElementById('home-search-suggestions');
    const status = box.querySelector('p');
    const list = box.querySelector('ul');
    let timer;
    let request;

    function dismiss() {
      clearTimeout(timer);
      request?.abort();
      box.hidden = true;
    }

    input.addEventListener('input', () => {
      dismiss();
      const query = input.value.trim();
      if (!query) return;
      timer = setTimeout(async () => {
        const controller = new AbortController();
        request = controller;
        try {
          const response = await fetch('/api/search/suggest?' + new URLSearchParams({q: query}), {signal: controller.signal});
          if (!response.ok) return;
          const books = await response.json();
          if (controller.signal.aborted || !Array.isArray(books)) return;
          list.replaceChildren();
          for (const book of books) {
            const id = Number(book.id);
            if (!Number.isSafeInteger(id) || id < 1) continue;
            const item = document.createElement('li');
            const link = document.createElement('a');
            const title = document.createElement('strong');
            const metadata = document.createElement('small');
            link.href = '/book/' + id;
            title.textContent = book.title || 'Untitled book';
            metadata.textContent = [book.author, book.level].filter(Boolean).join(' · ');
            link.append(title, metadata);
            item.append(link);
            list.append(item);
          }
          status.textContent = list.children.length ? 'Suggested books' : 'No matching suggestions';
          box.hidden = false;
        } catch (_) { /* The native search form stays available. */ }
      }, 250);
    });

    form.parentElement.addEventListener('keydown', event => {
      if (event.key === 'Escape' && !box.hidden) {
        dismiss();
        input.focus();
      } else if (event.key === 'ArrowDown' && event.target === input && !box.hidden) {
        const first = list.querySelector('a');
        if (first) {
          event.preventDefault();
          first.focus();
        }
      }
    });
    document.addEventListener('click', event => {
      if (!form.parentElement.contains(event.target)) dismiss();
    });
    form.parentElement.addEventListener('focusout', event => {
      if (!form.parentElement.contains(event.relatedTarget)) dismiss();
    });
  }

  function bindShelf(shelf) {
    const controls = shelf.nextElementSibling;
    if (!controls?.matches('[data-home-shelf-controls]')) return;
    const previous = controls.querySelector('[data-shelf-previous]');
    const next = controls.querySelector('[data-shelf-next]');
    const output = controls.querySelector('output');
    const dots = controls.querySelector('[data-shelf-dots]');
    const direction = getComputedStyle(shelf).direction === 'rtl' ? -1 : 1;
    const books = [...shelf.children];
    if (!books.length) return;
    const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
    let stops = [];
    let frame;

    function sync() {
      const position = Math.abs(shelf.scrollLeft);
      const current = stops.reduce((closest, stop, index) =>
        Math.abs(stop - position) < Math.abs(stops[closest] - position) ? index : closest, 0);
      previous.setAttribute('aria-disabled', String(position <= 2));
      next.setAttribute('aria-disabled', String(position >= stops.at(-1) - 2));
      [...dots.children].forEach((dot, index) => dot.setAttribute('aria-current', String(index === current)));
      const message = `Shelf position ${current + 1} of ${stops.length}`;
      if (output.value !== message) output.value = message;
    }

    function move(index) {
      if (index < 0 || index >= stops.length) return;
      shelf.scrollTo({left: direction * stops[index], behavior: reducedMotion.matches ? 'instant' : 'smooth'});
    }

    function measure() {
      const max = shelf.scrollWidth - shelf.clientWidth;
      stops = [0];
      const first = books[0].getBoundingClientRect();
      for (const book of books.slice(1)) {
        const distance = Math.min(max, Math.abs(book.getBoundingClientRect().left - first.left));
        if (distance - stops.at(-1) > 2) stops.push(distance);
      }
      controls.hidden = stops.length < 2;
      if (dots.children.length !== stops.length) {
        dots.replaceChildren(...stops.map((_, index) => {
          const button = document.createElement('button');
          button.type = 'button';
          button.setAttribute('data-shelf-dot', '');
          button.setAttribute('aria-label', `Go to shelf position ${index + 1} of ${stops.length}`);
          button.addEventListener('click', () => move(index));
          return button;
        }));
      }
      sync();
    }

    previous.addEventListener('click', () => {
      const position = Math.abs(shelf.scrollLeft);
      move(stops.findLastIndex(stop => stop < position - 2));
    });
    next.addEventListener('click', () => {
      const position = Math.abs(shelf.scrollLeft);
      move(stops.findIndex(stop => stop > position + 2));
    });
    shelf.addEventListener('scroll', () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(sync);
    }, {passive:true});
    if (typeof ResizeObserver !== 'undefined') new ResizeObserver(measure).observe(shelf);
    else window.addEventListener('resize', measure);
    measure();
  }

  const search = document.querySelector('[data-home-search]');
  if (search) bindSearch(search);
  document.querySelectorAll('[data-home-shelf]').forEach(bindShelf);
  const categoryTile = document.querySelector('.home-category-tile');
  if (categoryTile) {
    const section = categoryTile.closest?.('section');
    let visible = true;
    if (section && typeof IntersectionObserver !== 'undefined') {
      const observer = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; });
      observer.observe(section);
    }
    setInterval(() => { if (visible) updateCategoryCounts(); }, 10000);
  }

  const about = document.getElementById('about');
  function openAbout() {
    if (about && location.hash === '#about') about.open = true;
  }
  openAbout();
  window.addEventListener('hashchange', openAbout);
})();
