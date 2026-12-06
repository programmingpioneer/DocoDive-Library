/* A single dialog handles staff actions on the public community pages. */
(() => {
  'use strict';
  const dialog = document.getElementById('communityModDialog');
  const form = document.getElementById('communityModForm');
  const input = document.getElementById('communityModText');
  const status = document.getElementById('communityModStatus');
  const submit = form.querySelector('[data-mod-submit]');
  const closeButtons = [...form.querySelectorAll('[data-mod-close]')];
  const messages = {
    reply: ['Reply as DocoDive Official', 'Your reply appears publicly as DocoDive Official.', 'Your reply', 'Publish reply'],
    remove: ['Remove this post?', 'The reader receives your reason by email and in their notifications.', 'Reason for removal', 'Confirm deletion'],
    'request-removal': ['Request removal?', 'Admin Studio will review the ticket. The post stays visible until approval.', 'Reason for removal', 'Send ticket'],
    'edit-reply': ['Edit your Official reply', 'The updated reply will appear publicly.', 'Your reply', 'Save changes'],
    'delete-reply': ['Delete your Official reply?', 'Your reply will be removed from the conversation.', '', 'Delete my reply']
  };
  let action;

  document.addEventListener('click', event => {
    const trigger = event.target.closest('button[data-community-action]');
    if (!trigger || dialog.open) return;
    const { communityAction, kind, target } = trigger.dataset;
    if (!Object.hasOwn(messages, communityAction) || !/^[1-9][0-9]*$/.test(target)) return;
    const removal = communityAction === 'remove';
    const ticket = communityAction === 'request-removal';
    const editing = communityAction === 'edit-reply';
    const deleting = communityAction === 'delete-reply';
    const discussion = trigger.closest('[data-suggestion-card]')?.querySelector('[data-suggestion-discussion]');
    const anchor = kind === 'comment' ? 'discussion'
      : kind === 'review' && document.getElementById('reviews') ? 'reviews'
      : discussion ? `suggestion-${discussion.dataset.suggestionDiscussion}` : '';
    action = { communityAction, kind, target, trigger, removal, ticket, editing, deleting, anchor, requestKey: null, replyText: '' };
    form.reset();
    status.textContent = '';
    const [title, help, label, button] = messages[communityAction];
    document.getElementById('communityModTitle').textContent = title;
    document.getElementById('communityModHelp').textContent = help;
    const labelNode = document.getElementById('communityModLabel');
    labelNode.textContent = label;
    labelNode.hidden = input.hidden = input.disabled = deleting;
    if (editing) input.value = trigger.closest('[data-own-reply]')?.querySelector('[data-official-reply-text]')?.textContent.trim() || '';
    submit.textContent = button;
    submit.classList.toggle('btn-danger', removal || deleting);
    submit.classList.toggle('btn-primary', !removal && !deleting);
    input.minLength = removal || ticket ? 10 : 1;
    input.maxLength = removal || ticket ? 1000 : 5000;
    input.setCustomValidity('');
    dialog.showModal();
    (deleting ? closeButtons[1] : input).focus();
  });

  closeButtons.forEach(button => button.addEventListener('click', () => dialog.close()));
  dialog.addEventListener('cancel', event => { if (submit.disabled) event.preventDefault(); });
  dialog.addEventListener('close', () => action?.trigger.focus());
  input.addEventListener('input', () => input.setCustomValidity(''));

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!action || submit.disabled) return;
    const text = input.value.trim();
    if (!action.deleting && text.length < input.minLength) {
      input.setCustomValidity(action.removal || action.ticket ? 'Enter at least 10 characters.' : 'Enter a reply.');
      input.reportValidity();
      return;
    }
    if (!action.requestKey || action.replyText !== text) {
      action.requestKey = Array.from(crypto.getRandomValues(new Uint8Array(16)), byte => byte.toString(16).padStart(2, '0')).join('');
      action.replyText = text;
    }
    const changing = action.editing || action.deleting;
    const path = changing ? `reply/${action.kind}/${action.target}/change` : `${action.communityAction}/${action.kind}/${action.target}`;
    const body = changing ? { action: action.editing ? 'edit' : 'delete', reply: text }
      : action.removal || action.ticket ? { reason: text, request_key: action.requestKey } : { reply: text, request_key: action.requestKey };
    const stop = window.DocoDiveBusy?.start(submit);
    submit.disabled = true;
    closeButtons.forEach(button => { button.disabled = true; });
    status.textContent = 'Saving…';
    try {
      const response = await fetch(`/community/dashboard/${path}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(body)
      });
      const data = await response.json().catch(() => ({}));
      if (response.redirected || !response.ok || !data.success) {
        throw Error(data.error || 'The action could not be completed. Refresh and try again.');
      }
      if (!action.removal && !action.ticket && !changing) {
        dialog.close();
        refresh();
        return;
      }
      if (action.removal) action.trigger.closest('[data-moderation-item]')?.remove();
      status.textContent = data.message || {
        sent: 'Post removed and email sent.',
        queued: 'Post removed. Email is queued for delivery.',
        unavailable: 'Post removed. The author has no email address on file.'
      }[data.delivery] || 'Post removed.';
      if (data.reference) status.textContent += ` Reference: ${data.reference}`;
      input.disabled = true;
      submit.hidden = true;
      closeButtons[1].textContent = 'Done';
      closeButtons[1].dataset.done = 'true';
    } catch (error) {
      status.textContent = error.message;
    } finally {
      stop?.();
      submit.disabled = false;
      closeButtons.forEach(button => { button.disabled = false; });
      if (submit.hidden) closeButtons[1].focus();
    }
  });
  dialog.addEventListener('close', () => {
    if (closeButtons[1].dataset.done) {
      input.disabled = false;
      submit.hidden = false;
      closeButtons[1].textContent = 'Cancel';
      delete closeButtons[1].dataset.done;
      if (!action.ticket) refresh();
    }
  });

  function refresh() {
    if (action.anchor) {
      const url = new URL(window.location.href);
      url.hash = action.anchor;
      history.replaceState(history.state, '', url);
    }
    window.location.reload();
  }
})();
