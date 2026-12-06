# DocoDive — Coding Standards & Engineering Quality Specification

**Version:** 1.0 · 20 November 2026 (PKT)\
**Canonical location:** `docs/CODING_STANDARDS.md`\
**Status:** Founder-review policy draft; source-level conventions and enforcement require Codex verification in the active checkout.\
**Product:** DocoDive — Powered by ProgrammingPioneer\
**Scope:** Existing reader/public site, digital library, Learning Hubs and practice, Admin Studio, Official Support, all shared modules, scripts, migrations, tests and future approved features.\
**Primary audience:** Founder, Codex and future engineering contributors.

---

## 1. Purpose and authority

Build maintainable, secure, accessible, reliable software while retaining the working DocoDive application. The standard is not permission to refactor every file, execute production commands or replace existing systems. Use the smallest change that satisfies an approved requirement, preserves the data and can be independently verified.

Follow applicable safety and legal constraints, current explicit founder instructions, `AGENTS.md`, `docs/MASTER_PROMPT.md`, approved `docs/PRD.md`, architecture and phases, approved visual specifications, verified decisions and specialized documents. Actual code, configuration, test results and authorized runtime observations establish current implementation facts; policy establishes intended behavior. An unresolved conflict must be reported, not hidden by changing the code or documentation to match an assumption.

Companion documents:

| Document | Owns |
|---|---|
| `../AGENTS.md` | Concise repository operating instructions |
| `MASTER_PROMPT.md` | Engineering governance and authority |
| `PRD.md`, `PHASES.md` | Product requirements and delivery order |
| `ARCHITECTURE.md`, `PROJECT_STRUCTURE.md` | Verified system boundaries and file responsibilities |
| `../SECURITY.md`, `RBAC.md`, `PRIVACY_COMPLIANCE.md` | Security, authorization and data governance |
| `DATABASE.md`, `API.md` | Verified schema and API contracts |
| `DESIGN_SYSTEM.md`, `LAYOUT.md` | Visual language and layout |
| `design-reference/UIUX_MASTER_PROMPT.md` and visual audit | Reference mapping and UI verification |
| `ACCESSIBILITY.md`, `SEO.md` | Specialized acceptance rules |
| `CONTENT_POLICY.md`, `BUSINESS_MODEL.md` | Legal content, quality and ads-only policy |
| `TESTING.md`, `DEPLOYMENT.md`, `DISASTER_RECOVERY.md` | Actual commands, delivery and recovery procedures |
| `MEMORY.md`, `../CHANGELOG.md` | Verified decisions and release history |

Treat an empty or unavailable companion file as missing evidence. Do not invent its contents. This draft establishes conventions for new or touched code; the founder may approve a measured migration for older code separately. MUST/MUST NOT are mandatory policy constraints; SHOULD indicates the preferred default with documented exceptions; MAY indicates an optional choice after validation. The current local convention wins for non-security formatting differences until a deliberate change is approved.

## 2. Repository grounding and verification boundaries

The supplied Windows file listing (19 November 2026, `Pasted text(20261119-183438).txt`) establishes the following paths. It does not establish function signatures, imports, schema, exact dependency versions or passing tests. The existing documentation identifies a Flask/Jinja and browser JavaScript application with TiDB/MySQL-compatible persistence, Cloudflare R2 document storage and Brevo integration. Verify versions and actual providers in the active checkout before implementing anything. Do not introduce another runtime or database.

| Area | Existing paths for targeted discovery |
|---|---|
| Application | `app.py`, `account_routes.py`, `account_store.py`, `account_lifecycle.py`, `reader_signup.py`, `reader_settings.py`, `password_security.py` |
| Staff workspaces | `admin/admin_routes.py`, `admin/security.py`, `admin/studio.py`, `admin/support_team.py`, `studio_auth.py`, `team_workspace.py`, `support_operations.py`, `community_staff.py` |
| Presentation/learning | `public_presentation.py`, `community_presentation.py`, `newsletter_presentation.py`, `learning_content.py`, `learning_tracks.py`, `learning_catalog/` |
| Infrastructure | `database_resilience.py`, `pdf_delivery.py`, `document_intelligence.py`, `admin_digest.py`, `email_design.py`, `notification_text.py`, `seo.py` |
| UI | `templates/user/`, `templates/admin/`, `templates/team/`, `templates/shared/`, `static/css/`, `static/js/`, `static/sw.js` |
| Data/deploy | `migrations/`, `db_indexes.sql`, `run_migration.py`, `requirements.txt`, `procfile`, `ssl/` |
| Verification | `tests/`, `scripts/run_all.py`, `scripts/local_route_audit.py`, `scripts/appearance_audit.py`, other existing previews/audits |

The listing contains 78 Python files directly under `tests/`, 45 CSS files under `static/css/`, 40 JS files under `static/js/`, and eight Python scripts directly under `scripts/`. These are snapshot file counts, not test cases or coverage. Examples include `test_account_services.py`, `test_security_regressions.py`, `test_storage_boundaries.py`, `test_pdf_delivery.py`, `test_topic_practice_engine.py`, `test_design_tokens.py`, `test_team_routes.py` and `test_support_operations.py`; inspect their real assertions and fixtures. Listing includes both Python 3.12 cache filenames and Python 3.14 virtual environment executables; do not infer the supported/deployed version from those artifacts. `requirements.txt`, actual interpreter and hosting configuration must be compared. Verify case-sensitive deployment paths, including the actual lowercase `procfile` listing, before any changes.

Routine searches should exclude `.venv/`, `__pycache__/`, `tmp/`, `output/`, large `deliverables/`, binary assets and backup exports unless specifically needed. `.env`, `.env.prod`, SQL backups, logs and storage exports must not be printed, copied to reports, shared with AI providers or included in new commits. Their existence is not proof of leakage. Audit tracking/ignore status safely according to `SECURITY.md`.

## 3. Engineering principles and module boundaries

- Keep existing stack, public routes, identities, roles, published data, URLs, SEO, and approved 43-reference UI. All learning access remains free; ads are the only approved revenue stream. No payment, upgrade or premium flow.
- Prefer cohesive functions and modules, explicit inputs, narrow responsibilities and predictable side effects. Use functions for straightforward logic; classes for real state/invariants or substitutable interfaces, not for every operation. Apply SOLID, DRY, KISS and YAGNI pragmatically. Repeated security decisions should be centralized; two superficially similar workflows may require distinct access rules.
- Route handlers should coordinate request parsing, identity, validation, authorization, domain action and response. Place reusable domain rules in existing appropriate modules; use the established data access helpers. Keep presentation transforms out of database operations and permission checks out of Jinja-only/client code.
- Avoid adding mandatory repository/service/controller layers, dependency-injection frameworks, event buses, microservices, React/Node tooling, ORM migrations or app-factory rewrites simply to comply. The desired separation is conceptual; existing modules can satisfy it. No import cycle workaround that hides ownership or disables controls.
- Treat cross-module interfaces as contracts. Preserve public function signatures, expected keyword arguments, template context, endpoints, JS hooks and data shapes until all callers are accounted for. Adapt at a narrow boundary if necessary.
- Keep dependency direction predictable: presentation and routes invoke domain/data capabilities, not vice versa where avoidable. Lower-level modules should not need template rendering or browser state; do not introduce global singleton state to resolve circular imports. Imports should not trigger migrations, emails, object writes or other consequential side effects.
- Prefer explicit domain states and valid transitions over loosely coordinated Boolean flags. Existing states and fields must first be inventoried. State machines and new enums are proposals until approved; do not add new DB columns or statuses just because an example uses them.
- Document public interfaces, failure behavior, transaction ownership and security assumptions. Add an architecture decision record only for material decisions using the already established documentation structure; do not create parallel truth sources.

**Logical flow (not a claim about current implementation):**

```mermaid
flowchart LR
    U[Browser or approved client] --> R[Flask route / request boundary]
    R --> G[Validate identity, input and permissions]
    G --> D[Existing domain operation]
    D --> S[Existing data / integration helpers]
    S --> DB[(TiDB)]
    S --> R2[Cloudflare R2]
    S --> P[Approved providers]
    D --> V[Response model]
    V --> H[Jinja HTML or existing API response]
```

## 4. Naming, formatting, imports and file conventions

Adopt Python conventions inspired by PEP 8/257, with existing repository style as the starting point. Explicitly record deviations when relevant. No blanket formatting pass in the seven-day sprint.

| Item | Preferred new-code convention |
|---|---|
| Python module/function/variable | `snake_case`, meaningful verbs and nouns |
| Python class/exception | `PascalCase`; exceptions normally end in `Error` |
| Python stable constant | `UPPER_SNAKE_CASE`, no secret constants |
| Python internal helper | `_name` when intentionally nonpublic; not a security boundary |
| Boolean | `is_`, `has_`, `can_`, `should_` for readable intent |
| SQL tables/columns | Reuse existing conventions; new names ordinarily `snake_case` |
| CSS | Existing classes/tokens; kebab-case for new CSS names |
| JavaScript | Existing module style; new variables/functions typically `camelCase` |
| HTML IDs/data attributes | Unique descriptive IDs and `data-*` hooks; preserve legacy selectors |
| Templates | Existing folder conventions; reusable partials follow adjacent naming |
| Tests | `test_<behavior>`, use existing runner's discovery rules |
| Migration | Actual chronological convention in `migrations/`; never rename applied scripts |

Python indentation: four spaces, no tabs. Keep existing line length/formatter configuration if present; otherwise prefer readable lines approximately 88–100 characters for new code, with sensible exceptions for SQL, URLs and strings. This is a proposed local preference, not a claim that PEP 8 requires 88–100 characters (PEP 8's default guidance differs). Add trailing commas in multiline Python literals when helpful. Separate standard library, third-party and local imports where safe; do not move imports with side effects until investigated. Avoid wildcard imports and shadowing builtins (e.g., `id`, `list`, `str`). Remove unused imports only when safe. Preserve intentional exports and avoid stylistic changes that alter execution order.

Use UTF-8 text, consistent existing line endings, final newline, no unrelated whitespace churn. Check `.gitattributes` and local editor rules before line-ending changes. Windows and Linux path/case behavior differs; use `pathlib` or existing path utilities and avoid hardcoded workstation paths in app code. Do not mass-normalize filenames or line endings. No new editor or formatter config without reviewing existing conventions. Ensure JSON and templates remain parsable after formatting.

## 5. Python implementation conventions

### 5.1 Functions, types and documentation

- Give each function one understandable purpose and define explicit inputs and outputs. Prefer early validation and guard clauses over deeply nested control flow. Complexity and size are review signals, not arbitrary rejection limits. Decompose a long function when a meaningful tested boundary emerges; never split it simply to meet a line count.
- Add useful annotations to new or substantially changed interfaces when supported by the confirmed Python version. Use `None` deliberately, distinguish absent/empty/zero, do not use `Any` to suppress a type problem. Type annotations are not runtime validation. Preserve existing type checking if configured; no compulsory strict typing migration.
- Use named keyword arguments for ambiguous parameters and structured values only when beneficial; avoid giant loosely typed dicts and flag-heavy function signatures. Reuse the existing DTO or view-model conventions if present. Avoid mutable defaults (`[]`, `{}`) and accidental mutation of caller-owned structures; make copies when necessary.
- Comments explain reason, invariant, security consideration or workaround and reference an issue/decision when helpful. Do not repeat obvious syntax. Public boundary docstrings describe purpose, significant arguments, return behavior, exceptions and side effects when relevant. Delete misleading comments alongside the affected code; do not rewrite unrelated documentation.
- Keep pure logic testable independently of Flask where practical. Avoid reading global environment or current request implicitly in a domain calculation. Pass context explicitly where supported. Use timezone-aware UTC for new internal instants if compatible with existing schema; normalize carefully at DB/API boundaries, do not blindly attach UTC to ambiguous legacy timestamps.

Example (standalone pattern, no assertion that these functions are present):

```python
def normalize_page_limit(raw: str | None, default: int = 20, maximum: int = 100) -> int:
    """Parse a positive page size, rejecting invalid or excessive values."""
    if not 1 <= default <= maximum:
        raise ValueError("Invalid pagination configuration")
    if raw is None:
        return default
    if not raw.isascii() or not raw.isdecimal() or len(raw) > 10:
        raise ValueError("Invalid page size")
    limit = int(raw)
    if not 1 <= limit <= maximum:
        raise ValueError("Page size out of range")
    return limit
```

The example uses Python 3.10+ union syntax; adapt to the verified supported version and existing validation behavior. The limits are illustrative, not approved endpoint defaults. Validate at the HTTP boundary and map expected errors to the existing route contract. Do not replace actual pagination semantics silently.

### 5.2 Exceptions and resource lifetimes

Catch specific expected exceptions at the appropriate boundary. Do not use bare `except`, silently return false success, or expose exception text/stack to the client. Raise from the original cause when translating a domain/infrastructure error; ensure exception reports remain redacted. Log once at an appropriate boundary with safe context rather than logging the same failure in each layer. Do not use `assert` for security checks or user validation; assertions may be disabled. Avoid broad `except Exception` unless needed for cleanup, transaction rollback or a process boundary; re-raise or map correctly.

Use `with`/`finally` for files, database cursors, HTTP responses and other resources. Confirm whether a given connection/context manager commits, rolls back, closes or returns to a pool. No globally shared DB cursor, unbounded file handle or per-user mutable process-global state. Do not start unbounded threads or background work in request handlers; real jobs require verified platform support, bounded resources and explicit retry/concurrency policy.

## 6. Flask routes, requests and rendering

- Preserve registered endpoints, URL parameters, methods, redirect behavior and response format unless a contract change is approved. Discover decorators and registration order, including blueprint prefixes, `before_request`, error handlers, legacy routes and staff sessions. No duplicate endpoint registration. If extracting routes, check all `url_for`, JS, sitemap and tests first.
- Authorize identity and requested action on the target object on the server. Authentication alone is insufficient. For object IDs use permission-scoped lookup or equivalent checked service logic; use verified account/role/session helpers. Never trust posted `user_id`, `role`, `is_admin`, book owner or privilege flag. Retain CSRF for browser state-changing requests; only narrowly scoped explicitly authorized non-browser authentication boundaries can have different protection.
- GET/HEAD should not perform user-requested state changes; safe incidental logs and metrics are distinct. Mutation routes must use the established method and CSRF/token contract, validate allowed fields, and reject invalid state transitions. Prevent double submissions with transaction-level guarantees where required. Do not convert a state-changing GET by breaking existing clients silently; plan and test the compatibility migration.
- Parse query, form, JSON, headers and file inputs independently. Enforce content type, body and field sizes, allowed enums, numeric ranges, Unicode normalization when justified and expected shapes. Reject unknown fields for sensitive contracts or explicitly discard them per existing schema; do not mass-assign. Never silently promote omitted or false values to privileged defaults. Whitelist sort/filter choices and enforce bounded pagination.
- For HTML responses, preserve established Post/Redirect/Get and flash semantics where applicable. For JSON, follow the documented HTTP/status and payload contract. Avoid leaking private targets through distinct errors without a deliberate existence-disclosure policy. Unauthenticated vs forbidden and 404 behavior must match the actual contract; avoid automatic redirect HTML on JSON endpoints if clients expect JSON.
- Build links with `url_for` or existing safe route builders. Validate return destinations (same-origin allowlist where required), avoid open redirects and unsafe URL schemes. Check proxy/trusted host configuration before relying on external host/scheme values. Internal password recovery URLs must use a trusted base rather than unvalidated request host.
- Preserve Flask/Jinja autoescape; do not add `|safe`, `Markup`, inline HTML string interpolation or unsafe user-selected template paths. Use `tojson` in supported appropriate contexts; HTML escaping is not URL, CSS or JS escaping. Verify headers/CSP in `SECURITY.md`. For rich content use the existing audited sanitizer and allowlist; never disable escaping globally.
- Keep initialization testable and deterministic. Importing a module must not execute a migration or send notification. Validate configuration at the appropriate startup boundary without exposing values. Do not introduce Flask development server or debug mode in production.

## 7. Database & SQL — TiDB/MySQL-compatible only

`DATABASE.md` must document the actual connector, schema, constraints, indexes, transaction mode and migration history. Do not add a replacement ORM, SQLite production store or database abstraction merely for style. MySQL compatibility does not imply identical semantics to every MySQL/InnoDB version; verify TiDB behavior and driver support for isolation, locking, DDL, affected-row reporting and retryable failures.

### 7.1 Query standards

- Bind every untrusted scalar using the actual connector's parameter API. No f-strings, `%` interpolation, `.format`, string concatenation or manual quoting of values. Parameter syntax depends on the driver (`paramstyle`); confirm rather than blindly using `%s` or `?`. SQL identifiers and keywords cannot be bound as values: choose from a fixed trusted map. Never include a client-supplied WHERE/ORDER fragment.
- Select needed columns, limit result counts and sort deterministically (include a tie-breaker). Restrict reads and mutations with correct ownership/role conditions. Parameterize pagination when supported; otherwise validate bounded numeric values and use reviewed safe construction. Avoid N+1 queries; measure query count and examine sanitized plans in isolated environments.
- Prefer database constraints for critical uniqueness/references where actually supported and compatible with existing data. Before adding any index or relation, inspect duplicates, nulls, data volume, actual query patterns and deployment risk. Index new hot paths based on measurements, not blanket indexing. Avoid `SELECT *` in new sensitive data paths; do not gratuitously remove columns from existing response contracts.
- Use established collation/search behavior and test punctuation, whitespace, Unicode and wildcard escaping. Bound search complexity, use supported indexes, and avoid raw SQL expressions or user-defined regex on unbounded inputs.

Illustrative query construction only (hypothetical identifiers; not a migration or code to deploy):

```python
# Only for a verified DB-API connector using %s placeholders.
# The example table/columns are not asserted to exist in DocoDive.
sort_options = {"recent": "created_at DESC, id DESC", "title": "title ASC, id ASC"}
order_sql = sort_options.get(validated_sort)
if order_sql is None:
    raise ValueError("Invalid sort option")
query = (
    "SELECT id, title FROM example_documents "
    "WHERE owner_id = %s AND status = %s "
    f"ORDER BY {order_sql} LIMIT %s"
)
cursor.execute(query, (authorized_actor_id, allowed_status, validated_limit))
```

Only constant allowlisted SQL clauses are interpolated above. `authorized_actor_id` must come from server identity and `allowed_status` from reviewed policy; neither substitutes for the rest of object-level authorization. Do not add this table or generic endpoint.

### 7.2 Transactions, concurrency and idempotency

Group related DB changes in one explicit transaction owned by the existing service boundary. Keep transactions short; do not hold database locks across email, file upload, scanning or AI calls. Commit only after every required DB invariant succeeds. Roll back on failure, release resources and account for uncertain commit outcome. A retry is safe only when the entire operation is designed to be repeatable or has a durable deduplication record. Use conditional mutations, unique constraints, approved version/locking primitives or equivalent concurrency guards.

Examples of concurrency to test: two uploads of the same content, simultaneous book approval and deletion, repeated form submission, staff access revoked during a mutation, account deletion during an active session, two ticket replies/state changes, quiz submission repeated or reordered. Never implement integrity with a Python process-global lock alone on multi-worker hosting.

Control deadlocks/transient database failures using confirmed TiDB and connector error semantics, bounded attempts, jitter and a deadline; do not blindly catch every exception or retry non-idempotent email/side effects. For DB+R2 workflows use the existing verified reconciliation/compensation pattern or propose one for approval: staging, DB record commit, visibility confirmation, retryable cleanup. A database rollback cannot undo an object store write. Do not claim distributed atomicity or exactly-once behavior without proof. Preserve orphan detection and recovery evidence.

### 7.3 Schema migrations

Applied SQL migrations are immutable historical evidence. No editing/reordering existing scripts to make tests pass; use a new approved migration, follow actual naming, compatibility and ledger practices, and provide recovery guidance. Inspect staging and production schema versions via authorized read-only evidence; never execute production SQL automatically. For risky changes, plan additive expand/backfill/contract phases, bounded idempotent chunks, concurrent old/new app behavior, backup verification and rollback/forward-fix. DDL may auto-commit; do not assume rollback undoes it. Test on isolated representative data and verify resource limits, constraints, index plans and postconditions. Explicit authorization required for production execution, destructive DDL, mass updates and retention/deletion jobs.

## 8. HTML and Jinja component architecture

- Use semantic HTML landmarks, correct heading order, meaningful titles, native `button`, `a`, `label`, `input`, lists and tables before ARIA workarounds. Links navigate; buttons perform actions. Forms must have clear field labels, submit semantics, error associations, server-side validation and established CSRF handling.
- Reuse existing base templates, shared partials, auth/reader/admin/team shells and macros. Keep templates declarative: presentation-oriented loops/branches, no SQL, heavy computation or permission-policy reimplementation. Use actual context data and accessible fallbacks for missing information. Do not invent counters, users, reviews, rankings, charts or images from reference mockups.
- Pass explicit context and name partial parameters predictably. Avoid multiple partials containing duplicate IDs. Preserve JS hooks, translated strings, asset order, route links, form names, theme initialization and security controls when moving components. Check the public shell and staff shells separately; do not mix privileged components into public context.
- Use descriptive alt text for informative graphics, empty alt for decorative ones, readable tabular alternatives for charts, proper table headings and mobile label associations. Do not use icon-only controls without accessible names. Provide appropriate focus, status announcements, dialog keyboard/focus trapping and return-focus. Avoid putting actionable elements inside other interactive elements.
- Approved design/layout owns hierarchy and positioning. Preserve the existing approved Python learning/lesson experience, including real content and navigation, rather than repainting it with a generic dashboard. Reference the exact 43-board ID when editing a mapped screen; do not start a new design system or add placeholder panels.

## 9. CSS and responsive design

Inspect actual cascade, load order, tokens and page selectors in the rendered page first. Existing filenames include `static/css/tokens.css`, `admin-tokens.css`, `design-system.css`, `theme.css`, `site-shell.css`, `book-cards.css`, `learning-tracks.css`, `topic-practice.css`, `admin.css` and `responsive.css`. These indicate candidates, not verified ownership. Existing CSS may use Bootstrap utilities and local overrides; preserve compatibility and assess specificity against computed styles.

- Use existing semantic custom properties for surfaces, text, primary colors, borders, status, spacing, radius, typography and focus. Avoid hardcoded new colors and magic dimensions where an approved token exists. Token names in illustrative examples are not automatically new requirements. Do not introduce a second theme system or reassign tokens globally without checking all three workspaces.
- Prefer explicit component classes, clear state classes/attributes, local scopes, logical sizing and natural layout flow. Use Flexbox/Grid as appropriate; avoid absolute placement of ordinary content, fixed-height layouts that clip long content, brittle `nth-child` selectors and excessive stacking contexts. Avoid `!important` except documented narrow compatibility overrides; do not fix cascade conflicts by escalating specificity endlessly.
- Maintain breakpoints and layout behavior from `LAYOUT.md`; do not introduce incompatible breakpoint constants in each file. Test reflow at 320 CSS px where applicable, 360/390 mobile, tablet, desktop and wide screens per visual audit, both themes, zoom and text enlargement. Prefer min-width: 0 in flex/grid children where appropriate, wrapping and container-scoped table scrolling where necessary. Do not globally hide overflow and call it responsive; keyboard access and content must remain visible. Dense data tables may have a justified local scroll region with clear access.
- Keep motion subtle, respect `prefers-reduced-motion`; avoid animation-dependent functionality, layout shifts and focus loss. Reserve geometry for thumbnails, skeletons, charts and allowed ad slots. No ads overlays on reader, quiz, auth or staff flows. Theme switching must not flash unsafe unreadable colors; verify initial render and persisted system/user preference.
- Consolidate redundant rules only when affected selectors, cascade and screenshots are tested. Do not delete a CSS file based on static search alone; dynamic classes and template inheritance need inspection. Preserve vendor files and licenses.

Example responsive component (illustrative, map to actual token and class names):

```css
/* Existing approved token names must be resolved before implementation. */
.resource-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
  gap: var(--space-4, 1rem);
}
.resource-list > * {
  min-inline-size: 0;
  overflow-wrap: anywhere;
}
@media (prefers-reduced-motion: reduce) {
  .resource-list .resource-card { transition: none; }
}
```

## 10. JavaScript, network interactions and browser lifecycle

Use existing vanilla JS/Bootstrap interaction patterns and actual bundling strategy. No framework migration or new build system without explicit approval. Inspect `static/js/main.js`, `csrf.js`, `navigation.js`, `theme-init.js`, `pdf-reader.js`, `topic-practice.js`, `team-workspace.js` and affected page scripts before editing. Confirm whether scripts are classic/deferred/module and their dependency order.

- Initialize page-specific behavior only where its elements exist. Scope queries and state to component instances, avoid global collisions and duplicate listeners on partial refresh. Use event delegation for dynamic lists when appropriate; remove listeners, timers and pending operations when components are destroyed. Avoid relying on DOM position/index for record IDs. Preserve keyboard and non-JS/native behavior where supported.
- Prefer `const`, `let`, strict comparisons, explicit types and clear error paths in new JS. Avoid unchecked implicit coercion, unbounded recursion, `eval`, new dynamic executable code and arbitrary HTML injection. Use `textContent` or create DOM nodes for plain untrusted text; use reviewed sanitized markup only where required. Validate URLs before assigning `href`/`src`; do not store security tokens or private data in localStorage. Client state is convenience, not authoritative permission or scoring.
- Use the existing CSRF/request helper and endpoint contracts. Check HTTP status and response content type/shape; `fetch()` does not reject merely because HTTP returned 4xx/5xx. Implement request deadlines/cancellation, pending-state controls and user-friendly recovery. Use `AbortController` or existing request versioning to prevent stale search results overwriting new ones. Avoid retries of non-idempotent actions without a server deduplication contract; teach UI to reconcile unknown outcomes instead of pretending failure/success.
- Use explicit loading/empty/error/success states tied to real responses. Disable duplicate submits during pending requests where helpful but keep server enforcement. Render success only after the authoritative operation succeeded; do not show mock counts, optimistic deletion with no recovery or hide a failure by removing its row. If existing optimistic updates are retained, provide error reconciliation and restore focus/state as appropriate.
- Separate network access from DOM presentation when useful. Keep requests bounded, debounce high-frequency search/input, limit timers and large DOM operations. Preserve state across filters, pagination, accessible dialogs and history only when supported. Do not cache private responses in service workers or HTTP caches; verify logout invalidation and rights takedowns.

Illustrative safe GET helper; adapt existing helper instead of adding a competing abstraction. Assumes trusted same-origin endpoint and expected JSON response; no mutation or CSRF bypass is shown:

```javascript
async function loadJson(url, signal) {
  const target = new URL(url, window.location.origin);
  if (target.origin !== window.location.origin || target.username || target.password) {
    throw new Error('Unsupported request target');
  }
  const response = await fetch(target, {
    method: 'GET',
    credentials: 'same-origin',
    headers: { Accept: 'application/json' },
    signal,
    redirect: 'error'
  });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  const type = response.headers.get('content-type') || '';
  if (!type.includes('application/json')) throw new Error('Unexpected response');
  return response.json();
}
// Caller must supply a deadline/cancellation signal and validate the payload schema.
// Use textContent for untrusted display text, and map errors to safe user messages.
```

## 11. API and external providers

`API.md` must describe actual endpoints, methods, authentication, CSRF requirements, ownership, input fields and types, constraints, response/error cases, pagination, idempotency and side effects. Do not enforce a new universal JSON envelope or API prefix if existing clients rely on a different contract. Add versioning or compatibility adapters only for approved changes. HTTP status choices should express the actual outcome: invalid input, authentication required, forbidden, conflict, unsupported type, quota/limit, not found or dependency failure as appropriate. Preserve established redirects and error payloads until migration approved.

- Treat Brevo, R2, optional AI/metadata, analytics and external educational APIs as untrusted independently failing boundaries. Validate outbound destinations, request/response shapes, credentials, timeouts, bytes, quotas and provider errors. Respect provider terms, data minimization and content licenses. Use approved vendor SDKs or existing HTTP wrapper; never disable TLS verification or add insecure fallback URLs.
- Use finite connection/read timeouts and total deadline. Retry only transient, safe/idempotent cases with limited backoff/jitter and applicable Retry-After semantics. Treat an unknown outcome differently from a confirmed failure; reconcile before retrying a mutation. Never retry permanent auth/validation failures in a loop. Bound parallelism and process resources. Avoid cascading provider failure turning an entire library page unavailable when the dependency is optional.
- Existing email and notifications must preserve recipient consent, actual delivery outcome and deduplication. Avoid retry storms, duplicate welcome/digest messages and arbitrary recipient addresses from clients. Confirm cron authentication and endpoint boundary before any exemption/change. No real email, ad request, API billing or provider mutation in tests.
- Keep credentials server-side, scopes least privilege and secret rotation/revocation documented. Never embed admin/API keys, user-specific signed links or private ticket contents into public JS, analytics, cache or logs. Use fake providers and synthetic fixtures.

## 12. Security and privacy in everyday coding

`../SECURITY.md` owns the full threat model and acceptance matrix; this section specifies the engineering habits that enforce it. Never trade a negative security test for a working positive demo.

| Boundary | Required implementation and review |
|---|---|
| Identity | Use existing password hashing/verification services and secure recovery/verification flows; no custom cryptography or hardcoded tokens. Preserve safe migration/rehash compatibility. |
| Authorization | Deny by default where permissions are undefined; check actor, action, object scope and lifecycle state on the server. Support-only staff cannot access Admin Studio by typing an endpoint. |
| Sessions | Preserve configured expiry, revocation, secure cookies and CSRF; invalidate appropriately after password/permission/lifecycle changes. Do not expose session secrets to browser JS. |
| Request limits | Bound field sizes, numeric ranges, upload size, processing time, expensive queries and repeated actions. Use existing shared rate-limit controls, not an unverified per-process counter. |
| Injection | Parameterize queries; preserve Jinja escaping; avoid unsafe HTML, command shell interpolation, untrusted deserialization and path construction. Avoid shell execution for user content. |
| Storage | Use generated object keys, private staging and verified authorization before delivery/publication. Avoid client-controlled bucket or signed-URL lifetime. |
| Privacy | Minimize collected data; keep private account/ticket/learning information out of public responses, browser caches and analytics. Enforce consent and applicable deletion/retention rules. |
| Configuration | Read credentials from approved secure configuration, reject insecure required-config fallback and preserve TLS validation. No production debug, permissive credentialed CORS or default administrative account. |
| Logging | Record safe event codes/outcomes and correlation identifiers; redact credentials, tokens, signed URLs, private messages and unnecessary personal data. |
| Staff operations | Require revalidated authority where material, correct state/ownership, appropriate confirmation and audit trail for approvals, deletion and access changes. |

A UI change cannot grant a permission or remove an authorization check. For changed staff operations, test anonymous, normal reader, support-only, appropriately authorized admin and object-scope differences as applicable using the actual RBAC model. Do not invent a role or claim a specific staff capability based on its display name. Use `RBAC.md` after local verification. Role navigation is for usability; backend enforcement is mandatory.

**Risky deletion example (behavior contract, not a new endpoint):**

1. Confirm actual route, deletion policy, related data, request method, CSRF and actor permission. Verify whether the existing action is reversible, scheduled or permanent, and whether a legal hold applies.
2. Validate target identifier and status on the server, guard concurrent changes and execute the reviewed state transition atomically as supported by the existing database.
3. Preserve referential integrity and capture safe audit information. For external object deletion, reconcile DB and storage with retryable recovery; protect shared references. Do not remove a shared file because one user deletes a library association.
4. Return an accurate result with the original UI contract. A pending deletion is not a completed physical deletion. UI confirmation must reflect actual state and may not claim success from a click alone.
5. Test forbidden, CSRF, already-deleted, stale/concurrent state, dependent record, DB failure, object-store failure and retry paths in an isolated environment. In particular, reproduce the founder-reported Admin book/review deletion issues rather than changing authorization to make the button work.

## 13. PDF, uploaded media, content and learning boundaries

Use actual helpers (`pdf_delivery.py`, `document_intelligence.py`, upload-related routes/scripts) after inspecting their callers. Uploaded files are hostile inputs even when a contributor is authenticated. Follow content rights and publication requirements in `CONTENT_POLICY.md` as well as storage/security policy. A `.pdf` filename or a valid PDF header alone does not prove safety or legal permission.

- Validate size and supported format using server-observed bytes/format and independent limits. Do not trust browser MIME or client metadata. Use safe generated upload keys and presentation filenames; no filesystem traversal or arbitrary object keys. Process malformed, encrypted and oversized files according to approved rules; bound CPU, memory, temporary disk and parsing time. Use isolated processing for risky document operations, not unbounded parsing in web requests. Do not allow execution of embedded or extracted code.
- Private staging and publication approval are distinct from availability in the UI. Enforce visibility and copyright/rights state on read, preview, download, search, metadata, thumbnails and caches. Use the existing authorized delivery mechanism, appropriate response headers, range semantics and signed URL expiry. Do not expose private originals in public CDN cache or allow client-supplied signed URLs to override authorization.
- Document parsing and metadata extraction may fail independently of upload. Validate inferred fields, retain user correction and reviewed provenance where applicable. Never treat AI/provider-generated summaries, titles or license claims as verified permissions. Clean up temp resources on failure; preserve evidence without retaining excessive private data.
- Use shared content models/catalog and practice engines. Do not fork a second account system, standalone assessment portal or duplicated question bank. When Synapse is authorized, reuse existing Learning Hubs and practice paths after auditing compatibility. Server calculates authoritative score from validated immutable attempt/question version or equivalent approved snapshot; enforce attempt ownership, deadlines, repeat-submission safety, question/answer disclosure policy, underlying licenses and honest progress metrics.
- Educational code snippets and new lessons must be checked for correctness, accessibility, accurate attribution, clear difficulty and safe examples. Avoid presenting machine-generated or scraped material as reviewed original content. CodeLab, if explicitly approved, requires isolated untrusted execution with constrained resources, filesystem/network access, secrets and cleanup; never run learner code directly on the Flask application host. AI/adaptive features require separate approved boundaries and privacy/cost/quality tests.

## 14. Configuration, dependencies and tooling

Before installing anything, inspect `requirements.txt`, import graph, runtime pin and deployment command, existing test runner, format/lint/type configurations, license notices and lock strategy. Do not conflate local `.venv` with deployed Python; account for supported Windows development and verified Linux hosting where applicable. No mandatory new library, Ruff, Black, mypy, ESLint, Prettier, TypeScript, Poetry, uv conversion, Docker or CI framework is mandated here. Use the currently configured tools; new tooling may be proposed only with a concrete benefit, compatibility/security/license review and approval.

- Add or upgrade a dependency only if existing code and standard library are insufficient or the change resolves an approved maintenance/security need. Document why, versions, transitive changes, maintenance, licenses, vulnerability exposure, runtime compatibility, installation/test process and rollback. Prefer narrowly scoped dependency changes. Pin according to the actual reproducibility strategy; avoid unbounded `latest` or security downgrade. Do not blindly regenerate a dependency file from an unrelated workstation.
- Configuration names, parsing, validation, environment defaults and required conditions must be documented. Use explicit boolean parsing rather than `bool("false")`; validate numeric limits; handle missing secrets as configuration failures when required. Fail closed for privileged capabilities and avoid including config values in diagnostic output. A missing optional provider should fail gracefully, not create a permissive auth/rights fallback.
- Keep development/test/staging/production targets distinct. Tests must use synthetic accounts, mock providers and isolated DB/bucket destinations; never default to production. Guard scripts and maintenance tasks with explicit environment validation, dry-run/preview for mutations, bounded scope, logs and recovery. A worktree alone is not environment isolation. No secrets in command history, screenshots, example configs, fixture files or commit messages.
- Track source and intentional assets rather than local environments, generated evidence, raw dumps, user documents or credentials. Preserve existing ignored files and local data; changes to `.gitignore` do not remove historical tracked secrets. Report potential exposures privately for authorized containment and rotation; do not automatically rewrite Git history.

## 15. Performance, reliability and international readiness

Measure the affected path before and after change when material. Record viewport/device/network, dataset, revision, warm/cold cache and tool. Do not promise a performance percentage or traffic capacity without measured evidence. Targets in `MASTER_PROMPT.md` and layout specifications govern: field Core Web Vitals at p75 should aim for LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1. Local lab checks are diagnostic, not proof of field performance. Protect security and content fidelity; never remove controls or fake metrics to obtain a faster score.

- Bound DB queries, page size, file streams, external calls and expensive computations. Measure query counts and execution plans; avoid avoidable repeated data reads and global caches that leak user-specific state. Cache keys, expiry, user/role scope, mutation invalidation and content takedown must be verified. Use streaming for authorized large documents if consistent with existing delivery design; do not load entire large PDFs unnecessarily.
- Keep browser JS/CSS payloads and DOM size reasonable. Avoid duplicate listeners, repeated expensive layout reads/writes, needless polling and large animations. Lazy-load appropriate below-fold media, reserve image dimensions and prioritize true above-fold content. Preserve approved accessibility and loader states. Do not add fonts/icons or external scripts solely for decoration.
- Target WCAG 2.2 AA, including keyboard access, visible focus, contrast, meaningful labels/errors and reflow. Test with actual content in both themes. Avoid hiding content at narrow width or assuming a passing automated scan proves conformance. Provide accessible alternatives for charts and content where feasible. Use English-first international-ready strings, Unicode, locale-sensitive display and logical CSS; do not hardcode date/number formats as universal. Introduce reviewed translations or RTL changes only in approved scope.
- Preserve public canonical URLs, metadata, structured data, sitemap, robots behavior, correct HTTP status and meaningful server-rendered content. Do not use robots/noindex as access control. Avoid leaking private content into public HTML metadata or sitemaps. Use genuine metrics/ratings only and preserve redirect mappings for explicitly authorized URL changes.
- Ads must remain absent from protected/unsuitable areas specified in `BUSINESS_MODEL.md`: auth, active assessments, reader by default, admin/support and CodeLab. Do not block education when a user denies consent, blocks ads or a provider fails. No fake impressions or clicks and no new paid feature flows. Any live monetization change requires separate approval and compliance checks.

## 16. Automated tests and regression standards

Use `TESTING.md` after Codex records the actual runner, test settings and commands. Existing 78 Python test files are useful starting points, not proof of coverage. Do not create a duplicate test framework or force full conversion to Pytest/unittest. Discover fixtures and provider mocks before import, especially if importing `app.py` connects to external services. Never run a test or preview that could write production data or send real email.

| Layer | New/changed code expectation |
|---|---|
| Unit | Domain states, input boundaries, pure calculations, parsing and error mapping; relevant exceptions and missing values |
| Integration | Request method/response contract, authentication, authorization/ownership, CSRF, data persistence, transaction rollback, side effects, provider mocks |
| Browser/E2E | Real UI action and backend result; keyboard, responsive widths, themes; meaningful pending/error/retry/empty states |
| Regression | Bug reproduced with a test that fails for the intended reason; verify fix, nearby workflows and denied paths |
| Security | Injection attempts, ID swap, role escalation, invalid state/expired session, unsafe files, cache isolation and limits as relevant |
| Data/concurrency | Duplicate submissions, stale states, competing changes, provider failures, idempotency and recovery |
| Visual/accessibility | Approved reference ID, screenshot before/after, contrast, zoom/reflow, reduced motion, focus and accessible feedback |
| Performance | Measured query/payload/latency impact, baseline and representative dataset; report measurement limitations |

Follow existing test naming/discovery; use deterministic synthetic fixtures, controlled clock/timezone/random inputs where needed and isolated temporary resources. Avoid hardcoded sleeps, dependence on network or ordering, broad mocks that hide integration defects and shared state leaking between cases. Assert meaningful user-visible behavior and durable outcomes rather than internal implementation trivia. Test failure paths as carefully as success. For security-sensitive operations assert unauthorized actions did not alter state or trigger external effects. Fix flaky tests by establishing the actual cause, not simply rerunning until green.

Example standalone unit-test semantics for the illustrative helper in §5.1 (not existing tests and not a runner migration):

```python
import unittest


class PageLimitExamples(unittest.TestCase):
    def test_accepts_default_and_boundaries(self):
        self.assertEqual(normalize_page_limit(None), 20)
        self.assertEqual(normalize_page_limit("1"), 1)
        self.assertEqual(normalize_page_limit("100"), 100)

    def test_rejects_invalid_or_unbounded_input(self):
        for value in ("", "0", "101", "-1", "1.5", "9" * 1000, "abc"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_page_limit(value)
```

The example uses the standard library only and expects the illustrative function to be in scope. It is not an instruction to adopt unittest; use the existing repository framework and import actual source in real tests. Preserve test assertions during implementation unless expected behavior was deliberately approved to change. Never skip, xfail or weaken a regression to get a passing report. If minimum verification cannot run, use `NOT_RUN`/`BLOCKED` with exact reason and treat impacted critical gates as blocked. Baseline failures and new failures must be separately identified.

## 17. Code review and implementation protocol

1. **Understand:** confirm actual root/worktree, branch, revision, dirty changes, task scope, exclusions and applicable documents. Load only relevant sections after the master policy; do not repeatedly rescan every image or full repository.
2. **Inspect:** find definitions, usages, routes, callers, templates, JS events, styles, relevant DB state/constraints and tests. Use targeted symbol search or an available up-to-date repository graph. Treat graph results as advisory and confirm against source. For a rename/deletion inspect dynamic template and JS references as well.
3. **Plan:** describe minimum change, affected files/behavior, security/privacy/data risks, tests and rollback. Differentiate an authorized local implementation from read-only audit. Obtain explicit approval for material architecture/schema/permission/dependency changes, destructive operations, worktree/branch/commit changes outside scope, merge, push, deploy and production writes. Do not interrupt approved reversible work with redundant approvals.
4. **Protect:** preserve unrelated dirty files and user changes. Confirm test isolation before execution. Capture reproducible baseline checks where safe. No secrets or raw user records in test reports.
5. **Implement:** make small cohesive changes, reuse shared code and preserve contracts. Avoid unrelated style churn. Validate intermediate states and failures. Keep disabled/incomplete functionality honestly represented; no fake working controls.
6. **Verify:** run scoped tests and broader impacted regression, review security/data/UI changes and `git diff`. Use actual screenshots/keyboard/browser evidence for affected pages. Check migration and recovery evidence where relevant. Repeat after fixes.
7. **Document:** update affected canonical docs and verified decisions, record unresolved conflicts and follow-ups. Do not mark a phase/release complete from the presence of files or an unrun test. Provide remaining risks and authorization needed.

Review findings should identify severity, source file/line or symbol, observed behavior, reproducible scenario, expected contract, impact, narrow recommendation and test. Prioritize exploitable security and data integrity issues over visual/style preferences. Do not declare a vulnerability without evidence; label suspected issues and verification needs. Keep sensitive findings in an appropriate private report.

## 18. Git, worktrees and scripts

Use the user's existing worktree workflow to protect ongoing redesign. The following commands are read-only with respect to versioned source, assuming Git is available; run only in the intended repository. Inspect before interpreting output and redact sensitive paths/data when sharing. These commands are examples for the local Codex session, not commands executed here.

```powershell
# Run from the verified intended worktree, not a guessed project path.
git rev-parse --show-toplevel
git status --short --branch
git worktree list
git rev-parse --short HEAD
git diff --stat
git diff --cached --stat
git diff --check
git diff --cached --check
```

- Keep change sets small enough to review. A commit should represent a coherent reviewed purpose. Proposed commit style, if no local convention exists: `fix(library): preserve approval state on retry` or `docs(coding): define secure query conventions`. Do not include secrets, raw user data or unrelated work in commit messages/diffs. Do not commit, push, merge or open production operations without authorization within the agreed scope.
- Inspect untracked and staged files; `git diff --check` alone does not test code or security. Never automatically run `git reset --hard`, `git clean -fd`, stash/reset user changes, force push, destructive rebase or remove a worktree. A Git worktree shares repository history and may share external data services; it is not a backup. For an approved merge, verify source/target branches, outstanding changes, conflicts, tests and recovery.
- Scripts in `scripts/`, `tools/` or root maintenance files must use explicit input and environment checks, predictable exit codes and bounded execution. Avoid hardcoded local paths and implicit production configuration. New mutating scripts need dry-run or equivalent safe preview, idempotent/recoverable operation, approved scope, redacted logs and independent postcondition verification. Preview commands must not silently perform writes.
- Do not enable lint fixes, automated dependency updates, format-all, or migration execution as a side effect of general QA. CI should use existing safe configuration, pinned reviewed dependencies/actions as applicable, least-privilege credentials and isolated test resources. Production release remains separately approved with evidence and rollback.

## 19. Coding quality gate checklist

Use these IDs in PR reviews and Codex handoffs. Apply all relevant items; mark `PASS`, `FAIL`, `NOT_RUN`, `BLOCKED` or `NOT_APPLICABLE` with evidence/reason. These are acceptance checks, not executed test cases. A critical security or integrity failure blocks the affected release. Do not assign a PASS solely from reading documentation.

| ID | Requirement / expected evidence |
|---|---|
| CS-01 | Correct worktree, branch, revision and scoped task verified; unrelated changes preserved. |
| CS-02 | Applicable canonical docs read; meaningful requirement conflicts recorded. |
| CS-03 | Actual implementation, usages/callers, dependencies and impacted tests inspected. |
| CS-04 | Small compatible diff, no unauthorized architecture/package/runtime or folder changes. |
| CS-05 | Naming, imports, formatting and comments follow local conventions; no mass churn. |
| CS-06 | Public interfaces, endpoints, response shapes and template/JS hooks preserved or approved migration recorded. |
| CS-07 | Clear module boundaries, no new import cycles, hidden import writes or cross-user global state. |
| CS-08 | Expected exceptions handled accurately, resources closed, sensitive errors redacted. |
| CS-09 | Validated bounded inputs, correct request methods and safe redirects. |
| CS-10 | Server-side identity, RBAC and object-level checks; allowed and denied tests. |
| CS-11 | CSRF, session/recovery/password protections retained; no insecure config fallback. |
| CS-12 | SQL parameters used; identifiers allowlisted; injection regression verified. |
| CS-13 | Transactions preserve invariants, rollback, cleanup and concurrency/deduplication behavior. |
| CS-14 | Migrations immutable or approved new migration with isolated test and recovery. |
| CS-15 | Upload/storage/delivery authorization, bounds and rights policy preserved. |
| CS-16 | Jinja escaping and safe DOM rendering preserved; no untrusted markup execution. |
| CS-17 | Frontend controls reflect real pending/success/error state and handle stale network responses. |
| CS-18 | Existing token/component/layout system and approved reference states preserved. |
| CS-19 | Responsive, keyboard, contrast, focus, reflow and theme checks appropriate to diff. |
| CS-20 | Integration timeout, retry, quota and failure behavior tested; no production provider calls. |
| CS-21 | Sensitive data/secret/config values absent from code, logs, test fixtures and public caches. |
| CS-22 | Relevant performance/SEO contracts and genuine data preserved; no misleading metrics. |
| CS-23 | Ads-only model, educational integrity and content constraints preserved. |
| CS-24 | Reproducible baseline and targeted test commands/results recorded; failures not hidden. |
| CS-25 | Relevant integration/negative-path/regression evidence recorded, or blocker explained. |
| CS-26 | Visual before/after evidence and reference IDs for mapped UI changes. |
| CS-27 | Dependency/tooling, license, deployment or schema impact reviewed as applicable. |
| CS-28 | Final staged/unstaged diff review and recovery path; no unapproved commit/merge or deployment. |
| CS-29 | Relevant canonical documentation and decisions updated without duplicating or inventing facts. |
| CS-30 | Honest final report distinguishes completed, verified, unverified and blocked work. |

### Verification record template

```text
Task / Phase / Reference IDs:
Root/worktree / Branch / Revision:
Authorized scope and excluded operations:
Environment classification (isolated test / dev / staging / prod):
Baseline checks and known failures:
Changed files / Contract and data impact:
Check ID / Exact command or manual scenario:
Working directory / Timestamp / Exit code:
Result (PASS/FAIL/NOT_RUN/BLOCKED/NOT_APPLICABLE):
Counts, duration and artifact path when available:
New failures vs baseline / Limitations:
Rollback / Remaining blockers / Approval needed:
```

Do not attach raw credentials or production records as evidence. Record `NOT_RUN` if the command was not executed. A screenshot shows visible rendering, not successful mutation or authorization. An offline code review does not certify production security, accessibility, performance or business compliance.

## 20. Seven-day sprint enforcement and local reconciliation

The dated sprint below is historical. Use the [current sequence](PHASES.md#current-execution-order--2-december-2026-pkt). Apply existing patterns to the approved scope and document security, schema and permission decisions before implementation.

Align with `PHASES.md` (20–26 November 2026 target). This standard does not expand the approved sprint scope or imply delivery of all 22 phases. Day 1: verify actual toolchain, style and runner while establishing baseline. Days 2–3: apply relevant coding and UI standards only to approved public/staff redesign slices; preserve old behavior and protect the Python learning interface. Day 4: focus regression/security/data/content controls. Day 5: document real commands, local coding conventions and exceptions alongside other technical docs. Day 6: only if prerequisite gates pass and scope is approved, use these standards for a small Synapse integration slice without duplicating practice/account systems. Day 7: freeze, verify remaining critical checks, obtain founder release decision. Defer new tooling and broad refactors to a separately reviewed task.

Codex must fill or reference the following verified local facts during the documentation audit, without changing source or installing tooling as part of a read-only task:

| Item | Initial status / evidence to obtain |
|---|---|
| Supported Python interpreter/version and deployed runtime | Unverified; compare local interpreter, dependency/hosting configuration and authorized deployment metadata. |
| Actual Flask/Jinja and connector versions | Unverified; inspect manifest/current safe environment and imports. |
| Existing formatting rules/line lengths/quotes/encoding | Unverified; inspect representative files and configuration, record patterns rather than rewriting. |
| Actual lint/type/formatter configuration | Unverified; inventory tracked tools/scripts; no new tool automatically. |
| DB-API driver, paramstyle and transaction/pool conventions | Unverified; inspect connection helpers and migration docs. |
| Shared auth, CSRF and RBAC helpers | Unverified; trace actual server call paths and negative tests. |
| App startup/import side effects | Unverified; inspect before running any app/test command. |
| CSS token naming, load order and JS script conventions | Unverified; inspect base templates and rendered pages. |
| Test framework, runner, fixture setup, safe commands | Unverified; inspect existing suite before execution. |
| CI, release and recovery checks | Unverified; record in `TESTING.md` / `DEPLOYMENT.md` / `DISASTER_RECOVERY.md`. |
| Source deviations and legacy exceptions | Unverified; record exact source references, risk and prioritized remediation proposals. |

For any existing noncompliance, separate `observed legacy convention`, `confirmed defect`, `risk requiring verification` and `proposed improvement`. Do not perform unrelated source edits simply to enforce a preferred naming style. Record the rationale and testing plan for any approved exception; do not grant exceptions to required safety or authorization controls.

## 21. Copy-ready Codex prompt — local standards audit

> Read root `AGENTS.md`, relevant sections of `docs/MASTER_PROMPT.md` and `docs/CODING_STANDARDS.md`. Treat this as a read-only source audit with documentation edits only to `docs/CODING_STANDARDS.md`, unless I explicitly approve additional files. Verify the correct existing DocoDive worktree, branch, revision and dirty changes. Inspect representative actual Python/Flask routes, account/student/staff modules, SQL/data helpers, migrations, Jinja templates, CSS token/load order, JS scripts, requirements, config key names, existing tests and safe scripts. Confirm actual toolchain, supported runtimes, naming/formatting conventions, DB driver/paramstyle and transaction ownership, error/authorization helpers, test runner and current deviations. Reference exact source paths/symbols/configuration names; never print secret values, raw dumps or user data. Do not install packages, mass-format, rename, restructure, execute production commands, run unverified tests or modify application code. Preserve the existing stack, current approved 43-reference UI, all working functionality and ads-only business model. Mark `VERIFIED`, `UNVERIFIED`, `PROPOSED` and `CONFLICT` clearly. Update the local reconciliation section with evidence and narrowly prioritized fixes, not invented facts. Report blockers, actual checks performed, suggested next steps and approval boundaries. Keep context consumption bounded; do not scan irrelevant binaries or repeat the entire PRD.

## 22. Standards and source register

Project evidence inspected for this draft: owner-supplied 19 November 2026 directory listing; recovered `AGENTS.md`, `MASTER_PROMPT.md`, relevant `PHASES.md` and `SECURITY.md` sections. Supporting product/design rules are inherited from the existing project specification set. Source contents of Python/SQL/templates and deployed runtime were not available in this drafting session. No actual repository audit, dependency scan, application launch or production test was performed. Proposed formatting conventions and illustrative code require local reconciliation.

External authoritative references checked for the relevant engineering guidance (20 November 2026 PKT; verify against the installed supported versions before applying APIs):

- [PEP 8 — Python style guide](https://peps.python.org/pep-0008/) and [PEP 257 — docstrings](https://peps.python.org/pep-0257/): naming, layout and comments; existing project consistency matters.
- [PEP 249 — Python DB-API 2.0](https://peps.python.org/pep-0249/): connector parameter styles, cursor/connection contracts and exceptions.
- [Flask security considerations](https://flask.palletsprojects.com/en/stable/web-security/) and [Flask testing documentation](https://flask.palletsprojects.com/en/stable/testing/): request/resource boundaries, rendering safety and test facilities. The upstream test example is not a mandate to migrate frameworks.
- [TiDB transaction overview](https://docs.pingcap.com/tidb/stable/transaction-overview/): TiDB transaction behavior; confirm actual deployed service and mode rather than assuming MySQL identity.
- [MySQL deadlock handling](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks-handling.html): general transaction design guidance for compatible systems; TiDB's actual documented behavior takes precedence.
- [MDN — Using Fetch](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch) and [MDN — innerHTML](https://developer.mozilla.org/en-US/docs/Web/API/Element/innerHTML): network outcomes and safe DOM boundaries.
- [W3C — WCAG 2.2](https://www.w3.org/TR/WCAG22/): accessibility acceptance target and criteria.

Use `SECURITY.md`, `CONTENT_POLICY.md`, `BUSINESS_MODEL.md` and the master policy for the broader official security, privacy, provider, copyright and monetization source registers. These references do not assert current compliance or production certification.

**Founder decision:** review and approve this draft, then let Codex reconcile it with actual local conventions. Adoption of new tooling, a large-scale formatting/refactor, dependency or architecture migration, schema change and production release all remain separately scoped and approved. No application code or database was changed when preparing this file.
