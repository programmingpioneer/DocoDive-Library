/* Plot the same retained records available in the exact-data tables. */
(() => {
  'use strict';
  const plot = document.querySelector('[data-team-trend]');
  if (!plot) return;
  const svg = plot.querySelector('svg');
  const series = [...plot.parentElement.querySelectorAll('[data-team-series]')].map(group => ({
    key: group.dataset.teamSeries,
    points: [...group.querySelectorAll('tbody tr')].flatMap(row => {
      const [day, total] = row.cells;
      if (!total || !/^\d{4}-\d{2}-\d{2}$/.test(day.textContent.trim())) return [];
      const date = Date.parse(day.textContent.trim());
      const value = Number(total.textContent);
      return Number.isFinite(date) && Number.isFinite(value) && value >= 0 ? [{ date, value }] : [];
    })
  }));
  const records = series.flatMap(({ points }) => points);
  if (!records.length) return;

  const ns = 'http://www.w3.org/2000/svg';
  function append(name, attributes, label) {
    const element = document.createElementNS(ns, name);
    for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, String(value));
    if (label !== undefined) element.textContent = label;
    svg.append(element);
  }

  const dates = records.map(({ date }) => date);
  const first = Math.min(...dates);
  const last = Math.max(...dates);
  const peak = Math.max(1, ...records.map(({ value }) => value));
  const number = new Intl.NumberFormat(undefined, { notation: 'compact', maximumFractionDigits: 1 });
  const dayLabel = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', timeZone: 'UTC' });

  function draw() {
    const width = Math.max(180, plot.clientWidth);
    const left = 42, right = width - 20, top = 20, bottom = 152;
    const x = date => first === last ? (left + right) / 2 : left + (right - left) * (date - first) / (last - first);
    const y = value => bottom - (bottom - top) * value / peak;
    svg.setAttribute('viewBox', `0 0 ${width} 180`);
    svg.replaceChildren();
    for (const value of new Set([0, Math.floor(peak / 2), peak])) {
      const position = y(value);
      append('line', { x1: left, x2: right, y1: position, y2: position, class: 'studio-chart-axis' });
      append('text', { x: left - 8, y: position + 4, 'text-anchor': 'end', class: 'studio-chart-axis-label' }, number.format(value));
    }
    for (const { key, points } of series) {
      const coordinates = points.map(({ date, value }) => [x(date), y(value)]);
      const path = coordinates.map(([cx, cy], index) => `${index ? 'L' : 'M'}${cx} ${cy}`).join(' ');
      if (coordinates.length > 1) append('path', { d: path, class: 'workspace-chart-line', 'data-series': key });
      for (const [cx, cy] of coordinates) append('circle', { cx, cy, r: 3, class: 'workspace-chart-dot', 'data-series': key });
    }
    for (const date of new Set([first, last])) {
      const alignment = first === last ? 'middle' : date === first ? 'start' : 'end';
      append('text', { x: x(date), y: 176, 'text-anchor': alignment, class: 'studio-chart-axis-label' }, dayLabel.format(date));
    }
  }

  plot.hidden = false;
  draw();
  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(draw).observe(plot);
})();
