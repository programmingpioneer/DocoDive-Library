"""Read-only Studio design fixture, isolated from application startup and services.

Run with ``python scripts/studio_design_preview.py`` and open
http://127.0.0.1:5025/preview. ``--check`` renders Studio and Support screens without
starting a server. Importing this module neither creates nor starts an app.

StudioTests supplies the in-memory test database, fixed test identity and stub
services. Its AST-only inspection of app.py registers URL shapes; app.py is never
imported or evaluated. No environment/configuration file is loaded.
"""

from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path
import json
import re
import sys

from flask import Response, jsonify, render_template, request, session, url_for
from markupsafe import escape


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

# Each tuple preserves the real endpoint so active navigation and skeleton
# dispatch are the same as the application while only the view is replaced.
SCREENS = (
    ("Overview", "admin.admin_dashboard", "admin/admin_dashboard.html", "dashboard", {}),
    ("Users", "admin.list_users", "admin/admin_users.html", "users", {}),
    ("Pending deletions", "admin.pending_deletions", "admin/deletions.html", "deletions", {}),
    ("User tracking", "admin.tracking", "admin/tracking.html", "tracking", {}),
    ("Books", "admin.admin_books_list", "admin/admin_books.html", "books", {}),
    ("Upload book", "admin.admin", "admin/admin.html", "upload", {}),
    ("Book approvals", "admin.pending_books", "admin/pending.html", "approvals", {}),
    ("Official account", "admin.admin_official_profile", "admin/admin_official_profile.html", "official", {}),
    ("Edit official profile", "admin.edit_official_profile", "admin/official_profile_edit.html", None, {}),
    ("User activity", "admin.user_activity", "admin/user_activity.html", "activity", {"user_id": 7}),
    ("Support team management", "admin.support_team", "admin/support_team.html", None, {}),
    ("Content approvals", "admin.help_articles", "team/help_articles.html", None, {}),
    ("Article review", "admin.help_article", "team/help_article.html", None, {"key": "a" * 32}),
    ("Escalated issues", "admin.support_tickets", "team/tickets.html", None, {}),
    ("Escalated ticket", "admin.support_ticket", "team/ticket.html", None, {"key": "b" * 32}),
    ("Moderation audit", "admin.support_moderation", "admin/support_moderation.html", None, {}),
    ("Login", "admin.login", "admin/admin_login.html", None, {}),
    ("Verification code", "admin.verify_login", "admin/admin_verify.html", None, {}),
    ("Edit book", "admin.edit_book", "admin/edit_book.html", None, {"book_id": 4}),
    ("Edit user", "admin.edit_user", "admin/user_edit.html", None, {"user_id": 7}),
)
SUPPORT_SCREENS = (
    ("Support overview", "team.dashboard", "/official-support/", "team/support_overview.html"),
    ("Community inbox", "team.inbox", "/official-support/inbox", "team/inbox.html"),
    ("Support reports", "team.reports", "/official-support/reports", "team/dashboard.html"),
    ("Help content", "team.help_articles", "/official-support/help-content", "team/support_help.html"),
    ("Draft editor", "team.help_article", "/official-support/help-content/" + "a" * 32, "team/support_help_article.html"),
    ("Support tickets", "team.support_tickets", "/official-support/tickets", "team/tickets.html"),
    ("Ticket details", "team.support_ticket", "/official-support/tickets/" + "b" * 32, "team/ticket.html"),
    ("Support login", "team.login", "/admin-studio/support-team/login", "team/login.html"),
    ("Support verification", "team.verify", "/admin-studio/support-team/verify", "team/verify.html"),
    ("Team invitation", "team.accept_invite", "/official-support/invitation/sample", "team/invitation.html"),
    ("Support error", "team.preview_error", "/official-support/preview-error", "team/error.html"),
)
SCREEN_COUNT = len(SCREENS) + len(SUPPORT_SCREENS)

METRICS = {
    "dashboard": (("signups", "New registrations"), ("active_members", "Daily active members"), ("uploads", "Books added"), ("reviews", "Reviews submitted"), ("suggestions", "Suggestions submitted"), ("download_links", "Download links")),
    "users": (("signups", "New registrations"), ("active_members", "Daily active members")),
    "deletions": (("requests", "Deletion requests"), ("decisions", "Recorded administrator decisions"), ("completed", "Completed deletions")),
    "tracking": (("page_responses", "Page responses"), ("reading_opens", "Reading opens"), ("download_links", "Download links"), ("active_members", "Daily active members")),
    "books": (("uploads", "Books added"), ("approvals", "Recorded approvals")),
    "upload": (("uploads", "Books added"), ("approvals", "Recorded approvals")),
    "approvals": (("uploads", "Books added"), ("approvals", "Recorded approvals")),
    "official": (("uploads", "Official books added"), ("comments", "Official comments"), ("points", "Official points snapshots")),
    "activity": (("page_responses", "Page responses"), ("reading_opens", "Reading opens"), ("download_links", "Download links")),
}

SAMPLE_NOTE = "SAMPLE FIXTURE DATA — invented for local layout checks; no production records or services are connected."
LONG_TEXT = (
    "This is a sample record for reviewing long text, wrapping and responsive layouts. "
    "Readers suggested clearer subject paths, accessible examples and a way to find related titles. "
    "The details here are fictional and stay within this read-only local fixture. "
)


def _context(scope: str | None, template: str) -> dict:
    """Build template contracts from the real views, using only local values."""
    empty = session.get("studio_preview_fixture") == "empty"
    cover = url_for("preview_cover")
    members = [
        dict(id=7, username="amina.research", name="Amina Noor — Community Research and Learning", email="amina.long.research.address@example.test", created_at="2026-10-18 10:45", verified=1, avatar_url=None, deletion_status=None, uploads=12, downloads=48, reviews=6, last_seen="2026-11-08 09:42 UTC"),
        dict(id=8, username="samir", name="Samir Iqbal", email="samir@example.test", created_at="2026-10-20 14:16", verified=1, avatar_url=None, deletion_status="requested", uploads=3, downloads=18, reviews=2, last_seen="2026-11-07 18:21 UTC"),
        dict(id=9, username="new.member", name="", email="new.member@example.test", created_at="2026-11-07 08:12", verified=0, avatar_url=None, deletion_status=None, uploads=0, downloads=0, reviews=0, last_seen=None),
    ]
    books = [
        dict(id=4, slug="sample-field-guide", title="The Practical Field Guide to Accessible Learning Systems and Community Research", author="Dr. Mariam Siddiqui and the Open Learning Collective", category_id=1, level="Computer Science and Information Systems", language="English", description=LONG_TEXT * 3, image_url=cover, link="/preview/sample-book.pdf", created_at="2026-11-06 11:20", status="approved", reads=184, downloads=63),
        dict(id=5, slug="sample-design-book", title="Designing for Everyday Readers", author="A. Noor", category_id=2, level="Design", language="English", description=LONG_TEXT, image_url=cover, link="/preview/sample-book.pdf", created_at="2026-11-07 14:32", status="pending", reads=12, downloads=0),
        dict(id=6, slug="sample-python-book", title="Python: Small Steps, Useful Tools", author="S. Iqbal", category_id=3, level="Python", language="English", description=LONG_TEXT, image_url=cover, link="/preview/sample-book.pdf", created_at="2026-11-08 07:08", status="rejected", reads=8, downloads=2),
    ]
    values = dict(
        q=request.args.get("q", ""), page=1, total_pages=1, per_page=30,
        has_next=False, total=0 if empty else 3, status=request.args.get("status", ""),
        period=request.args.get("period", ""), sort=request.args.get("sort", "newest"),
        activity=request.args.get("activity", ""), joined=request.args.get("joined", ""),
        day=request.args.get("day", ""), category=request.args.get("category", ""),
        users=[] if empty else members, selected=None,
        books=[] if empty else books, book=books[0], categories=[(1, "Computer Science and Information Systems"), (2, "Design"), (3, "Python")],
        error="Sample validation message: check the supplied details and try again." if session.get("studio_preview_fixture") == "error" else None,
        pending=False, rows=[], recent=[], stats=dict(total=3, published=1, pending=1, rejected=1, verified=2, active=2, creators=1, requested=1, approved=1, restored=0),
        publication=dict(uploads=3,pending=1,approved=1,rejected=1), kpis=(263,60,20,3),
    )
    if scope == "tracking":
        from admin.tracking import ACTIVITY

        values.update(rows=[] if empty else [(7, members[0]["username"], 184, 38, 12, "2026-11-08 09:42"),
                                             (8, "samir", 76, 21, 8, "2026-11-07 18:21"),
                                             (9, "new.member", 3, 1, 0, "2026-11-07 08:15")],
                      kpis=(0, 0, 0, 0, 0) if empty else (263, 60, 20, 3, 3),
                      breakdown=None if empty else (3, 0, 100), days="30", kind="", size="30",
                      today="2026-11-08", activity_types=ACTIVITY, trends={})
    elif scope == "activity":
        values.update(
            member=members[0], can_edit=True, lifecycle=None,
            contributions=[] if empty else [(book["id"], book["title"], book["created_at"], book["status"]) for book in books],
            rows=[] if empty else [("2026-11-08", 24, 7, 2, "2026-11-08 09:42"), ("2026-11-07", 18, 4, 1, "2026-11-07 17:03"), ("2026-11-06", 32, 8, 3, "2026-11-06 15:14")],
        )
    elif scope == "deletions":
        deletion_rows = [
            dict(id='a'*32, name="Samir Iqbal", email="samir@example.test", status="requested",
                 requested_at="2026-11-04 12:24", deleted_at=None),
            dict(id='b'*32, name="Fictional Member", email="member@example.test", status="approved",
                 requested_at="2026-11-02 10:10", deleted_at=None),
        ]
        values.update(rows=[] if empty else deletion_rows, selected=None, total=0 if empty else 2,
                      stats={} if empty else dict(requested=1, approved=1))
    elif scope == "upload":
        values["categories"] = ["Computer Science and Information Systems", "Design", "DevOps", "Others", "Python"]
    elif scope == "approvals":
        values.update(books=[] if empty else [dict(book, review_state="pending") for book in books[:2]],
                      status="pending", selected=None, total=0 if empty else 2)
    elif scope == "official" or template == "admin/official_profile_edit.html":
        profile = dict(id=1, username="docodive.official", avatar=None, display_name="DocoDive Official",
                       bio="The official account for support, announcements and community engagement.", verified=True)
        if scope == "official":
            values.update(official_user=None if empty else profile, summary=(4, 0, 12),
                          history=[("official_profile_updated", "2026-11-16 09:12")])
        else:
            values.update(profile=profile, draft=profile, revision="local-fixture",
                          error_field="bio" if values["error"] else None)
    elif template.endswith("edit_book.html"):
        values["categories"] = [dict(id=1, level="Computer Science and Information Systems"), dict(id=2, level="Design"), dict(id=3, level="Python")]
    elif template.endswith("user_edit.html"):
        values["user"] = dict(id=7, username="amina.research", email=members[0]["email"], first_name="Amina", last_name="Noor — Community Research and Learning", verified=1, role="user")
    if template=='admin/support_team.html':
        return _support_context('team.members') | {'access_events':[('invitation_created',1,None,'2026-11-14 10:00')]}
    if template.startswith('team/') or template=='admin/support_moderation.html':
        values.update(_operations_context(template, True))
    if template=='admin/support_moderation.html':
        values['history']=[('a'*24,'review',41,1,'2026-11-14','Sample removal reason',None,True)]
    return values


def _operations_context(template, studio):
    from support_operations import ARTICLE_KINDS, TICKET_KINDS, TICKET_PRIORITIES, TICKET_STATES
    from community_staff import REMOVAL_TARGETS
    stamp = '2026-11-14 10:53'
    row=dict(id='a'*32,title='Read a book online',body='Open a book and select Read online.\n\nUse the toolbar to adjust the reading view.',
             kind='faq',state='pending' if studio else 'draft',revision=2,published=1,owner=7,author=7,updated=stamp)
    ticket=dict(id='b'*32,title='PDF stops at page 14',body='A reader cannot open pages after page 14.',kind='corrupt_pdf',
                state='escalated' if studio else 'in_progress',priority='high',assignee=7,created=stamp,updated=stamp,book=4,
                inbox_kind='comments',inbox_id=51)
    key_type = 'article' if 'help_article' in template else 'ticket'
    items=[row] if key_type=='article' else [ticket]
    return dict(studio=studio, panel='admin' if studio else 'team', items=items, item=items[0], preview=row if key_type=='article' else ticket,
                revisions=[row,dict(row,revision=1,state='published')], history=[(2,'submit',7,'Please check this wording.',stamp)],
                kinds=ARTICLE_KINDS if key_type=='article' else TICKET_KINDS, new_key='c'*32,
                categories=[('corrupt_pdf',3)],counts={'open':4,'resolved':3,'escalated':1},
                days=[('2026-11-12',2),('2026-11-14',1)],selected='',draft={},states=TICKET_STATES,
                priorities=TICKET_PRIORITIES, actor=7,
                article_activity={'submit':[('2026-11-12',2),('2026-11-14',1)],'publish':[('2026-11-13',1)]},
                replies=[('Thanks. We are checking the file.',stamp,'DocoDive Official','admin')],
                removal_targets=REMOVAL_TARGETS,record=None,target=None,kind='review')


def _overview_preview(values):
    from collections import Counter
    from admin.page_charts import activity_bounds
    from support_overview import overview_filters
    from support_reports import PERIODS, issue_categories, paired_days, plot_data

    filters = overview_filters(request.args)
    data = values['data']
    queues = {'suggestions': [], 'reviews': [], 'comments': []}
    for key, title, body, _likes, stamp, announcement in data['suggestions']:
        queues['suggestions'].append(dict(id=key, title=title, body=body, stamp=stamp,
                                         announcement=announcement, replied=bool(announcement), author={'name': 'Sample reader'}))
    for key, name, body, rating, book in data['reviews']:
        queues['reviews'].append(dict(id=key, body=body, rating=rating, book=book, author={'name': name}))
    for key, name, body, book in data['comments']:
        queues['comments'].append(dict(id=key, body=body, book=book, author={'name': name}))
    if filters['mode'] and filters['kind'] != 'all':
        queues = {filters['kind']: queues[filters['kind']]}
    elif filters['mode']:
        queues = {key: rows[:1] for key, rows in queues.items()}
    bounds = activity_bounds(filters['days'], date(2026, 11, 8))
    suggested = {str(row[0]): row[1] for row in data['feedback_trends']}
    replies = {str(row[0]): row[1] for row in data['reply_trends']}
    daily = list(paired_days(bounds, filters['days'], suggested, replies))
    states = Counter((values.get('ticket_summary') or {}).get('states', {}))
    total = sum(states.values())
    kinds = {'broken_link': 3, 'general': total - 3} if total else {}
    return dict(filters=filters, periods=PERIODS, queues=queues, readers=data['trends'], ranks=data,
                tickets=dict(counts=states, total=total, categories=issue_categories(kinds, total), assigned=[]),
                community=dict(days=daily, plot=plot_data(daily), suggestions=sum(row[1] for row in daily),
                               replies=sum(row[2] for row in daily), own=0),
                help_count=0, official=None)


def _support_context(endpoint):
    populated = session.get("studio_preview_fixture") != "empty"
    team_user = dict(id=1, username="amina.research", email="amina@example.test", owner=True, studio=True)
    if request.args.get("role") == "support":
        team_user.update(owner=False, studio=False)
    if endpoint in ("team.login", "team.verify", "team.preview_error"):
        team_user = None
    days = [date(2026, 11, i) for i in range(1, 9)]
    suggestions = [(day, count, count + 2) for day, count in zip(days, (3, 2, 4, 9, 6, 12, 11, 14))]
    replies = [(day, count) for day, count in zip(days[::2], (1, 2, 5, 7))]
    data = dict(
        received=124 if populated else 0, replied=82 if populated else 0,
        pending=42 if populated else 0, readers=86 if populated else 0,
        questions_pending=5 if populated else 0, review_count=32 if populated else 0,
        suggestion_count=sum(row[1] for row in suggestions) if populated else 0,
        reply_count=sum(row[1] for row in replies) if populated else 0,
        feedback_trends=suggestions if populated else [], reply_trends=replies if populated else [],
        suggestions=[(31, "Add a learning path for new contributors", LONG_TEXT, 16, days[-1], None),
                     (32, "Improve cover previews", "Preview images on the submission form.", 9, days[-2], "Thanks. We are reviewing the upload experience.")] if populated else [],
        reviews=[(41, "samir", "The exercises were useful.", 5, "Designing for Everyday Readers")] if populated else [],
        comments=[(51, "amina.research", "Is there a related learning guide?", "Sample field guide")] if populated else [],
        top_suggestions=[(31, "Add a learning path for new contributors", 16),
                         (21, "Earlier idea about subject filters", 10)] if populated else [],
        books=[(4, "The Practical Field Guide to Accessible Learning Systems", 63, 184)] if populated else [],
        viewed_books=[(4, "The Practical Field Guide to Accessible Learning Systems", 184)] if populated else [],
        ranking=[("amina.research", 845)] if populated else [],
        trends=[(day, 50, 31, 8, 20) for day in days] if populated else [],
    )
    if endpoint == 'team.inbox':
        return _inbox_preview(team_user, populated)
    return dict(team_user=team_user, data=data, view='reports' if endpoint=='team.reports' else 'overview',
                period=30, query='', day='', selected_status='', oldest=False,
                ticket_summary=dict(states={'open':4,'in_progress':2,'escalated':1,'resolved':7}, categories=[('Unreadable PDF',3)]) if populated else None,
                page=1, pages=1, total=0, next_page=False, days=90,
                stats=(1,1,1,1) if populated else (0,0,0,0), owner_user_id=1,
                snapshots=[(day, 3) for day in days] if populated else [], reply_key=lambda: "sample-reply-key",
                members=[(7, "amina.research", "amina@example.test", "support", True)] if populated else [],
                invitations=[("sample-invitation", "sample@example.test", "support", "2026-11-15 12:00")] if populated else [],
                activity=[("amina.research", "support", "2026-11-08 08:30", "2026-11-08 09:45", 420, None, None)] if populated else [],
                message="This is a sample access error. Sign in again to continue.")


def _inbox_preview(team_user, populated):
    from support_inbox import filters_from

    filters = filters_from(request.args)
    kind = filters['kind']
    samples = {
        'suggestions': [
            (31, 'Add Dark Mode', 'Please add a dark mode option for comfortable reading in low-light environments.', 'Amina Rahman', False),
            (32, 'Export community feedback', 'It would help to export suggestions for our reading group.', 'Samir Ali', False),
            (33, 'Customizable reader theme', 'Could we change the font and line spacing?', 'Noor Khan', False),
            (34, 'Support more languages', 'Please consider a multilingual Help Center.', 'Sara Noor', True),
        ],
        'reviews': [(41, 'Accessible Learning Systems', 'The practice examples were useful.', 'Samir Ali', True)],
        'comments': [(51, 'Sample field guide', 'Is there a related learning guide?', 'Amina Rahman', False)],
    }
    reply_kind = {'suggestions':'feedback','reviews':'review','comments':'comment'}[kind]
    rows = [
        dict(id=key, title=title, body=body, author=dict(name=name, avatar=None),
             stamp=f'2026-11-{15-index:02} 13:15:23', reply_kind=reply_kind, replied=replied,
             announcement='Sample legacy announcement' if replied and kind=='suggestions' else None,
             rating=4 if kind=='reviews' else None)
        for index, (key,title,body,name,replied) in enumerate(samples[kind])
    ] if populated else []
    rows = [row for row in rows if not filters['q'] or filters['q'].lower() in row['title'].lower()]
    pending = sum(not row['replied'] for row in rows)
    if filters['status']:
        rows = [row for row in rows if row['replied'] == (filters['status']=='replied')]
    if filters['sort']=='oldest':
        rows.reverse()
    item = next((row for row in rows if row['id']==filters['item']), None) if filters['item'] else next(iter(rows), None)
    replies = [dict(body='Thanks for the suggestion. We will review it with the reader experience team.',
                    sender=dict(name='DocoDive Official',avatar=None), official=True, verified=True,
                    stamp='2026-11-15 15:40:00')] if item and (item['id']==31 or item['replied']) else []
    tickets = [dict(id='b'*32,title='Reader theme feedback',state='escalated')] if item and item['id']==31 else []
    return dict(team_user=team_user,inbox=filters,conversations=rows,selected_conversation=item,history=replies,
                inbox_stats=dict(conversations=len(rows),pending=pending,replied_today=1 if populated else 0,
                                 referred=1 if tickets else 0),
                total=len(rows),page=1,pages=1,linked_tickets=tickets,earlier_replies=False,draft='',reply_error='',
                removal_key='a'*32,reply_key=lambda:'sample-inbox-reply-key-0001')


def _help_preview(template):
    from support_help import SUPPORT_ARTICLE_STATES, SORT_LABELS, article_filters
    from support_operations import ARTICLE_KINDS

    filters = article_filters(request.args, ARTICLE_KINDS)
    values = _operations_context('team/help_article.html', False)
    values.update(filters=filters, kinds=ARTICLE_KINDS, states=SUPPORT_ARTICLE_STATES, sorts=SORT_LABELS)
    if template == 'team/support_help_article.html':
        values['item']['can_edit'] = True
        return template, values
    if request.args.get('view') == 'new':
        return 'team/support_help_form.html', {**values, 'key':'c'*32, 'creating':True,
                                               'draft':{'kind':filters['kind'] or 'faq'}}
    rows = [
        dict(id='a'*32,title=title,summary=body,kind=kind,state=state,revision=2,
             published=2 if state=='published' else None,author='amina.research',updated=f'2026-11-{14-index:02} 10:53')
        for index,(title,body,kind,state) in enumerate([
            ('Read a book online','Open a book and select Read online.','faq','published'),
            ('Find books by subject','Use the catalogue filters to narrow your results.','guide','published'),
            ('Manage your account','Edit profile and notification preferences from Settings.','instructions','pending'),
            ('Report a damaged PDF','Send a ticket from the Help Center.','faq','draft'),
            ('Reader toolbar update','Find the latest library controls in the reader.','announcement','changes_requested'),
        ])
    ] if session.get('studio_preview_fixture') != 'empty' else []
    counts={key:sum(not key or row['state']==key for row in rows) for key in SUPPORT_ARTICLE_STATES}
    kind_counts={key:sum(row['kind']==key for row in rows) for key in ARTICLE_KINDS}
    rows=[row for row in rows if (not filters['state'] or row['state']==filters['state'])
          and (not filters['kind'] or row['kind']==filters['kind'])
          and filters['q'].lower() in (row['title']+' '+row['summary']).lower()]
    values.update(items=rows,counts=counts,kind_counts=kind_counts,total=len(rows),pages=1,page=1,
                  first=1 if rows else 0,last=len(rows))
    return template, values


def create_preview_app():
    """Create only the isolated test fixture; safe to call without a network."""
    from test_admin_studio import StudioTests
    from admin.page_charts import PAGE_COPY, positive_id

    case = StudioTests()
    case.setUp()
    app = case.app
    app.config.update(UI_PREVIEW=True, TESTING=False, DEBUG=False,
                      SESSION_COOKIE_NAME="studio_design_preview", SERVER_NAME=None)
    app.extensions["studio_preview_case"] = case
    allowed_endpoints = {screen[1] for screen in SCREENS + SUPPORT_SCREENS} | {
        "admin.page_chart", "admin.official_stats", "admin.admin_stats", "static",
        "preview_index", "preview_cover", "preview_email",
    }

    def fixture_request_guard():
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            return jsonify(error="Read-only design fixture. All mutations are disabled."), 405
        if request.remote_addr not in (None, "127.0.0.1", "::1"):
            return jsonify(error="This fixture is available on loopback only."), 403
        if request.endpoint not in allowed_endpoints:
            return jsonify(error="This URL is outside the read-only design fixture."), 404
        session.update(studio_user_id=1, studio_token="test-session")
        selected = request.args.get("fixture")
        if selected in ("populated", "empty", "error"):
            session["studio_preview_fixture"] = selected
        session.setdefault("studio_preview_fixture", "populated")

    # The read-only guard must run before the real fixture CSRF hook.
    app.before_request_funcs.setdefault(None, []).insert(0, fixture_request_guard)

    for _label, endpoint, template, scope, _params in SCREENS:
        def view(_template=template, _scope=scope, **_route_params):
            return render_template(_template, **_context(_scope, _template))
        app.view_functions[endpoint] = view

    for _label, endpoint, path, template in SUPPORT_SCREENS:
        def support_view(_endpoint=endpoint, _template=template):
            values = _support_context(_endpoint)
            if _endpoint == 'team.dashboard':
                return render_template(_template, **values, **_overview_preview(values))
            if _endpoint in ('team.help_articles','team.help_article'):
                resolved, article_values = _help_preview(_template)
                return render_template(resolved, **(values | article_values))
            if _template in ('team/help_articles.html','team/help_article.html','team/tickets.html','team/ticket.html'):
                values.update(_operations_context(_template, False))
            values['ticket_summary']=dict(states={'open':4,'resolved':3,'in_progress':1},categories=[('Broken link',4)])
            return render_template(_template, **values)
        if endpoint in ('team.help_article','team.support_ticket'):
            app.add_url_rule(path.rsplit('/',1)[0]+'/<key>', endpoint, lambda key, view=support_view: view())
        else:
            app.add_url_rule(path, endpoint, support_view)
    for endpoint, path in (
        ("team.logout", "/official-support/logout"), ("team.heartbeat", "/official-support/heartbeat"),
        ("team.reply", "/official-support/reply/<kind>/<int:target>"),
        ("team.removal_request", "/official-support/removal-request/<kind>/<int:target>"),
    ):
        app.add_url_rule(path, endpoint, lambda **kwargs: ("Read-only fixture", 405), methods=["POST"])
    app.add_url_rule("/official-support/my-replies", "team.my_replies", lambda: ("Outside this fixture", 404))

    def page_chart():
        scope = request.args.get("page", "dashboard")
        raw_days = request.args.get("days", "30")
        if any(len(request.args.getlist(key)) > 1 for key in ("page", "days", "user_id")):
            return jsonify(error="Choose one sample page, date range and member."), 400
        if scope not in METRICS or raw_days not in ("7", "30", "90"):
            return jsonify(error="Choose a sample page and 7, 30 or 90 days."), 400
        if scope == "activity" and positive_id(request.args.get("user_id")) is None:
            return jsonify(error="Choose a valid sample member."), 400
        if scope != "activity" and "user_id" in request.args:
            return jsonify(error="A member filter applies only to sample member activity."), 400
        state = session["studio_preview_fixture"]
        if state == "error":
            return jsonify(error="SAMPLE FIXTURE: intentionally unavailable graph for retry checks."), 503
        days = int(raw_days)
        today = date(2026, 11, 8)
        count = min(days, 12)
        offsets = sorted({round(i * (days - 1) / max(count - 1, 1)) for i in range(count)})
        labels = [(today - timedelta(days=days - 1 - offset)).isoformat() for offset in offsets]
        metrics = []
        for index, (key, label) in enumerate(METRICS[scope]):
            values = [((point * 7 + index * 11) % 23) + 3 + index * 2 for point in range(len(labels))]
            metrics.append(dict(key=key, label="Sample · " + label,
                                labels=[] if state == "empty" else labels,
                                values=[] if state == "empty" else values))
        title, description = PAGE_COPY[scope]
        return jsonify(title="Sample · " + title, description="SAMPLE DATA. " + description,
                       metrics=metrics, note=SAMPLE_NOTE + (" Empty history selected." if state == "empty" else ""))

    app.view_functions["admin.page_chart"] = page_chart

    def overview_stats():
        state = session.get("studio_preview_fixture", "populated")
        if state == "error":
            return jsonify(error="Synthetic overview unavailable"), 503
        if state == "empty":
            return jsonify(total_books=0, total_users=0, published_books=0, total_categories=0, total_admins=1,
                           rejected_books=0, other_books=0,
                           queues=dict(books=0, deletions=0, help=0, issues=0, support=0),
                           latest_sign_in=None, recent_uploads=[], recent_audit=[])
        recent = [
            dict(title=title, level=level, created_at="2026-11-13 10:00:00", status=status,
                 url=url_for("admin.edit_book", book_id=4))
            for title, level, status in [
                ("Python foundations", "Python", "approved"),
                ("Working with web APIs", "Web development", "pending"),
                ("Algorithms workbook", "Computer science", "approved"),
                ("Guide to relational databases", "Databases", "rejected"),
                ("Designing accessible pages", "Web development", "approved"),
            ]
        ]
        return jsonify(total_books=328, total_users=245, published_books=316, total_categories=20, total_admins=1,
                       rejected_books=4, other_books=1,
                       queues=dict(books=7, deletions=2, help=3, issues=1, support=4),
                       latest_sign_in="2026-11-14 10:24:00", recent_uploads=recent,
                       recent_audit=[dict(action="Book approved", book_id=4, actor="owner",
                                          created_at="2026-11-14 10:35:00",
                                          url=url_for("admin.edit_book", book_id=4))])
    app.view_functions["admin.admin_stats"]=overview_stats
    app.view_functions["admin.official_stats"] = lambda: jsonify(uploads=12, comments=28, points=845, note=SAMPLE_NOTE)

    @app.get("/preview/email/<name>")
    def preview_email(name):
        if not re.fullmatch(r'[a-z0-9-]+',name):
            return 'Unknown sample',404
        from pathlib import Path
        target=ROOT/'deliverables'/'email-preview'/(name+'.html')
        if not target.is_file():return 'Unknown sample',404
        return Response(target.read_text(encoding='utf-8'),mimetype='text/html')

    @app.get("/preview")
    def preview_index():
        links = "".join(f'<li><a href="{escape(url_for(endpoint, fixture="populated", **params))}">{escape(label)}</a></li>' for label, endpoint, _template, _scope, params in SCREENS)
        links += "".join(f'<li><a href="{escape(url_for(endpoint, fixture="populated", **({"key": _path.rsplit("/",1)[-1]} if endpoint in ("team.help_article","team.support_ticket") else {})))}">{escape(label)}</a></li>' for label, endpoint, _path, _template in SUPPORT_SCREENS)
        return Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Workspace design fixture</title><link rel="stylesheet" href="/static/css/admin-tokens.css"><link rel="stylesheet" href="/static/css/admin.css"><body class="studio-app"><main class="studio-main"><h1>Workspace design fixture</h1><p>' + SAMPLE_NOTE + '</p><p>All mutations are disabled.</p><ol>' + links + '</ol></main></body></html>', mimetype="text/html")

    @app.get("/preview/cover.svg")
    def preview_cover():
        return Response('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 220"><rect width="160" height="220" fill="#e6e8eb"/><rect x="12" y="12" width="136" height="196" fill="none" stroke="#313941"/><path d="M32 62h96M32 70h96M32 78h70" stroke="#313941" stroke-width="3"/><text x="24" y="110" font-family="sans-serif" font-size="14" fill="#313941">SAMPLE</text><text x="24" y="130" font-family="sans-serif" font-size="14" fill="#313941">BOOK COVER</text><text x="24" y="185" font-family="sans-serif" font-size="10" fill="#313941">LOCAL FIXTURE</text></svg>', mimetype="image/svg+xml")

    @app.after_request
    def isolate_and_label(response):
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'self'"
        if response.mimetype == "text/html" and response.status_code == 200:
            html = response.get_data(as_text=True)
            # No browser requests for remote CDN assets, either. Studio assets
            # remain the exact workspace files; this never changes templates.
            html = re.sub(r'<script\b[^>]*\bsrc=["\'](?:https?:)?//[^"\']+["\'][^>]*>\s*</script>', "", html, flags=re.I)
            html = re.sub(r'<link\b[^>]*\bhref=["\'](?:https?:)?//[^"\']+["\'][^>]*>', "", html, flags=re.I)
            if request.endpoint != "preview_index":
                links = " ".join(f'<a class="btn btn-secondary" href="{escape(url_for(request.endpoint, **dict(request.view_args or {}), **{**request.args.to_dict(), "fixture": state}))}">{label}</a>' for state, label in (("populated", "Sample records"), ("empty", "Empty history"), ("error", "Graph error")))
                notice = f'<aside class="studio-preview-notice" aria-label="Fixture controls"><strong>READ-ONLY LOCAL FIXTURE</strong> <span>Sample data · mutations disabled</span> <a class="btn btn-secondary" href="/preview">All {SCREEN_COUNT} screens</a> ' + links + '</aside>'
                html = html.replace('</body>', notice + '</body>')
            response.set_data(html)
        return response

    return app


def check_preview(app) -> dict:
    """Exercise rendered responses and isolation boundaries, never real services."""
    client = app.test_client()
    results = []
    with app.test_request_context():
        paths = [(label, endpoint, scope, url_for(endpoint, **params)) for label, endpoint, _template, scope, params in SCREENS]
        paths.extend((label, endpoint, None, url_for(endpoint, **({"key": _path.rsplit("/",1)[-1]} if endpoint in ("team.help_article","team.support_ticket") else {}))) for label, endpoint, _path, _template in SUPPORT_SCREENS)
    for label, endpoint, scope, path in paths:
        response = client.get(path + "?fixture=populated")
        html = response.get_data(as_text=True)
        if response.status_code != 200:
            raise AssertionError(f"{label}: {response.status_code}\n{html[:400]}")
        graphs = len(re.findall(r'data-studio-chart="', html))
        if graphs != (1 if scope else 0):
            raise AssertionError(f"{label}: expected {1 if scope else 0} graph, found {graphs}")
        if f'data-skeleton-page="{endpoint}"' not in html:
            raise AssertionError(f"{label}: actual endpoint skeleton missing")
        if re.search(r'<(?:script|link)\b[^>]*(?:src|href)=["\'](?:https?:)?//', html, re.I):
            raise AssertionError(f"{label}: remote asset tag remains")
        results.append(dict(screen=label, path=path, status=response.status_code, graphs=graphs))
    for scope in METRICS:
        for state in ("populated", "empty", "error"):
            member = "&user_id=7" if scope == "activity" else ""
            response = client.get(f"/admin-studio/api/page-chart?page={scope}&days=30{member}&fixture={state}")
            expected = 503 if state == "error" else 200
            if response.status_code != expected:
                raise AssertionError(f"Chart {scope}/{state}: {response.status_code}")
            if state != "error":
                metrics = response.get_json()["metrics"]
                if not all(bool(metric["values"]) == (state == "populated") for metric in metrics):
                    raise AssertionError(f"Chart {scope}/{state}: incorrect fixture history")
    for method in ("POST", "PUT", "PATCH", "DELETE"):
        for _label, _endpoint, _scope, path in paths:
            if client.open(path, method=method).status_code != 405:
                raise AssertionError(f"Mutation was not blocked: {method} {path}")
    if client.get("/preview", environ_overrides={"REMOTE_ADDR": "192.0.2.10"}).status_code != 403:
        raise AssertionError("Non-loopback access was not blocked")
    if any(not sql.lstrip().startswith("SELECT id, username, email, verified FROM users") for sql, _args in app.extensions["studio_preview_case"].db.calls):
        raise AssertionError("A view reached database work beyond the fixed test identity")
    return dict(screens=results, chart_states=3*len(METRICS), mutations_blocked=4*len(paths), remote_access="blocked", database="test identity SELECT only", external_assets="blocked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Render and check all fixture screens without starting a server")
    args = parser.parse_args()
    preview_app = create_preview_app()
    if args.check:
        print(json.dumps(check_preview(preview_app), indent=2))
    else:
        print("Read-only sample Studio fixture: http://127.0.0.1:5025/preview")
        preview_app.run(host="127.0.0.1", port=5025, use_reloader=False, debug=False, load_dotenv=False)
