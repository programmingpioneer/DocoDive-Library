(() => {
  'use strict';

  function savedProgress(key, lessonIds) {
    let raw;
    try {
      raw = localStorage.getItem(key);
    } catch {
      return null;
    }
    try {
      if (raw && raw.length > 8192) return new Set();
      const saved = JSON.parse(raw);
      return new Set(Array.isArray(saved) ? saved.map(String).filter(id => lessonIds.has(id)) : []);
    } catch {
      return new Set();
    }
  }

  function bindRecommendedPath(card) {
    const key = card.dataset.lessonStorageKey;
    if (!key) return;
    const lessonIds = new Set(card.dataset.lessonIds.split(','));
    const label = card.querySelector('[data-lesson-progress-label]');
    const progress = card.querySelector('[data-lesson-progress]');
    const action = card.querySelector('[data-path-action]');
    const url = new URL(action.href);

    function sync() {
      const saved = savedProgress(key, lessonIds);
      card.querySelector('[data-path-progress]').hidden = saved === null;
      const completed = saved ?? new Set();
      const next = [...lessonIds].find(id => !completed.has(id));
      card.dataset.canResume = String(Boolean(next && completed.size));
      progress.value = completed.size;
      label.textContent = `${completed.size} of ${lessonIds.size} lessons complete`;
      url.hash = next ? `lesson-${next}` : '';
      action.href = url.pathname + url.hash;
      action.querySelector('span').textContent = next ? (completed.size ? 'Continue' : 'Start learning') : 'Review lessons';
    }

    window.addEventListener('storage', event => {
      if (event.key === key || event.key === null) sync();
    });
    window.addEventListener('pageshow', sync);
    sync();
  }

  function bindCodeCopy(root) {
    root.classList.add('python-code-ready');
    const resetTimers = new WeakMap();
    root.addEventListener('click', async event => {
      const button = event.target.closest('[data-copy-code]');
      if (!button || button.dataset.copyState === 'pending') return;

      const block = button.closest('[data-code-block]');
      const code = block.querySelector('[data-code-content]');
      const label = button.querySelector('[data-copy-label]');
      const status = block.querySelector('[data-copy-status]');
      clearTimeout(resetTimers.get(button));
      button.dataset.copyState = 'pending';
      button.setAttribute('aria-busy', 'true');
      label.textContent = 'Copying…';
      status.textContent = '';

      try {
        await navigator.clipboard.writeText(code.textContent);
        button.dataset.copyState = 'copied';
        label.textContent = 'Copied';
        status.textContent = 'Code copied to clipboard.';
        resetTimers.set(button, setTimeout(() => {
          delete button.dataset.copyState;
          label.textContent = 'Copy code';
          status.textContent = '';
        }, 2200));
      } catch {
        button.dataset.copyState = 'error';
        label.textContent = 'Copy code';
        status.textContent = 'Couldn’t copy. Select the code to copy it manually.';
      } finally {
        button.removeAttribute('aria-busy');
      }
    });
  }

  function bindCourse(course) {
    const nav = course.querySelector('#courseNav');
    const toggle = course.querySelector('.course-nav-toggle');
    const close = course.querySelector('[data-close-contents]');
    const links = [...nav.querySelectorAll('a[href^="#"]')];
    const lessons = [...course.querySelectorAll('[data-lesson]')];
    const progress = course.querySelector('[data-lesson-progress]');
    const progressLabel = course.querySelector('[data-lesson-progress-label]');
    const storageKey = course.dataset.lessonStorageKey;
    const storageNote = course.querySelector('[data-lesson-storage-note]');
    const lessonIds = new Set(lessons.map(lesson => lesson.dataset.lesson));
    const completed = new Set();
    let visitOnly = false;

    function readSavedProgress() {
      if (visitOnly) return;
      const saved = savedProgress(storageKey, lessonIds);
      if (saved === null) {
        storageNote.textContent = 'Progress is available for this visit only.';
        return;
      }
      completed.clear();
      saved.forEach(id => completed.add(id));
    }

    function syncProgress() {
      lessons.forEach(lesson => {
        const done = completed.has(lesson.dataset.lesson);
        const button = lesson.querySelector('[data-mark-lesson]');
        lesson.classList.toggle('done', done);
        button.disabled = done;
        button.querySelector('span').textContent = done ? 'Completed' : 'Mark complete';
        const link = links.find(item => item.hash === '#' + lesson.id);
        link.classList.toggle('is-complete', done);
      });
      progress.value = completed.size;
      progressLabel.textContent = `${completed.size} of ${lessons.length} lessons complete`;
    }

    function syncCurrentLocation() {
      const selected = links.find(link => link.hash === window.location.hash) || links[0];
      links.forEach(link => {
        if (link === selected) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }

    function closeContents() {
      if (nav.hidden || toggle.getClientRects().length === 0) return;
      toggle.click();
      toggle.focus();
    }

    close.addEventListener('click', closeContents);
    nav.addEventListener('keydown', event => {
      if (event.key === 'Escape') closeContents();
    });
    course.addEventListener('click', event => {
      const button = event.target.closest('[data-mark-lesson]');
      if (button) {
        readSavedProgress();
        completed.add(button.closest('[data-lesson]').dataset.lesson);
        try {
          localStorage.setItem(storageKey, JSON.stringify([...completed]));
        } catch {
          visitOnly = true;
          storageNote.textContent = 'Progress is available for this visit only.';
        }
        syncProgress();
      }

      const link = event.target.closest('a[href^="#"]');
      if (link && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
        const lesson = document.getElementById(link.hash.slice(1));
        if (lesson?.matches('[data-lesson], #courseResources')) lesson.focus({ preventScroll: true });
      }
    });

    window.addEventListener('hashchange', syncCurrentLocation);
    window.addEventListener('storage', event => {
      if (event.key === storageKey || event.key === null) {
        readSavedProgress();
        syncProgress();
      }
    });
    readSavedProgress();
    syncProgress();
    syncCurrentLocation();
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-python-path]').forEach(bindRecommendedPath);
    const resume = document.querySelector('[data-learning-resume]');
    if (resume) {
      const refreshResume = () => {
        const path = document.querySelector('.recommended-paths [data-can-resume="true"]');
        resume.hidden = !path;
        if (path) resume.href = path.querySelector('[data-path-action]').href;
        else resume.removeAttribute('href');
      };
      window.addEventListener('storage', refreshResume);
      window.addEventListener('pageshow', refreshResume);
      refreshResume();
    }
    const deviceNote = document.querySelector('[data-path-device-note]');
    if (deviceNote) deviceNote.hidden = false;
    document.querySelectorAll('.python-learning').forEach(root => {
      bindCodeCopy(root);
      const course = root.querySelector('[data-python-course]');
      if (course) bindCourse(course);
    });
  });
})();
