# DocoDive — Privacy, Data Protection & Regulatory Compliance

## Proposed learning and reward data minimization

Private by default are item answers, attempt results and timestamps, study goals, topic recommendations, raw award evidence and deletion receipts. Public visibility needs separate consent for each approved recognition surface, with withdrawal and restriction applied at projection delivery. Propose bounded raw-answer retention, distinguish aggregate and audit retention, and inventory provider, R2, derivative and backup treatment before enabling collection. Use owner identity verification and agreed overdue escalation for access or erasure requests. Record applicable jurisdiction, exceptions and due dates separately. Neither local tests nor database deletion demonstrate complete erasure. [European Commission guidance on individual requests](https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/dealing-requests-individuals_en)

**Version:** 1.0 | **Date:** 20 November 2026 | **Status:** Founder-review draft; engineering policy and release criteria, not a compliance certification.\
**Canonical repository path:** `docs/PRIVACY_COMPLIANCE.md`\
**Product:** DocoDive — Powered by ProgrammingPioneer\
**Scope:** Public website, reader accounts, learning/practice, Admin Studio, Official Support, content operations, infrastructure, and future approved modules.\
**Accountable owner:** Founder / verified operating entity (legal identity and public privacy contact to be confirmed).\
**Classification:** Internal engineering/governance document; do not publish this entire file as the customer-facing privacy notice.

> **Non-negotiable:** Learning is free. Revenue is advertisements only, after the relevant approval gates; personal information is not a product for sale. Security, access to learning, accessibility, and user privacy must never depend on accepting optional tracking or interacting with an advertisement. No existing account, content, progress, or privacy preference may be destroyed simply to implement this policy.

## 1. Purpose, authority and evidence

This file defines privacy requirements from collection through disposal, jurisdiction-specific decision gates, operational responsibilities, acceptance tests, and the evidence needed to release a feature. It applies to engineering, product, content moderators, support, deployment and external vendors. It is not an instruction to enable advertisements, migrate a database, process real student information in tests, or change production without approval.

Follow root `AGENTS.md` and `MASTER_PROMPT.md`. Use `PRD.md` for approved requirements (the recovered PRD remains a draft), `ARCHITECTURE.md`, `DATABASE.md`, `API.md` and `RBAC.md` for verified contracts once populated, `PHASES.md` for work sequencing, `DESIGN_SYSTEM.md` and `LAYOUT.md` for approved design, `SECURITY.md` for safeguards/incident handling, `CONTENT_POLICY.md` for copyright and moderation, `BUSINESS_MODEL.md` for ads-only constraints, `ACCESSIBILITY.md` for accessible controls, and `CODING_STANDARDS.md` for implementation conventions. If a document conflicts with applicable law or safety, block the affected change and report it. The founder may approve scope but cannot waive mandatory legal obligations. Do not silently replace verified existing controls with speculative ones.

### 1.1 What has and has not been verified

- **Observed in the supplied 19 November 2026 project-tree listing:** Flask-style Python modules, Jinja templates, migrations, static JS/CSS, existing privacy/cookie and deletion templates, tests and security reports. See §5 for exact filenames used as discovery starting points.
- **Documented product baseline:** existing Flask/Jinja, TiDB/MySQL, Cloudflare R2, Brevo and historically described Render hosting and GA4 integration. Current runtime services, tags, configured regions, account plans, vendor contracts, data processing and all enabled features remain unverified.
- **Policy:** founder's ads-only/free learning decision, approved design direction and Phase 16 privacy readiness preceding Phase 17 ad activation. This draft proposes global privacy-protective defaults; legal obligations depend on actual facts and jurisdictions.
- **Not inspected:** actual source implementation, live databases, real user data, browser network traffic, production configuration contents, legal identity, user age distribution, vendor control panels and executed contracts. No tests against the application were run. A filename, mock-up or checkbox is not proof of a working privacy control.
- **Future:** Synapse integration, advanced student analytics, CodeLab, international scaling and AI are conditional roadmap features, not existing features inferred from this policy. Existing Learning Hubs and practice engines must be inspected and reused appropriately.

Use the labels `VERIFIED`, `PARTIAL`, `PROPOSED`, `UNKNOWN`, `NOT APPLICABLE` and `BLOCKED` in the actual compliance register. `VERIFIED` requires a dated code/config reference and appropriate test or other defensible evidence. Absence of evidence is not a passing result.

### 1.2 Approval boundaries

Policy authoring and read-only source inspection are distinct from implementation, legal approval, destructive cleanup or deployment. Explicit approval is required for changes to processing purposes, collection of new personal data, new vendors, schema/retention changes, production purge or migrations, public legal notices, live ads, material permissions and production rollout. Follow the existing worktree and Git rules. Use isolated synthetic fixtures and fake or stubbed integrations. Do not upload source containing secrets, real records, logs or screenshots to unapproved external tools.

## 2. Privacy principles and role ownership

Apply the GDPR-style principles in Article 5 as a conservative global engineering baseline, without representing that GDPR necessarily applies everywhere [R1].

| Principle | DocoDive operating rule |
|---|---|
| Lawfulness, fairness, transparency | Record purpose and legal basis for each actual processing activity; explain it plainly before or at collection. |
| Purpose limitation | Account, learning, support, security, copyright, marketing and advertising purposes are distinct; no unreviewed reuse. |
| Minimization | Collect only data required for the feature; prefer coarse or aggregated data and locally computed preferences. |
| Accuracy | Let users correct appropriate fields; preserve legally required history separately; label estimates. |
| Storage limitation | Approve retention per purpose and system; expire, anonymize or delete; review exceptions. |
| Integrity and confidentiality | Server-side object authorization, encryption in transit, restricted storage, log redaction and secure disposal. |
| Accountability | Maintain inventory, signed decisions, test evidence, processor records, incident and request logs. |
| Privacy by design/default | High-privacy defaults, optional tracking off before valid choice, private learning records, restricted staff access. |

The founder is responsible for assigning actual roles and sufficient resources. A solo founder can perform multiple functions, but role separation in software, checks on destructive actions and independent review of high-risk decisions must not disappear. Never invent a named officer, legal entity or address.

| Function (logical; not assumed existing roles) | Responsibility | Permitted access |
|---|---|---|
| Founder / controller representative | Purpose, vendor, risk, legal and release decisions; approves retention | Minimum necessary governance evidence; privileged operational access only when justified |
| Privacy contact / request coordinator | Intake, verify, route and track rights requests; complaints | Assigned cases and limited identity verification data |
| Engineering / security | Implement safeguards, maintain inventory, contain incidents | Synthetic data normally; time-bounded production access if authorized |
| Admin Studio reviewer | Authorized account/content moderation or approved lifecycle actions | Role- and object-limited records; not unrestricted access to ticket content |
| Official Support agent | Resolve assigned requests/tickets and escalate privacy cases | Assigned or explicitly permitted support cases; no arbitrary account search/export/purge |
| Legal adviser | Jurisdiction, lawful basis, retention, requests, vendor and breach advice | Redacted facts unless originals are necessary and authorized |
| Processor/service provider | Contracted processing of approved data for approved purpose | Only required fields, region, credentials and retention per reviewed arrangement |

Check the applicable legal requirement for DPO, local representative, registration and/or regulator contact. A small service is not categorically exempt. Do not label the founder a formally appointed DPO without confirming independence and requirements.

## 3. Jurisdiction and expansion assessment

**Legal baseline reviewed 20 November 2026.** This is a technical decision register, not legal advice. Assess where the operator is established, user residence/location, deliberate targeting/monitoring, age, data categories, vendor roles, transfer destinations, scale and statutory thresholds. Re-check actual consolidated law and official guidance before release; geographic reach does not alone establish every law's applicability. Keep prohibited or uncertain processing disabled without denying ordinary learning access where possible.

| Regime | Applicability considerations | Required decision / gate |
|---|---|---|
| Pakistan | Domestic operator obligations; Constitution privacy protections, applicable PECA/cybercrime rules and other applicable sectoral, contractual and consumer duties. A broad draft personal data law is not the same as an enacted law. | Counsel confirms operating entity, duties, lawful disclosures, retention, complaints and current legislative status. |
| EU / EEA GDPR | Article 3 establishment or offering goods/services to persons in the EU, or monitoring their behavior there. A service may be free and still covered. | Assess territorial scope; document Article 6 bases, notices, rights, Article 28 arrangements, security, breach/DPIA and Chapter V transfers as applicable. Review EU representative and DPO triggers. |
| EU ePrivacy | Terminal storage/access and related communications rules as implemented by each country. Not confined to cookies containing personal data. | Check purposes individually; default block nonessential storage/access until valid consent. Local ePrivacy implementation may differ. |
| United Kingdom | UK GDPR, Data Protection Act 2018 and PECR, as amended by Data (Use and Access) Act 2025; children's design code if applicable. | Review territorial reach, current rules and ICO guidance, representation and children's risk. Keep stricter global opt-in default even where a narrow statutory exception permits another design. |
| Switzerland | Revised Federal Act on Data Protection and applicable communications/privacy rules; Google regional consent policy separately applies when incorporated by the service agreement. | Local legal assessment before deliberate targeting or applicable ad serving. |
| United States — COPPA | Commercial online services directed to children under 13, or other covered operators with actual knowledge of relevant collection, including collection through third parties. | Age/audience assessment, child-data restrictions, direct parental notice and verifiable parental consent where required, access/deletion, security and retention review. No child targeting or behavioral ads. |
| California CCPA/CPRA | Covered for-profit businesses doing business in California that meet specified criteria; other statutory scope conditions and exemptions matter. | Track thresholds and legal meaning of `sale` and `sharing`, including cross-context behavioral advertising. Determine notice, rights, contracting and opt-out/GPC obligations. |
| Other US states / international | State-specific thresholds, youth protection, targeted ads and consumer rights; future markets may have differing transfer/localization rules. | Review country/state register before market expansion; do not copy California or EU assumptions to every jurisdiction. |

### 3.1 Pakistan context

The official Senate entry for the referenced Personal Data Protection Bill, 2023 records its disposal under the Senate procedure; the Ministry's prior proposals and the proposed National Data Governance Policy 2026 are not evidence of a comprehensive enacted private-sector data-protection act [R2–R4]. This review did not establish a currently enacted comprehensive Pakistani statute from those records; it is not a definitive legal opinion that no such law or duty exists. Obtain the current Gazette, applicable laws and advice. Do not confuse a proposed policy for public-sector data with blanket private-sector obligations. Never claim Pakistan is privacy-law-free. Record legal requests and disclosures, verify authority, minimize disclosure, notify users when lawful and appropriate, and preserve evidence as required.

### 3.2 GDPR and UK GDPR decision checklist

- Document territorial scope and controller/processor relationships. The actual role depends on processing decisions, not the label in a vendor's marketing page.
- Document Articles 5 and 6 basis for each purpose; avoid consent for a necessary contractual activity if refusal cannot meaningfully be honored. Assess special categories under Article 9 if ever necessary; default not to collect them.
- Provide Article 13/14 information, handle Articles 12–22 rights, privacy by design/default (25), processors (28), processing records (30, considering relevant exemptions), security (32), breach notification (33/34), DPIA (35) and transfers (44–49) where applicable [R1]. DocoDive's own inventory remains mandatory even if a records exemption applies.
- Assess whether representation under Article 27, DPO under Article 37 or prior consultation under Article 36 is required. Do not treat a standard privacy policy as proof of compliance.
- The ICO reports UK DUAA data-protection provisions in force by 19 June 2026; UK consent and rights implementation must reflect the latest amended rules, not mechanically apply old EU guidance [R5–R7]. A narrow storage exception is purpose-specific, not permission for advertising trackers.

### 3.3 US children and California

FTC amended COPPA Rule in 2025: where it applies, additional verifiable parental permission is generally required for covered third-party disclosure for targeted ads and other covered purposes; review exceptions, retention/security and current compliance dates in final rule and agency guidance [R8–R10]. DocoDive's conservative product policy is stricter: no behaviorally targeted advertising to minors and no launch of child-data features without dedicated approval. Do not infer parental consent from a child's checkbox.

For California, as of this review the adjusted gross-revenue threshold is above USD 26,625,000 for 2025 onward; alternative criteria include buying, selling or sharing information of 100,000 or more California consumers/households, or deriving at least half of annual revenue from selling or sharing consumers' personal information, subject to full statutory conditions [R11–R12]. Recheck effective thresholds for each reporting year. Unknown revenue and California data volumes prevent a final applicability determination. The absence of an intentional data-sales business does not establish that adtech disclosures are outside statutory sharing/sale. Where required, implement notices at collection, rights to know/delete/correct, non-discrimination, limits on qualifying sensitive uses, opt-out of sale/sharing, eligible preference signals (including GPC), authorized agents and child opt-in restrictions. DocoDive voluntarily treats recognized GPC as an advertising/optional data-sharing suppression signal globally, without using it as a new fingerprint.

## 4. Data classification and minimization

Classify each field, derivative, file, event, backup and export. The highest applicable classification governs access and retention. `PUBLIC` does not mean permission to repurpose personal information for ads.

| Class | Typical examples | Handling |
|---|---|---|
| PUBLIC | Cleared educational descriptions; authorized public display name and attributed review | Public output allowlist; moderate, remove or restrict as appropriate; prevent accidental identity joins |
| INTERNAL | Non-identifying service counters, configuration key names, aggregate capacity reports | Authorized staff only if not intentionally published; small-cell risk review |
| CONFIDENTIAL | Account email/internal ID, reader history, quiz scores, search logs, tickets, consent records, IP logs | TLS, least privilege, private responses/cache controls, limited retention; no open sharing |
| RESTRICTED | Password hashes, reset/verification secrets, session/API credentials, sensitive complaint evidence, child/guardian records if approved, encrypted backups | Exceptional scoped access, strong safeguards, redaction, protected storage, separate credentials; never public or analytics/ads |

Treat pseudonymous identifiers, stable hashes, cookies and linked device identifiers as potentially personal data. An email hash is not automatic anonymization. Aggregates are not anonymous if small groups or cross-dataset joins identify individuals. Do not collect national ID/CNIC, exact location, contact lists, biometric identifiers, health or disability data, religion, political views, financial credentials or exact birth dates by default. No mandatory phone/address/university ID unless necessary and separately approved. Prefer optional display names rather than legal names. Accessibility preferences and assistive-technology use must never create advertising segments. Do not store secrets or raw sensitive inputs in request logs. Use actual retention limits for copies in test reports and exports as well as primary databases.

## 5. Repository evidence and discovery map

The following entries were observed in the uploaded project tree; they are navigation pointers, not proof of behavior. Before edits, confirm active branch/worktree, actual routes, imports, storage keys, database migrations and current tests. Locate all additional call sites and provider integrations using targeted searches. Never print `.env` or `.env.prod` values or dump real user records.

| Observed path | Required inspection / privacy concern |
|---|---|
| `app.py`, `account_routes.py`, `account_store.py`, `account_lifecycle.py`, `reader_signup.py`, `password_security.py` | Required form fields, account verification/recovery, sessions, account lifecycle, identity deletion, password hashing, rate limits |
| `admin/security.py`, `studio_auth.py`, `team_workspace.py`, `support_operations.py` | Server-enforced roles, assignment scope, case handling, privacy escalation and staff audit |
| `community_staff.py` | Moderation scope, visibility, public attribution and user reports |
| `pdf_delivery.py`, `document_intelligence.py`, `database_resilience.py` | Private object access, ranges/download tokens, metadata extraction or external AI, error/log behavior, connection handling |
| `learning_catalog/`, `learning_content.py`, `learning_tracks.py` | Progress, practice/quiz data, recommendation logic and input minimization |
| `newsletter_presentation.py`, `notification_text.py` | Separate preferences, message payloads, unsubscribe and sensitive data in notifications |
| `public_metrics.py`, `seo.py` | Aggregate public counts, privacy-safe indexing, analytics metadata and canonical URLs |
| `templates/user/privacy.html`, `templates/user/cookies.html`, `templates/user/_cookie_controls.html`, `static/js/privacy.js`, `static/css/privacy.css` | Actual privacy notice, consent categories, network gating, withdrawal and accessible settings |
| `templates/user/account_deletion.html`, `templates/user/data_deletion.html`, `templates/user/deletion_requested.html`, `templates/user/_deletion_controls.html` | Actual deletion scope/status, consent vs account closure, accessible and truthful guidance |
| `templates/admin/deletions.html`, `templates/admin/tracking.html`, `templates/admin/user_activity.html` | Staff access, purpose, retention, redaction, search/export limitations |
| `templates/user/notifications.html`, `templates/team/`, `templates/admin/`, `templates/shared/` | Shared layouts, private notices/communications and cross-workspace metadata leaks |
| `static/js/`, `static/sw.js` | Third-party tags, browser storage/cache, offline behavior, logout and preference change |
| `migrations/`, `db_indexes.sql`, `run_migration.py` | Actual foreign keys, uniqueness, data dependencies and migration safety |
| `tests/test_cookie_controls.py`, `tests/test_reader_signup.py`, `tests/test_reader_signup_routes.py`, `tests/test_newsletter_subscribe.py`, `tests/test_notification_inbox.py`, `tests/test_support_operations.py` | Existing coverage and regression gaps; do not assume tests pass or replace working tests blindly |
| `.env`, `.env.prod`, `backup_docodive_staging.sql`, `slug_backup_prod.json`, `deliverables/`, `output/`, `tmp/` | Sensitive configuration, exports, logs, screenshots, backup access and Git ignore policy; inspect safely and never publish contents |

Check other privacy-related paths discovered in the actual repository, including shared base templates, scripts, reverse proxy configuration, deployment controls, analytics/email provider dashboards and DB/storage retention capabilities. Do not change routes, account state names or schema based on this table alone.

The Studio tracking report uses the existing daily aggregate counter. Authorized Studio users can find a member by username or email. The report displays usernames, daily counter totals and last-seen UTC timestamps. The bounded CSV omits email and numeric identifiers. Guests remain aggregate-only, and rows without a current member are excluded. The account-deletion workflow still removes the member's daily records. This source has only member-day records and counters.

## 6. Processing inventory (ROPA) and data-flow design

Record every actual activity in a maintained, versioned register. This draft is a logical inventory, not a schema or current lawful-basis conclusion. `Contract` means genuinely needed to deliver a service requested by the user, not every feature named in terms. `LI` means a documented legitimate-interests assessment (LIA) where legally available; include purpose, necessity, alternatives, balancing, vulnerabilities and opt-out. `Consent` means freely given, specific, informed, affirmative and demonstrable where required; withdrawal is effective. `Legal obligation` must identify the applicable law, not generic legal language. Validate local legal bases with counsel.

| ID / activity | Data and purpose | Candidate basis where GDPR applies | Recipient/visibility | Lifecycle to verify |
|---|---|---|---|---|
| DP-01 Public access | Network metadata for delivering pages; coarse counters for service capacity | Requested service / LI as appropriate | Hosting/network; public counts only aggregated | Limit IP/request logs; no global tracking ID by default |
| DP-02 Signup/account | Email, chosen username, credential hash, verification status; account delivery | Contract/service; LI for security | Account DB; email provider for necessary delivery | Active account then closure schedule; hash inaccessible to export |
| DP-03 Authentication | Sessions, token hashes, recovery metadata, rate-limit signals | Contract / LI | Restricted app/auth storage | Short expiry; rotate/revoke; no token logging |
| DP-04 Profile | Chosen display fields and optional avatar/preferences | Service; specific choice for optional public exposure | Private by default; public allowlist | Editable; withdraw visibility; purge avatar derivatives as appropriate |
| DP-05 Library | Uploaded PDF, title/license metadata, uploader relation, saved books/downloads | Requested feature / LI for abuse prevention / applicable obligations | Private upload queue, approved public material, scoped R2 access | Rights and moderation schedule; shared objects subject to reference checks |
| DP-06 Reading | Progress, history, favorites; resume learning | Requested feature; optional history choice | User and authorized essential staff only | User clear-history control; account deletion and inactivity schedule |
| DP-07 Learning & practice | Topic progress, answers/scores, timestamps, attempts | Requested learning feature | User; permitted aggregate stats | Retention limits; no raw answers in adtech; no external exam claims |
| DP-08 Community | Review text, ratings, attribution, reports, moderation metadata | Requested publication / LI / legal obligation when applicable | Authorized public fields; reports private | Edit/remove/restrict; rights requests and evidence holds |
| DP-09 Support | Contact, ticket body/attachments, status and assigned agent | Requested service / LI | Assigned Official Support; approved escalations | Ticket-specific expiry and redaction; no ad/analytics leak |
| DP-10 Notifications | Necessary security/service messages, optional preferences | Service / LI; consent or applicable marketing rules | Brevo or verified email processor; in-app private | Separate streams and retention; unsubscribe respected |
| DP-11 Analytics | Optional event categories, permitted coarse device fields | Consent by conservative policy | Approved analytics vendor only after valid consent | Shortest adequate retention; vendor deletion and consent revocation |
| DP-12 Ads | Eligible page context and minimum provider-required signals | Consent where required; separately approved serving/legal mode | Approved advertising vendor only on eligible surfaces | Provider review, no learning/profile targeting; disable on uncertainty |
| DP-13 Security/audit | Event ID, actor, role, action, time, outcome, request ID, limited incident evidence | LI / applicable legal obligation | Restricted security/audit staff | Purpose-based expiry and scoped holds |
| DP-14 Rights requests | Request type, verification result, deadlines, actions, outcome | Legal obligation if applicable / LI | Authorized privacy function only | Keep minimum proof; purge original verification artifacts quickly |
| DP-15 Backups/restore | Required encrypted copies of operational data | Underlying basis / resilience LI | Restricted recovery operators | Expiration, restore isolation, tombstone reconciliation |
| DP-16 Future Synapse/AI/CodeLab | Assessment, submitted code, analysis or generated responses | Separate feature-specific assessment | No external disclosure by default | Separate DPIA and approved retention before launch |

For each real record add: data subjects, source of data (direct/indirect), field names/types, exact locations and APIs, processing purposes, necessary versus optional, legal basis and legal review reference, notice version, recipients and controller/processor status, country/regions and transfer mechanism, access roles, retention trigger/duration/expiry job, deletion and export mapping, security measures, subprocessors, owner, verification evidence, last review, and residual risk. Do not store raw personal data in the register itself.

### 6.1 Logical flow and trust boundaries

```mermaid
flowchart TD
  U[Visitor or reader] --> W[Public application / account UI]
  W --> A[Flask authorization and privacy policy]
  A --> D[(TiDB: scoped account and learning data)]
  A --> R[(R2: approved public delivery or private objects)]
  A --> S[Authorized support and admin operations]
  A --> E[Approved necessary email delivery]
  U --> C[Accessible preference controls]
  C --> G{Optional processing eligible?}
  G -->|No / unknown / withdrawn| N[No optional external requests]
  G -->|Valid choice, approved vendor and page| V[Minimal approved analytics or ad payload]
  A --> L[Restricted redacted audit logs]
  D --> B[Restricted encrypted backup lifecycle]
  R --> B
```

This diagram represents required logical boundaries only. Confirm actual endpoints, caches, event collection, email/webhook paths and provider behavior. Every new edge that carries personal information requires an inventory record and authorized destination. Collect minimum necessary data server-side even when the interface hides fields. Do not cache personalized HTML, account APIs, signed links or private PDFs in shared/service-worker caches. Public book file content still needs content-rights approval and accidental personal-data review.

## 7. Privacy notices and communication design

Use existing privacy, cookies, account-deletion and relevant legal templates. Maintain one canonical public privacy notice linked from the footer, signup, account settings and support path; add contextual notices at collection. Maintain a separate cookie/preferences explanation and meaningful deletion/request guidance. Do not create duplicate or contradictory policy pages. Notices must be readable without login and in supported languages; the existing English-first strategy remains until real reviewed translations exist.

The public privacy notice must be an accurate description of current practices, not aspirational roadmap text. It should contain: effective date/version; verified legal operator name and contacts; categories, sources and purposes; basis where applicable; necessary versus optional data and consequences of not providing it; actual recipient categories/vendors and transfers/safeguards; retention periods or criteria; rights, request and complaint mechanisms; automated decision information where applicable; minors policy; cookies, ads and measurement disclosure; change notification process; regional supplements where required. For vendor-powered collection, explain relevant technologies/identifiers and link to the vendor's privacy information where appropriate. Verify actual vendor names and do not invent a regulator or business address.

- No blanket statement such as “we never share any data” when email, hosting or ads providers receive information.
- No unqualified “anonymous” language for linkable IDs, “GDPR certified,” “100% secure,” “immediate permanent deletion everywhere,” or promised deadlines unsupported by systems.
- Record notice versions and publication dates. An updated notice is not fresh consent for a new optional processing purpose. Obtain a new valid choice where required before initiating changed processing.
- Use plain-language just-in-time hints for uploads, public profile/reviews, tracking, support attachments and account closure; explicit visibility labels. Keep dark/light/mobile and keyboard/screen-reader behavior consistent with `ACCESSIBILITY.md` and approved layout. Do not use legal text pasted from another platform as if it described DocoDive.
- Terms-of-service acceptance, necessary security notices, marketing subscriptions, optional tracking consent and child consent are different decisions. Record each where justified; never bundle them.

## 8. Cookies, browser storage and consent architecture

Use a **strict default-deny** policy for optional analytics, advertising, cross-site pixels and other nonessential third-party requests. This is a DocoDive product choice more protective than some narrow local exceptions. The user can browse and learn when optional processing is rejected, unavailable, not yet decided or withdrawn. A disabled ad provider or blocked analytics script cannot block account access or core content. Verify actual browser/network behavior, not simply visible switches.

### 8.1 Storage and request inventory

| Purpose | Examples (logical, not actual cookie keys) | Default |
|---|---|---|
| Strictly necessary | Authentication/session, CSRF, security-related rate limiting, remembering privacy choice | Allowed only if genuinely necessary for requested service/security; explain use and expiry |
| Local functional preference | Theme, accessible display options, language | Store minimum locally for requested functionality; classify legal exemption or choice by actual purpose |
| Optional measurement | Third-party page/event measurement, analytics client IDs | Off until valid consent and approved integration |
| Optional advertising | Ad scripts, ad storage, personalization, ad-related tracking | Off until approved surface/vendor/mode, valid required choice and all gates |
| Optional third-party embeds | External widgets/media/chat/plugins that track or receive device data | Block remote loading until eligible; provide nontracking fallback or deliberate activation |

The actual inventory must list exact cookie/storage key, domain/path, first/third party, provider, contents category, purpose, legal assessment, lifetime, SameSite/Secure/HttpOnly where appropriate, setter/reader and deletion behavior. Cover cookies, local/sessionStorage, IndexedDB, Cache Storage, pixels, SDKs, fingerprinting, link decoration, client hints, server-side forwarding, service worker prefetch, browser network requests, tag managers and embedded iframes. Cookie-free requests may still disclose personal data and require review. Do not use fingerprinting, hidden tracking, CNAME cloaking or server-side events to bypass user choices. Keep local preference choice independent of advertising identifiers.

### 8.2 State model and precedence

`UNSET → CHOICE_RECORDED → UPDATED/WITHDRAWN → RECONSENT_REQUIRED` is a conceptual state machine, not existing enum/database names. `CHOICE_RECORDED` contains independent purpose decisions and approved notice/CMP version; invalid or expired state behaves like `UNSET` for affected optional purposes. Returning visitors who refused should not face repetitive coercion. Offer persistent settings access. Do not preselect optional purposes, consent through scrolling/closing, misleading action hierarchy or a forced tracking wall.

For each optional request evaluate all of: site-wide feature enablement, approved provider and data category, current policy version, user choice, recognized restrictive signals (e.g. GPC for ad sharing), applicable region and age safeguards, approved page/context and current risk status. Any missing or negative prerequisite denies the request. Consent is necessary where applicable but is not sufficient to enable a vendor or a forbidden page. Server-side events, deferred scripts and queued jobs must enforce equivalent eligibility. Separate analytics consent from advertising consent and newsletter subscriptions. Honor more restrictive choices across anonymous-to-signed-in transitions; do not silently turn tracking on at login, logout, account switch or refresh. Cross-device synchronization may be supported after privacy review, but consent for a different device/browser is not assumed.

### 8.3 Implementation contract (illustrative)

The following pure logic illustrates required policy semantics; integrate with verified existing models rather than copying function names or inventing new routes. Sensitive state is validated server-side where relevant. `valid_choice` includes versioning and jurisdiction-specific eligibility; `age_ok` applies the stricter approved age policy for the purpose.

```python
def optional_processing_allowed(*, enabled: bool, provider_ok: bool,
                                surface_ok: bool, valid_choice: bool,
                                legal_mode_ok: bool, age_ok: bool,
                                restricted: bool) -> bool:
    return all((enabled, provider_ok, surface_ok, valid_choice,
                legal_mode_ok, age_ok)) and not restricted
```

Initial optional flags must default to false; load optional tags only after permission is established. Do not preload or preconnect to optional tracking endpoints as a workaround. No “advanced consent mode” cookieless measurement before choice under this conservative release unless explicitly reviewed and authorized; prefer genuinely blocked initial tags. Update preference records idempotently and minimize evidence. Protect authenticated preference changes with CSRF/session checks and input validation; no arbitrary client script can elevate permission. Store purpose/state, notice version, scoped pseudonymous evidence reference, timestamp, source and applicable region/age-policy category only as necessary. Trustworthy server time for audit; no raw full IP, device fingerprint, name or email solely for proof of cookie choice. Sign/validate client state when necessary, and fail closed on malformed state. Treat preference evidence as personal data when linkable.

### 8.4 Withdrawal and accessibility

Make rejection and withdrawal at least as easy as acceptance. On withdrawal immediately stop new disallowed collection/requests, update tag consent state and remove nonessential first-party storage within control; clear queues and stop optional background work. For existing loaded scripts, use verified shutdown/reload strategy without losing user progress; review requests that may still complete in transit. Stop affected server jobs and respect provider deletion/withdrawal requirements where applicable. A site cannot always directly erase a third-party-origin cookie; explain limitations truthfully and use provider-supported controls. Withdrawal does not retroactively make prior lawful processing unlawful; the user may also submit a separate deletion request. Confirm updated status with accessible feedback, test keyboard-only, screen readers, mobile, modal focus and dark/light mode. Never turn off required session security when optional tracking is denied.

## 9. Learner accounts, profiles and education data

### 9.1 Account and identity lifecycle

Collect only verified required signup fields; no age data merely for personalization or ad segmentation. Use secure password hashing and reset/verification tokens per `SECURITY.md`, avoid enumeration, enforce throttles and appropriate session revocation. No password or reset secret in analytics, URL referrers, support tickets, notifications, screenshots, plain-text logs, exports or backups beyond protected operational necessities. Treat auth tokens in URLs as sensitive and prevent outbound scripts/referrer leaks on verification/recovery pages. Avoid unnecessarily storing unverified registrations. Keep preferences, marketing and profile visibility independent from account acceptance. Correction of permitted fields should preserve security (e.g. verified email changes) and avoid silently resetting consent.

### 9.2 Reading, practice and recommendations

Student progress, favorites, reading history, learning goals, quiz attempts, errors, performance gaps and personalized suggestions are private by default. Do not display learning performance on public profiles or share it with advertising systems, strangers, educators or other learners without a distinct assessed purpose and appropriate permission. Provide appropriate controls to view/correct permitted details and clear optional history; explain effects on resume progress/recommendations before clearing it. Retain minimum data required for progress, scoring integrity, security and legitimate moderation. Use aggregate educational metrics with minimum cohort sizes and suppression where reidentification is plausible. Never label an individual as incapable or infer health/sensitive conditions from study behavior. Use human review for material high-impact decisions; no solely automated decision with legal or similarly significant effect absent required assessment, safeguards and lawful exception. No school-access feature, parent dashboard, institutional transcript integration or comparative ranking of identifiable student results without scope and privacy approval.

### 9.3 Public profiles and community

Implement a strict server allowlist for intentionally public fields and consistent visibility in HTML, JSON, previews, search index, metadata, caches and sitemaps. Do not disclose account email, legal name, IP, precise location, private reading records, ticket status or internal IDs usable for unauthorized joins. Offer identity-minimizing display options and moderation/report tools. Distinguish a public review's text/attribution from private report or copyright evidence. When deleting account-linked UGC, evaluate erasure, anonymization, public interest/rights obligations and dependencies; pseudonymize only if appropriate and do not preserve real identity through hidden metadata. Remove disallowed content from public delivery and indexes. Ensure old cached or search-engine copies are handled appropriately without promising control over all external copies.

## 10. Children, age assurance and educational safeguarding

DocoDive's university-level audience does not exclude minors. Before launching features directed at younger learners, collect an evidence-based audience assessment: marketing/content, likely age groups, regions, actual knowledge signals, provider restrictions and safer alternative technology. Review COPPA, UK Children's code for relevant services likely accessed by under-18s, GDPR/UK rules and relevant local youth laws [R1,R7–R10]. Under GDPR Article 8, when consent is the basis for offering an information society service directly to a child, the default threshold is 16; member states can reduce it no lower than 13. This is not a universal minimum age for visiting a website or for all processing. Determine actual age requirements in the target country.

**Proposed launch default:** no behaviorally personalized advertising for anyone under 18, and no ad/optional tracking on sessions where an applicable child/teen protection assessment is unresolved. Until age treatment is safely designed, prefer non-profiled, privacy-protective access for all and keep optional ad requests disabled in unresolved situations. Do not infer age from school subject, surname, appearance, account activity or disability. Do not implement a fake birthdate gate that encourages lying or require invasive identity documents to read free material. If age assurance becomes necessary, prefer proportionate age bands or a privacy-protective method validated against applicable law. Age-policy category, purpose and verification result are sufficient in many contexts; do not retain raw birth dates or identity documents without explicit need and approval.

For genuinely child-directed or otherwise covered processing: conduct a DPIA and legal assessment; develop age-appropriate notices; verify parental authority and verifiable consent when required; support parent/child rights without exposing another person's data; block unnecessary third-party sharing; minimize collection; maintain written safeguards and retention; obtain separate permission for covered disclosures where required by COPPA, but keep DocoDive's prohibition on child-targeted behavioral ads. When actual knowledge of underage collection arises, stop affected optional collection, escalate and resolve safely under legal guidance. Do not punish or publicly identify a child. Public community features for minors require specific safeguarding and contact/privacy review. No public searchable age, school, location, direct-message contact details or behavioral ad segments for child users. A parent request does not confer unlimited access to another person's account or confidential reports.

## 11. Staff privacy boundaries and support operations

Reuse and verify Admin Studio, Official Support and actual role models. Never rely on frontend visibility for authorization. Use object checks for each user, case, attachment, export and deletion record. Staff see only what is needed for the authorized task. Redact personal details from list views and analytics; reveal sensitive fields only for a justified case. A support agent must not obtain root/admin privileges, browse unrelated student history, approve their own high-impact actions or start unrestricted purge. Staff invitations, role changes, account impersonation (if ever approved), bulk access and exports require step-up, restricted authorization and audit. Review and remove access when duties change; verify revocation across sessions and cached responses.

| Operation | Baseline access decision |
|---|---|
| View/change own account & optional settings | Account owner, session and object authorization; step-up for sensitive changes |
| View another learner's private progress | Deny by default; exceptional authorized service/security case with recorded justification |
| View assigned ticket or approved escalation | Scoped support permissions; private attachment delivery and redacted metadata |
| Handle account-rights request | Assigned verified privacy function; case-only scope, safe identity verification |
| Approve destructive account purge or legal hold | Separately authorized role/workflow; required approval and audit; not ordinary support self-approval |
| Bulk export / production DB access | Disabled by default, explicit authorized task, minimum columns, expiration, download audit |
| View aggregate operational dashboard | Authorized role; no row-level disclosure through drilldown without permission |

Document actual roles, action-level permissions and negative tests in `RBAC.md`; this table supplies minimum protection goals, not new permission names. Ticket user interface warns against sending passwords, OTPs, payment data, unnecessary documents or third-party private records. Quarantine sensitive attachments and minimize internal access. Do not place personal information in email subjects or push previews; use safe status and authenticated detail links. Do not send full tickets to AI or external chat widgets unless separately approved with appropriate privacy review. Escalate credible privacy complaints and security incidents; do not ask a complainant to post personal evidence in a public forum.

## 12. Analytics, advertisements and marketing isolation

### 12.1 GA4 and operational measurement

First verify whether GA4 or another analytics platform is enabled. Identify tag ID by masked configuration reference, property settings, shared templates, tag manager/server events, advertising features, retention, linking, automatic events, data deletion interface and actual network payloads. Google Analytics prohibits customer transmission of PII defined by its policies and explicitly discusses URL/title and identifier risks [R13–R15]. Use a stricter DocoDive payload allowlist: no email, username, account IDs, phone, token, signed URL, free-text search, full query/referrer, ticket body, PDF contents, quiz answers or raw forms. Do not confuse hashed emails with allowed anonymous IDs. No persistent student profile ID in external analytics as baseline; any future exceptional identifier design requires policy, vendor and legal approval. Disable unnecessary user-provided data collection, ad personalization links, remarketing, granular location/device use and accidental automatic event capture; verify actual property controls.

Permitted candidate optional events are coarse public-page views, generic navigation categories, layout/performance class and aggregate learning-content discovery counts only after review/valid consent. Prefer first-party minimized operational counters when adequate; do not repurpose security logs for ad/marketing. Never embed personal data in URLs, page title, canonical link, structured data, event parameters, error text, referrer or custom dimensions. Use an allowlist of route templates rather than full user-supplied URLs. Verify both request payload and provider configuration. Distinguish legally anonymous aggregates from pseudonymous event data. Analytics refusal must not break learner progress calculated as part of the requested service.

### 12.2 Ad serving policy

Advertising is DocoDive's sole intended revenue model, not permission to sell or share personal data for behavioral advertising. Initial conservative policy: contextual/non-personalized placements only if legally and contractually approved; no audience creation from learning behavior. Even non-personalized or limited ads may involve data processing, consent, device storage or security signals. No ad requests until the correct serving mode, legal basis, region, age treatment, provider terms, consent mechanism and actual external publisher approval are verified. No Google tag or real ad clicks/impressions during tests. Do not invent provider status, IDs, revenue or ads.txt entries.

Google EU User Consent Policy applies to affected end users in the EEA, UK and Switzerland when incorporated into the relevant product agreement; relevant AdSense/Ad Manager/AdMob serving configurations require current region-specific disclosures/consent and Google-certified CMP/TCF handling, including the documented certified CMP requirement for personalized ads [R16–R18]. Check current requirements for the actual mode, including non-personalized/limited serving. Use a certified CMP when required, validate consent propagation and vendor list/version, and do not treat certification alone as legal compliance. A homemade banner is not a substitute for required CMP integration. Prefer keeping ads off in unresolved cases. Do not collect a precise location simply to choose a consent rule; use a safe stricter default if region is unknown.

| Surface | DocoDive policy |
|---|---|
| Cleared homepage, library, book details, original lesson pages | Conditional eligible inventory after all privacy, copyright, moderation, age, accessibility and publisher gates |
| PDF Reader, active quiz/practice, future CodeLab | No ads; no hidden ad calls or tracking pixels inside these surfaces |
| Login, signup, verification, recovery, account settings/deletion | No ad scripts; avoid optional third-party analytics on these confidential routes |
| Admin Studio, Official Support, rights request screens | No ads or optional external behavioral tracking |
| Unreviewed UGC or disputed/private content | No ads unless eligible whole-page status independently verified; do not monetize disputed content |

Ad slots must be labeled, unobtrusive and separate from learning/download controls. Use reserved space and preserve content when ad delivery fails, user refuses, ad blocker runs or inventory is empty. Never encourage clicks, reward ad interaction, force consent to access ordinary learning or generate artificial traffic. Provide easily accessible settings/required opt-out channels. Follow relevant `BUSINESS_MODEL.md` and `CONTENT_POLICY.md` rules. Enable a global and per-surface kill switch without disabling education.

### 12.3 Email and notification processing

Separate transactional account/security messages, requested learning notifications and optional newsletter/marketing. Verify PECR/local marketing rules and other applicable email laws by purpose. Consent or another legally permitted route must be documented before marketing; default opt-in, no preselected checkbox or compulsory subscription. Make unsubscribe/preferences simple and honor promptly across retries, scheduled messages and provider lists. Minimal suppression information may be retained to avoid resubscribing against the user's choice, with approved basis/retention. Never suppress critical account/security communications solely because marketing was refused. Disable email open/click tracking by default pending review; a transactional label does not justify tracking. Check links for tokens/PII and provider webhook authentication, deduplicate delivery, protect exported lists, reconcile account deletion and opt-outs across Brevo or actual provider. Do not add third-party campaigns or send live notifications without authorization.

## 13. Vendors, subprocessors and international data transfers

Verify integrations rather than adding new ones. The following list is a discovery register, not a claim about current accounts, contracts, regions, certifications or processing status.

| Service / candidate | Likely purpose to verify | Privacy checks |
|---|---|---|
| Hosting (historically Render) | Application execution, access logs, deployment | Current provider/region, access logs, backups, support access, retention, DPA, incident notice, environment separation |
| TiDB/MySQL | Accounts, documents, progress, operational records | Cluster/backup region, TLS, scoped credentials, deletion/export, replica and snapshot expiry, processor terms |
| Cloudflare R2 / CDN if used | Object delivery, private uploads/attachments, caches | Bucket policy, object tags/metadata, presigned URLs, access logs, region/placement commitments, versions and expiry |
| Brevo or actual email service | Transactional mail, optional subscriber communications | List fields, event tracking, webhook scopes, unsubscribe/deletion, subprocessor destinations, consent evidence |
| Google Analytics | Optional measurement if verified | Consent, payload allowlist, data retention, account sharing, deletion, agreement and region/transfer review |
| Google AdSense or approved ad provider | Conditional advertising (future until verified) | Actual approval, CMP/TCF, child treatment, data roles, recipient list, ad context, opt-outs, retention/rights interface |
| Gemini or other external AI service if present | Optional metadata or future educational AI | Actual call sites, payload/rights, terms, training/retention settings, region and deletion; avoid student/private PDFs/tickets |
| Any chat widget, fonts/CDN, embeds, monitoring service | Extra features or asset delivery | Browser requests, identifiers, origin, cookies, logs, purpose, disable/fallback or self-host if appropriate |

Maintain vendor register: legal entity, contract and DPA version, roles by service, exact data categories, destination countries, storage and remote access, subprocessor lists, retention and deletion terms, security controls, audit rights, breach notification timing, requests support, termination/return/delete procedure, transfer mechanism, risk owner and review date. Assess vendor roles individually; independent/joint controllers have different responsibilities from processors. UK/EU Article 28 processor provisions and equivalent applicable contractual requirements must be met where required. A privacy policy, certification or vendor logo is not a signed DPA. Do not infer data residency from region names alone; remote support, replicas and subprocessors may involve other locations.

Under GDPR Chapter V, assess transfers and onward transfers; if applicable use a valid mechanism (adequacy or suitable safeguards such as properly selected SCCs, with required assessment and supplementary measures), or only a valid limited derogation. Verify UK transfer instruments and risk assessment independently. The EU Commission adopted modern SCCs in 2021; selecting the correct module, completing annexes and assessing actual transfer risks are essential [R1,R19]. No blanket assumption that all US vendors are automatically lawful or that encryption solves every transfer risk. If the operator/vendor cannot support rights, deletion, security or applicable transfer obligations, stop affected processing or choose an approved alternative. Recheck at contract/region/feature changes and at scheduled reviews. Do not copy real production data into development, external AI, Git, issue trackers or screenshots to make troubleshooting easier.

## 14. Data retention, restriction, deletion and backups

Retention is determined by actual need and applicable obligations, not storage capacity. Set separate trigger, duration and disposal action for each processing activity, with a documented owner and approved rationale. The table is a **proposed internal starting schedule only**, not law, not verified current settings and not permission to purge existing data. Resolve with founder/security/legal before migration, configuration changes or automated deletion. Use shorter lifetimes where feasible and preserve required evidence for specific holds.

| Data | Proposed starting retention / trigger | Disposal / exception |
|---|---|---|
| Unverified signup | Review 7 days after abandoned verification, with rate-limit abuse evidence separate | Expire record/token safely; preserve legitimately in-flight registrations |
| Verification/reset tokens | Existing security policy controls; short purpose-specific expiry | Single use, revoke on account closure/reset, expire and remove; no token values in audit |
| Sessions | Follow actual approved idle/absolute limits and role policy | Revoke promptly on logout/reset/closure/role change; expired sessions cleared |
| Active account, preferences, saved progress | While requested feature/account remains active and necessary | Export/correct/clear where applicable; approved inactive-account review; no silent bulk deletion |
| Optional reading history | User-controlled; review 180-day rolling default for raw activity separate from saved durable progress | Delete/anonymize expired raw history; preserve separately requested bookmarks/progress |
| Quiz/practice history | While explicitly needed for learner's dashboard; review raw detail after 12 months | Keep minimal aggregate only if appropriate; allow correction/deletion as required |
| Optional analytics | Prefer shortest adequate retention; review 2-month GA4 event/user-level setting if available | Vendor scope and aggregates differ; verify actual expiry and deletion support |
| Routine debug/access logs | Review 30 days for routine diagnostic records | Scrub and expire; justified incident evidence may move to scoped hold |
| Security/audit logs | Review 90–180 days, depending on verified need and obligations | Minimum metadata; restricted archive/hold only when justified |
| Closed support tickets | Review 180 days after closure | Delete/redact body and attachments; keep necessary limited outcome/hold |
| Marketing | While valid subscription active; remove from sendable audience promptly on withdrawal | Minimal suppression marker with reviewed retention; avoid automatic re-subscription |
| Consent records | While choice relevant and reasonable evidence period required; review annually | Keep narrow proof of decisions/version, not device fingerprint; legally reviewed expiry |
| Privacy request evidence | Minimum period required to establish compliance/defend claims; annual review | Remove identity verification artifacts promptly after verification unless legally necessary |
| Copyright/moderation cases | According to `CONTENT_POLICY.md`, rights and disputes | Restricted evidence hold; do not restore unlicensed content |
| Backups | Proposed 30-day rolling expiry subject to actual recovery capability and obligations | Encrypted restricted backup; reconcile erasures before restore is exposed |
| Temporary rights export/download | Proposed <=24 hours after generation, or shorter as practical | Authenticated scoped access, revoke on use/expiry where appropriate; remove all generated copies |

Do not hard-code these values or assume a universal statutory duration. Set approved configurable periods and verification tests. Apply to database rows, object versions, thumbnails, staging/temp, queues, indexes, logs, cache, provider copies, CSV exports and evidence bundles. Define time zone/UTC timestamps, idempotent jobs, reference constraints, retry budgets and auditable outcomes. Review old account data and inactive accounts with clear notice and approval where appropriate, not broad unannounced deletion. A legal hold is scoped to necessary evidence, purpose, authority and review deadline; suppress ordinary access/processing, do not use a hold as permanent storage justification. Release holds only under authorization and resume disposal. Report records excluded and reasons without revealing content.

### 14.1 Erasure vs account closure

Existing `account_lifecycle.py`, deletion pages and admin deletion view must be inspected. Erasure can apply to selected information without deleting an account; account deletion may not automatically erase legally retained records or remove authorized public content from every external copy. Understand user intent and applicable rights; explain irreversible consequences, any approved cooling-off/cancellation rules, and alternatives to full closure. A product grace period cannot improperly delay statutory rights. Require proportionate identity verification and step-up for destructive action; do not require staff approval for routine lawful requests in a way that blocks timely response. Use verified lifecycle names, not new enum assumptions.

```mermaid
flowchart TD
  Q[Request received] --> I[Verify identity and scope]
  I --> R[Assess rights, dependencies and scoped holds]
  R -->|Approved closure/erasure| S[Revoke access / restrict affected processing as appropriate]
  R -->|Exception or partial denial| H[Document basis and explain available remedies]
  S --> P[Authorized idempotent deletion or anonymization]
  P --> V[Reconcile vendors, R2, caches, derived records and backup tombstones]
  V --> E[Verify outcome and communicate accurately]
  P -->|Recoverable failure| F[Retry / escalate; maintain restriction]
  F --> P
```

A successful UI response means actual server acceptance, not physical deletion of every copy. Track logical stages (received, verified, restricted, scheduled if applicable, executing, partially completed, completed, retained exception, canceled if allowed) using verified actual schema. Do not return a misleading success status on partial failure. During closure, revoke relevant sessions, auth/recovery tokens, optional events, marketing audiences and private access at the approved transition. Handle concurrent login, uploads, review edits, job retries and cancellation consistently. Block reactivation or restore from inadvertently re-exposing deleted data. Use transactional DB updates and safe external-side-effect scheduling; a DB transaction cannot roll back an already deleted R2 object. Reconcile dependencies before removing shared books/files, and preserve cleared public content only with appropriate rights/privacy justification. Prevent orphaned attachments and stale signed URLs; restrict object access and allow short unavoidable link expiry only with documented plan. Audit actor/action/outcome and minimal evidence, not deleted data contents.

### 14.2 Recovery and backup erasure

Backups can contain previously deleted personal data until approved expiry. Limit access, isolate restored environments, avoid using backups as archives for routine access. Keep a protected minimum deletion/restriction reconciliation record sufficient to reapply decisions after restoration and prevent resurrection. Reapply completed requests, account/session revocation, content takedowns and legal holds before reconnecting a restored environment to public traffic or downstream queues. Validate vendor/replica/index/cache cleanup; expire old backups according to verified retention. Never promise instant removal of every encrypted backup copy; explain truthful limits and protection. No deletion or restore drill against live production without authorization. Use synthetic data, verify logical and physical cleanup where supported, and record recovery evidence in `DISASTER_RECOVERY.md` when available.

## 15. User rights and request response procedure

Provide a clear accessible contact/portal for privacy rights, including for people without an account, and support escalation from Official Support. Rights depend on applicable law, basis and exceptions; adopt voluntary reasonable access, correction, preference and deletion support for all users where safe. Do not require marketing consent or unnecessary sensitive information to exercise rights.

| Request | Required handling |
|---|---|
| Access / know | Verify requester, locate their data across services, provide understandable copy and applicable information, protect third-party rights and security secrets |
| Correction | Amend permitted inaccurate fields, verify sensitive changes, notify relevant recipients when required, preserve necessary audit history |
| Erasure / deletion | Check scope and applicable exceptions, restrict/purge or justify retained subset, cascade to processors and reconcile backups |
| Restriction | Preserve necessary evidence but stop affected ordinary processing while restriction applies; enforce across APIs, queues and exports |
| Portability | Provide applicable user-provided data processed automatically on consent/contract basis in structured machine-readable format, where the right applies; not unrestricted DB dump |
| Objection | Evaluate applicable basis and balancing; stop direct marketing upon objection, assess other legitimate-interest objections and exceptions |
| Consent withdrawal | Apply immediately to new optional processing, independent of account closure; offer erasure separately as applicable |
| Sale/sharing / targeted ad opt-out | Honor legally required signals and request methods; apply conservative global suppression; reconcile vendors and downstream systems |
| Automated decisions / appeal | Explain applicable logic and effects where required, provide meaningful human review/contest mechanism for relevant decisions |
| Complaints / authorized representatives | Verify authority proportionately; escalate and explain relevant complaint routes; do not disclose account information to unverified third parties |

### 15.1 Operational workflow and response clocks

1. Register receipt time, request type, scope, contact method and assigned coordinator in a restricted case record. Determine jurisdiction and statutory deadline early; no clock reset merely because request moves teams.
2. Acknowledge receipt promptly (internal target: within 2 business days; not a statutory universal deadline). Verify identity proportionately based on disclosure/destruction risk, preferably existing account or verified contact. Request additional information only when justified. Never request passwords or recovery secrets; avoid identity-document uploads by default. Consider authorized agents, lawful guardians and potential abusive requests separately; do not disclose whether an account exists to an unauthenticated claimant.
3. Determine lawful rights, scope, applicable exemptions and affected datasets/versions/recipients. Assign tasks with due date, restricted data access and a minimal evidence trail. Freeze relevant activity if required; do not delete evidence needed to investigate an incident or comply with a lawful hold.
4. Gather data in an isolated workflow using scoped queries and field allowlists. Exclude other users' data, auth secrets, security-sensitive details and confidential support information where legally justified. Apply exceptions narrowly; obtain advice for difficult mixed records.
5. Provide secure, authenticated short-lived download/delivery (not an unprotected email attachment or public R2 object). Explain actual included/excluded categories, retention, recipients and next steps in plain language. For denial or partial limitation explain reason, rights to challenge/complain and applicable regulator where required. Verify vendor delivery/deletion state and retry failures.
6. Record outcome, decision authority, notification date, exceptions and evidence references without storing unnecessary copies. Expire temporary export and verification objects; follow retention and incident procedures if misdelivery occurs.

GDPR Article 12 generally requires response without undue delay and within one month of receipt, with extension up to two further months if necessary considering complexity/number of requests, and timely notice/reasons within the first month. Identity verification and local clock details require legal assessment. UK rules and current ICO guidance must be checked separately. Covered California requests may have distinct business-day acknowledgment and calendar-day fulfillment rules depending on request type; consult current regulations, including opt-out timing, identity verification, exceptions and extensions [R1,R5,R12]. Treat deadlines as actual calendar obligations, not merely engineering estimates. For COPPA, parents' applicable review/deletion rights and consent withdrawal need separate approved handling. Maintain a deadline register with local rules, timer source, escalation and notice requirements; do not invent fixed global deadlines. Aim for an internal 20-calendar-day routine fulfillment target when compatible with stricter law. Escalate approaching deadlines, vendor delays and unresolved identification early.

### 15.2 Export format and API constraints

Reuse existing account routes and permissions if suitable. Proposed scoped export contains a versioned manifest and structured JSON/CSV for approved data categories (profile, settings, applicable consent, saved books/learning activity, user-authored content and eligible request information). Data subjects and timestamps should be intelligible; CSV output must avoid formula injection. Do not include password hashes, tokens, third-party private information, complete audit logs, internal risk rules, signed file URLs or unrestricted support bodies. Any exported attachment must pass object authorization independently. Generate archives in private storage with randomized object keys, short expiry, explicit owner checks and no index/cache. Protect generation, cancellation, download and reissue against IDOR, race, enumeration and abuse; use quotas and no duplicate expensive jobs. Return safe progress and error states. Use real verified endpoints and schema; this document does not authorize creating new API routes or DB columns.

## 16. Technical privacy safeguards

Apply `SECURITY.md` and `CODING_STANDARDS.md`. Privacy is not just access control: even authorized processing must be necessary and retained only as approved.

- **Data access:** parameterized SQL, least privilege for service accounts/staff, per-object server checks, allowlisted serializers, separate private/public data, transactional state transitions, secure filtering/pagination. Test negative cases including stale roles and concurrent requests. Avoid select-all serialization and unsafe admin joins.
- **Storage:** encryption in transit, verified appropriate encryption at rest for sensitive stores/backup, key access separation, object-level access controls. Use private buckets for unapproved PDFs/support/export files; expiring scoped URLs or server delivery; prevent public lists, cross-user access and unauthorized attachment embedding. Remove PII from filenames, metadata, thumbnails and index where unnecessary.
- **Browser:** secure session cookies, CSRF, XSS defenses, CSP, referrer policy, caching boundaries and no secrets in persistent browser storage; server authorization regardless of UI. Protect pages containing tokens/PII from analytics, crawlers and third-party requests. Do not add `robots.txt` as an access control. Apply `noindex` to relevant nonpublic pages in addition to authentication.
- **Caching:** public cache allowlist; private/restricted content no shared caching, service worker bypass for authenticated routes and sensitive responses; offline fallback cannot display prior account data. Verify browser back/forward cache, logout, account switch, stale SW update and CDN variants. No signed URL, private PDF, support attachment or export in shared caches. Restore and delete operations invalidate relevant derived caches.
- **Observability:** safe event codes, opaque scoped IDs, role/action/time/outcome and correlation IDs; redact authorization headers, forms, raw query, credentials, cookies, emails, exact identity documents, private content. Error pages do not expose stack/environment info. Restrict logs, alert on exports and privilege anomalies, scope retention, prevent ordinary staff altering audit trails. Do not put confidential exception strings into frontend telemetry.
- **Development:** never commit `.env`, database backups or unredacted traces; inspect tracking status without printing their content. Use isolated local/staging configuration, synthetic test users, mock emails and ads, redact HAR/screenshots; verify tests cannot send real notifications or mutate production. Keep secrets out of Codex prompts, docs, tickets and public code examples. Do not remove files simply because they might be sensitive; assess and follow authorized remediation including rotation if actual exposure confirmed.

## 17. DPIA, privacy threat modeling and incident response

Before high-risk processing, changes of purpose, screening/profiling at scale, child features, systematic monitoring, sensitive records, staff surveillance, third-party AI or other material changes, assess whether a DPIA is legally required (GDPR Article 35 where applicable) and conduct a proportionate privacy review even where not required. Record nature/scope/context/purpose, necessity/proportionality, lawful basis, alternatives, stakeholder impacts, rights risks, transfer/vendor issues, mitigations, residual risk and owner approval. Consult qualified advisers and, when legally required, the regulator before unresolved high-risk processing. Do not use benefit or revenue projections to waive legal requirements.

| Risk | Example | Control / release evidence |
|---|---|---|
| PVR-01 Unauthorized disclosure | Reader B gets reader A's progress or export | Object authorization tests; safe private cache and export TTL |
| PVR-02 Covert optional tracking | Analytics tag runs before consent or after withdrawal | Browser/HAR and server queue tests; deny-by-default gates |
| PVR-03 Ad profiling | Quiz errors or reading history sent in ad event | Separate data planes, payload allowlist, forbidden-route network tests |
| PVR-04 Child data misuse | Underage account sent to remarketing audience | Age/audience review, protected defaults and provider policy evidence |
| PVR-05 Excessive staff access | Support agent searches all users, purges records | Verified RBAC, assignment scope, step-up, audit and negative role tests |
| PVR-06 Data resurrection | Restored backup recreates deleted account/private PDF | Tested reconciliation of tombstones/revocation/takedowns |
| PVR-07 Overcollection | Signup asks for unnecessary CNIC or exact location | Form/field inventory and minimal UI/schema review |
| PVR-08 External AI breach | Private PDF or ticket submitted to model provider | Default block, scoped metadata-only review and isolated tests |
| PVR-09 Reidentification | Small subgroup or hashed email appears in public dashboard | Aggregation thresholds, suppression, no linkable public identifiers |
| PVR-10 Misdelivery | Rights archive emailed to wrong person or exposed through R2 | Identity verification, owner checks, short-lived scoped download |
| PVR-11 Retention failure | Expired attachments/analytics remain in vendor backups | Retention jobs, expiry/hold register and provider reconciliation evidence |
| PVR-12 Cross-border uncertainty | New subprocessor sees unapproved student data | Vendor and transfer review before enablement |

### 17.1 Privacy incident handling

Follow `SECURITY.md` incident process. A privacy incident includes unauthorized access/disclosure, loss, alteration or unavailability of personal data; not only malicious extraction. Establish detection time, awareness time, systems, categories, people/regions affected, actual or plausible harm, containment, available evidence and processor notices. Contain promptly: isolate affected components, suspend optional tracking or delivery as necessary, revoke exposed access, preserve minimal evidence securely, and coordinate approved recovery. Do not conceal or erase evidence, publicly disclose affected records, or speculate about impact before facts are established. Notify privacy owner and security immediately; legal adviser determines statutory/regulatory/contractual duties, affected people and content. Processor escalation must not wait for a weekly review.

If GDPR applies, notify competent supervisory authority without undue delay and where feasible within 72 hours of awareness unless the personal-data breach is unlikely to risk individuals' rights and freedoms; document all breaches and delay reasons. Communicate high-risk breaches to affected individuals without undue delay where required, subject to statutory exceptions. Processors notify controller without undue delay. Apply current UK counterpart and applicable local/US rules and contracts separately; no universal 72-hour obligation for every incident in every jurisdiction [R1,R20]. Maintain a timestamped decision log with assessor, facts, risk, authority, deadlines, reports, remediation and restoration checks. Notifications should explain risk, protective steps and verified contact; use redacted safe channels and a verified recipient list. Review after incident with owner-assigned corrective work and regression tests. Do not wait for a full root-cause investigation to meet an applicable reporting clock.

## 18. Future modules and change-control gates

No roadmap feature is authorized by this file. Reuse actual architecture and test suite; do not add personal fields or vendors simply because they appear in a mockup. Before each future module, produce a small data-flow change review, classify purpose/fields, lawful basis, privacy notice and controls, vendor/transfer checks, retention, request/delete/export mapping, threat tests and explicit rollout approval.

| Module | Minimum privacy design |
|---|---|
| Synapse assessment | Same DocoDive identity where approved, no duplicate identity stores; private attempts, server scoring, minimum answer data, no ad profiling or unnecessary exam surveillance; accessible timing and deletion controls |
| Student analytics | Use only learning-purpose data, private individual detail, safe aggregates, transparent scoring/recommendation, review sensitive inferences and inappropriate comparisons |
| Global search & SEO | Index only cleared public resources; avoid personal query capture, member enumeration, private profile/ticket indexing and PII in canonical/structured data |
| CodeLab | Isolated sandbox if ever approved; treat submissions, source and secrets as private; no external training/reuse without separate approval; no network access by default in untrusted execution |
| AI/adaptive learning | No external processing of student records, private PDF/ticket content or uploaded code unless separately reviewed; explicit data minimization, vendor terms/training, retention/transfer controls, prompt-injection defense, human review and withdrawal options |
| Internationalization | Country-specific legal/age/consent review, accessible localized disclosures and rights requests; no automatic inference of ethnicity, nationality or location from user language |
| Community/support scaling | Assignment-limited access, moderation recovery, age safeguarding, privacy complaints, safe reports and restricted appeal evidence |

## 19. Verification and acceptance-test matrix

All IDs below describe **required acceptance evidence**, not test filenames or passed results. Integrate with existing test tooling after source inspection; no need for a new dependency solely for this document. Mark `NOT RUN` until execution. Use a synthetic reader A/B, anonymous visitor, scoped support agent, limited admin and authorized high-privilege fixture as verified by existing roles. Mock vendor endpoints and queues; inspect sanitized browser network payloads, cookies and server logs without real trackers, ad requests or email sends. For destructive tests use isolated DB/storage and explicitly seeded fixtures; do not purge production. Capture commit, environment, test command, result, expected/actual, sanitized evidence reference, owner and severity.

| ID | Scenario | Expected evidence / condition |
|---|---|---|
| PC-01 | Fresh anonymous visit, no choices | No optional tracker or advertising network/storage; essential page usable |
| PC-02 | Reject all, reload and navigate | Rejection persists within approved period; free content and auth work |
| PC-03 | Accept analytics only | Only approved analytics allowed, never ads or other purposes |
| PC-04 | Accept ads only in stubbed eligible configuration | Analytics remains off; page/provider/age/region gates still enforced |
| PC-05 | Withdraw choices while tags/queues active | Subsequent disallowed events blocked, queues cleared, settings persist |
| PC-06 | Invalid/tampered/expired consent or policy change | Optional requests fail closed; no silent opt-in |
| PC-07 | GPC/restrictive signal with conflicting choice | Ad sharing/targeting suppressed; no new attempt to fingerprint |
| PC-08 | Unknown region/age eligibility or provider setup | Affected optional processing blocked; basic education accessible |
| PC-09 | Sign in/out or switch accounts with different choices | No accidental escalation or cross-user preference leakage |
| PC-10 | Offline, service worker, stale cached shell | No prior-user sensitive data or queued optional requests; safe fallback |
| PC-11 | Keyboard, screen reader and mobile consent flows | Accept/reject/manage/withdraw reachable, comprehensible and operable |
| PC-12 | Signup data and validation | Only approved necessary fields required; public display optional and clearly labeled |
| PC-13 | Password/OTP/recovery path | No secret or identity leakage into logs/referrers/optional external requests |
| PC-14 | Reader A tries reader B account/profile-private APIs | Denied server-side, safe response, no object leaks |
| PC-15 | Public profile/metadata/search indexing | Only approved public fields; hidden history and email absent |
| PC-16 | Learning history and optional history clearing | Private progress protected; chosen deletion scope and outcome accurate |
| PC-17 | Private PDF, pending upload, support attachment | Unauthorized download blocked; no public/cache/index exposure |
| PC-18 | Support agent accesses unrelated ticket/user data | Denied unless authorized exception with evidence; no role leakage |
| PC-19 | Staff tries unauthorized bulk export/purge | Denied server-side; legitimate approval/audit required |
| PC-20 | Newsletter unsubscribe and queued retries | Marketing stops; necessary security/service emails remain functional |
| PC-21 | Inspect analytics request body, URLs and titles | Allowlisted fields only; no email, IDs, secrets, free text or private details |
| PC-22 | Auth, PDF, assessment, admin, support, CodeLab route if present | No advertising network calls, including shared templates and SW |
| PC-23 | Blocked/failed vendor, no-fill and ad blocker | No forced consent or blocked learning; visible graceful fallback |
| PC-24 | Child/teen or actual-knowledge fixture in proposed age flow | Protected processing/ads disabled; safe escalation, no excessive collection |
| PC-25 | Rights request for unknown/unverified claimant | No existence or personal data disclosure; proportionate verification path |
| PC-26 | Access/export for verified reader A | Correct scoped fields only; no other user/secret; protected expiry |
| PC-27 | Export retries, stale session or expired link | Idempotency, expiry, revoked-session denial, no leaked archive |
| PC-28 | Correct email/profile and visibility settings | Valid identity step-up where needed; downstream and cache behavior correct |
| PC-29 | Restrict/erase subset of user data | Scope honored; active restriction blocks ordinary access/processing |
| PC-30 | Account closure with synthetic linked data | Verified state transitions, sessions revoked at approved stage and related cleanup |
| PC-31 | Concurrent deletion/login/update/cancel | No race resurrects restricted data; approved cancellation semantics honored |
| PC-32 | DB or R2/vendor deletion failure | Safe retry/escalation and truthful partial status; no premature success |
| PC-33 | Shared object referenced by surviving resource | Deletion preserves legitimate reference; no unauthorized exposure |
| PC-34 | Legal hold on a subset | Nonheld copies disposed as approved; held evidence restricted and review scheduled |
| PC-35 | Retention expiry against synthetic old data | Correct trigger and boundary; no deletion of active/held records |
| PC-36 | Restore pre-deletion backup into isolated environment | Tombstone/restriction reconciliation before exposure; revoked sessions stay revoked |
| PC-37 | Privacy notice and cookie inventory audit | Actual practices, vendor lists, versions, purposes and contact match verified configuration |
| PC-38 | New provider or transfer region | Inventory, contracts and transfer decision complete before optional enablement |
| PC-39 | Incident tabletop exercise with timestamps | Containment, risk decision, jurisdiction clocks, evidence and notification plan recorded |
| PC-40 | Sensitive export/log/screenshots check | No secrets, raw user records or unnecessary data in Git/CI/report artifacts |
| PC-41 | Malicious/overbroad AI or external metadata request | Private source denied by default; only approved minimum metadata leaves trusted boundary |
| PC-42 | Deadline, complaint and vendor delay simulation | Correct escalation and due-date tracking; honest partial response and remediation |

Release evidence comprises existing test-suite results and targeted new cases, browser/network observations with synthetic data, vendor/contract verification, approved notices, processed retention schedule, request and incident tabletop exercises, and documented scope. A passing automated test is not legal certification. For any unsupported feature use `NOT APPLICABLE` with reason, or `BLOCKED` if planned but unmet. Never mark all tests passed because the table exists.

## 20. Phase alignment, release gates and Codex execution

Follow the existing 22-phase roadmap and seven-day release-candidate timeline in `PHASES.md` (not a promise of global product completion). Phase 16 privacy baseline begins in parallel with security/content inventory on Day 1, followed by necessary stabilization, rights/consent verification and legal/ads readiness before release. Phase 17 monetization is separate and conditional. Future Synapse MVP work is gated on existing product safety. Security and legal blockers cannot be postponed to satisfy a deadline.

| Gate | Required outcome |
|---|---|
| P0 discovery | Actual branch, processing inventory, role/data map and existing test baseline; missing facts clearly listed |
| P1 core privacy | Verified account/data boundaries, minimal public profile, confidential support, safe sessions/caching/logs |
| P2 rights & optional processing | Genuine settings, accessible consent/withdrawal, request workflow, tested deletion/recovery, approved retention |
| P3 market & vendor readiness | Applicable legal assessment, notices, processor/transfer register, age policy, DPIA as required |
| P4 monetization eligibility | Actual provider approval, correct CMP/consent/vendor mode, rights-cleared content, forbidden-route checks and explicit founder approval |
| P5 release decision | No unresolved release-blocking privacy defects for enabled scope, verified regressions, rollback/disable paths, evidence and authorization |

When a privacy blocker affects an optional integration, disable it under authorized scope and proceed with safe core work where feasible. Cross-user disclosure, unsafe deletion, secret leaks, bypassed consent, unreviewed child processing, current legal/contractual blockers and unauthorized production changes are release-blocking for affected scope. No risk acceptance may waive mandatory law. Rollback must not re-enable tracking, restore revoked data or undo privacy choices. If no trustworthy backup/reconciliation exists, do not release destructive changes. Record blocked requirements, owners, needed evidence and actual release decision in `PHASES.md` / `CHANGELOG.md` only after approval.

**Codex task order:**

1. Read `AGENTS.md` and relevant policies; confirm scope, current worktree, status and repository root. Inspect only relevant modules/templates/config key names/migrations/tests. Avoid exposing `.env`, SQL dumps or real user data.
2. Build actual data inventory, cookie/script request inventory and user/staff rights flow. Trace provider calls, public/external payloads, account transitions, caches and deletion dependencies. Compare to this file; report unknowns and violations with safe evidence.
3. Prioritize the smallest compatible fixes; present material schema/vendor/permission/retention decisions and rollback before editing. Preserve current approved UI and existing functionality; no migration, framework rewrite, live ad activation or production data access by default.
4. Implement authorized changes with secure server-side enforcement and accessible UI; reuse working code. Add meaningful negative/positive tests with synthetic fixtures. Run existing suite and targeted regression; record failures and unverified items.
5. Inspect diff and build/release evidence; verify actual browser network requests, data visibility, user choice, retry and deletion/restore outcomes. Update verified facts and decision registers. Separate code completion from legal/provider approval. Do not deploy or claim production readiness without authorization and evidence.

## 21. Governance, operating cadence and founder decisions

Provide a privacy issue/request channel in the actual public policy after contact verification. Review leadership and operational access regularly; use privacy metrics to improve reliability, not monitor individual learners. Suggested internal monthly review: open rights requests and due dates, overdue/failed retention and deletion jobs, provider incidents, unauthorized access attempts, consent regressions, privacy bugs and unresolved approvals. At least quarterly (proposed), review access, purpose inventory, processors and notice/cookie accuracy; repeat after significant change or incident. Report only necessary aggregated counts and evidence links; suppress small cohorts and do not expose cases on public dashboards.

| Metric | Target / evidence |
|---|---|
| Processing inventory coverage | All enabled processing activities documented with owners and basis; gaps block affected new use |
| Optional tracking before choice / after withdrawal | Zero disallowed requests in verified tests and investigated production findings |
| Cross-account exposure | Zero known unresolved cross-user disclosures; immediate incident triage if discovered |
| Requests within applicable deadline | All; measure actual received/completed/due times, justified extensions separately |
| Deletion/retention execution | Verified result per approved job and exception; retry/alert on inconsistent state |
| Vendor review coverage | All active personal-data vendors assessed, with outstanding legal questions identified |
| Privacy incidents | Time to triage/contain and actual obligations met; do not use count as staff punishment incentive |

### 21.1 Founder decision register (open until evidence and approval)

| Decision | Required input / owner action |
|---|---|
| F-01 Legal entity and privacy contact | Verify operator/controller identity, effective contact and responsible owner; assess representative/DPO duties |
| F-02 Markets and age | Current reach, audience and intentional targeting; applicable legal review and conservative child policy approval |
| F-03 Data minimization | Actual signup, profile, activity and learning fields; determine necessity and voluntary visibility |
| F-04 Consent mechanism | Current tags, actual provider/mode, regional law and CMP needs; approve global default-off/nonbehavioral policy |
| F-05 Retention and deletion | Verify actual schema, closures, cooldown, holds, vendor/backup limitations; approve schedule before purge |
| F-06 Vendor and transfer register | Inspect contracts, regions, subprocessors, roles and mechanisms; approve each active purpose |
| F-07 Notices and rights handling | Validate public wording, identity verification, response clocks and escalation/contact mechanism |
| F-08 Future sensitive features | DPIA/age/security assessment for Synapse, AI, CodeLab, institutional features and new ad modes |
| F-09 Deployment and incident | Authorized owner/on-call, effective kill switches, recovery test, notification channels and release decision |

A decision must include date, owner, evidence, approved scope/version, alternatives and residual risk, next review and any legal dependency. Do not store confidential raw evidence in Git. This file can be promoted from draft only after founder review; implementation status remains separately verified per requirement. Review regulatory/provider sources before activating ads, entering new markets, changing youth policy or adding another processor.

## 22. Official references and review register

Sources below were checked or identified through official guidance during the 20 November 2026 review, except where expressly labeled contextual/verification-only. They are starting points; consult current consolidated provisions and implementation guidance before relying on specific statutory deadlines, exemptions or vendor settings. Citations identify legal or provider guidance, not evidence of DocoDive implementation. The controller should maintain jurisdiction-specific legal advice and official source versions in the decision register.

- **[R1] EU General Data Protection Regulation:** Regulation (EU) 2016/679, Articles 3, 5–9, 12–22, 25, 27–30, 32–37 and 44–49. EUR-Lex: https://eur-lex.europa.eu/eli/reg/2016/679
- **[R2] Pakistan Senate — Personal Data Protection Bill, 2023:** bill status for this specific proposal. https://senate.gov.pk/en/billsummary.php?bid=1182
- **[R3] Pakistan Code:** verify current Constitution, PECA and relevant amendments/legislation with counsel via official legislation portal. https://pakistancode.gov.pk/
- **[R4] Pakistan Digital Authority:** announcement describing the proposed National Data Governance Policy 2026. https://www.pda.gov.pk/press-details.php?id=data-governance-policy
- **[R5] UK ICO — Data (Use and Access) Act 2025 effect on organisations:** updated guidance on UK GDPR, DPA and PECR amendments. https://ico.org.uk/about-the-ico/what-we-do/legislation-we-cover/data-use-and-access-act-2025/the-data-use-and-access-act-2025-what-does-it-mean-for-organisations/
- **[R6] UK ICO — PECR and UK GDPR storage/access technologies:** https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guidance-on-the-use-of-storage-and-access-technologies/how-do-the-pecr-rules-relate-to-the-uk-gdpr/
- **[R7] UK ICO — Children's code scope:** https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/introduction-to-the-childrens-code/
- **[R8] FTC — COPPA frequently asked questions:** https://www.ftc.gov/business-guidance/resources/complying-coppa-frequently-asked-questions
- **[R9] FTC — COPPA amendments final rule, April 2025:** https://www.ftc.gov/legal-library/browse/federal-register-notices/16-cfr-part-312-coppa-final-rule-amendments
- **[R10] FTC — Final amendments summary including parental opt-in for third-party disclosure:** https://www.ftc.gov/news-events/news/press-releases/2025/01/ftc-finalizes-changes-childrens-privacy-rule-limiting-companies-ability-monetize-kids-data
- **[R11] California Privacy Protection Agency — adjusted monetary thresholds:** https://cppa.ca.gov/regulations/cpi_adjustment.html
- **[R12] California Privacy Protection Agency — scope, consumer rights and GPC FAQ:** https://cppa.ca.gov/faq.html ; California Attorney General guide: https://oag.ca.gov/privacy/ccpa
- **[R13] Google Analytics — safeguarding data and user deletion controls:** https://support.google.com/analytics/answer/6004245
- **[R14] Google Analytics — avoiding PII in URLs and events:** https://support.google.com/analytics/answer/6366371
- **[R15] Google Analytics — retention settings and disclosures:** https://support.google.com/analytics/answer/7667196 ; https://support.google.com/analytics/answer/7318509
- **[R16] Google — EU User Consent Policy:** https://www.google.com/about/company/user-consent-policy/
- **[R17] Google AdSense — consent management requirements (publishers):** https://support.google.com/adsense/answer/13554116
- **[R18] Google Publisher Policies — privacy disclosures:** https://support.google.com/publisherpolicies/answer/10437794 ; consent implementation guidance: https://www.google.com/about/company/user-consent-policy-help/
- **[R19] European Commission — modern standard contractual clauses announcement:** https://monitor-industrial-ecosystems.ec.europa.eu/news/european-commission-adopts-new-tools-safe-exchanges-personal-data
- **[R20] UK ICO — personal data breach guidance:** https://ico.org.uk/for-organisations/report-a-breach/personal-data-breach/personal-data-breaches-a-guide/
- **[R21] EU Court of Justice — Planet49 (C-673/17), ePrivacy and active consent:** https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=ecli%3AECLI%3AEU%3AC%3A2019%3A801 ; Directive 2002/58/EC and local transposition as amended: https://eur-lex.europa.eu/eli/dir/2002/58/oj
- **[R22] Google ad platforms — avoiding PII:** https://support.google.com/platformspolicy/answer/6156630

## Appendix A — Read-only audit deliverable template

```text
Branch / commit / environment:
Approved scope / exclusions:
Processing activity ID / purpose / basis candidate:
Actual source paths and symbols:
Data fields / systems / external destinations:
Actual cookies/storage/network behavior:
Role/visibility and cache controls:
Current retention/deletion/rights capability:
Legal/vendor decision reference (redacted):
Expected vs observed result:
Test IDs / command / sanitized evidence location:
Status (VERIFIED / PARTIAL / PROPOSED / UNKNOWN / NOT APPLICABLE / BLOCKED):
Risk and smallest compatible fix:
Required approval / owner / due date:
Rollback and privacy-choice preservation:
```

## Appendix B — Plain-language privacy UX examples

Illustrative copy only; publish after checking actual implementation and founder/legal approval. Use the approved UI components, not a redesign.

- Consent summary: “We use necessary technologies to keep DocoDive working. Optional analytics and advertising settings are your choice. You can change them in Privacy settings. Your learning access remains free.” Buttons: **Reject optional**, **Accept optional**, **Manage preferences**. Show only real active categories; if ad serving is disabled, do not imply active ads or seek speculative permission.
- Profile hint: “The fields marked public may be visible to other visitors. Your email and private learning progress are not displayed in public profiles.” Verify these statements against actual endpoints.
- Support hint: “Do not include passwords, verification codes or unnecessary personal documents. Tell us only what we need to resolve your request.”
- Deletion request: “Review what will be removed, any records we must retain, and when access will end before confirming. Your request status will reflect actual processing.” Do not promise immediate universal purge.
- Rights response: “We have received your request. We will verify your identity where necessary and confirm the applicable response timeline. We will explain any information that cannot lawfully be provided or erased.”

## Appendix C — Document completion note

This document was authored as a policy/readiness artifact, using the owner-supplied project-tree listing and previously drafted project policies; official regulatory and provider guidance was consulted. The existing local code, database, live site behavior, account configurations, vendor contracts and users' actual data were not inspected or changed. Implementation and legal review remain pending. Proposed default retention intervals, child/privacy defaults, metrics and workflow labels are decisions for founder review; legal requirements are not optional. No source code, credentials, user records, notices or ads were modified by creating this file. Preserve all existing project files and store this document at `docs/PRIVACY_COMPLIANCE.md` after reviewing it.
