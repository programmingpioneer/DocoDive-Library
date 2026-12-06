"""Render real community templates without app config, credentials or services."""
import ast
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
import unittest
from flask import Flask, jsonify, render_template, request, session, abort
import test_admin_studio
from test_security_regressions import load_function
from seo import register_seo
from community_presentation import achievement_summary, rank_leaders

ROOT=Path(__file__).resolve().parents[1]


class CommunityViewTests(unittest.TestCase):
    def setUp(self):
        case=test_admin_studio.StudioTests();case.setUp()
        self.app=case.app
        register_seo(self.app,case.svc)
        self.app.jinja_env.filters['slugify']=lambda v:str(v).lower().replace(' ','-')
        tree=ast.parse((ROOT/'tests/test_admin_studio.py').read_text(encoding='utf-8'))
        method=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='test_public_pages_render_metadata_and_javascript')
        values={}
        for n in method.body:
            if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('book','context'):
                exec(compile(ast.Module(body=[n],type_ignores=[]),'community-fixture','exec'),values)
        self.values=dict(values['context'],downloads=12,favorites=2,reviews=3,streak=4,longest=8,
            achievements=achievement_summary(12,2,3,8),unlocked_badges=[],current_badge=None,
            user=(1,'reader','private-reader@example.test',1,datetime(2026,1,1),None,'A bio',{},'A','Reader',None),
            total_uploads=1,total_reviews=3,total_favorites=2,total_points=20,total_downloads=12,
            social_links={},is_official=False,custom_badge=None)

    def render(self,name,owner=True,**extra):
        with self.app.test_request_context('/user/stats'):
            session.update(user_id=1 if owner else 2,user_name='reader',_csrf_token='test-csrf')
            return render_template('user/'+name+'.html',**dict(self.values,**extra))

    def test_public_profile_hides_email_and_owner_controls(self):
        public=self.render('user_profile',owner=False)
        self.assertNotIn('private-reader@example.test',public)
        self.assertNotIn('class="profile-actions"',public)
        own=self.render('user_profile')
        self.assertIn('private-reader@example.test',own)
        self.assertIn('class="profile-actions"',own)
        self.assertIn('4 / 9 unlocked',own)

    def test_suggestion_search_and_status_apply_across_pages(self):
        import sqlite3
        from test_optional_review_backend import Cursor

        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.create_function('LOCATE', 2, lambda part, text: text.find(part) + 1)
        db.executescript('''
            CREATE TABLE users (id INTEGER, username TEXT, avatar_url TEXT);
            CREATE TABLE user_feedback (id INTEGER, user_id INTEGER, subject TEXT, message TEXT,
                created_at TEXT, like_count INTEGER, official_reply TEXT, official_replied_at TEXT);
            INSERT INTO users VALUES (1, 'reader', NULL);
        ''')
        db.executemany("INSERT INTO user_feedback VALUES (?, 1, ?, 'Python learning', '2026-01-01', ?, ?, NULL)",
                       [(i, f'Idea {i}', i if i != 1 else 100, 'Thanks' if i < 33 else None) for i in range(1, 36)])
        app = Flask(__name__)
        app.testing = True
        scope = dict(request=request, session=session, abort=abort,
                     mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: Cursor(db))),
                     render_template=lambda template, **values: jsonify(values))
        app.add_url_rule('/feedback', 'user_feedback', load_function('user_feedback', scope))
        client = app.test_client()
        first = client.get('/feedback?q=python&status=answered&sort=supported').get_json()
        self.assertTrue(first['has_next'])
        self.assertEqual(first['suggestion_total'], 35)
        self.assertEqual(first['suggestion_answered'], 32)
        self.assertEqual(first['feedbacks'][0]['id'], 1)
        second = client.get('/feedback?q=python&status=answered&sort=supported&page=2').get_json()
        self.assertEqual(len(second['feedbacks']), 2)
        self.assertFalse(second['has_next'])
        opened = client.get('/feedback?status=open').get_json()
        self.assertEqual([item['id'] for item in opened['feedbacks']], [35, 34, 33])

    def test_official_profile_has_edit_controls_without_reader_stats(self):
        from bs4 import BeautifulSoup
        doc = BeautifulSoup(self.render('user_profile', is_official=True, custom_badge='reader-token'), 'html.parser')
        self.assertIsNotNone(doc.select_one('.profile-actions a[href="/user/profile/edit"]'))
        self.assertIsNone(doc.select_one('.profile-page a[href="/user/stats"], .community-metrics, .profile-display-badge'))

    def test_suggestion_thread_pages_keep_ties_and_exclude_orphans(self):
        import sqlite3
        from unittest.mock import patch
        from test_optional_review_backend import Cursor

        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript('''
            CREATE TABLE users (id INTEGER, username TEXT, avatar_url TEXT);
            CREATE TABLE user_feedback (id INTEGER PRIMARY KEY);
            CREATE TABLE feedback_replies (id INTEGER PRIMARY KEY, feedback_id INTEGER,
                user_id INTEGER, message TEXT, created_at TEXT);
            CREATE TABLE reply_likes (reply_id INTEGER, user_id INTEGER);
            INSERT INTO user_feedback VALUES (1);
        ''')
        db.executemany("INSERT INTO feedback_replies VALUES (?, ?, NULL, 'Reply', '2026-11-29')",
                       [(i, 1 if i <= 23 else 2) for i in range(1, 25)])
        app = Flask(__name__)
        scope = dict(request=request, session=session, abort=abort, jsonify=jsonify,
                     mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: Cursor(db))),
                     is_official_user=lambda user_id: False)
        app.add_url_rule('/feedback/<int:feedback_id>', view_func=load_function('get_feedback_replies', scope))
        with patch('community_staff.public_reply_ownership', return_value=set()), \
                patch('team_workspace.public_badge_kinds', return_value={}):
            client = app.test_client()
            first = client.get('/feedback/1')
            self.assertEqual([item['id'] for item in first.json], list(range(1, 21)))
            second = client.get('/feedback/1?after=' + first.headers['X-Next-Reply'])
            self.assertEqual([item['id'] for item in second.json], [21, 22, 23])
            self.assertNotIn('X-Next-Reply', second.headers)
            self.assertEqual(client.get('/feedback/2').json, [])
            self.assertEqual(client.get('/feedback/1?after=-1').status_code, 400)

    def test_staff_controls_render_only_for_authorized_viewers(self):
        from bs4 import BeautifulSoup
        for endpoint, template, path, values in [
            ('reviews_page', 'reviews', '/reviews', {'reviews': [dict(review_id=4,rating=5,comment='Helpful')]}),
            ('book_detail', 'book_detail', '/book/4', {'reviews': [dict(id=4,rating=5,comment='Helpful')]}),
            ('user_feedback', 'feedback', '/feedback', {'feedbacks': [dict(id=4,user_id=2,username='reader',subject='Idea',message='Helpful',created_at=datetime(2026,1,1))]}),
        ]:
            for allowed in (False, True):
                with self.subTest(endpoint=endpoint, allowed=allowed), self.app.test_request_context(path):
                    self.assertEqual(request.endpoint, endpoint)
                    html = render_template('user/'+template+'.html', **dict(self.values, can_moderate_community=allowed, **values))
                    doc = BeautifulSoup(html, 'html.parser')
                    self.assertEqual(bool(doc.select_one('#communityModDialog')), allowed)
                    self.assertEqual(bool(doc.select_one('button[data-community-action="reply"][data-target="4"]')), allowed)
                    self.assertIsNone(doc.select_one('button[data-community-action="remove"][data-target="4"]'))

    def test_stats_show_only_server_unlocked_badge_choices(self):
        badges=[dict(key='first_download',name='First Download',icon='stored-token',threshold=1)]
        html=self.render('user_stats',unlocked_badges=badges,current_badge='stored-token')
        self.assertIn('name="custom_badge" value="stored-token" checked',html)
        self.assertEqual(html.count('name="custom_badge"'),2)  # eligible choice and removal
        self.assertIn('name="_csrf_token" value="test-csrf"',html)
        self.assertNotIn('hrs reading',html)

    def test_badges_view_reuses_earned_choices_and_posts_back_to_itself(self):
        badges = [dict(key='first_download', name='First Download', icon='stored-token', threshold=1)]
        html = self.render('user_stats', badges_view=True, unlocked_badges=badges)
        self.assertIn('<h1>My badges</h1>', html)
        self.assertIn('action="/user/stats?view=badges"', html)
        self.assertIn('name="custom_badge" value="stored-token"', html)
        self.assertNotIn('Your activity mix', html)

    def test_profile_ignores_malformed_or_unsafe_stored_social_links(self):
        from bs4 import BeautifulSoup
        cases=[None,True,['https://example.test'], 'unexpected text',
               {'Website':'https://example.test','Bad':'javascript:alert(1)',
                'Number':42,'Object':{'url':'https://example.test'},'Empty':None}]
        for links in cases:
            with self.subTest(links=links):
                doc=BeautifulSoup(self.render('user_profile',social_links=links),'html.parser')
                actual=[a.get('href') for a in doc.select('.profile-social-links a')]
                self.assertEqual(actual,['https://example.test'] if isinstance(links,dict) else [])

    def test_small_leaderboards_do_not_create_placeholder_people(self):
        people=rank_leaders([dict(username='one',name='One',avatar_url=None,points=10,badge_count=1)])
        html=self.render('leaderboard',leaderboard=people)
        self.assertEqual(html.count('class="ranking-place ranking-place--'),1)
        self.assertNotIn('Building weekly history',html)
        self.assertIn('Comparison history pending',html)
        self.assertIn('<dd>Unavailable</dd>',html)

    def test_404_recovers_even_when_recommendation_query_is_unavailable(self):
        def unavailable(*args,**kwargs):raise RuntimeError('fixture unavailable')
        common=load_function('inject_common',dict(session=session,app=self.app,is_official_user=unavailable,studio_content_setting=unavailable))
        self.app.context_processor(common)
        handler=load_function('not_found',dict(mysql=SimpleNamespace(connection=SimpleNamespace(cursor=unavailable)),app=self.app,render_template=render_template))
        self.app.register_error_handler(404,handler)
        response=self.app.test_client().get('/this-page-does-not-exist')
        self.assertEqual(response.status_code,404)
        self.assertIn(b'name="robots" content="noindex,follow"',response.data)
        self.assertIn(b'Search the library',response.data)

    def test_book_fallback_escapes_titles_and_handles_blank_titles(self):
        books=[dict(id=8,slug=None,title=' ',author=None,image_url=None),dict(id=9,slug=None,title='<script>alert(1)</script>',image_url=None)]
        html=self.render('404',trending_books=books)
        self.assertIn('Untitled book',html)
        self.assertNotIn('<script>alert(1)</script>',html)
        self.assertEqual(html.count('shared-preview-trigger'),2)

    def test_other_recovery_handlers_keep_their_http_status_and_noindex(self):
        handlers={400:'bad_request',401:'unauthorized',403:'forbidden',429:'too_many_requests',500:'internal_error',503:'service_unavailable'}
        for code,name in handlers.items():
            self.app.register_error_handler(code,load_function(name,dict(render_template=render_template,request=request)))
        self.app.add_url_rule('/fixture-error/<int:code>','fixture_error',lambda code:abort(code))
        for code in handlers:
            with self.subTest(code=code):
                response=self.app.test_client().get('/fixture-error/'+str(code))
                self.assertEqual(response.status_code,code)
                self.assertIn(b'noindex,follow',response.data)
                self.assertIn(b'Back to home',response.data)

    def badge_update(self, selected):
        tree=ast.parse((ROOT/'app.py').read_text(encoding='utf-8-sig'))
        definitions=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BADGE_DEFS' for t in n.targets)))
        calls=[]
        class Cursor:
            def execute(self,sql,args=()):self.sql=sql;calls.append((sql,args))
            def fetchone(self):
                if 'download_history' in self.sql:return (1,)
                if 'user_streaks' in self.sql:return (0,0)
                if 'custom_badge FROM' in self.sql:return (None,)
                return (0,)
            def close(self):pass
        mysql=SimpleNamespace(connection=SimpleNamespace(cursor=Cursor,commit=lambda:None))
        scope=dict(mysql=mysql,session={'user_id':1},request=SimpleNamespace(method='POST',args={'view':'badges'},form={'custom_badge':selected(definitions)}),BADGE_DEFS=definitions,render_template=lambda name,**context:context)
        result=load_function('user_stats',scope)()
        return calls,result

    def test_forged_locked_badge_cannot_be_saved(self):
        calls,_=self.badge_update(lambda defs:next(b['icon'] for b in defs if b['key']=='legend'))
        self.assertFalse(any(sql.startswith('UPDATE') for sql,_ in calls))

    def test_existing_unlocked_badge_token_is_still_accepted(self):
        calls,result=self.badge_update(lambda defs:defs[0]['icon'])
        updates=[args for sql,args in calls if sql.startswith('UPDATE')]
        self.assertEqual(len(updates),1)
        self.assertEqual(result['current_badge'],updates[0][0])
        self.assertTrue(result['badges_view'])
