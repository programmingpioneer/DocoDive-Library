"""Real blueprint checks with disposable SQLite and no configured app import."""
from pathlib import Path
from datetime import timedelta
import re
from types import SimpleNamespace
import unittest
from admin.support_team import add_team_management
from support_operations import add_admin_views, add_public_help
from flask import Flask, Blueprint
from jinja2 import BaseLoader
from team_workspace import register_team_workspace
from test_team_workspace import Store

ROOT=Path(__file__).resolve().parents[1]
SUPPORT_LOGIN = '/admin-studio/support-team/login'
SUPPORT_VERIFY = '/admin-studio/support-team/verify'


class WorkspaceTestLoader(BaseLoader):
    def __init__(self, original):
        self.original = original

    def get_source(self, environment, template):
        if template == 'user/help_center.html':
            source, filename, current = self.original.get_source(environment, template)
            return source.replace("{% extends 'user/base.html' %}", ''), filename, current
        return self.original.get_source(environment, template)


class TeamRouteTests(unittest.TestCase):
    def setUp(self):
        self.store=Store()
        self.store.db.executescript('''
          CREATE TABLE documents(id INT,title TEXT,approved INT,download_count INT,view_count INT);
          CREATE TABLE user_points(user_id INT,points INT);
          CREATE TABLE activity_daily(activity_day DATE,user_id INT,page_views INT,reads INT,downloads INT);
          ALTER TABLE reviews ADD COLUMN user_id INT;
          ALTER TABLE reviews ADD COLUMN comment TEXT;
          ALTER TABLE reviews ADD COLUMN rating INT;
          ALTER TABLE reviews ADD COLUMN created_at TIMESTAMP;
          ALTER TABLE book_comments ADD COLUMN created_at TIMESTAMP;
          ALTER TABLE users ADD COLUMN first_name TEXT;
          ALTER TABLE users ADD COLUMN last_name TEXT;
          ALTER TABLE users ADD COLUMN avatar_url TEXT;
          ALTER TABLE users ADD COLUMN bio TEXT;
          ALTER TABLE users ADD COLUMN created_at TIMESTAMP;
          ALTER TABLE user_feedback ADD COLUMN user_id INT;
          CREATE TABLE feedback_replies(id INTEGER PRIMARY KEY,feedback_id INT,user_id INT,message TEXT,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
        ''')
        self.store.db.create_function('CONCAT', -1, lambda *parts: ''.join(str(p or '') for p in parts))
        self.app=Flask(__name__,template_folder=str(ROOT/'templates'),static_folder=str(ROOT/'static'))
        self.app.secret_key='isolated-team-fixture'
        self.app.extensions['account_store']=self.store
        self.app.extensions['studio_auth']=SimpleNamespace(valid_session=lambda *args:False)
        self.app.add_url_rule('/','home',lambda:'Home')
        self.sent_emails=[]
        self.delivery_success=False
        def send_email(*args,**kwargs):
            self.sent_emails.append((args,kwargs))
            return self.delivery_success
        svc=dict(
            get_site_setting=lambda key,default='':{'official_user_id':'1','studio_admin_ids':'[]'}.get(key,default),
            send_email_notification=send_email,
            limiter=SimpleNamespace(limit=lambda *a,**kw:lambda fn:fn),
            is_official_user=lambda uid:uid==1,
            create_notification=lambda *args: self.notices.append(args))
        self.notices=[]
        self.service=register_team_workspace(self.app,svc)
        self.app.config['PUBLIC_SITE_URL']='https://example.test'
        admin=Blueprint('admin',__name__,url_prefix='/admin-studio')
        admin.add_url_rule('/login','login',lambda:'Studio sign in')
        add_team_management(admin,self.app,svc)
        add_admin_views(admin,self.app,svc)
        self.app.register_blueprint(admin)
        add_public_help(self.app)
        # Studio identity is supplied by the fixture. Support sign-in uses the real OTP flow.
        from test_security_regressions import load_function
        from flask import request,session,abort,g,render_template
        import hmac,secrets
        csrf_guard=load_function('csrf_protect',dict(request=request,session=session,abort=abort,hmac=hmac,secrets=secrets))
        forbidden = load_function('forbidden', dict(request=request, render_template=render_template))
        self.app.register_error_handler(403, lambda error: forbidden(error) if request.endpoint == 'team.accept_invite' else error)
        def protect_workspaces():
            g.studio_identity=self.fixture_studio_identity()
            if request.path.startswith(('/admin-studio/', '/official-support/')):
                return csrf_guard()
        self.app.before_request(protect_workspaces)
        self.app.context_processor(lambda: {'studio_user': self.fixture_studio_identity()})
        self.app.jinja_loader=WorkspaceTestLoader(self.app.jinja_loader)
        for fake in ('admin.admin_dashboard','admin.list_users','admin.pending_deletions','admin.tracking',
                     'admin.admin_books_list','admin.admin','admin.pending_books','admin.admin_official_profile','admin.logout'):
            self.app.add_url_rule('/fixture/'+fake, fake, lambda **kwargs:'Fixture')
        self.client=self.app.test_client()

    def fixture_studio_identity(self):
        from flask import session
        uid = session.get('studio_user_id')
        if uid == 1 and session.get('studio_token') == 'fixture-studio':
            return {'id':1,'username':'owner','owner':True,'support':True}
        return None

    def studio_sign_in(self):
        with self.client.session_transaction() as state:
            state.update(studio_user_id=1, studio_token='fixture-studio', _csrf_token='fixture-csrf')

    def sign_in(self,uid):
        token=self.service.start_session(uid,'team')
        with self.client.session_transaction() as state:
            state['team_user_id'],state['team_token'],state['_csrf_token']=uid,token,'fixture-csrf'

    def prepare_authentication(self):
        from password_security import generate_password_hash
        from account_lifecycle import AccountLifecycle

        # Use the real OTP tables and mail composition, with local delivery recorded by the fixture.
        migration = (ROOT / 'migrations/20261029_studio_accounts.sql').read_text()
        authentication_tables = migration.split('CREATE TABLE IF NOT EXISTS admin_login_sessions')[0]
        authentication_tables = re.sub(r',?\s*INDEX\s+\w+\s*\([^)]*\)', '', authentication_tables)
        self.store.db.executescript(authentication_tables.replace('DATETIME(6)', 'TIMESTAMP').replace(' ENGINE=InnoDB', ''))
        mail_table = migration.split('CREATE TABLE IF NOT EXISTS lifecycle_mail', 1)[1].split('CREATE TABLE IF NOT EXISTS activity_daily', 1)[0]
        mail_table = re.sub(r',?\s*INDEX\s+\w+\s*\([^)]*\)', '', mail_table)
        self.store.db.executescript(('CREATE TABLE IF NOT EXISTS lifecycle_mail' + mail_table).replace('DATETIME(6)', 'TIMESTAMP').replace(' ENGINE=InnoDB', ''))
        self.store.db.execute('UPDATE users SET password=? WHERE id IN (2,3)', (generate_password_hash('fixture-password'),))
        self.store.db.commit()
        self.delivery_success = True
        def record_delivery(*args, **kwargs):
            self.sent_emails.append((args, kwargs))
            return self.delivery_success
        self.app.extensions['account_lifecycle'] = AccountLifecycle(self.store, record_delivery, self.app.logger, lambda uid: False)

    def test_replaced_invitation_after_real_otp_can_open_latest_link_and_accept(self):
        from bs4 import BeautifulSoup

        self.prepare_authentication()

        email = 'member@example.test'
        old_path = '/official-support/invitation/' + self.service.invite(1, email, ['support'])
        new_path = '/official-support/invitation/' + self.service.invite(1, email, ['support'])
        self.assertEqual(self.client.get(old_path).location, SUPPORT_LOGIN)
        with self.client.session_transaction() as state:
            csrf = state['_csrf_token']
        credentials = dict(email=email, password='fixture-password', _csrf_token=csrf)
        self.assertEqual(self.client.post(SUPPORT_LOGIN, data=credentials).location, SUPPORT_VERIFY)
        code = re.search(r'Your code is (\d{6})\.', self.sent_emails[-1][0][2]).group(1)
        wrong_code = '000000' if code != '000000' else '111111'
        denied = self.client.post(SUPPORT_VERIFY, data={'code': wrong_code, '_csrf_token': csrf})
        self.assertEqual(denied.status_code, 400)
        error_page = BeautifulSoup(denied.data, 'html.parser')
        self.assertIn('otp-error', error_page.select_one('#support-code')['aria-describedby'].split())
        self.assertEqual(error_page.select_one('#otp-error').parent.get('role'), 'alert')
        with self.client.session_transaction() as state:
            self.assertNotIn('team_user_id', state)
        verified = self.client.post(SUPPORT_VERIFY, data={'code': code, '_csrf_token': csrf})
        self.assertEqual(verified.location, old_path)
        old = self.client.get(old_path)
        self.assertEqual(old.status_code, 403)
        self.assertIn(b'cancelled or replaced', old.data)
        self.assertNotIn(b'Accept team access', old.data)
        self.assertFalse(self.service.has_role(2, 'support'))

        fresh = self.client.get(new_path)
        self.assertEqual(fresh.status_code, 200)
        self.assertIn(b'Accept team access', fresh.data)
        blocked = self.client.post(new_path)
        self.assertEqual(blocked.status_code, 403)
        self.assertIn(b'Reopen invitation', blocked.data)
        self.assertFalse(self.service.has_role(2, 'support'))
        accepted = self.client.post(new_path, data={'_csrf_token': csrf})
        self.assertEqual(accepted.location, SUPPORT_LOGIN)
        self.assertTrue(self.service.has_role(2, 'support'))
        self.assertFalse(self.service.has_role(2, 'studio'))
        confirmation = self.client.get(accepted.location)
        self.assertIn(b'Invitation accepted', confirmation.data)
        self.assertIn(b'Continue to Official Support', confirmation.data)
        continued = self.client.post(SUPPORT_LOGIN, data={'_csrf_token': csrf, 'action': 'continue'})
        self.assertEqual(continued.location, '/official-support/')
        self.assertEqual(self.client.get(continued.location).status_code, 200)
        self.assertEqual(self.client.post(new_path, data={'_csrf_token': csrf}).status_code, 403)
        self.assertEqual(len(self.sent_emails), 2)
        args, kwargs = self.sent_emails[-1]
        self.assertEqual(args[1], email)
        self.assertIn('Welcome to DocoDive Official Support', args[0])
        for path in (SUPPORT_LOGIN, '/official-support/inbox'):
            link = 'https://example.test' + path
            self.assertIn(link, args[2])
            self.assertIn(link, kwargs['html_body'])

    def test_support_login_is_distinct_and_explains_missing_access_after_password(self):
        self.prepare_authentication()
        studio_token = self.service.start_session(1, 'studio')
        self.app.extensions['studio_auth'].valid_session = lambda token, uid: token == studio_token and uid == 1
        with self.client.session_transaction() as state:
            state.update(studio_user_id=1, studio_token=studio_token, _csrf_token='fixture-csrf')
        self.assertEqual(self.client.get('/official-support/').location, SUPPORT_LOGIN)
        page = self.client.get(SUPPORT_LOGIN)
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'Sign in to Official Support', page.data)
        self.assertIn(b'support-auth', page.data)
        response = self.client.post(SUPPORT_LOGIN, data=dict(
            email='other@example.test', password='fixture-password', _csrf_token='fixture-csrf'))
        self.assertEqual(response.status_code, 403)
        self.assertIn(b'does not have Official Support access', response.data)
        self.assertIn(b'id="support-password"', response.data)
        self.assertEqual(self.sent_emails, [])

        self.sign_in(1)
        response = self.client.post('/official-support/logout', data={'_csrf_token': 'fixture-csrf'})
        self.assertEqual(response.location, SUPPORT_LOGIN)
        with self.client.session_transaction() as state:
            self.assertEqual(state['studio_token'], studio_token)
            self.assertNotIn('team_token', state)

    def test_welcome_delivery_failure_can_retry_without_another_grant(self):
        self.prepare_authentication()
        self.delivery_success = False
        token = self.service.invite(1, 'member@example.test', ['support'])
        path = '/official-support/invitation/' + token
        self.sign_in(2)
        response = self.client.post(path, data={'_csrf_token': 'fixture-csrf'})
        self.assertEqual(response.location, SUPPORT_LOGIN)
        self.assertTrue(self.service.has_role(2, 'support'))
        key, attempts, sent = self.store.query('SELECT event_key,attempts,sent_at FROM lifecycle_mail', one=True)
        self.assertEqual((attempts, sent), (1, None))
        self.delivery_success = True
        lifecycle = self.app.extensions['account_lifecycle']
        next_attempt = self.store.query('SELECT next_attempt FROM lifecycle_mail', one=True)[0]
        lifecycle.clock = lambda: next_attempt
        lifecycle.deliver_mail(limit=1, event_key=key)
        self.assertEqual(self.store.query('SELECT attempts,sent_at FROM lifecycle_mail', one=True), (2, next_attempt))
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM team_events WHERE event='invitation_accepted'", one=True), (1,))

    def test_invite_is_checked_again_on_submit_and_status_is_private(self):
        token = self.service.invite(1, 'member@example.test', ['support'])
        path = '/official-support/invitation/' + token
        self.sign_in(2)
        self.assertEqual(self.client.get(path).status_code, 200)
        self.service.invite(1, 'member@example.test', ['support'])
        response = self.client.post(path, data={'_csrf_token': 'fixture-csrf'})
        self.assertEqual(response.status_code, 403)
        self.assertIn(b'cancelled or replaced', response.data)
        self.assertFalse(self.service.has_role(2, 'support'))

        self.sign_in(1)
        wrong_recipient = self.client.get(path)
        self.assertEqual(wrong_recipient.status_code, 403)
        self.assertNotIn(b'cancelled or replaced', wrong_recipient.data)
        self.assertNotIn(b'member@example.test', wrong_recipient.data)

    def test_unsigned_and_normal_reader_cookies_do_not_grant_workspace_access(self):
        with self.client.session_transaction() as state: state['user_id']=1
        response=self.client.get('/official-support/')
        self.assertEqual(response.status_code,302)
        self.assertEqual(response.location, SUPPORT_LOGIN)
        self.assertEqual(self.client.get('/official-support/login').location, SUPPORT_LOGIN)

    def test_support_can_reply_but_cannot_manage_team_and_csrf_is_required(self):
        token=self.service.invite(1,'member@example.test',['support'])
        self.service.accept(2,token)
        self.sign_in(2)
        self.assertEqual(self.client.get('/admin-studio/support-team').status_code,403)
        for view in ('access', 'sessions', 'invite'):
            self.assertEqual(self.client.get(f'/admin-studio/support-team?view={view}').status_code,403)
        for action in ('member/2/revoke', 'invitation/' + 'a' * 64 + '/cancel'):
            self.assertEqual(self.client.post('/admin-studio/support-team/' + action,
                data={'_csrf_token':'fixture-csrf'}).status_code,403)
        self.assertEqual(self.client.post('/official-support/team',data={'_csrf_token':'fixture-csrf'}).status_code,405)
        url='/official-support/reply/feedback/10'
        self.assertEqual(self.client.post(url,json=dict(reply='Thanks',request_key='p'*32)).status_code,403)
        data=dict(reply='Thanks <script>escaped</script>',request_key='p'*32)
        response=self.client.post(url,json=data,headers={'X-CSRF-Token':'fixture-csrf'})
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json['result'],'created')
        self.assertEqual(self.client.post(url,json=data,headers={'X-CSRF-Token':'fixture-csrf'}).json['result'],'duplicate')
        page=self.client.get('/official-support/')
        self.assertEqual(page.status_code,200)
        self.assertIn(b'&lt;script&gt;escaped&lt;/script&gt;',page.data)
        self.assertIn('no-store',page.headers['Cache-Control'])

    def test_revocation_denies_next_request_and_outage_returns_safe_503(self):
        token=self.service.invite(1,'member@example.test',['support'])
        self.service.accept(2,token)
        self.sign_in(2)
        self.service.revoke(1,2,'support')
        self.assertNotEqual(self.client.get('/official-support/').status_code,200)
        self.sign_in(1)
        self.store.db.close()
        response=self.client.get('/official-support/')
        self.assertEqual(response.status_code,503)
        self.assertIn(b'temporarily unavailable',response.data)
        self.assertNotIn(b'sqlite',response.data)

    def test_inbox_deep_link_keeps_list_and_renders_only_selected_composer(self):
        token=self.service.invite(1,'member@example.test',['support'])
        self.service.accept(2,token)
        self.sign_in(2)
        self.store.db.execute("INSERT INTO user_feedback VALUES(12,'Second record','Separate thread',0,CURRENT_TIMESTAMP,NULL,NULL,3)")
        self.store.db.commit()
        page=self.client.get('/official-support/inbox?item=10')
        self.assertEqual(page.status_code,200)
        self.assertIn(b'Second record',page.data)
        self.assertIn(b'/official-support/reply/feedback/10',page.data)
        self.assertNotIn(b'/official-support/reply/feedback/12',page.data)
        self.assertEqual(self.client.get('/official-support/inbox?item=9999').status_code,404)

    def test_owner_sees_team_and_current_grants(self):
        self.studio_sign_in()
        response=self.client.get('/admin-studio/support-team')
        self.assertEqual(response.status_code,200)
        self.assertIn(b'Invite a teammate',response.data)

    def test_session_history_filters_keep_role_scope_and_exclude_token_material(self):
        from bs4 import BeautifulSoup

        self.studio_sign_in()
        self.service.accept(2, self.service.invite(1, 'member@example.test', ['support']))
        support_token = self.service.start_session(2, 'team')
        studio_token = self.service.start_session(1, 'studio')
        self.service.end_session(2, support_token)
        result = self.client.get('/admin-studio/support-team?view=sessions&workspace=support&member=MEMBER&reason=logout&days=30')
        self.assertEqual(result.status_code, 200)
        self.assertNotIn(support_token.encode(), result.data)
        self.assertNotIn(self.service.digest(studio_token).encode(), result.data)
        page = BeautifulSoup(result.data, 'html.parser')
        self.assertEqual([row['data-session-workspace'] for row in page.select('tr[data-session-workspace]')], ['support'])
        empty = self.client.get('/admin-studio/support-team?view=sessions&member=%25')
        self.assertIn(b'No sessions match these filters.', empty.data)

    def test_expired_used_and_unknown_invitations_have_safe_denial_pages(self):
        accepted = self.service.invite(1, 'member@example.test', ['support'])
        self.service.accept(2, accepted)
        expired = self.service.invite(1, 'member@example.test', ['support'])
        deadline = self.service.clock() + timedelta(days=2)
        self.service.clock = lambda: deadline
        self.sign_in(2)
        for token, explanation in (
            (accepted, b'already been accepted'),
            (expired, b'has expired'),
            ('z' * 43, b'link is unavailable'),
        ):
            for method in ('GET', 'POST'):
                with self.subTest(explanation=explanation, method=method):
                    result = self.client.open('/official-support/invitation/' + token, method=method,
                        data={'_csrf_token':'fixture-csrf'} if method == 'POST' else None)
                    self.assertEqual(result.status_code, 403)
                    self.assertIn(explanation, result.data)
                    self.assertIn(b'role="alert"', result.data)
                    self.assertIn('no-store', result.headers['Cache-Control'])
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM team_events WHERE event='invitation_accepted'", one=True), (1,))

    def test_invitation_sends_shared_branded_html_and_matching_plain_action(self):
        self.studio_sign_in()
        self.delivery_success=True
        response=self.client.post('/admin-studio/support-team',data=dict(
            email='invitee@example.test',roles=['support'],_csrf_token='fixture-csrf'))
        self.assertEqual(response.status_code,302)
        args,kwargs=self.sent_emails[-1]
        self.assertEqual(args[1],'invitee@example.test')
        self.assertIn('48 hours',args[2])
        self.assertIn('verified personal account',args[2])
        self.assertIn('data-docodive-email="v1"',kwargs['html_body'])
        self.assertIn('/official-support/invitation/',args[2])
        self.assertIn('Accept team invitation',kwargs['html_body'])

    def test_failed_invitation_delivery_preserves_access_boundary(self):
        self.studio_sign_in()
        response=self.client.post('/admin-studio/support-team',data=dict(
            email='invitee@example.test',roles=['support'],_csrf_token='fixture-csrf'))
        self.assertEqual(response.status_code,302)
        with self.client.session_transaction() as state:
            self.assertIn('delivery failed', state['_flashes'][-1][1])
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM team_invitations WHERE revoked_at IS NULL'),[(0,)])

    def test_invite_validation_preserves_input_and_focuses_the_rejected_address(self):
        from bs4 import BeautifulSoup

        self.studio_sign_in()
        result = self.client.post('/admin-studio/support-team?view=invite',
            data={'email': 'reader@example', '_csrf_token': 'fixture-csrf'})
        self.assertEqual(result.status_code, 400)
        page = BeautifulSoup(result.data, 'html.parser')
        field = page.select_one('#team-email')
        self.assertEqual(field['value'], 'reader@example')
        self.assertEqual(field['aria-invalid'], 'true')
        self.assertTrue(field.has_attr('autofocus'))
        self.assertIn('team-invite-error', field['aria-describedby'].split())
        self.assertEqual(page.select_one('#team-invite-error').parent['role'], 'alert')
        self.assertFalse(self.sent_emails)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM team_invitations', one=True), (0,))

    def test_official_reader_cannot_bypass_support_audit_through_public_mutations(self):
        writes=[]
        names=('add_comment','add_feedback_reply','edit_reply','delete_reply','add_review',
               'user_feedback','edit_feedback','delete_feedback','toggle_review_like',
               'toggle_feedback_like','toggle_reply_like','toggle_favorite','track_download_route')
        for name in names:
            self.app.add_url_rule('/fixture/'+name,name,lambda:writes.append('write') or 'saved',methods=['POST'])
        with self.client.session_transaction() as state:state['user_id']=1
        for name in names:
            with self.subTest(name=name):
                self.assertEqual(self.client.post('/fixture/'+name).status_code,403)
        self.assertEqual(writes,[])
        with self.client.session_transaction() as state:state['user_id']=2
        self.assertEqual(self.client.post('/fixture/add_comment').status_code,200)

    def test_dual_login_heartbeat_is_bound_to_the_visible_workspace(self):
        invite=self.service.invite(1,'member@example.test',['support'])
        self.service.accept(2,invite)
        self.sign_in(2)
        studio_token=self.service.start_session(1,'studio')
        self.app.extensions['studio_auth'].valid_session=lambda token,uid:token==studio_token and uid==1
        with self.client.session_transaction() as state:
            state.update(studio_user_id=1,studio_token=studio_token)
        signal=dict(workspace='studio',sequence=100,visible=True,focused=True,recent_input=True)
        response=self.client.post('/official-support/heartbeat',json=signal,headers={'X-CSRF-Token':'fixture-csrf'})
        self.assertEqual(response.status_code,200)
        self.assertEqual(self.store.query('SELECT user_id,last_seq FROM team_sessions ORDER BY user_id'),[(1,100),(2,0)])
        signal.update(workspace='team',sequence=101)
        self.assertEqual(self.client.post('/official-support/heartbeat',json=signal,headers={'X-CSRF-Token':'fixture-csrf'}).status_code,200)
        self.assertEqual(self.store.query('SELECT user_id,last_seq FROM team_sessions ORDER BY user_id'),[(1,100),(2,101)])


if __name__=='__main__':unittest.main()
