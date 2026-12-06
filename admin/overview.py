"""Read-only counts and recent committed records for the Studio dashboard."""

from datetime import datetime, timedelta, timezone
import re

from flask import current_app, url_for
from mysql.connector import Error as ConnectorError

from database_resilience import DatabaseUnavailable

from .directories import BOOK_STATUS


QUEUE_COUNTS = {
    "deletions": ("SELECT COUNT(*) FROM account_deletions WHERE status=%s", ("requested",)),
    "help": (
        "SELECT COUNT(*) FROM support_articles a JOIN support_article_revisions r "
        "ON r.article_id=a.id AND r.revision=a.current_revision WHERE r.state=%s",
        ("pending",),
    ),
    "issues": ("SELECT COUNT(*) FROM support_tickets WHERE state=%s", ("escalated",)),
}

BOOK_EVENTS = {
    "submitted": "Book submitted",
    "book_approved": "Book approved",
    "book_rejected": "Book rejected",
    "book_edited": "Book metadata updated",
    "book_removed": "Book removed",
}


def optional_read(label, read):
    try:
        return read()
    except (ConnectorError, DatabaseUnavailable):
        current_app.logger.warning("Studio overview section unavailable: %s", label)
        return None


def overview_data(query, user_id, owner_id, *, now=None):
    counts = dict(query(f"SELECT {BOOK_STATUS},COUNT(*) FROM documents d GROUP BY 1"))
    total = sum(counts.values())
    published = counts.get("approved", 0)
    recent = query(
        f"SELECT d.id,d.title,c.level,d.created_at,{BOOK_STATUS},d.image_url "
        "FROM documents d LEFT JOIN categories c ON c.id=d.category_id "
        "ORDER BY d.created_at DESC,d.id DESC LIMIT 5"
    )
    additions = []
    for book_id, title, category, created, status, cover in recent:
        # Reuse the existing cover route, which independently checks the stored asset and its ACL.
        local_cover = isinstance(cover, str) and re.fullmatch(
            rf"/book-cover/{book_id}/[A-Za-z0-9_.-]+\.(?i:png|jpe?g|gif|webp)", cover
        )
        additions.append({
            "id": book_id, "title": title, "level": category, "created_at": str(created) if created else None,
            "status": status, "url": url_for("admin.edit_book", book_id=book_id),
            "cover": cover if local_cover and status in ("approved", "pending") else None,
        })

    def count(sql, args=()):
        return int(query(sql, args, one=True)[0])

    totals = {
        "total_books": total, "published_books": published,
        "rejected_books": counts.get("rejected", 0), "other_books": counts.get("other", 0),
        "total_users": count("SELECT COUNT(*) FROM users"),
        "total_categories": count("SELECT COUNT(*) FROM categories"),
        "recent_uploads": additions,
        "queues": {"books": counts.get("pending", 0)},
    }
    for key, (sql, args) in QUEUE_COUNTS.items():
        totals["queues"][key] = optional_read(key, lambda: count(sql, args))
    if str(user_id) == owner_id:
        totals["queues"]["support"] = optional_read("support", lambda: count(
            "SELECT COUNT(*) FROM team_grants g JOIN users u ON u.id=g.user_id "
            "LEFT JOIN account_deletions d ON d.user_id=u.id WHERE g.role=%s AND g.active=1 "
            "AND u.verified=1 AND g.user_id<>%s AND (d.status IS NULL OR d.status NOT IN (%s,%s,%s))",
            ("support", user_id, "requested", "approved", "deleted"),
        ))

    def latest_sign_in():
        row = query(
            "SELECT created_at FROM admin_login_sessions WHERE user_id=%s ORDER BY created_at DESC LIMIT 1",
            (user_id,), one=True,
        )
        return str(row[0]) if row else None

    def recent_audit():
        current = now or datetime.now(timezone.utc)
        actions = ",".join(["%s"] * len(BOOK_EVENTS))
        rows = query(
            "SELECT e.action,e.subject_id,u.username,e.created_at,d.id FROM support_workflow_events e "
            "LEFT JOIN users u ON u.id=e.actor_id LEFT JOIN documents d ON d.id=CAST(e.subject_id AS UNSIGNED) "
            f"WHERE e.subject_kind IN (%s,%s) AND e.action IN ({actions}) AND e.created_at>=%s AND e.created_at<=%s "
            "ORDER BY e.created_at DESC,e.id DESC LIMIT 5",
            ("book", "upload", *BOOK_EVENTS, (current - timedelta(days=30)).replace(tzinfo=None),
             current.replace(tzinfo=None)),
        )
        return [
            {"action": BOOK_EVENTS[action], "book_id": subject, "actor": actor, "created_at": str(created),
             "url": url_for("admin.edit_book", book_id=book_id) if book_id and action != "book_removed" else None}
            for action, subject, actor, created, book_id in rows
        ]

    totals["latest_sign_in"] = optional_read("sign-in", latest_sign_in)
    totals["recent_audit"] = optional_read("audit", recent_audit)
    return totals
