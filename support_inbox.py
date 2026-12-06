"""Bounded read models for the three existing Official Support inbox sources."""

from datetime import date, timedelta
import re
import sqlite3

from flask import abort, current_app
from mysql.connector.errors import Error as DatabaseError

from community_presentation import official_review_reply_body
from database_resilience import DatabaseUnavailable


SOURCES = {
    "suggestions": (
        "feedback", "f", "f.subject", "f.message", "NULL", "NULL", "NULL",
        "FROM user_feedback f LEFT JOIN users u ON u.id=f.user_id", "1=1",
    ),
    "reviews": (
        "review", "r", "COALESCE(d.title,'DocoDive feedback')", "r.comment", "r.book_id", "d.title", "r.rating",
        "FROM reviews r JOIN users u ON u.id=r.user_id LEFT JOIN documents d ON d.id=r.book_id",
        "(r.book_id IS NULL OR d.approved=1)",
    ),
    "comments": (
        "comment", "c", "d.title", "c.comment", "c.book_id", "d.title", "NULL",
        "FROM book_comments c JOIN users u ON u.id=c.user_id JOIN documents d ON d.id=c.book_id",
        "(c.parent_id IS NULL OR c.parent_id=0) AND d.approved=1",
    ),
}

PAGE_SIZE = 15
HISTORY_SIZE = 20
PERSON_FIELDS = "u.username,u.first_name,u.last_name,u.avatar_url"


def positive_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{0,18}", value):
        return None
    key = int(value)
    return key if key < 2**63 else None


def filters_from(params):
    kind, status = params.get("kind", "suggestions"), params.get("status", "")
    days, day = params.get("days", ""), params.get("day", "")
    sort, page = params.get("sort", "newest"), params.get("page", "1")
    if (kind not in SOURCES or status not in ("", "pending", "replied")
            or days not in ("", "7", "30", "90") or sort not in ("newest", "oldest")
            or not re.fullmatch(r"[1-9][0-9]{0,8}", page)):
        abort(400)
    if day:
        try:
            parsed = date.fromisoformat(day)
            if parsed.isoformat() != day or parsed == date.max:
                abort(400)
        except ValueError:
            abort(400)
    raw = params.get("item")
    item = positive_id(raw)
    if raw is not None and item is None:
        abort(404)
    return dict(kind=kind, status=status, days=days, day=day, sort=sort,
                page=int(page), q=params.get("q", "").strip()[:100], item=item)


def person(username, first, last, avatar, fallback="Reader"):
    name = " ".join(part for part in (first, last) if part).strip()
    # Use public avatar URLs only, with no inline or protocol-relative content.
    if not isinstance(avatar, str) or not re.match(r"^(https://[^/]+/|/static/)", avatar):
        avatar = None
    return {"name": name or username or fallback, "avatar": avatar}


def optional_ticket_data(label, read):
    try:
        return read()
    except (DatabaseError, DatabaseUnavailable) as error:
        current_app.logger.warning("Support inbox %s unavailable: %s", label, type(error).__name__)
        return None
    except sqlite3.OperationalError as error:
        # Some disposable route fixtures deliberately omit the ticket migration.
        if "no such table: support_tickets" not in str(error):
            raise
        return None


def linked_tickets(query, kind, item):
    rows = query(
        "SELECT id,title,state FROM support_tickets WHERE inbox_kind=%s AND inbox_id=%s "
        "ORDER BY updated_at DESC,id DESC LIMIT 5", (kind, item)
    )
    return [dict(id=key, title=title, state=state) for key, title, state in rows]


def official_author(service, owner):
    from admin.official_profile import representative

    if not owner:
        return {"name": "DocoDive Official", "avatar": None, "verified": False}
    profile = representative(service.store, owner)
    if not profile or not profile["verified"] or not service.has_role(owner, "support"):
        return {"name": "DocoDive Official", "avatar": None, "verified": False}
    return {**person(profile["display_name"], None, None, profile["avatar"]), "verified": True}


def history(query, kind, selected, owner, official):
    target = selected["id"]
    if kind == "suggestions":
        source = (
            "SELECT b.id,b.message,b.created_at,b.user_id," + PERSON_FIELDS +
            ",EXISTS(SELECT 1 FROM team_reply_audit a WHERE a.target_kind='suggestion-thread' "
            "AND a.reply_id=b.id AND a.public_user_id=b.user_id) "
            "FROM feedback_replies b LEFT JOIN users u ON u.id=b.user_id WHERE b.feedback_id=%s"
        )
        args = (target,)
    else:
        source = (
            "SELECT b.id,b.comment,b.created_at,b.user_id," + PERSON_FIELDS +
            ",EXISTS(SELECT 1 FROM team_reply_audit a WHERE a.target_kind=%s AND a.target_id=%s "
            "AND a.reply_id=b.id AND a.public_user_id=b.user_id) "
            "FROM book_comments b LEFT JOIN users u ON u.id=b.user_id WHERE b.parent_id=%s "
            "AND (b.book_id=%s OR (b.book_id IS NULL AND %s IS NULL))"
        )
        args = (selected["reply_kind"], target, -target if kind == "reviews" else target,
                selected["book_id"], selected["book_id"])
    rows = query(source + " ORDER BY b.created_at DESC,b.id DESC LIMIT %s", (*args, HISTORY_SIZE + 1))
    messages = []
    for key, body, stamp, sender_id, username, first, last, avatar, audited in rows[:HISTORY_SIZE]:
        current_official = str(sender_id) == str(owner) and official["verified"]
        sender = official if current_official else person(username, first, last, avatar)
        messages.append(dict(id=key, body=official_review_reply_body(body) if kind == "reviews" and (audited or current_official) else body,
                             stamp=stamp, sender=sender, official=bool(current_official or audited),
                             verified=current_official))
    if kind == "suggestions" and selected["announcement"] is not None:
        record = query(
            "SELECT f.official_replied_at,a.public_user_id," + PERSON_FIELDS +
            " FROM user_feedback f LEFT JOIN team_reply_audit a ON a.id=(SELECT MAX(h.id) "
            "FROM team_reply_audit h WHERE h.target_kind='feedback' AND h.target_id=f.id AND h.reply_id=f.id) "
            "LEFT JOIN users u ON u.id=a.public_user_id WHERE f.id=%s", (target,), one=True,
        )
        if record:
            stamp, author, *fields = record
            current_official = str(author) == str(owner) and official["verified"]
            sender = official if current_official else person(*fields, fallback="DocoDive Official")
            messages.append(dict(id=0, body=selected["announcement"], stamp=stamp, sender=sender,
                                 official=True, verified=current_official))
    messages.sort(key=lambda message: (str(message["stamp"] or ""), message["id"]))
    return messages, len(rows) > HISTORY_SIZE


def reply_predicate(kind, owner):
    if kind == "suggestions":
        return "f.official_reply IS NOT NULL", ()
    reply_kind, alias, _, _, book_id, *_ = SOURCES[kind]
    item_id = f"{alias}.id"
    parent = f"-{item_id}" if kind == "reviews" else item_id
    return (
        f"EXISTS(SELECT 1 FROM book_comments b WHERE b.parent_id={parent} "
        f"AND (b.book_id={book_id} OR (b.book_id IS NULL AND {book_id} IS NULL)) AND "
        "(b.user_id=%s OR EXISTS(SELECT 1 FROM team_reply_audit a WHERE a.target_kind=%s "
        f"AND a.target_id={item_id} AND a.reply_id=b.id AND a.public_user_id=b.user_id)))"
    ), (owner, reply_kind)


def inbox_select(kind, replied, *, excerpt=False):
    _, alias, title, body, book_id, book_title, rating, *_ = SOURCES[kind]
    extra = "f.official_reply" if kind == "suggestions" else "NULL"
    if excerpt:
        body, extra = f"SUBSTR({body},1,360)", f"SUBSTR({extra},1,360)"
    return (
        f"SELECT {alias}.id AS item_id,{title} AS subject,{body} AS body,{alias}.created_at AS stamp,"
        f"{book_id} AS book_id,{book_title} AS book_title,{rating} AS rating,{PERSON_FIELDS},"
        f"{extra} AS announcement,CASE WHEN {replied} THEN 1 ELSE 0 END AS replied"
    )


def conversation(row, kind):
    key, subject, text, created, book, context, stars, username, first, last, avatar, announcement, answered = row
    return dict(id=key, title=subject, body=text, stamp=created, book_id=book, book=context, rating=stars,
                author=person(username, first, last, avatar), reply_kind=SOURCES[kind][0],
                announcement=announcement, replied=bool(answered))


def inbox_preview(query, kind, owner, limit, *, pending_only=False):
    _, alias, _, _, _, _, _, tables, visible = SOURCES[kind]
    replied, args = reply_predicate(kind, owner)
    sql = f"{inbox_select(kind, replied, excerpt=True)} {tables} WHERE {visible}"
    if pending_only:
        sql += f" AND NOT ({replied})"
        args = (*args, *args)
    rows = query(sql + f" ORDER BY {alias}.created_at DESC,{alias}.id DESC LIMIT %s", (*args, limit))
    return [conversation(row, kind) for row in rows]


def load_inbox(service, filters):
    query = service.store.query
    kind = filters["kind"]
    reply_kind, alias, title, body, _, _, _, tables, visible = SOURCES[kind]
    owner = service.owner_id()
    item_id, stamp = f"{alias}.id", f"{alias}.created_at"
    replied, args = reply_predicate(kind, owner)
    where, where_args = [visible], []
    if filters["q"]:
        where.append(f"LOWER(CONCAT({title},' ',COALESCE({body},''),' ',COALESCE(u.username,''))) LIKE %s ESCAPE '!'")
        literal = filters["q"].lower().replace("!", "!!").replace("%", "!%").replace("_", "!_")
        where_args.append(f"%{literal}%")
    today = service.clock().date()
    if filters["day"]:
        day = date.fromisoformat(filters["day"])
        where.append(f"{stamp}>=%s AND {stamp}<%s")
        where_args += [day, day + timedelta(days=1)]
    elif filters["days"]:
        where.append(f"{stamp}>=%s AND {stamp}<%s")
        where_args += [today - timedelta(days=int(filters["days"]) - 1), today + timedelta(days=1)]
    scope = f"{tables} WHERE " + " AND ".join(where)
    all_count, pending = query(
        f"SELECT COUNT(*),COALESCE(SUM(CASE WHEN {replied} THEN 0 ELSE 1 END),0) {scope}",
        (*args, *where_args), one=True,
    )
    status = filters["status"]
    total = pending if status == "pending" else (all_count - pending if status == "replied" else all_count)
    pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(filters["page"], pages)
    direction = "ASC" if filters["sort"] == "oldest" else "DESC"
    select = f"{inbox_select(kind, replied)} {scope}"
    # A derived table lets both MySQL/TiDB and the disposable SQLite fixtures filter the
    # computed state without repeating its subquery in the WHERE clause.
    def matching(suffix="", values=()):
        state = {"pending": " AND result.replied=0", "replied": " AND result.replied=1"}.get(status, "")
        return f"SELECT * FROM ({select}{suffix}) result WHERE 1=1{state}", (*args, *where_args, *values)

    sql, params = matching()
    items = [conversation(row, kind) for row in query(
        f"{sql} ORDER BY result.stamp {direction}, result.item_id {direction} LIMIT %s OFFSET %s",
        (*params, PAGE_SIZE, (page - 1) * PAGE_SIZE),
    )]
    requested = filters["item"]
    selected = next((item for item in items if item["id"] == requested), None) if requested else (items[0] if items else None)
    if requested and not selected:
        sql, params = matching(f" AND {item_id}=%s", (requested,))
        row = query(sql, params, one=True)
        selected = conversation(row, kind) if row else None

    def referral_count():
        return query(
            "SELECT COUNT(DISTINCT t.inbox_id) FROM support_tickets t WHERE t.inbox_kind=%s "
            f"AND t.state=%s AND EXISTS(SELECT 1 {scope} AND {item_id}=t.inbox_id)",
            (kind, "escalated", *where_args), one=True,
        )[0]

    replied_today = query(
        "SELECT COUNT(*) FROM team_reply_audit WHERE target_kind=%s AND created_at>=%s AND created_at<%s",
        (reply_kind, today, today + timedelta(days=1)), one=True,
    )[0]
    stats = {"conversations": all_count, "pending": pending, "replied_today": replied_today,
             "referred": optional_ticket_data("referral count", referral_count)}
    official = official_author(service, owner) if selected else None
    replies, has_earlier = history(query, kind, selected, owner, official) if selected else ([], False)
    tickets = optional_ticket_data("linked tickets", lambda: linked_tickets(query, kind, selected["id"])) if selected else []
    return dict(conversations=items, selected_conversation=selected, history=replies, earlier_replies=has_earlier,
                linked_tickets=tickets, official=official, total=total, page=page, pages=pages, inbox_stats=stats)
