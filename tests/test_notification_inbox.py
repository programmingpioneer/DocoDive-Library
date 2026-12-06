"""Exercise the actual inbox controller with offline DOM/network boundaries."""
import json
import hmac
import secrets
import sqlite3
import shutil
import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace

from flask import Flask, abort, flash, jsonify, redirect, request, session, url_for
from notification_text import notification_destination, notification_rows
from test_optional_review_backend import Cursor
from test_security_regressions import load_function

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which('node') or str(Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
CHECKS = r"""
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
assert.ok(fs.existsSync(process.argv[1]), 'Inbox controller is not implemented');
const source=fs.readFileSync(process.argv[1],'utf8');
function browser({ok=true,redirected=false,network=false,confirm=true,paged=false}={}) {
  class Element {
    constructor(dataset={}) {this.dataset=dataset;this.hidden=false;this.disabled=false;this.textContent='';this.attrs={};this.events={};this.connected=true;this.classes=new Set();this.classList={contains:c=>this.classes.has(c),remove:c=>this.classes.delete(c)};}
    setAttribute(k,v){this.attrs[k]=v;} addEventListener(k,fn){this.events[k]=fn;}
    querySelector(s){return this.children?.[s]||null;} remove(){this.connected=false;}
    closest(s){if(s==='[data-notification-action]')return this.dataset.notificationAction?this:null;if(s==='[data-notification-filter]')return this.dataset.notificationFilter?this:null;if(s==='[data-notification-row]')return this.row||null;return null;}
  }
  const root=new Element(), status=new Element(), empty=new Element(), unread=new Element(), total=new Element(), all=new Element({notificationAction:'read-all'});
  if(paged)Object.assign(root.dataset,{inboxPage:'2',inboxStartTotal:'25',inboxStartUnread:'9',inboxFilter:'all'});
  const rows=['library','community'].map((category,i)=>{const r=new Element({notificationRow:'',id:String(i+1),category});r.classes.add('is-unread');r.children={'[data-read-button]':new Element(), '[data-unread-label]':new Element()};return r;});
  const filters=['all','unread','library','community'].map(f=>new Element({notificationFilter:f}));
  const nodes={'[data-inbox-status]':status,'[data-inbox-empty]':empty,'[data-inbox-unread]':unread,'[data-inbox-total]':total,'[data-notification-action="read-all"]':all};
  root.querySelector=s=>nodes[s]||null;
  root.querySelectorAll=s=>s==='[data-notification-row]'?rows.filter(r=>r.connected):s==='[data-notification-filter]'?filters:[];
  const calls=[];let refreshes=0;
  const externalEvents={};const document={readyState:'complete',addEventListener:(k,fn)=>externalEvents[k]=fn,querySelector:s=>s==='[data-notification-inbox]'?root:s==='meta[name="csrf-token"]'?{content:'test-csrf'}:null};
  const window={toast:{confirm:async()=>confirm},updateNotifications:()=>{refreshes++;}};
  vm.runInNewContext(source,{document,window,fetch:async(url,options)=>{calls.push({url,options});if(network)throw Error('offline');return {ok,redirected,json:async()=>({success:true})};},console});
  async function click(action,index=0) {const b=action==='read-all'?all:new Element({notificationAction:action});if(action!=='read-all')b.row=rows[index];await root.events.click({target:b,preventDefault(){}});}
  async function filter(value){await root.events.click({target:filters.find(f=>f.dataset.notificationFilter===value),preventDefault(){}});}
  return {rows,calls,status,unread,total,empty,all,filters,click,filter,externalReadAll:()=>{assert.equal(typeof externalEvents['docodive:notifications-read-all'],'function');externalEvents['docodive:notifications-read-all']();},get refreshes(){return refreshes;}};
}
(async()=>{
let count=0;async function test(name,fn){await fn();count++;console.log('PASS '+name);}
await test('failed bulk request preserves unread rows and count',async()=>{const b=browser({ok:false});await b.click('read-all');assert.ok(b.rows.every(r=>r.classList.contains('is-unread')));assert.equal(b.unread.textContent,'2');assert.match(b.status.textContent,/try again/i);assert.equal(b.all.disabled,false);});
await test('redirect to login is not treated as success',async()=>{const b=browser({redirected:true});await b.click('read');assert.ok(b.rows[0].classList.contains('is-unread'));});
await test('network failure keeps the row and restores controls',async()=>{const b=browser({network:true});await b.click('delete');assert.equal(b.rows[0].connected,true);assert.match(b.status.textContent,/try again/i);});
await test('successful individual read includes CSRF and updates count',async()=>{const b=browser();await b.click('read');assert.equal(b.rows[0].classList.contains('is-unread'),false);assert.equal(b.unread.textContent,'1');assert.equal(b.calls[0].options.headers['X-CSRF-Token'],'test-csrf');assert.equal(b.refreshes,1);});
await test('bulk read uses the ownership-protected bulk endpoint',async()=>{const b=browser();await b.click('read-all');assert.equal(b.calls.length,1);assert.equal(b.calls[0].url,'/api/notifications/read-all');assert.equal(b.unread.textContent,'0');assert.equal(b.all.disabled,true);});
await test('cancelled deletion makes no request',async()=>{const b=browser({confirm:false});await b.click('delete');assert.equal(b.calls.length,0);assert.equal(b.rows[0].connected,true);});
await test('successful deletion removes only its row',async()=>{const b=browser();await b.click('delete');assert.equal(b.rows[0].connected,false);assert.equal(b.rows[1].connected,true);assert.equal(b.total.textContent,'1');});
await test('filters do not send requests and empty unread filter is clear',async()=>{const b=browser();await b.filter('library');assert.equal(b.rows[0].hidden,false);assert.equal(b.rows[1].hidden,true);assert.equal(b.calls.length,0);await b.click('read-all');await b.filter('unread');assert.ok(b.rows.every(r=>r.hidden));assert.equal(b.empty.hidden,false);assert.equal(b.filters[1].attrs['aria-pressed'],'true');});
console.log(count+' inbox behavior checks passed');
await test('confirmed bell bulk-read synchronizes the visible inbox without another POST',async()=>{const b=browser();await b.filter('unread');b.externalReadAll();assert.equal(b.unread.textContent,'0');assert.equal(b.all.disabled,true);assert.equal(b.empty.hidden,false);assert.equal(b.rows.every(r=>r.hidden),true);assert.equal(b.calls.length,0);});
await test('paged inbox preserves total counts and applies only confirmed mutations',async()=>{const b=browser({paged:true});assert.equal(b.total.textContent,'25');assert.equal(b.unread.textContent,'9');await b.click('delete');assert.equal(b.total.textContent,'24');assert.equal(b.unread.textContent,'8');await b.click('read-all');assert.equal(b.unread.textContent,'0');});
})().catch(error=>{console.error(error);process.exitCode=1;});
"""


class InboxTests(unittest.TestCase):
    def test_offline_inbox_behaviors(self):
        result = subprocess.run([NODE, '-e', CHECKS, str(ROOT / 'static/js/notifications.js')],
                                cwd=ROOT, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_notification_detail_requires_the_owner_and_preserves_read_state(self):
        import sqlite3
        from test_optional_review_backend import Cursor

        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY="notification-detail-fixture")
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE notifications (id INTEGER, user_id INTEGER, message TEXT,
                link TEXT, created_at TEXT, type TEXT, metadata TEXT, is_read INTEGER);
            INSERT INTO notifications VALUES (3, 8, '<strong>Book title</strong> approved', '/books',
                NULL, 'approval', NULL, 0);
        """)
        scope = dict(session=session, redirect=redirect, url_for=url_for, abort=abort, json=json,
                     render_template=lambda template, **values: jsonify(values),
                     mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: Cursor(db))))
        app.add_url_rule('/user/login', 'user_login', lambda: 'Login')
        app.add_url_rule('/user/notifications/<int:notification_id>', 'user_notification_detail',
                         load_function('user_notification_detail', scope))
        client = app.test_client()
        path = '/user/notifications/3'
        self.assertEqual(client.get(path).status_code, 302)
        with client.session_transaction() as state:
            state['user_id'] = 9
        self.assertEqual(client.get(path).status_code, 404)
        with client.session_transaction() as state:
            state['user_id'] = 8
        result = client.get(path).get_json()
        self.assertEqual(result['message'], 'Book title approved')
        self.assertEqual(db.execute('SELECT is_read FROM notifications').fetchone()[0], 0)

    def test_inbox_filters_paginate_the_active_account_and_keep_global_counts(self):
        import sqlite3
        from test_optional_review_backend import Cursor

        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY="notification-pages-fixture")
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("""CREATE TABLE notifications (id INTEGER, user_id INTEGER, message TEXT,
                   link TEXT, is_read INTEGER, created_at TEXT, type TEXT, metadata TEXT)""")
        db.executemany("INSERT INTO notifications VALUES (?, 8, 'A book update', '/books', ?, '2026-01-01', ?, NULL)",
                       [(i, i % 2, 'approval' if i < 23 else 'reply') for i in range(1, 26)])
        db.execute("INSERT INTO notifications VALUES (99, 9, 'Another reader private message', '/books', 0, '2026-01-01', 'reply', NULL)")
        scope = dict(session=session, request=request, redirect=redirect, url_for=url_for, json=json,
                     render_template=lambda template, **values: jsonify(values),
                     mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: Cursor(db))))
        app.add_url_rule('/user/login', 'user_login', lambda: 'Login')
        app.add_url_rule('/user/notifications', 'user_notifications', load_function('user_notifications', scope))
        client = app.test_client()
        with client.session_transaction() as state:
            state['user_id'] = 8
        first = client.get('/user/notifications?filter=library').get_json()
        self.assertEqual((first['inbox_total'], first['inbox_unread']), (25, 12))
        self.assertEqual(len(first['notifications']), 20)
        self.assertTrue(first['inbox_has_next'])
        second = client.get('/user/notifications?filter=library&page=2').get_json()
        self.assertEqual([row['id'] for row in second['notifications']], [2, 1])
        self.assertFalse(second['inbox_has_next'])
        community = client.get('/user/notifications?filter=community&page=500').get_json()
        self.assertEqual([row['id'] for row in community['notifications']], [25, 24, 23])
        self.assertEqual(community['inbox_page'], 1)
        db.execute("INSERT INTO notifications VALUES (26, 8, 'Account alert', '/contact', 0, '2026-01-02', NULL, NULL)")
        system = client.get('/user/notifications?filter=system').get_json()
        self.assertEqual([row['id'] for row in system['notifications']], [26])
        self.assertEqual(system['inbox_counts'], dict(all=26, unread=13, library=22, community=3, system=1))

    def test_destinations_require_safe_local_pages_and_published_books(self):
        for link in ('//example.test', '/%2fexample.test', '/%5c/elsewhere', '/book/../4', '/logout',
                     '/books%0d', '/books%3ffake', '/user/uploads'):
            self.assertEqual(notification_destination(link), (None, None))
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE documents (id INTEGER, title TEXT, image_url TEXT, approved INTEGER, status TEXT);
            INSERT INTO documents VALUES (1,'Visible book',NULL,1,'approved'), (2,'Private book',NULL,1,'pending');
        """)
        cursor = Cursor(db)
        notices = notification_rows(cursor, [
            (i, 'Review decision', f'/book/fixture/{i}#discussion', 0, '2026-01-01 09:00:00', 'approval', '[1]')
            for i in range(1, 4)
        ])
        self.assertEqual(notices[0]['link'], '/book/fixture/1#discussion')
        self.assertEqual(notices[0]['book_title'], 'Visible book')
        self.assertEqual(notices[0]['created_at'], '2026-01-01T09:00:00+00:00')
        self.assertTrue(all(item['link'] is None and item['link_unavailable'] for item in notices[1:]))

    def test_preview_and_committed_actions_share_owner_scoped_unread_count(self):
        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY='isolated-notification-api')
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE notifications (id INTEGER, user_id INTEGER, message TEXT, link TEXT, is_read INTEGER, created_at TEXT, type TEXT, metadata TEXT)')
        db.executemany("INSERT INTO notifications VALUES (?, ?, 'Update', '/books', 0, '2026-01-01', 'approval', '{\"private\":1}')",
                       [(idx, 8) for idx in range(1, 9)] + [(20, 9)])
        scope = dict(app=app, session=session, request=request, redirect=redirect, abort=abort, jsonify=jsonify,
                     hmac=hmac, secrets=secrets, is_official_user=lambda _: False,
                     mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: Cursor(db), commit=db.commit, rollback=db.rollback)))
        db.commit()
        scope['_apply_notification_action'] = load_function('_apply_notification_action', scope)
        app.before_request(load_function('csrf_protect', scope))
        app.after_request(load_function('private_notification_pages', scope))
        for path, name, method in [
            ('/api/notifications', 'get_notifications', 'GET'),
            ('/api/notifications/<int:notif_id>/read', 'mark_notification_read', 'POST'),
            ('/api/notifications/<int:notif_id>/delete', 'delete_notification', 'POST'),
            ('/api/notifications/read-all', 'mark_all_notifications_read', 'POST'),
        ]:
            app.add_url_rule(path, name, load_function(name, scope), methods=[method])
        client = app.test_client()
        preview_url = '/api/notifications?view=preview'
        self.assertEqual(client.get(preview_url).status_code, 401)
        with client.session_transaction() as state:
            state.update(user_id=8, _csrf_token='fixture-token')
        response = client.get(preview_url)
        self.assertEqual(response.headers['Cache-Control'], 'private, no-store')
        payload = response.get_json()
        self.assertEqual((payload['unread'], [item['id'] for item in payload['items']]), (8, [8, 7, 6, 5, 4, 3]))
        self.assertTrue(all('metadata' not in item and 'link' not in item for item in payload['items']))
        self.assertEqual(client.post('/api/notifications/1/read').status_code, 403)
        token = {'X-CSRF-Token': 'fixture-token'}
        for action in ('read', 'delete'):
            self.assertEqual(client.post(f'/api/notifications/20/{action}', headers=token).status_code, 404)
        for _ in range(2):
            self.assertEqual(client.post('/api/notifications/1/read', headers=token).get_json()['unread'], 7)
        self.assertEqual(client.post('/api/notifications/2/delete', headers=token).get_json()['unread'], 6)
        for _ in range(2):
            self.assertEqual(client.post('/api/notifications/read-all', headers=token).get_json()['unread'], 0)
        self.assertEqual(client.get(preview_url).get_json()['unread'], 0)
        self.assertEqual(db.execute('SELECT is_read FROM notifications WHERE id=20').fetchone()[0], 0)

    def test_saved_preferences_require_consent_and_validate_submissions(self):
        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY='isolated-notification-preferences')
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE categories (level TEXT);
            INSERT INTO categories VALUES ('Python'), ('Science');
            CREATE TABLE user_preferences (user_id INTEGER PRIMARY KEY, notify_new_books TEXT,
                favorite_categories TEXT, email_frequency TEXT);
            INSERT INTO user_preferences VALUES (8,'0','["Python"]','weekly'), (9,'1','[]','daily');
        """)

        class PreferenceCursor(Cursor):
            def execute(self, sql, args=()):
                sql = sql.replace('ON DUPLICATE KEY UPDATE', 'ON CONFLICT(user_id) DO UPDATE SET')
                for column in ('notify_new_books', 'favorite_categories', 'email_frequency'):
                    sql = sql.replace(f'VALUES({column})', f'excluded.{column}')
                super().execute(sql, args)

        connection = SimpleNamespace(cursor=lambda: PreferenceCursor(db), commit=db.commit, rollback=db.rollback)
        scope = dict(app=app, session=session, request=request, redirect=redirect, url_for=url_for, flash=flash,
                     abort=abort, hmac=hmac, secrets=secrets, json=json, mysql=SimpleNamespace(connection=connection),
                     render_template=lambda template, **values: jsonify(values))
        app.before_request(load_function('csrf_protect', scope))
        app.add_url_rule('/user/login', 'user_login', lambda: 'Login')
        app.add_url_rule('/user/preferences', 'user_preferences', load_function('user_preferences', scope), methods=['GET', 'POST'])
        client = app.test_client()
        path = '/user/preferences'
        self.assertEqual(client.get(path).status_code, 302)
        with client.session_transaction() as owner:
            owner.update(user_id=10, _csrf_token='fixture-token')
        self.assertFalse(client.get(path).get_json()['pref']['notify_new_books'])
        with client.session_transaction() as owner:
            owner['user_id'] = 8
        self.assertFalse(client.get(path).get_json()['pref']['notify_new_books'])
        self.assertEqual(client.post(path, data={'email_frequency': 'daily'}).status_code, 403)
        for payload in ({'email_frequency': 'instantly'}, {'email_frequency': 'daily', 'favorite_categories': ['Unknown']}):
            self.assertEqual(client.post(path, data={**payload, '_csrf_token': 'fixture-token'}).status_code, 400)
        self.assertEqual(client.get(path).get_json()['pref']['email_frequency'], 'weekly')
        data = dict(_csrf_token='fixture-token', notify_new_books='on', email_frequency='off', favorite_categories=['Science', 'Science'])
        self.assertEqual(client.post(path, data=data).status_code, 302)
        self.assertEqual(client.get(path).get_json()['pref'], dict(notify_new_books=True, email_frequency='off', favorite_categories=['Science']))

        def failed_commit():
            raise RuntimeError('Disposable commit failure')

        connection.commit = failed_commit
        with self.assertRaisesRegex(RuntimeError, 'Disposable commit failure'):
            client.post(path, data={**data, 'email_frequency': 'daily'})
        self.assertEqual(client.get(path).get_json()['pref']['email_frequency'], 'off')
        self.assertEqual(db.execute('SELECT email_frequency FROM user_preferences WHERE user_id=9').fetchone()[0], 'daily')
