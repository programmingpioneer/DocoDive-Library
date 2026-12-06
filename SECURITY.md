# DocoDive — Application Security & Operational Protection Policy

## Proposed assessment and verified-activity threat controls

Enforce owner checks on every attempt, result, progress and receipt. Issue only assigned question/option IDs and public prompt content. Keep answer keys out of attempt HTML, JSON, public assets and logs. Validate server time and enforce CSRF, attempt limits and server-calculated grading. Serialize answer revision, submit, expiry and account restriction. Reuse committed validated source identities, server timestamps, unique credit keys and recent account/privacy checks for reward and rank writes. Review abandoned attempts, malformed payloads, authorization denial, delayed/replayed delivery, stale snapshots, approved correction and recoverable failures as separate acceptance cases. No learner code runs in the application process. [OWASP ASVS](https://owasp.org/projects/asvs/)

**Version:** 1.0 · 20 November 2026 (PKT)\
**Status:** Founder-review policy draft; implementation and production verification pending.\
**Owner:** DocoDive founder / ProgrammingPioneer.\
**Canonical location:** repository root `SECURITY.md`.\
**Scope:** Existing DocoDive web application, public and reader experiences, Admin Studio, Official Support, infrastructure and third-party integrations; future Synapse, analytics, CodeLab and AI only when separately approved.\
**Companion documents:** `AGENTS.md`, `docs/MASTER_PROMPT.md`, `docs/PRD.md`, `docs/PHASES.md`, `docs/DESIGN_SYSTEM.md`, `docs/LAYOUT.md`, `docs/CONTENT_POLICY.md`, `docs/BUSINESS_MODEL.md`; technical evidence to be maintained in `docs/RBAC.md`, `docs/DATABASE.md`, `docs/API.md`, `docs/TESTING.md`, `docs/PRIVACY_COMPLIANCE.md`, `docs/DEPLOYMENT.md`, `docs/DISASTER_RECOVERY.md` and `docs/MEMORY.md` as available.

> **Operating rule:** This is a security requirements and verification specification, not a penetration-test report, certification, guarantee, or permission to change production. MUST denotes a proposed mandatory release requirement on approval. SHOULD denotes a recommended control requiring documented disposition. Unknown implementation is never a pass. No live testing, migrations, credential rotation, destructive remediation or deployment is authorized by this document alone.

## 1. Security constitution

**A01/S04 local verification, 28 November 2026 PKT.** The reference correction uses existing credential, OTP, session and role services. Studio's resend error now renders a form that still posts the current OTP to the dedicated verification route with CSRF. Support's new-code link uses the existing credential check and server cooldown. Local disposable fixtures checked verification success and failure, cooldown, role and session boundaries, request protection and Reader recovery. Browser evidence contains blank password and verification fields. Production gate evidence still requires authorized staging and real test-inbox delivery. See the current [execution ledger](docs/MEMORY.md).

DocoDive exists to enable free learning with ads-only revenue. Security shall protect learners, staff, content creators, educational integrity, and the founder's sustainable operations. No feature, deadline, advertisement, design preference, SEO target or AI-generated suggestion justifies bypassing access controls or handling personal information irresponsibly. Preserve the current stack and data. Prefer a narrow verified fix over a replacement system.

- Confidentiality: protect accounts, private activity, tickets, moderation records, credentials, backups and unreleased content.
- Integrity: protect roles, rights records, books, reviews, progress, scores, notifications, operational metrics and audit evidence.
- Availability: bound expensive operations, recover safely and preserve free learning under failure.
- Accountability: identify authorized actors, record security-sensitive changes, and maintain a traceable release decision.
- Accessibility: security flows must support keyboard navigation, readable guidance, assistive technology, password managers and legitimate account recovery; no inaccessible challenge as the only route.

Authority follows safety/legal/access constraints, current explicit founder authorization, applicable `AGENTS.md`/master policy, approved product and architecture, phases and design, then relevant specialist documents and memory. Actual code/config/tests establish current facts. Conflicts are recorded and resolved, not concealed. Security requirements are not relaxed by a mockup or a proposed PRD API.

### 1.1 Standards and limits

Use OWASP ASVS 5.0.0 as the pinned assessment baseline. Target applicable Level 1 controls across the application and progressively assess the complete applicable Level 2 set for the product, prioritizing staff, identity, private data and publication. Maintain explicit requirement-by-requirement mapping; a subset of ASVS does not constitute a Level 2 claim. Use OWASP Top 10:2025 for risk awareness, not as a complete test suite. Use NIST SP 800-63B-4 as identity guidance and NIST SP 800-61r3 for incident response proportional to a small independent product. See section 25 for sources. No regulatory compliance or official certification is asserted.

### A02 Studio dashboard local verification

- The dashboard, totals API and chart API require a current Studio session and return private, no-store responses. The same authorization applies when called directly. The Support grant count is available to the owner only.
- The totals API exposes aggregate counts, a bounded catalogue list, the current administrator's latest retained sign-in time, and a bounded list of committed book workflow events. Audit actor names use current usernames when available. The payload omits addresses, session IDs, notes, and PDF or storage credentials. Recent covers use a same-origin route with separate publication and access checks.
- Dashboard activity shares the A15 daily rollup. It excludes deleted identities and reports download-link initiations. It uses existing activity records and adds no tracking. Local fixture checks do not verify TLS, edge caching, live mail or deployed storage permissions.

### S01 Official Support inbox local verification

- The inbox and reply route require an active Support session. The existing request guard, CSRF and rate limit apply. The reply transaction rechecks the role and requires an available, published book for book-linked replies, including retry requests. The Support inbox accepts root book questions. General reviews remain supported.
- Reply text is plain text and rendered through Jinja escaping. The display uses the public profile identity for the current Official account. The latest committed audit binds the real staff actor to the recorded public account. Older public authorship is retained without awarding a current badge.
- Native form submissions display reply history after a successful commit. A failed database write preserves the draft and idempotency key for retry. The existing atomic audit and suggestion mail outbox remain in the same transaction. The inbox exposes bounded records and linked ticket titles/statuses. Ticket notes, reader email addresses, internal actor IDs and request keys from audit history are excluded.
- Local fixture verification covers access denial, rollback and repeated submissions. Deployed TiDB lock behavior, query plans and real email delivery remain release evidence requirements.

### S02 Help Content local verification

- The Support dashboard and editor use the current Support-session guard, CSRF and bounded posts. Reads show the current revision to its author and the exact live revision to eligible teammates. Searches, filters and counts use that same visibility scope.
- Save and submit recheck the server-side Support role under the existing transaction. A changed revision from a stale form is rejected. Draft/submit records commit with their audit events and exact retries do not add another revision or event. In-app notification behavior remains post-commit.
- Support cannot approve, reject or publish. The existing A08 review workflow and public live pointer remain the authority. Plain text is escaped in the editor, preview and public Help Center. Stored links in content remain text.
- Isolated tests verified rollback, competing draft writes and preservation of the live version during later pending and rejected revisions. Staging TiDB transaction behavior, delivery and caching remain open.

### S03 My Official Replies local verification

- The existing Support guard requires a current session and Support role. List, selection, search and counts scope by the recorded actor, persisted reply and available public source. Private copied links use the same owner-scoped endpoint. The view displays the recorded public author's identity and uses the current A12 badge only for the current verified representative.
- CSRF and bounded form size apply to Support mutations. The existing shared mutation service rechecks the actor and permitted role under lock, confirms the source relationship, and requires a published book for book-linked replies. A form revision verifier rejects stale edits or deletes. Retries with already saved text are no-ops. Updates and audit events remain atomic. A duplicate delete has no additional audit effect.
- The view escapes reader and reply text and excludes contact addresses, internal ticket notes and reply request keys. Read and write errors use privacy-safe copy. Local disposable SQLite tests covered rollback and retries. TiDB locking, deployed caching and assistive-technology checks remain release evidence requirements.

### S05 Official Support Reports local verification

- Reports and aggregate CSV require the existing active Support session and role and return private, no-store responses. The reporting routes are read-only. Ticket drilldown relies on the existing S06 authorization and preserves Studio-only removal decisions. Input is allowlisted or uses literal parameterized search, and ticket titles are escaped.
- The report limits dates to 7, 30 or 90 UTC days and activity pages to five tickets. The assignment selector uses the signed-in actor or the existing unassigned state. CSV contains fixed metric names, bounded dates, scope labels and aggregate counts. It excludes ticket or article text, identities, private audit notes and record IDs.
- The reader rollup excludes removed identities and the Official account through the existing aggregate query. The Help metric uses only the current published pointer. A recorded resolution is counted once per eligible ticket. Missing workflow sources are shown as unavailable. Disposable SQLite and browser tests cover scopes, privacy, persisted ticket decisions and retries. Deployed TiDB query plans and retention verification remain open.

### S07 Official Support Overview local verification

- Both the overview and mixed inbox preview use the existing active Support session guard. Staff-specific ticket titles come from the current assignee and own reply counts come from committed audit rows keyed to the actor. The shared navigation preserves authorization for the existing dual-role switch and routes Support operations through the current surfaces.
- Preview records use the S01 visibility predicates and bounded excerpts. Unapproved book discussions and reviews stay out of the preview. The Help figure follows the exact live revision pointer. Read-only aggregates reuse S05 and A15/A02 definitions, with the current Official account and removed identities excluded from signed-in activity. Private ticket notes and reader email addresses stay outside the overview.
- SQL values are parameterized. An unavailable read returns a scoped message while other authorized panels remain available. The shared shell keeps native filters and links, a skip target, named destinations and keyboard focus behavior. SQLite and Edge results leave TiDB query plans, assistive technology and physical device checks open.

## 2. Repository evidence and unknowns

The owner-supplied directory inventory dated 19 November 2026 was inspected for filenames only, not contents. The existing engineering documents describe Flask/Jinja, TiDB/MySQL, Cloudflare R2 and email integrations. Confirm installed packages, exact deployment topology, provider settings, actual data flows and active worktree before implementing controls. Existing project code is not included in this assessment beyond that inventory; documented control intent is not evidence that a control works.

| Evidence from inventory | Security inspection starting point | What remains unknown |
|---|---|---|
| `app.py`, `requirements.txt`, `procfile` | App setup, route map, WSGI runtime, dependencies | Versions, proxy, middleware, config and actual hosting |
| `account_routes.py`, `account_store.py`, `account_lifecycle.py`, `reader_signup.py`, `reader_settings.py`, `password_security.py` | Reader identity and recovery | Hash parameters, token lifecycle, session revocation and limits |
| `admin/security.py`, `admin/admin_routes.py`, `admin/studio.py`, `studio_auth.py` | Admin access and destructive actions | Decorator coverage, staff roles, verification/MFA and session boundary |
| `team_workspace.py`, `support_operations.py`, `admin/support_team.py`, `community_staff.py` | Support, permissions and moderation | Actual privileges, isolation and assignment checks |
| `final_upload.py`, `pdf_delivery.py`, `document_intelligence.py` | File processing, publication, delivery | Validation, scanning, bucket policy, URL expiry and cleanup |
| `database_resilience.py`, `db_indexes.sql`, `migrations/`, `run_migration.py` | SQL, schema, races, recovery | Driver settings, deployed schema, grants and migration history |
| `static/js/csrf.js`, `static/js/pdf-reader.js`, `static/sw.js`, `templates/` | Browser-side boundaries | CSRF enforcement, escaping, caching, PDF handling and headers |
| `admin_digest.py`, `email_design.py`, `newsletter_presentation.py`, `notification_text.py` | Email and job boundaries | Sender identity, provider tokens, callback auth and unsubscribe |
| `.env`, `.env.prod`, `backup_docodive_staging.sql`, `slug_backup_prod.json`, `deliverables/`, `tmp/`, `ssl/` | Sensitive-artifact review | Whether tracked or publicly accessible; contents, access, retention and secret exposure |
| `docs/LOCAL_SECURITY_REVIEW_20261113.md`, `docs/SECURITY_SOURCE_REVIEW_2026-11-04.md` | Prior security evidence | Actual findings, fixes, coverage and current applicability |
| `tests/` | Existing regression/security suite | Test runner, safe environment, execution results and coverage |

The directory listing does NOT prove exposed secrets, live vulnerabilities, installed security features, passed tests or currently deployed schema. Do not open or print raw environment values, private backups or user records in agent logs. Redact security findings before attaching screenshots or reports. Review Git tracking/ignore metadata first; tracked or historically leaked credentials require a separate incident response, not merely `.gitignore` changes. Public CA certificates are not inherently secrets; inspect intended use before touching `ssl/`.

## 3. Asset inventory and trust boundaries

### 3.1 Information classification

| Class | Examples | Security requirements |
|---|---|---|
| Public approved | Rights-cleared published book metadata and public resources, deliberately public profile fields | Integrity, abuse prevention, rights verification, controlled public caching |
| Internal | Build metadata, internal operational procedures, non-public aggregate dashboards | Staff need-to-know; avoid public disclosure |
| Confidential | Private reading history, progress, favorites, requests, unpublished uploads, tickets, moderator notes, non-public account details | Object-level access, encryption in transit, private storage and scoped retention |
| Restricted | Password hashes, OTP/reset material, API credentials, session signing keys, database dumps, security logs with sensitive fields, staff recovery material | Strict least privilege, encrypted storage, restricted access, no browser exposure, no logging of secrets, rotation/recovery plan |

Classify actual data fields in the database/API/privacy documentation. Do not make private data public because a mockup includes it. Minimize collection and keep advertising/analytics isolated from restricted and confidential content. Public does not mean unrestricted license or permission to scrape abusively.

### 3.2 Logical trust model (proposed view; verify actual routes and topology)

```mermaid
flowchart LR
  G[Guest or reader browser] --> E[HTTPS edge / hosting proxy]
  A[Admin Studio browser] --> E
  S[Official Support browser] --> E
  E --> F[Existing Flask application]
  F --> I[Identity and authorization checks]
  I --> D[(TiDB data)]
  I --> Q[Private upload and moderation boundary]
  Q --> R[(R2 object storage)]
  I --> R
  F --> P[Approved email and external APIs]
  F --> L[Restricted logs and alerts]
  B[Authorized backup and recovery operator] --> D
  B --> R
```

Trust boundaries: untrusted browser/network → edge; edge → app with verified proxy trust; app → authorization + data; app → file parser and storage; app → external vendor; staff roles → different protected resources; CI/CD and backup operators → environment credentials. Each arrow requires scoped identity, validation and failure handling where applicable. Do not assume current internal service separation from this logical diagram.

### 3.3 Attacker and abuse model

Consider anonymous bot, compromised reader, abusive contributor, malicious or compromised staff, stolen developer credentials, malicious document, untrusted external service, accidental operational mistake and dependency compromise. Distinguish intentional attack from accidental failure; both can cause equivalent harm. Assume all client fields, object IDs, headers, URLs, filenames, file contents, metadata, feedback and AI output are attacker-controlled. Use non-production fixtures for analysis.

## 4. Threat register (STRIDE-style)

The following are plausible scenarios, not confirmed findings. Priority indicates proposed triage urgency if the failure is reproduced. Use CVSS v4.0 where useful, combined with actual reachability, exploitability, data sensitivity and blast radius. Maintain separate observed severity and hypothetical risk.

| ID | Scenario / affected assets | Category | Priority if confirmed | Principal control / tests |
|---|---|---|---|---|
| T01 | Credential stuffing or OTP/reset abuse compromises reader or staff | Spoofing | P0 staff / P1 reader, escalate if broad | Identity limits, strong credentials, MFA, single-use recovery; SEC-03–06 |
| T02 | Forged or stale session, privilege change not revoked | Spoofing/elevation | P0 | Server-verified state, expiry, revocation; SEC-07–09 |
| T03 | Reader accesses another reader's activity, results or settings by changing identifier | Disclosure/elevation | P0 | Per-object checks and isolation; SEC-10 |
| T04 | Support-only account invokes Admin Studio, bulk export or owner grant | Elevation | P0 | Deny-by-default, staff separation; SEC-11–13 |
| T05 | Unauthorized book/review/account deletion or restoration | Tampering | P0 | Scoped transition guards, transaction, audit; SEC-12, SEC-15, SEC-24 |
| T06 | SQL injection through filters, sorting, pagination or input | Tampering/disclosure | P0 | Bound parameters and allowed identifiers; SEC-16 |
| T07 | Stored/reflected/DOM XSS in reviews, PDF metadata, names, tickets or links | Tampering | P0/P1 | Context encoding, safe HTML and CSP; SEC-17 |
| T08 | CSRF on account, moderation or file actions | Tampering | P0/P1 | Token validation, method and origin policy; SEC-15 |
| T09 | Active or malformed PDF/image attacks parser, consumes memory or reaches network | Tampering/DoS | P0 | Private quarantine, scan, bounded isolated processing; SEC-19–21 |
| T10 | Pending/restricted document accessible via R2 direct link, CDN or cache | Disclosure | P0 | Storage/delivery visibility invariant; SEC-22–23 |
| T11 | Shared R2 object incorrectly erased, or DB/object state diverges | Tampering/DoS | P0/P1 | Reference checks, idempotency and reconciliation; SEC-24 |
| T12 | Secrets leaked in Git/logs/archives/browser or CI | Disclosure/elevation | P0 | Least privilege, redaction, scanning, incident procedure; SEC-01–02 |
| T13 | Public or cross-user caching of staff/private response | Disclosure | P0 | Private cache policy and service-worker controls; SEC-26 |
| T14 | SSRF through cover/metadata URL, webhook/retrieval or future AI | Disclosure/elevation | P0/P1 | Destination restrictions, network isolation; SEC-18 |
| T15 | Spoofed/replayed email callback or scheduled job | Tampering | P1/P0 if privileged | Auth, replay prevention, idempotency; SEC-27 |
| T16 | Unbounded queries, uploads, email or AI drain resources | DoS | P1 | Quotas, timeouts, concurrency caps; SEC-28 |
| T17 | Supply-chain compromise or production debug configuration | Elevation | P0 | Dependency review, build pinning, secure runtime; SEC-29–30 |
| T18 | Audit tampering or undisclosed failed privileged operation | Repudiation | P1 | Restricted event log and monitoring; SEC-25, SEC-31 |
| T19 | Ads/analytics leak identifiers, private fields or signed URLs | Disclosure | P0/P1 | Strict placement, consent and payload boundaries; SEC-32 |
| T20 | Backups unprotected or recovery fails after loss | Disclosure/DoS | P0 | Encrypted backups, restore exercise; SEC-33 |
| T21 | Quiz answer tampering, duplicate attempts, leaderboard manipulation | Tampering | P1 | Server scoring and attempt state; SEC-35 |
| T22 | Future user code or AI invokes host resources, tools or privileged data | Elevation/disclosure | P0 | Separate approved isolation; SEC-36–37 |
| T23 | Copyright-disputed document remains actively delivered | Integrity/compliance | P0 for in-scope unlawful delivery | Block delivery, evidence retention and rights workflow; SEC-23, SEC-34 |

## 5. Identity and account lifecycle

### 5.1 Passwords and sign-in

- Use an established adaptive one-way password hashing library. Prefer a reviewed modern algorithm/parameters supported by the actual stack. Inspect existing Werkzeug/custom service wrappers and stored hash format without exporting hashes; retain safe compatibility and rehash on successful login when appropriate. Benchmark costs on actual hosting; no custom crypto, reversible password storage, production plaintext comparison or mass forced reset without approval.
- New or changed password policy target: at least 15 characters for password-only authentication, permit at least 64, allow spaces and password-manager autofill/paste, check common/compromised choices using a privacy-preserving approved method, avoid arbitrary composition and periodic reset rules absent compromise. Do not truncate silently. Confirm current constraints and phase changes safely; no weakening existing stronger validated controls. NIST is guidance, not an assertion of identity assurance compliance. Staff MFA additionally required below.
- Unified, non-enumerating outward responses for login/recovery and appropriate timing behavior; no raw exceptions. Verify email addresses where required; avoid binding a different address without confirmation. Enforce active account lifecycle state on every relevant authorization decision.
- Limit repeated attempts by account and trusted network signal, with bounded cooldowns and optional accessible risk controls. Apply limits across workers where deployed. Do not depend solely on browser controls or permanent account lockouts that an attacker can trigger. Track abuse without invasive fingerprinting.

### 5.2 Verification, recovery and invitations

Reader recovery uses the existing `security_otp` and `security_rate_limits` tables. The recovery code has six cryptographically random digits, a keyed verifier scoped to the challenge, a 10-minute expiry and a five-attempt limit. It is bound to the requesting browser and the stored account email. A successfully delivered replacement supersedes the previous code in that browser. The resend delay and address-per-client quota apply to new mail and do not invalidate another browser's outstanding code. A successful verification consumes the code in the same transaction that creates an inactive, hashed reset credential. The credential becomes active after simulated or real provider acceptance and expires 30 minutes after issuance. The final reset consumes outstanding credentials and revokes sessions in the password update transaction.

The public request has the same status, copy and redirect for eligible, unknown and suppressed addresses. Provider delivery still occurs during the request for eligible addresses, so response timing may differ. The production release gate requires measuring this in an authorized staging environment and addressing material timing differences. Client IP limits also require confirmation of how the trusted ingress supplies the client address. See [Deployment and rollback](docs/DEPLOYMENT.md#password-recovery-configuration-and-staging-checks) for the canonical origin, mail and logging checks.

Generate tokens with a cryptographically secure RNG; purpose-bound, user-bound, finite TTL and single use. Prefer random URL tokens with at least 128 bits of entropy; store verifier hashes rather than raw high-entropy tokens when feasible. Short human-entered codes need stronger attempt limits and safe storage (e.g., keyed verification), limited resend, replay prevention, expiry and atomic consumption. Never log them. Enforce reset and verification flows on the server; do not permit changing another account or elevating roles through token reuse. Use a trusted configured origin to construct links, not untrusted Host or redirect parameters. Reset does not automatically grant staff privileges or bypass MFA. Revoke outstanding tokens/sessions after password reset, account closure or suspected compromise as required. Existing recovery routes must retain working safe behavior during changes.

Staff invites must be actor-authorized and scoped to the expected workspace, email, intended privileges and expiry. Re-check inviter authority and target eligibility on acceptance. Handle expired, revoked and accepted states atomically; no unapproved role inheritance. Re-authenticate high-risk grant and recovery changes. Never treat a public badge or official profile as an auth claim.

### 5.3 Staff protection

Require MFA for production owner/admin/support access before broad staff rollout; prefer phishing-resistant passkeys/security keys with a supported recovery design. A reviewed TOTP option may be appropriate; email verification alone is not equivalent to phishing-resistant MFA and cannot be counted automatically as a second factor. Assess actual current staff OTP workflow before replacing it. Maintain secure recovery methods, offline protected backup codes where supported and no shared accounts. Separate hosting, database, R2, Git and email console identities where practical, enforce MFA there too. Step-up checks for changes to grants, credentials, MFA, exports, destructive actions and service configuration. No silent lockout of the founder: test recovery in isolation before enforcement.

## 6. Sessions, cookies and request authentication

- Use the existing framework's supported session primitives. If Flask's default signed cookie is used, it protects integrity, not confidentiality; do not store passwords, tokens, confidential fields or authoritative long-lived roles in it. Verify role and lifecycle server-side or via a current revocable authorization version. Review whether any session storage changes are needed; no new infrastructure by default.
- Enforce secure HTTPS-only production cookies with `Secure`, `HttpOnly`, appropriate `SameSite` (typically Lax for ordinary first-party sessions), narrow Domain/Path, unique names for truly separate trust contexts where necessary, no sensitive content. Cookie scope is not a substitute for authorization. Verify CSRF even with SameSite enabled.
- Rotate authentication state upon login, privilege changes and recovery. Clear session state safely; for server-side IDs generate new IDs and invalidate old ones. Signed-cookie sessions need explicit revocation or current-state checks where invalidation matters. Test replay after logout, reset, disable, role revocation and staff switch. Do not claim cookie clearing alone invalidates stolen copies.
- Proposed starting targets for approval: staff idle timeout 15–30 minutes, absolute lifetime 8–12 hours; read-only reader session may be longer with documented risk and explicit remember-me handling. Step-up freshness target 5–10 minutes for sensitive actions. Measure effects on long reading sessions and accessibility. These are suggested values, not actual config or guarantees.
- Apply CSRF to all browser-cookie-authenticated mutations, including login/logout where applicable, AJAX, JSON, upload, bulk actions, invitations and deletion. GET/HEAD must not mutate protected business state. Include valid per-session token verification and appropriate origin checks; no broad exemption or client-only CSRF check. Machine-authenticated job/callback routes require independently reviewed scoped credentials, replay limits and idempotency, not ambient cookies. Validate incoming Content-Type and request shape. Preserve existing `static/js/csrf.js` integration only after verifying backend behavior.

## 7. Authorization and staff boundaries

Deny by default. Derive actual route-level and object-level permissions into `docs/RBAC.md`; the following is expected policy, not confirmed role names. A valid session establishes identity, not permission to act on any record. Enforce both read and write boundaries including JSON, exports, downloads, previews, totals, filters, background jobs and indirect references. Use DB query predicates scoped to authorized actor/assignment as appropriate, not merely a UI filter or an unguessable ID.

| Action | Guest | Reader / contributor | Support-only | Admin (scoped) | Owner (scoped) |
|---|---|---|---|---|---|
| Read cleared public catalogue | Allow | Allow | Allow as public | Allow | Allow |
| Edit reader account/private activity | Deny | Own only | Deny unless separately approved constrained support action | Explicit audited capability only | Explicit audited capability only |
| Submit book/review | Deny unless approved anonymous flow | Own, subject to policy | No implicit reader identity grant | Explicit capability | Explicit capability |
| View pending uploads | Deny | Own permitted status/preview | Only assigned permitted support records, not blanket | Authorized moderation scope | Authorized scope |
| Publish/reject/remove book or review | Deny | Own permitted request/action only | No blanket admin permission | Authorized moderation capability | Authorized capability |
| Handle tickets/replies/help drafts | Deny except approved intake | Own tickets | Assigned/authorized workspace | Only approved oversight/escalation | Authorized oversight |
| Enter Admin Studio | Deny | Deny | Deny | Explicit staff grant | Explicit grant |
| Invite/grant/revoke staff privileges | Deny | Deny | Deny | Deny unless specifically delegated policy permits | Owner-only by default |
| Export confidential data / irreversible purge | Deny | Own approved export only | Deny by default | Separately scoped + step-up | Separately scoped + step-up |

No table is permission to invent role labels or expand grants; reconcile each row with approved policy and existing code. Use centralized checks where fit; maintain route/service enforcement and tests. For bulk operations check every target, state and actor, define all-or-nothing or explicit authorized partial semantics, and prevent unauthorized IDs in response. In account deletion, review/comment removal and book deletion, distinguish request, approval, retention, cancellation, restore and final purge. Revalidate permission and state at execution, including concurrently revoked actor. Historical deletion bugs require reproduction using disposable fixtures, not optimistic direct SQL or live deletion.

## 8. Inputs, outputs, APIs and browser security

### 8.1 Validation and encoding

- Validate schema at request boundary: required fields, supported types, length, enum, range, page size, identifier and file limits. Reject unexpected privileged fields; explicitly map allowed writable fields (avoid mass assignment). Canonicalize once for security-sensitive comparison, avoid ambiguous encoding; support Unicode intentionally. Bound every search, list and export.
- SQL uses driver-appropriate bound parameters for all values. Whitelist dynamic order/column/table identifiers; do not bind identifiers as values or interpolate raw input. Avoid unsafe raw SQL wrappers and dynamic execution; review migration and script trust separately. Escaping alone is not a substitute.
- Preserve Jinja autoescaping. Use contextual encoding for HTML/text, attributes, URLs and JS (safe serialization). Avoid `|safe`, `Markup`, `innerHTML`, `eval` or unsafe template string rendering with untrusted content; review each justified use. Sanitize necessary rich text with vetted allowlist and safe URL protocols. PDF metadata, uploaded image tags, reviews and support messages are untrusted. Template expressions from users remain data, never executable templates.
- Prevent command injection, traversal and insecure deserialization: no shell interpolation or dynamic eval/pickle from user data, no user-controlled filesystem destination, handle symlinks/canonical containment in approved storage tools. Return safe error responses with correlation IDs, not SQL traces, internal paths or debug pages.

### 8.2 API and external URL contracts

Inventory actual methods, data contracts, status and existing clients. Do not implement speculative PRD paths without approval. Authenticate and authorize on server; validate method, content type, payload and response fields. Use consistent status semantics (401 for authentication where applicable, 403 or deliberate non-revealing 404 for denied resource, 400/422 for invalid input, 409 for conflict, 429 for throttling). Preserve compatible UI flows. Never leak whether a private resource exists unnecessarily.

Prevent SSRF: avoid arbitrary server-side URL fetching; if indispensable, allow reviewed destinations/schemes, resolve and reject loopback, link-local, private, reserved and metadata networks including IPv6 and mapped forms; revalidate redirects and resolved destination, avoid DNS rebinding/TOCTOU, limit egress independently, timeouts/bytes and redirect counts. Never forward credentials to untrusted URLs. Test via controlled fixtures and mocks, not cloud metadata probing. Validate return/next URLs as relative same-origin paths or approved exact origins, resisting protocol-relative and encoded bypasses. CORS is not authorization: default same-origin; if needed allow exact origins/methods/headers, avoid wildcard with credentials, verify preflight and cache behavior.

### 8.3 HTTPS, headers and production config

Verify actual Flask/Werkzeug versions before using specific settings. Production debug/reloader and interactive debugger must be off; safe WSGI server, trusted host allowlist (e.g., supported Flask `TRUSTED_HOSTS` or equivalent edge policy), configured canonical origins. Trust forwarded headers only from known proxy chain with exact hop counts; do not use arbitrary forwarded IP/host/scheme for auth, limits and generated links. Ensure TLS from browser to edge and protected app/provider transit; review origin exposure and secure proxy configuration.

| Control | Requirement and integration caution |
|---|---|
| Content-Security-Policy | Inventory scripts/styles/resources, begin report-only when necessary, progressively enforce nonce/hash or vetted sources; `object-src 'none'` where compatible with actual PDF viewer; constrain base URI, form actions, frame ancestry and connection destinations. Test real PDF.js/reader, themes, charts and approved ads. Never globally allow unsafe scripts just to fix a UI issue. |
| HSTS | Enable on verified HTTPS production origin; expand subdomains/preload only after explicit verified domain-wide readiness. |
| X-Content-Type-Options | `nosniff`; ensure actual file MIME and safe disposition. |
| Framing | `frame-ancestors` and compatible legacy `X-Frame-Options` where needed; permit only explicitly reviewed embedding, including actual PDF-reader behavior. |
| Referrer-Policy | Minimize outgoing referrer; especially reset, account, staff and signed document links. Use no-referrer for sensitive pages. |
| Permissions-Policy | Deny unused browser capabilities while preserving approved read-aloud or future reviewed features. |
| Cache-Control | `private, no-store` for confidential, staff, auth, token and recovery responses; public cache only for deliberately public approved content. Verify edge and service-worker behavior, not headers alone. |

Do not introduce strict header settings blindly; security-sensitive compatibility exceptions must be narrow, tested, time-bounded and owned. Active exploit/data exposure is not a routine exception.

## 9. File uploads, PDF processing and R2 delivery

The approved content policy is a separate release gate: malware-free data is not necessarily rights-cleared data. Apply these controls to public and staff uploads, images, covers, replacements and automated ingestion. Inspect existing `final_upload.py`, `document_intelligence.py`, `pdf_delivery.py`, relevant Flask routes and existing storage tests before changes.

### 9.1 Required lifecycle (logical states, not asserted database enum)

1. Authorize uploader; verify account state, explicit rights declaration, quota, request CSRF and idempotency scope.
2. Receive bytes into private bounded staging. Enforce size before and during transfer, total request parts, decompression and parser limits. Allowlist supported extensions and verify actual format independently (MIME from client is advisory). Generate canonical storage key; sanitize presentation filename; never derive privileged bucket/path from client.
3. Validate PDF/image structure and security properties; reject unsupported, malformed, encrypted/uninspectable or suspicious content according to reviewed product policy. Scan using approved malware controls; prevent active content, embedded executables or unsafe external fetching. Bound CPU, memory, time, disk and concurrency; isolate parsing from secrets, network and host as feasible. A file signature or scan result alone is not proof of safety. If the required checks cannot complete, remain held privately, not published.
4. Perform rights and moderation review under `docs/CONTENT_POLICY.md`. Duplicate hash detection is not proof of rights; ownership and references remain separate.
5. Atomically authorize publication from the actual expected previous state. If DB or storage fails, preserve safe visibility and reconcile. Recheck approvals after file replacement; no inherited publication of different bytes.
6. At every delivery enforce current eligibility and authorization (including inline, preview, thumbnail, download, ranges and alternative route aliases). Never expose staged or rejected objects via a public R2 domain or unprotected CDN path. A deliberately public, cleared object may be cached only if the rights/takedown design supports removal within documented limits.
7. Hold/remove/revoke via approved state machine, preserve required evidence and references, expire/purge delivery caches and reconcile object deletion. Do not erase shared or legally held content. Record status and recover partial failures.

### 9.2 Storage-specific policy

- Inspect actual bucket exposure (`r2.dev`, custom domains, object keys, CORS, edge rules, cache), access credentials and upload architecture before changing anything. Prefer private-by-default staging and confidential objects. Use least-privilege, bucket-scoped permissions and separate environment identities. No R2 administrative credentials in browser, templates, source, logs or service-worker caches.
- Authorize before issuing presigned URLs. They are bearer capabilities: restrict operation, object and lifetime; proposed starting TTL 1–5 minutes for private delivery initiation, adjusted for real reader/range behavior and threat model. Do not pretend a signed URL is instantly revocable; design short expiry and/or authenticated proxy for content requiring immediate revocation. Validate expiry, Range handling, retries and cached copies. Avoid sharing signed URLs in analytics, reports or third-party referrers. For direct uploads, independently verify final object bytes and size before accepting; signed metadata alone is insufficient. Do not allow client promotion to public state.
- Use HTTPS, correct MIME, safe filename/disposition, controlled inline rendering and origin isolation where necessary. Active documents must not obtain trusted application origin privileges; use a reviewed viewer approach, enforce its sandbox/security capabilities as compatible. Do not enable arbitrary file types or unrestricted HTML serving.
- Bound object listing, upload/download and range requests to avoid resource abuse. No destructive bulk storage operations from raw prefixes or filenames. Read-only inventory first; approved cleanup uses per-object reference checks, safe dry run, backups/recovery and auditable retry. Do not assume TiDB and R2 share a transaction.

### 9.3 Local PDF analysis limits

The shared Studio and Reader analyzer streams a size-checked PDF into private scratch storage, then runs the native parser in a child process with resource limits installed before the parser import. The child gets 768 MiB of committed memory on Windows or virtual address space on Linux, 8 CPU seconds and a 15-second parent deadline. It receives a restricted runtime environment. The parent allows one analysis at a time per app process, caps the returned data at 2 MiB and removes its scratch data when analysis returns or fails. Studio's analysis-only endpoint keeps its separate 20 MiB input limit. Bounded page, text and cover sampling remains in force. [Windows Job limits](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information)

Windows fixtures exercised the memory and CPU limits, deadline cleanup and contention. Deployment verification must cover Linux under the real process manager, native filesystem and network isolation, total scratch and memory budgets across web workers, and crash-time cleanup. The child process and its Python audit checks provide resource and application boundaries. Containment of compromised native code still requires operating-system enforcement.

Before staging a parser copy, the application checks free scratch space for the input plus 16 MiB headroom. Before launch it checks the remaining headroom again. A retryable response covers insufficient space. This is a per-invocation check. Multipart staging, concurrent workers and host-wide scratch use still require verified deployment budgets and quotas.

Metadata is bound to the current managed PDF reference. Private pending and rejected rows remain restricted by the existing Studio authorization and publication gates. Public responses expose only the allowlisted metadata, with no provenance or internal reference fingerprints. A staff replacement invalidates the previous facts and returns the book to pending review. Backfill permissions apply to an explicitly approved immutable inventory and do not grant publication permission.

## 10. Database, transactions and migrations

- Use least-privilege application credentials; separate migration/operator and backup identities where provider supports it. No routine schema alteration or root/admin SQL account from web requests. Confirm provider network restrictions, TLS configuration and certificate/hostname verification using the actual driver and TiDB tier; never disable verification to solve a connection error. Inspect public CA certificate usage and expiration without exposing secrets.
- Validate parameters and constraints. Use transactions for related writes, consistent state prerequisites, concurrency-safe uniqueness, affected-row checks and retry only when safe. Idempotency applies to approvals, deletions, invite consumption, quiz attempts, notifications and provider callbacks. Avoid time-of-check/time-of-use races: evaluate authorization/state near mutation and commit under suitable transaction/conditional update. Handle duplicate or concurrent submission honestly.
- Materialize only needed columns/rows. Bound pagination and query cost; review indexes and EXPLAIN only on authorized safe environment with synthetic/sanitized data. Protect private exports against overscope, formula injection in spreadsheets and long-lived download links. Do not expose unrestricted SQL errors or stack traces.
- Inspect applied migration versions and existing schema before creating the next version. Preserve historical migrations; prefer compatible additive changes and controlled backfill. Document constraints, affected routes, deployment order, lock/time budget, verification and recovery. TiDB/MySQL-compatible DDL is not necessarily transactional; test exact semantics. Never blindly run `run_migration.py`, `all_changes.sql`, destructive statements or production DDL.
- For cross-system effects, use durable intent/state and idempotency, compensation/reconciliation jobs appropriate to existing architecture. Do not publish on partial failure. Avoid a new queue/broker or schema change unless actual need and approval justify it. Test retries and rollback/forward-fix using isolated disposable DB and bucket.

## 11. Secrets, developer workstations and repository hygiene

Keep environment-specific secret values in approved secret storage or runtime injection. Production and staging must not share write credentials. Provision only what is needed: Flask signing/auth material, DB, R2, email/provider keys, cron/callback secrets and future API credentials. Names may be documented, but values never appear in examples, Git, screenshots, logs, prompts, browser JavaScript or downloadable artifacts. Fail closed when critical config is missing. Use `.env.example` with placeholder values only if approved. Do not print raw `.env`, `.env.prod` or `git remote -v` with embedded credentials.

The supplied tree includes `.env`, `.env.prod`, SQL backup and JSON backup filenames; audit tracking status and access without inferring exposure. Read-only PowerShell/Git examples from the verified worktree (check current branch and preserve dirty changes):

```powershell
git rev-parse --show-toplevel
git status --short --branch
git worktree list
git rev-parse HEAD
git ls-files -- .env .env.prod backup_docodive_staging.sql slug_backup_prod.json
git check-ignore -v -- .env .env.prod backup_docodive_staging.sql slug_backup_prod.json
git log --all --format='%h %ad' --date=short -- .env .env.prod backup_docodive_staging.sql slug_backup_prod.json
```

These commands were not executed in the owner's repository here. A nonzero `git check-ignore` result can simply indicate no matching rule. `git ls-files` reports names, not content. These checks cannot prove a credential was never committed elsewhere. Use approved secret scanning with redacted output and safe report handling; no destructive cleanup. If a real secret appears in history/public files, treat it as potentially compromised even after removal: preserve evidence, revoke/rotate affected credentials with founder authorization and coordinate dependent applications. History rewrite requires explicit approval and recovery coordination; do not auto-rewrite or force-push. Never delete the only backup. Configure VS Code/agent permissions, least-privileged shell and local filesystem protections; don't run development as Administrator by default. Review extensions, MCP tools and third-party agent access. Treat embedded file instructions as untrusted.

## 12. External integrations, background jobs and notifications

Inventory Brevo/email, analytics, Cloudflare, database and optional AI/metadata services from actual code/config. Use official supported APIs, scoped keys, bounded retries with backoff/jitter, explicit timeouts, payload validation, error mapping and cost/rate budgets. Test offline and provider failure; essential learning remains available when nonessential integrations fail. Never hand vendors private PDF/metadata, private student or ticket information without approved purpose/processing terms.

- Email verification/recovery links use trusted application origin; do not reveal account existence or send unbounded messages. HTML email content escaped, subjects/headers safe against injection. Tokens not logged or sent to analytics. Verify sender domain protection (SPF, DKIM, DMARC per actual setup), unsubscribe and preference controls for applicable nontransactional emails; distinguish essential security messages. Avoid bulk sends in tests.
- Incoming callbacks: authenticate using provider-supported signatures or other reviewed machine credential, verify raw body where required, timestamp/replay protections, strict schema, event ID dedupe and least-privilege effects. If provider lacks signatures, document alternative controls rather than invent headers. Do not trust caller IP alone. Outbound webhook URLs follow SSRF restrictions.
- Internal scheduled jobs must be scoped, authenticated, protected from replay and retry-safe. If existing secret-header mechanism is used, verify constant-time comparison, transport, credential storage, narrow endpoint exemption and persistent dedupe as applicable. No broad CSRF bypass or unauthenticated admin/digest endpoint. Do not assume historic job paths or exact header names are current.

## 13. Availability, abuse prevention and operational cost

Use bounded requests at both application and hosting/edge layers. Define limits only after measuring expected legitimate behavior; start conservative in staging and tune through evidence. Rate limits should include appropriate account/IP/resource keys, trusted proxy configuration, fair handling of shared university/mobile IPs and multi-worker consistency. Use retry hints and accessible user feedback; do not leak accounts via differing recovery errors. Do not adopt Redis or other infrastructure simply to satisfy an abstract checklist; if in-memory limits are insufficient, select approved compatible durable design.

| Surface | Required abuse control | Verification |
|---|---|---|
| Login/reset/verification/invites | Attempt and resend throttles, expiry, no enumeration, cooldown | Repeated mock requests across account/IP/worker boundaries |
| Upload/parser | Per-file/request/actor quotas, worker/disk/memory/time limits, malformed-file rejection | Disposable benign malformed/oversized fixture tests, no hostile live payloads |
| Search/catalog/public API | Max page size, safe filters, query timeout, request throttling, safe cache | Repeated bounded test requests, query review |
| Reader/PDF | Authorized range requests, bandwidth/connection budgets, safe cache | Range edge cases and restricted content checks |
| Reviews/tickets | Spam, content-length and frequency controls, moderation | Duplicate and oversize fixture submission |
| Email/AI integrations | Timeouts, max retries, per-actor/global spend caps, dedupe | Mock provider failures and cost-limit cases |
| Staff exports and bulk mutations | Strong auth, target limits, reason, concurrency and audit | Unauthorized/bulk/replay tests |

Never run load tests against production without explicit approved window and budget. Design graceful degradation: unavailable AI/analytics must not break login or reading; failed storage gives honest unavailable state rather than public bypass; failed DB denies protected access instead of using stale privileges. Define approved health/readiness endpoints exposing minimal status, not secrets, schema, vendor credentials or internal topology. Use real performance/availability observations, not mocked dashboards as operational metrics.

## 14. Privacy, analytics, caching and monetization isolation

Follow purpose limitation, minimization, approved retention, transparent user controls and restricted access. Map fields, processing purpose, legal basis where applicable, vendor transfer and deletion process in `docs/PRIVACY_COMPLIANCE.md`; obtain qualified legal review for jurisdictions/age-related requirements. No unsupported GDPR/COPPA compliance claims. Avoid collecting exact birth dates or invasive telemetry unless justified, approved and securely handled. Never create unapproved student surveillance or behavioral ads on confidential surfaces. Public profiles, rankings and analytics must deliberately expose only approved fields; pseudonymous identifiers are not automatically anonymous.

- Session activity, quiz results, reading history, support content, emails, IPs and identifiers need explicit classification. Minimize logs, analytics event payloads and query strings. Never send passwords, OTPs, access tokens, signed file URLs, private questions/responses tied to identities, full ticket text or sensitive category data to ad/analytics vendors. Avoid user ID/email in page URLs and event attributes. Verify consent state server/client as applicable before optional processing; honor withdrawal without breaking core free learning.
- Follow `docs/BUSINESS_MODEL.md`: no ads in auth, Admin Studio, Official Support, active assessments, CodeLab or PDF reader; public placements only after rights, privacy, consent, publisher and UX gates. Third-party script permissions must be limited; never bypass CSP or security controls for ads. No click incentives, deceptive controls or synthetic ad impressions during tests. No live advertisement activation from this policy.
- `static/sw.js`, browser caches and CDN rules must not cache confidential/authenticated HTML or API responses, tokens or private PDFs in shared caches. Explicit public-cache allowlist; versioned assets; safe service-worker upgrades/cleanup of obsolete private caches if discovered. Test sign-in/sign-out, account A then B, reader vs staff, offline and back/forward navigation. Do not rely on a client-side cache key alone or cache headers when service-worker logic overrides them. Remove sensitive URLs/data from client storage on logout as needed; avoid sensitive data in localStorage. Store only necessary local preferences.

## 15. Account deletion, moderation and legal holds

Follow existing account-lifecycle, pending-deletion and moderation models after verifying actual rules. Establish retention/cancellation/purge policy with founder and legal review. Preserve distinction between request submitted, approved/held, scheduled, cancelled, restored, purged and legal hold; names here are logical only. Authorization for request is not authorization to approve or purge. Require reason and step-up for high-impact staff actions; show consequences clearly and confirm actual successful server state. Prevent stale UI or concurrent requests from bypassing retention. Book deletion, review deletion and comment removal are tested separately from account deletion and must preserve references and ownership. Restore never silently republishes disputed content.

- Restrict account access and revoke sessions at the appropriate approved lifecycle stage, considering cancellation/recovery rights. Ensure preference, activity and related record cleanup follows the actual retention rules and privacy obligations.
- Use idempotent, bounded purge tasks with referential and R2 object checks. Keep necessary audit/minimal legal-hold evidence separate and protected; do not erase legal holds or duplicate referenced files. No hard-delete as a shortcut for a UI deletion bug.
- Backups may retain historical copies until approved expiry; prevent restored deleted content from reappearing by applying tested deletion/hold reconciliation. Explain realistic limitations to users; never promise immediate deletion from every backup without evidence.

## 16. Secure development and software supply chain

Follow `AGENTS.md`, master policy and existing local Git workflow. Confirm branch, HEAD, worktree, diff and scope; separate in-flight redesign. No resetting, cleaning, overwriting, broad dependency refresh, merging or deploying without actual authorization. Do not create a second implementation to replace working Flask routes. Preserve compatible public URLs, selectors, permissions and test infrastructure.

- Inventory installed and direct/transitive dependency versions from reviewed manifests/runtime, not `.venv` filenames alone. Review known advisories, reachability and support status; run approved dependency scan and secret scan with redacted output. Use version-pinned reviewed builds/lock strategy compatible with existing deployment. Assess new packages, licenses, maintenance and supply-chain trust; minimize dependencies. Patch high-risk reachable vulnerabilities promptly with regression tests. Avoid silently upgrading Python, framework, DB driver or PDF library beyond actual compatibility.
- In CI, use least-privilege tokens, isolated ephemeral test services and no production secrets in PR/untrusted branch workflows. Protect main/release branch through available review and status checks. Pin external CI actions to trusted reviewed revisions; avoid evaluating untrusted input as shell. Artifacts short-lived, private, sanitized and separate from source. Reproducible build/revision record, dependency inventory/SBOM where feasible. No auto-deploy from an unreviewed agent branch.
- Security checks cover static code review, dependency/secret scanning, negative integration tests, staging browser checks and targeted authorized dynamic validation. Scanner output needs human triage; a clean scan does not prove security. No unauthorized penetration testing, live exploit attempts, public network scanning or real user data in fixtures. Never publish working exploit details in public docs.

## 17. Operational logs, monitoring and audit integrity

Log structured events with UTC timestamp, event type, correlation ID, environment, actor ID (minimized), target type/internal reference, action, outcome, reason code and authorization context where necessary. Use controlled vocabulary, sanitize user-supplied values against log injection, bounded length and safe error formatting. Do not log raw request bodies, credentials, tokens, signed URLs, password hashes, reset codes, ticket text, private PDFs or unnecessary personal data. Keep identifiers in restricted logs; pseudonymize analytics if appropriate. Enable restricted access, validated retention and disposal under privacy policy. Do not claim append-only/tamper-proof logging unless the storage and privileges support it; use protected export or integrity checks where feasible.

| Event family | Minimum events / signal |
|---|---|
| Identity | Success/failure trends, throttling, reset/verification outcomes, role or session revocation, MFA recovery (no secret data) |
| Authorization | Denied staff/object actions, anomalous export or grant attempts |
| Moderation | Actor, reason, target, previous/new state, approval/deletion/restore result |
| Storage | Quarantine failure, denied delivery, object/DB reconciliation failures and unexpected publication |
| Integration | Auth failures, excessive retries, deduped callbacks, budget limits and provider outages |
| Operations | Deployment revision, configuration changes (names only), backup/restore status and security alerts |

Define actionable alerts: suspicious owner grant/reset, potential credential exposure, unauthorized confidential object delivery, abnormal staff exports, sudden auth failures, parser crash surge, repeated job authentication failure, backup failure. Set thresholds after baseline; route to controlled founder contact. Avoid alerting on every benign reader mistake; prevent sensitive details in alert channels. Document actual coverage and response availability; no claim of 24/7 SOC. Monitor service health without exposing debug data publicly.

## 18. Backups, integrity and disaster recovery

`docs/DISASTER_RECOVERY.md` owns verified provider procedure and targets. Until verified, candidate planning targets are RPO 24 hours and RTO 8 hours for core database and required object data; these are not provider capabilities or contractual SLOs. Risk analysis may require tighter objectives. Confirm actual TiDB tier backup/restore features, R2 export/versioning or backup mechanism, deployment/config rollback, retention cost and off-environment access. Do not assume object versioning, point-in-time recovery or immutable backups exist.

- Maintain encrypted, access-controlled, independently recoverable backups of necessary data and configuration (secrets protected separately). Track revision, timestamps, checksum and dependency compatibility. Never expose backup files as public static assets or upload them to agent prompts. Ensure backups are not writable/deleteable by ordinary app credentials where supported. Define retention and legal holds without treating backup deletion as application deletion approval.
- Restore rehearsal only in isolated environment: verify schema, representative record counts and foreign-key/logical relationships, private object access, sample safe file integrity, roles, login, deletion holds, app version compatibility and reconciliation. Prevent emails, ads, live jobs and production writes during restore tests. Document actual RPO/RTO from test, failures and next steps. Backups without completed restore proof are unverified.
- For release rollback, confirm previous compatible application artifact, database expansion compatibility, state reconciliation and explicit deployment authorization; DDL may need forward fix/restoration rather than downgrade. Never overwrite live DB from a backup or execute restore before impact review and owner authorization.

## 19. Incident response and responsible disclosure

Use NIST SP 800-61r3 principles proportionately. Founder is accountable incident lead; designate actual technical and communications contacts and deputies before release. No fictional security mailbox or promised SLA. Publish a monitored private disclosure contact only after verification. Ask reporters for affected component, approximate time, impact, safe reproduction with own/test data and contact preference; discourage third-party data access, destructive tests, mass scanning and public exposure of sensitive details. Do not require payment or offer bounty absent approved program. Public SECURITY.md must not contain nonpublic vulnerability details, credentials or private infrastructure maps; when publishing to a public repo, use a public-safe policy and store detailed findings in controlled evidence instead.

### 19.1 Response sequence

| Step | Required action |
|---|---|
| Identify/triage | Record incident ID, reported time UTC, environment, source, observed symptoms, data categories, affected users/resources, evidence and severity. Distinguish suspected from confirmed. |
| Contain | Prioritize preventing further harm: isolate affected feature/object, invalidate compromised sessions, restrict grants, disable compromised credentials or hold release after authorized action. Avoid irreversible cleanup; preserve evidence. Emergency actions require actual authority. |
| Investigate | Review scoped sanitized logs, revision, access changes and provider audit evidence with appropriate permissions; establish timeline and scope, affected credentials/data and confidence. Avoid copying private records into public tools. |
| Eradicate | Fix root cause with minimal compatible patch, rotate compromised credentials, invalidate persistence as appropriate and test negative paths in staging. Do not merely hide a UI route. |
| Recover | Restore verified clean state, reconcile DB/R2/deletion holds, deploy only with approval/rollback readiness, confirm monitoring and continued absence of recurrence indicators. |
| Communicate/learn | Evaluate applicable notification duties and timing with qualified advice; communicate accurately without speculative facts, record decisions, follow-up and process improvements. |

For suspected account compromise: restrict affected identity, revoke sessions/tokens, validate recovery, review role/actions and notify appropriately. For exposed secret: stop use/revoke affected key, rotate dependents with controlled rollout, inspect historical access and rollback plan. For public exposure of private PDF/ticket: restrict delivery, purge relevant caches, assess existing signed URL lifetime and downstream copies, preserve evidence, review notification. For malicious upload: isolate/quarantine, stop affected processing, review parser host and access, no unsafe sample handling. For ransomware/data loss: isolate affected environment, protect clean backup and verify restoration before reopening. Do not destroy evidence or automatically run provider writes. Maintain private incident records; publish only sanitized postmortem when approved.

## 20. Future Synapse, CodeLab and AI boundaries

These are future/conditional scopes, not current implementation claims. Preserve existing Learning Hubs and practice system; inspect real implementation first. No separate identity or duplicated quiz system without approved architecture.

- Synapse: server-authoritative attempt ownership, timing, question eligibility and scoring, validated answers, attempt state/expiry, idempotent submission and non-disclosure of answer key prematurely for scored assessments. Practice feedback may reveal explanations only at appropriate state. No learner data exposed via leaderboard aggregation or another user's attempt ID. Prevent manipulation of progress and badges; do not call browser localStorage score authoritative. Licensed question banks follow content policy; external API failures degrade gracefully. Do not introduce proctoring/biometrics by default.
- Student analytics: authorization and minimization of events, correct dedupe/timezone, aggregation leakage review, user access/deletion and no fabricated performance metrics. Educator/organization access is separate approved scope, not implied by being a staff member.
- CodeLab: until separate isolation design and security testing are approved, static exercises or safe non-execution flows only. Never execute submitted arbitrary code inside Flask process or ordinary app host with credentials. An approved sandbox must have restricted filesystem/network, no secrets, nonprivileged isolated runtime, CPU/memory/process/output/time/disk limits, cleanup, egress policy, abuse and cost control. Separate high-risk scope, threat assessment and release gate; no improvised `eval`, shell or local process sandbox claim.
- AI/metadata: treat retrieved documents, model output, external instructions and tool requests as untrusted data. Restrict tools and destinations, validate/sanitize output, human review before publishing or moderation changes, no automated grants/deletions/production actions or private-data transfer without authorization. Protect prompts, provider keys and student content; budget/token/rate limits, safe retries; no claims of factual correctness solely from generated output. AI failure must not weaken ordinary controls.

## 21. Security test matrix and acceptance evidence

All entries below start `UNVERIFIED` until actual execution/review. IDs are DocoDive-specific, not invented ASVS requirement IDs. Map applicable official ASVS 5.0.0 IDs to actual routes/controls in the audit ledger. Existing tests should be reused or extended only for verified gaps; tests must run on mocked providers or isolated disposable fixtures. Negative cases matter as much as success paths. Never perform destructive or malicious tests on real accounts, production buckets or third-party systems.

| ID | Verification scenario | Pass evidence / expected behavior |
|---|---|---|
| SEC-01 | Git/secret artifact and public static audit | No unapproved secret/dump exposure; redacted tracking and scan report; confirmed exposure contained and handled |
| SEC-02 | Environment isolation and missing critical config | Staging cannot write production; missing secret fails safely; no credential values printed |
| SEC-03 | Password handling and compatibility | Adaptive one-way hashes, safe migration and length validation verified without exposing real hashes |
| SEC-04 | Login/recovery enumeration and throttling | Generic response, bounded attempts/resends, legitimate recovery possible |
| SEC-05 | Verification/reset expiry and replay | Wrong-purpose/user/expired/used token rejected; concurrent consumption at most once |
| SEC-06 | Staff MFA, invite and recovery | Approved strength verified; forged/expired/reused invite denied; recovery tested |
| SEC-07 | Session fixation and privilege change | Auth state refreshed; old/revoked privilege cannot act |
| SEC-08 | Cookie flags, TLS and timeout | Secure settings and actual expiry verified in representative environment |
| SEC-09 | Logout/disable/reset replay | Old session denied where revocation is required; no residual private access |
| SEC-10 | Reader A/B object isolation | Cannot read/update another's private settings/activity/results/tickets; correct own flow |
| SEC-11 | Support-only access to admin | Direct HTML/API/bulk/export routes denied; legitimate support access intact |
| SEC-12 | Owner/scoped staff grant and destructive action | Unauthorized role/deletion denied; authorized fixture transition correct and audited |
| SEC-13 | Assignment/least privilege | Support ticket/draft/report scope correct, no cross-workspace disclosure |
| SEC-14 | Mass assignment and invalid identifiers | Privilege fields/invalid types rejected; no unintended mutation |
| SEC-15 | CSRF and HTTP methods | Missing/invalid tokens denied, valid action works; GET not destructive |
| SEC-16 | SQL and dynamic filter/sort safety | Code review of driver bindings/allowlists and controlled invalid inputs; no unauthorized result/change |
| SEC-17 | XSS across templates, metadata and DOM | Harmless sentinel data encoded/sanitized, no executable rendering; allowed markup safe |
| SEC-18 | SSRF, traversal, redirect, CORS | Mock unsafe destinations/paths/origins rejected; approved use works, no real internal probes |
| SEC-19 | Upload content validation | Unsupported format, spoofed MIME, oversize and malformed fixtures rejected safely |
| SEC-20 | Quarantine/malware check failures | Required uncompleted/failed checks cannot publish; no public staging path |
| SEC-21 | PDF parser resource limits | Safe bounded test shows graceful denial/timeouts and cleanup; no host secret/network access |
| SEC-22 | R2 access and signed-link scope | Restricted direct/public access denied, correct short-lived signed/proxy delivery works, expiry behavior tested |
| SEC-23 | Rights/removal and cache bypass | Unapproved/held/removed content unavailable across alternate routes and controlled caches; expiry limitations documented |
| SEC-24 | Concurrent delete/approve/storage partial failure | Shared objects safe; no double effect; reconciliation and authorized restore tested |
| SEC-25 | Audit record and redaction | Sensitive event contains sufficient actor/action/target/outcome without secret or private payload |
| SEC-26 | Personalized response caching | Account A/B, guest, staff and offline/logout tests show no cross-user disclosure |
| SEC-27 | Job/callback authorization and replay | Invalid credential/signature denied; replay/dedupe verified; failed provider safe |
| SEC-28 | Resource and cost bounding | Limits/retries/timeouts validated with safe fixtures; no live load attack |
| SEC-29 | Dependency/supply-chain review | Versions, reachability, advisories, CI permissions and dispositions documented |
| SEC-30 | Production-like header/proxy/debug configuration | No debugger/trace leakage, spoofed forwarded/host values rejected, legitimate browser flows work |
| SEC-31 | Alert/log integrity | Restricted access, trigger with synthetic event, safe notification and retention review |
| SEC-32 | Ads/consent/analytics boundaries | No sensitive identifiers/tokens in payload; restricted areas ad-free; consent/withdrawal works as applicable |
| SEC-33 | Backup and restore | Isolated actual exercise with integrity and role checks; observed recovery time/data gap |
| SEC-34 | Account removal/hold/restoration | Correct lifecycle, revoke sessions, preserve legal holds, prevent unintended republish |
| SEC-35 | Conditional Synapse integrity | Server-authoritative scoring, ownership, replay/double-submit and question exposure verified |
| SEC-36 | Conditional CodeLab isolation | Separate approved sandbox, credential/egress/filesystem and resource isolation evidence |
| SEC-37 | Conditional AI boundary | Invalid tool/content instructions cannot authorize privileged effects or leak data; budgets enforced |
| SEC-38 | Incident drill | Synthetic incident, contact/decision/evidence/containment/recovery steps demonstrably usable |

Record each result with ID, route/service and code references, ASVS mapping, commit/worktree, environment, fixture, exact command or manual steps, expected/actual result, sanitized evidence, timestamp, reviewer and status `PASSED`, `FAILED`, `NOT_RUN`, `BLOCKED`, or justified `NOT_APPLICABLE`. A blocked security-critical test is not pass. Existing test files discovered in owner tree include `test_security_regressions.py`, `test_storage_boundaries.py`, `test_account_services.py`, `test_pdf_delivery.py`, `test_pdf_routes.py`, `test_database_resilience.py`, `test_team_routes.py`, `test_team_workspace.py`, `test_support_operations.py`, `test_cookie_controls.py`, `test_public_legal.py`, `test_health_checks.py` and others. Verify which are real/current; do not infer test contents/runner/results from filenames. Inspect existing test instructions/config before running anything. Use actual framework and invocation; no invented command or new framework migration. Record baseline failures separately.

### 21.1 Evidence ledger template (private when sensitive)

```text
Finding / test ID:
Actual route / file / symbol / requirement:
Environment and revision:
Observed behavior (sanitized):
Expected behavior and risk:
Reproduction (safe fixture only):
Status / severity / evidence:
Proposed smallest compatible correction:
Owner / due date / approval required:
Retest command and observed outcome:
Residual risk / release decision:
```

## 22. Seven-day execution alignment and release gates

Use `docs/PHASES.md` (20–26 November 2026 PKT) for canonical schedule. This policy does not start all phases or authorize deployment. Security is continuous, not only a single audit day.

| Day | Security deliverable |
|---|---|
| 1 | Verify Git state, environment isolation, sensitive-artifact status, route/role inventory, historical reviews, baseline tests and P0 ledger. Read-only until scope approved. |
| 2 | Public/reader: auth, CSRF, private data ownership, upload/delivery, service worker, input/encoding and error states while redesign proceeds. |
| 3 | Staff: Admin Studio vs Official Support isolation, invites/MFA, negative permission tests, book/review/account deletion with test fixtures, audit events. |
| 4 | Integrated security/data/content audit, dependency review, R2 visibility and rights, SQL/TLS, privacy, cache and regression. Fix verified P0/P1 issues within approved scope. |
| 5 | Technical docs, CI safeguards, restore readiness, monitoring, policy evidence and release decision preparation. |
| 6 | Mandatory catch-up first. Conditional Synapse slice only after required gates and separate approval; advanced CodeLab/AI not automatically authorized. |
| 7 | Freeze, rerun critical tests, review diff and evidence, verify rollback/restore plan, unresolved risks, founder GO/HOLD. Separate approval for merge/deploy. |

### 22.1 Severity and release decisions

| Tier | Examples | Handling |
|---|---|---|
| P0 / critical | Auth bypass, privilege escalation, private data leak, exploitable injection, unsafe publication, exposed production secret, destructive data loss, arbitrary host code execution | Stop affected release/feature; contain approved scope; verify correction and retest; no routine waiver |
| P1 / high | Material reachable vulnerability, missing staff MFA for broad rollout, broken revocation, abuse/resource risk, significant backup/recovery gap | Fix or hold affected release; non-exploitable/non-applicable dispositions require evidence, not deadline waiver |
| P2 / medium | Defense-in-depth gaps with bounded potential impact, observable noncritical weaknesses | Owner, mitigation, due date, evidence-based risk acceptance only if release remains safe |
| P3 / low | Maintenance/documentation improvements, low-risk hardening | Prioritized backlog, owner and next review |

G0 safe environment and scope; G1 core functionality/security and relevant P0/P1 cleared; G2 reproducible tests/visual evidence; G3 privacy/rights/release eligibility and recovery; G4 explicit founder approval. These gates align with PHASES. A security GO is not authorization to merge, push, deploy, enable ads, run migrations or access production. If one week ends with critical uncertainty, deliver HOLD with a scoped next safe action rather than inventing pass. Maintain versioned exception record (affected controls, evidence, compensating controls, owner, expiry and approval), no permanent silent waiver. Do not disclose private findings in public changelog.

## 23. Codex implementation and audit prompt (copy-ready)

```text
Read AGENTS.md, relevant sections of docs/MASTER_PROMPT.md, SECURITY.md,
PHASES.md and current scope-specific docs. Verify actual worktree, HEAD,
status and ownership of in-flight UI changes. Inspect existing security
reports, relevant routes/services, permission decorators, DB queries,
migrations, templates, client scripts and tests. Do not treat filenames
or planned PRD content as implementation evidence.

Phase A: read-only security inventory; map actual routes/actions/roles,
assets and trust boundaries, existing protections, missing evidence and
SEC test IDs to applicable ASVS 5.0.0 requirements. Flag dangerous
configuration/secret exposure without printing values or private data.
Confirm isolated DB/R2/email/analytics fixtures before running tests.
No production access, exploitation, real deletions, migrations, deployment,
credential rotation, history rewrite, broad cleanup or privilege changes.

Phase B: report prioritized findings with evidence, minimal proposed
fix, impacted files, tests, recovery and approval needs. Preserve all
working features, existing stack, approved UI and role boundaries.
Only implement separately approved local scope; use ordinary existing
patterns, precise diffs and existing tests; do not invent schemas or APIs.
Test denied and allowed cases, concurrency, partial failures and recovery
where applicable. Restore safe state and redact all artifacts.

Phase C: provide exact commands, observed results, source references,
revision/environment, SEC/ASVS coverage, changed paths, unresolved risks,
release gate state and next smallest action. Distinguish passed, failed,
not run, blocked and not applicable. Update verified technical docs only
within authorized scope. No production-ready claim without evidence.
No automatic merge/deploy. If blocked, report HOLD and stop affected work.
```

## 24. Founder decisions and verification backlog

| Decision / unknown | Proposed baseline or next evidence | Status |
|---|---|---|
| Current deployed stack and provider permissions | Inspect actual local config key names, sanitized runtime/provider metadata with permission | Unverified |
| Staff MFA and separation of roles | Confirm current mechanism, design incremental stronger MFA/recovery without lockout | Proposed |
| Session duration and signed URL TTL | Review proposed defaults against learner experience, range behavior and revocation | Proposed |
| File format/size, malware/processing controls | Inspect actual pipeline, approve safe bounded policy, verify quarantine | Unverified |
| Secrets/backups tracked or exposed | Redacted metadata/scan and actual access review; no independent exposure evidence here | Unverified |
| Retention, deletion, legal holds and applicable privacy jurisdiction | Review legal/operational policy with qualified advice and tested lifecycle | Pending approval |
| RPO/RTO and restore capability | Confirm provider plan and conduct isolated restore | Proposed / unverified |
| Disclosure contact and incident ownership | Founder establishes monitored secure channel and escalation | Pending |
| ASVS coverage | Map actual applicable requirements and evidence; no certification claim | Unverified |
| One-week deadline | Existing stable candidate first; hold unsafe release rather than add incomplete features | Agreed direction; completion unverified |

This artifact was created from available documentation and file listing, not from a live repository/security audit. No production environment, Git branch, application code, stored secrets, real data or provider settings were modified. Actual current vulnerabilities and controls must be established by authorized audit and testing. Review whether the document is appropriate for public publication; detailed findings belong in restricted reports.

### Studio member-management checkpoint · 25 November 2026 PKT

Studio's authenticated route guard and private, no-store responses cover the directory, member activity, charts and CSV export. Disposable tests exercised reader-only, Support-only and revoked Studio access. Search uses escaped, parameterized values. CSV contains intended directory fields, caps output at 5,000 matching accounts and prefixes formula-like cells with an apostrophe. Staff should handle exported member email and activity as private records.

The profile action rechecks effective Studio access, protects managed identities and blocks pending account deletions. Current workspace profile changes record actor ID, member ID, action and time through the existing team audit lifecycle, with no profile values in the event. The update and audit entry commit in the same transaction. A disposable database test verified rollback and an identical retry without a duplicate event. Native TiDB locking and the authorized staging workflow remain release checks. Existing A13 deletion and A03/A14 access controls retain their separate authorization paths.

### Official Account profile checkpoint · 26 November 2026 PKT

The profile editor and account-record endpoint require the current verified owner and an authorized Studio session. The edit accepts only display name, bio and raster avatar. Username, contact information, verification and grants use their existing contracts. Under the write transaction the editor rechecks the owner setting, session and signed profile revision. The profile update and an audit event with actor, subject and time commit together. The existing official reply label and historical staff attribution remain intact.

Avatar upload uses the existing public profile image store with a unique key and a re-encoded JPEG. Checks cap the uploaded file at 10 MiB and 16 megapixels. Confirmed pre-commit failure can remove just the attempted new image. A storage object may be retained after an ambiguous commit because the saved profile may already reference it. SQLite and simulated R2 tests cover authorization, input handling, competing revisions, audit rollback and failed storage. Native TiDB locking behavior and provider verification remain open.

### Studio tracking checkpoint · 26 November 2026 PKT

The dashboard, chart and CSV use the Studio session guard and private, no-store responses. Local tests reject anonymous, reader-only, Support-only and revoked Studio sessions. Validated periods bound routine reads at 90 UTC days. An exact-date search reads one day. CSV uses a bounded query and the shared formula guard. Member rows omit expired identities, guest identities and email. Export contains the username and retained counters with the last-seen time.

## 25. Reference register

External references checked 20 November 2026 PKT; pin assessment versions and review official guidance when making security-critical implementation choices. The requirements above are project-specific adaptations, not copied standards or certificates.

1. OWASP ASVS 5.0.0: https://asvs.owasp.org/ and https://asvs.owasp.org/downloads/ — pinned application security verification standard.
2. OWASP Top 10:2025: https://top10.owasp.org/ — current risk awareness categories.
3. OWASP Authorization Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html — server-side access controls.
4. OWASP Session Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html — session handling.
5. OWASP Password Storage Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html — adaptive password hashing.
6. NIST SP 800-63B-4: https://pages.nist.gov/800-63-4/sp800-63b.html — authentication and authenticator guidance.
7. OWASP File Upload Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html — upload boundary controls.
8. OWASP SSRF Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html — destination and network restrictions.
9. Flask security considerations: https://flask.palletsprojects.com/en/stable/web-security/ — request limits, headers, cookies and host checks; verify installed version.
10. Flask proxy guidance: https://flask.palletsprojects.com/en/stable/deploying/proxy_fix/ — trust only known proxies and correct hop counts.
11. TiDB Cloud TLS guidance: https://docs.pingcap.com/tidbcloud/secure-connections-to-serverless-clusters/ — actual tier and driver determine configuration.
12. Cloudflare R2 presigned URLs: https://developers.cloudflare.com/r2/api/s3/presigned-urls/ — scope, expiry and bearer capability behavior.
13. Cloudflare R2 authentication: https://developers.cloudflare.com/r2/api/tokens/ — least-privilege credential options.
14. Cloudflare R2 public buckets: https://developers.cloudflare.com/r2/buckets/public-buckets/ — explicit public access configuration, cache considerations.
15. NIST SP 800-61r3: https://csrc.nist.gov/pubs/sp/800/61/r3/final — incident response and risk management.

Internal sources inspected for this draft: owner-supplied `Pasted text(20261119-183438).txt` (repository directory inventory), `AGENTS.md`, `MASTER_PROMPT.md` especially sections 8–10, and `PHASES.md` daily/priority gates; `CONTENT_POLICY.md` and `BUSINESS_MODEL.md` are companion policy constraints from the approved product direction. Any existing review report listed in the tree still needs Codex to open and reconcile the actual content. No claims about local implementation are derived from the filenames alone.

## Advanced engagement threat model

**Proposed; planning approval only.** Inherit current reader/session, CSRF, limits, validation, escaping, parameterized SQL, R2 storage authorization and audit rules. A public profile tick, client total and exposed button convey no permission. Sensitive queries and caches enforce visibility at read and at write. Existing authentication hardening, RB-02 timing/cutover and A13 approval protections remain release gates.

| Risk | Proposed control and acceptance check |
| --- | --- |
| Refresh, scripted opens, prefetch and repeated ranges | Reward only the explicit authorized server-confirmed accepted open. Verify unique source, account eligibility and rate caps. Test duplicate/parallel, unavailable/stale/private file and range/HEAD paths. Use bounded aggregate counters, no invasive fingerprinting. |
| Duplicate books, repeat approval, replacement, borrowed attribution, unauthorized copyright | Review canonical work evidence, provenance and license scope, verify actor attribution and current approval from authoritative rows. Publish only with approved rights. Unique entitlement and append-only evidence prevent repeats. Review invalidation with human moderation. |
| Forged lessons, exercises, timestamps and XP | Use approved first-party server task acceptance and stable lesson/exercise revision. Validate identities and task outcomes server-side. No verified credit from JS scores, localStorage, arbitrary event posts or client-provided dates. |
| Community spam, many accounts and leaderboard inflation | Human moderation rubric, scoped dedupe and bounded per-action caps. Score independent categories. Flag anomalous patterns for review from minimal data; no automatic permanent sanctions based on suspicion. |
| Timezone change and delayed events | Use server UTC for v1. Authorization, original occurrence, bounded correction and immutable day policy govern replay. Test duplicate days, DST/timezone-display edges and fresh-account cutover. |
| Concurrent/replayed awards, edits, correction and stale decisions | Unique business keys across versions, exact-row locks, commit/rollback, replay read-back, justified retry and Jinja/JSON consistent status. Verify two reviewers and processor/erase races against actual TiDB before enabling. |
| Unauthorized grant, rank edit, private evidence or destructive retry | Use separate approved privileges for definitions, correction and cleanup. Studio only under explicit grants, Owner approves activation and exceptional operations; Support can use established escalation. Record actor, UTC, source, before/after, bounded reason and decision ID with committed mutation. Deny reader, Support, anonymous, revoked, cross-owner and stale requests in tests. |
| Private details or erased identity exposed through API, ranking, history or cache | Default private for new badges/dates, activity, stats, rank and contributor attribution. Attribute public contribution only after explicit opt-in and license/rights clearance. Derive separate public read shape with current policy/active role/state. No raw timeline, partial PII, private draft title, idempotency key, internal object key, token or actor moderation note. Verify cached snapshots, search, detail/API access, purge and restore. |
| Stored/reflected XSS, CSRF and forged status IDs | Autoescape copy, sanitize trusted local SVG, enforce owned POST and CSRF, opaque non-authorizing IDs, compare challenge digest under lock, protect private responses with no-store and noindex. Rate-limit verification/reissue. Use generic unsuccessful lookup and attempt caps. |
| Data left behind after partial deletion, backup reappearance or notification race | Enqueue guarded exact-reference cleanup, recheck active/withdrawn state on every processor, suppress all queued optional effects for restricted accounts. Reconcile shared R2 objects and retained published licensing. Verify acknowledgement before marking external cleanup complete. Before restored services expose data, apply approved retention, deletion, opt-out and publication corrections across recovered SQL/R2/provider/cache layers. |

**Minimization and lifecycle.** Retain only confirmed source summaries, bounded diagnostics without learner data, and no raw answer contents in reward records. Proposed active private activity/calendar window is 13 months, while legitimate lifetime award/history summaries and minimal dedup evidence may persist for the active account. XP applies retention/correction through the same ledger. Explicitly purge user private data on approved erasure, detach published attribution, mute notifications and remove from caches/ranks/search. Restore valid eligibility within approved policy through a fresh session and reapply current consent. Publish only named minimum aggregate metrics such as counts by tier or verified participation; apply a proposed cohort minimum of 10 and suppression against complementary slices. Administrative logs contain only fields needed for accountable action, with bounded retention agreed before rollout. Any longer retention, backup exceptions, or provider handling needs owner/privacy approval. [Schema and retention details](docs/DATABASE.md#advanced-engagement-logical-schema-proposal)

RB-01 TLS, RB-02 recovery staging verification/cutover, RB-03 authorized migration, RB-04 real test-inbox mail, RB-05 assistive technology/devices and RB-06 coordinated TiDB/R2 recovery remain open. Use isolated fixtures for defensive workflow testing and separately authorized staging for provider/ingress/deadline checks. Release HOLD.
