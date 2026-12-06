"""Exercise review routes against isolated SQLite, without configured app startup."""

import ast
from datetime import datetime
import hmac
from pathlib import Path
import re
import secrets
import sqlite3
import types
import unittest
from unittest.mock import Mock, patch

from bs4 import BeautifulSoup
from flask import Flask, abort, jsonify, request, session
from mysql.connector.errors import DatabaseError, ProgrammingError
from admin.admin_routes import register_admin
from account_store import Store


ROOT = Path(__file__).resolve().parents[1]
sqlite3.register_converter("REVIEW_TIMESTAMP", lambda raw: datetime.fromisoformat(raw.decode()))


class Cursor:
    def __init__(self, connection):
        self.cursor = connection.cursor()

    def execute(self, sql, args=()):
        self.cursor.execute(sql.replace("%s", "?").replace(" FOR UPDATE", "").replace("INSERT IGNORE", "INSERT OR IGNORE"),
                            tuple(value.isoformat(" ") if isinstance(value, datetime) else value
                                  for value in args))

    def fetchone(self):
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()

    @property
    def rowcount(self): return self.cursor.rowcount

    @property
    def lastrowid(self): return self.cursor.lastrowid

    def close(self):
        self.cursor.close()


class Database:
    def __init__(self):
        self.connection = self
        self.db = sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_DECLTYPES)
        self.db.create_function("CONCAT", -1, lambda *parts: "".join(parts))
        self.db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT,
                first_name TEXT, last_name TEXT, avatar_url TEXT, email TEXT, verified INTEGER);
            CREATE TABLE documents (id INTEGER PRIMARY KEY, title TEXT, author TEXT,
                slug TEXT, approved INTEGER);
            CREATE TABLE reviews (id INTEGER PRIMARY KEY, user_id INTEGER,
                book_id INTEGER REFERENCES documents(id), rating INTEGER,
                comment TEXT, created_at REVIEW_TIMESTAMP DEFAULT CURRENT_TIMESTAMP, like_count INTEGER DEFAULT 0);
            CREATE TABLE user_points (user_id INTEGER, points INTEGER,
                action TEXT, book_id INTEGER REFERENCES documents(id));
            CREATE TABLE book_comments (id INTEGER PRIMARY KEY, user_id INTEGER,
                book_id INTEGER REFERENCES documents(id), parent_id INTEGER,
                comment TEXT, created_at REVIEW_TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE review_likes (id INTEGER PRIMARY KEY, review_id INTEGER, user_id INTEGER);
            CREATE TABLE site_settings (`key` TEXT PRIMARY KEY,`value` TEXT);
            INSERT INTO site_settings VALUES('official_user_id','1');
            INSERT INTO users VALUES (1,'reader','Ada','Reader',NULL,'reader@example.test',1);
            INSERT INTO documents VALUES (4,'A public book','An Author','a-public-book',1);
            INSERT INTO documents VALUES (5,'Private draft','A Secret','private-draft',0);
            ALTER TABLE documents ADD COLUMN status TEXT;
        """)

    def cursor(self):
        return Cursor(self.db)

    def commit(self):
        self.db.commit()

    def rollback(self): self.db.rollback()

    def start_transaction(self): self.db.execute("BEGIN")


class Limiter:
    def __init__(self):
        self.guarded = set()

    def limit(self, value):
        def decorate(fn):
            self.guarded.add(fn.__name__)
            return fn
        return decorate


def isolated_app(database):
    app = Flask(__name__)
    app.config.update(TESTING=True, SECRET_KEY="local-review-tests-only")
    limiter = Limiter()
    scope = dict(app=app, mysql=database, limiter=limiter,
                 Store=Store, require_review_likes=lambda store: None,
                 AUTH_RATELIMIT="5 per minute", PUBLIC_RATELIMIT="60 per minute",
                 request=request, session=session, jsonify=jsonify, abort=abort,
                 hmac=hmac, secrets=secrets, re=re,is_official_user=lambda uid:False,
                 render_template=lambda name, **data: jsonify(data))
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8-sig"))
    wanted = {"csrf_protect", "award_points", "add_review", "reviews_page",
              "review_book_search", "toggle_review_like", "add_cache_headers"}
    functions = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name in wanted]
    exec(compile(ast.Module(body=functions, type_ignores=[]), "isolated-reviews", "exec"), scope)
    return app, limiter


class OptionalReviewBackendTests(unittest.TestCase):
    def setUp(self):
        self.database = Database()
        self.addCleanup(self.database.db.close)
        self.app, self.limiter = isolated_app(self.database)
        self.client = self.app.test_client()
        with self.client.session_transaction() as state:
            state.update(user_id=1, _csrf_token="review-token")

    def post(self, path="/api/reviews", **fields):
        return self.client.post(path, data={"rating": "4", "comment": "Useful library",
                                            "_csrf_token": "review-token", **fields})

    def test_review_count_failure_rolls_back_like(self):
        self.database.db.execute("INSERT INTO reviews (id,user_id,comment) VALUES (31,1,'Helpful')")
        self.database.db.executescript("""
            CREATE TRIGGER reject_review_count BEFORE UPDATE OF like_count ON reviews
            BEGIN SELECT RAISE(ABORT, 'fixture count write failure'); END;
        """)
        with self.assertRaises(sqlite3.IntegrityError):
            self.post("/api/review/31/like")
        self.assertEqual(self.database.db.execute("SELECT COUNT(*) FROM review_likes").fetchone(), (0,))
        self.assertEqual(self.database.db.execute("SELECT like_count FROM reviews WHERE id=31").fetchone(), (0,))

    def test_general_feedback_persists_null_book_and_receives_points(self):
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.get_json()["book_title"])
        self.assertEqual(self.database.db.execute(
            "SELECT user_id,book_id,rating,comment FROM reviews").fetchall(),
            [(1, None, 4, "Useful library")])
        self.assertEqual(self.database.db.execute(
            "SELECT user_id,points,book_id,action FROM user_points").fetchall(),
            [(1, 5, None, "review")])

    def test_approved_book_works_through_new_and_legacy_routes(self):
        for path, fields in [("/api/reviews", {"book_id": "4"}),
                             ("/book/4/review", {}),
                             ("/book/a-public-book/4/review", {})]:
            with self.subTest(path=path):
                response = self.post(path, **fields)
                self.assertEqual(response.status_code, 200)
        self.assertEqual(self.database.db.execute(
            "SELECT book_id FROM reviews").fetchall(), [(4,), (4,), (4,)])
        self.assertIn("add_review", self.limiter.guarded)

    def test_submission_requires_session_and_global_csrf_on_all_routes(self):
        for path in ["/api/reviews", "/book/4/review", "/book/a-public-book/4/review"]:
            with self.subTest(path=path):
                self.assertEqual(self.post(path, _csrf_token="wrong").status_code, 403)
                with self.client.session_transaction() as state:
                    state.pop("user_id", None)
                self.assertEqual(self.post(path).status_code, 401)
                with self.client.session_transaction() as state:
                    state["user_id"] = 1
        self.assertEqual(self.database.db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0], 0)

    def test_blank_book_value_is_general_feedback(self):
        self.assertEqual(self.post(book_id="  ").status_code, 200)
        self.assertEqual(self.database.db.execute("SELECT book_id FROM reviews").fetchall(), [(None,)])

    def test_invalid_input_does_not_persist_or_award_points(self):
        cases = [(dict(book_id="x"), 400), (dict(book_id="0"), 400),
                 (dict(book_id="-4"), 400), (dict(book_id="4.5"), 400),
                 (dict(book_id="999999999999999999999999999999"), 400),
                 (dict(book_id="5"), 404), (dict(book_id="404"), 404),
                 (dict(rating="nope"), 400), (dict(rating="0"), 400),
                 (dict(rating="6"), 400), (dict(comment=" \n "), 400),
                 (dict(comment="x" * 5001), 400)]
        for fields, status in cases:
            with self.subTest(fields=list(fields), value=list(fields.values())[0][:30]):
                self.assertEqual(self.post(**fields).status_code, status)
        self.assertEqual(self.database.db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0], 0)
        self.assertEqual(self.database.db.execute("SELECT COUNT(*) FROM user_points").fetchone()[0], 0)

    def test_maximum_comment_length_is_accepted(self):
        self.assertEqual(self.post(comment="x" * 5000).status_code, 200)

    def test_legacy_book_routes_keep_rating_only_submissions(self):
        for path in ["/book/4/review", "/book/a-public-book/4/review"]:
            self.assertEqual(self.post(path, comment="").status_code, 200)
        self.assertEqual(self.database.db.execute(
            "SELECT book_id,rating,comment FROM reviews").fetchall(), [(4, 4, ""), (4, 4, "")])

    def test_public_review_rows_and_totals_share_eligibility_after_unpublishing(self):
        self.database.db.executemany(
            "INSERT INTO reviews (id,user_id,book_id,rating,comment) VALUES (?,1,?,4,?)",
            [(1, None, "General feedback"), (2, 4, "Book feedback"),
             (3, 5, "Draft feedback")])
        response = self.client.get("/reviews")
        self.assertEqual(response.status_code, 200)
        rows = {row["review_id"]: row for row in response.get_json()["reviews"]}
        self.assertIsNone(rows[1]["book_id"])
        self.assertIsNone(rows[1]["book_title"])
        self.assertIsNone(rows[1]["book_slug"])
        self.assertEqual((rows[2]["book_id"], rows[2]["book_title"], rows[2]["book_slug"]),
                         (4, "A public book", "a-public-book"))
        self.assertEqual(set(rows), {1, 2})
        self.assertEqual(response.get_json()["total_reviews"], 2)
        self.assertEqual(response.get_json()["breakdown"]["4"], 2)
        self.assertEqual(response.headers["Cache-Control"], "private, no-store")
        self.assertEqual(response.get_json()["books"], [{"id": 4, "title": "A public book"}])
        self.database.db.execute("UPDATE documents SET status='rejected' WHERE id=4")
        self.database.db.commit()
        removed = self.client.get("/reviews?page=9").get_json()
        self.assertEqual([row["review_id"] for row in removed["reviews"]], [1])
        self.assertEqual((removed["total_reviews"], removed["page"], removed["total_pages"]), (1, 1, 1))
        self.assertEqual(removed["breakdown"]["4"], 1)
        self.assertEqual(removed["books"], [])
        picker = self.client.get("/api/review-books?q=public")
        self.assertEqual(picker.get_json()["books"], [])
        self.assertEqual(picker.headers["Cache-Control"], "private, no-store")
        self.assertEqual(self.post(book_id="4").status_code, 404)

    def test_public_review_like_uses_the_same_visibility(self):
        self.assertEqual(self.post(book_id="4").status_code, 200)
        response = self.client.post("/api/review/1/like", data={"_csrf_token": "review-token"})
        self.assertEqual((response.status_code, response.get_json().get("liked")), (200, True))
        self.database.db.execute("UPDATE documents SET status='pending' WHERE id=4")
        self.database.db.commit()
        self.assertEqual(self.client.post("/api/review/1/like",
                                         data={"_csrf_token": "review-token"}).status_code, 404)
        self.assertEqual(self.database.db.execute("SELECT COUNT(*) FROM review_likes").fetchone(), (1,))

    def test_search_is_public_approved_only_and_searches_beyond_native_fallback(self):
        self.database.db.executemany("INSERT INTO documents VALUES (?,?,?,'book',1,NULL)",
                                     [(n, f"Book {n:03}", "Common Author") for n in range(10, 140)])
        with self.client.session_transaction() as state:
            state.pop("user_id")
        response = self.client.get("/api/review-books?q=Book%20139")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["books"],
                         [{"id": 139, "title": "Book 139", "author": "Common Author"}])
        self.assertEqual(self.client.get("/api/review-books?q=Private").get_json()["books"], [])
        self.assertEqual(self.client.get("/api/review-books?q=Secret").get_json()["books"], [])
        initial = self.client.get("/api/review-books").get_json()
        self.assertEqual(len(initial["books"]), 20)
        self.assertTrue(initial["has_more"])
        self.assertEqual(set(initial["books"][0]), {"id", "title", "author"})

    def test_search_treats_metacharacters_as_literal_and_bounds_query(self):
        self.database.db.execute("INSERT INTO documents VALUES (6,'100%_Guide','Tester','guide',1,NULL)")
        self.assertEqual(self.client.get("/api/review-books?q=%25_").get_json()["books"],
                         [{"id": 6, "title": "100%_Guide", "author": "Tester"}])
        self.assertEqual(self.client.get("/api/review-books", query_string={"q": "x" * 101}).status_code, 400)
        self.assertEqual(self.client.get("/api/review-books", query_string={"q": "x" * 100}).status_code, 200)




class StudioBookDeletionTests(unittest.TestCase):
    def setUp(self):
        from account_store import Store
        from account_lifecycle import AccountLifecycle
        from test_admin_studio import StudioTests
        fixture = StudioTests()
        fixture.setUp()
        self.app, self.client = fixture.app, fixture.client
        self.token = fixture.token()
        self.database = Database()
        self.addCleanup(self.database.db.close)
        self.key = 'docodive/uploads/shared_' + 'a'*32 + '.pdf'
        self.cover = 'docodive/covers/title_' + 'b'*32 + '.png'
        self.storage = []
        self.database.db.create_function("UTC_TIMESTAMP", 0, lambda: "2026-11-14 00:00:00")
        self.database.db.executescript("""
            ALTER TABLE documents ADD COLUMN uploaded_by INTEGER;
            ALTER TABLE documents ADD COLUMN approved_at TEXT;
            UPDATE documents SET status='pending' WHERE id=5;
            ALTER TABLE documents ADD COLUMN telegram_link TEXT;
            ALTER TABLE documents ADD COLUMN image_url TEXT;
            ALTER TABLE documents ADD COLUMN category_id INTEGER DEFAULT 1;
            ALTER TABLE documents ADD COLUMN description TEXT;
            ALTER TABLE documents ADD COLUMN language TEXT;
            ALTER TABLE documents ADD COLUMN created_at TEXT;
            ALTER TABLE documents ADD COLUMN view_count INTEGER DEFAULT 0;
            ALTER TABLE documents ADD COLUMN download_count INTEGER DEFAULT 0;
            CREATE TABLE support_workflow_events (id TEXT PRIMARY KEY,subject_kind TEXT,subject_id TEXT,
                revision INT,action TEXT,actor_id INT,note TEXT,created_at TEXT);
            CREATE TABLE notifications (user_id INT,message TEXT,link TEXT,type TEXT,metadata TEXT);
            CREATE TABLE lifecycle_mail(event_key TEXT PRIMARY KEY,user_id INT,recipient TEXT,subject TEXT,body TEXT,
                html TEXT,created_at TEXT,next_attempt TEXT,attempts INT DEFAULT 0,sent_at TEXT,lease_until TEXT);
            CREATE TABLE categories(id INTEGER PRIMARY KEY,level TEXT);
            INSERT INTO categories VALUES(1,'Python');
            CREATE TABLE favorites(book_id INTEGER REFERENCES documents(id));
            INSERT INTO favorites VALUES(4);
            CREATE TABLE download_history(book_id INTEGER REFERENCES documents(id));
            INSERT INTO download_history VALUES(4);
            INSERT INTO reviews(id,user_id,book_id,rating,comment) VALUES(8,1,4,4,'Sample');
            INSERT INTO review_likes (review_id,user_id) VALUES(8,1);
        """)
        self.database.db.execute('UPDATE documents SET telegram_link=?,image_url=? WHERE id=4',(self.key,self.cover))
        self.database.db.execute('UPDATE documents SET telegram_link=? WHERE id=5',('https://example.test/'+self.key,))
        self.database.db.commit()
        # Register the same real routes with a disposable DB, then exercise via HTTP.
        app = Flask(__name__, template_folder=str(ROOT / "templates"))
        app.add_url_rule('/', 'home', lambda: 'Library')
        app.add_url_rule('/user/upload', 'user_upload', lambda: 'Upload')
        app.add_url_rule('/book/<slug>/<int:book_id>', 'book_detail', lambda **values: 'Book')
        app.secret_key = self.app.secret_key
        app.extensions['studio_auth'] = self.app.extensions['studio_auth']
        app.extensions['account_store'] = Store(self.database)
        self.transport = Mock(return_value=True)
        self.lifecycle = AccountLifecycle(app.extensions['account_store'], self.transport, app.logger, lambda uid: False)
        app.extensions['account_lifecycle'] = self.lifecycle
        app.before_request(self.app.before_request_funcs[None][0])
        services = dict(fixture.svc, mysql=self.database,
                        make_approval_email=lambda title, status, message: '<p>Fixture notification</p>',
                        extract_r2_key=lambda value:value.removeprefix('https://example.test/'),
                        delete_from_r2=self.delete_object)
        register_admin(app,services)
        self.client = app.test_client()
        with self.client.session_transaction() as state:
            state.update(studio_user_id=1,studio_token='test-session',_csrf_token=self.token)

    def delete_object(self,key):
        self.storage.append(key)
        return False  # emulate an object store error after committed DB deletion

    def delete(self,csrf=None):
        return self.client.post('/admin-studio/delete/4',
                                data={'reason': 'Catalogue record duplicated a retained edition.'},
                                headers={'X-CSRF-Token':csrf or self.token})

    def edit_fields(self, book=5):
        form = BeautifulSoup(self.client.get(f'/admin-studio/edit/{book}').data, 'html.parser')
        return {'title': 'Updated title', 'author': 'Fixture author', 'category': 'Python',
                'desc': 'A useful guide.', '_csrf_token': self.token,
                'edit_version': form.select_one('[name=edit_version]')['value']}

    def test_catalogue_counts_and_filters_agree_with_publication_flags(self):
        self.database.db.execute("UPDATE documents SET status='rejected' WHERE id=4")
        self.database.db.execute("UPDATE documents SET title='100% Example' WHERE id=5")
        self.database.db.commit()
        route = '/admin-studio/books'
        approved = self.client.get(route + '?status=approved&export=csv')
        self.assertIn(b'a-public-book,approved,', approved.data)
        rejected = self.client.get(route + '?status=rejected&export=csv')
        self.assertNotIn(b'a-public-book', rejected.data)
        exact = self.client.get(route + '?q=%25&export=csv')
        self.assertIn(b'100% Example', exact.data)
        self.assertNotIn(b'a-public-book', exact.data)

    def test_edit_rejects_a_stale_form_without_overwriting_the_first_save(self):
        path = '/admin-studio/edit/5'
        fields = self.edit_fields()
        self.assertEqual(self.client.post(path, data=fields).status_code, 302)
        self.assertEqual(self.client.post(path, data=dict(fields, title='Stale attempt')).status_code, 409)
        self.assertEqual(self.database.db.execute('SELECT title FROM documents WHERE id=5').fetchone(),
                         ('Updated title',))
        self.assertEqual(self.database.db.execute('SELECT subject_id,action FROM support_workflow_events').fetchall(),
                         [('5', 'book_edited')])

    def test_delete_requires_reason_and_rolls_back_when_audit_write_fails(self):
        path = '/admin-studio/delete/4'
        headers = {'X-CSRF-Token': self.token}
        self.assertEqual(self.client.post(path, headers=headers).status_code, 400)
        execute = Cursor.execute

        def fail_in_audit(cursor, sql, values=()):
            if sql.startswith('INSERT INTO support_workflow_events'):
                raise DatabaseError('fixture audit write failed', errno=1205)
            return execute(cursor, sql, values)

        with patch.object(Cursor, 'execute', fail_in_audit):
            self.assertEqual(self.delete().status_code, 503)
        self.assertIsNotNone(self.database.db.execute('SELECT id FROM reviews WHERE id=8').fetchone())
        self.assertEqual(self.storage, [])
        self.assertEqual(self.delete().status_code, 200)
        self.assertEqual(self.database.db.execute(
            'SELECT subject_id,action,actor_id,note FROM support_workflow_events').fetchall(),
            [('4', 'book_removed', 1, 'Catalogue record duplicated a retained edition.')])

    def test_delete_removes_dependencies_and_keeps_shared_pdf_with_cleanup_status(self):
        self.assertEqual(self.delete('wrong').status_code,403)
        result = self.delete()
        self.assertEqual(result.status_code,200)
        self.assertTrue(result.json['cleanup_incomplete'])
        self.assertEqual(self.storage,[self.cover])
        self.assertEqual(self.database.db.execute('SELECT id FROM documents').fetchall(),[(5,)])
        for table in ('reviews','review_likes','favorites','download_history'):
            self.assertEqual(self.database.db.execute(f'SELECT * FROM {table}').fetchall(),[])
        self.assertEqual(self.delete().status_code,404)
        self.assertEqual(self.storage,[self.cover])

    def test_delete_book_with_no_legacy_review_likes_table(self):
        self.database.db.executescript('DROP TABLE review_likes;')
        execute = Cursor.execute

        def mysql_missing_likes(cur, sql, args=()):
            try:
                return execute(cur, sql, args)
            except sqlite3.OperationalError as error:
                if str(error) == 'no such table: review_likes':
                    raise ProgrammingError(msg="Table 'fixture.review_likes' doesn't exist", errno=1146) from error
                raise

        with patch.object(Cursor, 'execute', mysql_missing_likes):
            self.assertEqual(self.delete().status_code, 200)
        self.assertEqual(self.database.db.execute('SELECT id FROM documents').fetchall(), [(5,)])
        self.assertEqual(self.database.db.execute('SELECT id FROM reviews').fetchall(), [])
        self.assertEqual(self.storage, [self.cover])

    def test_only_first_approval_decision_wins(self):
        headers = {'X-CSRF-Token':self.token}
        self.assertEqual(self.client.post('/admin-studio/approve/5', headers=headers).status_code,200)
        self.assertEqual(self.client.post('/admin-studio/reject/5', headers=headers).status_code,409)
        self.assertEqual(self.client.post('/admin-studio/approve/5', headers=headers).status_code,409)
        self.assertEqual(self.database.db.execute('SELECT approved,status FROM documents WHERE id=5').fetchone(),(1,'approved'))
        self.assertEqual(self.storage,[])

    def test_rejection_requires_reason_and_records_it_with_the_decision(self):
        headers = {'X-CSRF-Token':self.token}
        path = '/admin-studio/reject/5'
        self.assertEqual(self.client.post(path, headers=headers).status_code, 400)
        self.assertEqual(self.database.db.execute('SELECT status FROM documents WHERE id=5').fetchone(), ('pending',))
        reason = 'Permission to distribute the PDF could not be verified.'
        self.assertEqual(self.client.post(path, headers=headers, data={'reason':reason}).status_code, 200)
        self.assertEqual(self.client.post(path, headers=headers, data={'reason':reason}).status_code, 409)
        self.assertEqual(self.database.db.execute(
            "SELECT subject_id,action,actor_id,note FROM support_workflow_events WHERE subject_kind='book'"
        ).fetchall(), [('5','book_rejected',1,reason)])

    def compete(self, requests):
        from concurrent.futures import ThreadPoolExecutor
        from contextlib import closing
        from tempfile import TemporaryDirectory
        from threading import Barrier, local

        active = local()
        start = Barrier(2, timeout=10)
        app = self.client.application

        class IndependentConnection:
            def cursor(self):
                return Cursor(active.db)

            def start_transaction(self):
                active.db.execute("BEGIN IMMEDIATE")

            def commit(self):
                active.db.commit()

            def rollback(self):
                active.db.rollback()

        def submit(entry):
            path, data = entry
            with closing(sqlite3.connect(filename, timeout=10)) as db:
                active.db = db
                db.create_function("UTC_TIMESTAMP", 0, lambda: "2026-11-23 00:00:00")
                db.execute("PRAGMA foreign_keys=ON")
                client = app.test_client()
                with client.session_transaction() as state:
                    state.update(studio_user_id=1, studio_token='test-session', _csrf_token=self.token)
                start.wait()
                return client.post(path, data=data, headers={'X-CSRF-Token': self.token}).status_code

        with TemporaryDirectory() as directory:
            filename = str(Path(directory) / 'catalogue.sqlite')
            with closing(sqlite3.connect(filename)) as inspection:
                self.database.db.backup(inspection)
                with patch.object(self.database, 'connection', IndependentConnection()):
                    with ThreadPoolExecutor(max_workers=2) as pool:
                        results = list(pool.map(submit, requests))
                books = {key: (title, status) for key, title, status in
                         inspection.execute('SELECT id,title,status FROM documents')}
                events = inspection.execute('SELECT subject_id,action FROM support_workflow_events').fetchall()
                return results, books, events

    def test_competing_book_decisions_commit_once(self):
        results, books, events = self.compete([
            ('/admin-studio/approve/5', {}), ('/admin-studio/reject/5', {'reason': 'Fixture decision'}),
        ])
        self.assertCountEqual(results, [200, 409])
        status = 'approved' if results[0] == 200 else 'rejected'
        self.assertEqual(books[5][1], status)
        self.assertEqual(events, [('5', 'book_' + status)])

    def test_concurrent_edits_commit_only_one_form_version(self):
        fields = self.edit_fields()
        results, books, events = self.compete([
            ('/admin-studio/edit/5', fields), ('/admin-studio/edit/5', dict(fields, title='Competing edit')),
        ])
        self.assertCountEqual(results, [302, 409])
        self.assertEqual(books[5], ('Updated title' if results[0] == 302 else 'Competing edit', 'pending'))
        self.assertEqual(events, [('5', 'book_edited')])

    def test_concurrent_removals_commit_once_and_keep_the_shared_pdf(self):
        actions = [('/admin-studio/delete/4', {'reason': 'Confirmed duplicate catalogue record.'})] * 2
        results, books, events = self.compete(actions)
        self.assertCountEqual(results, [200, 404])
        self.assertNotIn(4, books)
        self.assertIn(5, books)
        self.assertEqual(events, [('4', 'book_removed')])
        self.assertEqual(self.storage, [self.cover])

    def test_edit_audit_failure_rolls_back_metadata_and_allows_retry(self):
        fields = self.edit_fields()
        path = '/admin-studio/edit/5'
        execute = Cursor.execute

        def fail_in_audit(cursor, sql, values=()):
            if sql.startswith('INSERT INTO support_workflow_events'):
                raise DatabaseError('fixture timed out', errno=1205)
            return execute(cursor, sql, values)

        with patch.object(Cursor, 'execute', fail_in_audit):
            result = self.client.post(path, data=fields)
            self.assertEqual(result.status_code, 503)
            self.assertIn(b'Review book details', result.data)
            self.assertNotIn(b'fixture timed out', result.data)
        self.assertEqual(self.database.db.execute('SELECT title FROM documents WHERE id=5').fetchone(),
                         ('Private draft',))
        self.assertEqual(self.database.db.execute('SELECT action FROM support_workflow_events').fetchall(), [])
        self.assertEqual(self.client.post(path, data=fields).status_code, 302)

    def test_catalogue_mutations_reject_unprivileged_sessions_and_forged_csrf(self):
        fields = self.edit_fields()
        self.assertEqual(self.client.post('/admin-studio/edit/5', data=dict(fields, _csrf_token='bad')).status_code, 403)
        with self.client.session_transaction() as state:
            state.clear()
            state.update(team_user_id=1, user_id=1, _csrf_token=self.token)
        for endpoint in ('books', 'books?view=removals', 'edit/5', 'pending/5/pdf'):
            result = self.client.get('/admin-studio/' + endpoint)
            self.assertEqual(result.status_code, 302)
            self.assertIn('/admin-studio/login', result.location)
        self.assertEqual(self.client.post('/admin-studio/edit/5', data=fields).status_code, 302)
        self.assertEqual(self.delete().status_code, 302)
        self.assertEqual(self.database.db.execute('SELECT action FROM support_workflow_events').fetchall(), [])
        self.assertEqual(self.storage, [])

    def test_approval_notification_and_audit_rollback_together(self):
        self.database.db.execute('UPDATE documents SET uploaded_by=1 WHERE id=5')
        self.database.db.commit()
        headers = {'X-CSRF-Token':self.token}
        path = '/admin-studio/approve/5'
        with patch.object(self.lifecycle, 'enqueue_message', side_effect=DatabaseError('internal fixture error', errno=1205)):
            result = self.client.post(path, headers=headers)
        self.assertEqual(result.status_code, 503)
        self.assertNotIn('internal fixture error', result.text)
        self.assertEqual(self.database.db.execute('SELECT approved,status FROM documents WHERE id=5').fetchone(), (0,'pending'))
        for table in ('notifications', 'lifecycle_mail','support_workflow_events'):
            self.assertEqual(self.database.db.execute(f'SELECT COUNT(*) FROM {table}').fetchone(), (0,))
        self.transport.assert_not_called()
        self.assertEqual(self.client.post(path, headers=headers).status_code, 200)
        self.assertEqual(self.client.post(path, headers=headers).status_code, 409)
        self.assertEqual(self.database.db.execute('SELECT type FROM notifications').fetchall(), [('approval',)])
        self.assertEqual(self.database.db.execute('SELECT action,actor_id FROM support_workflow_events').fetchall(), [('book_approved',1)])
        self.assertEqual(self.database.db.execute('SELECT attempts,sent_at IS NOT NULL FROM lifecycle_mail').fetchall(), [(1,1)])
        self.transport.assert_called_once()

    def test_pending_metadata_update_cannot_replace_the_private_cover_with_a_public_address(self):
        path = '/admin-studio/edit/5'
        headers = {'X-CSRF-Token':self.token}
        fields = self.edit_fields()
        self.assertEqual(self.client.post(path,data={**fields,'img':'https://example.test/external.png'},headers=headers).status_code,400)
        self.assertNotEqual(self.database.db.execute('SELECT title FROM documents WHERE id=5').fetchone(),('Updated title',))
        self.assertEqual(self.client.post(path,data=fields,headers=headers).status_code,302)
        self.assertEqual(self.database.db.execute('SELECT title,status,approved FROM documents WHERE id=5').fetchone(),('Updated title','pending',0))

    def test_unexpected_reference_rolls_back_all_children_and_leaves_files(self):
        self.database.db.executescript('CREATE TABLE protected(book_id INTEGER REFERENCES documents(id)); INSERT INTO protected VALUES(4);')
        self.assertEqual(self.delete().status_code,500)
        self.assertEqual(self.database.db.execute('SELECT id FROM reviews').fetchall(),[(8,)])
        self.assertEqual(self.database.db.execute('SELECT book_id FROM favorites').fetchall(),[(4,)])
        self.assertEqual(self.storage,[])


if __name__ == "__main__":
    unittest.main()
