# Standalone maintenance page

The maintenance responder is independent of Flask, TiDB, R2, mail and external assets. It is a manual planned-maintenance mode, not a replacement for the SHA-pinned migration writer fence in the release pipeline.

## Local preview

From the repository root, run `python -m scripts.maintenance_page` and open http://127.0.0.1:8000. Stop with Ctrl+C.

Run the isolated tests with `python -m unittest discover -s tests -p test_maintenance_page.py -v`.

Set the existing public `SUPPORT_EMAIL` environment variable to the official support mailbox. The owner-confirmed public address `support@programmingpioneer.com` is the default when SUPPORT_EMAIL is unset. An explicitly configured valid address overrides it; an empty or invalid configured address hides the contact controls. For local testing, use a synthetic mailbox; no mail is sent automatically. The maintenance page uses CSS-only animations, a pause control, and accessible mailto links; it needs no JavaScript.

## Render (after this change is published and verified on the target branch)

Keep Auto-Deploy Off for controlled releases. Save the existing Start Command, set the maintenance command, then deploy the exact approved commit that includes the module:

```sh
gunicorn scripts.maintenance_page:app --timeout 30 --bind 0.0.0.0:$PORT
```

The public endpoints return HTTP 503 and a Retry-After hint. /healthz returns HTTP 200 only for the maintenance responder, with X-DocoDive-Maintenance: active. No database writes can originate from this process. Other clients and workers are not paused by it.

To return to normal service, restore the previously verified application start command and deploy the exact compatible SHA:

```sh
gunicorn app:app --timeout 300 --bind 0.0.0.0:$PORT
```

Verify the live revision, actual application health and protected routes. Do not activate maintenance on production without approval. For schema migration releases, follow RELEASE_PIPELINE.md and retain the existing exact writer fence; this manual responder is not recognized as that fence. No migrations or data changes are required for this page itself.
