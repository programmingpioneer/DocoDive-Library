"""Exercise A12 through real Flask routes with disposable SQL and simulated storage."""

import io
import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import Mock, patch

from bs4 import BeautifulSoup
from mysql.connector.errors import OperationalError
from PIL import Image

import test_admin_studio
import test_community_views
from test_team_workspace import Cursor, Store
from team_workspace import TeamWorkspace


class OfficialProfileTests(unittest.TestCase):
    overview = "/admin-studio/official-profile"
    editor = overview + "/edit"

    def setUp(self):
        self.case = test_admin_studio.StudioTests()
        self.case.setUp()
        self.client = self.case.client
        self.db = Store()
        self.addCleanup(self.db.db.close)
        self.db.db.executescript("""
            ALTER TABLE users ADD COLUMN avatar_url TEXT;
            ALTER TABLE users ADD COLUMN first_name TEXT;
            ALTER TABLE users ADD COLUMN last_name TEXT;
            ALTER TABLE users ADD COLUMN bio TEXT;
            ALTER TABLE users ADD COLUMN created_at TEXT;
            ALTER TABLE book_comments ADD COLUMN created_at TEXT;
            CREATE TABLE site_settings(`key` TEXT PRIMARY KEY,`value` TEXT);
            INSERT INTO site_settings VALUES('official_user_id','1'),('studio_admin_ids','[3]');
            UPDATE users SET first_name='DocoDive',last_name='Official',bio='Original bio',
              avatar_url='/old-avatar.jpg',created_at='2026-01-01' WHERE id=1;
            CREATE TABLE documents(id INT,uploaded_by INT,created_at TEXT);
            CREATE TABLE user_points(user_id INT,points INT);
            INSERT INTO user_points VALUES(1,44),(2,5);
            INSERT INTO team_reply_audit(actor_id,public_user_id,target_kind,target_id,reply_id,request_key,created_at)
              VALUES(2,1,'comment',12,48,'historical',CURRENT_TIMESTAMP);
        """)
        now = datetime.now().replace(microsecond=0)
        self.db.db.execute("INSERT INTO team_grants VALUES(2,'support',1,1,?)", (now,))
        self.db.db.commit()
        self.case.db.connection = SimpleNamespace(cursor=lambda: Cursor(self.db.db.cursor()))

        def setting(key, default=None):
            row = self.db.query("SELECT `value` FROM site_settings WHERE `key`=%s", (key,), one=True)
            return row[0] if row else default

        self.workspace = TeamWorkspace(self.db, "local-test-only", setting, clock=lambda: now)
        self.case.app.extensions["team_workspace"] = self.workspace
        self.case.app.extensions["studio_auth"].valid_session = lambda token, uid: token == f"test-session-{uid}"
        self.case.svc["get_site_setting"] = setting
        self.case.svc["compress_image"] = self.compress_test_image
        self.case.svc["generate_r2_key"] = Mock(return_value="docodive/avatars/disposable.jpg")
        self.upload = self.case.svc["upload_to_r2"] = Mock(return_value="/new-avatar.jpg")
        self.cleanup_avatar = self.case.svc["delete_from_r2"] = Mock()
        self.sign_in()

    @staticmethod
    def compress_test_image(data, max_size, quality):
        with Image.open(io.BytesIO(data)) as image:
            image.thumbnail(max_size)
            result = io.BytesIO()
            image.convert("RGB").save(result, format="JPEG", quality=quality)
        return result.getvalue()

    def sign_in(self, actor=1):
        with self.client.session_transaction() as state:
            state.clear()
            state.update(studio_user_id=actor, studio_token=f"test-session-{actor}", _csrf_token="fixture-csrf")

    def fetch_revision(self):
        response = self.client.get(self.editor)
        self.assertEqual(response.status_code, 200)
        return BeautifulSoup(response.data, "html.parser").select_one('[name="revision"]')["value"]

    def data(self, revision=None, **extra):
        return dict(_csrf_token="fixture-csrf", revision=revision or self.fetch_revision(),
                    display_name="DocoDive Team", bio="A public bio", **extra)

    def avatar(self):
        image = io.BytesIO()
        Image.new("RGB", (240, 180), "blue").save(image, "PNG")
        image.seek(0)
        return image, "local.png"

    def profile_fields(self):
        return self.db.query("SELECT first_name,last_name,bio,avatar_url FROM users WHERE id=1", one=True)

    def events(self):
        return self.db.query("SELECT event,actor_id,subject_id FROM team_events WHERE event='official_profile_updated'")

    def test_overview_and_context_use_current_representative(self):
        response = self.client.get(self.overview)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Cache-Control"], "private, no-store")
        self.assertIn(b"Original bio", response.data)
        self.assertIn(b"/old-avatar.jpg", response.data)
        self.assertIn(b"/user/profile/owner", response.data)
        self.assertNotIn(b"owner@example.test", response.data)
        self.assertEqual(self.client.get("/admin-studio/api/user-stats?user_id=1").get_json()["points"], 44)
        self.assertEqual(self.client.get("/admin-studio/api/user-stats?user_id=2").status_code, 404)

    def test_reader_support_and_revoked_session_are_denied(self):
        for actor in (None, 2):
            self.sign_in(actor)
            for url in (self.overview, self.editor, "/admin-studio/api/user-stats?user_id=1"):
                self.assertEqual(self.client.get(url).status_code, 302)
                self.assertEqual(self.client.post(self.editor, data={"_csrf_token": "fixture-csrf"}).status_code, 302)
        self.sign_in(3)
        for url in (self.overview, self.editor, "/admin-studio/api/user-stats?user_id=1"):
            self.assertEqual(self.client.get(url).status_code, 403)
        self.sign_in()
        self.fetch_revision()
        self.workspace.end_session(1, "test-session-1")
        self.assertEqual(self.client.get(self.editor).status_code, 302)
        self.assertEqual(self.client.post(self.editor, data={"_csrf_token": "fixture-csrf"}).status_code, 302)
        self.assertFalse(self.events())

    def test_csrf_and_validation_preserve_other_fields(self):
        data = self.data()
        self.assertEqual(self.client.post(self.editor, data={k: v for k, v in data.items() if k != "_csrf_token"}).status_code, 403)
        invalid = self.client.post(self.editor, data=data | {"bio": "a" * 501})
        self.assertEqual(invalid.status_code, 400)
        self.assertIn(b"DocoDive Team", invalid.data)
        self.assertIn(b"Go to field", invalid.data)
        empty = self.client.post(self.editor, data=data | {"display_name": ""})
        self.assertEqual(empty.status_code, 400)
        self.assertIn(b"A public bio", empty.data)
        self.assertEqual(self.profile_fields()[2], "Original bio")
        self.assertFalse(self.events())

    def test_invalid_or_mismatched_images_do_not_reach_storage(self):
        data = self.data()
        for image in ((io.BytesIO(b"<svg/>"), "bad.svg"), (io.BytesIO(b"GIF8"), "bad.gif"),
                      (self.avatar()[0], "mislabelled.jpg"), (io.BytesIO(b"x" * (10 * 1024 * 1024 + 1)), "too-big.png")):
            response = self.client.post(self.editor, data=data | {"avatar": image})
            self.assertEqual(response.status_code, 400)
            self.assertIn(b"A public bio", response.data)
        self.upload.assert_not_called()
        self.assertFalse(self.events())

    def test_save_public_profile_and_avatar_without_changes_to_attribution(self):
        revision = self.fetch_revision()
        historical = self.db.query("SELECT actor_id,public_user_id FROM team_reply_audit")
        sent = self.data(revision, avatar=self.avatar(), username="attempted-change", role="support", verified="0")
        response = self.client.post(self.editor, data=sent)
        self.assertEqual(response.status_code, 303)
        self.assertEqual(self.profile_fields(), ("DocoDive", "Team", "A public bio", "/new-avatar.jpg"))
        self.assertEqual(self.events(), [("official_profile_updated", 1, 1)])
        self.assertEqual(self.db.query("SELECT actor_id,public_user_id FROM team_reply_audit"), historical)
        self.assertEqual(self.db.query("SELECT username,email,password,verified FROM users WHERE id=1", one=True),
                         ("owner", "owner@example.test", "hash", 1))
        self.assertEqual(self.db.query("SELECT `value` FROM site_settings WHERE `key`='official_user_id'", one=True), ("1",))
        overview = self.client.get(self.overview)
        self.assertIn(b"A public bio", overview.data)
        self.assertIn(b"Official profile updated.", overview.data)
        self.upload.assert_called_once()
        self.assertEqual(self.upload.call_args.kwargs["content_type"], "image/jpeg")
        self.assertTrue(self.upload.call_args.args[0].startswith(b"\xff\xd8"))
        self.cleanup_avatar.assert_not_called()

    def test_stale_and_duplicate_forms_cannot_overwrite_update(self):
        data = self.data()
        self.assertEqual(self.client.post(self.editor, data=data).status_code, 303)
        self.assertEqual(self.client.post(self.editor, data=data).status_code, 409)
        competing = self.client.post(self.editor, data=data | {"bio": "Competing bio", "avatar": self.avatar()})
        self.assertEqual(competing.status_code, 409)
        self.assertIn(b"Competing bio", competing.data)
        self.assertEqual(self.profile_fields()[2], "A public bio")
        self.assertEqual(self.events(), [("official_profile_updated", 1, 1)])
        self.upload.assert_not_called()

    def test_lost_save_rolls_back_audit_and_cleans_only_fresh_avatar(self):
        data = self.data()
        event = self.workspace._event
        def fail_audit(cur, action, actor, subject=None):
            if action == "official_profile_updated":
                raise OperationalError(errno=1205)
            event(cur, action, actor, subject)
        with patch.object(self.workspace, "_event", side_effect=fail_audit):
            response = self.client.post(self.editor, data=data | {"avatar": self.avatar()})
        self.assertEqual(response.status_code, 503)
        self.assertIn(b"A public bio", response.data)
        self.assertEqual(self.profile_fields(), ("DocoDive", "Official", "Original bio", "/old-avatar.jpg"))
        self.assertFalse(self.events())
        self.cleanup_avatar.assert_called_once_with("docodive/avatars/disposable.jpg")
        self.assertEqual(self.client.post(self.editor, data=data).status_code, 303)

    def test_upload_failure_preserves_profile_and_draft(self):
        self.upload.side_effect = OSError("fixture storage not available")
        response = self.client.post(self.editor, data=self.data(avatar=self.avatar()))
        self.assertEqual(response.status_code, 503)
        self.assertIn(b"The new image could not be saved", response.data)
        self.assertIn(b"A public bio", response.data)
        self.assertEqual(self.profile_fields()[3], "/old-avatar.jpg")
        self.assertFalse(self.events())

    def test_public_profile_uses_same_fields_with_escaped_bio(self):
        data = self.data() | {"bio": "<script>not executable</script>"}
        self.assertEqual(self.client.post(self.editor, data=data).status_code, 303)
        first, last, bio, avatar = self.profile_fields()
        public = test_community_views.CommunityViewTests()
        public.setUp()
        html = public.render("user_profile", owner=False, is_official=True,
                             user=(1, "owner", "private@example.test", 1, datetime(2026, 1, 1),
                                   avatar, bio, {}, first, last, None))
        self.assertIn("DocoDive Team", html)
        self.assertIn("&lt;script&gt;not executable&lt;/script&gt;", html)
        self.assertIn("/old-avatar.jpg", html)
        self.assertNotIn("private@example.test", html)
