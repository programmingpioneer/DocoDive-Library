from datetime import datetime, timedelta, timezone
import json
import shlex
import unittest
from unittest.mock import MagicMock, patch

from scripts import release_pipeline as pipeline


class ReleaseWorkflowTests(unittest.TestCase):
    revision = "1" * 40

    def settings(self):
        previous = "2" * 40
        verified = {"verified": True, "evidence": "verified evidence"}
        proof = {
            "actor": "owner", "target": "staging", "revision": self.revision,
            "prior_live_revision": previous, "plan": [],
            "expires": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            "service": pipeline.STAGING_SERVICE, "recovery": verified, "compatibility": verified,
            "write_controls": verified, "runtime_binding": verified, "network": verified,
        }
        return {
            "GITHUB_REPOSITORY": pipeline.REPO, "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REF": "refs/heads/develop", "GITHUB_SHA": self.revision,
            "GITHUB_ACTOR": "owner", "GITHUB_TRIGGERING_ACTOR": "owner",
            "RELEASE_AUTHORIZATION": json.dumps(proof), "RELEASE_ENABLED": "true",
            "RENDER_SERVICE_ID": pipeline.STAGING_SERVICE, "GH_TOKEN": "fake", "RENDER_API_TOKEN": "fake",
            "RENDER_DEPLOY_HOOK_URL": f"https://api.render.com/deploy/{pipeline.STAGING_SERVICE}?key=fixture",
        }

    def test_dispatch_is_pinned_to_exact_revision_and_environment(self):
        env = self.settings()
        pipeline.git_context(env, "staging", self.revision)
        for update in ({"GITHUB_REF": "refs/heads/main"}, {"GITHUB_EVENT_NAME": "pull_request"},
                       {"GITHUB_SHA": "3" * 40}, {"GITHUB_REPOSITORY": "fork/DocoDive-Library"}):
            with self.subTest(update=update), self.assertRaises(pipeline.ReleaseError):
                pipeline.git_context(env | update, "staging", self.revision)

    def test_approval_expires_and_requires_owner_and_recovery(self):
        env = self.settings()
        pipeline.authorization(env, "staging", self.revision)
        for change in ({"GITHUB_ACTOR": "another-user"}, {"RELEASE_ENABLED": "false"},
                       {"GITHUB_TRIGGERING_ACTOR": "another-user"}):
            with self.subTest(change=change), self.assertRaises(pipeline.ReleaseError):
                pipeline.authorization(env | change, "staging", self.revision)
        proof = json.loads(env["RELEASE_AUTHORIZATION"])
        for update in ({"recovery": {"verified": False, "evidence": "pending"}},
                       {"expires": "2020-01-01T00:00:00Z"}, {"target": "production"},
                       {"service": "srv-wrong"}):
            with self.subTest(update=update), self.assertRaises(pipeline.ReleaseError):
                pipeline.authorization(
                    env | {"RELEASE_AUTHORIZATION": json.dumps(proof | update)}, "staging", self.revision,
                )

    def test_render_auto_deploy_blocks_before_database_access(self):
        payload = {"id": pipeline.STAGING_SERVICE, "repo": f"https://github.com/{pipeline.REPO}",
                   "branch": "develop", "autoDeployTrigger": "commit", "autoDeploy": "yes"}
        with patch.object(pipeline, "request", return_value=payload), \
             patch.object(pipeline, "verify_branch"), patch.object(pipeline, "connect") as connect:
            with self.assertRaises(pipeline.ReleaseError):
                pipeline.release(self.settings(), "staging", self.revision, "apply")
            connect.assert_not_called()

    def test_preflight_does_not_apply_or_deploy(self):
        with patch.object(pipeline, "verify_branch"), patch.object(pipeline, "render_settings"), \
             patch.object(pipeline, "deployed"), patch.object(pipeline, "connect", MagicMock()), \
             patch.object(pipeline, "verify_baseline"), patch.object(pipeline, "state", return_value={}), \
             patch.object(pipeline, "apply") as apply, patch.object(pipeline, "deploy") as deploy:
            pipeline.release(self.settings(), "staging", self.revision, "preflight")
            apply.assert_not_called()
            deploy.assert_not_called()

    def test_staging_proof_requires_exact_live_revision_and_successful_apply(self):
        env = self.settings()
        run = {"head_sha": self.revision, "head_branch": "develop", "event": "workflow_dispatch",
               "conclusion": "success", "display_title": f"apply staging {self.revision}"}
        with patch.object(pipeline, "render_settings"), \
             patch.object(pipeline, "deployed", return_value=self.revision) as live, \
             patch.object(pipeline, "request", return_value={"workflow_runs": [run]}):
            pipeline.verify_staging(env, self.revision)
            run["display_title"] = f"preflight staging {self.revision}"
            with self.assertRaises(pipeline.ReleaseError):
                pipeline.verify_staging(env, self.revision)
            live.return_value = "2" * 40
            with self.assertRaises(pipeline.ReleaseError):
                pipeline.verify_staging(env, self.revision)

    def test_render_is_pinned_to_commit_and_health_uses_head(self):
        expected = {"id": "dep-test", "status": "live", "commit": {"id": self.revision}}
        env = self.settings()
        with patch.object(pipeline, "request", side_effect=[{"deploy": expected}, expected, 200]) as request, \
             patch.object(pipeline, "deployed", return_value=self.revision), patch("builtins.print"):
            pipeline.deploy(env, pipeline.STAGING_SERVICE, "https://staging.onrender.com", self.revision)
        self.assertEqual(request.call_args_list[0].args,
                         (f"{env['RENDER_DEPLOY_HOOK_URL']}&ref={self.revision}",))
        self.assertEqual(request.call_args_list[-1].kwargs, {"head": True})

    def test_hook_for_other_service_stops_before_database_access(self):
        env = self.settings() | {"RENDER_DEPLOY_HOOK_URL": "https://api.render.com/deploy/srv-other?key=fixture"}
        with patch.object(pipeline, "connect") as connect, patch.object(pipeline, "request") as request:
            with self.assertRaises(pipeline.ReleaseError):
                pipeline.release(env, "staging", self.revision, "apply")
            connect.assert_not_called()
            request.assert_not_called()

    def test_staging_recovery_exception_is_pinned_and_cannot_apply_to_production(self):
        env = self.settings()
        proof = json.loads(env["RELEASE_AUTHORIZATION"])
        proof["recovery"] = {"policy": "owner-staging-only-five-migrations", "evidence": "hosted rehearsal"}
        env["RELEASE_AUTHORIZATION"] = json.dumps(proof)
        pipeline.authorization(env, "staging", self.revision)
        with patch.object(pipeline, "ORDER", ()), self.assertRaises(pipeline.ReleaseError):
            pipeline.authorization(env, "staging", self.revision)
        proof["target"] = "production"
        with self.assertRaises(pipeline.ReleaseError):
            pipeline.authorization(env | {"RELEASE_AUTHORIZATION": json.dumps(proof)}, "production", self.revision)

    def test_maintenance_command_only_starts_the_approved_revision(self):
        command = pipeline.staging_start_command(self.revision)
        self.assertIn(f'"${{RENDER_GIT_COMMIT:-}}" = "{self.revision}"', command)
        self.assertIn("exec gunicorn app:app", command)
        source = shlex.split(command.split("exec python -c ", 1)[1])[0]
        with patch("wsgiref.simple_server.make_server") as server, \
             patch.dict("os.environ", {"PORT": "10000"}):
            exec(compile(source, "staging-maintenance", "exec"), {})
            app = server.call_args.args[2]
        for method, path, status in (("HEAD", "/healthz", "200 OK"),
                                     ("GET", "/", "503 Service Unavailable"),
                                     ("POST", "/healthz", "503 Service Unavailable")):
            with self.subTest(method=method, path=path):
                respond = MagicMock()
                result = app({"REQUEST_METHOD": method, "PATH_INFO": path}, respond)
                self.assertEqual(respond.call_args.args[0], status)
                self.assertIn((pipeline.STAGING_FENCE_HEADER, self.revision), respond.call_args.args[1])
                self.assertEqual(result, [] if method == "HEAD" else [b"Staging maintenance\n"])

    def test_health_check_rejects_missing_or_wrong_fence_marker(self):
        with patch.object(pipeline, "build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.status = 200
            url = "https://staging.onrender.com"
            for headers in ({}, {pipeline.STAGING_FENCE_HEADER: "2" * 40}):
                response.headers = headers
                with self.assertRaises(pipeline.ReleaseError):
                    pipeline.verify_staging_fence(url, self.revision)
            response.headers = {pipeline.STAGING_FENCE_HEADER: self.revision}
            pipeline.verify_staging_fence(url, self.revision)

    def test_staging_marker_is_required_before_database_access(self):
        with patch.object(pipeline, "verify_branch"), \
             patch.object(pipeline, "render_settings", return_value="https://staging.onrender.com"), \
             patch.object(pipeline, "deployed", return_value="2" * 40), \
             patch.object(pipeline, "verify_staging_fence", side_effect=pipeline.ReleaseError), \
             patch.object(pipeline, "connect") as connect:
            with self.assertRaises(pipeline.ReleaseError):
                pipeline.release(self.settings(), "staging", self.revision, "apply")
            connect.assert_not_called()

    def test_already_live_candidate_can_be_rechecked_without_migration_writes(self):
        env = self.settings()
        proof = json.loads(env["RELEASE_AUTHORIZATION"])
        proof["prior_live_revision"] = self.revision
        env["RELEASE_AUTHORIZATION"] = json.dumps(proof)
        with patch.object(pipeline, "verify_branch"), \
             patch.object(pipeline, "render_settings", return_value="https://staging.onrender.com"), \
             patch.object(pipeline, "deployed", return_value=self.revision), \
             patch.object(pipeline, "connect", MagicMock()), patch.object(pipeline, "verify_baseline"), \
             patch.object(pipeline, "state", return_value={"review-likes": "applied"}) as state, \
             patch.object(pipeline, "apply") as apply, patch.object(pipeline, "deploy") as deploy, \
             patch.object(pipeline, "request", return_value=200), patch("builtins.print"):
            pipeline.release(env, "staging", self.revision, "apply")
            state.return_value = {"review-likes": "pending"}
            with self.assertRaises(pipeline.ReleaseError):
                pipeline.release(env, "staging", self.revision, "apply")
            apply.assert_not_called()
            deploy.assert_not_called()


if __name__ == "__main__":
    unittest.main()
