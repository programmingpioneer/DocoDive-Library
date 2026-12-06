"""Exercise badge decoration with real Flask request globals and actual menu markup."""
import unittest
from unittest.mock import Mock
from flask import g, render_template_string
import test_team_routes as fixtures


class WorkspaceBadgeTests(unittest.TestCase):
    fixture_studio_identity = fixtures.TeamRouteTests.fixture_studio_identity

    def setUp(self):
        fixtures.TeamRouteTests.setUp(self)
        self.app.config['TESTING']=True
        self.addCleanup(self.store.db.close)
        self.flags=Mock(return_value={'owner':False,'studio':True,'support':False,'badge':'admin'})
        self.service.role_flags=self.flags
        with self.client.session_transaction() as state:
            state.update(user_id=2,user_name='member')

    def menu(self, connected=True, unavailable=False, official=False):
        if connected:
            g.db_conn=object()
        if unavailable:
            g.db_unavailable=True
        return render_template_string(
            "{% include 'user/_account_menu.html' %}"
            "<output>{{ workspace_badges(2)|tojson }}</output>"
            "<output>{{ workspace_badges(2)|tojson }}</output>",
            current_user_is_official=official)

    def test_badges_render_with_real_flask_globals_and_cache_within_request_only(self):
        self.app.add_url_rule('/badge-menu',view_func=self.menu)
        first=self.client.get('/badge-menu')
        self.assertEqual(first.status_code,200)
        self.assertEqual(first.data.count(b'staff-tick-admin'),2)
        self.assertIn(b'Verified DocoDive Administrator',first.data)
        self.flags.assert_called_once_with(2)
        self.flags.return_value={'owner':False,'studio':False,'support':True,'badge':'support'}
        second=self.client.get('/badge-menu')
        self.assertEqual(second.status_code,200)
        self.assertNotIn(b'staff-tick-admin',second.data)
        self.assertNotIn(b'workspace-role-support',second.data)
        self.assertEqual(second.data.count(b'staff-tick-support'),2)
        self.assertEqual(self.flags.call_count,2)

    def test_failed_optional_role_lookup_renders_menu_and_caches_empty_result(self):
        self.flags.side_effect=OSError('fixture lookup unavailable')
        self.app.add_url_rule('/badge-menu',view_func=self.menu)
        response=self.client.get('/badge-menu')
        self.assertEqual(response.status_code,200)
        self.assertIn(b'<output>{}</output>',response.data)
        self.assertNotIn(b'staff-tick-admin',response.data)
        self.flags.assert_called_once_with(2)

    def test_static_or_failed_database_context_never_starts_badge_lookup(self):
        self.app.add_url_rule('/no-db-menu','no_db_menu',view_func=lambda:self.menu(connected=False))
        self.app.add_url_rule('/failed-db-menu','failed_db_menu',view_func=lambda:self.menu(unavailable=True))
        for path in ('/no-db-menu','/failed-db-menu'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code,200)
        self.flags.assert_not_called()

    def test_official_menu_restores_profile_without_workspace_links_or_stats(self):
        self.flags.return_value={'owner':True,'studio':True,'support':True,'badge':'admin'}
        self.app.add_url_rule('/official-menu', view_func=lambda: self.menu(official=True))
        html = self.client.get('/official-menu').get_data(as_text=True)
        for link in ('My Profile','Edit profile','Account settings','/community/dashboard/'):
            self.assertIn(link, html)
        for old in ('Official dashboard','Community Support team','Admin Studio','Support team','My Library Stats','Download History'):
            self.assertNotIn(old, html)

    def test_batch_badges_follow_verification_grants_revocation_and_owner_transfer(self):
        lookup = Mock(wraps=self.store.query)
        self.store.query = lookup
        settings = {'official_user_id':'1','studio_admin_ids':'[]'}
        self.service.get_setting = settings.get
        self.store.db.execute("INSERT INTO team_grants(user_id,role,active,granted_by) VALUES(2,'support',1,1)")
        self.store.db.commit()
        badges = self.service.role_flags_for_users((1,2,3,3,None,'forged'))
        self.assertEqual({uid: role['badge'] for uid, role in badges.items()}, {'1':'admin','2':'support','3':None})
        lookup.assert_called_once()
        settings['studio_admin_ids'] = '[2]'
        self.assertEqual(self.service.role_flags_for_users([2])['2']['badge'], 'admin')
        self.service.revoke(1,2,'studio')
        self.assertEqual(self.service.role_flags_for_users([2])['2']['badge'], 'support')
        self.service.revoke(1,2,'support')
        self.assertIsNone(self.service.role_flags_for_users([2])['2']['badge'])
        settings['official_user_id'] = '3'
        badges = self.service.role_flags_for_users((1,2,3))
        self.assertIsNone(badges['1']['badge'])
        self.assertEqual(badges['3']['badge'], 'admin')
        self.store.db.execute('UPDATE users SET verified=0 WHERE id=3')
        self.assertNotIn('3',self.service.role_flags_for_users([3]))

    def test_reader_session_fields_cannot_forge_a_staff_badge(self):
        self.service.role_flags = type(self.service).role_flags.__get__(self.service)
        with self.client.session_transaction() as state:
            state.update(staff_badge='admin', role='studio', is_verified=True)
        self.app.add_url_rule('/badge-menu',view_func=self.menu)
        response = self.client.get('/badge-menu')
        self.assertNotIn(b'staff-tick-admin', response.data)
        self.assertNotIn(b'staff-tick-support', response.data)

    def test_workspace_avatar_is_optional_when_an_account_has_no_image(self):
        def avatar():
            g.db_conn = object()
            return render_template_string('{{ workspace_navigation_avatar(2) or "initials" }}')

        self.app.add_url_rule('/workspace-avatar', view_func=avatar)
        self.assertEqual(self.client.get('/workspace-avatar').data, b'initials')
        self.store.db.execute('UPDATE users SET avatar_url=%s WHERE id=2'.replace('%s', '?'), ('/images/avatar.jpg',))
        self.assertEqual(self.client.get('/workspace-avatar').data, b'/images/avatar.jpg')


if __name__=='__main__':unittest.main()
