"""Reader library/preferences render against isolated fixtures only."""
from bs4 import BeautifulSoup
import test_community_views
import unittest


class ReaderPageTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_community_views.CommunityViewTests()
        self.fixture.setUp()

    def test_saved_and_history_cards_keep_destinations_and_escape_content(self):
        books=[dict(id=8,title='<script>unsafe</script>',author='A long author',level='Python',slug=None,image_url=None,downloaded_at='2026-11-01 12:00'),
               dict(id=9,title=' ',author=None,level='Other',slug='other-book',image_url=None,downloaded_at='2026-10-31 12:00')]
        for name in ('user_favorites','user_history'):
            html=self.fixture.render(name,pdfs=books)
            doc=BeautifulSoup(html,'html.parser')
            self.assertIsNotNone(doc.select_one('[data-reader-library] input[type=search]'))
            self.assertEqual(len(doc.select('.shelf-card')),2)
            self.assertNotIn('<script>unsafe</script>',html)
            self.assertIn('Untitled book',html)
            if name=='user_history':self.assertIsNotNone(doc.select_one('a[href="/book/8/8/download"]'))
            else:self.assertEqual(len(doc.select('button.shared-preview-trigger')),2)

    def test_empty_library_provides_real_browse_route(self):
        for name in ('user_favorites','user_history'):
            doc=BeautifulSoup(self.fixture.render(name,pdfs=[]),'html.parser')
            self.assertIsNotNone(doc.select_one('.reader-library-empty a[href="/books"]'))
            self.assertEqual(len(doc.select('.shelf-card')),0)

    def test_library_queries_scope_owner_publication_search_sort_and_pages(self):
        from flask import Flask, abort, jsonify, redirect, request, session, url_for
        from types import SimpleNamespace
        from test_optional_review_backend import Cursor
        from test_security_regressions import load_function
        import sqlite3

        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.create_function('LOCATE', 2, lambda term, text: (text or '').find(term) + 1)
        db.executescript('''
            CREATE TABLE categories (id INTEGER, level TEXT);
            INSERT INTO categories VALUES (1, 'Python');
            CREATE TABLE documents (id INTEGER, title TEXT, category_id INTEGER, author TEXT,
                image_url TEXT, language TEXT, slug TEXT, approved INTEGER, status TEXT, resource_type TEXT);
            CREATE TABLE favorites (user_id INTEGER, book_id INTEGER);
            CREATE TABLE download_history (user_id INTEGER, book_id INTEGER, downloaded_at TEXT);
        ''')
        db.executemany("INSERT INTO documents VALUES (?, ?, 1, 'Fixture author', NULL, 'English', ?, ?, ?, 'pdf')",
                       [(i, f'Case {i:02}', f'case-{i}', i != 28, 'rejected' if i == 27 else None)
                        for i in range(1, 30)])
        ownership = [(1 if i != 29 else 2, i) for i in range(1, 30)]
        db.executemany('INSERT INTO favorites VALUES (?, ?)', ownership)
        db.executemany("INSERT INTO download_history VALUES (?, ?, '2026-11-29')", ownership)
        app = Flask(__name__)
        app.secret_key = 'disposable-secret'
        scope = dict(abort=abort, redirect=redirect, request=request, session=session, url_for=url_for,
                     mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: Cursor(db))),
                     render_template=lambda template, **data: jsonify(data))
        load = load_function('reader_library_records', scope)
        app.add_url_rule('/login', 'user_login', lambda: 'Login')
        app.add_url_rule('/favorites', 'user_favorites', load)
        app.add_url_rule('/history', 'user_history', lambda: load(history=True))
        client = app.test_client()
        for path in ('/favorites', '/history'):
            self.assertEqual(client.get(path).status_code, 302)
        with client.session_transaction() as state:
            state['user_id'] = 1
        for path in ('/favorites', '/history'):
            first = client.get(path + '?q=fixture&sort=za').json
            self.assertEqual(first['library_total'], 26)
            self.assertEqual([item['id'] for item in first['pdfs']], list(range(26, 2, -1)))
            second = client.get(path + '?q=fixture&sort=za&page=2').json
            self.assertEqual([item['id'] for item in second['pdfs']], [2, 1])
            self.assertEqual(second['pdfs'][0]['slug'], 'case-2')
            self.assertEqual(client.get(path + '?q=Case%2029').json['pdfs'], [])

    def test_menu_links_participate_in_bootstrap_arrow_navigation(self):
        doc=BeautifulSoup(self.fixture.render('user_favorites',pdfs=[]),'html.parser')
        for selector,minimum in [('.reader-learning-menu a.mega-item',20),('.reader-community-menu a.mega-item',4)]:
            links=doc.select(selector)
            self.assertGreaterEqual(len(links),minimum)
            self.assertTrue(all('dropdown-item' in link.get('class',[]) for link in links))

    def test_paused_preferences_preserve_native_categories_and_frequency(self):
        html=self.fixture.render('preferences',pref=dict(notify_new_books=False,favorite_categories=['Long <topic>'],email_frequency='off'),categories=['Python','Long <topic>'])
        doc=BeautifulSoup(html,'html.parser')
        form=doc.select_one('form[action="/user/preferences"]')
        self.assertEqual(form.select_one('input[name=_csrf_token]')['value'],'test-csrf')
        self.assertFalse(form.select_one('[name=notify_new_books]').has_attr('checked'))
        selected=form.select('[name=favorite_categories][checked]')
        self.assertEqual([e['value'] for e in selected],['Long <topic>'])
        self.assertFalse(any(e.has_attr('disabled') for e in form.select('input')))
        selected_frequency=form.select_one('input[name=email_frequency][checked]')
        self.assertIsNotNone(selected_frequency)
        self.assertEqual(selected_frequency['value'],'off')
        self.assertEqual({e['value'] for e in form.select('input[name=email_frequency]')},{'daily','weekly','off'})
        self.assertIn('all categories',html.lower())
