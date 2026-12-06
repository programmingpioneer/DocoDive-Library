(() => {
  window.DocoDiveStaffTick = kind => ['admin', 'support'].includes(kind)
    ? document.getElementById(`staff-tick-${kind}`)?.innerHTML || ''
    : '';
})();
