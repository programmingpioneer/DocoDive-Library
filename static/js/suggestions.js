const suggestionsConfig = JSON.parse(document.getElementById('suggestions-config').textContent);
const userLoggedIn = suggestionsConfig.loggedIn;
const currentUserId = suggestionsConfig.userId;
const isModerator = suggestionsConfig.moderator;
const discussionRequests = new WeakMap();

async function sendSuggestionVote(url, element) {
  if (!userLoggedIn) { showAuthModal(window.location.href); return; }
  if (element.disabled) return;
  const counter = element.querySelector('.like-count');
  const previousCount = counter.textContent;
  const previousLiked = element.classList.contains('liked');
  const paint = (liked, count) => {
    if (liked) element.classList.add('liked'); else element.classList.remove('liked');
    element.setAttribute('aria-pressed', String(liked));
    counter.textContent = count;
  };
  element.disabled = true;
  element.setAttribute('aria-busy', 'true');
  counter.setAttribute?.('aria-live', 'polite');
  paint(!previousLiked, Math.max(0, (Number(previousCount) || 0) + (previousLiked ? -1 : 1)));
  try {
    const response = await fetch(url, {method:'POST', headers:{'X-Requested-With':'XMLHttpRequest'}});
    if (!response.ok || response.redirected) throw Error('Could not save your vote. Please try again.');
    const data = await response.json();
    if (data.error || typeof data.liked !== 'boolean' || (!Number.isInteger(data.count) || data.count < 0)) throw Error(data.error || 'Could not save your vote.');
    if (data.liked) element.classList.add('liked'); else element.classList.remove('liked');
    element.setAttribute('aria-pressed', String(data.liked));
    element.querySelector('.like-count').textContent = data.count;
  } catch (error) { paint(previousLiked, previousCount); alert(error.message || 'Connection error. Please try again.'); }
  finally { element.disabled = false; element.setAttribute('aria-busy', 'false'); }
}
async function toggleLike(feedbackId, element) { return sendSuggestionVote(`/feedback/${feedbackId}/like`,element); }
  document.querySelectorAll('.reply-toggle').forEach(btn => btn.addEventListener('click', function() {
      const form = document.getElementById('replyForm-' + this.dataset.id);
      form.hidden = !form.hidden;
      this.setAttribute('aria-expanded', String(!form.hidden));
      if (!form.hidden) form.querySelector('textarea').focus();
  }));
  document.querySelectorAll('.official-reply-toggle').forEach(btn => btn.addEventListener('click', function() {
      document.getElementById('officialReplyForm-' + this.dataset.id).classList.toggle('d-none');
  }));

  document.querySelectorAll('[data-discussion-reply-form]').forEach(form => form.addEventListener('submit', async function(event) {
      event.preventDefault();
      const btnEl = this.querySelector('button[type="submit"]');
      if (btnEl.disabled) return;
      const feedbackId = this.dataset.feedbackId;
      const textarea = this.querySelector('textarea');
      const status = this.querySelector('[data-discussion-reply-error]');
      const message = textarea.value.trim();
      status.textContent = '';
      if (!message) {
          status.textContent = 'Write a reply before posting.';
          textarea.focus();
          return;
      }
      setButtonLoading(btnEl);
      try {
          const res = await fetch(`/feedback/${feedbackId}/reply`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'XMLHttpRequest' },
              body: new URLSearchParams({ message: message })
          });
          if (res.status === 401 || res.redirected) {
              status.textContent = 'Sign in again to post your reply.';
              return;
          }
          if (!res.ok || !(await res.json()).success) throw new Error();
          if (textarea.value.trim() === message) textarea.value = '';
          const panel = document.getElementById('replies-' + feedbackId);
          const discussion = document.querySelector(`[data-suggestion-discussion="${feedbackId}"]`);
          setDiscussionExpanded(discussion, panel, true);
          // A request already in flight may predate the saved reply.
          await discussionRequests.get(panel);
          await loadReplies(feedbackId, discussion, panel);
      } catch (_) {
          status.textContent = 'Could not post your reply. Try again.';
      } finally {
          resetButton(btnEl);
      }
  }));

  document.querySelectorAll('.submit-official-reply').forEach(btn => btn.addEventListener('click', async function() {
      const btnEl = this;
      setButtonLoading(btnEl);
      const feedbackId = this.dataset.feedbackId;
      const textarea = document.querySelector(`#officialReplyForm-${feedbackId} textarea`);
      if (!textarea) { resetButton(btnEl); return; }
      const reply = textarea.value.trim();
      if (!reply) { resetButton(btnEl); return; }
      try {
          const res = await fetch(`/feedback/${feedbackId}/official-reply`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'XMLHttpRequest' },
              body: new URLSearchParams({ reply: reply })
          });
          if (res.ok && !res.redirected) location.reload();
          else { alert('Failed to post reply.'); }
      } catch(e) { alert('Network error.'); }
      resetButton(btnEl);
  }));

  function setDiscussionExpanded(trigger, panel, open) {
      trigger.setAttribute('aria-expanded', String(open));
      panel.hidden = !open;
  }

  function loadReplies(feedbackId, trigger, panel, after = '') {
      if (discussionRequests.has(panel)) return discussionRequests.get(panel);
      const request = fetchDiscussionReplies(feedbackId, trigger, panel, after)
          .finally(() => discussionRequests.delete(panel));
      discussionRequests.set(panel, request);
      return request;
  }

  async function fetchDiscussionReplies(feedbackId, trigger, panel, after) {
      const status = panel.querySelector('[data-discussion-status]');
      const retry = panel.querySelector('[data-discussion-retry]');
      const content = panel.querySelector('[data-discussion-replies]');
      const more = panel.querySelector('[data-discussion-more]');
      const stop = window.DocoDiveBusy?.start(trigger);
      status.textContent = 'Loading discussion…';
      retry.hidden = true;
      try {
          const suffix = after ? `?after=${encodeURIComponent(after)}` : '';
          const res = await fetch(`/api/feedback/${feedbackId}/replies${suffix}`);
          if (!res.ok || res.redirected) throw new Error();
          const replies = await res.json();
          if (!Array.isArray(replies) || replies.some(reply => !Number.isSafeInteger(reply?.id))) throw new Error();
          if (after && replies.length) {
              const batch = document.createElement('div');
              content.append(batch);
              renderDiscussionReplies(batch, replies);
              const first = batch.querySelector('.reply-item');
              if (first && document.activeElement === more) {
                  first.tabIndex = -1;
                  first.focus();
              }
          } else if (!after) {
              renderDiscussionReplies(content, replies);
          }
          if (more) {
              const next = res.headers?.get('X-Next-Reply') || '';
              more.dataset.after = next;
              more.hidden = !/^[1-9]\d*$/.test(next);
          }
          status.textContent = replies.length ? `${replies.length} ${replies.length === 1 ? 'reply' : 'replies'}` :
              (after ? 'No more replies.' : 'No discussion replies yet.');
          panel.dataset.loaded = 'true';
      } catch (_) {
          if (!after) delete panel.dataset.loaded;
          status.textContent = 'Discussion replies are temporarily unavailable.';
          if (!after) retry.hidden = false;
      } finally {
          stop?.();
      }
  }

  function renderDiscussionReplies(content, replies) {
      const actions = document.getElementById('communitySuggestionActions');
      const ownActions = document.getElementById('communityOwnReplyActions');
      let html = '';
      replies.forEach(r => {
          const likedClass = r.is_liked ? 'liked' : '';
          const name = r.is_official ? 'DocoDive Official' : (r.username || 'Deleted user');
          const profile = r.user_id && r.username ? `/user/profile/${encodeURIComponent(r.username)}` : '';
          const author = profile ? `<a href="${profile}" class="feedback-author-link">${escapeHTML(name)}</a>` : escapeHTML(name);
          const avatarHtml = profile && r.avatar_url
              ? `<img src="${safeURL(r.avatar_url)}" class="reply-avatar" width="32" height="32" alt="">`
              : `<span class="reply-avatar-fallback" aria-hidden="true">${escapeHTML(name[0].toUpperCase())}</span>`;
          const ownReply = !r.is_official && userLoggedIn && currentUserId == r.user_id;
          html += `
          <div class="reply-item d-flex gap-2 align-items-start" id="reply-${r.id}" data-moderation-item data-own-reply>
              ${avatarHtml}
              <div class="flex-grow-1 min-width-0">
                  <div class="d-flex justify-content-between gap-2">
                      <div class="min-width-0 reply-meta"><span class="official-review-name"><strong>${author}</strong>${window.DocoDiveStaffTick?.(r.staff_badge) || ''}</span> <small class="text-muted">${escapeHTML(r.created_at)}</small></div>
                      ${ownReply ? `
                      <div class="three-dot-menu flex-shrink-0">
                          <button type="button" class="btn btn-sm btn-light rounded-circle" data-bs-toggle="dropdown" aria-label="Reply actions"><i class="bi bi-three-dots"></i></button>
                          <div class="dropdown-menu dropdown-menu-end">
                              <a class="dropdown-item" href="#" onclick="startEditReply(${r.id})"><i class="bi bi-pencil me-2"></i>Edit</a>
                              <a class="dropdown-item text-danger" href="#" onclick="deleteReply(${r.id})"><i class="bi bi-trash me-2"></i>Delete</a>
                          </div>
                      </div>` : ''}
                  </div>
                  <div class="reply-message-container" id="reply-message-container-${r.id}">
                      <span id="reply-message-${r.id}" data-official-reply-text>${escapeHTML(r.message)}</span>
                      ${ownReply ? `
                      <div class="d-none" id="edit-reply-${r.id}">
                          <textarea class="form-control form-control-sm edit-textarea" rows="2" id="edit-reply-textarea-${r.id}" aria-label="Edit your reply" maxlength="5000">${escapeHTML(r.message)}</textarea>
                          <div class="inline-edit-btns mt-2">
                              <button class="btn btn-sm btn-primary" onclick="saveEditReply(event, ${r.id})"><span class="btn-text">Save</span><span class="book-spinner" style="font-size:0.8rem;"><i class="bi bi-book"></i></span></button>
                              <button class="btn btn-sm btn-outline-secondary" onclick="cancelEditReply(${r.id})">Cancel</button>
                          </div>
                      </div>` : ''}
                  </div>
                  <button type="button" class="like-btn ${likedClass}" data-reply-id="${r.id}" aria-label="Support this reply" aria-pressed="${r.is_liked ? 'true' : 'false'}" onclick="toggleReplyLike(${r.id}, this)"><svg class="site-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20.8 5.6a5.4 5.4 0 0 0-8.8 1 5.4 5.4 0 0 0-8.8 6.2L12 21l8.8-8.2a5.4 5.4 0 0 0 0-7.2Z"/></svg> <span class="like-count">${Number(r.like_count) || 0}</span></button>
              </div>
          </div>`;
      });
      content.innerHTML = html;
      if (actions) replies.forEach(reply => {
          const row = document.getElementById(`reply-${reply.id}`);
          if (!row) return;
          const fragment = (reply.own_official_reply && ownActions ? ownActions : actions).content.cloneNode(true);
          fragment.querySelectorAll('[data-target]').forEach(button => { button.dataset.target = reply.id; button.dataset.kind = 'suggestion-thread'; });
          row.querySelector('.reply-message-container').after(fragment);
      });
  }

async function toggleReplyLike(replyId, element) { return sendSuggestionVote(`/feedback/reply/${replyId}/like`,element); }

  function startEditFeedback(feedbackId) {
      document.getElementById('message-' + feedbackId).classList.add('d-none');
      document.getElementById('edit-message-' + feedbackId).classList.remove('d-none');
  }
  async function saveEditFeedback(event, feedbackId) {
      const btn = event.target.closest('button');
      setButtonLoading(btn);
      const newMsg = document.getElementById('edit-textarea-' + feedbackId).value.trim();
      if (!newMsg) { resetButton(btn); return; }
      try {
          const res = await fetch(`/feedback/${feedbackId}/edit`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'XMLHttpRequest' },
              body: new URLSearchParams({ message: newMsg })
          });
          if (res.ok && !res.redirected) {
              document.getElementById('message-' + feedbackId).textContent = newMsg;
              cancelEditFeedback(feedbackId);
          } else alert('Failed to save.');
      } catch(e) { alert('Network error.'); }
      resetButton(btn);
  }
  function cancelEditFeedback(feedbackId) {
      document.getElementById('message-' + feedbackId).classList.remove('d-none');
      document.getElementById('edit-message-' + feedbackId).classList.add('d-none');
  }

  function startEditOfficialReply(feedbackId) {
      document.getElementById('official-reply-text-' + feedbackId).classList.add('d-none');
      document.getElementById('edit-official-reply-' + feedbackId).classList.remove('d-none');
  }
  async function saveEditOfficialReply(event, feedbackId) {
      const btn = event.target.closest('button');
      setButtonLoading(btn);
      const newReply = document.getElementById('edit-official-textarea-' + feedbackId).value.trim();
      if (!newReply) { resetButton(btn); return; }
      try {
          const res = await fetch(`/feedback/${feedbackId}/official-reply/edit`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'XMLHttpRequest' },
              body: new URLSearchParams({ reply: newReply })
          });
          if (res.ok && !res.redirected) location.reload();
          else alert('Failed to save.');
      } catch(e) { alert('Network error.'); }
      resetButton(btn);
  }
  function cancelEditOfficialReply(feedbackId) {
      document.getElementById('official-reply-text-' + feedbackId).classList.remove('d-none');
      document.getElementById('edit-official-reply-' + feedbackId).classList.add('d-none');
  }

  function startEditReply(replyId) {
      document.getElementById('reply-message-' + replyId).classList.add('d-none');
      document.getElementById('edit-reply-' + replyId).classList.remove('d-none');
  }
  async function saveEditReply(event, replyId) {
      const btn = event.target.closest('button');
      setButtonLoading(btn);
      const newMsg = document.getElementById('edit-reply-textarea-' + replyId).value.trim();
      if (!newMsg) { resetButton(btn); return; }
      try {
          const res = await fetch(`/feedback/reply/${replyId}/edit`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'XMLHttpRequest' },
              body: new URLSearchParams({ message: newMsg })
          });
          if (res.ok && !res.redirected) {
              document.getElementById('reply-message-' + replyId).textContent = newMsg;
              cancelEditReply(replyId);
          } else alert('Failed to save.');
      } catch(e) { alert('Network error.'); }
      resetButton(btn);
  }
  function cancelEditReply(replyId) {
      document.getElementById('reply-message-' + replyId).classList.remove('d-none');
      document.getElementById('edit-reply-' + replyId).classList.add('d-none');
  }

async function deleteSuggestionItem(url, question) {
  if (!await toast.confirm(question, {title:'Confirm deletion',confirmText:'Delete',type:'danger'})) return;
  try {
    const response=await fetch(url,{method:'POST',headers:{'X-Requested-With':'XMLHttpRequest'}});
    if (!response.ok || response.redirected) throw Error('Could not delete this item. Please try again.');
    location.reload();
  } catch (error) { alert(error.message || 'Connection error. Please try again.'); }
}
async function deleteFeedback(id) { return deleteSuggestionItem(`/feedback/${id}/delete`,'Delete this suggestion?'); }
async function deleteOfficialReply(id) { return deleteSuggestionItem(`/feedback/${id}/official-reply/delete`,'Remove official reply?'); }
async function deleteReply(id) { return deleteSuggestionItem(`/feedback/reply/${id}/delete`,'Delete this reply?'); }

  document.addEventListener('DOMContentLoaded', () => {
      const board = document.querySelector('[data-suggestion-board]');
      if (!board) return;
      const cards = [...board.querySelectorAll('[data-suggestion-card]')];
      const search = board.querySelector('[data-suggestion-search]');
      let filter = 'all';
      function filterIdeas() {
        const query = search.value.trim().toLowerCase(); let visible = 0;
        for (const card of cards) {
          card.hidden = !((filter === 'all' || card.dataset.answered === 'true') && card.textContent.toLowerCase().includes(query));
          if (!card.hidden) visible++;
        }
        board.querySelector('[data-suggestion-count]').textContent = `Showing ${visible} of ${cards.length} suggestions on this page`;
        board.querySelector('[data-suggestion-empty]').hidden = visible !== 0;
        for (const tab of board.querySelectorAll('[data-suggestion-filter]')) tab.setAttribute('aria-pressed',String(tab.dataset.suggestionFilter === filter));
      }
      const serverSearch = board.querySelector('[data-server-search]');
      if (!serverSearch) search.addEventListener('input',filterIdeas);
      board.addEventListener('click', async event => {
        const tab = event.target.closest('[data-suggestion-filter]');
        if (tab) { filter = tab.dataset.suggestionFilter; filterIdeas(); }
        const discussion = event.target.closest('[data-suggestion-discussion]');
        if (discussion) {
          const feedbackId = discussion.dataset.suggestionDiscussion;
          const panel = document.getElementById('replies-' + feedbackId);
          const open = discussion.getAttribute('aria-expanded') !== 'true';
          setDiscussionExpanded(discussion, panel, open);
          if (open && !panel.dataset.loaded) await loadReplies(feedbackId, discussion, panel);
        }
        const retry = event.target.closest('[data-discussion-retry]');
        if (retry) {
          const feedbackId = retry.dataset.discussionRetry;
          const panel = document.getElementById('replies-' + feedbackId);
          const toggle = document.querySelector(`[data-suggestion-discussion="${feedbackId}"]`);
          toggle.focus();
          await loadReplies(feedbackId, toggle, panel);
        }
        const more = event.target.closest('[data-discussion-more]');
        if (more) {
          const feedbackId = more.dataset.discussionMore;
          const panel = document.getElementById('replies-' + feedbackId);
          await loadReplies(feedbackId, more, panel, more.dataset.after);
        }
      });
      if (!serverSearch) filterIdeas();
      const linkedSuggestion = /^#suggestion-([1-9]\d*)$/.exec(location.hash);
      if (linkedSuggestion) {
        const discussion = board.querySelector(`[data-suggestion-discussion="${linkedSuggestion[1]}"]`);
        if (discussion) discussion.click();
      }
  });
