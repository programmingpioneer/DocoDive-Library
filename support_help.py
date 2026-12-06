"""The Support help workspace read model, scoped to own revisions and exact live content."""

from flask import abort
import re


SUPPORT_ARTICLE_STATES = {
    "": "All articles", "published": "Published", "pending": "Pending review", "draft": "Drafts",
    "approved": "Approved", "changes_requested": "Changes requested", "rejected": "Rejected",
}
SORT_LABELS = {"updated": "Last updated", "oldest": "Oldest updated", "title": "Title"}
PAGE_SIZE = 10


def article_filters(params, types):
    state = params.get("state", "")
    kind = params.get("kind", "")
    sort = params.get("sort", "updated")
    page = params.get("page", "1")
    if (state not in SUPPORT_ARTICLE_STATES or kind and kind not in types
            or sort not in SORT_LABELS or not re.fullmatch(r"[1-9][0-9]{0,7}", page)):
        abort(400)
    return {"state": state, "kind": kind, "sort": sort,
            "page": int(page), "q": params.get("q", "").strip()[:100]}


def support_help_list(query, actor, filters):
    # A teammate sees only the live revision while another author's replacement is private.
    base = (
        " FROM support_articles a JOIN support_article_revisions latest "
        "ON latest.article_id=a.id AND latest.revision=a.current_revision "
        "LEFT JOIN support_article_revisions live ON live.article_id=a.id "
        "AND live.revision=a.published_revision AND live.state='published' "
        "JOIN support_article_revisions r ON r.article_id=a.id AND r.revision="
    )
    own_or_live = base + "CASE WHEN latest.author_id=%s THEN latest.revision ELSE live.revision END "
    published = base + "live.revision "
    totals = {key: 0 for key in SUPPORT_ARTICLE_STATES}
    kind_counts = {}
    for state, kind, count, live_count in query(
        "SELECT r.state,r.kind,COUNT(*),SUM(CASE WHEN live.revision IS NULL THEN 0 ELSE 1 END)"
        + own_or_live + " GROUP BY r.state,r.kind", (actor,),
    ):
        totals[""] += count
        totals["published"] += int(live_count)
        if state in totals and state != "published":
            totals[state] += count
        kind_counts[kind] = kind_counts.get(kind, 0) + count

    state, kind, q = (filters[key] for key in ("state", "kind", "q"))
    scope = published if state == "published" else own_or_live
    args = [] if state == "published" else [actor]
    conditions = []
    if state and state != "published":
        conditions.append("r.state=%s")
        args.append(state)
    if kind:
        conditions.append("r.kind=%s")
        args.append(kind)
    if q:
        conditions.append("(LOWER(r.title) LIKE %s ESCAPE '!' OR LOWER(r.body) LIKE %s ESCAPE '!')")
        value = q.lower().replace("!", "!!").replace("%", "!%").replace("_", "!_")
        args += [f"%{value}%"] * 2
    where = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    total = query("SELECT COUNT(*)" + scope + where, tuple(args), one=True)[0]
    pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(filters["page"], pages)
    order = {"updated": "last_update DESC", "oldest": "last_update ASC", "title": "LOWER(r.title) ASC"}[filters["sort"]]
    rows = query(
        "SELECT a.id,r.revision,r.title,SUBSTR(r.body,1,180),r.kind,r.state,live.revision,u.username,"
        "CASE WHEN r.state='published' THEN COALESCE(r.published_at,r.created_at) ELSE a.updated_at END AS last_update"
        + scope + " LEFT JOIN users u ON u.id=r.author_id" + where + f" ORDER BY {order},a.id LIMIT %s OFFSET %s",
        (*args, PAGE_SIZE, (page - 1) * PAGE_SIZE),
    )
    keys = ("id", "revision", "title", "summary", "kind", "state", "published", "author", "updated")
    return dict(items=[dict(zip(keys, row)) for row in rows], counts=totals, kind_counts=kind_counts,
                total=total, page=page, pages=pages, first=(page - 1) * PAGE_SIZE + 1 if total else 0,
                last=min(page * PAGE_SIZE, total))
