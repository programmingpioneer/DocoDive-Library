# Application routes and API contracts

## Proposed learning and assessment operations

These are operation contracts pending URL and schema review. Existing routes and CSRF conventions remain authoritative until approved implementation.

The local E3 pilot prepares private HTML form operations below `/learn/python/assessment/` behind independent route and write switches. Open attempts are found by the existing reader identity. Save and submit consume only a question/option ID, intent and edit version as applicable, and use the global CSRF check and limiter. Browser responses are private, no-store and noindex. The broader proposal below remains gated. [Local pilot and rollout](E3_PILOT_SCHEMA_PROPOSAL.md)

| Operation | Clients, input and outcome |
| --- | --- |
| Start/resume | Signed-in reader selects published supported blueprint and bounded filters. POST start requires CSRF and a request key. Identical retry returns the same owned attempt. Resume returns status, ordered visible items, saved answers, server deadline and version, with no grading keys. |
| Save answer | POST or PATCH with CSRF, attempt ID, item/option ID and last observed revision. Validate ownership and allowed pair against attempt snapshot. Return saved revision. A stale concurrent edit returns 409 with a safe resume action. |
| Submit or abandon | POST with CSRF, owned attempt and idempotency key. The server resolves interval/expiry and grades atomically. Replay returns the prior terminal response. An expired attempt is shown with a distinct retry entry. |
| Result, analytics and planner | Private no-store GET, owner-bound with validated date ranges and capped cursor pagination. Return numerator/denominator, scoring version and insufficient-data state. Planner writes require CSRF and optimistic revision. No XP, rank, streak or completion-total write endpoint. |
| Author, review, publish, report or import | Approved separate staff permissions, typed revision and idempotent write, with CSRF, reason and audit. Reports omit answer keys. Authorized exports are purpose-scoped and redacted by default. |

Use 401 for missing API authentication, masked 404 for absent or foreign attempt objects, 403 for denied known operations, 400 or 422 for invalid input, 409 for conflicts and 429 with a bounded retry policy. An unavailable service returns safe 503 and reload/retry guidance. No raw tokens, grading material or personal identifiers in errors/logs. Browser answers are submissions, and the server owns the score.

This initial inventory covers high-impact flows. Route strings are from the Flask handlers in the worktree. Confirm each method and status with role-specific tests before expanding its contract.

| Route | Methods and boundary | Key behavior |
| --- | --- | --- |
| `/search`, `/books`, `/books/categories` | Public GET | Text and supported catalog filters use approved records. Search and catalogue pagination preserve URL query state. |
| `/book/<slug>/<id>`, `/api/book/<id>` | Public GET subject to publication/access checks | Existing book detail and preview shapes. Preserve canonical slugs and compatibility routes. |
| `/book/<slug>/<id>/pdf` | GET and HEAD with document access checks | Existing PDF delivery supports byte ranges and controlled fallback. Missing and unavailable cases have dedicated error paths. |
| `/book/<slug>/<id>/download` | GET with handler access checks | Resolves the requested book through existing download flow. Do not interpret request counts as completed transfers. |
| `/api/book/<id>/counts` | Public GET for approved books | Returns recorded download and view counters. Unapproved and missing records return the same 404 result. |
| `/api/download/<id>` | Legacy Reader POST with CSRF | Published records receive `{"success":true,"recorded":false}`. Unapproved and missing records return 404. The actual protected attachment GET records an initiation after storage accepts the request. |
| `/user/upload` | Reader GET and POST | Existing upload, validation, metadata extraction and submission flow. Separate admin inspect/upload uses the same document intelligence. |
| `/user/favorite/<id>`, `/book/<id>/review` | Reader POST | Identity and ownership are server decisions. Favorite handler supports requested state and legacy toggle behavior. |
| `/user/settings`, `/user/account-deletion` | Reader GET and POST | Current account settings and deletion lifecycle. Existing access and CSRF checks must apply to writes. |
| `/admin-studio/upload/inspect`, `/admin-studio/approve/<id>` | Studio POST | Authorized PDF inspection and approved state transition. Pending PDF preview has its own GET and HEAD route. |
| `/official-support/`, `/official-support/inbox` | Support workspace GET | Separate workspace credentials and grant. Ticket and help actions use workflow-specific adapters and guarded forms. |
| `/healthz`, `/healthhz` | GET and HEAD | Process liveness before normal route/session/database middleware. |

Read `app.py`, `account_routes.py`, `admin/admin_routes.py` and `support_operations.py` for individual parameter validation, CSRF, limits and error handling. Phase QA should record observed JSON bodies and denied paths from fixtures. Proposals such as Synapse endpoints need a separate approved contract.
