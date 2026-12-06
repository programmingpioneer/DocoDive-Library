"""Upload history uses disposable SQL data and isolated route bodies only."""
import sqlite3
from types import SimpleNamespace
import unittest
from flask import Flask, jsonify, redirect, request, session, url_for
from test_security_regressions import load_function


class UploadHistoryTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.secret_key = 'local-test-only'
        self.db = sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE documents(id INTEGER, title TEXT, author TEXT, status TEXT, created_at TEXT, uploaded_by INTEGER)')
        self.db.executemany('INSERT INTO documents VALUES(?,?,?,?,?,?)', [
            (i, 'Owned book '+str(i), 'An author', ['pending','approved','rejected'][i % 3], '2026-11-01 12:00:00', 7)
            for i in range(1, 13)
        ] + [(99, 'Another reader private book', 'Other author', 'pending', '2026-11-13', 8)])
        self.statements = []
        self.closed = 0
        owner = self
        class Cursor:
            def __init__(self): self.raw = owner.db.cursor()
            def execute(self, sql, args=()):
                owner.statements.append((sql, args))
                self.raw.execute(sql.replace('%s','?'), args)
            def fetchone(self): return self.raw.fetchone()
            def fetchall(self): return self.raw.fetchall()
            def close(self):
                owner.closed += 1
                self.raw.close()
        scope = dict(
            mysql=SimpleNamespace(connection=SimpleNamespace(cursor=Cursor)),
            jsonify=jsonify, request=request, session=session, redirect=redirect, url_for=url_for,
            render_template=lambda template, **context: jsonify(context),
        )
        load_function('_owned_upload_page', scope)
        self.view = load_function('user_uploads', scope)
        self.app.add_url_rule('/api/user/uploads', view_func=self.view)
        self.app.add_url_rule('/user/login', 'user_login', lambda: 'Sign in')
        self.app.add_url_rule('/user/contributions', view_func=load_function('reader_contributions', scope))
        self.client = self.app.test_client()

    def tearDown(self):
        self.db.close()

    def sign_in(self):
        with self.client.session_transaction() as state: state['user_id'] = 7

    def test_authentication_happens_before_any_database_read(self):
        self.assertEqual(self.client.get('/api/user/uploads?page=2').status_code, 401)
        self.assertEqual(self.statements, [])

    def test_each_page_reads_only_five_owned_rows_in_stable_order(self):
        self.sign_in()
        seen = []
        for page, expected_ids in [(1,[12,11,10,9,8]), (2,[7,6,5,4,3]), (3,[2,1])]:
            data = self.client.get('/api/user/uploads?page='+str(page)).get_json()
            self.assertIsInstance(data, dict)
            self.assertEqual({k:data[k] for k in ('total','page','pages','per_page')}, dict(total=12,page=page,pages=3,per_page=5))
            self.assertEqual([book['id'] for book in data['uploads']], expected_ids)
            self.assertTrue(all('status' in book for book in data['uploads']))
            seen.extend(expected_ids)
        self.assertEqual(len(set(seen)), 12)
        row_queries = [(sql,args) for sql,args in self.statements if not sql.startswith('SELECT COUNT')]
        self.assertEqual(len(row_queries), 3)
        for index,(sql,args) in enumerate(row_queries):
            self.assertIn('uploaded_by = %s', sql)
            self.assertIn('LIMIT %s OFFSET %s', sql)
            self.assertEqual(args, (7,5,index*5))
        self.assertEqual(self.closed, 3)

    def test_invalid_page_is_rejected_before_database_reads(self):
        self.sign_in()
        for page in ('0','-1','abc','1.5',''):
            with self.subTest(page=page):
                self.assertEqual(self.client.get('/api/user/uploads?page='+page).status_code, 400)
        self.assertEqual(self.statements, [])

    def test_out_of_range_page_and_empty_history_have_valid_metadata(self):
        self.sign_in()
        last = self.client.get('/api/user/uploads?page=999').get_json()
        self.assertEqual((last['page'],len(last['uploads'])), (3,2))
        self.db.execute('DELETE FROM documents WHERE uploaded_by=7')
        empty = self.client.get('/api/user/uploads?page=3').get_json()
        self.assertEqual(empty, dict(uploads=[],total=0,page=1,pages=1,per_page=5,
                                     counts=dict(all=0,pending=0,approved=0,rejected=0)))

    def test_status_filters_are_applied_before_pagination_and_keep_owned_totals(self):
        self.sign_in()
        data = self.client.get('/api/user/uploads?status=pending&page=10').get_json()
        self.assertEqual(data['page'], 1)
        self.assertEqual(data['counts'], dict(all=12,pending=4,approved=4,rejected=4))
        self.assertEqual([book['id'] for book in data['uploads']], [12, 9, 6, 3])
        self.assertTrue(all(book['status'] == 'pending' for book in data['uploads']))

    def test_contributions_use_the_same_owned_records_as_the_api(self):
        self.assertEqual(self.client.get('/user/contributions').status_code, 302)
        self.assertEqual(self.statements, [])
        self.sign_in()
        page = self.client.get('/user/contributions?status=approved').get_json()
        api = self.client.get('/api/user/uploads?status=approved').get_json()
        self.assertEqual(page.pop('status'), 'approved')
        self.assertEqual(page, api)


if __name__ == '__main__': unittest.main()
