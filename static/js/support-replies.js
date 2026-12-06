const replyFocus = document.querySelector('[data-reply-focus]');
replyFocus?.focus({preventScroll: true});

const replyUrl = document.querySelector('[data-reply-url]');
const copyReply = document.querySelector('[data-copy-reply]');
if (replyUrl && copyReply) {
  replyUrl.value = new URL(replyUrl.value, location.origin).href;
  if (navigator.clipboard?.writeText) {
    copyReply.hidden = false;
    copyReply.addEventListener('click', async () => {
      const status = document.querySelector('[data-copy-status]');
      try {
        await navigator.clipboard.writeText(replyUrl.value);
        status.textContent = 'Link copied.';
      } catch {
        replyUrl.focus();
        replyUrl.select();
        status.textContent = 'Copy the selected link.';
      }
    });
  }
}
