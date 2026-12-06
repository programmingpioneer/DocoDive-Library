"""Normalize legacy formatting as plain text, never mark notification data safe."""
from datetime import datetime, timezone
from html import unescape
import json
import re
from urllib.parse import unquote, urlsplit

_BLOCK = re.compile(r'<(script|style|iframe|object)\b[^>]*>.*?</\1\s*>', re.I | re.S)
_BREAK = re.compile(r'<\s*(?:br\b[^>]*|/?(?:p|div|li)\b[^>]*)>', re.I)
_FORMATTING = re.compile(r'<\s*/?\s*(?:strong|b|em|i|small|span|a|u|s|mark|img|svg|path)\b[^>]*>', re.I)


def notification_text(value):
    """Strip only old formatting, preserve ordinary comparisons and title text.

    The result remains untrusted plain text: templates must autoescape it and
    clients must assign textContent. Encoded old tags are normalized as well.
    """
    text = str(value or '')
    for _ in range(2):
        text = unescape(text)
    text = _BLOCK.sub('', text)
    text = _BREAK.sub(' ', text)
    text = _FORMATTING.sub('', text)
    return ' '.join(text.split())


_BOOK_PATH = re.compile(r'/book/(?:[^/]+/)?([0-9]{1,19})\Z')
_RELATED_PAGES = {'/books', '/books/categories', '/feedback', '/reviews', '/contact',
                  '/community-guidelines', '/user/upload', '/user/settings', '/help'}
_PRESENTATION = {
    'approval': ('Your book has been approved', 'Approved', 'book', 'success'),
    'rejection': ('Your book was rejected', 'Rejected', 'book', 'error'),
    'new_book': ('New in the library', 'Book update', 'book', 'library'),
    'reply': ('A reply to your comment', 'Reply', 'reply', 'conversation'),
    'general_comment': ('A new comment on your book', 'Comment', 'message', 'conversation'),
    'moderation': ('Community moderation update', 'Moderation', 'shield', 'notice'),
}


def notification_destination(value):
    if not isinstance(value, str) or not value.startswith('/') or len(value) > 2048:
        return None, None
    decoded = unquote(value)
    if decoded.startswith('//') or '\\' in decoded or any(ord(char) < 32 or ord(char) == 127 for char in decoded):
        return None, None
    path = unquote(urlsplit(value).path)
    if any(part in ('.', '..') for part in path.split('/')):
        return None, None
    match = _BOOK_PATH.fullmatch(path)
    if match:
        book_id = int(match[1])
        return (value, book_id) if 0 < book_id <= 2**63 - 1 else (None, None)
    return (value, None) if path in _RELATED_PAGES else (None, None)


def notification_rows(cursor, rows, official_actor=None, *, resolve_links=True):
    """Present a bounded owner-scoped result set and resolve related books in one query."""
    result, book_ids, actor_ids = [], set(), set()
    for item_id, message, raw_link, is_read, created_at, kind, raw_metadata in rows:
        try:
            metadata = json.loads(raw_metadata) if raw_metadata else {}
        except (TypeError, ValueError):
            metadata = {}
        if not isinstance(metadata, dict):
            metadata = {}
        display_kind = 'moderation' if metadata.get('moderation_reference') else kind
        title, label, glyph, tone = _PRESENTATION.get(display_kind, ('Notification', 'System', 'bell', 'notice'))
        link, related_book = notification_destination(raw_link) if resolve_links else (None, None)
        actor_id = metadata.get('actor_user_id') if display_kind in ('reply', 'general_comment') else metadata.get('uploader_id')
        if not isinstance(actor_id, int) or not 0 < actor_id <= 2**63 - 1:
            actor_id = None
        if related_book:
            book_ids.add(related_book)
        if actor_id and official_actor:
            actor_ids.add(actor_id)
        try:
            date = datetime.fromisoformat(str(created_at).replace('Z', '+00:00')) if created_at else None
            if date:
                date = date.astimezone(timezone.utc) if date.tzinfo else date.replace(tzinfo=timezone.utc)
        except ValueError:
            date = None
        result.append(dict(id=item_id, message=str(message or '') if display_kind == 'moderation' else notification_text(message),
                           link=link, is_read=bool(is_read), created_at=date.isoformat() if date else None,
                           time_label=date.strftime('%d %b %Y, %H:%M UTC') if date else None,
                           type=kind or 'info', display_kind=display_kind, metadata=metadata,
                           title=title, label=label, glyph=glyph, tone=tone,
                           related_book=related_book, actor_id=actor_id, link_unavailable=bool(raw_link and not link)))
    books, actors = {}, {}
    if book_ids:
        markers = ','.join(['%s'] * len(book_ids))
        cursor.execute(f"SELECT id,title,image_url FROM documents WHERE id IN ({markers}) "
                       "AND approved = 1 AND COALESCE(status, 'approved') = 'approved'", tuple(sorted(book_ids)))
        books = {row[0]: row[1:] for row in cursor.fetchall()}
    if actor_ids:
        markers = ','.join(['%s'] * len(actor_ids))
        cursor.execute(f"SELECT id,first_name,last_name,username,avatar_url FROM users WHERE id IN ({markers})", tuple(sorted(actor_ids)))
        actors = {row[0]: row[1:] for row in cursor.fetchall()}
    for entry in result:
        related_book = entry.pop('related_book')
        actor_id = entry.pop('actor_id')
        if related_book in books:
            entry['book_title'], entry['book_cover'] = books[related_book]
        elif related_book:
            entry.update(link=None, link_unavailable=True)
        if actor_id in actors:
            first, last, username, avatar = actors[actor_id]
            entry.update(actor_name=' '.join(part.strip() for part in (first, last) if part and part.strip()) or username,
                         actor_avatar=avatar)
        entry['is_official_actor'] = bool(official_actor and actor_id and official_actor(actor_id))
        entry['action_label'] = ('View book' if entry['link'] and related_book else 'View submission'
                                 if entry['type'] == 'rejection' and entry['link'] else 'Open related page')
    return result
