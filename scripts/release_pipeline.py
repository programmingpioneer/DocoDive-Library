"""Run an explicitly approved GitHub release with fixed Git and Render targets."""

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
import re
import sys
from pathlib import Path
import time
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import mysql.connector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database_schema import SchemaMismatch
from scripts.release_migrations import (
    ORDER, ReleaseError, Session, apply, check_plan, connect, packages, state, verify_baseline,
)
from scripts.run_all import print_state


REPO = "programmingpioneer/DocoDive-Library"
STAGING_SERVICE = "srv-da1dd4m1egvs73ahva9g"
STAGING_BATCH = "71a1a2a7323d5e95088589c166ebef6dc4e5b73a041dc42dfdfc43b935011b8f"
STAGING_FENCE_HEADER = "X-DocoDive-Writer-Fence"
STAGING_APP_COMMAND = 'gunicorn app:app --timeout 300 --bind 0.0.0.0:$PORT'
RENDER_API = "https://api.render.com/v1"
GITHUB_API = f"https://api.github.com/repos/{REPO}"
BRANCH = {"staging": "develop", "production": "main"}
TERMINAL = {"live", "deactivated", "build_failed", "update_failed", "pre_deploy_failed", "canceled"}


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(url, token=None, *, body=None, head=False, required_header=None):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    req = Request(url, data=data, headers=headers, method="HEAD" if head else None)
    try:
        with build_opener(NoRedirects()).open(req, timeout=20) as response:
            if head:
                if required_header and response.headers.get(required_header[0]) != required_header[1]:
                    raise ReleaseError("The staging maintenance responder is not live.")
                return response.status
            return json.loads(response.read(2_000_000))
    except (URLError, ValueError, TimeoutError):
        raise ReleaseError("Provider request failed. Inspect trusted provider status before retrying.") from None


def git_context(env, target, revision):
    if (target not in BRANCH or not re.fullmatch(r"[0-9a-f]{40}", revision) or
        env.get("GITHUB_REPOSITORY", "").lower() != REPO.lower() or
        env.get("GITHUB_EVENT_NAME") != "workflow_dispatch" or
        env.get("GITHUB_REF") != f"refs/heads/{BRANCH[target]}" or env.get("GITHUB_SHA") != revision):
        raise ReleaseError("Release requires dispatch from the pinned repository, branch and revision.")


def authorization(env, target, revision):
    try:
        proof = json.loads(env.get("RELEASE_AUTHORIZATION", ""))
        now = datetime.now(timezone.utc)
        expires = datetime.fromisoformat(proof["expires"])
        plan = proof["plan"]
        gates = ("compatibility", "write_controls", "runtime_binding", "network")
        recovery = proof["recovery"]
        recovery_evidence = recovery["evidence"]
        recovery_verified = recovery.get("verified") is True
        if recovery.get("policy") is not None:
            batch_hash = sha256(json.dumps(ORDER, separators=(",", ":")).encode()).hexdigest()
            recovery_verified = (target == "staging" and batch_hash == STAGING_BATCH and
                                 recovery["policy"] == "owner-staging-only-five-migrations")
        if (env.get("RELEASE_ENABLED") != "true" or proof["target"] != target or
            proof["revision"] != revision or proof["service"] != env.get("RENDER_SERVICE_ID") or
            proof["actor"] != env.get("GITHUB_ACTOR") or
            proof["actor"] != env.get("GITHUB_TRIGGERING_ACTOR") or not proof["actor"] or
            not now < expires <= now + timedelta(hours=4) or not isinstance(plan, list) or
            not all(isinstance(entry, str) for entry in plan) or
            not re.fullmatch(r"[0-9a-f]{40}", proof["prior_live_revision"]) or
            not recovery_verified or not isinstance(recovery_evidence, str) or not recovery_evidence.strip() or
            any(proof[key]["verified"] is not True or not isinstance(proof[key]["evidence"], str)
                or not proof[key]["evidence"].strip() for key in gates)):
            raise ValueError
        return proof
    except (KeyError, TypeError, ValueError):
        raise ReleaseError("Exact, unexpired owner release authorization and evidence are required.") from None


def staging_start_command(revision):
    """Run only a dependency-free HTTP responder when the old staging revision boots."""
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ReleaseError("The staging start command requires an exact commit SHA.")
    responder = (
        'from os import environ; '
        'from wsgiref.simple_server import make_server, WSGIRequestHandler; '
        'quiet = type("QuietHandler", (WSGIRequestHandler,), {"log_message": lambda *args: None}); '
        'health = lambda env: env["REQUEST_METHOD"] in ("GET", "HEAD") and env["PATH_INFO"] == "/healthz"; '
        'app = lambda env, respond: (respond("200 OK" if health(env) else "503 Service Unavailable", '
        '[("Content-Type", "text/plain"), ("Cache-Control", "no-store"), '
        f'("{STAGING_FENCE_HEADER}", "{revision}")]), '
        '[] if env["REQUEST_METHOD"] == "HEAD" else [b"Staging maintenance\\n"])[1]; '
        'make_server("0.0.0.0", int(environ["PORT"]), app, handler_class=quiet).serve_forever()'
    )
    return (f'if [ "${{RENDER_GIT_COMMIT:-}}" = "{revision}" ]; then exec {STAGING_APP_COMMAND}; '
            f"fi; exec python -c '{responder}'")


def verify_staging_fence(url, revision):
    if request(f"{url}/healthz", head=True, required_header=(STAGING_FENCE_HEADER, revision)) != 200:
        raise ReleaseError("The staging maintenance responder is not live.")


def render_settings(env, service, target, *, fence_revision=None):
    data = request(f"{RENDER_API}/services/{service}", env["RENDER_API_TOKEN"])
    details = data.get("serviceDetails", {})
    url = urlsplit(details.get("url", ""))
    if (data.get("id") != service or data.get("repo", "").removesuffix(".git").lower() !=
        f"https://github.com/{REPO}".lower() or data.get("branch") != BRANCH[target] or
        data.get("autoDeployTrigger") != "off" or data.get("autoDeploy") != "no" or
        details.get("pullRequestPreviewsEnabled") != "no" or
        not url.hostname or url.scheme != "https" or url.netloc != url.hostname or
        not url.hostname.endswith(".onrender.com") or url.path not in ("", "/") or
        url.query or url.fragment):
        raise ReleaseError("Render source, URL or deploy settings differ from the guarded configuration.")
    if fence_revision and (data.get("suspended") != "not_suspended" or
                           details.get("envSpecificDetails", {}).get("startCommand") !=
                           staging_start_command(fence_revision)):
        raise ReleaseError("Render does not have the exact staging maintenance start command.")
    return f"https://{url.hostname}"


def deployed(env, service):
    rows = request(f"{RENDER_API}/services/{service}/deploys?limit=20", env["RENDER_API_TOKEN"])
    deploys = [item["deploy"] for item in rows]
    live = [item for item in deploys if item["status"] == "live"]
    if len(live) != 1 or any(item["status"] not in TERMINAL for item in deploys):
        raise ReleaseError("Render has no unique live deploy or another deploy is in progress.")
    return live[0]["commit"]["id"]


def verify_branch(env, target, revision):
    ref = request(f"{GITHUB_API}/git/ref/heads/{BRANCH[target]}", env["GH_TOKEN"])
    if ref.get("object", {}).get("sha") != revision:
        raise ReleaseError("The approved revision is no longer the target branch head.")
    query = urlencode({"head_sha": revision, "status": "success", "per_page": 10})
    checks = request(f"{GITHUB_API}/actions/workflows/ci.yml/runs?{query}", env["GH_TOKEN"])
    if not any(run.get("head_sha") == revision and run.get("head_branch") in BRANCH.values() and
               run.get("event") == "push" and run.get("conclusion") == "success"
               for run in checks["workflow_runs"]):
        raise ReleaseError("The candidate needs a successful push CI run.")


def verify_staging(env, revision):
    render_settings(env, STAGING_SERVICE, "staging")
    if deployed(env, STAGING_SERVICE) != revision:
        raise ReleaseError("The exact production candidate is not live on staging.")
    query = urlencode({"head_sha": revision, "branch": "develop", "event": "workflow_dispatch",
                       "status": "success", "per_page": 10})
    runs = request(f"{GITHUB_API}/actions/workflows/release.yml/runs?{query}", env["GH_TOKEN"])
    if not any(run.get("head_sha") == revision and run.get("head_branch") == "develop" and
               run.get("event") == "workflow_dispatch" and run.get("conclusion") == "success" and
               run.get("display_title") == f"apply staging {revision}"
               for run in runs["workflow_runs"]):
        raise ReleaseError("A successful staging release workflow for this exact revision is required.")


def hook_url(env, service, revision):
    url = env.get("RENDER_DEPLOY_HOOK_URL", "")
    expected = rf"https://api\.render\.com/deploy/{re.escape(service)}\?key=[A-Za-z0-9_-]+"
    if not re.fullmatch(expected, url):
        raise ReleaseError("A service-specific Render deploy hook is required.")
    return f"{url}&ref={revision}"


def deploy(env, service, url, revision):
    endpoint = f"{RENDER_API}/services/{service}/deploys"
    token = env["RENDER_API_TOKEN"]
    started = request(hook_url(env, service, revision), body={})
    deploy_id = started.get("deploy", {}).get("id", "")
    if not re.fullmatch(r"dep-[a-z0-9]+", deploy_id):
        raise ReleaseError("Render did not return a valid deployment ID. Check the dashboard before retrying.")
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        result = request(f"{endpoint}/{deploy_id}", token)
        status = result.get("status")
        if status == "live":
            if (result.get("commit", {}).get("id") != revision or deployed(env, service) != revision or
                request(f"{url}/healthz", head=True) != 200):
                raise ReleaseError("The deployed revision or HTTP health check did not match.")
            print(f"Verified Render deploy {deploy_id} at {revision}.")
            return
        if status in TERMINAL:
            raise ReleaseError("Render reported a failed or superseded deployment.")
        time.sleep(10)
    raise ReleaseError("Render deployment did not complete in time. Check provider status before retrying.")


def release(env, target, revision, mode):
    git_context(env, target, revision)
    if not all(env.get(name) for name in ("GH_TOKEN", "RENDER_API_TOKEN", "RENDER_SERVICE_ID")):
        raise ReleaseError("Scoped release provider configuration is missing.")
    service = env["RENDER_SERVICE_ID"]
    if (not re.fullmatch(r"srv-[a-z0-9]+", service) or
        (service == STAGING_SERVICE) != (target == "staging")):
        raise ReleaseError("Render service is outside the selected environment.")
    proof = authorization(env, target, revision) if mode != "preflight" else None
    if mode == "apply":
        hook_url(env, service, revision)
    verify_branch(env, target, revision)
    if proof and target == "production":
        verify_staging(env, revision)
    url = render_settings(env, service, target)
    live = deployed(env, service)
    if proof and live != proof["prior_live_revision"]:
        raise ReleaseError("The currently deployed revision changed since approval.")
    fenced = target == "staging" and proof and live != revision
    if fenced:
        if render_settings(env, service, target, fence_revision=revision) != url:
            raise ReleaseError("Render staging changed before migration.")
        verify_staging_fence(url, revision)
    batch = packages()
    with connect(target, env) as connection:
        session = Session(connection)
        verify_baseline(session)
        plan = state(session, batch)
        print_state(plan)
        if mode == "preflight":
            return
        resolve = None
        if mode == "reconcile":
            if len(proof["plan"]) != 1:
                raise ReleaseError("Reconciliation requires one exact migration and state.")
            resolve = proof["plan"][0].partition(":")[0]
        else:
            check_plan(plan, proof["plan"])
        if target == "staging" and not fenced:
            if resolve is not None or proof["plan"] or any(status != "applied" for status in plan.values()):
                raise ReleaseError("The staging application is live. Activate maintenance before any schema change.")
        else:
            with connect(target, env) as probe:
                if fenced:
                    verify_staging_fence(url, revision)
                print_state(apply(connection, batch, proof["plan"], resolve=resolve, contender=Session(probe)))
    if mode == "reconcile":
        return
    verify_branch(env, target, revision)
    if target == "production":
        verify_staging(env, revision)
    if (render_settings(env, service, target, fence_revision=revision if fenced else None) != url or
        deployed(env, service) != live):
        raise ReleaseError("Render configuration or live revision changed during migration.")
    if live != revision:
        if fenced:
            verify_staging_fence(url, revision)
        deploy(env, service, url, revision)
    elif request(f"{url}/healthz", head=True) != 200:
        raise ReleaseError("The existing revision did not pass the health check.")
    else:
        print(f"The existing Render deployment at {revision} passed the health check.")
    with connect(target, env) as connection:
        plan = state(Session(connection), batch)
        print_state(plan)
        if any(status != "applied" for status in plan.values()):
            raise ReleaseError("Live deployment did not pass post-release migration verification.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=BRANCH)
    parser.add_argument("mode", choices=("preflight", "apply", "reconcile"))
    parser.add_argument("revision")
    args = parser.parse_args()
    try:
        release(os.environ, args.target, args.revision, args.mode)
    except (ReleaseError, SchemaMismatch, KeyError, TypeError, ValueError, OSError, mysql.connector.Error) as error:
        message = str(error) if type(error) is ReleaseError else type(error).__name__
        parser.exit(1, f"Release stopped: {message}\n")


if __name__ == "__main__":
    main()
